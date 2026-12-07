# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Reporte OTIF de proveedores',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Purchase',
    'summary': 'Reporte OTIF (entregas a tiempo) por proveedor y por evaluación, con recepciones del período, a tiempo y % a tiempo',
    'description': """
Reporte OTIF de proveedores
===========================
Compras → Reportes → «OTIF de proveedores».

Toma las evaluaciones de proveedores del rango de fechas y muestra los datos de su pestaña «Entregas»:
recepciones del período, recepciones a tiempo y % a tiempo. Dos vistas: resumen por proveedor (con el
OTIF ponderado por recepciones y la comparación con la meta) y detalle por evaluación. Se exporta a Excel.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['purchase', 'nuage_vendor_evaluation'],
    'data': [
        'security/ir.model.access.csv',
        'views/otif_views.xml',
    ],
    'installable': True,
    'application': False,
}
