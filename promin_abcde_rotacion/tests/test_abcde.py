# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestAbcde(TransactionCase):

    def test_clasificar(self):
        c = self.env.company
        f = self.env['promin.abcde.corrida']._clasificar
        casos = {(0, 0): 'E', (0, 1): 'D', (0, 3): 'D', (1, 1): 'D', (2, 2): 'C', (3, 5): 'C',
                 (4, 4): 'B', (5, 7): 'B', (6, 6): 'A', (12, 15): 'A'}
        for (m12, m18), esperado in casos.items():
            self.assertEqual(f(c, m12, m18), esperado, 'm12=%s m18=%s' % (m12, m18))

    def test_corrida_no_falla(self):
        corrida = self.env['promin.abcde.corrida']._ejecutar(self.env.company)
        self.assertTrue(corrida.exists())

    def test_producto_nuevo_es_n(self):
        """Un producto recién creado queda como N y la corrida no lo pasa a E."""
        p = self.env['product.template'].create({'name': 'Producto de prueba N', 'is_storable': True})
        self.assertEqual(p.promin_tipo_inventario, 'N')
        self.env['promin.abcde.corrida']._ejecutar(self.env.company)
        self.assertEqual(p.promin_tipo_inventario, 'N')
