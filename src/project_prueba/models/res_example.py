import requests
import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class PostData(models.Model):
    _name = "post.data"
    _description = "Almacena los títulos y cuerpos de los posts"

    title = fields.Char(string="Título", required=True)
    body = fields.Text(string="Cuerpo", required=True)
  

    @api.model
    def obtener_tipo_de_cambio(self):
        """
        Método que obtiene los datos desde el JSON y los guarda en la base de datos.
        Evita registros duplicados verificando si el título ya existe.
        """
        url = "https://jsonplaceholder.typicode.com/posts"

        try:
            response = requests.get(url)
            
            # Validar que la respuesta sea exitosa (Status 200)
            if response.status_code == 200:
                datos = response.json()
                count = 0  # Contador de registros insertados

                for item in datos:
                    title = item.get('title', 'Sin título')
                    body = item.get('body', 'Sin contenido')

                    # **Evitar registros duplicados**: verificar si ya existe el título
                    existing_post = self.env['post.data'].search([('title', '=', title)], limit=1)

                    if not existing_post:
                        self.create({
                            'title': title,
                            'body': body,
                        })
                        count += 1

                _logger.info(f"✅ Se han guardado {count} registros nuevos en la tabla post.data.")
            else:
                _logger.warning(f"⚠️ No se guardaron datos. Status Code: {response.status_code}")

        except requests.exceptions.RequestException as e:
            _logger.error(f"❌ Error al hacer la solicitud: {e}")


