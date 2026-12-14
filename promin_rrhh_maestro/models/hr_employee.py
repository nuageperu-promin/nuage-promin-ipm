# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    promin_tipo_trabajador_id = fields.Many2one(
        'promin.rrhh.tipo.trabajador', string='Tipo de trabajador', groups='hr.group_hr_user',
        help='Ejemplo: Apoderado, Empleado, Obrero. Sale en el reporte «Maestro de personal».')
