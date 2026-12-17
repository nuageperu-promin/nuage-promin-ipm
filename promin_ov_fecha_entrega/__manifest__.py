{
    'name': 'PROMIN - Fecha de entrega por ítem en la orden de venta',
    'version': '19.0.1.0.0',
    'summary': 'Al confirmar la cotización pide la fecha de entrega de cada ítem; la orden de venta muestra fechas en lugar de días',
    'author': 'Nuage Peru SAC',
    'license': 'LGPL-3',
    'category': 'Sales/Sales',
    'depends': ['sale', 'sale_stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/wizard_views.xml',
    ],
    'installable': True,
    'application': False,
}
