from odoo import models, fields

class PruebaModelo(models.Model):
    _name = 'prueba.modelo'
    _description = 'Modelo de Prueba'

    nombre = fields.Char(string='Nombre', required=True)
    descripcion = fields.Text(string='Descripción')