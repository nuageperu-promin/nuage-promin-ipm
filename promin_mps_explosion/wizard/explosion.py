# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from collections import defaultdict
from datetime import date

from odoo import _, fields, models
from odoo.exceptions import UserError

MESES = [('1', 'Enero'), ('2', 'Febrero'), ('3', 'Marzo'), ('4', 'Abril'), ('5', 'Mayo'), ('6', 'Junio'),
         ('7', 'Julio'), ('8', 'Agosto'), ('9', 'Setiembre'), ('10', 'Octubre'), ('11', 'Noviembre'),
         ('12', 'Diciembre')]
NIVEL_MAX_KIT = 8


class ExplosionWizard(models.TransientModel):
    _name = 'promin.mps.explosion.wizard'
    _description = 'Explosión de materiales del Programa maestro de producción'

    mes = fields.Selection(MESES, string='Mes', required=True,
                           default=lambda self: str(fields.Date.context_today(self).month))
    anio = fields.Integer(string='Año', required=True,
                          default=lambda self: fields.Date.context_today(self).year)
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)

    def _bom_de(self, schedule):
        """Lista de materiales elegida en el MPS; si no hay, la normal del producto."""
        if schedule.bom_id:
            return schedule.bom_id
        try:
            bom = self.env['mrp.bom']._bom_find(schedule.product_id, company_id=self.company_id.id,
                                                bom_type='normal').get(schedule.product_id)
        except Exception:  # noqa: BLE001 - la firma de _bom_find cambia entre versiones
            bom = False
        return bom or self.env['mrp.bom']

    def _explotar(self, bom, factor, acum, nivel=0):
        """Suma en acum[producto] la cantidad (en la unidad del producto) de cada material, un nivel.

        Los kits (listas de tipo «kit») se abren hasta sus componentes.
        """
        if nivel > NIVEL_MAX_KIT:
            return
        for linea in bom.bom_line_ids:
            producto = linea.product_id
            cantidad = factor * linea.product_qty
            hijo = linea.child_bom_id if 'child_bom_id' in linea._fields else False
            if hijo and hijo.type == 'phantom':
                en_uom_hijo = linea.product_uom_id._compute_quantity(cantidad, hijo.product_uom_id)
                self._explotar(hijo, en_uom_hijo / (hijo.product_qty or 1.0), acum, nivel + 1)
                continue
            acum[producto] += linea.product_uom_id._compute_quantity(cantidad, producto.uom_id, round=False)

    def action_calcular(self):
        self.ensure_one()
        if not 2000 <= self.anio <= 2100:
            raise UserError(_('Ingrese un año válido (por ejemplo 2026).'))
        mes = int(self.mes)
        inicio = date(self.anio, mes, 1)
        nombre_mes = '%s %s' % (dict(MESES)[self.mes], self.anio)
        Schedule = self.env['mrp.production.schedule'].with_company(self.company_id)
        schedules = Schedule.search([('company_id', '=', self.company_id.id)])
        if not schedules:
            raise UserError(_('El Programa maestro de producción no tiene productos.'))
        estados = schedules.get_production_schedule_view_state(period_scale='month')

        # Rango de meses que muestra el MPS, para avisar si piden un mes fuera de él.
        fechas = [c['date_start'] for e in estados for c in e.get('forecast_ids', [])]
        if inicio not in fechas:
            if fechas:
                raise UserError(_('El mes %(mes)s no está en el Programa maestro de producción. '
                                  'El MPS muestra de %(desde)s a %(hasta)s.',
                                  mes=nombre_mes, desde=min(fechas).strftime('%m/%Y'),
                                  hasta=max(fechas).strftime('%m/%Y')))
            raise UserError(_('El Programa maestro de producción no tiene períodos.'))

        en_mps = {(e['warehouse_id'][0] if e.get('warehouse_id') else False, e['product_id'][0])
                  for e in estados}
        acum = {}      # (almacén, producto) -> cantidad necesaria
        usado = defaultdict(list)    # (almacén, producto) -> [(producto terminado, cantidad)]
        omitidos = []  # (almacén, producto, motivo)
        for est in estados:
            schedule = Schedule.browse(est['id'])
            celda = next((c for c in est.get('forecast_ids', []) if c['date_start'] == inicio), None)
            cantidad = celda['replenish_qty'] if celda else 0.0
            if cantidad <= 0:
                continue
            bom = self._bom_de(schedule)
            if not bom:
                omitidos.append((schedule.warehouse_id, schedule.product_id,
                                 _('Sin lista de materiales: no se pudo explotar %s.') % cantidad))
                continue
            en_uom_bom = schedule.product_uom_id._compute_quantity(cantidad, bom.product_uom_id)
            por_producto = defaultdict(float)
            self._explotar(bom, en_uom_bom / (bom.product_qty or 1.0), por_producto)
            for producto, qty in por_producto.items():
                clave = (schedule.warehouse_id, producto)
                acum[clave] = acum.get(clave, 0.0) + qty
                usado[clave].append((schedule.product_id.default_code or schedule.product_id.name, cantidad))

        Linea = self.env['promin.mps.explosion.linea']
        Linea.search([('create_uid', '=', self.env.uid)]).unlink()
        vals = []
        for (almacen, producto), necesaria in acum.items():
            existencia = producto.with_context(warehouse_id=almacen.id).qty_available if almacen \
                else producto.qty_available
            vals.append({
                'tipo': 'material', 'periodo': nombre_mes, 'warehouse_id': almacen.id,
                'product_id': producto.id, 'uom_id': producto.uom_id.id,
                'cantidad_necesaria': necesaria, 'existencia': existencia,
                'por_reabastecer': max(necesaria - existencia, 0.0),
                'en_mps': (almacen.id, producto.id) in en_mps,
                'usado_en': ', '.join('%s (%g)' % u for u in usado[(almacen, producto)])[:500],
            })
        for almacen, producto, motivo in omitidos:
            vals.append({'tipo': 'omitido', 'periodo': nombre_mes, 'warehouse_id': almacen.id,
                         'product_id': producto.id, 'uom_id': producto.uom_id.id, 'usado_en': motivo})
        if not vals:
            raise UserError(_('Ningún producto del Programa maestro tiene cantidad en «Reabastecimiento» en %s.')
                            % nombre_mes)
        Linea.create(vals)
        titulo = _('Explosión de Materiales - %s') % nombre_mes
        if omitidos:
            titulo += _(' (%d producto(s) sin lista de materiales)') % len(omitidos)
        return {
            'type': 'ir.actions.act_window', 'name': titulo, 'res_model': 'promin.mps.explosion.linea',
            'view_mode': 'list', 'domain': [('create_uid', '=', self.env.uid)],
            'context': {'search_default_materiales': 1},
        }


class ExplosionLinea(models.TransientModel):
    _name = 'promin.mps.explosion.linea'
    _description = 'Explosión de materiales: línea'
    _order = 'tipo, por_reabastecer desc, id'

    tipo = fields.Selection([('material', 'Material'), ('omitido', 'Producto omitido')], readonly=True)
    periodo = fields.Char(string='Período', readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Almacén', readonly=True)
    product_id = fields.Many2one('product.product', string='Material', readonly=True)
    uom_id = fields.Many2one('uom.uom', string='Unidad', readonly=True)
    cantidad_necesaria = fields.Float(string='Cantidad necesaria', digits=(16, 3), readonly=True)
    existencia = fields.Float(string='Existencia actual', digits=(16, 3), readonly=True)
    por_reabastecer = fields.Float(string='A reabastecer', digits=(16, 3), readonly=True)
    en_mps = fields.Boolean(string='También en el MPS', readonly=True,
                            help='El material también es un producto del Programa maestro (se explota por su cuenta).')
    usado_en = fields.Char(string='Usado en / Observación', readonly=True)
