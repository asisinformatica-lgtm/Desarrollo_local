import requests
import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)

class ResCurrencyRate(models.Model):
    _inherit = 'res.currency.rate'

    @api.model
    def actualizar_tipo_cambio_guate(self):
        """
        Obtiene el tipo de cambio del Banco de Guatemala y lo guarda en Odoo.
        """
        url = "https://www.banguat.gob.gt/variables/ws/TipoCambio.asmx?WSDL"

        # XML de la solicitud SOAP
        soap_request = """
        <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:ws="http://www.banguat.gob.gt/variables/ws/">
           <soapenv:Header/>
           <soapenv:Body>
              <ws:TipoCambioDia/>
           </soapenv:Body>
        </soapenv:Envelope>
        """

        headers = {
            'Content-Type': 'text/xml; charset=utf-8',
            'SOAPAction': 'http://www.banguat.gob.gt/variables/ws/TipoCambioDia'
        }

        try:
            # Hacer la solicitud SOAP
            response = requests.post(url, data=soap_request, headers=headers)
            _logger.info(response.content)
            response.raise_for_status()

            # Procesar respuesta XML
            from xml.etree import ElementTree as ET
            root = ET.fromstring(response.content)
            _logger.info(root)
            namespace = {'ns': 'http://www.banguat.gob.gt/variables/ws/'}
            tipo_cambio = root.find('.//ns:referencia', namespace).text
            tipo_cambio = float(tipo_cambio)

            if tipo_cambio > 0:
                rate = tipo_cambio  # Invertimos el tipo de cambio para Odoo

                # Buscar la moneda USD en Odoo
                usd_currency = self.env['res.currency'].search([('name', '=', 'USD')], limit=1)

                if usd_currency:
                    # Verificar si ya existe una tasa para hoy
                    existing_rate = self.search([
                        ('currency_id', '=', usd_currency.id),
                        ('name', '=', fields.Date.today())
                    ], limit=1)

                    if existing_rate:
                        existing_rate.write({'rate': rate})  # Actualizar
                        _logger.info(f"✅ Tipo de cambio actualizado: {tipo_cambio} GTQ → {rate} en Odoo")
                    else:
                        self.create({
                            'currency_id': usd_currency.id,
                            'company_id': self.env.company.id,
                            'name': fields.Date.today(),
                            'rate': rate
                        })
                        _logger.info(f"✅ Tipo de cambio insertado: {tipo_cambio} GTQ → {rate} en Odoo")
                else:
                    _logger.error("❌ No se encontró la moneda USD en Odoo.")

            else:
                _logger.error("❌ Tipo de cambio inválido recibido del Banco de Guatemala.")

        except requests.exceptions.RequestException as e:
            _logger.error(f"❌ Error en la solicitud al Banco de Guatemala: {e}")

