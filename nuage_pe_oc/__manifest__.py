# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'Órdenes de compra (PROMIN)',
    'summary': 'Formato PDF de orden de compra local e importación, con numeración por tipo (PMA, PMC, PMI, PML, PMS, PMT, SRV)',
    'description': """
Órdenes de compra con el formato de PROMIN
==========================================
* Tipo de OC en una tabla administrable (Compras → Configuración → Tipos de OC): código, descripción y correlativo propio.
* Vía de embarque (Marítimo, Aéreo...) en una tabla administrable (Compras → Configuración → Vías de embarque).
* Dos formatos PDF independientes del tipo: Local e Importación.
* Notas y leyendas fijas editables por compañía.
""",
    'version': '19.0.2.2.0',
    'author': 'NUAGE PERU SAC',
    'license': 'LGPL-3',
    'category': 'Inventory/Purchase',
    'depends': ['purchase', 'purchase_stock'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/oc_tipo_data.xml',
        'data/oc_via_embarque_data.xml',
        'views/oc_tipo_views.xml',
        'views/oc_via_embarque_views.xml',
        'views/res_company_views.xml',
        'views/purchase_order_views.xml',
        'views/purchase_report_views.xml',
        'report/oc_report.xml',
    ],
    'installable': True,
    'application': False,
}
