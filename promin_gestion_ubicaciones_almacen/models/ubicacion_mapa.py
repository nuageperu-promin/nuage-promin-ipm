# -*- coding: utf-8 -*-
from odoo import fields, models

QUERY = """
SELECT
    sl.id AS id,
    sl.id AS location_id,
    sl.company_id AS company_id,
    sl.warehouse_id AS warehouse_id,
    sl.promin_zona AS zona,
    sl.promin_columna AS columna,
    sl.promin_nivel AS nivel,
    1 AS ubicaciones,
    COUNT(DISTINCT sq.product_id) AS productos,
    COALESCE(SUM(sq.quantity), 0) AS cantidad,
    CASE WHEN COALESCE(SUM(sq.quantity), 0) > 0 THEN 1 ELSE 0 END AS ocupadas
FROM stock_location sl
LEFT JOIN stock_quant sq ON sq.location_id = sl.id AND sq.quantity > 0
WHERE sl.active IS TRUE AND sl.usage = 'internal' AND sl.promin_zona IS NOT NULL
GROUP BY sl.id
"""


class UbicacionMapa(models.Model):
    _name = 'promin.ubicacion.mapa'
    _description = 'Mapa de ubicaciones (ocupación)'
    _auto = False
    _order = 'zona, columna, nivel'

    location_id = fields.Many2one('stock.location', string='Ubicación', readonly=True)
    company_id = fields.Many2one('res.company', string='Compañía', readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Almacén', readonly=True)
    zona = fields.Char(string='Zona', readonly=True)
    columna = fields.Integer(string='Columna', readonly=True, group_operator=False)
    nivel = fields.Char(string='Nivel', readonly=True)
    ubicaciones = fields.Integer(string='Ubicaciones', readonly=True)
    ocupadas = fields.Integer(string='Ocupadas', readonly=True)
    productos = fields.Integer(string='Productos distintos', readonly=True)
    cantidad = fields.Float(string='Cantidad en stock', readonly=True)

    def init(self):
        cr = self.env.cr
        cr.execute("DROP VIEW IF EXISTS %s CASCADE" % self._table)
        cr.execute("CREATE VIEW %s AS (%s)" % (self._table, QUERY))
