# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class RrhhContratoModalidad(models.Model):
    _name = 'promin.rrhh.contrato.modalidad'
    _description = 'Modalidad de contrato'
    _order = 'sequence, name, id'

    name = fields.Char(string='Modalidad', required=True, translate=False)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _name_uniq = models.Constraint('unique(name)', 'Ya existe una modalidad con ese nombre.')
