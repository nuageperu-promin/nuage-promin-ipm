# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
import base64
import datetime
import io

from odoo import _, fields, models
from odoo.exceptions import UserError

# (campo de la línea, encabezado en el Excel, tipo). El orden es el del modelo de RRHH de PROMIN.
COLUMNAS = [
    ('numero', 'N°', 'int'), ('empresa', 'EMPRESA', 'char'), ('fecha_ingreso', 'F. INGRESO', 'date'),
    ('permanencia', 'TIEMPO DE PERMANENCIA', 'float'), ('fecha_cese', 'F. CESE', 'date'),
    ('tipo_trabajador', 'T. TRABAJADOR', 'char'), ('tipo_documento', 'TIPO DOC.', 'char'),
    ('dni', 'DNI', 'char'), ('nombre', 'NOMBRE', 'char'), ('sexo', 'SEXO', 'char'),
    ('fecha_nacimiento', 'FECHA DE NACIMIENTO', 'date'), ('mes_nacimiento', 'MES NACIMIENTO', 'int'),
    ('direccion', 'DIRECCION', 'char'), ('distrito', 'DISTRITO', 'char'), ('telefono', 'TELEFONO', 'char'),
    ('correo', 'CORREO', 'char'), ('area', 'AREA', 'char'), ('cargo', 'CARGO', 'char'),
    ('remuneracion', 'REMUNERACION', 'money'), ('bono_encargatura', 'BONO ENCARGATURA', 'money'),
    ('bono_no_remunerativo', 'BONO NO REMUNERATIVO', 'money'),
    ('bono_objetivos', 'BONOS NR OBJETIVOS COMERCIALES %(anio)s', 'money'),
    ('contrato_adicional', 'CONTRATO ADICIONAL', 'char'), ('tipo_contrato', 'T. CONTRATO', 'char'),
    ('inicio_contrato', 'F. INICIO CONTRATO', 'date'), ('venc_contrato', 'F. VENCIMIENTO CONTRATO', 'date'),
    ('estado_civil', 'ESTADO CIVIL', 'char'), ('hijos', 'N°. HIJOS MENOR DE EDAD', 'int'),
    ('inicio_encargatura', 'F. INICIO ENCARGATURA', 'date'),
    ('venc_encargatura', 'F. VENCIMIENTO ENCARGATURA', 'date'),
    ('venc_prueba', 'VENCIMIENTO PERIODO DE PRUEBA', 'date'),
]


