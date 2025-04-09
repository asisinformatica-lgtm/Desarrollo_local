from odoo import models, fields, api

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    
    fleet_log_service_id = fields.Many2one('fleet.vehicle.log.services', string='Servicio', track_visibility='onchange', copy=False, readonly=True)



    