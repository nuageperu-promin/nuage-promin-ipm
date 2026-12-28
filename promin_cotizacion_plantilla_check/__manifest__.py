# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - ¿Usa plantilla de cotización?',
    'version': '19.0.1.0.0',
    'category': 'Sales',
    'summary': 'Check que decide si la cotización usa plantilla; solo entonces se solicita la plantilla',
    'description': """
¿Usa plantilla de cotización?
=============================
* Check «Usa plantilla de cotización» en la cotización, desmarcado por defecto.
* El campo «Plantilla de cotización» solo aparece si el check está marcado.
* Al desmarcar el check se quita la plantilla.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['sale_management'],
    'data': [
        'views/sale_order_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
