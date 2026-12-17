# -*- coding: utf-8 -*-
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class AbcdeCorrida(models.Model):
    _name = 'promin.abcde.corrida'
    _description = 'Corrida de clasificación ABCDE'
    _order = 'id desc'

    name = fields.Char(string='Referencia', compute='_compute_name', store=True)
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda s: s.env.company, readonly=True)
    fecha = fields.Datetime(string='Fecha', default=fields.Datetime.now, readonly=True)
    fecha_corte = fields.Date(string='Fecha de corte', readonly=True)
    ventana_meses = fields.Integer(string='Ventana (meses)', readonly=True)
    movimiento = fields.Char(string='Criterio de movimiento', readonly=True)
    total = fields.Integer(string='Productos evaluados', readonly=True)
    cambiados = fields.Integer(string='Productos que cambiaron', readonly=True)
    linea_ids = fields.One2many('promin.abcde.corrida.linea', 'corrida_id', string='Cambios',
                                readonly=True)

    def action_ver_cambios(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cambios ABCDE - %s' % self.name,
            'res_model': 'promin.abcde.corrida.linea',
            'view_mode': 'list',
            'views': [(self.env.ref('promin_abcde_rotacion.view_abcde_linea_list').id, 'list')],
            'search_view_id': self.env.ref('promin_abcde_rotacion.view_abcde_linea_search').id,
            'domain': [('corrida_id', '=', self.id)],
        }

    @api.depends('fecha', 'company_id')
    def _compute_name(self):
        for r in self:
            r.name = 'ABCDE %s - %s' % (
                fields.Datetime.to_string(r.fecha)[:10] if r.fecha else '',
                r.company_id.name or '')

    @api.model
    def _clasificar(self, company, meses, meses_largo=None):
        """A/B/C por meses con movimiento en la ventana corta (12);
        D: movimiento en la ventana larga (18) sin llegar a C; E: sin movimiento."""
        if meses_largo is None:
            meses_largo = meses
        if meses >= company.promin_abc_min_a:
            return 'A'
        if meses >= company.promin_abc_min_b:
            return 'B'
        if meses >= company.promin_abc_min_c:
            return 'C'
        if meses_largo >= company.promin_abc_min_d:
            return 'D'
        return 'E'

    @api.model
    def _meses_con_movimiento(self, company, desde_corto, desde_largo, hasta):
        """{product_template_id: (meses ventana corta, meses ventana larga)}."""
        if company.promin_abc_movimiento == 'ventas':
            filtro = "AND dest.usage = 'customer' AND src.usage = 'internal'"
        elif company.promin_abc_movimiento == 'salidas':
            filtro = "AND dest.usage IN ('customer', 'production') AND src.usage = 'internal'"
        else:
            filtro = "AND src.usage <> 'inventory' AND dest.usage <> 'inventory'"
        self.env.cr.execute("""
            SELECT pp.product_tmpl_id,
                   COUNT(DISTINCT date_trunc('month', sm.date))
                       FILTER (WHERE sm.date >= %%s),
                   COUNT(DISTINCT date_trunc('month', sm.date))
              FROM stock_move sm
              JOIN product_product pp ON pp.id = sm.product_id
              JOIN stock_location src ON src.id = sm.location_id
              JOIN stock_location dest ON dest.id = sm.location_dest_id
             WHERE sm.state = 'done'
               AND sm.company_id = %%s
               AND sm.date >= %%s AND sm.date < %%s
               %s
             GROUP BY pp.product_tmpl_id
        """ % filtro, (desde_corto, company.id, desde_largo, hasta))
        return {r[0]: (r[1], r[2]) for r in self.env.cr.fetchall()}

    @api.model
    def _ejecutar(self, company):
        hoy = fields.Date.context_today(self)
        desde_corto = hoy - relativedelta(months=company.promin_abc_ventana_abc)
        desde_largo = hoy - relativedelta(months=company.promin_abc_ventana_meses)
        hasta = hoy + relativedelta(days=1)
        meses = self._meses_con_movimiento(company, desde_corto, desde_largo, hasta)
        Producto = self.env['product.template'].with_company(company).sudo()
        productos = Producto.search([
            ('is_storable', '=', True),
            ('promin_abc_excluir', '=', False),
            ('company_id', 'in', [False, company.id]),
        ])
        lineas = []
        for p in productos:
            m, ml = meses.get(p.id, (0, 0))
            if ml == 0 and p.create_date and p.create_date.date() > desde_largo:
                # Producto nuevo sin movimiento: aún no puede considerarse E.
                # Si no tiene tipo, queda como N (nuevo); si ya tiene uno, no se toca.
                vals = {'promin_abc_meses': 0, 'promin_abc_meses_largo': 0,
                        'promin_abc_fecha': hoy}
                if not p.promin_tipo_inventario:
                    vals['promin_tipo_inventario'] = 'N'
                    lineas.append((0, 0, {
                        'product_tmpl_id': p.id, 'anterior': False,
                        'nuevo': 'N', 'meses': 0, 'meses_largo': 0}))
                p.write(vals)
                continue
            nuevo = self._clasificar(company, m, ml)
            anterior = p.promin_tipo_inventario
            vals = {'promin_abc_meses': m, 'promin_abc_meses_largo': ml,
                    'promin_abc_fecha': hoy}
            if nuevo != anterior:
                vals['promin_tipo_inventario'] = nuevo
                lineas.append((0, 0, {
                    'product_tmpl_id': p.id, 'anterior': anterior or False,
                    'nuevo': nuevo, 'meses': m, 'meses_largo': ml}))
            p.write(vals)
        return self.create({
            'company_id': company.id,
            'fecha_corte': hoy,
            'ventana_meses': company.promin_abc_ventana_meses,
            'movimiento': dict(company._fields['promin_abc_movimiento'].selection)[
                company.promin_abc_movimiento],
            'total': len(productos),
            'cambiados': len(lineas),
            'linea_ids': lineas,
        })

    @api.model
    def _cron_recalcular(self):
        for company in self.env['res.company'].search([('promin_abc_auto', '=', True)]):
            self._ejecutar(company)


class AbcdeCorridaLinea(models.Model):
    _name = 'promin.abcde.corrida.linea'
    _description = 'Cambio de tipo de inventario en una corrida ABCDE'
    _order = 'product_tmpl_id'

    corrida_id = fields.Many2one('promin.abcde.corrida', required=True, ondelete='cascade',
                                 index=True)
    product_tmpl_id = fields.Many2one('product.template', string='Producto', required=True,
                                      ondelete='cascade')
    anterior = fields.Selection([('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E'), ('N', 'N')],
                                string='Tipo anterior')
    nuevo = fields.Selection([('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E'), ('N', 'N')],
                             string='Tipo nuevo')
    meses = fields.Integer(string='Meses con mov. (12 m)')
    meses_largo = fields.Integer(string='Meses con mov. (18 m)')
    default_code = fields.Char(related='product_tmpl_id.default_code', string='Referencia interna')
    categ_id = fields.Many2one(related='product_tmpl_id.categ_id', string='Categoría')
    marca_id = fields.Many2one(related='product_tmpl_id.promin_marca_id', string='Marca')
    fecha = fields.Datetime(related='corrida_id.fecha', string='Fecha de corrida', store=True)
