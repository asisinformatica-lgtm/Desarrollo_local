from odoo import models, fields, api
from odoo.exceptions import UserError

import logging

logging.getLogger().setLevel(logging.DEBUG)
_logger = logging.getLogger(__name__)

class FleetOdometerLimit(models.Model):
    _name = 'fleet.vehicle.odometer.limit'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Nombre", required=True, copy=False, readonly=True, default='New')
    odoometer_limit = fields.Float(string="Límite de Odómetro", required=True, tracking=True, copy=False, default=0.0)
    active = fields.Boolean(string="Activo", default=True)

    

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('fleet.vehicle.odometer.limit')
        return super(FleetOdometerLimit, self).create(vals)