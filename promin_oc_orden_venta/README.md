# promin_oc_orden_venta

Odoo 19. Depende de `purchase` y `sale`.

Agrega a la cabecera de la orden de compra el campo opcional **Orden de venta** (Many2one a `sale.order`, de la misma
compañía, sin crear desde ahí), para relacionar las órdenes de compra con las de venta.

- Se muestra bajo «Referencia de proveedor», como columna opcional en las listas y se registra en el chatter.
- Búsqueda por número de orden de venta y filtros «Con orden de venta» / «Sin orden de venta».
- No se copia al duplicar la orden de compra.
