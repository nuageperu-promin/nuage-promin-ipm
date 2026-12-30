# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Reabastecimiento: pronóstico separado de fabricación',
    'version': '19.0.1.2.0',
    'category': 'Inventory',
    'summary': 'En Reabastecimiento separa del Pronóstico lo que consumen las órdenes de fabricación',
    'description': """
Reabastecimiento: pronóstico separado de fabricación
====================================================
Inventario → Operaciones → Reabastecimiento.

Agrega dos columnas junto al Pronóstico, sin cambiar el cálculo original:
* Consumo en fabricación: cantidad que piden las órdenes de fabricación abiertas
  (componentes) dentro del horizonte del reabastecimiento.
* Pronóstico sin fabricación: el pronóstico sin contar ese consumo (ventas, compras y
  demás operaciones habituales).
* Orden de fabricación y Órdenes de venta: a qué órdenes pertenece la necesidad, para priorizar qué comprar.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['stock', 'mrp', 'sale_stock'],
    'data': [
        'views/orderpoint_views.xml',
        'views/orderpoint_search_views.xml',
    ],
    'installable': True,
    'application': False,
}
