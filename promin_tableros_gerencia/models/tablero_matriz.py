from odoo import fields, models
from .common import SECTORES, SECTOR_SQL, factor_sql

# Matriz consolidada (hoja «DATA PRINCIPAL» del Excel de Gerencia): una fila por línea de pedido.
# Fase 1: columnas disponibles hoy en Odoo. Faltan: lote, anotaciones, diseñado, anticipos,
# datos de la OC de compra y costos adicionales (ver README).
QUERY = """
SELECT
    l.id AS id,
    l.order_id AS order_id,
    o.company_id AS company_id,
    o.partner_id AS partner_id,
    o.user_id AS vendedor_id,
    o.currency_id AS moneda_id,
    to_char(o.date_order, 'YYYY-MM') AS periodo,
    o.date_order::date AS fecha,
    o.client_order_ref AS oc_cliente,
    CASE WHEN co.code IS NULL OR co.code = 'PE' THEN 'nacional' ELSE 'exterior' END AS tipo,
    co.id AS pais_id,
    p.promin_zona_id AS zona_id,
    {sector} AS sector,
    o.promin_integrador AS integrador,
    COALESCE(p.promin_empresa_relacionada, false) AS es_relacionada,
    t.categ_id AS linea_id,
    t.promin_marca_id AS marca_id,
    t.promin_tipo_inventario AS tipo_inventario,
    l.product_id AS product_id,
    pp.default_code AS codigo,
    l.name::text AS descripcion,
    l.product_uom_qty AS cantidad,
    l.price_unit AS precio,
    l.price_subtotal * k.factor AS total_usd,
    CASE WHEN co.code IS NOT NULL AND co.code <> 'PE' THEN l.price_subtotal * k.factor ELSE 0 END AS ext_usd,
    CASE WHEN co.code IS NULL OR co.code = 'PE' THEN l.price_subtotal * k.factor ELSE 0 END AS nac_usd,
    SUM(l.price_subtotal * k.factor) OVER (PARTITION BY l.order_id) AS total_pedido_usd,
    GREATEST(l.product_uom_qty - l.qty_delivered, 0) AS cantidad_pendiente,
    CASE WHEN l.product_uom_qty > 0
         THEN l.price_subtotal * GREATEST(l.product_uom_qty - l.qty_delivered, 0) / l.product_uom_qty
         ELSE 0 END * k.factor AS pendiente_entrega_usd,
    CASE WHEN l.product_uom_qty > 0
         THEN l.price_subtotal * GREATEST(l.product_uom_qty - l.qty_invoiced, 0) / l.product_uom_qty
         ELSE 0 END * k.factor AS pendiente_facturar_usd,
    CASE WHEN l.qty_delivered >= l.product_uom_qty THEN 'terminado' ELSE 'pendiente' END AS estado_entrega,
    o.commitment_date::date AS fecha_entrega,
    guia.fecha AS fecha_guia,
    guia.numero AS nro_guia,
    COALESCE(l.purchase_price, 0) * l.product_uom_qty * k.factor AS costo_usd,
    COALESCE(l.margin, 0) * k.factor AS utilidad_usd,
    CASE WHEN l.price_subtotal > 0 THEN COALESCE(l.margin, 0) / l.price_subtotal * 100 ELSE 0 END AS margen_pct,
    CASE
        WHEN SUM(l.price_subtotal * k.factor) OVER (PARTITION BY l.order_id) >= 50000 THEN '50k'
        WHEN SUM(l.price_subtotal * k.factor) OVER (PARTITION BY l.order_id) >= 20000 THEN '20k'
        ELSE 'menor'
    END AS tramo
FROM sale_order_line l
JOIN sale_order o ON o.id = l.order_id
JOIN res_partner p ON p.id = o.partner_id
LEFT JOIN res_country co ON co.id = p.country_id
LEFT JOIN product_product pp ON pp.id = l.product_id
LEFT JOIN product_template t ON t.id = pp.product_tmpl_id
{factor}
LEFT JOIN LATERAL (
    SELECT MAX(sp.date_done)::date AS fecha,
           string_agg(sp.name, ', ' ORDER BY sp.date_done) AS numero
    FROM stock_picking sp
    JOIN stock_picking_type spt ON spt.id = sp.picking_type_id
    WHERE sp.sale_id = o.id AND sp.state = 'done' AND spt.code = 'outgoing'
) guia ON true
WHERE o.state IN ('sale', 'done') AND l.display_type IS NULL
""".format(sector=SECTOR_SQL, factor=factor_sql('o.date_order::date', 'o.currency_id', 'o.company_id'))


