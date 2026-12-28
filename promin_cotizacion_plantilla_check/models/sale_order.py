# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    promin_usa_plantilla = fields.Boolean(
        string='Usa plantilla de cotización', default=False, copy=True,
        help='Marque esta casilla si la cotización usará una plantilla de cotización. '
             'Si no se marca, la plantilla no se solicita.')

    @api.depends('company_id', 'promin_usa_plantilla')
    def _compute_sale_order_template_id(self):
        super()._compute_sale_order_template_id()
        for order in self:
            if not order.promin_usa_plantilla and order.sale_order_template_id:
                order.sale_order_template_id = False
