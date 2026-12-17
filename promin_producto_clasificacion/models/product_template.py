# -*- coding: utf-8 -*-
from odoo import fields, models

TIPOS_INVENTARIO = [('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E'), ('N', 'N')]


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    promin_tipo_inventario = fields.Selection(
        TIPOS_INVENTARIO, string='Tipo de Inventario', index=True, tracking=True,
        default='N', copy=False,
        help='Clasificación del producto usada en los reportes de ventas y compras. '
             'A a E según la rotación; N = producto nuevo (se asigna al crearlo y se reemplaza '
             'cuando el producto tiene historial de movimiento).')
    promin_marca_id = fields.Many2one(
        'promin.marca', string='Marca', index=True, ondelete='restrict', tracking=True)
    promin_tipo_cable_id = fields.Many2one(
        'promin.tipo.cable', string='Tipo de cable', index=True, ondelete='restrict', tracking=True)
    promin_calibre_id = fields.Many2one(
        'promin.calibre', string='Calibre', index=True, ondelete='restrict', tracking=True)
    promin_color_id = fields.Many2one(
        'promin.color', string='Color', index=True, ondelete='restrict', tracking=True)
