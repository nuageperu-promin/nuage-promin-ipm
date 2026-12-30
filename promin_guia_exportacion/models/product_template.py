# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    promin_bien_normalizado = fields.Boolean(
        string='Bien normalizado',
        default=False,
        help='Se imprime SI o NO en la columna «Bien normalizado» de la Guía de Exportación (PROMIN).')
