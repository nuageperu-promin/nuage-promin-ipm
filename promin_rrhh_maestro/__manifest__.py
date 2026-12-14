# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Maestro de personal',
    'version': '19.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Reporte «Maestro de personal» (Empleados → Reportes): datos del empleado, contrato vigente y bonos, con descarga en Excel',
    'description': """
Maestro de personal
===================
Empleados → Reportes → «Maestro de personal». Una fila por empleado con las columnas del modelo de RRHH de PROMIN:
ingreso, permanencia, cese, tipo de trabajador, documento, datos personales, área y cargo, remuneración, bonos
(encargatura, no remunerativo, objetivos comerciales), contrato vigente (modalidad, inicio y vencimiento),
encargatura y vencimiento del período de prueba. Se ve en pantalla y se descarga en Excel con el mismo orden de columnas.
Agrega el catálogo «Tipo de trabajador» (Configuración de Contratos) y el campo en la ficha del empleado.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['hr', 'promin_rrhh_contratos'],
    'data': [
        'security/ir.model.access.csv',
        'views/maestro_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
