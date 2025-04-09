import dropbox
import logging
import requests
import json
import base64
import io
import xlsxwriter
from odoo import models, fields, api
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)  # Configurar logging en Odoo


class DropboxUploader:
    ACCESS_TOKEN = None  # Se inicializa como None

    def __init__(self, env):
        """ Constructor: Recibe el entorno de Odoo y obtiene credenciales encriptadas """
        self.env = env

        # Obtiene las credenciales desde la compañía activa (desencriptadas)
        company = self.env.company
        creds = company.get_dropbox_credentials()

        self.APP_KEY = creds['app_key']
        self.APP_SECRET = creds['app_secret']
        self.REFRESH_TOKEN = creds['refresh_token']

        self.refresh_access_token()

    def refresh_access_token(self):
        """ Renueva el access token usando el refresh token """
        try:
            _logger.info("🔄 Renovando access token desde Dropbox...")
            response = requests.post(
                "https://api.dropbox.com/oauth2/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.REFRESH_TOKEN,
                    "client_id": self.APP_KEY,
                    "client_secret": self.APP_SECRET,
                },
            )
            response.raise_for_status()
            token_data = response.json()
            self.ACCESS_TOKEN = token_data["access_token"]
            _logger.info("✅ Nuevo access token obtenido correctamente.")
        except Exception as e:
            _logger.error(f"❌ Error al renovar el token: {str(e)}")

    def upload_file(self, file_name, file_content):
        """ Sube un archivo a Dropbox """
        try:
            if not self.ACCESS_TOKEN:
                self.refresh_access_token()

            dbx = dropbox.Dropbox(self.ACCESS_TOKEN)

            file_bytes = base64.b64decode(file_content)
            dropbox_path = f"/{file_name}"

            _logger.info(f"📤 Subiendo archivo {file_name} a Dropbox...")
            dbx.files_upload(file_bytes, dropbox_path, mode=dropbox.files.WriteMode("overwrite"))
            _logger.info(f"✅ Archivo {file_name} subido correctamente.")
        except dropbox.exceptions.AuthError:
            _logger.warning("⚠️ Token expirado. Intentando renovar...")
            self.refresh_access_token()
            return self.upload_file(file_name, file_content)
        except Exception as e:
            _logger.error(f"❌ Error al subir archivo: {str(e)}")
            return None

