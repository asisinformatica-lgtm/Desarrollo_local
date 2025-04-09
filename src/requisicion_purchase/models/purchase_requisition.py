from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError 




class PurchaseRequisition(models.Model):
    _name = 'purchase.requisition'
    _description = 'Requisición de Compra'
    _inherit = ['mail.thread', 'mail.activity.mixin']  
    

    name = fields.Char(
        'Número de Requisición', 
        required=True, 
        copy=False, 
        readonly=True, 
        default='Nuevo'
    )
    
    request_date = fields.Date(
        'Fecha de Solicitud', 
        default=fields.Date.context_today, 
        required=True, 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )

    job_position = fields.Char(
        'Puesto', 
        required=True, 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )
    
    department_id = fields.Many2one(
        'hr.department', 
        string='Departamento Solicitante', 
        required=True, 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )

    assigned_department_id = fields.Many2one(
        'hr.department', 
        string='Departamento Asignado', 
        default=lambda self: self.env['hr.department'].search([('name', '=', 'Finanzas')], limit=1),
        readonly=True
    )

    partner_id = fields.Many2one(
        'res.partner', 
        string='Proveedor', 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )
    
    currency_id = fields.Many2one(
        'res.currency', 
        string='Moneda', 
        required=True, 
        default=lambda self: self.env.company.currency_id, 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )

    request_type = fields.Selection(
        [('normal', 'Normal'), ('inmediate', 'Inmediata')],
        string='Tipo de Solicitud', 
        required=True, 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )

    disbursement_date = fields.Date(
        'Fecha de Desembolso', 
        readonly=False, 
        states={'approved': [('readonly', True)], 'rejected': [('readonly', True)]}
    )

    company_id = fields.Many2one(
        'res.company', 
        string='Compañía', 
        required=True, 
        default=lambda self: self.env.company, 
        readonly=True
    )

    state = fields.Selection(
        [('draft', 'Borrador'), 
         ('to_approve', 'Por Aprobar'), 
         ('approved', 'Aprobado'), 
         ('rejected', 'Rechazado')],
        string='Estado', 
        default='draft', 
        required=True, 
        tracking=True
    )

    line_ids = fields.One2many('purchase.requisition.line', 'requisition_id', string='Líneas de Requisición')
    total_amount = fields.Monetary('Total', compute='_compute_total_amount', store=True)
    
    message_follower_ids = fields.Many2many('res.partner', 'purchase_requisition_follower_rel', 'requisition_id', 'partner_id', string="Seguidores")
    message_ids = fields.One2many('mail.message', 'res_id', domain=[('model', '=', 'purchase.requisition')], string="Mensajes")
    purchase_order_line_ids = fields.One2many('purchase.order', 'requisition_id', string='Ordenes de Compras')
    
    
    @api.model
    def create(self, vals):
        if vals.get('name', 'Nuevo') == 'Nuevo':
            vals['name'] = self.env['ir.sequence'].next_by_code('purchase.requisition') or 'Nuevo'
        return super(PurchaseRequisition, self).create(vals)
    
    
    def write(self, vals):
        """Evitar modificaciones si la requisición está aprobada, excepto cambios de estado"""
        if not isinstance(vals, dict):  
            raise ValueError("Error interno: 'vals' debe ser un diccionario en write()")
        if any(record.state == 'approved' and 'state' not in vals for record in self):
            raise ValidationError("No se puede modificar una requisición aprobada.")

        return super(PurchaseRequisition, self).write(vals)



    ###  RESTRICCIÓN PARA EVITAR ELIMINACIÓN DE REQUISICIONES APROBADAS O RECHAZADAS
    def unlink(self):
        """Evita eliminar requisiciones aprobadas o rechazadas"""
        for record in self:
            if record.state in ['approved', 'rejected']:
                raise ValidationError("No puedes eliminar una requisición Aprobada o Rechazada.")
        return super(PurchaseRequisition, self).unlink()


    
    @api.depends('line_ids.total_price')
    def _compute_total_amount(self):
        """ Suma los precios totales de todas las líneas de la requisición """
        for requisition in self:
            requisition.total_amount = sum(requisition.line_ids.mapped('total_price'))



    @api.onchange('state')
    def _onchange_state(self):
        """ Forzar actualización de la vista cuando cambia el estado """
        for record in self:
            if record.state in ['approved', 'rejected']:
                record.flush()



    def print_requisition_report(self):
        """Generar el reporte de impresión."""
        return self.env.ref('requisicion_purchase.action_report_purchase_requisition').report_action(self)

    def action_submit(self):
        """Enviar a aprobación, pero validando que haya al menos una línea"""
        if not self.line_ids:
            raise UserError("Debe agregar al menos un producto antes de enviar la requisición a aprobación.")
        self._notify_finance_manager()
        self.write({'state': 'to_approve'})
        
        
    def action_approve(self):
        """Genera órdenes de compra agrupadas por proveedor al aprobar la requisición."""
        for requisition in self:
            if requisition.state != 'to_approve':
                raise UserError("Solo se pueden aprobar requisiciones en estado 'Por Aprobar'.")

            proveedores_ordenes = {}

            for line in requisition.line_ids:
                if not line.partner_id:
                    raise UserError(f"La línea de producto {line.product_id.name} no tiene un proveedor asignado.")

                if line.partner_id.id not in proveedores_ordenes:
                    orden_compra = self.env['purchase.order'].create({
                        'partner_id': line.partner_id.id,
                        'currency_id': requisition.currency_id.id,
                        'company_id': requisition.company_id.id,
                        'origin': requisition.name,
                        'date_order': fields.Datetime.now(),
                        'requisition_id': requisition.id,
                    })
                    proveedores_ordenes[line.partner_id.id] = orden_compra

                orden_compra = proveedores_ordenes[line.partner_id.id]

                # Convertir la unidad de medida si es necesario (sin modificar la línea)
                if line.product_uom_id.category_id != line.product_id.uom_id.category_id:
                    converted_qty = line.product_uom_id._compute_quantity(line.product_qty, line.product_id.uom_id)
                    uom_to_use = line.product_id.uom_id.id
                else:
                    converted_qty = line.product_qty
                    uom_to_use = line.product_uom_id.id

                # Crear línea de orden de compra usando los datos convertidos
                self.env['purchase.order.line'].create({
                    'order_id': orden_compra.id,
                    'product_id': line.product_id.product_variant_id.id,
                    'name': line.name,
                    'product_qty': converted_qty,
                    'price_unit': line.unit_price,
                    'taxes_id': [(6, 0, line.tax_id.ids)] if line.tax_id else False,
                    'product_uom': uom_to_use,
                    'date_planned': fields.Datetime.now(),
                })

            requisition.write({'state': 'approved'})





    def action_reject(self):
        """Cambia el estado a 'rejected' cuando un gerente rechaza la requisición."""
        for record in self:
            if record.state != 'to_approve':
                raise UserError("Solo se pueden rechazar requisiciones que estén en estado 'Por Aprobar'.")

            record.sudo().write({'state': 'rejected'})

        return True  


    def action_reset_to_draft(self):
        for record in self:
            if record.state != 'rejected':
                raise UserError("Solo puedes volver a Borrador cuando la requisición está Rechazada.")
            record.state = 'draft'

        
    
    
    def _notify_finance_manager(self):
        """ Notificar al jefe de Finanzas por correo cuando se envíe a aprobación """      
        finance_department = self.env['hr.department'].search([('name', '=', 'Finanzas')], limit=1)

        if not finance_department:
            raise UserError("No se encontró el departamento de Finanzas.")

       
        finance_manager = self.env['hr.employee'].search([
            ('department_id', '=', finance_department.id),
            ('job_id.name', '=', 'Jefe de Finanzas') 
        ], limit=1)

        if not finance_manager or not finance_manager.work_email:
            raise UserError("El jefe de Finanzas no tiene un correo asignado en su perfil.")

        # Enviar el correo
        mail_template = self.env.ref('requisicion_purchase.email_template_purchase_requisition')
        if mail_template:
            mail_template.sudo().send_mail(self.id, force_send=True)




