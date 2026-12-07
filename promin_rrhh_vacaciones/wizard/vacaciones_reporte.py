# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
import base64
import io

import xlsxwriter
import xlsxwriter.utility

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .calculo import calcular_periodo, dias_calendario

MAX_ANIOS = 5
FILAS_MIN_SALIDAS = 6  # la hoja de RRHH deja 6 renglones de salidas por periodo


class VacacionesReporteWizard(models.TransientModel):
    _name = 'promin.vacaciones.reporte.wizard'
    _description = 'Consolidado de Vacaciones'

    fecha_corte = fields.Date(
        string='Fecha de corte', required=True, default=fields.Date.context_today,
        help='«Fecha hoy» de la hoja de RRHH. Solo cuentan como gozadas las salidas que empiezan hasta esta fecha.')
    anio_desde = fields.Integer(string='Del año', required=True,
                                default=lambda self: fields.Date.context_today(self).year - 1)
    anio_hasta = fields.Integer(string='Al año', required=True,
                                default=lambda self: fields.Date.context_today(self).year)
    holiday_status_id = fields.Many2one(
        'hr.leave.type', string='Tipo de permiso', required=True,
        default=lambda self: self._default_tipo(),
        help='Tipo de permiso de vacaciones (ej.: Vacaciones PE (D.Leg. 713)).')
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)
    employee_ids = fields.Many2many(
        'hr.employee', string='Empleados', help='Vacío = todos los que tienen vacaciones asignadas en esos años.')
    archivo = fields.Binary(string='Archivo', readonly=True, attachment=False)
    archivo_nombre = fields.Char(readonly=True)

    @api.model
    def _default_tipo(self):
        tipos = self.env['hr.leave.type'].search([('name', 'ilike', 'vacaciones')], order='id')
        return tipos[:1]

    @api.constrains('anio_desde', 'anio_hasta')
    def _check_anios(self):
        for rec in self:
            if rec.anio_hasta < rec.anio_desde:
                raise UserError(_('El año final no puede ser menor que el inicial.'))
            if rec.anio_hasta - rec.anio_desde + 1 > MAX_ANIOS:
                raise UserError(_('Elija como máximo %s años.') % MAX_ANIOS)

    # ------------------------------------------------------------------ datos
    @staticmethod
    def _fecha_ingreso(emp):
        for campo in ('first_contract_date', 'contract_date_start', 'date_start'):
            if campo in emp._fields and emp[campo]:
                return emp[campo]
        return False

    def _datos(self):
        """[{empleado, ingreso, periodos: {año: dict|None}}] ordenado por apellidos y nombres."""
        self.ensure_one()
        anios = list(range(self.anio_desde, self.anio_hasta + 1))
        Alloc = self.env['hr.leave.allocation']
        Leave = self.env['hr.leave']
        dom = [('holiday_status_id', '=', self.holiday_status_id.id), ('state', '=', 'validate'),
               ('employee_id.company_id', '=', self.company_id.id)]
        if self.employee_ids:
            dom.append(('employee_id', 'in', self.employee_ids.ids))
        asignaciones = Alloc.search(dom)
        por_emp = {}
        for a in asignaciones:
            if not a.date_from:
                continue
            por_emp.setdefault(a.employee_id, []).append(
                (a.date_from, a.date_to or a.date_from, a.number_of_days))
        salidas = {}
        if por_emp:
            for lv in Leave.search([
                    ('holiday_status_id', '=', self.holiday_status_id.id), ('state', '=', 'validate'),
                    ('employee_id', 'in', [e.id for e in por_emp]),
                    ('request_date_from', '<=', self.fecha_corte)]):
                salidas.setdefault(lv.employee_id, []).append((lv.request_date_from, lv.request_date_to))
        filas = []
        for emp in sorted(por_emp, key=lambda e: (e.name or '').lower()):
            periodos = {a: calcular_periodo(a, por_emp[emp], salidas.get(emp, [])) for a in anios}
            if not any(periodos.values()):
                continue
            filas.append({'empleado': emp, 'ingreso': self._fecha_ingreso(emp), 'periodos': periodos})
        if not filas:
            raise UserError(_('No hay vacaciones asignadas y aprobadas para ese tipo de permiso, años y empleados.'))
        return filas

    # ------------------------------------------------------------- pantalla
    def action_ver(self):
        self.ensure_one()
        Linea = self.env['promin.vacaciones.reporte.linea']
        Linea.search([('create_uid', '=', self.env.uid)]).unlink()
        vals = []
        for fila in self._datos():
            for anio, p in fila['periodos'].items():
                if not p:
                    continue
                vals.append({
                    'employee_id': fila['empleado'].id, 'fecha_ingreso': fila['ingreso'], 'anio': anio,
                    'periodo_desde': p['desde'], 'periodo_hasta': p['hasta'],
                    'saldo_anterior': p['saldo_anterior'], 'devengado': p['devengado'],
                    'gozados': p['gozados'], 'pendientes': p['pendientes'],
                    'detalle_salidas': '; '.join(
                        '%s al %s (%s d)' % (s.strftime('%d/%m/%Y'), i.strftime('%d/%m/%Y'), dias_calendario(s, i))
                        for s, i in p['salidas']),
                })
        Linea.create(vals)
        return {
            'type': 'ir.actions.act_window', 'name': _('Consolidado de Vacaciones al %s') % self.fecha_corte.strftime('%d/%m/%Y'),
            'res_model': 'promin.vacaciones.reporte.linea', 'view_mode': 'list',
            'domain': [('create_uid', '=', self.env.uid)],
            'context': {'search_default_g_empleado': 1},
        }

    # ---------------------------------------------------------------- Excel
    def action_exportar_excel(self):
        self.ensure_one()
        filas = self._datos()
        anios = list(range(self.anio_desde, self.anio_hasta + 1))
        salida = io.BytesIO()
        wb = xlsxwriter.Workbook(salida, {'in_memory': True})
        ws = wb.add_worksheet('VACACIONES')
        base = {'font_name': 'Calibri', 'font_size': 10, 'border': 1, 'valign': 'vcenter'}
        f_cab = wb.add_format(dict(base, bold=True, align='center', text_wrap=True, bg_color='#D9D9D9'))
        f_txt = wb.add_format(dict(base, align='left', text_wrap=True))
        f_num = wb.add_format(dict(base, align='center'))
        f_fecha = wb.add_format(dict(base, align='center', num_format='dd/mm/yyyy'))
        f_dec = wb.add_format(dict(base, align='center', num_format='0.##'))
        f_pend = wb.add_format(dict(base, align='center', bold=True, num_format='0.##', bg_color='#FFF2CC'))
        f_pend_txt = wb.add_format(dict(base, align='center', bold=True, bg_color='#FFF2CC'))
        f_hoy = wb.add_format({'font_name': 'Calibri', 'font_size': 10, 'bold': True})
        f_hoy_f = wb.add_format({'font_name': 'Calibri', 'font_size': 10, 'num_format': 'dd/mm/yyyy', 'align': 'left'})

        ws.write(0, 1, 'FECHA HOY', f_hoy)
        ws.write_datetime(1, 1, fields.Datetime.to_datetime(self.fecha_corte), f_hoy_f)
        ws.merge_range(2, 0, 3, 0, 'N°', f_cab)
        ws.merge_range(2, 1, 3, 1, 'APELLIDOS Y NOMBRES', f_cab)
        ws.merge_range(2, 2, 3, 2, 'F.INGRESO', f_cab)
        sub = ['SALDO\nANTERIOR', 'PERIODO\nANUAL', 'FECHA\nSALIDA', 'FECHA\nINGRESO', 'DIAS\nGOZADOS', 'DIAS\nPDTE']
        for i, anio in enumerate(anios):
            c0 = 3 + 6 * i
            ws.merge_range(2, c0 + 1, 2, c0 + 5, anio, f_cab)
            ws.write(2, c0, '', f_cab)
            for k, titulo in enumerate(sub):
                ws.write(3, c0 + k, titulo, f_cab)
        ws.set_column(0, 0, 5)
        ws.set_column(1, 1, 34)
        ws.set_column(2, 2, 12)
        for i in range(len(anios)):
            c0 = 3 + 6 * i
            ws.set_column(c0, c0, 10)
            ws.set_column(c0 + 1, c0 + 5, 11)
        ws.set_row(3, 30)
        ws.freeze_panes(4, 3)

        def a1(fila, col):
            return xlsxwriter.utility.xl_rowcol_to_cell(fila, col)

        r = 4
        for n, fila in enumerate(filas, 1):
            alto = 2 + max(FILAS_MIN_SALIDAS, max((len(p['salidas']) for p in fila['periodos'].values() if p), default=0)) + 1
            fin = r + alto - 1
            ws.merge_range(r, 0, fin, 0, n, f_num)
            ws.merge_range(r, 1, fin, 1, fila['empleado'].name or '', f_txt)
            if fila['ingreso']:
                ws.merge_range(r, 2, fin, 2, '', f_fecha)
                ws.write_datetime(r, 2, fields.Datetime.to_datetime(fila['ingreso']), f_fecha)
            else:
                ws.merge_range(r, 2, fin, 2, '', f_fecha)
            for i, anio in enumerate(anios):
                c0 = 3 + 6 * i
                p = fila['periodos'][anio]
                if not p:
                    for rr in range(r, fin + 1):
                        for cc in range(c0, c0 + 6):
                            ws.write_blank(rr, cc, None, f_num)
                    continue
                ws.merge_range(r, c0, fin, c0, '', f_dec)
                ws.write_number(r, c0, p['saldo_anterior'], f_dec)
                ws.write_datetime(r, c0 + 1, fields.Datetime.to_datetime(p['desde']), f_fecha)
                ws.write_datetime(r + 1, c0 + 1, fields.Datetime.to_datetime(p['hasta']), f_fecha)
                ws.merge_range(r + 2, c0 + 1, fin, c0 + 1, '', f_dec)
                ws.write_number(r + 2, c0 + 1, p['devengado'], f_dec)
                ws.merge_range(r, c0 + 2, r + 1, c0 + 3, '', f_num)
                ws.write_blank(r, c0 + 4, None, f_num)
                ws.write_blank(r, c0 + 5, None, f_num)
                ws.write_blank(r + 1, c0 + 4, None, f_num)
                ws.write_blank(r + 1, c0 + 5, None, f_num)
                filas_sal = range(r + 2, fin)
                for k, rr in enumerate(filas_sal):
                    if k < len(p['salidas']):
                        s, ing = p['salidas'][k]
                        ws.write_datetime(rr, c0 + 2, fields.Datetime.to_datetime(s), f_fecha)
                        ws.write_datetime(rr, c0 + 3, fields.Datetime.to_datetime(ing), f_fecha)
                        ws.write_formula(rr, c0 + 4, '=%s-%s+1' % (a1(rr, c0 + 3), a1(rr, c0 + 2)), f_num,
                                         dias_calendario(s, ing))
                    else:
                        for cc in (c0 + 2, c0 + 3, c0 + 4):
                            ws.write_blank(rr, cc, None, f_num)
                    ws.write_blank(rr, c0 + 5, None, f_num)
                ws.merge_range(fin, c0 + 2, fin, c0 + 3, 'PENDIENTES', f_pend_txt)
                ws.write_blank(fin, c0 + 4, None, f_pend_txt)
                ws.write_formula(
                    fin, c0 + 5, '=%s+%s-SUM(%s:%s)' % (a1(r, c0), a1(r + 2, c0 + 1), a1(r + 2, c0 + 4),
                                                         a1(fin - 1, c0 + 4)),
                    f_pend, p['pendientes'])
            r = fin + 1
        wb.close()
        self.write({
            'archivo': base64.b64encode(salida.getvalue()),
            'archivo_nombre': 'Consolidado_vacaciones_%s.xlsx' % self.fecha_corte.strftime('%Y%m%d'),
        })
        return {
            'type': 'ir.actions.act_url', 'target': 'self',
            'url': '/web/content/?model=%s&id=%s&field=archivo&filename_field=archivo_nombre&download=true'
                   % (self._name, self.id),
        }


class VacacionesReporteLinea(models.TransientModel):
    _name = 'promin.vacaciones.reporte.linea'
    _description = 'Consolidado de Vacaciones: línea por empleado y periodo'
    _order = 'employee_id, anio'

    employee_id = fields.Many2one('hr.employee', string='Empleado', readonly=True)
    fecha_ingreso = fields.Date(string='F. ingreso', readonly=True)
    anio = fields.Integer(string='Año', readonly=True, aggregator='max')
    periodo_desde = fields.Date(string='Periodo desde', readonly=True)
    periodo_hasta = fields.Date(string='Periodo hasta', readonly=True)
    saldo_anterior = fields.Float(string='Saldo anterior', readonly=True)
    devengado = fields.Float(string='Días del periodo', readonly=True)
    gozados = fields.Float(string='Días gozados', readonly=True)
    pendientes = fields.Float(string='Días pendientes', readonly=True)
    detalle_salidas = fields.Char(string='Salidas', readonly=True)
