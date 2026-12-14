# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Empleado único por operación',
    'version': '19.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Impide iniciar una operación si el empleado ya la está ejecutando en otra orden de fabricación',
    'description': """
Empleado único por operación
============================
Al pulsar «Inicio» en una operación de una orden de fabricación, revisa al empleado que inicia y a los empleados
asignados a la operación. Si alguno ya está ejecutando la misma operación (mismo nombre) en otra orden de fabricación,
muestra una alerta con la orden donde está ocupado y no deja iniciar hasta cambiar el empleado o pausar la otra operación.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['mrp_workorder', 'hr'],
    'data': [],
    'installable': True,
    'application': False,
}
