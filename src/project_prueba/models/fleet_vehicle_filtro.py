from odoo import models, fields

class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    # Agregamos un nuevo campo como ejemplo
    fuel_type_2 = fields.Selection([
        ('diesel', 'Diesel'),
        ('petrol', 'Petrol'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
    ], string="Tipo de Combustible", help="Type of fuel used by the vehicle", tracking=True)
