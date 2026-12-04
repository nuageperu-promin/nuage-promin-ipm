# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, api, fields, models
from odoo.exceptions import UserError

# Contexto con el que el propio sistema (generador de cronograma, importador del banco) escribe capital e interés.
CTX_SISTEMA = 'promin_cuota_sistema'


class ObligacionCuota(models.Model):
    _name = 'promin.obligacion.cuota'
    _description = 'Cuota de obligación financiera'
    _order = 'fecha, numero, id'

    obligacion_id = fields.Many2one('promin.obligacion', string='Obligación', required=True,
                                    ondelete='cascade', index=True)
    company_id = fields.Many2one(related='obligacion_id.company_id', store=True, string='Compañía')
    banco_id = fields.Many2one(related='obligacion_id.banco_id', store=True, string='Banco / entidad')
    tipo = fields.Selection(related='obligacion_id.tipo', store=True, string='Producto')
    currency_id = fields.Many2one(related='obligacion_id.currency_id', store=True, string='Moneda')
    obligacion_state = fields.Selection(related='obligacion_id.state', store=True, string='Estado de la obligación')
    numero = fields.Integer(string='N°')
    fecha = fields.Date(string='Vencimiento', required=True)
    capital = fields.Monetary(string='Capital', currency_field='currency_id')
    interes = fields.Monetary(string='Interés', currency_field='currency_id')
    comision = fields.Monetary(string='Comisión', currency_field='currency_id')
    itf = fields.Monetary(string='ITF / portes / otros', currency_field='currency_id')
    total = fields.Monetary(string='Total cuota', currency_field='currency_id',
                            compute='_compute_total', store=True)
    estado = fields.Selection([('pendiente', 'Pendiente'), ('pagada', 'Pagada')],
                              string='Estado', default='pendiente', required=True)
    fecha_pago = fields.Date(string='Fecha de pago', readonly=True, copy=False)
    capital_pagado = fields.Monetary(string='Capital pagado', currency_field='currency_id', readonly=True, copy=False)
    interes_pagado = fields.Monetary(string='Interés pagado', currency_field='currency_id', readonly=True, copy=False)
    comision_pagada = fields.Monetary(string='Comisión pagada', currency_field='currency_id',
                                      readonly=True, copy=False)
    itf_pagado = fields.Monetary(string='ITF / portes pagados', currency_field='currency_id',
                                 readonly=True, copy=False)
    move_id = fields.Many2one('account.move', string='Asiento del pago', readonly=True, copy=False)
    alerta_enviada = fields.Boolean(string='Alerta enviada', default=False, copy=False)
    dias_para_vencer = fields.Integer(string='Días para vencer', compute='_compute_dias')

    @api.depends('numero', 'obligacion_id.nro_operacion')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = '%s - Cuota %s' % (rec.obligacion_id.nro_operacion or '', rec.numero)

    @api.depends('capital', 'interes', 'comision', 'itf')
    def _compute_total(self):
        for rec in self:
            rec.total = rec.capital + rec.interes + rec.comision + rec.itf

    def _compute_dias(self):
        hoy = fields.Date.context_today(self)
        for rec in self:
            rec.dias_para_vencer = (rec.fecha - hoy).days if rec.fecha and rec.estado == 'pendiente' else 0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('numero') and vals.get('obligacion_id'):
                ultimo = self.search([('obligacion_id', '=', vals['obligacion_id'])], order='numero desc', limit=1)
                vals['numero'] = (ultimo.numero or 0) + 1
        cuotas = super().create(vals_list)
        if not self.env.context.get(CTX_SISTEMA):
            # Cuotas guardadas desde el formulario (con fechas ajustadas a mano): el interés se recalcula con la TEA.
            cuotas.obligacion_id.filtered(lambda o: not o.cronograma_importado)._recalcular_intereses(forzar=True)
        return cuotas

    def write(self, vals):
        sistema = self.env.context.get(CTX_SISTEMA)
        if not sistema and ('capital' in vals or 'interes' in vals):
            raise UserError(_(
                'El capital y el interés de las cuotas los calcula el sistema y no se pueden editar. '
                'Cambie el plazo, el número de cuotas, el monto o la TEA de la obligación.'))
        if 'fecha' in vals:
            vals = dict(vals, alerta_enviada=False)
        res = super().write(vals)
        if 'fecha' in vals and not sistema:
            # Al mover el vencimiento de una cuota cambian los días de cada tramo: se recalcula el interés.
            self.obligacion_id.filtered(lambda o: not o.cronograma_importado)._recalcular_intereses(forzar=True)
        return res

    def action_pagar(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window', 'name': _('Registrar pago de cuota'),
            'res_model': 'promin.obligacion.pago.wizard', 'view_mode': 'form', 'target': 'new',
            'context': {'default_cuota_id': self.id},
        }
