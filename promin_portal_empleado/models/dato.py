# -*- coding: utf-8 -*-
import re

import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import plaintext2html

_logger = logging.getLogger(__name__)

# Configuración de cada tipo de dato: etiqueta, campos que pide el portal y si el adjunto es obligatorio.
# Cada campo: (nombre, etiqueta, tipo de control, obligatorio)
TIPOS = {
    'dni': {
        'etiqueta': 'DNI del trabajador', 'plural': 'DNI del trabajador',
        'ayuda': 'Ingrese su número de DNI y adjunte la copia por ambos lados.',
        'campos': [('numero', 'N° de DNI', 'char', True)],
        'adjunto_requerido': True,
    },
    'derechohabiente': {
        'etiqueta': 'Derechohabiente', 'plural': 'DNI de derechohabientes',
        'ayuda': 'Cónyuge o conviviente, hijos y otros derechohabientes. Adjunte la copia de su DNI o partida de nacimiento.',
        'campos': [('nombre', 'Apellidos y nombres', 'char', True),
                   ('parentesco', 'Parentesco', 'parentesco', True),
                   ('numero', 'N° de DNI / documento', 'char', True),
                   ('fecha_documento', 'Fecha de nacimiento', 'date', True)],
        'adjunto_requerido': True,
    },
    'estudio': {
        'etiqueta': 'Estudio', 'plural': 'Estudios (CV)',
        'ayuda': 'Grados, títulos, diplomados y cursos. Adjunte el diploma o la constancia.',
        'campos': [('nombre', 'Grado, título o curso', 'char', True),
                   ('entidad', 'Institución', 'char', True),
                   ('fecha_inicio', 'Desde', 'date', False),
                   ('fecha_fin', 'Hasta', 'date', False)],
        'adjunto_requerido': False,
    },
    'experiencia': {
        'etiqueta': 'Experiencia laboral', 'plural': 'Experiencia laboral (CV)',
        'ayuda': 'Experiencia en otras empresas. Adjunte el certificado o constancia de trabajo si la tiene.',
        'campos': [('nombre', 'Cargo', 'char', True),
                   ('entidad', 'Empresa', 'char', True),
                   ('fecha_inicio', 'Desde', 'date', True),
                   ('fecha_fin', 'Hasta', 'date', False),
                   ('detalle', 'Funciones realizadas', 'text', False)],
        'adjunto_requerido': False,
    },
    'cul': {
        'etiqueta': 'Certificado Único Laboral (CUL)', 'plural': 'Certificado Único Laboral (CUL)',
        'ayuda': 'Adjunte su CUL vigente.',
        'campos': [('numero', 'N° de certificado (si lo tiene)', 'char', False),
                   ('fecha_documento', 'Fecha de emisión', 'date', True)],
        'adjunto_requerido': True,
    },
}
# Parentesco del portal -> textos a buscar en el catálogo de parentescos de la planilla (hr.employee.relative.relation).
# Se prueban en orden; «madre» cae en «Padre» si el catálogo no tiene «Madre».
RELACIONES = {'conyuge': ('nyu',), 'conviviente': ('Pareja',), 'hijo': ('Hijo',), 'padre': ('Padre',),
               'madre': ('Madre', 'Padre'), 'otro': ()}
PARENTESCOS = [('conyuge', 'Cónyuge'), ('conviviente', 'Conviviente'), ('hijo', 'Hijo(a)'),
               ('padre', 'Padre'), ('madre', 'Madre'), ('otro', 'Otro')]


