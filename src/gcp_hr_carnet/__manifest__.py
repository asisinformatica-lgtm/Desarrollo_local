{
    'name': 'GCP – Carnet Digital de Empleados',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Carnet con código de barras y envío por WhatsApp',
    'author': 'Grupo Caribbean Port',
    'depends': ['hr','web'],
    'data': [
        'data/carnet_sequence.xml',
        'views/hr_employee_view.xml',
        'report/employee_carnet_report.xml',
    ],
    'installable': True,
    'application': False,
}
