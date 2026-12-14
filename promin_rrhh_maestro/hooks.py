# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC


def post_init_hook(env):
    """Crea «Maestro de personal» en Empleados → Reportes, sin depender de ids de menú de Odoo.

    Si no encuentra el menú «Reportes» lo deja directamente bajo Empleados.
    """
    accion = env.ref('promin_rrhh_maestro.action_promin_maestro_wizard')
    Menu = env['ir.ui.menu']
    if Menu.search_count([('action', '=', 'ir.actions.act_window,%d' % accion.id)]):
        return
    raiz = env.ref('hr.menu_hr_root', raise_if_not_found=False)
    padre = False
    if raiz:
        padre = Menu.search([('parent_id', '=', raiz.id), '|', ('name', 'ilike', 'Reportes'),
                             ('name', 'ilike', 'Reporting')], limit=1) or raiz
    menu = Menu.create({
        'name': 'Maestro de personal',
        'parent_id': padre.id if padre else False,
        'action': 'ir.actions.act_window,%d' % accion.id,
        'sequence': 20,
    })
    # Con id externo, el menú se elimina al desinstalar el módulo.
    env['ir.model.data'].create({'module': 'promin_rrhh_maestro', 'name': 'menu_promin_maestro_personal',
                                 'model': 'ir.ui.menu', 'res_id': menu.id, 'noupdate': True})
