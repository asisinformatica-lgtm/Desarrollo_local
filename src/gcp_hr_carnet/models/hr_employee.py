from odoo import models, fields, api

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    carnet_number = fields.Char(
        string='No. Carnet',
        readonly=True,
        copy=False
    )

    salary_manual = fields.Monetary(
        string='Salario Mensual',
        currency_field='currency_id'
    )

    salary_daily = fields.Monetary(
        string='Salario Diario',
        compute='_compute_salary',
        store=True,
        currency_field='currency_id'
    )

    salary_hourly = fields.Monetary(
        string='Salario por Hora',
        compute='_compute_salary',
        store=True,
        currency_field='currency_id'
    )

    schedule_type = fields.Selection([
        ('44', 'Semana laboral 44hrs'),
        ('60', 'Nocturno 60hrs'),
        ('50', 'Mixto 50hrs'),
    ], string='Horario')

    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )

    @api.depends('salary_manual')
    def _compute_salary(self):
        for emp in self:
            if emp.salary_manual:
                emp.salary_daily = emp.salary_manual / 30
                emp.salary_hourly = emp.salary_daily / 8
            else:
                emp.salary_daily = 0
                emp.salary_hourly = 0

    def _generate_carnet(self):
        for emp in self:
            if not emp.carnet_number:
                emp.carnet_number = self.env['ir.sequence'].next_by_code(
                    'gcp.employee.carnet'
                )

    # ✅ MÉTODO QUE FALTABA
    def get_carnet_pdf_url(self):
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        return f"{base_url}/report/pdf/gcp_hr_carnet.employee_carnet_report/{self.id}"

    def action_send_whatsapp(self):
        self.ensure_one()
        self._generate_carnet()

        report_url = self.get_carnet_pdf_url()

        name_parts = self.name.split()
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        message = f"""¡Hola {first_name} {last_name}!
Bienvenido a la familia de Grupo Caribbean Port.

Entra al siguiente enlace para descargar tu credencial de empleado:
{report_url}

Si tienes alguna duda, comunícate con RRHH:
https://wa.me/50234827021
"""

        whatsapp_url = f"https://wa.me/{self.mobile_phone}?text={message}"

        return {
            'type': 'ir.actions.act_url',
            'url': whatsapp_url,
            'target': 'new'
        }