class ExportExcelWizard(models.Model):
    _name = 'export.excel.wizard'
    _description = 'Generar y Enviar Excel por Correo'

    file_data = fields.Binary("Excel File", readonly=True)
    file_name = fields.Char("File Name")

    def generate_requisition_excel(self):
        """Genera un archivo Excel con las Requisiciones de Compra"""
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('Requisiciones')

        bold = workbook.add_format({'bold': True})

        encabezados = [
            'Número de Requisición', 'Fecha de Solicitud', 'Puesto',
            'Departamento Solicitante', 'Departamento Asignado',
            'Tipo de Solicitud', 'Moneda', 'Fecha de Desembolso',
            'Producto', 'Descripción', 'Cantidad', 'Unidad de Medida',
            'Placa', 'Cuenta Contable', 'Proveedor', 'Impuesto', 'Precio Unitario', 'Precio Total'
        ]

        for col, encabezado in enumerate(encabezados):
            worksheet.write(0, col, encabezado, bold)

        requisiciones = self.env['purchase.requisition'].search([])

        fila = 1
        for requisicion in requisiciones:
            for linea in requisicion.line_ids:
                worksheet.write(fila, 0, requisicion.name or '')
                worksheet.write(fila, 1, requisicion.request_date.strftime('%d/%m/%Y') if requisicion.request_date else '')
                worksheet.write(fila, 2, requisicion.job_position or '')
                worksheet.write(fila, 3, requisicion.department_id.name if requisicion.department_id else '')
                worksheet.write(fila, 4, requisicion.assigned_department_id.name if requisicion.assigned_department_id else '')
                worksheet.write(fila, 5, dict(requisicion._fields['request_type'].selection).get(requisicion.request_type, '') or '')
                worksheet.write(fila, 6, requisicion.currency_id.name if requisicion.currency_id else '')
                worksheet.write(fila, 7, requisicion.disbursement_date.strftime('%d/%m/%Y') if requisicion.disbursement_date else '')

                worksheet.write(fila, 8, linea.product_id.name if linea.product_id else '')
                worksheet.write(fila, 9, linea.name or '')
                worksheet.write(fila, 10, linea.product_qty)
                worksheet.write(fila, 11, linea.product_uom_id.name if linea.product_uom_id else '')
                worksheet.write(fila, 12, linea.placa_id.name if linea.placa_id else '')
                worksheet.write(fila, 13, linea.account_id.name if linea.account_id else '')
                worksheet.write(fila, 14, linea.partner_id.name if linea.partner_id else '')
                worksheet.write(fila, 15, linea.tax_id.name if linea.tax_id else '')
                worksheet.write(fila, 16, linea.unit_price)
                worksheet.write(fila, 17, linea.total_price)

                fila += 1

        workbook.close()
        output.seek(0)
        return base64.b64encode(output.read()), f"Requisiciones_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.xlsx"

    def generate_purchase_order_excel(self):
        """Genera un archivo Excel con las Órdenes de Compra del día actual"""
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('Órdenes de Compra')

        bold = workbook.add_format({'bold': True})

        encabezados = ['Número de Orden', 'Proveedor', 'Fecha de Orden', 'Estado', 'Subtotal', 'Moneda', 'Impuestos Totales', 'Monto Total', 'Fecha Esperada de Entrega', 'Comprador Responsable']

        for col, encabezado in enumerate(encabezados):
            worksheet.write(0, col, encabezado, bold)

        # Obtener órdenes de compra del día actual
        today = fields.Date.today()
        ordenes = self.env['purchase.order'].search([
            ('date_order', '>=', today),
            ('date_order', '<', today + timedelta(days=1))  # Solo las de hoy
        ])

        fila = 1
        for orden in ordenes:
            worksheet.write(fila, 0, orden.name or '')  # Número de Orden
            worksheet.write(fila, 1, orden.partner_id.name if orden.partner_id else '')  # Proveedor
            worksheet.write(fila, 2, orden.date_order.strftime('%d/%m/%Y') if orden.date_order else '')  # Fecha de Orden
            worksheet.write(fila, 3, orden.state or '')  # Estado
            worksheet.write(fila, 4, orden.amount_untaxed or 0.0)  # Subtotal
            worksheet.write(fila, 5, orden.currency_id.name if orden.currency_id else '')  # Moneda
            worksheet.write(fila, 6, orden.amount_tax or 0.0)  # Impuestos Totales
            worksheet.write(fila, 7, orden.amount_total or 0.0)  # Monto Total
            worksheet.write(fila, 8, orden.date_planned.strftime('%d/%m/%Y') if orden.date_planned else '')  # Fecha Esperada de Entrega
            worksheet.write(fila, 9, orden.user_id.name if orden.user_id else '')  # Comprador Responsable
            
            fila += 1  # Avanzar a la siguiente fila

        workbook.close()
        output.seek(0)

        # Convertir a base64 para adjuntar en Odoo
        file_content = base64.b64encode(output.read())
        file_name = f"Ordenes_Compra_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.xlsx"

        # Guardar archivo en el modelo para referencia
        self.write({
            'file_data': file_content,
            'file_name': file_name
        })

        return file_content, file_name

    def send_excel_by_email(self):
        """Genera los archivos Excel y los envía por correo electrónico"""
        file_content1, file_name1 = self.generate_requisition_excel()
        file_content2, file_name2 = self.generate_purchase_order_excel()

        dropbox_uploader = DropboxUploader()
        dropbox_uploader.upload_file(file_name1, file_content1)
        dropbox_uploader.upload_file(file_name2, file_content2)

        attachments = [(0, 0, {'name': file_name1, 'datas': file_content1, 'type': 'binary'}),
                       (0, 0, {'name': file_name2, 'datas': file_content2, 'type': 'binary'})]

        mail_values = {'subject': 'Reportes de Compra', 'body_html': '<p>Adjunto los reportes.</p>', 'email_to': 'alvarezk43@gmail.com', 'attachment_ids': attachments}
        mail = self.env['mail.mail'].create(mail_values)
        mail.send()
