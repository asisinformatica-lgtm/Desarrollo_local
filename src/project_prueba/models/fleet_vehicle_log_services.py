from odoo import models, fields, api
from odoo.exceptions import UserError # type: ignore

import logging

logging.getLogger().setLevel(logging.DEBUG)
_logger = logging.getLogger(__name__)

class FleetVehicleLog(models.Model):
    _inherit = ['fleet.vehicle.log.services']

    LOCKED_FIELD_STATES = {
        state: [('readonly', True)]
        for state in {'done', 'cancel'}
    }

    fleet_service_order_line = fields.One2many(
        comodel_name='fleet.vehicle.log.services.line',
        inverse_name='fleet_log_service_id',
        string="Servicios",
        copy=True
    )
    
    purchase_order_id = fields.Many2one("purchase.order", string="Compra", readonly=True)
    name = fields.Char(string="Nombre", required=True, copy=False, readonly=True, default='New')
    
    def write(self, vals):
        if 'state' in vals:
            for record in self:
                old_state = record.state
                new_state = vals['state']
                _logger.info(f"Cambiando estado de {old_state} a {new_state}")
                
                if (new_state == 'running'):
                    if record.purchase_order_id:
                        raise UserError("Ya se ha creado una orden de compra para este servicio.")
                    
                    po_data = {
                        'partner_id': record.vendor_id.id,
                        'date_order': fields.Date.today(),
                        'fleet_id': record.vehicle_id.id,
                        'fleet_log_service_id': record.id,
                    }
                    purchase_order = self.env['purchase.order'].create(po_data)

                    po_lines = []
                    for line in record.fleet_service_order_line:
                        product_template = line.product_id
                        product_qty = line.product_qty

                        po_lines.append((0, 0, {
                            'order_id': purchase_order.id,
                            'product_id': product_template.id,
                            'product_qty': product_qty,
                            'price_unit': 0,
                            'name': product_template.name,
                            'date_planned': fields.Date.today(),
                        }))

                    if po_lines:
                        purchase_order.write({'order_line': po_lines})
                    
                    _logger.info(f"Orden de compra creada: {purchase_order}")
                    vals['purchase_order_id'] = purchase_order.id
        
        return super(FleetVehicleLog, self).write(vals)
   
class FleetVehicleLogLine(models.Model):
    _name = "fleet.vehicle.log.services.line"
    _description = "Líneas de Servicios de Flota"
    
    fleet_log_service_id = fields.Many2one('fleet.vehicle.log.services', string='Servicio', required=True)
    product_id = fields.Many2one("product.product", string='Producto', required=True)
    product_qty = fields.Integer(string='Cantidad', required=True, store=True, readonly=False)

    # @api.onchange('state')
    # def _onchange_state(self):
    #     for record in self:
    #         _logger.info(self)
    #         if (record.state == 'running'):
    #             _logger.info("quiere cambiar a info")
    # @api.model_create_multi
    # def create(self, vals_list):
    #     return super().create(vals_list)