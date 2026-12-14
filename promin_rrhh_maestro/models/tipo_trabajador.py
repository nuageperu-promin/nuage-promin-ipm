# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class TipoTrabajador(models.Model):
    _name = 'promin.rrhh.tipo.trabajador'
    _description = 'Tipo de trabajador'
    _order = 'sequence, name'

    name = fields.Char(string='Tipo de trabajador', required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _name_uniq = models.Constraint('unique(name)', 'Ya existe un tipo de trabajador con ese nombre.')
