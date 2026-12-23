# -*- coding: utf-8 -*-
"""Pruebas de las reglas puras. Se corren solas: python3 -m unittest tests/test_registro.py"""
import datetime
import importlib.util
import os
import unittest

_ruta = os.path.join(os.path.dirname(__file__), '..', 'models', 'registro.py')
_spec = importlib.util.spec_from_file_location('registro', _ruta)
registro = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(registro)


class TestRegistro(unittest.TestCase):
    def test_periodo(self):
        self.assertEqual(registro.periodo_de(datetime.date(2026, 12, 2)), '202612')
        self.assertEqual(registro.periodo_de(datetime.date(2027, 1, 31)), '202701')

    def test_formato_ejemplo_de_alicia(self):
        self.assertEqual(registro.formatear('202612', 196), '2026120196')
        self.assertEqual(registro.formatear('202612', 1), '2026120001')
        self.assertEqual(registro.formatear('202612', 10000), '20261210000')

    def test_correlativo_de(self):
        self.assertEqual(registro.correlativo_de('2026120196', '202612'), 196)
        self.assertEqual(registro.correlativo_de('2026110050', '202612'), 0)
        self.assertEqual(registro.correlativo_de(False, '202612'), 0)

    def test_siguiente_sin_config(self):
        self.assertEqual(registro.siguiente('202612', 0), 1)
        self.assertEqual(registro.siguiente('202612', 7), 8)

    def test_siguiente_continua_numeracion_externa(self):
        # Último usado fuera de Odoo: 195 en 202612 -> la primera factura recibe 196
        self.assertEqual(registro.siguiente('202612', 0, '202612', 195), 196)
        # Ya hay números de Odoo mayores: manda el mayor
        self.assertEqual(registro.siguiente('202612', 200, '202612', 195), 201)

    def test_reinicia_en_mes_nuevo(self):
        # La configuración era de diciembre; en enero empieza en 1
        self.assertEqual(registro.siguiente('202701', 0, '202612', 195), 1)


if __name__ == '__main__':
    unittest.main()
