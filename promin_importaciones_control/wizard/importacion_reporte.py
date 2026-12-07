# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ImportacionWizard(models.TransientModel):
    _name = 'promin.importacion.wizard'
    _description = 'Control de importaciones'

    fecha_desde = fields.Date(
        string='OC desde', required=True,
        default=lambda self: fields.Date.context_today(self).replace(month=1, day=1))
    fecha_hasta = fields.Date(string='OC hasta', required=True, default=fields.Date.context_today)
    tipo_oc_ids = fields.Many2many(
        'nuage.oc.tipo', string='Tipos de OC', default=lambda self: self._default_tipos(),
        help='Tipos de orden de compra que se consideran importación (por defecto «Importación», PMI).')
    partner_ids = fields.Many2many('res.partner', string='Proveedores',
                                   help='Vacío = todos los proveedores.')
    incluir_borradores = fields.Boolean(
        string='Incluir costos en destino sin validar',
        help='Por defecto solo cuentan los costos en destino validados.')
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)

    @api.model
    def _default_tipos(self):
        return self.env['nuage.oc.tipo'].search([('codigo', '=', 'PMI')])

    def _crear_lineas(self):
        self.ensure_one()
        if not self.tipo_oc_ids:
            raise UserError(_('Elija al menos un tipo de OC de importación.'))
        company = self.company_id
        ccur = company.currency_id
        dom = [('company_id', '=', company.id), ('state', 'in', ('purchase', 'done')),
               ('nuage_tipo_oc', 'in', self.tipo_oc_ids.ids),
               ('date_order', '>=', fields.Datetime.to_datetime(self.fecha_desde)),
               ('date_order', '<', fields.Datetime.to_datetime(self.fecha_hasta + timedelta(days=1)))]
        if self.partner_ids:
            dom.append(('partner_id', 'in', self.partner_ids.ids))
        ordenes = self.env['purchase.order'].search(dom, order='date_order, id')
        if not ordenes:
            raise UserError(_('No hay órdenes de compra de importación confirmadas en ese rango.'))
        estados = ['done'] + (['draft'] if self.incluir_borradores else [])
        ajustes = self.env['stock.valuation.adjustment.lines'].search([
            ('move_id.purchase_line_id.order_id', 'in', ordenes.ids), ('cost_id.state', 'in', estados)])
        gastos = {}  # (orden, costo en destino, línea de costo) -> monto en moneda de la compañía
        for aj in ajustes:
            clave = (aj.move_id.purchase_line_id.order_id.id, aj.cost_id.id, aj.cost_line_id.id)
            gastos[clave] = gastos.get(clave, 0.0) + aj.additional_landed_cost
        Linea = self.env['promin.importacion.linea']
        Linea.search([('create_uid', '=', self.env.uid)]).unlink()
        cost_lines = {c.id: c for c in ajustes.mapped('cost_line_id')}
        costos = {c.id: c for c in ajustes.mapped('cost_id')}
        vals = []
        for oc in ordenes:
            fecha = (oc.date_order or fields.Datetime.now()).date()
            base = {
                'order_id': oc.id, 'partner_id': oc.partner_id.id, 'tipo_oc_id': oc.nuage_tipo_oc.id,
                'fecha_oc': fecha, 'oc_currency_id': oc.currency_id.id, 'total_oc': oc.amount_total,
                'currency_id': ccur.id,
            }
            vals.append(dict(base, tipo_linea='mercaderia', concepto=_('Mercadería (OC)'),
                             monto=oc.currency_id._convert(oc.amount_untaxed, ccur, company, fecha)))
            propios = [(k, m) for k, m in gastos.items() if k[0] == oc.id]
            if not propios:
                vals.append(dict(base, tipo_linea='gasto', concepto=_('Sin gastos registrados'), monto=0.0))
            for (_oc, costo_id, linea_id), monto in propios:
                cl, costo = cost_lines[linea_id], costos[costo_id]
                vals.append(dict(
                    base, tipo_linea='gasto', concepto=cl.product_id.display_name or cl.name or _('Gasto'),
                    costo_destino=costo.name, fecha_costo=costo.date, factura_id=costo.vendor_bill_id.id,
                    monto=monto))
        Linea.create(vals)

    def _accion(self, modos):
        self._crear_lineas()
        return {
            'type': 'ir.actions.act_window', 'name': _('Control de importaciones'),
            'res_model': 'promin.importacion.linea', 'view_mode': modos,
            'domain': [('create_uid', '=', self.env.uid)],
        }

    def action_ver_pivote(self):
        return self._accion('pivot,list,graph')

    def action_ver_lista(self):
        return self._accion('list,pivot,graph')


class ImportacionLinea(models.TransientModel):
    _name = 'promin.importacion.linea'
    _description = 'Control de importaciones: línea'
    _order = 'fecha_oc, order_id, tipo_linea desc, concepto'

    order_id = fields.Many2one('purchase.order', string='Orden de compra', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Proveedor', readonly=True)
    tipo_oc_id = fields.Many2one('nuage.oc.tipo', string='Tipo de OC', readonly=True)
    fecha_oc = fields.Date(string='Fecha de la OC', readonly=True)
    oc_currency_id = fields.Many2one('res.currency', string='Moneda de la OC', readonly=True)
    total_oc = fields.Monetary(string='Total de la OC', currency_field='oc_currency_id', readonly=True,
                               aggregator=False)
    tipo_linea = fields.Selection([('mercaderia', 'Mercadería'), ('gasto', 'Gasto')], string='Clase', readonly=True)
    concepto = fields.Char(string='Concepto', readonly=True)
    costo_destino = fields.Char(string='Costo en destino', readonly=True)
    fecha_costo = fields.Date(string='Fecha del gasto', readonly=True)
    factura_id = fields.Many2one('account.move', string='Factura del gasto', readonly=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', readonly=True)
    monto = fields.Monetary(string='Monto (moneda de la compañía)', currency_field='currency_id', readonly=True)
