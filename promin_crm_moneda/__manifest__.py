# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Moneda en la oportunidad de CRM',
    'version': '19.0.1.0.3',
    'category': 'Sales/CRM',
    'summary': 'La oportunidad tiene su propia moneda, sin valor por defecto, y la cotización la hereda',
    'description': """
Moneda en la oportunidad
========================
* Campo «Moneda» junto al Ingreso esperado, vacío al crear la oportunidad.
* Es obligatoria cuando hay un ingreso esperado mayor a 0.
* «Nueva cotización» usa la lista de precios de esa moneda, si existe.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['crm', 'sale_crm'],
    'data': [
        'views/crm_lead_views.xml',
    ],
    'installable': True,
    'application': False,
}
