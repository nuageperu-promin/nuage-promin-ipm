# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
import io

import xlsxwriter

from odoo import http
from odoo.http import content_disposition, request


class ObligacionXlsx(http.Controller):

    @http.route('/promin/obligacion/<int:obl_id>/cronograma_xlsx', type='http', auth='user')
    def cronograma_xlsx(self, obl_id, **kw):
        obl = request.env['promin.obligacion'].browse(obl_id).exists()
        if not obl:
            return request.not_found()
        obl.check_access('read')

        def etiqueta(campo, valor):
            return dict(obl._fields[campo]._description_selection(obl.env)).get(valor, valor or '')

        buf = io.BytesIO()
        wb = xlsxwriter.Workbook(buf, {'in_memory': True})
        ws = wb.add_worksheet('Cronograma')
        titulo = wb.add_format({'bold': True, 'font_size': 14})
        etq = wb.add_format({'bold': True})
        cab = wb.add_format({'bold': True, 'bg_color': '#D9E1F2', 'border': 1, 'align': 'center'})
        fec = wb.add_format({'num_format': 'dd/mm/yyyy', 'border': 1})
        txt = wb.add_format({'border': 1})
        num = wb.add_format({'num_format': '#,##0.00', 'border': 1})
        tot_t = wb.add_format({'bold': True, 'border': 1, 'bg_color': '#F2F2F2'})
        tot_n = wb.add_format({'bold': True, 'border': 1, 'num_format': '#,##0.00', 'bg_color': '#F2F2F2'})
        fecha_l = wb.add_format({'num_format': 'dd/mm/yyyy', 'align': 'left'})
        num_l = wb.add_format({'num_format': '#,##0.00', 'align': 'left'})

        ws.write(0, 0, 'Obligación financiera %s' % (obl.name or ''), titulo)
        ws.write(1, 0, obl.company_id.name)
        cabecera = [
            ('Producto', etiqueta('tipo', obl.tipo), None),
            ('Banco / entidad', obl.banco_id.display_name, None),
            ('N° de operación / pagaré', obl.nro_operacion, None),
            ('Línea de crédito', obl.linea_id.display_name or '', None),
            ('Sub producto', obl.sub_producto_id.name or '', None),
            ('Finalidad', obl.finalidad or '', None),
            ('Garantía', obl.garantia or '', None),
            ('Moneda', obl.currency_id.name, None),
            ('Monto', obl.monto, num_l),
            ('TEA (%)', obl.tea, num_l),
            ('Fecha de desembolso', obl.fecha_desembolso, fecha_l),
            ('Fecha de vencimiento', obl.fecha_vencimiento, fecha_l),
            ('Estado', etiqueta('state', obl.state), None),
            ('Saldo de capital', obl.saldo_capital, num_l),
        ]
        fila = 3
        for nombre, valor, fmt in cabecera:
            ws.write(fila, 0, nombre, etq)
            if fmt:
                ws.write(fila, 1, valor, fmt)
            else:
                ws.write(fila, 1, valor or '')
            fila += 1

        fila += 1
        columnas = ['N°', 'Vencimiento', 'Capital', 'Interés', 'Comisión', 'ITF / portes',
                    'Total cuota', 'Estado', 'Fecha de pago']
        for c, nombre in enumerate(columnas):
            ws.write(fila, c, nombre, cab)
        fila += 1
        primera = fila
        for cuota in obl.cuota_ids.sorted(lambda q: (q.fecha, q.numero)):
            ws.write(fila, 0, cuota.numero, txt)
            ws.write(fila, 1, cuota.fecha, fec)
            ws.write(fila, 2, cuota.capital, num)
            ws.write(fila, 3, cuota.interes, num)
            ws.write(fila, 4, cuota.comision, num)
            ws.write(fila, 5, cuota.itf, num)
            ws.write(fila, 6, cuota.total, num)
            ws.write(fila, 7, etiqueta_estado(cuota), txt)
            if cuota.fecha_pago:
                ws.write(fila, 8, cuota.fecha_pago, fec)
            else:
                ws.write(fila, 8, '', txt)
            fila += 1
        if fila > primera:
            ws.write(fila, 0, '', tot_t)
            ws.write(fila, 1, 'Total', tot_t)
            for c in range(2, 7):
                col = xlsxwriter.utility.xl_col_to_name(c)
                ws.write_formula(fila, c, '=SUM(%s%d:%s%d)' % (col, primera + 1, col, fila), tot_n)
            ws.write(fila, 7, '', tot_t)
            ws.write(fila, 8, '', tot_t)

        ws.set_column(0, 0, 26)
        ws.set_column(1, 1, 30)
        ws.set_column(2, 8, 15)
        wb.close()

        nombre = ('Cronograma_%s' % (obl.nro_operacion or obl.name or obl.id)).replace('/', '-') + '.xlsx'
        return request.make_response(
            buf.getvalue(),
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', content_disposition(nombre)),
            ])


def etiqueta_estado(cuota):
    return dict(cuota._fields['estado']._description_selection(cuota.env)).get(cuota.estado, cuota.estado or '')
