# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = 'res.company'

    promin_abc_auto = fields.Boolean(
        string='Clasificación ABCDE automática', default=True,
        help='Si está activo, la corrida semanal actualiza el Tipo de Inventario de los productos.')
    promin_abc_ventana_abc = fields.Integer(
        string='Ventana para A, B y C (meses)', default=12,
        help='Meses hacia atrás en los que se cuentan los meses con movimiento para A, B y C.')
    promin_abc_ventana_meses = fields.Integer(
        string='Ventana para D y E (meses)', default=18,
        help='Meses hacia atrás para D (1 mes con movimiento) y E (ninguno).')
    promin_abc_min_a = fields.Integer(string='Mínimo de meses para A', default=6)
    promin_abc_min_b = fields.Integer(string='Mínimo de meses para B', default=4)
    promin_abc_min_c = fields.Integer(string='Mínimo de meses para C', default=2)
    promin_abc_min_d = fields.Integer(string='Mínimo de meses para D', default=1)
    promin_abc_movimiento = fields.Selection(
        [('ventas', 'Solo salidas por venta (entregas a clientes)'),
         ('salidas', 'Salidas a clientes y consumos de producción'),
         ('todos', 'Todo movimiento realizado (ingresos y salidas, sin ajustes de inventario)')],
        string='Qué cuenta como movimiento', default='ventas', required=True)

    @api.constrains('promin_abc_ventana_abc', 'promin_abc_ventana_meses', 'promin_abc_min_a', 'promin_abc_min_b',
                    'promin_abc_min_c', 'promin_abc_min_d')
    def _check_promin_abc(self):
        for c in self:
            if c.promin_abc_ventana_abc < 1 or c.promin_abc_ventana_meses < c.promin_abc_ventana_abc:
                raise ValidationError(
                    'La ventana de A, B y C debe ser de al menos 1 mes y no mayor a la de D y E.')
            if not (c.promin_abc_min_a > c.promin_abc_min_b > c.promin_abc_min_c
                    > c.promin_abc_min_d >= 1):
                raise ValidationError(
                    'Los mínimos deben ser decrecientes: A > B > C > D ≥ 1.')

    def action_promin_abc_recalcular(self):
        self.ensure_one()
        corrida = self.env['promin.abcde.corrida']._ejecutar(self)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'promin.abcde.corrida',
            'res_id': corrida.id,
            'view_mode': 'form',
        }
