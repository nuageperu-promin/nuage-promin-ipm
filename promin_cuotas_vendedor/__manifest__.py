# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Cuotas y avance de venta por vendedor',
    'version': '19.0.1.0.1',
    'category': 'Sales',
    'summary': 'Cuota anual por vendedor y reporte de avance de venta (US$) contra la cuota',
    'description': """
Cuotas de venta por vendedor y reporte de avance
================================================
* Tabla de cuotas anuales por vendedor (en US$); la cuota mensual es la anual entre 12.
* Reporte «Avance de venta por vendedor»: cuota anual, cuota por mes, cuota a la fecha,
  venta acumulada (pedidos o facturado) en US$, % de avance y venta por mes, con fila de totales.
* Usa los pedidos confirmados del módulo Tableros Gerenciales (US$ al tipo de cambio de la fecha
  del pedido; excluye empresas relacionadas por defecto).
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['sales_team', 'promin_tableros_gerencia'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/cuota_vendedor_views.xml',
        'wizard/avance_wizard_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': False,
}
