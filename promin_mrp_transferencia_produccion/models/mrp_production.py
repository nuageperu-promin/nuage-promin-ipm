# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    promin_picking_id = fields.Many2one(
        'stock.picking', string='Transferencia de componentes', copy=False, readonly=True,
        help='Transferencia interna que lleva los componentes a las Existencias de producción.')

    promin_bloquea_disponibilidad = fields.Boolean(
        compute='_compute_promin_bloquea_disponibilidad',
        help='Verdadero si la orden tiene transferencia de componentes y el usuario no es de Abastecimiento: '
             'no puede comprobar disponibilidad ni anular reservas.')

    @api.depends('promin_picking_id')
    @api.depends_context('uid')
    def _compute_promin_bloquea_disponibilidad(self):
        es_abastecimiento = self.env.user.has_group(
            'promin_mrp_transferencia_produccion.group_promin_abastecimiento')
        for mo in self:
            mo.promin_bloquea_disponibilidad = bool(mo.promin_picking_id) and not es_abastecimiento

    def action_promin_ver_transferencia(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.promin_picking_id.display_name,
            'res_model': 'stock.picking',
            'res_id': self.promin_picking_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def _promin_almacen_transfiere(self):
        self.ensure_one()
        wh = self.picking_type_id.warehouse_id
        if wh and wh.promin_transferir_componentes and wh.promin_ubicacion_produccion_id \
                and wh.int_type_id and wh.promin_ubicacion_produccion_id != self.location_src_id:
            return wh
        return False

    def _promin_preparar_transferencia(self, wh):
        """Crea la transferencia (en borrador) encadenada a los movimientos de los componentes.

        Se llama antes de confirmar la orden: así los componentes quedan «en espera de otra operación»
        y no se abastecen por otras reglas.
        """
        self.ensure_one()
        origen = self.location_src_id
        destino = wh.promin_ubicacion_produccion_id
        lineas = []
        raws = self.env['stock.move']
        for raw in self.move_raw_ids.filtered(lambda m: m.state == 'draft' and m.product_uom_qty > 0):
            producto = raw.product_id
            if producto.type != 'consu':
                continue
            raws |= raw
            lineas.append((0, 0, {
                'product_id': producto.id,
                'product_uom_qty': raw.product_uom_qty,
                'product_uom': raw.product_uom.id,
                'location_id': origen.id,
                'location_dest_id': destino.id,
                'picking_type_id': wh.int_type_id.id,
                'company_id': self.company_id.id,
                'origin': self.name,
                'procure_method': 'make_to_stock',
                'move_dest_ids': [(4, raw.id)],
            }))
        if not lineas:
            return False
        picking = self.env['stock.picking'].create({
            'picking_type_id': wh.int_type_id.id,
            'location_id': origen.id,
            'location_dest_id': destino.id,
            'origin': self.name,
            'company_id': self.company_id.id,
            'move_ids': lineas,
        })
        # La orden toma los componentes de las Existencias de producción
        raws.write({'location_id': destino.id, 'procure_method': 'make_to_order'})
        self.location_src_id = destino
        self.promin_picking_id = picking
        return picking

    def action_confirm(self):
        transferencias = self.env['stock.picking']
        for mo in self.filtered(lambda m: m.state == 'draft'):
            wh = mo._promin_almacen_transfiere()
            if wh:
                transferencias |= mo._promin_preparar_transferencia(wh) or self.env['stock.picking']
        res = super().action_confirm()
        if transferencias:
            transferencias.action_confirm()
            transferencias.action_assign()
        return res

    def action_cancel(self):
        res = super().action_cancel()
        pickings = self.promin_picking_id.filtered(lambda p: p.state not in ('done', 'cancel'))
        if pickings:
            pickings.action_cancel()
        return res