class PurchaseRequisitionLine(models.Model):
    _name = 'purchase.requisition.line'
    _description = 'Línea de Requisición de Compra'

    product_qty = fields.Float(string='Cantidad', required=True, default=1.0)
    requisition_id = fields.Many2one('purchase.requisition', string='Requisición', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.template', string='Producto', required=True)
    name = fields.Text(string='Descripción', required=True)
    product_uom_id = fields.Many2one('uom.uom', string='Unidad de Medida')
    placa_id = fields.Many2one('fleet.vehicle', string='Placa') 
    account_id = fields.Many2one('account.account', string='Cuenta Contable', default=False)
    partner_id = fields.Many2one('res.partner', string='Proveedor', default=False)
    tax_id = fields.Many2one('account.tax', string='Impuesto', default=False)
    unit_price = fields.Float(string='Precio Unitario', default=0.0)
    total_price = fields.Float(string='Precio Total', compute='_compute_total_price', store=True)

    is_requisition_approved = fields.Boolean(string="Aprobación Activa", compute="_compute_is_requisition_approved", store=True)
    order_id =fields.Many2one('purchase.order', string='Orden de Compra', ondelete='cascade')
    purchase_order_id = fields.Many2one('purchase.order',string='Orden de Compra',ondelete='set null')
    

    @api.depends('unit_price', 'product_qty')
    def _compute_total_price(self):
        """Calcula el precio total de la línea"""
        for line in self:
            line.total_price = (line.unit_price or 0.0) * (line.product_qty or 0.0)

                    
    @api.depends('requisition_id.state')
    def _compute_is_requisition_approved(self):
        """ Activa el campo cuando el estado sea 'Por Aprobar' """
        for line in self:
            line.is_requisition_approved = line.requisition_id.state == 'to_approve'

    @api.constrains('partner_id', 'tax_id', 'unit_price', 'total_price')
    def _check_field_editability(self):
        """
        **Evita modificaciones de campos clave cuando la requisición no está en 'Por Aprobar'**
        """
        for line in self:
            if line.requisition_id.state != 'to_approve' and any([
                line.partner_id, line.tax_id, line.unit_price, line.total_price
            ]):
                raise ValidationError("No puedes modificar estos campos a menos que la requisición esté en 'Por Aprobar'.")

    @api.onchange('partner_id', 'tax_id', 'unit_price', 'total_price')
    def _onchange_lock_fields(self):
        """ Previene edición en la UI si el estado no es 'Por Aprobar' """
        for line in self:
            if line.requisition_id.state != 'to_approve' and any([
                line.partner_id, line.tax_id, line.unit_price, line.total_price
            ]):
                raise UserError("No puedes modificar estos campos a menos que la requisición esté en 'Por Aprobar'.")

    @api.ondelete(at_uninstall=False)
    def _prevent_delete_if_approved(self):
        """ No permitir eliminar líneas si la requisición está aprobada """
        for line in self:
            if line.requisition_id.state == 'approved':
                raise UserError("No se pueden eliminar líneas de productos en una requisición aprobada.")





  
    
    