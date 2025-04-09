from odoo import models, fields

class ProjectTask(models.Model):
    _inherit = 'project.task'  # Extiende el modelo de tareas

    pilot_id = fields.Many2one(
        'hr.employee',
        string="Piloto",
        domain="[('job_id.name', 'ilike', 'Piloto')]"  # Filtra empleados con categoría "Piloto"
    )
