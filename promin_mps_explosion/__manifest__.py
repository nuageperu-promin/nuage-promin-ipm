# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Explosión de materiales del Programa maestro de producción',
    'version': '19.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Explosión de Materiales: por mes y año, necesidad de materiales del Programa maestro de producción, existencia actual y cantidad a reabastecer',
    'description': """
Explosión de Materiales
=======================
Pide mes y año, toma de cada producto del Programa maestro de producción (MPS) la cantidad de la fila
«Reabastecimiento» de ese mes y la explota con la lista de materiales elegida en el MPS. Resume por material:
cantidad necesaria, existencia actual y cantidad a reabastecer (necesidad menos existencia, sin bajar de cero).
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['mrp', 'mrp_mps'],
    'data': [
        'security/ir.model.access.csv',
        'views/explosion_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
