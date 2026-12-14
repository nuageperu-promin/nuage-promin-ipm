# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC


def post_init_hook(env):
    """Crea el menú «Explosión de Materiales» en Manufactura → Planeación, sin depender de ids de menú del Enterprise.

    Si no encuentra el menú «Planeación» lo deja directamente bajo Manufactura.
    """
    accion = env.ref('promin_mps_explosion.action_promin_mps_explosion_wizard')
    Menu = env['ir.ui.menu']
    if Menu.search_count([('action', '=', 'ir.actions.act_window,%d' % accion.id)]):
        return
    raiz = env.ref('mrp.menu_mrp_root', raise_if_not_found=False)
    if not raiz:
        raiz = Menu.search([('parent_id', '=', False), ('name', 'ilike', 'Manufactur')], limit=1)
    padre = False
    if raiz:
        padre = Menu.search([('parent_id', '=', raiz.id), '|', ('name', 'ilike', 'Planea'),
                             ('name', 'ilike', 'Planning')], limit=1) or raiz
    Menu.create({
        'name': 'Explosión de Materiales',
        'parent_id': padre.id if padre else False,
        'action': 'ir.actions.act_window,%d' % accion.id,
        'sequence': 60,
    })
