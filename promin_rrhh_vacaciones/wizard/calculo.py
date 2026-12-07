# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
"""Cálculo del Consolidado de Vacaciones (sin dependencias de Odoo, para poder probarlo aparte).

Reglas (las de la hoja «VACACIONES» de RRHH):
* Un periodo anual es una asignación de vacaciones; el año del periodo es el año de su fecha de inicio.
* Los días gozados se cuentan en días calendario: fecha de ingreso - fecha de salida + 1.
* Cada salida pertenece al periodo cuya ventana (inicio a fin) contiene su fecha de salida.
* Saldo anterior = días asignados en periodos que empiezan antes - días gozados en salidas anteriores al inicio.
* Días pendientes = saldo anterior + días del periodo - días gozados del periodo.
"""


def dias_calendario(salida, ingreso):
    return (ingreso - salida).days + 1


def calcular_periodo(anio, asignaciones, salidas):
    """asignaciones: [(inicio, fin, dias)]; salidas: [(salida, ingreso)].
    Devuelve None si no hay asignación que empiece en `anio`."""
    del_anio = [a for a in asignaciones if a[0].year == anio]
    if not del_anio:
        return None
    desde = min(a[0] for a in del_anio)
    hasta = max(a[1] for a in del_anio)
    devengado = sum(a[2] for a in del_anio)
    saldo_anterior = (sum(a[2] for a in asignaciones if a[0] < desde)
                      - sum(dias_calendario(s, i) for s, i in salidas if s < desde))
    del_periodo = sorted((s, i) for s, i in salidas if desde <= s <= hasta)
    gozados = sum(dias_calendario(s, i) for s, i in del_periodo)
    return {
        'anio': anio, 'desde': desde, 'hasta': hasta, 'devengado': devengado,
        'saldo_anterior': saldo_anterior, 'salidas': del_periodo, 'gozados': gozados,
        'pendientes': saldo_anterior + devengado - gozados,
    }
