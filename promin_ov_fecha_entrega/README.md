# promin_ov_fecha_entrega

Pedido del área de Ventas de PROMIN: la cotización pide el plazo en días, pero al convertirla en orden de venta el sistema debe pedir la **fecha de entrega de cada ítem**.

- Campo nuevo en la línea de la orden de venta: **Fecha de entrega**. Odoo 19 solo trae el plazo en días (`customer_lead`) por línea y una fecha de entrega global en la cabecera de la orden.
- Al pulsar **Confirmar** en la cotización se abre una ventana con todos los ítems de bienes, cada uno con la fecha sugerida (fecha de la orden + plazo en días) para editarla. No deja confirmar con fechas vacías ni anteriores a hoy.
- La orden de venta confirmada muestra la columna **Fecha de entrega** en lugar de **Plazo de entrega** (días), y se puede editar.
- Confirmaciones sin pantalla (portal, automatizaciones): la fecha se llena sola con el valor sugerido.
- La entrega programada del ítem sigue su fecha, salvo que la orden tenga una fecha de entrega global en la cabecera.
- No cambia la fecha de entrega global de la cabecera ni los reportes.
