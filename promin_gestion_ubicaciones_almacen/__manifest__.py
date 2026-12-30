# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Gestión de ubicaciones de almacén',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Zona, columna y nivel por ubicación y mapa de ocupación (cuadrícula) de los almacenes',
    'description': """
Gestión de ubicaciones de almacén (fase 1)
==========================================
* Campos Zona, Columna y Nivel en cada ubicación, completados desde el código de barras (ej. 352-Z1-39-C).
* Reporte «Mapa de ubicaciones»: cuadrícula columna x nivel con stock, productos y ocupación.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['stock'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/stock_location_views.xml',
        'views/ubicacion_mapa_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
