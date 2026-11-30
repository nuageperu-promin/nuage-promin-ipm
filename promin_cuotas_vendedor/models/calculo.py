# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
"""Cálculo del avance de venta contra la cuota (sin dependencias de Odoo, para poder probarlo)."""


def meses_transcurridos(anio, corte):
    """Meses de cuota que cuentan a la fecha de corte: 12 si el corte es de un año posterior,
    el número de mes si es del mismo año (el mes de corte cuenta completo) y 0 si es anterior."""
    if corte.year > anio:
        return 12
    if corte.year == anio:
        return corte.month
    return 0


def _ratio(numerador, denominador):
    return numerador / denominador if denominador else 0.0


def _fila(nombre, cuota_anual, ventas_mes, meses, es_total=False):
    cuota_mensual = cuota_anual / 12.0
    cuota_fecha = cuota_mensual * meses
    venta = sum(ventas_mes)
    return {
        'nombre': nombre,
        'es_total': es_total,
        'cuota_anual': cuota_anual,
        'cuota_mensual': cuota_mensual,
        'meses': meses,
        'cuota_fecha': cuota_fecha,
        'venta': venta,
        'avance_pct': _ratio(venta, cuota_anual),
        'avance_fecha_pct': _ratio(venta, cuota_fecha),
        'diferencia': venta - cuota_fecha,
        'meses_venta': list(ventas_mes),
    }


def calcular_avance(anio, corte, cuotas, ventas):
    """cuotas: {vendedor_id: (nombre, cuota_anual)}; ventas: {vendedor_id: [12 montos]}.
    Devuelve las filas por vendedor (orden alfabético) y al final la fila TOTAL."""
    meses = meses_transcurridos(anio, corte)
    ids = set(cuotas) | set(ventas)
    nombres = {i: (cuotas[i][0] if i in cuotas else None) for i in ids}
    filas = []
    for i in ids:
        cuota = cuotas[i][1] if i in cuotas else 0.0
        filas.append(_fila(nombres[i], cuota, ventas.get(i, [0.0] * 12), meses))
    filas.sort(key=lambda f: (f['nombre'] or '~').upper())
    total_cuota = sum(f['cuota_anual'] for f in filas)
    total_meses = [sum(f['meses_venta'][m] for f in filas) for m in range(12)]
    # La cuota a la fecha total es la suma de las cuotas a la fecha de cada vendedor.
    total = _fila('TOTAL', total_cuota, total_meses, meses, es_total=True)
    total['cuota_fecha'] = sum(f['cuota_fecha'] for f in filas)
    total['avance_fecha_pct'] = _ratio(total['venta'], total['cuota_fecha'])
    total['diferencia'] = total['venta'] - total['cuota_fecha']
    return filas + [total]
