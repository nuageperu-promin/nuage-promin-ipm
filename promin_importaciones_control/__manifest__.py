# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Control de importaciones',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Purchase',
    'summary': 'Reporte de órdenes de compra de importación con sus gastos (flete, aduanas, agente, etc.) tomados de los costos en destino',
    'description': """
Control de importaciones
========================
Compras → Reportes → «Control de importaciones».

Toma las órdenes de compra de importación (tipo de OC «Importación», PMI) y muestra, por cada una, el
valor de la mercadería y todos los gastos asociados: los conceptos de los costos en destino
(landed costs) aplicados a sus recepciones, como flete, aduanas, agente de aduanas o seguro. Se ve como
pivote (una fila por OC y una columna por concepto) o como lista de detalle, y se exporta a Excel.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['purchase', 'purchase_stock', 'stock_landed_costs', 'nuage_pe_oc'],
    'data': [
        'security/ir.model.access.csv',
        'views/importacion_reporte_views.xml',
    ],
    'installable': True,
    'application': False,
}
