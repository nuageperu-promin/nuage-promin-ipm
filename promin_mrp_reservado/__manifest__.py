# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Orden de fabricación: Reservado / Consumido',
    'version': '19.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'En los componentes de la orden de fabricación la columna dice Reservado hasta que inicia la fabricación y Consumido después',
    'description': """
Orden de fabricación: Reservado / Consumido
===========================================
Odoo usa una sola columna («Consumido») para la cantidad reservada y la consumida.
Mientras la orden está en Borrador o Confirmada (sin iniciar) la columna se muestra
como «Reservado». Desde que la fabricación empieza (En progreso, Por cerrar, Hecho)
vuelve a mostrarse como «Consumido». No cambia ninguna cantidad ni ningún cálculo.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['mrp'],
    'data': [
        'views/mrp_production_views.xml',
    ],
    'installable': True,
    'application': False,
}
