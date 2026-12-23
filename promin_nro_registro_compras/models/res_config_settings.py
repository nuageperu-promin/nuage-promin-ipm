# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    promin_registro_periodo = fields.Char(
        related='company_id.promin_registro_periodo', readonly=False)
    promin_registro_ultimo = fields.Integer(
        related='company_id.promin_registro_ultimo', readonly=False)
