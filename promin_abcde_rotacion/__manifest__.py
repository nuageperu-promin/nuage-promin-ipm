# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Clasificación ABCDE automática por rotación',
    'version': '19.0.1.2.0',
    'category': 'Inventory',
    'summary': 'Actualiza automáticamente el Tipo de Inventario (A-E) según los meses con salida por venta (12 meses para A-C, 18 para D-E)',
    'description': """
Clasificación ABCDE automática
==============================
Regla entregada por PROMIN (rotación = meses en los que el producto tuvo salida por venta):

* A: 6 o más meses con movimiento en los últimos 12 meses
* B: 4 a 5 meses en los últimos 12
* C: 2 a 3 meses en los últimos 12
* D: solo 1 mes con movimiento en los últimos 18
* E: sin movimiento en más de 18 meses

Actualiza el campo «Tipo de Inventario» del producto. Se ejecuta automáticamente
una vez por semana (lunes 7:00) y también a demanda. Cada corrida deja un registro con los productos
cuyo tipo cambió. Los parámetros (ventana, umbrales, tipo de movimiento) se configuran
por compañía. Un producto puede excluirse del cálculo automático.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['stock', 'promin_producto_clasificacion'],
    'data': [
        'security/ir.model.access.csv',
        'data/cron.xml',
        'views/res_company_views.xml',
        'views/product_template_views.xml',
        'views/corrida_views.xml',
    ],
    'installable': True,
    'application': False,
}
