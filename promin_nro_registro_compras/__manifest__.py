# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Nº Registro de compras',
    'version': '19.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Número de registro automático (AAAAMM + correlativo) al contabilizar facturas de proveedor',
    'description': """
Nº Registro de compras
======================
Al contabilizar una factura (o nota de crédito) de proveedor se asigna un «Nº Registro»:
año, mes de registro y correlativo de 4 dígitos (ej. 2026120196). El correlativo reinicia
cada mes. Se puede indicar desde dónde continuar la numeración en Contabilidad → Configuración.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['account'],
    'data': [
        'views/account_move_views.xml',
    ],
    'installable': True,
    'application': False,
}
