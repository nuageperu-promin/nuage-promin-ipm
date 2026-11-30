# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from collections import defaultdict
from datetime import date

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from ..models.calculo import calcular_avance


class AvanceVendedorWizard(models.TransientModel):
    _name = 'promin.avance.vendedor.wizard'
    _description = 'Avance de venta por vendedor (parámetros)'

    anio = fields.Integer('Año', required=True, default=lambda self: fields.Date.context_today(self).year)
    fecha_corte = fields.Date('Fecha de corte', required=True, default=fields.Date.context_today,
                              help='Se cuentan las ventas hasta esta fecha y la cuota de los meses transcurridos '
                                   '(el mes de corte cuenta completo).')
    base = fields.Selection(
        [('pedidos', 'Pedidos confirmados'), ('facturado', 'Facturado (de los pedidos)')],
        string='Venta medida por', required=True, default='pedidos')
    excluir_relacionadas = fields.Boolean(
        'Excluir empresas relacionadas', default=True,
        help='No cuenta las ventas a clientes marcados como empresa relacionada.')

    def action_generar(self):
        self.ensure_one()
        if self.fecha_corte.year < self.anio:
            raise UserError(_('La fecha de corte es anterior al año del reporte.'))
        hasta = min(self.fecha_corte, date(self.anio, 12, 31))
        companias = self.env.companies

        cuotas = {}
        for cuota in self.env['promin.cuota.vendedor'].search(
                [('anio', '=', self.anio), ('company_id', 'in', companias.ids)]):
            nombre, total = cuotas.get(cuota.vendedor_id.id, (cuota.vendedor_id.name, 0.0))
            cuotas[cuota.vendedor_id.id] = (nombre, total + cuota.cuota_anual)

        medida = 'pedido_usd' if self.base == 'pedidos' else 'facturado_usd'
        dominio = [('fecha', '>=', date(self.anio, 1, 1)), ('fecha', '<=', hasta),
                   ('company_id', 'in', companias.ids)]
        if self.excluir_relacionadas:
            dominio.append(('es_relacionada', '=', False))
        datos = self.env['promin.tablero.pedido']._read_group(
            dominio, ['vendedor_id', 'fecha:month'], ['%s:sum' % medida])
        ventas = defaultdict(lambda: [0.0] * 12)
        nombres = {}
        for vendedor, mes, monto in datos:
            ventas[vendedor.id][mes.month - 1] += monto or 0.0
            nombres[vendedor.id] = vendedor.name or _('Sin vendedor')
        for vid, nombre in nombres.items():
            if vid not in cuotas:
                cuotas.setdefault(vid, (nombre, 0.0))

        filas = calcular_avance(self.anio, hasta, cuotas, ventas)
        usd = self.env['res.currency'].with_context(active_test=False).search(
            [('name', '=', 'USD')], order='id', limit=1)
        vals_list = []
        for secuencia, fila in enumerate(filas, 1):
            vals = {
                'wizard_id': self.id, 'sequence': 9999 if fila['es_total'] else secuencia,
                'nombre': fila['nombre'] or _('Sin vendedor'), 'es_total': fila['es_total'],
                'currency_id': usd.id, 'meses': fila['meses'],
                'cuota_anual': fila['cuota_anual'], 'cuota_mensual': fila['cuota_mensual'],
                'cuota_fecha': fila['cuota_fecha'], 'venta': fila['venta'],
                'avance_pct': fila['avance_pct'], 'avance_fecha_pct': fila['avance_fecha_pct'],
                'diferencia': fila['diferencia'],
            }
            for i, monto in enumerate(fila['meses_venta'], 1):
                vals['m%02d' % i] = monto
            vals_list.append(vals)
        self.env['promin.avance.vendedor.linea'].create(vals_list)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Avance de venta por vendedor %(anio)s (corte %(corte)s)', anio=self.anio, corte=hasta),
            'res_model': 'promin.avance.vendedor.linea',
            'view_mode': 'list',
            'domain': [('wizard_id', '=', self.id)],
            'target': 'current',
        }


class AvanceVendedorLinea(models.TransientModel):
    _name = 'promin.avance.vendedor.linea'
    _description = 'Avance de venta por vendedor (líneas)'
    _order = 'sequence, id'

    wizard_id = fields.Many2one('promin.avance.vendedor.wizard', ondelete='cascade', index=True)
    sequence = fields.Integer()
    nombre = fields.Char('Vendedor')
    es_total = fields.Boolean('Total')
    currency_id = fields.Many2one('res.currency')
    meses = fields.Integer('Meses al corte')
    cuota_anual = fields.Monetary('Cuota anual', currency_field='currency_id')
    cuota_mensual = fields.Monetary('Cuota por mes', currency_field='currency_id')
    cuota_fecha = fields.Monetary('Cuota a la fecha', currency_field='currency_id')
    venta = fields.Monetary('Venta acumulada', currency_field='currency_id')
    avance_pct = fields.Float('% avance (cuota anual)', digits=(16, 4))
    avance_fecha_pct = fields.Float('% avance (cuota a la fecha)', digits=(16, 4))
    diferencia = fields.Monetary('Diferencia vs cuota a la fecha', currency_field='currency_id')
    m01 = fields.Float('Ene', digits=(16, 2))
    m02 = fields.Float('Feb', digits=(16, 2))
    m03 = fields.Float('Mar', digits=(16, 2))
    m04 = fields.Float('Abr', digits=(16, 2))
    m05 = fields.Float('May', digits=(16, 2))
    m06 = fields.Float('Jun', digits=(16, 2))
    m07 = fields.Float('Jul', digits=(16, 2))
    m08 = fields.Float('Ago', digits=(16, 2))
    m09 = fields.Float('Sep', digits=(16, 2))
    m10 = fields.Float('Oct', digits=(16, 2))
    m11 = fields.Float('Nov', digits=(16, 2))
    m12 = fields.Float('Dic', digits=(16, 2))
