# -*- coding: utf-8 -*-
from odoo import fields, models
from odoo.tools.sql import SQL


class PurchaseReport(models.Model):
    """Agrega el Tipo de OC al análisis de compras (agrupar y filtrar)."""
    _inherit = 'purchase.report'

    nuage_tipo_oc = fields.Many2one('nuage.oc.tipo', string='Tipo de OC', readonly=True)

    def _select(self) -> SQL:
        return SQL("%s, po.nuage_tipo_oc AS nuage_tipo_oc", super()._select())

    def _group_by(self) -> SQL:
        return SQL("%s, po.nuage_tipo_oc", super()._group_by())
