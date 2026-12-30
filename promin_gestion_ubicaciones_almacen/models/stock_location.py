# -*- coding: utf-8 -*-
import re

from odoo import api, fields, models

# Código de barras de las ubicaciones de rejilla: <almacén>-Z<zona>-<columna>-<nivel>, ej. 352-Z1-39-C
PATRON_CODIGO = re.compile(r'^\s*(\d+)-Z(\d+)-(\d+)-([A-Za-z])\s*$')


def parsear_codigo(codigo):
    """Devuelve (zona, columna, nivel) o None si el código no tiene el formato de rejilla."""
    m = PATRON_CODIGO.match(codigo or '')
    if not m:
        return None
    return 'Zona %s' % m.group(2), int(m.group(3)), m.group(4).upper()


class StockLocation(models.Model):
    _inherit = 'stock.location'

    promin_zona = fields.Char(string='Zona', index=True)
    promin_columna = fields.Integer(string='Columna')
    promin_nivel = fields.Char(string='Nivel')

    @api.model
    def _promin_completar_desde_codigo(self, ubicaciones=None):
        """Completa zona, columna y nivel leyendo el código de barras. No pisa lo ya cargado."""
        if ubicaciones is None:
            ubicaciones = self.with_context(active_test=False).search([('barcode', '!=', False)])
        n = 0
        for loc in ubicaciones:
            datos = parsear_codigo(loc.barcode)
            if datos and not loc.promin_zona:
                loc.write({'promin_zona': datos[0], 'promin_columna': datos[1], 'promin_nivel': datos[2]})
                n += 1
        return n

    def action_promin_completar_desde_codigo(self):
        n = self._promin_completar_desde_codigo(self or None)
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {'title': 'Ubicaciones', 'message': '%s ubicaciones completadas desde el código de barras.' % n,
                       'type': 'success', 'sticky': False},
        }


def post_init_hook(env):
    env['stock.location']._promin_completar_desde_codigo()
