# -*- coding: utf-8 -*-
from odoo import fields, models


class SaleReport(models.Model):
    _inherit = 'sale.report'

    promin_zona_id = fields.Many2one('promin.zona', string='Zona', readonly=True)
    promin_sector_id = fields.Many2one('promin.sector', string='Sector', readonly=True)

    def _select_additional_fields(self):
        res = super()._select_additional_fields()
        res['promin_zona_id'] = 'partner.promin_zona_id'
        res['promin_sector_id'] = 'partner.promin_sector_id'
        return res

    def _group_by_sale(self):
        return super()._group_by_sale() + """,
            partner.promin_zona_id,
            partner.promin_sector_id"""
