# -*- coding: utf-8 -*-
from datetime import datetime, time, timedelta

import pytz

from odoo import api, fields, models
from odoo.exceptions import UserError


class KardexWizard(models.TransientModel):
    _name = 'promin.kardex.wizard'
    _description = 'Kardex por producto'

    product_id = fields.Many2one(
        'product.product', string='Producto', required=True,
        domain=[('is_storable', '=', True)])
    warehouse_id = fields.Many2one(
        'stock.warehouse', string='Almacén',
        help='Vacío = todos los almacenes de la compañía.')
    date_from = fields.Date(
        string='Desde', required=True,
        default=lambda s: fields.Date.context_today(s).replace(day=1))
    date_to = fields.Date(
        string='Hasta', required=True, default=fields.Date.context_today)
    company_id = fields.Many2one(
        'res.company', default=lambda s: s.env.company, required=True)

    # ------------------------------------------------------------------
    def _utc_limits(self):
        tz = pytz.timezone(self.env.user.tz or 'America/Lima')
        ini = tz.localize(datetime.combine(self.date_from, time.min)).astimezone(pytz.utc)
        fin = tz.localize(datetime.combine(self.date_to + timedelta(days=1), time.min)).astimezone(pytz.utc)
        return ini.replace(tzinfo=None), fin.replace(tzinfo=None)

    def _locations(self):
        Location = self.env['stock.location']
        if self.warehouse_id:
            return Location.search([
                ('id', 'child_of', self.warehouse_id.view_location_id.id),
                ('usage', '=', 'internal')])
        dom = [('usage', '=', 'internal'), ('company_id', '=', self.company_id.id)]
        if 'promin_virtual' in self.env['stock.warehouse']._fields:
            # Con promin_almacen_virtual: «todos los almacenes» no incluye los virtuales.
            dom.append(('warehouse_id.promin_virtual', '!=', True))
        return Location.search(dom)

    @api.model
    def _tipo_movimiento(self, ml, ingreso):
        mv = ml.move_id
        src, dst = ml.location_id.usage, ml.location_dest_id.usage
        if 'inventory' in (src, dst):
            return 'Ajuste de inventario'
        if mv.purchase_line_id:
            return 'Ingreso compra' if ingreso else 'Devolución a proveedor'
        if mv.sale_line_id:
            return 'Devolución de cliente' if ingreso else 'Salida por ventas'
        if src == 'production':
            return 'Ingreso de producción'
        if dst == 'production':
            return 'Consumo de producción'
        if src == 'customer' or dst == 'customer':
            return 'Devolución de cliente' if ingreso else 'Salida'
        if src == 'supplier' or dst == 'supplier':
            return 'Ingreso' if ingreso else 'Devolución a proveedor'
        return 'Transferencia entre almacenes'

    @api.model
    def _referencia(self, ml):
        """Documentos de origen: orden de compra y/o pedido de venta (las facturas van en su columna)."""
        mv = ml.move_id
        partes = []
        if mv.purchase_line_id:
            partes.append(mv.purchase_line_id.order_id.name)
        if mv.sale_line_id:
            partes.append(mv.sale_line_id.order_id.name)
        if not partes and ml.picking_id.origin:
            partes.append(ml.picking_id.origin)
        return ' / '.join(p for p in partes if p)

    @api.model
    def _guia_remision(self, ml):
        """Número de la guía de remisión electrónica (T001-xxxx) del traslado, si ya se emitió."""
        pk = ml.picking_id
        if 'pe_guide_number' not in pk._fields:
            return ''  # solse_pe_cpe_guias no instalado
        numero = pk.pe_guide_number
        return numero if numero and numero != '/' else ''

    @api.model
    def _facturas(self, ml):
        """Facturas publicadas de la línea de venta (cliente) o de compra (proveedor) del movimiento."""
        mv = ml.move_id
        lineas = mv.sale_line_id.invoice_lines | mv.purchase_line_id.invoice_lines
        facturas = lineas.move_id.filtered(lambda m: m.state == 'posted')
        return ' / '.join(dict.fromkeys(f.name for f in facturas if f.name))

    def _get_data(self):
        """Devuelve dict con saldo inicial, líneas, totales y saldo final."""
        self.ensure_one()
        if self.date_from > self.date_to:
            raise UserError('La fecha «Desde» no puede ser mayor que «Hasta».')
        ini, fin = self._utc_limits()
        locs = self._locations()
        ids = locs.ids
        ML = self.env['stock.move.line']
        base = [('state', '=', 'done'), ('product_id', '=', self.product_id.id),
                ('company_id', '=', self.company_id.id)]

        def suma(dom):
            res = ML._read_group(dom, [], ['quantity_product_uom:sum'])
            return (res and res[0][0]) or 0.0

        entradas = [('location_dest_id', 'in', ids), ('location_id', 'not in', ids)]
        salidas = [('location_id', 'in', ids), ('location_dest_id', 'not in', ids)]
        antes = [('date', '<', ini)]
        saldo = suma(base + antes + entradas) - suma(base + antes + salidas)
        saldo_inicial = saldo

        mls = ML.search(base + [('date', '>=', ini), ('date', '<', fin),
                                '|', ('location_id', 'in', ids),
                                ('location_dest_id', 'in', ids)],
                        order='date, id')
        lineas = []
        tot_ing = tot_sal = 0.0
        for ml in mls:
            src_in = ml.location_id.id in ids
            dst_in = ml.location_dest_id.id in ids
            entre_almacenes = (
                src_in and dst_in
                and ml.location_id.warehouse_id != ml.location_dest_id.warehouse_id)
            if src_in == dst_in and not entre_almacenes:
                continue  # movimiento interno entre ubicaciones del mismo almacén
            qty = ml.quantity_product_uom
            # Un traspaso entre almacenes dentro del mismo alcance («todos los almacenes») no cambia el
            # stock total: se muestra con la cantidad en Ingresos y en Salidas y el saldo no varía.
            ing = qty if dst_in else 0.0
            sal = qty if src_in else 0.0
            saldo += ing - sal
            tot_ing += ing
            tot_sal += sal
            pk = ml.picking_id
            lineas.append({
                'fecha': fields.Datetime.context_timestamp(self, ml.date).replace(tzinfo=None),
                'documento': pk.name or ml.reference or '',
                'tipo': self._tipo_movimiento(ml, dst_in),
                'origen': ml.location_id.display_name,
                'destino': ml.location_dest_id.display_name,
                'tercero': pk.partner_id.name or '',
                'referencia': self._referencia(ml),
                'guia_remision': self._guia_remision(ml),
                'factura': self._facturas(ml),
                'lote': ml.lot_id.name or '',
                'ingresos': ing,
                'salidas': sal,
                'saldo': saldo,
            })
        return {
            'saldo_inicial': saldo_inicial,
            'lineas': lineas,
            'total_ingresos': tot_ing,
            'total_salidas': tot_sal,
            'saldo_final': saldo,
        }

    # ------------------------------------------------------------------
    def action_ver(self):
        self.ensure_one()
        data = self._get_data()
        Linea = self.env['promin.kardex.linea']
        Linea.search([('wizard_id', '=', self.id)]).unlink()
        vals = [{
            'wizard_id': self.id, 'sequence': 0, 'tipo': 'STOCK ANTERIOR',
            'saldo': data['saldo_inicial'],
        }]
        for i, l in enumerate(data['lineas'], start=1):
            vals.append(dict(l, wizard_id=self.id, sequence=i))
        vals.append({
            'wizard_id': self.id, 'sequence': len(data['lineas']) + 1, 'tipo': 'TOTAL',
            'ingresos': data['total_ingresos'], 'salidas': data['total_salidas'],
            'saldo': data['saldo_final'],
        })
        Linea.create(vals)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Kardex - %s' % self.product_id.display_name,
            'res_model': 'promin.kardex.linea',
            'views': [(self.env.ref('promin_kardex.view_kardex_linea_list').id, 'list')],
            'search_view_id': self.env.ref('promin_kardex.view_kardex_linea_search').id,
            'domain': [('wizard_id', '=', self.id)],
        }

    def action_imprimir(self):
        self.ensure_one()
        return self.env.ref('promin_kardex.action_report_kardex').report_action(self)


class KardexLinea(models.TransientModel):
    _name = 'promin.kardex.linea'
    _description = 'Línea de Kardex'
    _order = 'sequence'

    wizard_id = fields.Many2one('promin.kardex.wizard', ondelete='cascade', index=True)
    sequence = fields.Integer()
    fecha = fields.Datetime(string='Fecha')
    documento = fields.Char(string='N° Documento')
    tipo = fields.Char(string='Tipo de movimiento')
    origen = fields.Char(string='Origen')
    destino = fields.Char(string='Destino')
    tercero = fields.Char(string='Cliente / Proveedor')
    referencia = fields.Char(string='Referencia')
    guia_remision = fields.Char(string='Guía de remisión')
    factura = fields.Char(string='Factura')
    lote = fields.Char(string='Lote / Carrete')
    ingresos = fields.Float(string='Ingresos', digits='Product Unit')
    salidas = fields.Float(string='Salidas', digits='Product Unit')
    saldo = fields.Float(string='Stock actual', digits='Product Unit')
