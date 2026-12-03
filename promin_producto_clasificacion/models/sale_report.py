# -*- coding: utf-8 -*-
from odoo import fields, models

from .product_template import TIPOS_INVENTARIO


class SaleReport(models.Model):
    _inherit = 'sale.report'

    promin_tipo_inventario = fields.Selection(TIPOS_INVENTARIO, string='Tipo de Inventario', readonly=True)
    promin_marca_id = fields.Many2one('promin.marca', string='Marca', readonly=True)
    promin_tipo_cable_id = fields.Many2one('promin.tipo.cable', string='Tipo de cable', readonly=True)
    promin_calibre_id = fields.Many2one('promin.calibre', string='Calibre', readonly=True)
    promin_color_id = fields.Many2one('promin.color', string='Color', readonly=True)

    def _select_additional_fields(self):
        res = super()._select_additional_fields()
        res['promin_tipo_inventario'] = 't.promin_tipo_inventario'
        res['promin_marca_id'] = 't.promin_marca_id'
        res['promin_tipo_cable_id'] = 't.promin_tipo_cable_id'
        res['promin_calibre_id'] = 't.promin_calibre_id'
        res['promin_color_id'] = 't.promin_color_id'
        return res

    def _group_by_sale(self):
        return super()._group_by_sale() + """,
            t.promin_tipo_inventario,
            t.promin_marca_id,
            t.promin_tipo_cable_id,
            t.promin_calibre_id,
            t.promin_color_id"""
