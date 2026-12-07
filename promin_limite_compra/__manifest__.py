# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Límites de compra por comprador',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Purchase',
    'summary': 'Límite de monto de compra en S/ y US$ por comprador; el sistema no deja confirmar una orden de compra que lo supere',
    'description': """
Límites de compra por comprador
===============================
Compras → Configuración → «Límites por comprador».

Para cada comprador se define el monto máximo de una orden de compra en soles y en dólares. Si el
comprador intenta confirmar una orden por un monto mayor, el sistema no lo permite y avisa que está
fuera del monto permitido. En la orden, mientras está en borrador, se muestra un aviso cuando el
monto supera el límite.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['purchase'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/limite_views.xml',
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': False,
}
