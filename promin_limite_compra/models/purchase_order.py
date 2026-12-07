# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    promin_limite_aviso = fields.Char(string='Aviso de límite', compute='_compute_promin_limite_aviso')

    def _promin_evaluar_limite(self):
        """None si no hay límite aplicable; si no, dict con total, tope, moneda y si lo excede.
        Órdenes en US$ contra el límite en US$; las demás monedas se convierten a soles y van contra el límite en S/.
        Un límite en 0 significa sin límite en esa moneda."""
        self.ensure_one()
        if not self.user_id:
            return None
        limite = self.env['promin.compra.limite'].sudo().search([
            ('user_id', '=', self.user_id.id), ('company_id', '=', self.company_id.id)], limit=1)
        if not limite:
            return None
        moneda = self.currency_id
        if moneda.name == 'USD':
            tope, total, mon = limite.limite_usd, self.amount_total, moneda
        else:
            mon = self.env['res.currency'].search([('name', '=', 'PEN')], limit=1) or self.company_id.currency_id
            tope = limite.limite_pen
            total = self.amount_total if moneda == mon else moneda._convert(
                self.amount_total, mon, self.company_id,
                self.date_order.date() if self.date_order else fields.Date.context_today(self))
        if not tope:
            return None
        return {'total': total, 'tope': tope, 'moneda': mon,
                'excede': mon.compare_amounts(total, tope) > 0}

    def _promin_mensaje_limite(self, r):
        self.ensure_one()
        return _(
            'Fuera del monto permitido: la orden %(oc)s es por %(total)s y el límite de compra de %(comprador)s '
            'es %(tope)s. Reduzca el monto, cambie de comprador o solicite que le amplíen el límite '
            '(Compras > Configuración > Límites por comprador).',
            oc=self.name or _('nueva'), total=r['moneda'].format(r['total']),
            comprador=self.user_id.name, tope=r['moneda'].format(r['tope']))

    @api.depends('amount_total', 'user_id', 'currency_id', 'company_id', 'date_order')
    def _compute_promin_limite_aviso(self):
        for rec in self:
            r = rec._promin_evaluar_limite() if rec.state in ('draft', 'sent', 'to approve') else None
            rec.promin_limite_aviso = rec._promin_mensaje_limite(r) if r and r['excede'] else False

    def button_confirm(self):
        for rec in self:
            r = rec._promin_evaluar_limite()
            if r and r['excede']:
                raise UserError(rec._promin_mensaje_limite(r))
        return super().button_confirm()

    @api.constrains('amount_total')
    def _check_promin_limite(self):
        """Una orden ya confirmada tampoco puede subir por encima del límite del comprador."""
        for rec in self.filtered(lambda o: o.state in ('purchase', 'done')):
            r = rec._promin_evaluar_limite()
            if r and r['excede']:
                raise ValidationError(rec._promin_mensaje_limite(r))
