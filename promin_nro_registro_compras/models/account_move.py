# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import fields, models

from . import registro


class AccountMove(models.Model):
    _inherit = 'account.move'

    promin_nro_registro = fields.Char(
        string='Nº Registro', readonly=True, copy=False, index=True,
        help='Se asigna al contabilizar la factura de proveedor: año, mes de registro y correlativo '
             'de 4 dígitos (ej. 2026120196). El correlativo reinicia cada mes.')

    def _post(self, soft=True):
        posted = super()._post(soft=soft)
        self._promin_asignar_nro_registro(posted)
        return posted

    def _promin_asignar_nro_registro(self, moves):
        pendientes = moves.filtered(
            lambda m: m.move_type in ('in_invoice', 'in_refund') and m.state == 'posted'
            and not m.promin_nro_registro)
        if not pendientes:
            return
        periodo = registro.periodo_de(fields.Date.context_today(self))
        for company in pendientes.company_id:
            # Un solo proceso numera a la vez por compañía (evita repetir números).
            self.env.cr.execute(
                'SELECT pg_advisory_xact_lock(hashtext(%s))', ['promin_nro_registro_%s' % company.id])
            self.env['account.move'].flush_model(['promin_nro_registro'])
            self.env.cr.execute(
                "SELECT promin_nro_registro FROM account_move "
                "WHERE company_id = %s AND promin_nro_registro LIKE %s",
                [company.id, periodo + '%'])
            maximo = max([registro.correlativo_de(r[0], periodo) for r in self.env.cr.fetchall()] or [0])
            actual = maximo
            for move in pendientes.filtered(lambda m, c=company: m.company_id == c).sorted('id'):
                actual = registro.siguiente(
                    periodo, actual, company.promin_registro_periodo, company.promin_registro_ultimo)
                move.sudo().write({'promin_nro_registro': registro.formatear(periodo, actual)})
