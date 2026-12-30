# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
"""Reglas y textos de la Guía de Exportación (PROMIN).

No importa nada de Odoo: se prueba sin base de datos.
"""

MOTIVO_OTROS = '13'
MOTIVO_EXPORTACION = '09'

# Catálogo 6 SUNAT: nombre con el que se imprime el tipo de documento del destinatario
TIPOS_DOC_IDENTIDAD = {
    '0': 'DOC.TRIB.NO.DOM.SIN.RUC',
    '1': 'DNI',
    '4': 'CARNET DE EXTRANJERIA',
    '6': 'RUC',
    '7': 'PASAPORTE',
    'A': 'CED. DIPLOMATICA DE IDENTIDAD',
    'B': 'DOC.IDENT.PAIS.RESIDENCIA-NO.D',
    'C': 'TIN',
    'D': 'IN',
    'E': 'TAM',
    'F': 'PTP',
    'G': 'SALVOCONDUCTO',
    'H': 'CPP',
}

# Catálogo 3 SUNAT (unidades más usadas): código -> nombre que se imprime
UNIDADES = {
    'NIU': 'UNIDAD', 'ZZ': 'UNIDAD', 'MTR': 'METRO', 'KGM': 'KILOGRAMO', 'GRM': 'GRAMO',
    'TNE': 'TONELADA', 'LTR': 'LITRO', 'GLL': 'GALON', 'MTK': 'METRO CUADRADO', 'MTQ': 'METRO CUBICO',
    'BX': 'CAJA', 'PK': 'PAQUETE', 'BG': 'BOLSA', 'ROL': 'ROLLO', 'SET': 'JUEGO', 'PR': 'PAR',
    'DZN': 'DOCENA', 'FOT': 'PIES', 'CEN': 'CIENTO', 'MIL': 'MILLAR', 'BJ': 'BALDE', 'DR': 'TAMBOR',
}


def motivo_segun_incoterm(codigo_incoterm):
    """EXW -> Otros (13); cualquier otro incoterm -> Exportación (09); sin incoterm -> None."""
    codigo = (codigo_incoterm or '').strip().upper()
    if not codigo:
        return None
    return MOTIVO_OTROS if codigo == 'EXW' else MOTIVO_EXPORTACION


def descripcion_motivo(codigo_incoterm, lugar):
    """Ej.: «VENTA INCOTERM EXW-LIMA»."""
    codigo = (codigo_incoterm or '').strip().upper()
    if not codigo:
        return ''
    lugar = (lugar or '').strip().upper()
    return 'VENTA INCOTERM %s%s' % (codigo, '-' + lugar if lugar else '')


def tipo_documento_identidad(codigo):
    return TIPOS_DOC_IDENTIDAD.get((codigo or '').strip().upper(), (codigo or '').strip())


def nombre_unidad(codigo_sunat, nombre_odoo=''):
    return UNIDADES.get((codigo_sunat or '').strip().upper()) or (nombre_odoo or '').upper()


def fmt_peso_total(valor):
    texto = '{:.3f}'.format(valor or 0.0).rstrip('0').rstrip('.')
    return texto or '0'


def hora_am_pm(hora, minuto):
    sufijo = 'AM' if hora < 12 else 'PM'
    h = hora % 12 or 12
    return '%02d:%02d %s' % (h, minuto, sufijo)
