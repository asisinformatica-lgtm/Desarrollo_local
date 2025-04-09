from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    @api.model
    def create(self, vals):
        employee = super(HrEmployee, self).create(vals)
        _logger.info(f"🟢 Creando empleado: {employee.name}")
        employee._assign_finance_group()
        return employee

    def write(self, vals):
        res = super(HrEmployee, self).write(vals)
        _logger.info(f"🟡 Editando empleado: {self.name}")
        self._assign_finance_group()
        return res

    def _assign_finance_group(self):
        finance_group = self.env.ref("requisicion_purchase.group_finanzas", raise_if_not_found=False)
        
        for employee in self:
            _logger.info(f"🔍 Evaluando empleado: {employee.name} - Departamento: {employee.department_id.name if employee.department_id else 'Ninguno'}")

            if employee.department_id and employee.department_id.name == "Finanzas" and employee.user_id:
                if finance_group and finance_group.id not in employee.user_id.groups_id.ids:
                    employee.user_id.groups_id = [(4, finance_group.id)]
                    _logger.info(f"✅ Grupo Finanzas asignado a {employee.user_id.name}")
                else:
                    _logger.info(f"⚠️ {employee.user_id.name} ya tenía el grupo Finanzas.")


