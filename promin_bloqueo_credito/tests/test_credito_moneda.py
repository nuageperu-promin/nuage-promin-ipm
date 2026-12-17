# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCreditoMoneda(TransactionCase):

    def setUp(self):
        super().setUp()
        self.usd = self.env['res.currency'].with_context(active_test=False).search(
            [('name', '=', 'USD')], limit=1)
        self.usd.active = True
        self.proveedor = self.env['res.partner'].create({
            'name': 'Proveedor límite por moneda',
            'promin_usa_limite_compras_usd': True, 'promin_limite_compras_usd': 100.0,
            'promin_bloquear_compra': False})
        self.producto = self.env['product.product'].create({'name': 'Producto crédito', 'standard_price': 1.0})

    def _orden(self, moneda, precio):
        return self.env['purchase.order'].create({
            'partner_id': self.proveedor.id, 'currency_id': moneda.id,
            'order_line': [(0, 0, {'product_id': self.producto.id, 'product_qty': 1,
                                   'price_unit': precio})]})

    def test_linea_usd_controla_ordenes_usd(self):
        self.assertTrue(self._orden(self.usd, 500.0).promin_compra_aviso)
        self.assertFalse(self._orden(self.usd, 10.0).promin_compra_aviso)

    def test_orden_en_soles_no_usa_linea_usd(self):
        """Con solo la línea US$ activa, una orden en S/ no tiene control."""
        soles = self.env.company.currency_id
        self.assertFalse(self._orden(soles, 100000.0).promin_compra_aviso)
