from odoo.tests import TransactionCase, tagged

from ..models.stock_location import parsear_codigo


@tagged('post_install', '-at_install')
class TestParseo(TransactionCase):
    def test_parsear(self):
        self.assertEqual(parsear_codigo('352-Z1-39-C'), ('Zona 1', 39, 'C'))
        self.assertEqual(parsear_codigo('352-Z2-1-a'), ('Zona 2', 1, 'A'))
        self.assertIsNone(parsear_codigo('352-Z1-TRANSITO'))
        self.assertIsNone(parsear_codigo(False))
