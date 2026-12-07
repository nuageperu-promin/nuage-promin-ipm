# promin_rrhh_vacaciones — Consolidado de Vacaciones

Odoo 19. Depende de `hr_holidays`.

## Qué hace
Vacaciones → Reportes → **Consolidado de Vacaciones**. Reproduce la hoja «VACACIONES» de RRHH de PROMIN.

Por empleado y por periodo anual muestra: saldo anterior, periodo (inicio y fin), días del periodo, cada salida
(fecha de salida y fecha de ingreso), días gozados y días pendientes.

- **Ver en pantalla**: una línea por empleado y periodo, con el detalle de las salidas.
- **Exportar a Excel**: mismo diseño de la hoja de RRHH (bloques por año, 6 renglones de salidas por periodo que
  crecen si hay más, fila «PENDIENTES»). Los días gozados y los pendientes quedan como fórmulas.

## Cómo se calcula
- Un periodo anual es una **asignación** aprobada del tipo de permiso de vacaciones; su año es el de la fecha de inicio.
- Las salidas son las **solicitudes aprobadas** de ese tipo; cada una cuenta en el periodo que contiene su fecha de salida.
- **Días gozados** = fecha de ingreso − fecha de salida + 1 (días calendario, como en la hoja de RRHH). No usa los días
  hábiles que calcula Odoo.
- **Saldo anterior** = días de los periodos anteriores − días gozados antes del inicio del periodo.
- **Días pendientes** = saldo anterior + días del periodo − días gozados del periodo.
- Solo cuentan las salidas que empiezan hasta la **fecha de corte** («Fecha hoy» de la hoja).
- «F. ingreso» sale de la ficha del empleado (primer contrato); en blanco si no está cargada.

## Parámetros
Fecha de corte, del año / al año (máximo 5 años), tipo de permiso (por defecto el primero cuyo nombre contiene
«vacaciones»), compañía y empleados (vacío = todos los que tienen asignación en esos años).
