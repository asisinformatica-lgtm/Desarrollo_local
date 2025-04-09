{
    'name': 'Módulo de Prueba',
    'version': '1.0',
    'summary': 'Un módulo de prueba para Odoo 16',
    'description': 'Este es un módulo de prueba que incluye un modelo con nombre y descripción.',
    'author': 'Alexis Juarez',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/prueba_views.xml',
    ],
    'installable': True,
    'application': True,
}