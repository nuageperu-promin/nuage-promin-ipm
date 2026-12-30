# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from odoo import api, fields, models

from . import exportacion_datos as datos

LIMA = ZoneInfo('America/Lima')


class ReportGuiaExportacion(models.AbstractModel):
    _name = 'report.promin_guia_exportacion.report_guia_exportacion_document'
    _inherit = 'report.nuage_pe_guia_pdf.report_guia_document'
    _description = 'Reporte de Guía de Exportación (formato PROMIN)'

    def _hora_emision(self, picking):
        """Hora de la emisión en Lima: la de validación de la transferencia (la misma que se envía a SUNAT)."""
        momento = picking.date_done or fields.Datetime.now()
        local = momento.replace(tzinfo=timezone.utc).astimezone(LIMA)
        return datos.hora_am_pm(local.hour, local.minute)

    def _extras(self, picking):
        contacto = picking.partner_id.parent_id or picking.partner_id
        tipo = getattr(contacto, 'doc_type', False)
        numero = getattr(contacto, 'doc_number', False) or contacto.vat or ''
        aduaneros = picking.pe_documento_relacionado_ids.filtered(lambda d: d.codigo_documento in ('50', '52'))
        sel = dict(picking.pe_documento_relacionado_ids._fields['codigo_documento']._description_selection(self.env))
        puerto = picking.pe_puerto_id
        return {
            'hora_emision': self._hora_emision(picking),
            'motivo': (self._etiqueta(picking, 'pe_transfer_code') or '').upper(),
            'descripcion_motivo': picking.motivo_transferencia or '',
            'destinatario': contacto.name or '',
            'destinatario_doc': numero,
            'destinatario_doc_tipo': datos.tipo_documento_identidad(tipo),
            'peso_total': datos.fmt_peso_total(
                picking.pe_gross_weight or getattr(picking, 'weight', 0.0)),
            'bultos': picking.pe_unit_quantity or 0,
            'placas': ', '.join(f.name for f in picking.pe_fleet_ids if f.name),
            'transportista': picking.pe_carrier_id.name or '',
            'transportista_ruc': picking.pe_carrier_id.vat or '',
            'puerto': ('%s - %s' % (puerto.codigo, puerto.name)) if puerto else '',
            'documentos_aduaneros': [
                {'tipo': sel.get(d.codigo_documento, ''), 'numero': d.numero_documento} for d in aduaneros],
            'contenedores': [
                {'numero': c.numero_contenedor, 'precinto': c.numero_precinto or ''}
                for c in picking.pe_contenedor_ids],
        }

    @api.model
    def _get_report_values(self, docids, data=None):
        valores = super()._get_report_values(docids, data)
        for picking in valores['docs']:
            d = valores['datos'][picking.id]
            d.update(self._extras(picking))
            for item, move in zip(d['items'], picking.move_ids):
                producto = move.product_id
                uom = move.product_uom
                item.update({
                    'bien_normalizado': 'SI' if producto.promin_bien_normalizado else 'NO',
                    'codigo_sunat': producto.unspsc_code_id.code if producto.unspsc_code_id else '',
                    'partida': producto.hs_code or '',
                    'gtin': producto.barcode or '',
                    'um_nombre': datos.nombre_unidad(getattr(uom, 'sunat_code', ''), uom.name),
                })
        return valores
