# -*- coding: utf-8 -*-
from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    promin_ficha_es_id = fields.Many2one(
        'promin.ficha.tecnica', string='Ficha técnica (español)',
        domain=[('idioma', '=', 'es')], ondelete='set null')
    promin_ficha_en_id = fields.Many2one(
        'promin.ficha.tecnica', string='Ficha técnica (inglés)',
        domain=[('idioma', '=', 'en')], ondelete='set null')

    def _promin_fichas_links(self):
        """Enlaces a las fichas del producto para el reporte: [{'etiqueta', 'url'}]."""
        self.ensure_one()
        enlaces = []
        for etiqueta, ficha in (('Español', self.promin_ficha_es_id), ('English', self.promin_ficha_en_id)):
            ficha = ficha.sudo()
            url = ficha._promin_url() if ficha and ficha.active else ''
            if url:
                enlaces.append({'etiqueta': etiqueta, 'url': url})
        return enlaces
