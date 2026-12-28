# -*- coding: utf-8 -*-
import re
import unicodedata

from odoo import api, fields, models


class FichaTecnica(models.Model):
    _name = 'promin.ficha.tecnica'
    _description = 'Ficha técnica (PDF) de producto'
    _order = 'name, idioma'

    name = fields.Char('Nombre', required=True, help='Ej.: Cable N2XOH 5 CL multipolar.')
    idioma = fields.Selection([('es', 'Español'), ('en', 'English')], string='Idioma',
                              required=True, default='es')
    archivo = fields.Binary('Archivo PDF', required=True, attachment=True)
    archivo_nombre = fields.Char('Nombre del archivo')
    active = fields.Boolean(default=True)
    producto_ids = fields.Many2many(
        'product.template', string='Productos',
        compute='_compute_producto_ids', inverse='_inverse_producto_ids',
        help='Productos que enlazan esta ficha en la cotización (según el idioma de la ficha).')
    producto_count = fields.Integer('N° de productos', compute='_compute_producto_ids')

    def _campo_producto(self):
        self.ensure_one()
        return 'promin_ficha_es_id' if self.idioma == 'es' else 'promin_ficha_en_id'

    @api.depends('idioma')
    def _compute_producto_ids(self):
        Tmpl = self.env['product.template'].sudo().with_context(active_test=False)
        for rec in self:
            origen = rec._origin.id
            productos = Tmpl.search([(rec._campo_producto(), '=', origen)]) if origen else Tmpl
            rec.producto_ids = productos
            rec.producto_count = len(productos)

    def _inverse_producto_ids(self):
        Tmpl = self.env['product.template'].sudo().with_context(active_test=False)
        for rec in self:
            campo = rec._campo_producto()
            actuales = Tmpl.search([(campo, '=', rec.id)])
            (actuales - rec.producto_ids).write({campo: False})
            (rec.producto_ids - actuales).write({campo: rec.id})

    @api.depends('name', 'idioma')
    def _compute_display_name(self):
        etiquetas = dict(self._fields['idioma'].selection)
        for rec in self:
            rec.display_name = '%s (%s)' % (rec.name or '', etiquetas.get(rec.idioma, ''))

    # ---- Enlace público --------------------------------------------------------------------
    # El enlace usa el código de acceso del adjunto. Se genera al guardar (no al imprimir),
    # porque el reporte solo lee.

    @api.model_create_multi
    def create(self, vals_list):
        recs = super().create(vals_list)
        recs._asegurar_token()
        return recs

    def write(self, vals):
        res = super().write(vals)
        if 'archivo' in vals:
            self._asegurar_token()
        return res

    def _adjunto(self):
        self.ensure_one()
        return self.env['ir.attachment'].sudo().search([
            ('res_model', '=', self._name), ('res_id', '=', self.id),
            ('res_field', '=', 'archivo')], limit=1)

    def _asegurar_token(self):
        self.flush_recordset()
        for rec in self:
            adjunto = rec._adjunto()
            if adjunto and not adjunto.access_token:
                adjunto.generate_access_token()

    def _promin_url(self):
        """URL pública (con código de acceso) para abrir el PDF; '' si no hay archivo."""
        self.ensure_one()
        adjunto = self._adjunto()
        if not adjunto or not adjunto.access_token:
            return ''
        base = (self.env['ir.config_parameter'].sudo().get_param('web.base.url') or '').rstrip('/')
        return '%s/web/content/%d/%s?access_token=%s&download=false' % (
            base, adjunto.id, self._nombre_archivo_url(), adjunto.access_token)

    def _nombre_archivo_url(self):
        """Nombre del PDF que muestra el visor: «Nombre-de-la-ficha-es.pdf» (solo letras, números y guiones)."""
        self.ensure_one()
        texto = unicodedata.normalize('NFKD', '%s %s' % (self.name or 'ficha-tecnica', self.idioma or ''))
        texto = texto.encode('ascii', 'ignore').decode()
        texto = re.sub(r'[^A-Za-z0-9]+', '-', texto).strip('-') or 'ficha-tecnica'
        return texto + '.pdf'
