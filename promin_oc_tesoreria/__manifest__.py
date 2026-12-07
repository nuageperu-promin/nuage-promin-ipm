# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Envío de la orden de compra a Tesorería',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Purchase',
    'summary': 'Botón «Envío a Tesorería» en la orden de compra: guarda la fecha en el campo Tesorería, la deja en el chatter y la muestra en la lista de órdenes',
    'description': """
Envío a Tesorería
=================
En la orden de compra confirmada, el botón «Envío a Tesorería» guarda la fecha y hora del envío en el
campo «Tesorería», registra el envío en el chatter (quién y cuándo) y la lista de órdenes de compra
muestra la columna «Tesorería». Filtros: enviadas y pendientes de enviar a Tesorería.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['purchase'],
    'data': [
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': False,
}