class PortalDato(models.Model):
    _name = 'promin.portal.dato'
    _description = 'Dato del empleado enviado desde el Portal (pendiente de aprobación de RRHH)'
    _inherit = ['mail.thread']
    _order = 'id desc'

    name = fields.Char('Resumen', compute='_compute_name', store=True)
    employee_id = fields.Many2one('hr.employee', 'Empleado', required=True, index=True, ondelete='cascade',
                                  tracking=True)
    department_id = fields.Many2one('hr.department', 'Departamento', related='employee_id.department_id', store=True)
    tipo = fields.Selection([(k, v['etiqueta']) for k, v in TIPOS.items()], 'Tipo', required=True,
                            index=True)
    state = fields.Selection(
        [('pendiente', 'Pendiente de aprobación'), ('aprobado', 'Aprobado'),
         ('rechazado', 'Rechazado'), ('reemplazado', 'Reemplazado')],
        'Estado', default='pendiente', required=True, tracking=True, index=True)
    nombre = fields.Char('Nombre / título')
    numero = fields.Char('N° de documento')
    entidad = fields.Char('Institución / empresa')
    parentesco = fields.Selection(PARENTESCOS, 'Parentesco')
    fecha_documento = fields.Date('Fecha (nacimiento / emisión)')
    fecha_inicio = fields.Date('Desde')
    fecha_fin = fields.Date('Hasta')
    detalle = fields.Text('Detalle')
    attachment_ids = fields.Many2many('ir.attachment', 'promin_portal_dato_attachment_rel', 'dato_id',
                                      'attachment_id', string='Archivos adjuntos')
    reemplaza_id = fields.Many2one('promin.portal.dato', 'Reemplaza a', copy=False,
                                   help='Dato aprobado que esta solicitud reemplazará al ser aprobada.')
    motivo_rechazo = fields.Text('Motivo del rechazo', tracking=True)
    revisado_por_id = fields.Many2one('res.users', 'Revisado por', readonly=True, copy=False)
    fecha_revision = fields.Datetime('Fecha de revisión', readonly=True, copy=False)
    replicado = fields.Boolean('Replicado en la ficha', readonly=True, copy=False,
                               help='Al aprobar, el dato se copia a la ficha del empleado (Currículum, derechohabientes, documentos).')
    ficha_cv_id = fields.Integer('Línea de Currículum creada', readonly=True, copy=False)
    ficha_derechohabiente_id = fields.Integer('Derechohabiente creado en la planilla', readonly=True, copy=False)

    @api.depends('tipo', 'nombre', 'numero', 'entidad', 'employee_id')
    def _compute_name(self):
        etiquetas = dict(self._fields['tipo'].selection)
        for dato in self:
            detalle = ' - '.join(x for x in (dato.nombre, dato.entidad, dato.numero) if x)
            dato.name = '%s: %s' % (etiquetas.get(dato.tipo, ''), detalle or dato.employee_id.name or '')

    @api.constrains('tipo', 'numero')
    def _check_dni(self):
        for dato in self.filtered(lambda d: d.tipo == 'dni'):
            if not re.fullmatch(r'\d{8}', (dato.numero or '').strip()):
                raise ValidationError(_('El DNI debe tener 8 dígitos.'))

    # --- Revisión de RRHH ---
    def action_aprobar(self):
        for dato in self:
            if dato.state != 'pendiente':
                raise UserError(_('Solo se pueden aprobar los datos pendientes.'))
            if dato.reemplaza_id:
                dato.reemplaza_id.sudo().state = 'reemplazado'
                dato.reemplaza_id.sudo()._quitar_de_ficha()
            if dato.tipo == 'dni':
                dato.employee_id.sudo().identification_id = (dato.numero or '').strip()
            dato.write({'state': 'aprobado', 'motivo_rechazo': False,
                        'revisado_por_id': self.env.user.id, 'fecha_revision': fields.Datetime.now()})
            dato._replicar_en_ficha()
        return True

    # --- Réplica en la ficha del empleado ---
    def _copiar_adjuntos_a_ficha(self):
        """Copia los archivos del dato a «Documentos» del empleado (sin duplicar el mismo archivo)."""
        self.ensure_one()
        emp = self.employee_id.sudo()
        etiqueta = dict(self._fields['tipo'].selection).get(self.tipo, '')
        existentes = self.env['ir.attachment'].sudo().search([('res_model', '=', 'hr.employee'), ('res_id', '=', emp.id)])
        vistos = set(existentes.mapped('checksum'))
        for adj in self.attachment_ids.sudo():
            if adj.checksum in vistos:
                continue
            adj.copy({'res_model': 'hr.employee', 'res_id': emp.id, 'name': '%s - %s' % (etiqueta, adj.name)})
            vistos.add(adj.checksum)

    def _relacion_planilla(self):
        Relacion = self.env['hr.employee.relative.relation'].sudo()
        for texto in RELACIONES.get(self.parentesco, ()):
            relacion = Relacion.search([('name', 'ilike', texto)], limit=1)
            if relacion:
                return relacion
        return Relacion

    def _replicar_en_ficha(self):
        """Copia el dato aprobado a las estructuras nativas del empleado. Un fallo no impide la aprobación."""
        for dato in self:
            if dato.state != 'aprobado' or dato.replicado:
                continue
            emp = dato.employee_id.sudo()
            try:
                with self.env.cr.savepoint():
                    dato._copiar_adjuntos_a_ficha()
                    notas = []
                    if dato.tipo in ('estudio', 'experiencia') and 'hr.resume.line' in self.env:
                        linea = dato._crear_linea_cv(emp)
                        dato.ficha_cv_id = linea.id if linea else 0
                    elif dato.tipo == 'derechohabiente':
                        if 'hr.employee.relative' not in self.env:
                            notas.append(_('La planilla peruana no está instalada: no se creó el derechohabiente.'))
                        else:
                            relacion = dato._relacion_planilla()
                            if not relacion:
                                notas.append(_('No se creó el derechohabiente en la planilla: falta el parentesco «%s» '
                                               'en el catálogo de parentescos.',
                                               dict(PARENTESCOS).get(dato.parentesco, dato.parentesco or '')))
                            else:
                                rel = self.env['hr.employee.relative'].sudo().create({
                                    'employee_id': emp.id, 'name': dato.nombre or _('Derechohabiente'),
                                    'relation_id': relacion.id, 'date_of_birth': dato.fecha_documento or False,
                                    'notes': _('Documento: %s', dato.numero or ''),
                                })
                                dato.ficha_derechohabiente_id = rel.id
                    dato.replicado = True
                    if notas:
                        dato.message_post(body=' '.join(notas))
            except Exception as e:  # noqa: BLE001 - no bloquear la aprobación de RRHH
                _logger.warning('No se pudo replicar el dato %s en la ficha', dato.id, exc_info=True)
                dato.message_post(body=_('No se pudo copiar a la ficha del empleado: %s', e))
        return True

    def _crear_linea_cv(self, emp):
        self.ensure_one()
        xmlid = 'hr_skills.resume_type_education' if self.tipo == 'estudio' else 'hr_skills.resume_type_experience'
        tipo = self.env.ref(xmlid, raise_if_not_found=False)
        inicio = self.fecha_inicio or self.fecha_fin or self.fecha_documento or fields.Date.context_today(self)
        fin = self.fecha_fin if self.fecha_fin and self.fecha_fin >= inicio else False
        if self.tipo == 'estudio':
            vals = {'name': self.nombre or _('Estudio'), 'description': plaintext2html(self.entidad or '')}
            adjunto = self.attachment_ids.sudo()[:1]
            if adjunto:
                vals.update(certificate_file=adjunto.datas, certificate_filename=adjunto.name)
        else:
            vals = {'name': ' - '.join(x for x in (self.nombre, self.entidad) if x) or _('Experiencia'),
                    'description': plaintext2html(self.detalle or '')}
        vals.update(employee_id=emp.id, date_start=inicio, date_end=fin, line_type_id=tipo.id if tipo else False)
        return self.env['hr.resume.line'].sudo().create(vals)

    def _quitar_de_ficha(self):
        """Quita de la ficha la línea de Currículum y el derechohabiente que creó este dato (al ser reemplazado)."""
        for dato in self:
            if dato.ficha_cv_id and 'hr.resume.line' in self.env:
                self.env['hr.resume.line'].sudo().browse(dato.ficha_cv_id).exists().unlink()
            if dato.ficha_derechohabiente_id and 'hr.employee.relative' in self.env:
                self.env['hr.employee.relative'].sudo().browse(dato.ficha_derechohabiente_id).exists().unlink()
            dato.write({'ficha_cv_id': 0, 'ficha_derechohabiente_id': 0})

    def action_replicar_ficha(self):
        """Copia a la ficha los datos ya aprobados que aún no se replicaron (aprobados antes de esta función)."""
        pendientes = self.filtered(lambda d: d.state == 'aprobado' and not d.replicado)
        if not pendientes:
            raise UserError(_('No hay datos aprobados pendientes de copiar a la ficha.'))
        pendientes._replicar_en_ficha()
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'title': _('Datos del portal'), 'type': 'success',
                           'message': _('%d dato(s) copiados a la ficha del empleado.', len(pendientes))}}

    def action_rechazar(self):
        for dato in self:
            if dato.state != 'pendiente':
                raise UserError(_('Solo se pueden rechazar los datos pendientes.'))
            if not (dato.motivo_rechazo or '').strip():
                raise UserError(_('Escriba el motivo del rechazo para que el empleado lo vea en el portal.'))
            dato.write({'state': 'rechazado', 'revisado_por_id': self.env.user.id,
                        'fecha_revision': fields.Datetime.now()})
        return True
