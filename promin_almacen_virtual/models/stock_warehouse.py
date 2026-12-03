# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    promin_virtual = fields.Boolean(
        string='Almacén virtual', tracking=True,
        help='No mueve Kardex. Su stock se informa a Comercial con un plazo estimado para disponer.')
    promin_dias_disponibilidad = fields.Integer(
        string='Días estimados para disponer', tracking=True,
        help='Tiempo estimado para poder entregar lo que está en este almacén virtual.')

    @api.constrains('promin_virtual', 'promin_dias_disponibilidad')
    def _check_promin_dias(self):
        for w in self:
            if w.promin_dias_disponibilidad < 0:
                raise ValidationError('Los días estimados no pueden ser negativos.')
