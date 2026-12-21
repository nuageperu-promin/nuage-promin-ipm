# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class OcViaEmbarque(models.Model):
    _name = 'nuage.oc.via.embarque'
    _description = 'Vía de embarque de la orden de compra'
    _order = 'sequence, name'

    name = fields.Char('Vía de embarque', required=True, translate=True,
                       help='Ej.: Marítimo, Aéreo, Terrestre, Courier. Se imprime en «METHOD OF SHIPMENT» de la OC.')
    sequence = fields.Integer('Orden', default=10)
    active = fields.Boolean('Activo', default=True)
    oc_count = fields.Integer('OC con esta vía', compute='_compute_oc_count')

    _name_uniq = models.Constraint('unique(name)', 'Ya existe una vía de embarque con ese nombre.')

    def _compute_oc_count(self):
        datos = self.env['purchase.order'].sudo().with_context(active_test=False)._read_group(
            [('nuage_via_embarque_id', 'in', self.ids)], ['nuage_via_embarque_id'], ['__count'])
        cuenta = {via.id: n for via, n in datos}
        for rec in self:
            rec.oc_count = cuenta.get(rec.id, 0)

    @api.ondelete(at_uninstall=False)
    def _unlink_si_sin_oc(self):
        for rec in self:
            if rec.oc_count:
                raise UserError(_('«%s» se usa en órdenes de compra: archívela en vez de eliminarla.', rec.name))
