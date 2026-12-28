# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    promin_currency_id = fields.Many2one(
        'res.currency', string='Moneda', copy=True, tracking=True,
        domain="[('active', '=', True)]",
        help='Moneda de la oportunidad. No tiene valor por defecto: el vendedor la elige. '
             'El ingreso esperado se muestra en esta moneda.')

    @api.constrains('expected_revenue', 'promin_currency_id', 'type')
    def _check_promin_currency(self):
        for lead in self:
            if lead.type == 'opportunity' and lead.expected_revenue and not lead.promin_currency_id:
                raise ValidationError(
                    'Indique la moneda de la oportunidad «%s»: tiene un ingreso esperado.' % lead.display_name)

    def action_new_quotation(self):
        action = super().action_new_quotation()
        self.ensure_one()
        if self.promin_currency_id and isinstance(action.get('context'), dict):
            pricelist = self.env['product.pricelist'].search([
                ('currency_id', '=', self.promin_currency_id.id),
                ('company_id', 'in', [False, self.company_id.id or self.env.company.id]),
            ], limit=1)
            if pricelist:
                action['context'] = dict(action['context'], default_pricelist_id=pricelist.id)
        return action
