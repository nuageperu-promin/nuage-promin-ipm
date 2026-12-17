# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestFechaEntrega(TransactionCase):

    def setUp(self):
        super().setUp()
        self.cliente = self.env['res.partner'].create({'name': 'Cliente fecha de entrega'})
        self.producto = self.env['product.product'].create(
            {'name': 'Producto entrega', 'type': 'consu', 'list_price': 10.0})

    def _orden(self):
        return self.env['sale.order'].create({
            'partner_id': self.cliente.id,
            'order_line': [(0, 0, {'product_id': self.producto.id, 'product_uom_qty': 2,
                                   'customer_lead': 10.0})]})

    def test_boton_abre_ventana(self):
        orden = self._orden()
        res = orden.with_context(promin_pedir_fechas=True).action_confirm()
        self.assertEqual(res.get('res_model'), 'promin.fecha.entrega.wizard')
        self.assertEqual(orden.state, 'draft')

    def test_confirmar_desde_ventana(self):
        orden = self._orden()
        res = orden.with_context(promin_pedir_fechas=True).action_confirm()
        wizard = self.env['promin.fecha.entrega.wizard'].browse(res['res_id'])
        fecha = fields.Date.context_today(wizard) + timedelta(days=3)
        wizard.linea_ids.fecha_entrega = fecha
        wizard.action_confirmar()
        self.assertEqual(orden.state, 'sale')
        self.assertEqual(orden.order_line.promin_fecha_entrega, fecha)

    def test_confirmacion_sin_pantalla_sugiere_fecha(self):
        orden = self._orden()
        orden.action_confirm()
        self.assertEqual(orden.state, 'sale')
        self.assertTrue(orden.order_line.promin_fecha_entrega)
