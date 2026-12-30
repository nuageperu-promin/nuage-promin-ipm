# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, api, fields, models
from odoo.exceptions import UserError

from . import exportacion_datos as datos

TIPOS_DOCUMENTO_ADUANERO = ('50', '52')  # Catálogo 61: DAM y DS


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    promin_incoterm_texto = fields.Char(
        string='Incoterm de la venta', compute='_compute_promin_incoterm_texto',
        help='Incoterm y lugar de la orden de venta. Define el motivo de traslado de la guía de exportación: '
             'EXW = Otros (13); cualquier otro incoterm = Exportación (09).')

    @api.depends('sale_id.incoterm', 'sale_id.incoterm_location')
    def _compute_promin_incoterm_texto(self):
        for picking in self:
            venta = picking.sale_id
            if venta and venta.incoterm:
                lugar = venta.incoterm_location or ''
                picking.promin_incoterm_texto = '%s%s' % (venta.incoterm.code, ' - %s' % lugar if lugar else '')
            else:
                picking.promin_incoterm_texto = False

    def _promin_aplicar_motivo_exportacion(self):
        """Entrega a un cliente del exterior con incoterm: EXW = Otros (13), resto = Exportación (09).

        Solo toca guías que siguen con el motivo por defecto (01 Venta), de modo que lo que el usuario
        cambie a mano se respeta. También completa la descripción del motivo si está vacía.
        """
        for picking in self:
            if picking.picking_type_id.code != 'outgoing' or picking.pe_transfer_code not in ('01', False):
                continue
            venta = picking.sale_id
            if not venta or not venta.incoterm or not picking.partner_id:
                continue
            pais = picking.partner_id.commercial_partner_id.country_id.code
            if not pais or pais == 'PE':
                continue
            motivo = datos.motivo_segun_incoterm(venta.incoterm.code)
            vals = {'pe_transfer_code': motivo}
            if not picking.motivo_transferencia:
                vals['motivo_transferencia'] = datos.descripcion_motivo(venta.incoterm.code, venta.incoterm_location)
            picking.write(vals)

    def action_confirm(self):
        res = super().action_confirm()
        self._promin_aplicar_motivo_exportacion()
        return res

    def action_generate_eguide(self):
        self._promin_aplicar_motivo_exportacion()
        return super().action_generate_eguide()

    def _validar_puerto_embarque(self):
        """Exportación (motivo 09): los datos de la DAM (o DS) deben estar registrados antes de emitir la guía."""
        for picking in self:
            if picking.pe_transfer_code == datos.MOTIVO_EXPORTACION and not picking.pe_documento_relacionado_ids.filtered(
                    lambda d: d.codigo_documento in TIPOS_DOCUMENTO_ADUANERO):
                raise UserError(_(
                    'La guía de exportación %(guia)s requiere los datos de la DAM antes de emitirse.\n'
                    'Agregue en la pestaña «Personalización Peruana», sección «Documentos relacionados», un documento '
                    'de tipo «Declaración Aduanera de Mercancías (DAM)» con su número.',
                    guia=picking.name))
        return super()._validar_puerto_embarque()
