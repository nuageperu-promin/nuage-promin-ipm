# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    promin_contrato_ids = fields.One2many('promin.rrhh.contrato', 'employee_id', string='Contratos y adendas')
    promin_contrato_count = fields.Integer(string='N.° de contratos', compute='_compute_promin_contrato')
    promin_contrato_vigente_id = fields.Many2one(
        'promin.rrhh.contrato', string='Contrato vigente', compute='_compute_promin_contrato')
    promin_contrato_vence = fields.Date(string='Vence el', compute='_compute_promin_contrato')
    promin_contrato_remuneracion = fields.Float(string='Remuneración vigente', compute='_compute_promin_contrato')
    promin_bono_ids = fields.One2many('promin.rrhh.bono', 'employee_id', string='Bonos')
    promin_bono_encargatura = fields.Float(string='Bono de encargatura vigente', compute='_compute_promin_bonos')
    promin_bono_encargatura_fin = fields.Date(string='Vence la encargatura', compute='_compute_promin_bonos')
    promin_bono_no_remunerativo = fields.Float(string='Bono no remunerativo vigente', compute='_compute_promin_bonos')
    promin_bono_objetivos = fields.Float(string='Bono por objetivos comerciales (año actual)',
                                         compute='_compute_promin_bonos')

    @api.depends('promin_contrato_ids.fecha_inicio', 'promin_contrato_ids.fecha_fin',
                 'promin_contrato_ids.remuneracion')
    def _compute_promin_contrato(self):
        hoy = fields.Date.context_today(self)
        for emp in self:
            contratos = emp.promin_contrato_ids
            emp.promin_contrato_count = len(contratos)
            vigentes = contratos.filtered(
                lambda c: c.fecha_inicio <= hoy and (not c.fecha_fin or c.fecha_fin >= hoy)
            ).sorted(key=lambda c: (c.fecha_inicio, c.id), reverse=True)
            emp.promin_contrato_vigente_id = vigentes[:1]
            emp.promin_contrato_vence = max(vigentes.mapped('fecha_fin') or [False]) if vigentes and all(
                vigentes.mapped('fecha_fin')) else False
            con_sueldo = vigentes.filtered('remuneracion')
            emp.promin_contrato_remuneracion = con_sueldo[:1].remuneracion if con_sueldo else 0.0

    @api.depends('promin_bono_ids.monto', 'promin_bono_ids.tipo_id', 'promin_bono_ids.fecha_inicio',
                 'promin_bono_ids.fecha_fin')
    def _compute_promin_bonos(self):
        hoy = fields.Date.context_today(self)
        for emp in self:
            vigentes = emp.promin_bono_ids.filtered(
                lambda b: b.fecha_inicio <= hoy and (not b.fecha_fin or b.fecha_fin >= hoy))
            enc = vigentes.filtered(lambda b: b.tipo_id.code == 'encargatura').sorted('fecha_inicio', reverse=True)[:1]
            emp.promin_bono_encargatura = enc.monto if enc else 0.0
            emp.promin_bono_encargatura_fin = enc.fecha_fin if enc else False
            emp.promin_bono_no_remunerativo = sum(vigentes.filtered(lambda b: b.tipo_id.code == 'no_remunerativo').mapped('monto'))
            emp.promin_bono_objetivos = sum(emp.promin_bono_ids.filtered(
                lambda b: b.tipo_id.code == 'objetivos' and b.anio == hoy.year).mapped('monto'))
