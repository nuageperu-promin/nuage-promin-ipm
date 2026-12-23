# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from datetime import datetime, time

from odoo import api, fields, models


class StockWarehouseOrderpoint(models.Model):
    _inherit = 'stock.warehouse.orderpoint'

    promin_consumo_fabricacion = fields.Float(
        string='Consumo en fabricación',
        compute='_compute_promin_fabricacion',
        digits='Product Unit',
        help='Cantidad que piden como componente las órdenes de fabricación abiertas, '
             'dentro del horizonte (días) del reabastecimiento. Ya está incluida en el Pronóstico.',
    )
    promin_pronostico_sin_fabricacion = fields.Float(
        string='Pronóstico sin fabricación',
        compute='_compute_promin_fabricacion',
        digits='Product Unit',
        help='Pronóstico sin contar el consumo de las órdenes de fabricación: '
             'solo ventas, compras y demás operaciones habituales.',
    )

    @api.depends('product_id', 'location_id', 'lead_horizon_date', 'qty_forecast', 'product_uom')
    def _compute_promin_fabricacion(self):
        for op in self:
            op.promin_consumo_fabricacion = 0.0
            op.promin_pronostico_sin_fabricacion = op.qty_forecast
        ops = self.filtered(lambda o: o.product_id and o.location_id and o.id)
        if not ops:
            return
        Move = self.env['stock.move']
        por_ubicacion = {}
        for op in ops:
            por_ubicacion.setdefault(op.location_id, self.browse())
            por_ubicacion[op.location_id] |= op
        for location, grupo in por_ubicacion.items():
            moves = Move.search([
                ('product_id', 'in', grupo.product_id.ids),
                ('raw_material_production_id', '!=', False),
                ('state', 'not in', ('done', 'cancel', 'draft')),
                ('location_id', 'child_of', location.id),
                ('company_id', '=', location.company_id.id) if location.company_id else ('id', '!=', 0),
            ])
            for op in grupo:
                limite = False
                if op.lead_horizon_date:
                    limite = datetime.combine(op.lead_horizon_date, time.max)
                total = 0.0
                for mv in moves.filtered(lambda m: m.product_id == op.product_id):
                    if limite and mv.date and mv.date > limite:
                        continue
                    # product_qty está en la unidad del producto; se pasa a la del reabastecimiento
                    total += op.product_id.uom_id._compute_quantity(
                        mv.product_qty, op.product_uom, round=False)
                # Es salida de stock: en el Pronóstico resta, se muestra en negativo
                op.promin_consumo_fabricacion = -total
                op.promin_pronostico_sin_fabricacion = op.qty_forecast + total
