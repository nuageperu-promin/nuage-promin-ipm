# -*- coding: utf-8 -*-
from odoo import fields, models
from odoo.tools.sql import SQL

from .product_template import TIPOS_INVENTARIO


class PurchaseReport(models.Model):
    _inherit = 'purchase.report'

    promin_tipo_inventario = fields.Selection(TIPOS_INVENTARIO, string='Tipo de Inventario', readonly=True)
    promin_marca_id = fields.Many2one('promin.marca', string='Marca', readonly=True)
    promin_tipo_cable_id = fields.Many2one('promin.tipo.cable', string='Tipo de cable', readonly=True)
    promin_calibre_id = fields.Many2one('promin.calibre', string='Calibre', readonly=True)
    promin_color_id = fields.Many2one('promin.color', string='Color', readonly=True)

    def _select(self) -> SQL:
        return SQL("%s, t.promin_tipo_inventario AS promin_tipo_inventario, "
                   "t.promin_marca_id AS promin_marca_id, "
                   "t.promin_tipo_cable_id AS promin_tipo_cable_id, "
                   "t.promin_calibre_id AS promin_calibre_id, "
                   "t.promin_color_id AS promin_color_id", super()._select())

    def _group_by(self) -> SQL:
        return SQL("%s, t.promin_tipo_inventario, t.promin_marca_id, t.promin_tipo_cable_id, "
                   "t.promin_calibre_id, t.promin_color_id", super()._group_by())
