# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
import re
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

    promin_orden_fabricacion_ids = fields.Many2many(
        'mrp.production', string='Orden de fabricación', compute='_compute_promin_fabricacion',
        search='_search_promin_orden_fabricacion_ids',
        help='Órdenes de fabricación abiertas que piden este producto como componente '
             '(las mismas que forman el Consumo en fabricación).')
    promin_orden_venta_ids = fields.Many2many(
        'sale.order', string='Órdenes de venta', compute='_compute_promin_fabricacion',
        help='Órdenes de venta relacionadas: las de las órdenes de fabricación de la columna anterior '
             'y las que tienen este producto pendiente de entregar dentro del horizonte.')

    def _search_promin_orden_fabricacion_ids(self, operator, value):
        """Buscar por orden de fabricación: reabastecimientos de los productos que esas órdenes abiertas
        piden como componente (mismo criterio que la columna: movimiento de componente activo, desde una
        ubicación dentro de la del reabastecimiento)."""
        Production = self.env['mrp.production']
        if operator in ('any', 'not any'):
            # Odoo convierte «campo ilike texto» en «campo any [(display_name, ilike, texto)]»
            prods = Production.search(value)
            positivo = operator == 'any'
        elif isinstance(value, str):
            neg = operator in ('!=', 'not ilike', 'not like', 'not in')
            op = {'!=': '=', 'not ilike': 'ilike', 'not like': 'like', 'not in': 'in'}.get(operator, operator)
            if op == 'in':
                op = '='
            prods = Production.search([('name', op, value)])
            positivo = not neg
        elif operator in ('in', 'not in', '=', '!='):
            if not value:
                ids = []
            elif isinstance(value, int):
                ids = [value]
            else:
                ids = [i for i in value if isinstance(i, int)]
            prods = Production.browse(ids)
            positivo = operator in ('in', '=')
        else:
            return [('id', '=', 0)]
        moves = self.env['stock.move'].search([
            ('raw_material_production_id', 'in', prods.ids),
            ('state', 'not in', ('done', 'cancel', 'draft')),
        ])
        pares = {(m.product_id.id, m.location_id.id) for m in moves}
        if not pares:
            return [('id', '=', 0)] if positivo else []
        dominio = []
        for prod, loc in sorted(pares):
            hoja = ['&', ('product_id', '=', prod), ('location_id', 'parent_of', loc)]
            dominio = hoja if not dominio else ['|'] + dominio + hoja
        ops = self.sudo().with_context(active_test=False).search(dominio)
        return [('id', 'in' if positivo else 'not in', ops.ids)]

    @staticmethod
    def _promin_nombres(texto):
        return [n for n in re.split(r'[,;\s]+', texto or '') if n]

    @api.depends('product_id', 'location_id', 'lead_horizon_date', 'qty_forecast', 'product_uom')
    def _compute_promin_fabricacion(self):
        for op in self:
            op.promin_consumo_fabricacion = 0.0
            op.promin_pronostico_sin_fabricacion = op.qty_forecast
            op.promin_orden_fabricacion_ids = False
            op.promin_orden_venta_ids = False
        ops = self.filtered(lambda o: o.product_id and o.location_id and o.id)
        if not ops:
            return
        Move = self.env['stock.move']
        por_ubicacion = {}
        for op in ops:
            por_ubicacion.setdefault(op.location_id, self.browse())
            por_ubicacion[op.location_id] |= op
        Sale = self.env['sale.order'] if 'sale.order' in self.env else False
        for location, grupo in por_ubicacion.items():
            moves = Move.search([
                ('product_id', 'in', grupo.product_id.ids),
                ('raw_material_production_id', '!=', False),
                ('state', 'not in', ('done', 'cancel', 'draft')),
                ('location_id', 'child_of', location.id),
                ('company_id', '=', location.company_id.id) if location.company_id else ('id', '!=', 0),
            ])
            ventas = Move
            if Sale is not False and 'sale_line_id' in Move._fields:
                # Ventas con este producto pendiente de entregar desde la ubicación
                ventas = Move.search([
                    ('product_id', 'in', grupo.product_id.ids),
                    ('sale_line_id', '!=', False),
                    ('state', 'not in', ('done', 'cancel', 'draft')),
                    ('location_id', 'child_of', location.id),
                    ('location_dest_id.usage', '=', 'customer'),
                ])
            for op in grupo:
                limite = False
                if op.lead_horizon_date:
                    limite = datetime.combine(op.lead_horizon_date, time.max)
                total = 0.0
                prods = self.env['mrp.production']
                for mv in moves.filtered(lambda m: m.product_id == op.product_id):
                    if limite and mv.date and mv.date > limite:
                        continue
                    prods |= mv.raw_material_production_id
                    # product_qty está en la unidad del producto; se pasa a la del reabastecimiento
                    total += op.product_id.uom_id._compute_quantity(
                        mv.product_qty, op.product_uom, round=False)
                # Es salida de stock: en el Pronóstico resta, se muestra en negativo
                op.promin_consumo_fabricacion = -total
                op.promin_pronostico_sin_fabricacion = op.qty_forecast + total
                op.promin_orden_fabricacion_ids = prods
                if Sale is not False:
                    nombres = set()
                    for pr in prods:
                        nombres.update(self._promin_nombres(pr.origin))
                    sales = Sale.search([('name', 'in', list(nombres))]) if nombres else Sale
                    for mv in ventas.filtered(lambda m: m.product_id == op.product_id):
                        if limite and mv.date and mv.date > limite:
                            continue
                        sales |= mv.sale_line_id.order_id
                    op.promin_orden_venta_ids = sales
