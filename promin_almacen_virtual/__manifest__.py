# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Almacenes virtuales y stock por almacén',
    'version': '19.0.1.0.0',
    'category': 'Inventory',
    'summary': 'Marca almacenes virtuales (aduanero, Miami, tránsito) con días de disponibilidad y muestra el stock por almacén a Comercial',
    'description': """
Almacenes virtuales
===================
* En la ficha del almacén: «Almacén virtual (no mueve Kardex)» y «Días estimados para disponer».
* Al instalar marca como virtuales los almacenes ADUA (3 días), MIAM (12) y TRANS (45) si existen.
* Reporte «Stock por almacén» (Ventas → Reportes e Inventario → Reportes): cantidad y disponible por
  producto y almacén, con el plazo estimado para disponer (Inmediato o N días).
* Si existe promin_kardex, el Kardex de «todos los almacenes» excluye los virtuales.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['stock', 'sale'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/stock_warehouse_views.xml',
        'views/stock_almacen_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
