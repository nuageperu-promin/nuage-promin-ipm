# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Kardex por producto',
    'version': '19.0.1.2.0',
    'category': 'Inventory',
    'summary': 'Kardex por producto con documento, fecha, tipo de movimiento, cliente/proveedor, referencia, guía de remisión, factura, ingresos, salidas y stock acumulado',
    'description': """
Kardex por producto
===================
Inventario → Reportes → Kardex por producto.

Se elige producto, almacén (opcional) y rango de fechas. Muestra el stock anterior y cada
movimiento con número de documento (nota de ingreso/salida), fecha, tipo de movimiento,
cliente o proveedor, referencia (OC y pedido de venta), guía de remisión, factura, lote/carrete, ingresos,
salidas y stock acumulado. Se puede exportar a Excel o imprimir en PDF.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['stock', 'purchase_stock', 'sale_stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/kardex_views.xml',
        'report/kardex_report.xml',
    ],
    'installable': True,
    'application': False,
}
