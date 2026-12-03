from odoo import fields, models

# Comparativo año contra año (hojas «Análisis comp. de Rep. pedidos» y «COMPARATIVO PEDIDOS VS VENTAS»
# del Excel de Gerencia): por línea y por sector, sin empresas relacionadas, en US$.
# Una fila por dimensión, valor y año. Para el año en curso el comparativo «a la misma fecha» pone
# el acumulado a hoy contra el mismo periodo del año anterior.
QUERY = """
WITH base AS (
    SELECT tp.company_id, 'Línea' AS dimension, COALESCE(pc.name, 'SIN LÍNEA') AS valor,
           EXTRACT(year FROM tp.fecha)::int AS anio, tp.fecha, tp.pedido_usd, tp.facturado_usd
    FROM promin_tablero_pedido tp
    LEFT JOIN product_category pc ON pc.id = tp.linea_id
    WHERE NOT tp.es_relacionada
    UNION ALL
    SELECT tp.company_id, 'Sector', UPPER(tp.sector),
           EXTRACT(year FROM tp.fecha)::int, tp.fecha, tp.pedido_usd, tp.facturado_usd
    FROM promin_tablero_pedido tp
    WHERE NOT tp.es_relacionada
), anual AS (
    SELECT company_id, dimension, valor, anio,
           SUM(pedido_usd) AS pedido, SUM(facturado_usd) AS facturado
    FROM base GROUP BY company_id, dimension, valor, anio
)
SELECT
    row_number() OVER (ORDER BY a.company_id, a.dimension, a.valor, a.anio) AS id,
    a.company_id AS company_id,
    a.dimension AS dimension,
    a.valor AS valor,
    a.anio::text AS anio,
    a.pedido AS pedido_usd,
    COALESCE(p.pedido, 0) AS pedido_ant_usd,
    a.pedido - COALESCE(p.pedido, 0) AS crec_usd,
    CASE WHEN COALESCE(p.pedido, 0) > 0 THEN (a.pedido - p.pedido) / p.pedido * 100 END AS crec_pct,
    a.pedido / NULLIF(SUM(a.pedido) OVER (PARTITION BY a.company_id, a.dimension, a.anio), 0) * 100 AS participacion_pct,
    COALESCE(m.monto, 0) AS pedido_ant_mismo_usd,
    a.pedido - COALESCE(m.monto, 0) AS crec_mismo_usd,
    CASE WHEN COALESCE(m.monto, 0) > 0 THEN (a.pedido - m.monto) / m.monto * 100 END AS crec_mismo_pct,
    a.facturado AS facturado_usd,
    CASE WHEN a.pedido > 0 THEN a.facturado / a.pedido * 100 END AS pct_facturado
FROM anual a
LEFT JOIN anual p ON p.company_id = a.company_id AND p.dimension = a.dimension
                 AND p.valor = a.valor AND p.anio = a.anio - 1
LEFT JOIN LATERAL (
    SELECT SUM(b.pedido_usd) AS monto
    FROM base b
    WHERE b.company_id = a.company_id AND b.dimension = a.dimension AND b.valor = a.valor
      AND b.anio = a.anio - 1
      AND b.fecha <= (CASE WHEN a.anio = EXTRACT(year FROM CURRENT_DATE)::int
                           THEN CURRENT_DATE ELSE make_date(a.anio, 12, 31) END - INTERVAL '1 year')
) m ON true
"""


class ProminTableroComparativo(models.Model):
    _name = 'promin.tablero.comparativo'
    _description = 'Comparativo de pedidos año contra año (USD)'
    _auto = False
    _order = 'dimension, valor, anio desc'

    company_id = fields.Many2one('res.company', string='Compañía', readonly=True)
    dimension = fields.Char(string='Análisis por', readonly=True)
    valor = fields.Char(string='Línea / Sector', readonly=True)
    anio = fields.Char(string='Año', readonly=True)
    pedido_usd = fields.Float(string='Pedidos US$', readonly=True)
    pedido_ant_usd = fields.Float(string='Pedidos año anterior US$', readonly=True)
    crec_usd = fields.Float(string='Crecimiento / disminución US$', readonly=True)
    crec_pct = fields.Float(string='% vs año anterior', readonly=True, digits=(16, 1))
    participacion_pct = fields.Float(string='% participación', readonly=True, digits=(16, 1))
    pedido_ant_mismo_usd = fields.Float(string='Año anterior a la misma fecha US$', readonly=True)
    crec_mismo_usd = fields.Float(string='Crec. a la misma fecha US$', readonly=True)
    crec_mismo_pct = fields.Float(string='% a la misma fecha', readonly=True, digits=(16, 1))
    facturado_usd = fields.Float(string='Facturado US$', readonly=True)
    pct_facturado = fields.Float(string='% facturado', readonly=True, digits=(16, 1))

    def init(self):
        cr = self.env.cr
        cr.execute("DROP VIEW IF EXISTS %s CASCADE" % self._table)
        cr.execute("CREATE VIEW %s AS (%s)" % (self._table, QUERY))
