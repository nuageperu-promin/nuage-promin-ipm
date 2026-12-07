# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
{
    'name': 'PROMIN - Historial de contratos',
    'version': '19.0.1.3.0',
    'category': 'Human Resources',
    'summary': 'Historial de contratos y adendas por empleado, con remuneración, bono, alertas de vencimiento y publicación en el Portal',
    'description': """
Historial de contratos y adendas del personal (trazabilidad de renovaciones y remuneraciones).

* Cada contrato o adenda es un registro: tipo, modalidad (tabla administrable en Configuración), inicio, vencimiento, remuneración, bono y PDF firmado.
* Pestaña «Contratos» en la ficha del empleado y datos del contrato vigente.
* Alertas de vencimiento: crea una actividad para el responsable cuando faltan N días (parámetro por compañía).
* Bonos por empleado (encargatura, no remunerativo, objetivos comerciales) con vigencia y aviso de vencimiento de encargaturas.
* Publicación del contrato en el Portal del Empleado con un clic.
""",
    'author': 'NUAGE PERU SAC',
    'website': 'https://www.nuage.pe',
    'license': 'LGPL-3',
    'depends': ['hr', 'mail', 'promin_portal_empleado'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'data/cron.xml',
        'data/bono_tipo_data.xml',
        'data/modalidad_data.xml',
        'views/res_company_views.xml',
        'views/modalidad_views.xml',
        'views/contrato_views.xml',
        'views/bono_views.xml',
        'views/hr_employee_views.xml',
        'views/menus.xml',
    ],
    'installable': True,
    'application': False,
}
