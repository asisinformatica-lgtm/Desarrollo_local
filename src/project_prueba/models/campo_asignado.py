from odoo import models, fields, api
from odoo.exceptions import UserError
import logging

# Configurar el logger
_logger = logging.getLogger(__name__)

class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    pilot_assignment_date = fields.Date(
        string="Fecha de Asignación del Piloto",
        default=fields.Date.today,
        required=True,
    )

    @api.constrains('pilot_assignment_date')
    def _check_pilot_assignment_date(self):
        for record in self:
            if record.pilot_assignment_date < fields.Date.today():
                raise UserError("La fecha de asignación del piloto no puede ser anterior a la fecha de hoy.")

    def action_show_pilot_info(self):

        _logger.info("El botón funciona correctamente.")
        if not self.license_plate:
            raise UserError("El vehículo no tiene placa, favor ingresar.")

        for record in self:
            pilot_info = f"Nombre: {record.driver_id.name}\n"
            pilot_info += f"Placa: {record.license_plate}\n"
            pilot_info += f"Piloto: {record.driver_id.name}\n"
            pilot_info += f"Fecha de Asignación: {record.pilot_assignment_date}"

            # Usar el logger para registrar la información
            _logger.info(f"Información del Piloto:\n{pilot_info}")
            record.message_post(
                body=f"{pilot_info}",
                subject="Mensaje desde Botón",
                message_type="notification",
                subtype_xmlid="mail.mt_note",
            )

