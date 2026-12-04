# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    promin_obl_diario_id = fields.Many2one(
        'account.journal', string='Diario de asientos de obligaciones',
        domain="[('type', '=', 'general')]",
        help='Diario donde se registran los asientos de desembolso, pago de cuota y ajuste por diferencia de cambio.')
    promin_obl_cta_interes_id = fields.Many2one(
        'account.account', string='Cuenta de intereses',
        help='Gasto financiero. Ej.: 6731200 Intereses por préstamos.')
    promin_obl_cta_comision_id = fields.Many2one(
        'account.account', string='Cuenta de comisiones',
        help='Ej.: 6391000 Gastos bancarios - Comisiones.')
    promin_obl_cta_itf_id = fields.Many2one(
        'account.account', string='Cuenta de ITF / portes',
        help='Ej.: 6412000 Impuesto a las transacciones financieras.')
    promin_obl_cta_dc_ganancia_id = fields.Many2one(
        'account.account', string='Cuenta de ganancia por diferencia de cambio')
    promin_obl_cta_dc_perdida_id = fields.Many2one(
        'account.account', string='Cuenta de pérdida por diferencia de cambio')
    promin_obl_dias_alerta = fields.Integer(
        string='Días de aviso: cuotas', default=4,
        help='Se crea una actividad para el responsable cuando faltan estos días (o menos) para el vencimiento de una cuota.')
    promin_obl_dias_alerta_carta = fields.Integer(
        string='Días de aviso: cartas fianza', default=20,
        help='Se crea una actividad para el responsable cuando faltan estos días (o menos) para el vencimiento de una carta fianza.')
    promin_obl_responsable_id = fields.Many2one(
        'res.users', string='Responsable de alertas por defecto',
        help='Usuario que recibe los avisos de vencimiento. Se propone al crear una obligación nueva '
             'y es quien recibe el aviso si la obligación no tiene responsable.')
    promin_obl_responsable2_id = fields.Many2one(
        'res.users', string='Segundo responsable de alertas por defecto',
        help='Segundo usuario que recibe toda la comunicación de las obligaciones (avisos de vencimiento y '
             'mensajes). Se propone al crear una obligación nueva y recibe el aviso si la obligación no tiene '
             'segundo responsable.')
