# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CuotaVendedor(models.Model):
    _name = 'promin.cuota.vendedor'
    _description = 'Cuota anual de venta por vendedor'
    _order = 'anio desc, vendedor_id'

    anio = fields.Integer('Año', required=True, default=lambda self: fields.Date.context_today(self).year)
    vendedor_id = fields.Many2one('res.users', string='Vendedor', required=True,
                                  domain=[('share', '=', False)])
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', string='Moneda', compute='_compute_currency')
    cuota_anual = fields.Monetary('Cuota anual (US$)', currency_field='currency_id', required=True)
    cuota_mensual = fields.Monetary('Cuota por mes (US$)', currency_field='currency_id',
                                    compute='_compute_cuota_mensual')
    notas = fields.Char('Notas')

    _vendedor_anio_uniq = models.Constraint(
        'unique(anio, vendedor_id, company_id)',
        'Ya existe una cuota para ese vendedor, año y compañía.')

    @api.depends('company_id')
    def _compute_currency(self):
        # Solse crea una moneda USD por tipo de cambio: se toma la primera por código.
        usd = self.env['res.currency'].with_context(active_test=False).search(
            [('name', '=', 'USD')], order='id', limit=1)
        for rec in self:
            rec.currency_id = usd

    @api.depends('cuota_anual')
    def _compute_cuota_mensual(self):
        for rec in self:
            rec.cuota_mensual = rec.cuota_anual / 12.0

    @api.constrains('cuota_anual', 'anio')
    def _check_valores(self):
        for rec in self:
            if rec.cuota_anual < 0:
                raise ValidationError(self.env._('La cuota anual no puede ser negativa.'))
            if not 2000 <= rec.anio <= 2100:
                raise ValidationError(self.env._('Indique un año válido.'))
