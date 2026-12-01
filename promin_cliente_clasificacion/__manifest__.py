# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Clasificación de clientes (Zona y Sector)',
    'version': '19.0.1.0.0',
    'category': 'Sales',
    'summary': 'Zona y Sector en el contacto, con agrupación en el análisis de ventas',
    'description': """
Clasificación de clientes PROMIN
================================
* Campos en el contacto: Zona y Sector.
* Cada uno es una tabla administrable (Ventas → Configuración).
* Filtros y agrupaciones en Contactos y, para Zona y Sector,
  también en el Análisis de ventas.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['sale'],
    'data': [
        'security/ir.model.access.csv',
        'data/clasificacion_data.xml',
        'views/clasificacion_views.xml',
        'views/res_partner_views.xml',
        'views/sale_report_views.xml',
    ],
    'installable': True,
    'application': False,
}
