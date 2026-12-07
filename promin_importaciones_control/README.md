# promin_importaciones_control — Control de importaciones

Odoo 19. Depende de `purchase`, `purchase_stock`, `stock_landed_costs` y `nuage_pe_oc`.

## Qué hace
Compras → Reportes → **Control de importaciones**. Para las órdenes de compra confirmadas de tipo
**Importación (PMI)** en el rango de fechas, muestra:

- **Mercadería (OC)**: el valor sin impuestos de la orden, convertido a la moneda de la compañía.
- **Gastos**: cada concepto de los **costos en destino** (landed costs) aplicados a las recepciones de la
  orden (flete, aduanas, agente de aduanas, seguro...), con el costo en destino, su fecha y su factura.
  Si la orden aún no tiene gastos, aparece «Sin gastos registrados».

Dos vistas: **pivote** (una fila por OC, una columna por concepto) y **detalle** en lista, además del gráfico.
Todas se exportan a Excel con el botón de la vista (⚙ → Exportar).

## Reglas
- Un costo en destino que cubre recepciones de varias OC se reparte entre ellas según el costo asignado a cada
  producto (el reparto de Odoo, por valor, cantidad, peso, etc.).
- Solo cuentan los costos en destino **validados**; la opción «Incluir costos en destino sin validar» suma
  también los borradores.
- El tipo de OC se puede cambiar en el asistente (por defecto PMI).
- Montos en la moneda de la compañía (soles).
