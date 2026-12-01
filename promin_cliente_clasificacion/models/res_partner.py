# -*- coding: utf-8 -*-
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    promin_zona_id = fields.Many2one('promin.zona', string='Zona', index=True, ondelete='restrict')
    promin_sector_id = fields.Many2one('promin.sector', string='Sector', index=True, ondelete='restrict')
