# -*- coding: utf-8 -*-
from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    promin_abc_excluir = fields.Boolean(
        string='Excluir de ABCDE automático', tracking=True,
        help='Si está marcado, la corrida automática no modifica el Tipo de Inventario de este producto.')
    promin_abc_meses = fields.Integer(
        string='Meses con movimiento (12 m)', readonly=True, copy=False,
        help='Meses con movimiento dentro de la ventana de A, B y C, según la última corrida.')
    promin_abc_meses_largo = fields.Integer(
        string='Meses con movimiento (18 m)', readonly=True, copy=False,
        help='Meses con movimiento dentro de la ventana de D y E, según la última corrida.')
    promin_abc_fecha = fields.Date(string='Último cálculo ABCDE', readonly=True, copy=False)
