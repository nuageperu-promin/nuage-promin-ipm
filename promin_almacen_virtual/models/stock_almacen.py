# -*- coding: utf-8 -*-
from odoo import fields, models, tools


class StockAlmacen(models.Model):
    _name = 'promin.stock.almacen'
    _description = 'Stock por almacén'
    _auto = False
    _order = 'warehouse_id, product_id'

    product_id = fields.Many2one('product.product', string='Producto', readonly=True)
    categ_id = fields.Many2one('product.category', string='Categoría', readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Almacén', readonly=True)
    company_id = fields.Many2one('res.company', string='Compañía', readonly=True)
    virtual = fields.Boolean(string='Almacén virtual', readonly=True)
    dias = fields.Integer(string='Días para disponer', readonly=True)
    disponibilidad = fields.Char(string='Disponibilidad', readonly=True)
    cantidad = fields.Float(string='En existencia', readonly=True, digits='Product Unit')
    disponible = fields.Float(string='Disponible', readonly=True, digits='Product Unit')

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT MIN(sq.id) AS id,
                       sq.product_id,
                       pt.categ_id,
                       sl.warehouse_id,
                       sq.company_id,
                       COALESCE(sw.promin_virtual, FALSE) AS virtual,
                       COALESCE(sw.promin_dias_disponibilidad, 0) AS dias,
                       CASE WHEN COALESCE(sw.promin_virtual, FALSE)
                            THEN sw.promin_dias_disponibilidad::text || ' días'
                            ELSE 'Inmediato' END AS disponibilidad,
                       SUM(sq.quantity) AS cantidad,
                       SUM(sq.quantity - sq.reserved_quantity) AS disponible
                  FROM stock_quant sq
                  JOIN stock_location sl ON sl.id = sq.location_id
                  JOIN stock_warehouse sw ON sw.id = sl.warehouse_id
                  JOIN product_product pp ON pp.id = sq.product_id
                  JOIN product_template pt ON pt.id = pp.product_tmpl_id
                 WHERE sl.usage = 'internal'
                 GROUP BY sq.product_id, pt.categ_id, sl.warehouse_id, sq.company_id,
                          sw.promin_virtual, sw.promin_dias_disponibilidad
                HAVING SUM(sq.quantity) <> 0
            )
        """ % self._table)
