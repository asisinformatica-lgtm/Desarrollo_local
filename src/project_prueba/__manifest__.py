# -*- coding: utf-8 -*-
{
    'name': 'Project_prueba',
    'version': '1.6.3',
    'summary': """ Project_prueba Summary """,
    'author': 'Kevin',
    'website': 'Example.com',
    'category': 'Uncategorized',
    'depends': ['base', 'sale_management', 'fleet', 'purchase', 'hr_expense', 'project'], 
     'data' : [
        'views/purchase_order.xml',
        'views/campo_asignado.xml',
        'views/fleet_vehicle.xml',
        'views/fleet_vehicle_menu.xml',
        'views/fleet_vehicle_filtro.xml',
        'views/fleet_vehicle_services.xml',
        'security/ir.model.access.csv',
        'views/cron_update_services.xml',
        'views/fleet_odoometro_general.xml',
        'views/expense_placa.xml',
        'views/piloto_project.xml',
        'views/cron_example.xml',
        'views/cron_tipo_de_cambio.xml',
        'views/tabla_example.xml',
        'report/reporte_purchase_order.xml',
        'report/reporte_empleado_info.xml',
        'report/empleado_reporte_accion.xml'
       
    ],
     
     'assets': {
    'web.assets_backend': [
        'project_prueba/static/img/logo1.jpeg',
        'project_prueba/static/img/logo2.jpeg',
    ],
},

    'application': True,
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