class MaestroWizard(models.TransientModel):
    _name = 'promin.maestro.wizard'
    _description = 'Maestro de personal'

    company_ids = fields.Many2many('res.company', string='Compañías', required=True,
                                   default=lambda self: self.env.company)
    fecha_corte = fields.Date(string='Fecha de corte', required=True, default=fields.Date.context_today,
                              help='Contrato y bonos vigentes a esta fecha; la permanencia se cuenta hasta ella '
                                   '(o hasta el cese).')
    estado = fields.Selection([('activos', 'Activos'), ('cesados', 'Cesados'), ('todos', 'Todos')],
                              string='Personal', required=True, default='activos')
    department_ids = fields.Many2many('hr.department', string='Áreas', help='Vacío = todas.')
    anio_bonos = fields.Integer(string='Año de bonos por objetivos', required=True,
                                default=lambda self: fields.Date.context_today(self).year)

    # ------------------------------------------------------------------ cálculo
    def _vigente(self, registros, corte):
        return registros.filtered(lambda r: r.fecha_inicio <= corte and (not r.fecha_fin or r.fecha_fin >= corte))

    def _valores(self, emp, corte, contratos, bonos, ingreso_versiones, anio):
        """Una fila del maestro para un empleado; contratos y bonos ya filtrados a ese empleado."""
        vigentes = self._vigente(contratos, corte).sorted(key=lambda c: (c.fecha_inicio, c.id), reverse=True)
        previos = contratos.filtered(lambda c: c.fecha_inicio <= corte).sorted(
            key=lambda c: (c.fecha_inicio, c.id), reverse=True)
        contrato = (vigentes or previos)[:1]
        inicio_contrato = False
        if contrato:
            padre = contrato.contrato_padre_id if contrato.tipo == 'adenda' else False
            inicio_contrato = padre.fecha_inicio if padre else contrato.fecha_inicio
        con_sueldo = vigentes.filtered('remuneracion')[:1]
        remuneracion = con_sueldo.remuneracion if con_sueldo else (emp.wage or 0.0)
        adicional = 'SI' if vigentes.filtered(lambda c: c.tipo == 'adenda') else 'NO'

        bonos_vig = self._vigente(bonos, corte)
        enc = bonos_vig.filtered(lambda b: b.tipo_id.code == 'encargatura').sorted(
            key=lambda b: (b.fecha_inicio, b.id), reverse=True)[:1]
        no_rem = sum(bonos_vig.filtered(lambda b: b.tipo_id.code == 'no_remunerativo').mapped('monto'))
        objetivos = sum(bonos.filtered(lambda b: b.tipo_id.code == 'objetivos' and b.anio == anio).mapped('monto'))

        ingreso = ingreso_versiones.get(emp.id) or emp.contract_date_start or (
            min(contratos.mapped('fecha_inicio')) if contratos else False)
        cese = emp.departure_date or False
        fin = cese if cese and cese <= corte else corte
        permanencia = max((fin - ingreso).days, 0) / 365.0 if ingreso else 0.0

        f = emp._fields
        partes_nombre = [emp.lastname, emp.secondname, emp.firstname] if 'lastname' in f else []
        nombre = ' '.join(p for p in partes_nombre if p) or (emp.name or '')
        tipo_doc = ''
        contacto = emp.work_contact_id if 'work_contact_id' in f else False
        if contacto and 'l10n_latam_identification_type_id' in contacto._fields:
            tipo_doc = contacto.l10n_latam_identification_type_id.name or ''
        marital = dict(f['marital']._description_selection(self.env)).get(emp.marital, '') if emp.marital else ''
        return {
            'employee_id': emp.id, 'empresa': emp.company_id.name or '', 'fecha_ingreso': ingreso,
            'permanencia': permanencia, 'fecha_cese': cese,
            'tipo_trabajador': emp.promin_tipo_trabajador_id.name or '', 'tipo_documento': tipo_doc or 'DNI',
            'dni': emp.identification_id or '', 'nombre': nombre.upper(),
            'sexo': {'male': 'M', 'female': 'F'}.get(emp.sex, 'O' if emp.sex else ''),
            'fecha_nacimiento': emp.birthday or False, 'mes_nacimiento': emp.birthday.month if emp.birthday else 0,
            'direccion': ' '.join(p for p in (emp.private_street, emp.private_street2) if p),
            'distrito': emp.private_city or '',
            'telefono': emp.private_phone or emp.mobile_phone or emp.work_phone or '',
            'correo': emp.work_email or emp.private_email or '',
            'area': emp.department_id.name or '', 'cargo': emp.job_title or emp.job_id.name or '',
            'remuneracion': remuneracion, 'bono_encargatura': enc.monto if enc else 0.0,
            'bono_no_remunerativo': no_rem, 'bono_objetivos': objetivos, 'contrato_adicional': adicional,
            'tipo_contrato': (contrato.modalidad_id.name if contrato else '') or emp.mintra_contract_id.display_name or '',
            'inicio_contrato': inicio_contrato or emp.contract_date_start or False,
            'venc_contrato': (contrato.fecha_fin if contrato else False) or False,
            'estado_civil': marital.upper(), 'hijos': emp.children or 0,
            'inicio_encargatura': enc.fecha_inicio if enc else False,
            'venc_encargatura': enc.fecha_fin if enc else False,
            'venc_prueba': emp.trial_date_end or False,
            'cesado': bool(cese and cese <= corte),
        }

    def _crear_lineas(self):
        self.ensure_one()
        corte = self.fecha_corte
        dom = [('company_id', 'in', self.company_ids.ids)]
        if self.department_ids:
            dom.append(('department_id', 'in', self.department_ids.ids))
        empleados = self.env['hr.employee'].with_context(active_test=False).search(dom)
        if not empleados:
            raise UserError(_('No hay empleados con esos filtros.'))
        contratos = self.env['promin.rrhh.contrato'].search([('employee_id', 'in', empleados.ids)])
        bonos = self.env['promin.rrhh.bono'].search([('employee_id', 'in', empleados.ids)])
        ingreso_versiones = {}
        for v in self.env['hr.version'].with_context(active_test=False).search_read(
                [('employee_id', 'in', empleados.ids), ('contract_date_start', '!=', False)],
                ['employee_id', 'contract_date_start']):
            emp_id = v['employee_id'][0]
            if emp_id not in ingreso_versiones or v['contract_date_start'] < ingreso_versiones[emp_id]:
                ingreso_versiones[emp_id] = v['contract_date_start']
        filas = []
        for emp in empleados:
            vals = self._valores(emp, corte, contratos.filtered(lambda c: c.employee_id == emp),
                                 bonos.filtered(lambda b: b.employee_id == emp), ingreso_versiones,
                                 self.anio_bonos)
            if self.estado == 'activos' and vals['cesado']:
                continue
            if self.estado == 'cesados' and not vals['cesado']:
                continue
            filas.append(vals)
        if not filas:
            raise UserError(_('Ningún empleado cumple el filtro «%s».') % dict(self._fields['estado'].selection)[self.estado])
        filas.sort(key=lambda v: v['nombre'])
        Linea = self.env['promin.maestro.linea']
        Linea.search([('create_uid', '=', self.env.uid)]).unlink()
        for n, vals in enumerate(filas, 1):
            vals['numero'] = n
            vals.pop('cesado')
        return Linea.create(filas)

    # ------------------------------------------------------------------ acciones
    def action_ver(self):
        self._crear_lineas()
        return {
            'type': 'ir.actions.act_window', 'name': _('Maestro de personal al %s') % self.fecha_corte.strftime('%d/%m/%Y'),
            'res_model': 'promin.maestro.linea', 'view_mode': 'list',
            'domain': [('create_uid', '=', self.env.uid)],
        }

    def action_excel(self):
        import xlsxwriter
        lineas = self._crear_lineas()
        salida = io.BytesIO()
        libro = xlsxwriter.Workbook(salida, {'in_memory': True})
        hoja = libro.add_worksheet('Maestro de personal')
        f_titulo = libro.add_format({'bold': True})
        f_enc = libro.add_format({'bold': True, 'bg_color': '#1F4E78', 'font_color': '#FFFFFF', 'border': 1,
                                  'text_wrap': True, 'align': 'center', 'valign': 'vcenter'})
        f_fecha = libro.add_format({'num_format': 'dd/mm/yyyy'})
        f_dinero = libro.add_format({'num_format': '#,##0.00'})
        f_anios = libro.add_format({'num_format': '0.00'})
        hoja.write_datetime(0, 0, datetime.datetime.combine(self.fecha_corte, datetime.time()),
                            libro.add_format({'bold': True, 'num_format': 'dd/mm/yyyy'}))
        hoja.write(0, 1, 'Maestro de personal - fecha de corte', f_titulo)
        anchos = {'nombre': 38, 'direccion': 40, 'correo': 34, 'area': 18, 'cargo': 26, 'tipo_contrato': 32,
                  'empresa': 12, 'tipo_trabajador': 16}
        for j, (campo, titulo, tipo) in enumerate(COLUMNAS):
            hoja.write(1, j, titulo % {'anio': self.anio_bonos}, f_enc)
            hoja.set_column(j, j, anchos.get(campo, 16 if tipo in ('date', 'money') else 12))
        hoja.set_row(1, 45)
        for i, linea in enumerate(lineas, 2):
            for j, (campo, titulo, tipo) in enumerate(COLUMNAS):
                valor = linea[campo]
                if tipo == 'date':
                    if valor:
                        hoja.write_datetime(i, j, datetime.datetime.combine(valor, datetime.time()), f_fecha)
                elif tipo == 'money':
                    hoja.write_number(i, j, valor or 0.0, f_dinero)
                elif tipo == 'float':
                    hoja.write_number(i, j, valor or 0.0, f_anios)
                elif tipo == 'int':
                    hoja.write_number(i, j, valor or 0)
                else:
                    hoja.write(i, j, valor or '')
        hoja.freeze_panes(2, 9)
        hoja.autofilter(1, 0, len(lineas) + 1, len(COLUMNAS) - 1)
        libro.close()
        adjunto = self.env['ir.attachment'].create({
            'name': 'Maestro_de_personal_%s.xlsx' % self.fecha_corte.strftime('%Y%m%d'),
            'datas': base64.b64encode(salida.getvalue()), 'res_model': self._name, 'res_id': self.id,
            'type': 'binary',
        })
        return {'type': 'ir.actions.act_url', 'url': '/web/content/%d?download=true' % adjunto.id, 'target': 'self'}


