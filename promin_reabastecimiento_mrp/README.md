# promin_reabastecimiento_mrp

Reabastecimiento (Inventario → Operaciones): separa del **Pronóstico** lo que viene de fabricación. Solicitado por PROMIN.

Agrega dos columnas junto al Pronóstico (el Pronóstico no cambia):
- **Consumo en fabricación**: lo que piden como componente las órdenes de fabricación abiertas (confirmadas o en proceso), hasta la fecha del horizonte del reabastecimiento. Se muestra en negativo, igual que en el Pronóstico.
- **Pronóstico sin fabricación**: Pronóstico menos ese consumo. Es lo que dejan las operaciones habituales (ventas, compras, transferencias).

Pronóstico = Pronóstico sin fabricación + Consumo en fabricación.

Notas:
- Solo cuenta el consumo de componentes; la entrada del producto terminado de la orden de fabricación no se separa.
- Las órdenes en borrador no cuentan, igual que en el Pronóstico de Odoo.
- Las columnas se pueden ocultar desde el selector de columnas de la lista.

## Órdenes de fabricación y de venta (1.1.0)
Dos columnas más para priorizar qué comprar:
- **Orden de fabricación**: las órdenes abiertas que piden el producto como componente (las mismas que forman el Consumo en fabricación).
- **Órdenes de venta**: las que figuran en el «Origen» de esas órdenes de fabricación, más las que tienen el producto pendiente de entregar al cliente dentro del horizonte.
- Se muestran como etiquetas con enlace; son calculadas (no se pueden ordenar ni filtrar).

1.2.0: en los filtros de Reabastecimiento se puede buscar por **Orden de fabricación**: al escribir el número de la orden en la barra de búsqueda aparece «Buscar Orden de fabricación: …» y se muestran los productos que esa orden (abierta) pide como componente.
