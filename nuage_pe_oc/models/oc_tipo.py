# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
import re

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class OcTipo(models.Model):
    _name = 'nuage.oc.tipo'
    _description = 'Tipo de orden de compra'
    _order = 'sequence, codigo'

    codigo = fields.Char('Código', required=True, size=5,
                         help='Letras que encabezan el número de la OC (ej. PML → PML-0000562).')
    name = fields.Char('Descripción', required=True, help='Ej.: Local, Importación, Stock.')
    sequence = fields.Integer('Orden', default=10)
    active = fields.Boolean('Activo', default=True)
    sequence_id = fields.Many2one('ir.sequence', string='Secuencia', readonly=True, copy=False,
                                  ondelete='restrict')
    siguiente_numero = fields.Integer(
        'Siguiente número', compute='_compute_siguiente', inverse='_inverse_siguiente',
        help='Número que llevará la próxima OC de este tipo. Solo se puede subir '
             '(para no repetir números ya emitidos).')
    proximo_numero = fields.Char('Próximo número de OC', compute='_compute_siguiente')
    oc_count = fields.Integer('OC emitidas', compute='_compute_oc_count')

    _codigo_uniq = models.Constraint('unique(codigo)', 'Ya existe un tipo de OC con ese código.')

    @api.constrains('codigo')
    def _check_codigo(self):
        for rec in self:
            if not re.fullmatch(r'[A-Z0-9]{2,5}', rec.codigo or ''):
                raise ValidationError(_('El código debe tener de 2 a 5 letras o números, en mayúsculas (ej. PML).'))

    @api.depends('codigo', 'name')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = '%s - %s' % (rec.codigo or '', rec.name or '')

    @api.depends('sequence_id.number_next_actual', 'sequence_id.prefix', 'sequence_id.padding')
    def _compute_siguiente(self):
        for rec in self:
            seq = rec.sequence_id.sudo()
            siguiente = seq.number_next_actual if seq else 0
            rec.siguiente_numero = siguiente
            rec.proximo_numero = seq.get_next_char(siguiente) if seq else ''

    def _inverse_siguiente(self):
        for rec in self:
            seq = rec.sequence_id.sudo()
            if not seq:
                continue
            if rec.siguiente_numero < seq.number_next_actual:
                raise UserError(_(
                    'No se puede bajar el correlativo de %(tipo)s (actual: %(actual)s): se repetirían números ya emitidos.',
                    tipo=rec.codigo, actual=seq.number_next_actual))
            if rec.siguiente_numero != seq.number_next_actual:
                seq.number_next_actual = rec.siguiente_numero

    def _compute_oc_count(self):
        datos = self.env['purchase.order'].sudo().with_context(active_test=False)._read_group(
            [('nuage_tipo_oc', 'in', self.ids)], ['nuage_tipo_oc'], ['__count'])
        cuenta = {tipo.id: n for tipo, n in datos}
        for rec in self:
            rec.oc_count = cuenta.get(rec.id, 0)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('codigo'):
                vals['codigo'] = vals['codigo'].strip().upper()
            if not vals.get('sequence_id') and vals.get('codigo'):
                vals['sequence_id'] = self._crear_secuencia(vals['codigo'], vals.get('name') or vals['codigo']).id
        return super().create(vals_list)

    @api.model
    def _crear_secuencia(self, codigo, nombre):
        return self.env['ir.sequence'].sudo().create({
            'name': 'OC %s (%s)' % (nombre, codigo),
            'code': 'nuage.oc.%s' % codigo.lower(),
            'prefix': '%s-' % codigo,
            'padding': 7,
            'number_next': 1,
            'number_increment': 1,
            'company_id': False,
        })

    def write(self, vals):
        if 'codigo' in vals:
            vals['codigo'] = (vals['codigo'] or '').strip().upper()
            for rec in self:
                if vals['codigo'] != rec.codigo and rec.oc_count:
                    raise UserError(_(
                        'No se puede cambiar el código de %s: ya tiene órdenes de compra emitidas. '
                        'Archive este tipo y cree uno nuevo.', rec.codigo))
        res = super().write(vals)
        if 'codigo' in vals or 'name' in vals:
            for rec in self:
                if rec.sequence_id:
                    rec.sequence_id.sudo().write({
                        'prefix': '%s-' % rec.codigo,
                        'code': 'nuage.oc.%s' % rec.codigo.lower(),
                        'name': 'OC %s (%s)' % (rec.name, rec.codigo),
                    })
        return res

    @api.ondelete(at_uninstall=False)
    def _unlink_si_sin_oc(self):
        for rec in self:
            if rec.oc_count:
                raise UserError(_('El tipo %s tiene órdenes de compra emitidas: archívelo en vez de eliminarlo.',
                                  rec.codigo))