class MaestroLinea(models.TransientModel):
    _name = 'promin.maestro.linea'
    _description = 'Maestro de personal: línea'
    _order = 'numero'

    employee_id = fields.Many2one('hr.employee', string='Empleado', readonly=True)
    numero = fields.Integer(string='N°', readonly=True)
    empresa = fields.Char(string='Empresa', readonly=True)
    fecha_ingreso = fields.Date(string='F. ingreso', readonly=True)
    permanencia = fields.Float(string='Tiempo de permanencia (años)', digits=(16, 4), readonly=True)
    fecha_cese = fields.Date(string='F. cese', readonly=True)
    tipo_trabajador = fields.Char(string='T. trabajador', readonly=True)
    tipo_documento = fields.Char(string='Tipo doc.', readonly=True)
    dni = fields.Char(string='DNI', readonly=True)
    nombre = fields.Char(string='Nombre', readonly=True)
    sexo = fields.Char(string='Sexo', readonly=True)
    fecha_nacimiento = fields.Date(string='Fecha de nacimiento', readonly=True)
    mes_nacimiento = fields.Integer(string='Mes nacimiento', readonly=True)
    direccion = fields.Char(string='Dirección', readonly=True)
    distrito = fields.Char(string='Distrito', readonly=True)
    telefono = fields.Char(string='Teléfono', readonly=True)
    correo = fields.Char(string='Correo', readonly=True)
    area = fields.Char(string='Área', readonly=True)
    cargo = fields.Char(string='Cargo', readonly=True)
    remuneracion = fields.Float(string='Remuneración', digits=(16, 2), readonly=True)
    bono_encargatura = fields.Float(string='Bono encargatura', digits=(16, 2), readonly=True)
    bono_no_remunerativo = fields.Float(string='Bono no remunerativo', digits=(16, 2), readonly=True)
    bono_objetivos = fields.Float(string='Bonos NR objetivos comerciales', digits=(16, 2), readonly=True)
    contrato_adicional = fields.Char(string='Contrato adicional', readonly=True)
    tipo_contrato = fields.Char(string='T. contrato', readonly=True)
    inicio_contrato = fields.Date(string='F. inicio contrato', readonly=True)
    venc_contrato = fields.Date(string='F. vencimiento contrato', readonly=True)
    estado_civil = fields.Char(string='Estado civil', readonly=True)
    hijos = fields.Integer(string='N.° hijos menor de edad', readonly=True)
    inicio_encargatura = fields.Date(string='F. inicio encargatura', readonly=True)
    venc_encargatura = fields.Date(string='F. vencimiento encargatura', readonly=True)
    venc_prueba = fields.Date(string='Vencimiento período de prueba', readonly=True)
