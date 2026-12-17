from odoo import fields, models
from .common import factor_sql

# Stock valorizado a costo actual del producto (costo estándar de la compañía), en US$ al tipo de
# cambio del día. Solo ubicaciones internas de almacén (los almacenes virtuales, en tipo Tránsito,
# no se valorizan).
QUERY = """
SELECT
    MIN(sq.id) AS id,
    sq.product_id AS product_id,
    sq.company_id AS company_id,
    sl.warehouse_id AS warehouse_id,
    COALESCE(pc.parent_id, pc.id) AS familia_id,
    pc.id AS categ_id,
    t.promin_tipo_inventario AS tipo_inventario,
    SUM(sq.quantity) AS cantidad,
    COALESCE((pp.standard_price ->> sq.company_id::text)::numeric, 0) * k.factor AS costo_unit_usd,
    SUM(sq.quantity) * COALESCE((pp.standard_price ->> sq.company_id::text)::numeric, 0) * k.factor AS valor_usd
FROM stock_quant sq
JOIN stock_location sl ON sl.id = sq.location_id
JOIN product_product pp ON pp.id = sq.product_id
JOIN product_template t ON t.id = pp.product_tmpl_id
LEFT JOIN product_category pc ON pc.id = t.categ_id
JOIN res_company co ON co.id = sq.company_id
{factor}
WHERE sl.usage = 'internal' AND sl.warehouse_id IS NOT NULL
GROUP BY sq.product_id, sq.company_id, sl.warehouse_id, pc.id, pc.parent_id,
         t.promin_tipo_inventario, pp.standard_price, k.factor
HAVING SUM(sq.quantity) <> 0
""".format(factor=factor_sql('CURRENT_DATE', 'co.currency_id', 'sq.company_id'))


class ProminTableroInventario(models.Model):
    _name = 'promin.tablero.inventario'
    _description = 'Inventario ABC valorizado (USD)'
    _auto = False
    _order = 'valor_usd desc'

    product_id = fields.Many2one('product.product', string='Producto', readonly=True)
    company_id = fields.Many2one('res.company', string='Compañía', readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Almacén', readonly=True)
    familia_id = fields.Many2one('product.category', string='Familia', readonly=True)
    categ_id = fields.Many2one('product.category', string='Subfamilia / categoría', readonly=True)
    tipo_inventario = fields.Selection(
        [('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E'), ('N', 'N')],
        string='Tipo de Inventario', readonly=True)
    cantidad = fields.Float(string='Stock', readonly=True)
    costo_unit_usd = fields.Float(string='Costo unitario US$', readonly=True, digits=(16, 4))
    valor_usd = fields.Float(string='Valor del stock US$', readonly=True)

    def init(self):
        cr = self.env.cr
        cr.execute("DROP VIEW IF EXISTS %s CASCADE" % self._table)
        cr.execute("CREATE VIEW %s AS (%s)" % (self._table, QUERY))
