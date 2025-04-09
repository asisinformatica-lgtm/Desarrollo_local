{
    'name': 'Requisición',
    'version': '1.0',
    'summary': 'Un módulo para requesiciones de compra',
    'description': 'Este es un módulo de prueba que incluye un modelo con nombre y descripción.',
    'author': 'Kevin Alvarez',
    'depends': ['base', 'purchase', 'hr_expense', 'fleet'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/ir_sequence_data.xml',
        'views/purchase_requisition_views.xml',
        'views/email_template_purchase_requesition.xml',
        'views/purchase_requisition_template.xml',
        'views/purchase_order_views.xml',
        'views/purchase_requisition_template.xml',
        'views/cron.xml',
        'views/hr_expense_views_transport.xml',
        'views/res_company_views.xml',
        'views/db_config_logger_view.xml',
        'views/project_task_kanban_confirm_view.xml'
    ],


    'assets': {
        'web.assets_backend': [
            'requisicion_purchase/static/src/js/custom_confirmation_dialog.js', 
            'requisicion_purchase/static/src/js/kanban_renderer_patch.js',
            'requisicion_purchase/static/src/xml/custom_confirmation_dialog.xml',
        ],
        
     
    },

    

    'installable': True,
    'application': True,
}
