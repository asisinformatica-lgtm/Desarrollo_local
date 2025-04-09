from odoo import models, fields

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    requisition_id = fields.Many2one('purchase.requisition', string='Requisición de Compra', ondelete='set null')
    order_line = fields.One2many('purchase.order.line', 'order_id', string='Líneas de Pedido')

    
