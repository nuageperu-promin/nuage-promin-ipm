# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
import re

from odoo import api, fields, models


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    promin_orden_fabricacion_ids = fields.Many2many(
        'mrp.production', string='Orden de fabricación', compute='_compute_promin_origen_docs',
        help='Órdenes de fabricación de las que proviene esta compra (por los movimientos de sus líneas '
             'o por el campo Origen).')
    promin_orden_venta_ids = fields.Many2many(
        'sale.order', string='Órdenes de venta (origen)', compute='_compute_promin_origen_docs',
        help='Órdenes de venta relacionadas: la indicada en la orden de compra, la del abastecimiento '
             'o la de la orden de fabricación de origen.')

    @staticmethod
    def _promin_nombres(texto):
        return [n for n in re.split(r'[,;\s]+', texto or '') if n]

    @api.depends('origin', 'promin_sale_order_id', 'order_line.move_dest_ids')
    def _compute_promin_origen_docs(self):
        Production = self.env['mrp.production']
        Sale = self.env['sale.order']
        # Nombres escritos en «Origen» de las compras y de las órdenes de fabricación halladas
        nombres = set()
        for po in self:
            nombres.update(self._promin_nombres(po.origin))
        prod_por_nombre = {}
        sale_por_nombre = {}
        if nombres:
            for p in Production.search([('name', 'in', list(nombres))]):
                prod_por_nombre.setdefault(p.name, Production)
                prod_por_nombre[p.name] |= p
            for s in Sale.search([('name', 'in', list(nombres))]):
                sale_por_nombre.setdefault(s.name, Sale)
                sale_por_nombre[s.name] |= s
        for po in self:
            destinos = po.order_line.move_dest_ids
            prods = destinos.raw_material_production_id | destinos.production_id
            sales = po.promin_sale_order_id
            for n in self._promin_nombres(po.origin):
                prods |= prod_por_nombre.get(n, Production)
                sales |= sale_por_nombre.get(n, Sale)
            # En Odoo 19 ya no existe procurement.group: se usa la línea de venta del movimiento si existe
            if 'sale_line_id' in destinos._fields:
                sales |= destinos.sale_line_id.order_id
            # Venta de origen de las órdenes de fabricación (por su campo Origen)
            nombres_mo = set()
            for p in prods:
                nombres_mo.update(self._promin_nombres(p.origin))
            if nombres_mo:
                sales |= Sale.search([('name', 'in', list(nombres_mo))])
            po.promin_orden_fabricacion_ids = prods
            po.promin_orden_venta_ids = sales
