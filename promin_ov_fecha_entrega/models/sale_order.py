# -*- coding: utf-8 -*-
from odoo import _, api, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _promin_lineas_entrega(self):
        return self.order_line.filtered(lambda l: l._promin_requiere_fecha())

    def _promin_prellenar_fechas(self):
        """Confirmaciones sin pantalla (portal, automatizaciones): fecha = orden + plazo en días."""
        for linea in self._promin_lineas_entrega():
            if not linea.promin_fecha_entrega:
                linea.promin_fecha_entrega = linea._promin_fecha_sugerida()

    def _promin_abrir_wizard_fechas(self):
        self.ensure_one()
        wizard = self.env['promin.fecha.entrega.wizard'].create({
            'order_id': self.id,
            'linea_ids': [(0, 0, {
                'sale_line_id': linea.id,
                'fecha_entrega': linea.promin_fecha_entrega or linea._promin_fecha_sugerida(),
            }) for linea in self._promin_lineas_entrega()],
        })
        return {
            'type': 'ir.actions.act_window',
            'name': _('Fecha de entrega por ítem'),
            'res_model': wizard._name,
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def action_confirm(self):
        ctx = self.env.context
        if (ctx.get('promin_pedir_fechas') and not ctx.get('promin_fechas_ok') and len(self) == 1
                and self.state in ('draft', 'sent') and self._promin_lineas_entrega()):
            return self._promin_abrir_wizard_fechas()
        self._promin_prellenar_fechas()
        return super().action_confirm()

    @api.model
    def _get_view(self, view_id=None, view_type='form', **options):
        """El botón Confirmar de la pantalla pide primero la fecha de entrega de cada ítem."""
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type == 'form':
            for boton in arch.xpath("//header/button[@name='action_confirm']"):
                boton.set('context', "{'promin_pedir_fechas': True}")
        return arch, view
