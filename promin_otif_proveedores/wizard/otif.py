# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, fields, models
from odoo.exceptions import UserError

from odoo.addons.nuage_vendor_evaluation.models.vendor_evaluation import RATINGS


class OtifWizard(models.TransientModel):
    _name = 'promin.otif.wizard'
    _description = 'OTIF de proveedores'

    fecha_desde = fields.Date(
        string='Períodos desde', required=True,
        default=lambda self: fields.Date.context_today(self).replace(month=1, day=1))
    fecha_hasta = fields.Date(string='Períodos hasta', required=True, default=fields.Date.context_today)
    partner_ids = fields.Many2many('res.partner', string='Proveedores', help='Vacío = todos los proveedores.')
    meta_pct = fields.Float(string='Meta OTIF (%)', default=95.0, digits=(5, 1),
                            help='Porcentaje de recepciones a tiempo que se espera del proveedor.')
    incluir_borradores = fields.Boolean(
        string='Incluir evaluaciones en borrador', help='Por defecto solo cuentan las evaluaciones confirmadas.')
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)

    @staticmethod
    def _pct(a_tiempo, total):
        return a_tiempo / total * 100.0 if total else 0.0

    def _cumple(self, pct, total):
        if not total:
            return False
        return 'cumple' if pct + 1e-9 >= self.meta_pct else 'no_cumple'

    def _crear_lineas(self):
        self.ensure_one()
        estados = ['confirmed'] + (['draft'] if self.incluir_borradores else [])
        dom = [('company_id', '=', self.company_id.id), ('state', 'in', estados),
               ('date_from', '>=', self.fecha_desde), ('date_to', '<=', self.fecha_hasta)]
        if self.partner_ids:
            dom.append(('partner_id', 'in', self.partner_ids.ids))
        evaluaciones = self.env['nuage.vendor.evaluation'].search(dom, order='partner_id, date_from')
        if not evaluaciones:
            raise UserError(_('No hay evaluaciones de proveedores en ese rango. Revise las fechas '
                              'o incluya las evaluaciones en borrador.'))
        Linea = self.env['promin.otif.linea']
        Linea.search([('create_uid', '=', self.env.uid)]).unlink()
        vals = []
        por_proveedor = {}
        for ev in evaluaciones:
            tarde = ev.deliveries_total - ev.deliveries_on_time
            vals.append({
                'tipo': 'detalle', 'partner_id': ev.partner_id.id, 'evaluation_id': ev.id,
                'numero': ev.name, 'date_from': ev.date_from, 'date_to': ev.date_to, 'state': ev.state,
                'rating': ev.rating or False, 'nota': ev.total_score, 'n_evaluaciones': 1,
                'deliveries_total': ev.deliveries_total, 'deliveries_on_time': ev.deliveries_on_time,
                'deliveries_late': tarde, 'otif_pct': ev.on_time_rate, 'meta_pct': self.meta_pct,
                'cumple': self._cumple(ev.on_time_rate, ev.deliveries_total),
            })
            acc = por_proveedor.setdefault(ev.partner_id, {'n': 0, 'total': 0, 'a_tiempo': 0,
                                                           'desde': ev.date_from, 'hasta': ev.date_to})
            acc['n'] += 1
            acc['total'] += ev.deliveries_total
            acc['a_tiempo'] += ev.deliveries_on_time
            acc['desde'] = min(acc['desde'], ev.date_from)
            acc['hasta'] = max(acc['hasta'], ev.date_to)
        for partner, acc in por_proveedor.items():
            pct = self._pct(acc['a_tiempo'], acc['total'])
            vals.append({
                'tipo': 'resumen', 'partner_id': partner.id, 'date_from': acc['desde'], 'date_to': acc['hasta'],
                'n_evaluaciones': acc['n'], 'deliveries_total': acc['total'],
                'deliveries_on_time': acc['a_tiempo'], 'deliveries_late': acc['total'] - acc['a_tiempo'],
                'otif_pct': pct, 'meta_pct': self.meta_pct, 'cumple': self._cumple(pct, acc['total']),
            })
        Linea.create(vals)

    def _accion(self, tipo, nombre, modos):
        self._crear_lineas()
        return {
            'type': 'ir.actions.act_window', 'name': nombre, 'res_model': 'promin.otif.linea',
            'view_mode': modos, 'domain': [('create_uid', '=', self.env.uid), ('tipo', '=', tipo)],
        }

    def action_ver_resumen(self):
        return self._accion('resumen', _('OTIF por proveedor'), 'list,graph')

    def action_ver_detalle(self):
        return self._accion('detalle', _('OTIF por evaluación'), 'list,pivot')


class OtifLinea(models.TransientModel):
    _name = 'promin.otif.linea'
    _description = 'OTIF de proveedores: línea'
    _order = 'partner_id, date_from, id'

    tipo = fields.Selection([('resumen', 'Resumen por proveedor'), ('detalle', 'Detalle por evaluación')],
                            readonly=True)
    partner_id = fields.Many2one('res.partner', string='Proveedor', readonly=True)
    evaluation_id = fields.Many2one('nuage.vendor.evaluation', string='Evaluación', readonly=True)
    numero = fields.Char(string='Número', readonly=True)
    date_from = fields.Date(string='Desde', readonly=True)
    date_to = fields.Date(string='Hasta', readonly=True)
    state = fields.Selection([('draft', 'Borrador'), ('confirmed', 'Confirmada')], string='Estado', readonly=True)
    rating = fields.Selection(RATINGS, string='Categoría', readonly=True)
    nota = fields.Float(string='Nota final (0-100)', digits=(5, 1), readonly=True, aggregator='avg')
    n_evaluaciones = fields.Integer(string='Evaluaciones', readonly=True)
    deliveries_total = fields.Integer(string='Recepciones del período', readonly=True)
    deliveries_on_time = fields.Integer(string='Recepciones a tiempo', readonly=True)
    deliveries_late = fields.Integer(string='Recepciones fuera de plazo', readonly=True)
    otif_pct = fields.Float(string='% a tiempo (OTIF)', digits=(5, 1), readonly=True, aggregator='avg')
    meta_pct = fields.Float(string='Meta (%)', digits=(5, 1), readonly=True, aggregator='avg')
    cumple = fields.Selection([('cumple', 'Cumple la meta'), ('no_cumple', 'No cumple')], string='Meta', readonly=True)
