# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    promin_contrato_dias_alerta = fields.Integer(
        string='Días de aviso: contratos', default=30,
        help='Se crea una actividad para el responsable cuando faltan estos días (o menos) '
             'para el vencimiento de un contrato o adenda sin renovación registrada.')
    promin_contrato_responsable_id = fields.Many2one(
        'res.users', string='Responsable de alertas de contratos',
        help='Usuario que recibe los avisos de vencimiento. Se propone al crear un contrato nuevo '
             'y es quien recibe el aviso si el contrato no tiene responsable.')
