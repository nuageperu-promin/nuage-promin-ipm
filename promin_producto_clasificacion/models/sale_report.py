# -*- coding: utf-8 -*-
from odoo import fields, models

from .product_template import TIPOS_INVENTARIO


class SaleReport(models.Model):
    _inherit = 'sale.report'

    promin_tipo_inventario = fields.Selection(TIPOS_INVENTARIO, string='Tipo de Inventario', readonly=True)
    promin_marca_id = fields.Many2one('promin.marca', string='Marca', readonly=True)

    def _select_additional_fields(self):
        res = super()._select_additional_fields()
        res['promin_tipo_inventario'] = 't.promin_tipo_inventario'
        res['promin_marca_id'] = 't.promin_marca_id'
        return res

    def _group_by_sale(self):
        return super()._group_by_sale() + """,
            t.promin_tipo_inventario,
            t.promin_marca_id"""
