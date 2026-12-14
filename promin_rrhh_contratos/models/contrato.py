# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from datetime import timedelta
from urllib.parse import quote

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class RrhhContrato(models.Model):
    _name = 'promin.rrhh.contrato'
    _description = 'Contrato o adenda del empleado'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_inicio desc, id desc'

    name = fields.Char(string='Descripción', compute='_compute_name', store=True)
    employee_id = fields.Many2one('hr.employee', string='Empleado', required=True, index=True,
                                  ondelete='cascade', tracking=True)
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)
    tipo = fields.Selection([('contrato', 'Contrato'), ('adenda', 'Adenda')],
                            string='Tipo', required=True, default='contrato', tracking=True)
    modalidad_id = fields.Many2one(
        'promin.rrhh.contrato.modalidad', string='Modalidad', tracking=True, ondelete='restrict',
        help='Ej.: por necesidad de mercado, por inicio o incremento de actividad, plazo indeterminado. '
             'Se administra en Portal PROMIN > Configuración > Modalidades de contrato.')
    contrato_padre_id = fields.Many2one(
        'promin.rrhh.contrato', string='Contrato que modifica', ondelete='set null',
        domain="[('employee_id', '=', employee_id), ('tipo', '=', 'contrato')]",
        help='En una adenda: el contrato al que modifica o amplía.')
    fecha_inicio = fields.Date(string='Inicio', required=True, tracking=True)
    fecha_fin = fields.Date(string='Vencimiento', tracking=True,
                            help='En blanco = plazo indeterminado (no genera aviso de vencimiento).')
    currency_id = fields.Many2one('res.currency', string='Moneda', required=True,
                                  default=lambda self: self.env.company.currency_id)
    remuneracion = fields.Monetary(string='Remuneración', currency_field='currency_id', tracking=True)
    bono = fields.Monetary(string='Bono', currency_field='currency_id', tracking=True)
    cargo = fields.Char(string='Cargo')
    archivo = fields.Binary(string='Contrato firmado (PDF)', attachment=True)
    archivo_nombre = fields.Char(string='Nombre del archivo')
    notas = fields.Text(string='Observaciones')
    estado = fields.Selection([
        ('futuro', 'Por iniciar'), ('vigente', 'Vigente'), ('por_vencer', 'Por vencer'),
        ('vencido', 'Vencido')], string='Estado', compute='_compute_estado')
    dias_para_vencer = fields.Integer(string='Días para vencer', compute='_compute_estado')
    responsable_id = fields.Many2one(
        'res.users', string='Responsable de alertas', tracking=True,
        default=lambda self: self.env.company.promin_contrato_responsable_id or self.env.user)
    alerta_enviada = fields.Boolean(string='Aviso de vencimiento enviado', default=False, copy=False,
                                    help='Se limpia si cambia la fecha de vencimiento (renovación).')
    documento_id = fields.Many2one('promin.portal.documento', string='Documento del portal',
                                   readonly=True, copy=False, ondelete='set null')
    publicado = fields.Boolean(string='Publicado en el portal', related='documento_id.publicado')
    archivo_url = fields.Char(string='Contrato (PDF)', compute='_compute_archivo_url')

    # ------------------------------------------------------------------ cómputos
    def _compute_archivo_url(self):
        for rec in self:
            # bin_size: pregunta si hay archivo sin cargar su contenido.
            hay = rec.id and rec.with_context(bin_size=True).archivo
            rec.archivo_url = '/web/content/%s/%d/archivo/%s?download=true' % (
                rec._name, rec.id, quote(rec.archivo_nombre or 'contrato.pdf')) if hay else False

    @api.depends('tipo', 'employee_id.name', 'fecha_inicio')
    def _compute_name(self):
        for rec in self:
            tipo = dict(rec._fields['tipo'].selection).get(rec.tipo, '')
            rec.name = '%s - %s %s' % (rec.employee_id.name or '', tipo, rec.fecha_inicio or '')

    @api.depends('fecha_inicio', 'fecha_fin')
    def _compute_estado(self):
        hoy = fields.Date.context_today(self)
        dias_aviso = self.env.company.promin_contrato_dias_alerta or 30
        for rec in self:
            rec.dias_para_vencer = (rec.fecha_fin - hoy).days if rec.fecha_fin else 0
            if rec.fecha_inicio and rec.fecha_inicio > hoy:
                rec.estado = 'futuro'
            elif rec.fecha_fin and rec.fecha_fin < hoy:
                rec.estado = 'vencido'
            elif rec.fecha_fin and rec.fecha_fin <= hoy + timedelta(days=dias_aviso):
                rec.estado = 'por_vencer'
            else:
                rec.estado = 'vigente'

    # ------------------------------------------------------------ validaciones
    @api.constrains('fecha_inicio', 'fecha_fin')
    def _check_fechas(self):
        for rec in self:
            if rec.fecha_fin and rec.fecha_inicio and rec.fecha_fin < rec.fecha_inicio:
                raise ValidationError(_('El vencimiento no puede ser anterior al inicio.'))

    @api.constrains('contrato_padre_id', 'employee_id')
    def _check_padre(self):
        for rec in self:
            if rec.contrato_padre_id and rec.contrato_padre_id.employee_id != rec.employee_id:
                raise ValidationError(_('El contrato que modifica debe ser del mismo empleado.'))

    @api.onchange('tipo')
    def _onchange_tipo(self):
        if self.tipo == 'contrato':
            self.contrato_padre_id = False

    def write(self, vals):
        if 'fecha_fin' in vals and 'alerta_enviada' not in vals:
            vals = dict(vals, alerta_enviada=False)
        return super().write(vals)

    # ------------------------------------------------------------------ portal
    def action_publicar_portal(self):
        """Crea (o actualiza) el documento del Portal del Empleado con el PDF del contrato."""
        Documento = self.env['promin.portal.documento']
        for rec in self:
            if not rec.archivo:
                raise ValidationError(_('Cargue el PDF del contrato antes de publicarlo en el portal.'))
            vals = {
                'name': rec.name, 'employee_id': rec.employee_id.id, 'tipo': 'contrato',
                'fecha': rec.fecha_inicio, 'archivo': rec.archivo,
                'archivo_nombre': rec.archivo_nombre, 'publicado': True,
            }
            if rec.documento_id:
                rec.documento_id.write(vals)
            else:
                rec.documento_id = Documento.create(vals)
            rec.message_post(body=_('Contrato publicado en el Portal del Empleado.'))
        return True

    def action_retirar_portal(self):
        for rec in self.filtered('documento_id'):
            rec.documento_id.publicado = False
            rec.message_post(body=_('Contrato retirado del Portal del Empleado.'))
        return True

    # ------------------------------------------------------------------ alertas
    @api.model
    def _cron_alertas_vencimiento(self):
        """Avisa al responsable cuando un contrato, adenda o encargatura vence en N días (30 por defecto) o menos."""
        hoy = fields.Date.context_today(self)
        for company in self.env['res.company'].search([]):
            self._alertar_vencimientos(company, hoy)
            self.env['promin.rrhh.bono']._alertar_vencimientos_bonos(company, hoy)
        return True

    @api.model
    def _usuario_alerta(self, contrato, company):
        return (contrato.responsable_id or company.promin_contrato_responsable_id
                or self.env.ref('base.user_admin', raise_if_not_found=False))

    @api.model
    def _alertar_vencimientos(self, company, hoy):
        dias = company.promin_contrato_dias_alerta or 30
        contratos = self.sudo().search([
            ('company_id', '=', company.id), ('alerta_enviada', '=', False),
            ('employee_id.active', '=', True),
            ('fecha_fin', '!=', False), ('fecha_fin', '<=', hoy + timedelta(days=dias)),
            ('fecha_fin', '>=', hoy - timedelta(days=30))])
        for rec in contratos:
            # Si ya hay una renovación o adenda que vence después, no se avisa de este.
            posterior = self.sudo().search_count([
                ('employee_id', '=', rec.employee_id.id), ('id', '!=', rec.id),
                '|', ('fecha_fin', '=', False), ('fecha_fin', '>', rec.fecha_fin)])
            if posterior:
                continue
            usuario = self._usuario_alerta(rec, company)
            if not usuario:
                continue
            rec.activity_schedule(
                'mail.mail_activity_data_todo', date_deadline=rec.fecha_fin,
                summary=_('Vence contrato de %(emp)s', emp=rec.employee_id.name),
                note=_('%(tipo)s de %(emp)s vence el %(fecha)s. Renovar o dar por concluido.',
                       tipo=dict(rec._fields['tipo'].selection).get(rec.tipo), emp=rec.employee_id.name,
                       fecha=rec.fecha_fin),
                user_id=usuario.id)
            rec.alerta_enviada = True
