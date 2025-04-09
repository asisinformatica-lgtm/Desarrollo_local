from odoo import models, fields
import base64
import logging

_logger = logging.getLogger(__name__)
class HrExpense(models.Model):
    _inherit = 'hr.expense'  # Extiende el modelo de gastos

    vehicle_id = fields.Many2one(
        'fleet.vehicle', 
        string="Placa del Vehículo"
    )
class HrEmployee(models.Model):
    _inherit = 'hr.employee' 

    def action_send_email(self):
        mail_template = self.env.ref('project_prueba.name_of_email_template')
        mail_template.send_mail(self.id, force_send=True)
  
