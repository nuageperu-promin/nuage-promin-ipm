# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Transferencia de componentes a producción',
    'version': '19.0.1.1.0',
    'category': 'Manufacturing',
    'summary': 'Al confirmar una orden de fabricación crea una transferencia interna de los componentes al stock de producción',
    'description': """
Transferencia de componentes a producción
=========================================
En la ficha del almacén se indica la ubicación de Existencias de producción (otro almacén). Al confirmar
una orden de fabricación de ese almacén:
* Se crea una transferencia interna de los componentes: Stock del almacén → Existencias de producción.
* La orden toma los componentes de las Existencias de producción y los reserva cuando la transferencia se valida.
* Abastecimiento valida lo que puede atender; lo demás queda pendiente.
* Si se cancela la orden, se cancela la transferencia que no se haya validado.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['mrp'],
    'data': [
        'security/security.xml',
        'views/stock_warehouse_views.xml',
        'views/mrp_production_views.xml',
    ],
    'installable': True,
    'application': False,
}
