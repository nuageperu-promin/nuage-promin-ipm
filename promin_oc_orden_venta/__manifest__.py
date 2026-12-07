# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Orden de venta en la orden de compra',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Purchase',
    'summary': 'Campo opcional «Orden de venta» en la cabecera de la orden de compra para relacionarla con las órdenes de venta',
    'description': """
Orden de venta en la orden de compra
====================================
Campo opcional «Orden de venta» en la cabecera de la orden de compra (debajo de la referencia del
proveedor), con búsqueda, filtros (con / sin orden de venta), columna en las listas y registro en el chatter.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['purchase', 'sale'],
    'data': [
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': False,
}
