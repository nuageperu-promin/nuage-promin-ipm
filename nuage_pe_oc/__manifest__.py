# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'Órdenes de compra (PROMIN)',
    'summary': 'Formato PDF de orden de compra local e importación, con numeración por tipo (PMA, PMC, PMI, PML, PMS, PMT, SRV)',
    'description': """
Órdenes de compra con el formato de PROMIN
==========================================
* Tipo de OC en una tabla administrable (Compras → Configuración → Tipos de OC): código, descripción y correlativo propio.
* Dos formatos PDF independientes del tipo: Local e Importación.
* Notas y leyendas fijas editables por compañía.
""",
    'version': '19.0.2.1.0',
    'author': 'NUAGE PERU SAC',
    'license': 'LGPL-3',
    'category': 'Inventory/Purchase',
    'depends': ['purchase'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/oc_tipo_data.xml',
        'views/oc_tipo_views.xml',
        'views/res_company_views.xml',
        'views/purchase_order_views.xml',
        'views/purchase_report_views.xml',
        'report/oc_report.xml',
    ],
    'installable': True,
    'application': False,
}
