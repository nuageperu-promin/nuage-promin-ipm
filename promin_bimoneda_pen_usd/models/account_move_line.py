# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    nuage_balance_usd = fields.Float(
        string='Saldo USD (T.C. del movimiento)',
        compute='_compute_nuage_balance_usd', store=True,
        digits=(16, 6),
        help='Importe de la línea en dólares, fijado con el tipo de cambio de la '
             'fecha del movimiento. Si la operación es en USD se toma el importe '
             'original sin convertir. Base de la columna USD de los estados financieros.')

    @api.depends('balance', 'amount_currency', 'currency_id', 'date', 'company_id',
                 'move_id.currency_id', 'move_id.invoice_currency_rate')
    def _compute_nuage_balance_usd(self):
        usd = self.env.ref('base.USD')
        for line in self:
            moneda_cia = line.company_currency_id
            # Solse crea una moneda por tipo de cambio («USD / Venta», «PEN / Compra»):
            # se compara por código, no por registro.
            if moneda_cia.name == 'USD':
                line.nuage_balance_usd = line.balance
            elif line.currency_id.name == 'USD':
                # Operación en dólares: importe original, sin conversión.
                line.nuage_balance_usd = line.amount_currency
            elif line.move_id.currency_id.name == 'USD' and line.move_id.invoice_currency_rate:
                # Línea en soles dentro de un comprobante en dólares (ej. costo de ventas):
                # se usa el mismo tipo de cambio del comprobante.
                line.nuage_balance_usd = line.balance * line.move_id.invoice_currency_rate
            else:
                # Operación en soles u otra moneda: se pasa a USD con la tasa de la fecha.
                line.nuage_balance_usd = moneda_cia._convert(
                    line.balance, usd, line.company_id,
                    line.date or fields.Date.context_today(line), round=False)