class ProminTableroMatriz(models.Model):
    _name = 'promin.tablero.matriz'
    _description = 'Matriz consolidada de pedidos (USD)'
    _auto = False
    _order = 'fecha desc, id desc'

    order_id = fields.Many2one('sale.order', string='Pedido', readonly=True)
    company_id = fields.Many2one('res.company', string='Compañía', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Cliente', readonly=True)
    vendedor_id = fields.Many2one('res.users', string='Vendedor', readonly=True)
    moneda_id = fields.Many2one('res.currency', string='Moneda', readonly=True)
    periodo = fields.Char(string='Periodo', readonly=True)
    fecha = fields.Date(string='Fecha', readonly=True)
    oc_cliente = fields.Char(string='OC del cliente', readonly=True)
    tipo = fields.Selection([('nacional', 'Nacional'), ('exterior', 'Exterior')],
                            string='Tipo', readonly=True)
    pais_id = fields.Many2one('res.country', string='País', readonly=True)
    zona_id = fields.Many2one('promin.zona', string='Zona', readonly=True)
    sector = fields.Selection(SECTORES, string='Sector', readonly=True)
    integrador = fields.Selection([('interno', 'Interno'), ('externo', 'Externo')],
                                  string='Integrador', readonly=True)
    es_relacionada = fields.Boolean(string='Empresa relacionada', readonly=True)
    linea_id = fields.Many2one('product.category', string='Línea', readonly=True)
    marca_id = fields.Many2one('promin.marca', string='Marca', readonly=True)
    tipo_inventario = fields.Selection(
        [('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E'), ('N', 'N')],
        string='ABC', readonly=True)
    product_id = fields.Many2one('product.product', string='Producto', readonly=True)
    codigo = fields.Char(string='Código', readonly=True)
    descripcion = fields.Char(string='Descripción', readonly=True)
    cantidad = fields.Float(string='Cantidad', readonly=True)
    precio = fields.Float(string='Precio', readonly=True, digits=(16, 4))
    total_usd = fields.Float(string='Total US$', readonly=True)
    ext_usd = fields.Float(string='Exterior US$', readonly=True)
    nac_usd = fields.Float(string='Nacional US$', readonly=True)
    total_pedido_usd = fields.Float(string='Total del pedido US$', readonly=True)
    cantidad_pendiente = fields.Float(string='Cantidad pendiente', readonly=True)
    pendiente_entrega_usd = fields.Float(string='Pendiente de entrega US$', readonly=True)
    pendiente_facturar_usd = fields.Float(string='Pendiente de facturar US$', readonly=True)
    estado_entrega = fields.Selection([('pendiente', 'Pendiente'), ('terminado', 'Terminado')],
                                      string='Estado', readonly=True)
    fecha_entrega = fields.Date(string='Fecha entrega comercial', readonly=True)
    fecha_guia = fields.Date(string='Fecha entrega guía', readonly=True)
    nro_guia = fields.Char(string='N° guía', readonly=True)
    costo_usd = fields.Float(string='Costo US$', readonly=True)
    utilidad_usd = fields.Float(string='Utilidad US$', readonly=True)
    margen_pct = fields.Float(string='Margen %', readonly=True, digits=(16, 1))
    tramo = fields.Selection(
        [('50k', '50K o más'), ('20k', '20K a 50K'), ('menor', 'Menor a 20K')],
        string='Tramo (PPV 20K & 50K)', readonly=True)

    def init(self):
        cr = self.env.cr
        cr.execute("DROP VIEW IF EXISTS %s CASCADE" % self._table)
        cr.execute("CREATE VIEW %s AS (%s)" % (self._table, QUERY))

    def action_abrir_documento(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'res_id': self.order_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
