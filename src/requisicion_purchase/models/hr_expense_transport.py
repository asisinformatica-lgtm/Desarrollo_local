from odoo import models, fields

class HrExpense(models.Model):
    _inherit = 'hr.expense'

    fleet_vehicle_id = fields.Many2one('fleet.vehicle', string='Vehículo')
    driver_id = fields.Many2one('res.partner', string='Piloto')
    origin_port = fields.Char(string='Puerto de Origen')
    destination_port = fields.Char(string='Puerto de Destino')
    service_type = fields.Selection([
        ('contenedor_20', 'Contenedor 20 pies'),
        ('contenedor_40', 'Contenedor 40 pies'),
        ('contenedor_45', 'Contenedor 45 pies'),
        ('furgon', 'Furgón 45 pies'),
        ('plataforma', 'Plataforma 40 pies'),
        ('lowboy_2', 'Lowboy 2 ejes'),
        ('lowboy_3', 'Lowboy 3 ejes'),
        ('sobredimensionada', 'Carga Sobredimensionada'),
        ('fianza', 'Carga con Fianza')
    ], string='Tipo de Servicio')
    customs_status = fields.Selection([
        ('liquidada', 'Mercadería Liquidada'),
        ('fianza', 'Con Fianza')
    ], string='Estado Aduanal')          

