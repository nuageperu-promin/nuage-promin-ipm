# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    promin_registro_periodo = fields.Char(
        string='Período de arranque (AAAAMM)', size=6,
        help='Período al que aplica el «Último número usado». Ej.: 202612.')
    promin_registro_ultimo = fields.Integer(
        string='Último número usado en ese período',
        help='Último correlativo que ya se usó fuera de Odoo en el período indicado. '
             'La numeración en Odoo continúa desde ahí (ej.: 195 → la siguiente factura recibe 0196). '
             'Solo se usa para ese período; en los meses siguientes el correlativo empieza en 0001.')
