# -*- coding: utf-8 -*-
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Cotizaciones abiertas sin contactos: se cargan los contactos del cliente (se pueden quitar a mano)."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    ordenes = env['sale.order'].search([('state', 'in', ('draft', 'sent')), ('promin_contacto_ids', '=', False)])
    for orden in ordenes:
        contactos = orden._promin_contactos_por_defecto()
        if contactos:
            orden.promin_contacto_ids = contactos
