# promin_oc_origen_columnas

Odoo 19. Depende de `purchase_stock`, `mrp` y `promin_oc_orden_venta`.

En la lista de órdenes de compra / solicitudes de cotización, la columna estándar «Origen» muestra una orden de venta
o una orden de fabricación. Este módulo agrega dos columnas separadas, **Orden de venta** y **Orden de fabricación**,
que muestran las dos cuando están disponibles (etiquetas con enlace).

- Orden de fabricación: la de los movimientos destino de las líneas de la compra, o la escrita en «Origen».
- Orden de venta: la indicada en el campo «Orden de venta» de la compra, la escrita en «Origen», la del grupo de
  abastecimiento, o la de «Origen» de la orden de fabricación relacionada.
- La columna «Orden de venta» del módulo `promin_oc_orden_venta` queda oculta en la lista porque la nueva la incluye.
- Los campos son calculados (no almacenados): no se pueden ordenar ni filtrar.
