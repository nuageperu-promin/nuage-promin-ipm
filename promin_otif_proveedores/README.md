# promin_otif_proveedores — Reporte OTIF de proveedores

Odoo 19. Depende de `purchase` y `nuage_vendor_evaluation`.

## Qué hace
Compras → Reportes → **OTIF de proveedores**. Con las evaluaciones de proveedores cuyo período cae dentro del rango,
muestra los datos de su pestaña «Entregas»:

- **Recepciones del período**
- **Recepciones a tiempo** (y, calculadas, las recepciones fuera de plazo)
- **% a tiempo** (OTIF)

Dos vistas:
- **Resumen por proveedor**: una fila por proveedor con el total de recepciones y a tiempo de todas sus evaluaciones,
  el OTIF ponderado por recepciones, la comparación con la **meta** (por defecto 95 %) y un gráfico de barras.
- **Detalle por evaluación**: una fila por evaluación (número, período, categoría y nota) y pivote por trimestre.

Se exporta a Excel desde cada vista (⚙ → Exportar).

## Reglas
- Solo cuentan las evaluaciones confirmadas; la opción «Incluir evaluaciones en borrador» suma también las borrador.
- El OTIF del resumen es suma de recepciones a tiempo ÷ suma de recepciones, no el promedio de los porcentajes.
- «A tiempo» es el criterio de la evaluación: recepción hecha en o antes de la fecha prevista de la orden de compra.
  El módulo de evaluación no mide «completo» (cantidades recibidas vs. pedidas), por lo que este OTIF mide la
  puntualidad.
