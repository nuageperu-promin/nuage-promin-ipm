# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Orden de venta y orden de fabricación en la lista de compras',
    'version': '19.0.1.0.2',
    'category': 'Inventory/Purchase',
    'summary': 'Columnas separadas «Orden de venta» y «Orden de fabricación» en la lista de órdenes de compra',
    'description': """
Orden de venta y orden de fabricación en la lista de compras
============================================================
La columna estándar «Origen» muestra una cosa u otra. Este módulo agrega dos columnas separadas,
«Orden de venta» y «Orden de fabricación», que muestran ambas cuando están disponibles.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['purchase_stock', 'mrp', 'promin_oc_orden_venta'],
    'data': [
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': False,
}
