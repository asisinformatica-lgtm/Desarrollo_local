from odoo import models, fields, api
class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    
    STATUS_EXAMPLE_FIELD = [
            ('travel', "Con Viaje"),
            ('finish', "Sin Viaje"),
        ]

    stage_example = fields.Selection(
        selection= STATUS_EXAMPLE_FIELD,
        string="Estado",
        copy=False,
        tracking=True,
        default='travel')


    description_example = fields.Char(string="Ejemplo", size=10)
    limite_odometro = fields.Float(string="Limite Odometro", default=4500.0,help="El límite en kilómetros que el vehículo puede recorrer antes de requerir un nuevo servicio. Este valor puede personalizarse por vehículo.")
    proximo_limite_odometro = fields.Float(
        string="Próximo Límite Odómetro",
        readonly=True,
    )
    kms_recorridos = fields.Integer(
        string="Kms Recorridos",
        help="Kilómetros recorridos ingresados manualmente por el usuario."
    )

   
    @api.model
    def name_get(self):
        result = []
        for record in self:
            name = record.name
            if record.license_plate:
                name = record.license_plate
            result.append((record.id, name))

        return result

    def post_message_from_button(self):
        for record in self:
            record.message_post(
                body=f"El vehículo {record.name} ha sido actualizado desde el botón.",
                subject="Mensaje desde Botón",
                message_type="notification",
                subtype_xmlid="mail.mt_note",
            )


    def write(self, vals):
        """
        Sobrescribe el método write para manejar las notificaciones y recalcular
        el campo 'proximo_limite_odometro' si cambia el 'limite_odometro'.
        """
        for record in self:
            # Si el usuario modifica el 'limite_odometro'
            if 'limite_odometro' in vals:
                nuevo_limite = vals['limite_odometro']
                # Recalcular el próximo límite odómetro con base en el nuevo límite
                while record.odometer >= record.proximo_limite_odometro:
                    record.proximo_limite_odometro += nuevo_limite

            # Si el odómetro alcanza o supera el próximo límite
            if 'odometer' in vals and vals['odometer'] >= record.proximo_limite_odometro:
                while vals['odometer'] >= record.proximo_limite_odometro:
                    record.proximo_limite_odometro += record.limite_odometro

            # Notificación para el usuario
                limite_alcanzado = record.proximo_limite_odometro - record.limite_odometro
                record.message_post(
                    body=(
                        f"El vehículo ha alcanzado el límite de {limite_alcanzado} km. "
                        f"El próximo servicio será a los {record.proximo_limite_odometro} km."
                )
            )

        # Llamar al método original para escribir los valores
        return super(FleetVehicle, self).write(vals)



    @api.onchange('kms_recorridos')
    def _onchange_kms_recorridos(self):
        """
        Suma los kilómetros ingresados manualmente al odómetro.
        """
        for record in self:
            if record.kms_recorridos:
                record.odometer += record.kms_recorridos
                record.kms_recorridos = 0  # Resetea el campo después de sumar
            if record.odometer >= record.proximo_limite_odometro:
                record.proximo_limite_odometro = record.odometer + record.limite_odometro
                
    # @api.depends('proximo_limite_odometro')
    # def _proximo_limite_odometro(self):
        
    #     for record in self:
    #         record.proximo_limite_odometro = record.limite_odometro + record.odometer 
            

    # @api.onchange('limite_odometro')
    # def _onchange_add_note(self):
    #      _logger.info("LLego a funcion para revisar limite_odometro")
    #      for record in self:
    #          odometer = record.odometer # 3500
    #          nuevo_odometro = odometer + record.limite_odometro # 3500 + 100 = 4500
    #          self.write({
    #              'siguiente_servicio': nuevo_odometro # 4500
    #          })


            