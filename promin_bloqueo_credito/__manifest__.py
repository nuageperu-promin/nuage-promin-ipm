{
    'name': 'PROMIN - Bloqueo de ventas y compras por límite de crédito',
    'version': '19.0.2.0.0',
    'summary': 'Bloquea órdenes de venta y cotizaciones/órdenes de compra al llegar al límite de crédito, con líneas separadas en S/ y US$',
    'author': 'Nuage Peru SAC',
    'license': 'LGPL-3',
    'category': 'Sales/Sales',
    'depends': ['sale', 'purchase', 'account'],
    'data': [
        'views/res_partner_views.xml',
        'views/sale_order_views.xml',
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': False,
}
