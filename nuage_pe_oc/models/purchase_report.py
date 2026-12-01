# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.tools.sql import SQL


class PurchaseReport(models.Model):
    """Agrega el Tipo de OC al análisis de compras (agrupar y filtrar)."""
    _inherit = 'purchase.report'

    nuage_tipo_oc = fields.Many2one('nuage.oc.tipo', string='Tipo de OC', readonly=True)

    def _select(self) -> SQL:
        return SQL("%s, po.nuage_tipo_oc AS nuage_tipo_oc", super()._select())

    def _group_by(self) -> SQL:
        return SQL("%s, po.nuage_tipo_oc", super()._group_by())

    @api.model
    def _nuage_set_report_names(self):
        """Nombre del menú y de la acción en todos los idiomas instalados (sin depender de .po)."""
        name = 'Análisis de compras'
        langs = [code for code, _name in self.env['res.lang'].get_installed()] or ['en_US']
        for xmlid in ('purchase.purchase_report', 'purchase.action_purchase_order_report_all'):
            rec = self.env.ref(xmlid, raise_if_not_found=False)
            if rec:
                for lang in langs:
                    rec.with_context(lang=lang).name = name
        return True
