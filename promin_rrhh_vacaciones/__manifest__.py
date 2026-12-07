# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Consolidado de Vacaciones',
    'version': '19.0.1.0.0',
    'category': 'Human Resources/Time Off',
    'summary': 'Reporte de vacaciones por empleado y periodo anual (saldo anterior, salidas, días gozados y pendientes) con exportación a Excel',
    'description': """
Consolidado de Vacaciones
=================
Vacaciones → Reportes → «Consolidado de Vacaciones».

Reproduce la hoja «VACACIONES» de RRHH: por empleado y por periodo anual muestra el saldo anterior,
el periodo (inicio y fin), cada salida de vacaciones (fecha de salida y fecha de ingreso), los días
gozados y los días pendientes. Se arma con las asignaciones y las solicitudes aprobadas del tipo de
permiso de vacaciones. Se puede ver en pantalla o exportar a Excel con el mismo diseño.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['hr_holidays'],
    'data': [
        'security/ir.model.access.csv',
        'views/vacaciones_reporte_views.xml',
    ],
    'installable': True,
    'application': False,
}
