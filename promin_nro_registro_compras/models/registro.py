# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
"""Reglas puras del Nº de registro de compras (sin Odoo, para poder probarlas solas).

Formato: AAAAMM + correlativo de 4 dígitos (ej. 2026120196 = diciembre 2026, registro 196).
El correlativo reinicia cada mes.
"""


def periodo_de(fecha):
    """AAAAMM de una fecha (date/datetime)."""
    return '%04d%02d' % (fecha.year, fecha.month)


def formatear(periodo, correlativo):
    """Une período y correlativo. El correlativo usa 4 dígitos como mínimo."""
    return '%s%s' % (periodo, str(int(correlativo)).zfill(4))


def correlativo_de(nro_registro, periodo):
    """Correlativo de un Nº de registro del período dado; 0 si no es de ese período."""
    if not nro_registro or not nro_registro.startswith(periodo):
        return 0
    resto = nro_registro[len(periodo):]
    return int(resto) if resto.isdigit() else 0


def siguiente(periodo, maximo_existente, cfg_periodo=None, cfg_ultimo=0):
    """Siguiente correlativo del período.

    maximo_existente: mayor correlativo ya asignado en Odoo para ese período (0 si ninguno).
    cfg_periodo / cfg_ultimo: configuración de arranque («último número usado» fuera de Odoo);
    solo cuenta si su período coincide con el que se está numerando.
    """
    base = int(cfg_ultimo or 0) if (cfg_periodo or '') == periodo else 0
    return max(int(maximo_existente or 0), base) + 1
