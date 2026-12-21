{
    'name': 'PROMIN - Formato de cotización',
    'version': '19.0.1.4.0',
    'summary': 'Reporte «Cotización PROMIN» en A4 horizontal, con el formato de Proveedores Mineros (cabecera, cliente, tabla de 11 columnas, condiciones y cuentas)',
    'author': 'Nuage Peru SAC',
    'license': 'LGPL-3',
    'category': 'Sales/Sales',
    'depends': ['sale', 'sale_stock', 'promin_cotizacion_lista_materiales'],
    'data': [
        'security/ir.model.access.csv',
        'views/ficha_tecnica_views.xml',
        'views/sale_order_views.xml',
        'report/report_cotizacion_promin.xml',
    ],
    'installable': True,
    'application': False,
}
