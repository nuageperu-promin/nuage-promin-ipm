{
    'name': 'PROMIN - Tableros Gerenciales',
    'version': '19.0.0.6.0',
    'category': 'Sales',
    'summary': 'Reportes gerenciales en USD: pedidos, pedidos vs facturación y pendientes por atender',
    'description': """
Prototipo del Módulo de Tableros (Anexo B, 14.4).

* Vista consolidada a nivel de línea de pedido, en USD al tipo de cambio de la fecha del pedido.
* Excluye empresas relacionadas (marca en el cliente) con un filtro activado por defecto.
* Pedidos por línea, sector, vendedor y cliente; pedidos vs facturación; pendientes por atender
  con tramos de 20K y 50K.
* Comparativo de pedidos año contra año por línea y sector (crecimiento, % y participación).
* Matriz consolidada de pedidos (hoja DATA PRINCIPAL del Excel de Gerencia), fase 1.
* Inventario ABC valorizado en US$ por familia/subfamilia y tipo de inventario (A-E).
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['sale', 'sales_team', 'account', 'purchase', 'sale_margin', 'stock',
                'promin_producto_clasificacion', 'promin_cliente_clasificacion'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/res_partner_views.xml',
        'views/tablero_pedido_views.xml',
        'views/tablero_inventario_views.xml',
        'views/tablero_matriz_views.xml',
        'views/tablero_comparativo_views.xml',
        'views/menu.xml',
    ],
    'application': True,
    'installable': True,
}
