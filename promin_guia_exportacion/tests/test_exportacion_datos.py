# -*- coding: utf-8 -*-
import unittest

from odoo.addons.promin_guia_exportacion.models import exportacion_datos as d


class TestExportacionDatos(unittest.TestCase):
    def test_motivo_segun_incoterm(self):
        self.assertEqual(d.motivo_segun_incoterm('EXW'), '13')
        self.assertEqual(d.motivo_segun_incoterm(' exw '), '13')
        self.assertEqual(d.motivo_segun_incoterm('CIF'), '09')
        self.assertEqual(d.motivo_segun_incoterm('FOB'), '09')
        self.assertIsNone(d.motivo_segun_incoterm(''))
        self.assertIsNone(d.motivo_segun_incoterm(False))

    def test_descripcion_motivo(self):
        self.assertEqual(d.descripcion_motivo('EXW', 'Lima'), 'VENTA INCOTERM EXW-LIMA')
        self.assertEqual(d.descripcion_motivo('CIF', False), 'VENTA INCOTERM CIF')
        self.assertEqual(d.descripcion_motivo(False, 'Lima'), '')

    def test_tipo_documento_identidad(self):
        self.assertEqual(d.tipo_documento_identidad('B'), 'DOC.IDENT.PAIS.RESIDENCIA-NO.D')
        self.assertEqual(d.tipo_documento_identidad('6'), 'RUC')
        self.assertEqual(d.tipo_documento_identidad('Z'), 'Z')
        self.assertEqual(d.tipo_documento_identidad(False), '')

    def test_unidades(self):
        self.assertEqual(d.nombre_unidad('MTR', 'm'), 'METRO')
        self.assertEqual(d.nombre_unidad('NIU', 'Unidades'), 'UNIDAD')
        self.assertEqual(d.nombre_unidad('XYZ', 'cajas'), 'CAJAS')
        self.assertEqual(d.nombre_unidad(False, 'kg'), 'KG')

    def test_peso_y_hora(self):
        self.assertEqual(d.fmt_peso_total(369), '369')
        self.assertEqual(d.fmt_peso_total(12.5), '12.5')
        self.assertEqual(d.fmt_peso_total(0), '0')
        self.assertEqual(d.hora_am_pm(11, 42), '11:42 AM')
        self.assertEqual(d.hora_am_pm(0, 5), '12:05 AM')
        self.assertEqual(d.hora_am_pm(13, 30), '01:30 PM')
        self.assertEqual(d.hora_am_pm(12, 0), '12:00 PM')
