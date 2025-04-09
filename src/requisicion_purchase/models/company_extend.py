from odoo import models, fields
from cryptography.fernet import Fernet
from odoo.tools import config
import logging
_logger = logging.getLogger(__name__)


# Pegá tu clave aquí (la misma que generaste con Fernet.generate_key())
FERNET_KEY = b'awQZtvgX6jqbk2YLY_iNE5Vn0gaQvHkTb2sR7CK3-_s='  # ← REEMPLAZALA por la tuya
fernet = Fernet(FERNET_KEY)

class ResCompany(models.Model):
    _inherit = 'res.company'

    dropbox_app_key_enc = fields.Char("Dropbox App Key (Encriptada)")
    dropbox_app_secret_enc = fields.Char("Dropbox App Secret (Encriptada)")
    dropbox_refresh_token_enc = fields.Char("Dropbox Refresh Token (Encriptado)")

    def set_dropbox_credentials(self, app_key, app_secret, refresh_token):
        self.ensure_one()
        self.dropbox_app_key_enc = fernet.encrypt(app_key.encode()).decode()
        self.dropbox_app_secret_enc = fernet.encrypt(app_secret.encode()).decode()
        self.dropbox_refresh_token_enc = fernet.encrypt(refresh_token.encode()).decode()

    def get_dropbox_credentials(self):
        self.ensure_one()
        return {
            'app_key': fernet.decrypt(self.dropbox_app_key_enc.encode()).decode() if self.dropbox_app_key_enc else '',
            'app_secret': fernet.decrypt(self.dropbox_app_secret_enc.encode()).decode() if self.dropbox_app_secret_enc else '',
            'refresh_token': fernet.decrypt(self.dropbox_refresh_token_enc.encode()).decode() if self.dropbox_refresh_token_enc else '',
        }

    def action_log_config(self):
            """ Muestra en el log la configuración del archivo odoo.conf"""
            db_host = config.get('db_host')
            db_port = config.get('db_port')
            db_user = config.get('db_user')
            db_password = config.get('db_password')

            _logger.info("🔐 Configuración desde odoo.conf:")
            _logger.info(f"🖥️  Host: {db_host}")
            _logger.info(f"📡 Puerto: {db_port}")
            _logger.info(f"👤 Usuario: {db_user}")
            _logger.info(f"🔑 Contraseña: {db_password}") 

