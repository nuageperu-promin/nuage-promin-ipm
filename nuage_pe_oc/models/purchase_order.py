# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    nuage_tipo_oc = fields.Many2one(
        'nuage.oc.tipo', string='Tipo de OC', default=lambda self: self._nuage_tipo_defecto(),
        copy=True, index=True, ondelete='restrict', domain=[('active', '=', True)],
        help='Define el prefijo de la numeración (PML, PMI, PMS...). Los tipos se administran en '
             'Compras → Configuración → Tipos de OC. El formato PDF (local o importación) se elige al imprimir.')

    nuage_via_embarque_id = fields.Many2one(
        'nuage.oc.via.embarque', string='Vía de embarque', copy=True, index=True, ondelete='restrict',
        domain=[('active', '=', True)],
        help='Se imprime en «METHOD OF SHIPMENT» del PDF. Las opciones se administran en '
             'Compras → Configuración → Vías de embarque.')

    @api.model
    def _nuage_tipo_defecto(self):
        Tipo = self.env['nuage.oc.tipo']
        return Tipo.search([('codigo', '=', 'PML')], limit=1) or Tipo.search([], limit=1)

    @api.model_create_multi
    def create(self, vals_list):
        """Numera con PMS/PMI si la compañía lo tiene activo.

        Se asigna el nombre antes de llamar al create nativo, que solo numera
        cuando el nombre sigue siendo «New».
        """
        for vals in vals_list:
            if vals.get('name', 'New') not in ('New', '/', False):
                continue
            company = self.env['res.company'].browse(
                vals.get('company_id') or self.env.company.id)
            if not company.nuage_oc_usar_formato:
                continue
            tipo = self.env['nuage.oc.tipo'].browse(
                vals.get('nuage_tipo_oc') or self.env.context.get('default_nuage_tipo_oc') or 0).exists()
            tipo = tipo or self._nuage_tipo_defecto()
            if not tipo:
                continue
            vals['nuage_tipo_oc'] = tipo.id
            numero = tipo.sudo().sequence_id.with_company(company).next_by_id()
            if numero:
                vals['name'] = numero
        return super().create(vals_list)
