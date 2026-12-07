# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class CompraLimite(models.Model):
    _name = 'promin.compra.limite'
    _description = 'Límite de compra por comprador'
    _order = 'user_id'

    user_id = fields.Many2one('res.users', string='Comprador', required=True, index=True,
                              domain="[('share', '=', False)]")
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)
    limite_pen = fields.Float(
        string='Límite S/', digits=(16, 2),
        help='Monto máximo de una orden de compra en soles (con impuestos). En 0 = sin límite en soles. '
             'También se usa para las órdenes en otras monedas, convertidas a soles.')
    limite_usd = fields.Float(
        string='Límite US$', digits=(16, 2),
        help='Monto máximo de una orden de compra en dólares (con impuestos). En 0 = sin límite en dólares.')
    active = fields.Boolean(default=True)

    _comprador_uniq = models.Constraint(
        'unique(user_id, company_id)', 'Ese comprador ya tiene un límite en esta compañía.')

    @api.constrains('limite_pen', 'limite_usd')
    def _check_montos(self):
        for rec in self:
            if rec.limite_pen < 0 or rec.limite_usd < 0:
                raise ValidationError(_('Los límites no pueden ser negativos.'))
