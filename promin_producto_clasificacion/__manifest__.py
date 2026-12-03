# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Clasificación de productos (Tipo de Inventario y Marca)',
    'version': '19.0.1.1.0',
    'category': 'Sales',
    'summary': 'Tipo de Inventario (A-E) y Marca en el producto, con agrupación en análisis de ventas y compras',
    'description': """
Clasificación de productos PROMIN
=================================
* Campo «Tipo de Inventario» (A, B, C, D, E) en la ficha del producto (Información general).
* Tabla administrable de «Marcas» (Ventas → Configuración → Marcas) y campo «Marca» en el producto.
* Ambos campos se pueden filtrar y agrupar en la lista de productos, en el Análisis de ventas
  (ventas por línea de producto contra clasificación) y en el Análisis de compras.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['sale', 'purchase'],
    'data': [
        'security/ir.model.access.csv',
        'data/marca_data.xml',
        'views/marca_views.xml',
        'views/caracteristica_views.xml',
        'views/product_template_views.xml',
        'views/report_views.xml',
    ],
    'installable': True,
    'application': False,
}
