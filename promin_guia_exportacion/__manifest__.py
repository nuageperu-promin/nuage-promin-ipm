# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Guía de Exportación',
    'summary': 'Formato «Guía de Exportación (PROMIN)», motivo según incoterm (EXW = Otros, resto = Exportación) '
               'y DAM obligatoria antes de emitir la guía de exportación',
    'version': '19.0.1.0.1',
    'author': 'NUAGE PERU SAC',
    'license': 'LGPL-3',
    'category': 'Inventory/Localizations',
    'depends': ['stock', 'sale_stock', 'solse_pe_cpe_guias', 'nuage_pe_guia_pdf'],
    'data': [
        'views/product_views.xml',
        'views/stock_picking_views.xml',
        'report/guia_exportacion_report.xml',
    ],
    'installable': True,
    'application': False,
}
