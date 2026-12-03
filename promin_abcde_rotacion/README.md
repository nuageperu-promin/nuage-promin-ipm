# promin_abcde_rotacion 19.0.1.2.0

Actualiza el campo **Tipo de Inventario** (A–E, de `promin_producto_clasificacion`) con la regla de rotación de PROMIN.

| Tipo | Regla (salida por venta) |
|---|---|
| A | 6 o más meses con movimiento en los últimos 12 |
| B | 4 a 5 meses en los últimos 12 |
| C | 2 a 3 meses en los últimos 12 |
| D | 1 mes con movimiento en los últimos 18 (sin llegar a C) |
| E | sin movimiento en más de 18 meses |

- Cron: una vez por semana, lunes 07:00. A demanda: Ajustes → Compañías → pestaña «ABCDE (rotación)» → *Recalcular ahora*.
- Parámetros por compañía: ventana, mínimos, y qué cuenta como movimiento (por defecto solo salidas por venta a clientes; alternativas: incluir consumos de producción, o todo movimiento realizado sin ajustes de inventario).
- Productos creados dentro de la ventana y sin movimiento no pasan a E.
- Solo productos almacenables. Se pueden excluir con «Excluir de ABCDE automático».
- Exportar a Excel: en la corrida, botón «Ver y exportar a Excel» (lista con referencia, marca, categoría, tipo anterior/nuevo y meses; seleccionar filas o todas → ⚙ Acción → Exportar). También en Configuración → Cambios ABCDE (exportar), con filtros y agrupación.
- Historial: Inventario → Configuración → Corridas ABCDE (productos cuyo tipo cambió).
- Pendiente de confirmar con PROMIN: significado de la columna «N» del reporte y si las ventas a MANUFACTURAS (consumo interno) cuentan como movimiento.
