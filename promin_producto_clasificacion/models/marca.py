# -*- coding: utf-8 -*-
from odoo import fields, models


class ProminMarca(models.Model):
    _name = 'promin.marca'
    _description = 'Marca de producto'
    _order = 'name'

    name = fields.Char('Marca', required=True)
    active = fields.Boolean(default=True)
    product_count = fields.Integer('Productos', compute='_compute_product_count')

    _name_uniq = models.Constraint('unique(name)', 'Ya existe una marca con ese nombre.')

    def _compute_product_count(self):
        data = self.env['product.template']._read_group(
            [('promin_marca_id', 'in', self.ids)], ['promin_marca_id'], ['__count'])
        counts = {marca.id: count for marca, count in data}
        for rec in self:
            rec.product_count = counts.get(rec.id, 0)

    def action_ver_productos(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Productos de %s', self.name),
            'res_model': 'product.template',
            'view_mode': 'list,form',
            'domain': [('promin_marca_id', '=', self.id)],
        }
