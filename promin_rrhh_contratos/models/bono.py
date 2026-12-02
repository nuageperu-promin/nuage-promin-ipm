# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class RrhhBonoTipo(models.Model):
    _name = 'promin.rrhh.bono.tipo'
    _description = 'Tipo de bono'
    _order = 'sequence, id'

    name = fields.Char(string='Tipo de bono', required=True)
    code = fields.Char(string='Código interno', copy=False,
                       help='Los tipos que trae el módulo usan los códigos encargatura, no_remunerativo y '
                            'objetivos; con ellos se arman los montos vigentes de la ficha del empleado.')
    sequence = fields.Integer(default=10)
    aviso_vencimiento = fields.Boolean(
        string='Avisar el vencimiento', default=False,
        help='Crea una actividad para el responsable cuando el bono está por vencer (ej.: encargaturas).')
    active = fields.Boolean(default=True)

    _name_uniq = models.Constraint('unique(name)', 'Ya existe un tipo de bono con ese nombre.')


class RrhhBono(models.Model):
    _name = 'promin.rrhh.bono'
    _description = 'Bono del empleado'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_inicio desc, id desc'

    name = fields.Char(string='Descripción', compute='_compute_name', store=True)
    employee_id = fields.Many2one('hr.employee', string='Empleado', required=True, index=True,
                                  ondelete='cascade', tracking=True)
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)
    tipo_id = fields.Many2one('promin.rrhh.bono.tipo', string='Tipo de bono', required=True, tracking=True,
                              default=lambda self: self.env.ref(
                                  'promin_rrhh_contratos.bono_tipo_encargatura', raise_if_not_found=False))
    fecha_inicio = fields.Date(string='Inicio', required=True, tracking=True,
                               default=fields.Date.context_today)
    fecha_fin = fields.Date(string='Vencimiento', tracking=True,
                            help='En blanco = sin fecha de término. En las encargaturas genera aviso de vencimiento.')
    anio = fields.Integer(string='Año', compute='_compute_anio', store=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', required=True,
                                  default=lambda self: self.env.company.currency_id)
    monto = fields.Monetary(string='Monto', currency_field='currency_id', required=True, tracking=True)
    notas = fields.Text(string='Observaciones')
    estado = fields.Selection([('futuro', 'Por iniciar'), ('vigente', 'Vigente'), ('vencido', 'Vencido')],
                              string='Estado', compute='_compute_estado')
    responsable_id = fields.Many2one(
        'res.users', string='Responsable de alertas', tracking=True,
        default=lambda self: self.env.company.promin_contrato_responsable_id or self.env.user)
    alerta_enviada = fields.Boolean(string='Aviso de vencimiento enviado', default=False, copy=False)

    @api.depends('tipo_id', 'employee_id.name', 'fecha_inicio')
    def _compute_name(self):
        for rec in self:
            rec.name = '%s - %s %s' % (rec.employee_id.name or '', rec.tipo_id.name or '', rec.fecha_inicio or '')

    @api.depends('fecha_inicio')
    def _compute_anio(self):
        for rec in self:
            rec.anio = rec.fecha_inicio.year if rec.fecha_inicio else 0

    @api.depends('fecha_inicio', 'fecha_fin')
    def _compute_estado(self):
        hoy = fields.Date.context_today(self)
        for rec in self:
            if rec.fecha_inicio and rec.fecha_inicio > hoy:
                rec.estado = 'futuro'
            elif rec.fecha_fin and rec.fecha_fin < hoy:
                rec.estado = 'vencido'
            else:
                rec.estado = 'vigente'

    @api.constrains('fecha_inicio', 'fecha_fin', 'monto')
    def _check_valores(self):
        for rec in self:
            if rec.fecha_fin and rec.fecha_inicio and rec.fecha_fin < rec.fecha_inicio:
                raise ValidationError(_('El vencimiento no puede ser anterior al inicio.'))
            if rec.monto < 0:
                raise ValidationError(_('El monto del bono no puede ser negativo.'))

    def write(self, vals):
        if 'fecha_fin' in vals and 'alerta_enviada' not in vals:
            vals = dict(vals, alerta_enviada=False)
        return super().write(vals)

    # ------------------------------------------------------------------ alertas
    @api.model
    def _alertar_vencimientos_bonos(self, company, hoy):
        dias = company.promin_contrato_dias_alerta or 30
        bonos = self.sudo().search([
            ('company_id', '=', company.id), ('tipo_id.aviso_vencimiento', '=', True), ('alerta_enviada', '=', False),
            ('employee_id.active', '=', True),
            ('fecha_fin', '!=', False), ('fecha_fin', '<=', hoy + timedelta(days=dias)),
            ('fecha_fin', '>=', hoy - timedelta(days=30))])
        for rec in bonos:
            posterior = self.sudo().search_count([
                ('employee_id', '=', rec.employee_id.id), ('tipo_id', '=', rec.tipo_id.id), ('id', '!=', rec.id),
                '|', ('fecha_fin', '=', False), ('fecha_fin', '>', rec.fecha_fin)])
            if posterior:
                continue
            usuario = (rec.responsable_id or company.promin_contrato_responsable_id
                       or self.env.ref('base.user_admin', raise_if_not_found=False))
            if not usuario:
                continue
            rec.activity_schedule(
                'mail.mail_activity_data_todo', date_deadline=rec.fecha_fin,
                summary=_('Vence %(tipo)s de %(emp)s', tipo=rec.tipo_id.name, emp=rec.employee_id.name),
                note=_('%(tipo)s de %(emp)s (monto %(monto).2f) vence el %(fecha)s. '
                       'Renovar o dar por concluido.',
                       tipo=rec.tipo_id.name, emp=rec.employee_id.name, monto=rec.monto, fecha=rec.fecha_fin),
                user_id=usuario.id)
            rec.alerta_enviada = True
