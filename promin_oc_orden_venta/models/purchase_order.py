# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    promin_sale_order_id = fields.Many2one(
        'sale.order', string='Orden de venta', copy=False, index='btree_not_null', tracking=True,
        domain="[('company_id', '=', company_id)]",
        help='Orden de venta con la que se relaciona esta orden de compra (opcional).')
