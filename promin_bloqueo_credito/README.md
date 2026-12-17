# promin_bloqueo_credito

Bloquea la conversión de cotización a orden de venta de los clientes que llegaron a su límite de crédito. Solicitado por PROMIN.

- En el contacto, pestaña **Contabilidad**, al final del bloque **Límites de crédito**: check **Bloquear Orden de Venta**.
- Si el check está activo **y** el cliente llegó a su límite de crédito (el mismo cálculo del aviso naranja de Odoo: deuda + órdenes de venta + la cotización actual):
  - **La cotización sí se puede crear, editar, imprimir y enviar** (cambio 19.0.1.2.0, pedido del área de ventas).
  - **No se puede confirmar como orden de venta**: se oculta el botón **Confirmar**, aparece un aviso rojo en la cotización y la confirmación por otra vía (portal, acciones, importaciones) también se rechaza con un mensaje.
- Cancelar la cotización siempre está permitido. Las órdenes ya confirmadas no se tocan.
- El bloqueo se lee del contacto comercial: aplica también a los contactos hijos de la empresa.
- Requiere que el límite de crédito esté activado en Contabilidad > Configuración y en el contacto (casilla «Límite de crédito»). Sin límite activado no hay bloqueo.

## Compras (19.0.1.1.0)

- En el contacto, «Límite de crédito» se muestra como **Límite de Crédito Ventas**. Se agregan **Límite de Crédito Compras** (casilla + monto en moneda de la compañía, igual que ventas) y el check **Bloquear Cotización/Orden de Compra** (el de ventas se llama ahora **Bloquear Cotización/Orden de Venta**).
- Exposición del proveedor = saldo por pagar contabilizado + órdenes de compra confirmadas aún no facturadas + la cotización/orden que se digita.
- Si supera el límite: aviso amarillo en la cotización/orden de compra. Con el check activo: aviso rojo, no se puede grabar (crear o cambiar proveedor, líneas, moneda, términos), se ocultan **Enviar**, **Confirmar** y **Aprobar**, y esas acciones se rechazan por otra vía. Cancelar siempre se permite; las órdenes ya confirmadas no se tocan.
- Limitación: las facturas de proveedor en borrador no se cuentan en la deuda (solo las publicadas); las líneas de órdenes confirmadas se descuentan según la cantidad facturada.

## Líneas de crédito en S/ y US$ (19.0.2.0.0)

Pedido de PROMIN: separar el límite de crédito por moneda, tanto en compras como en ventas.

- En el contacto, bloque **Límites de crédito**, dos filas: **Límite de Crédito Ventas** y **Límite de Crédito Compras**. Cada una trae el par S/ y US$ en la misma fila, con su casilla de activación y su monto. El de ventas en S/ es el límite estándar de Odoo. Los límites de compras que ya existían quedan como la línea S/.
- Una cotización u orden **en S/** se controla con la línea S/. Una **en US$** se controla con la línea US$. Cada línea cuenta **solo documentos de su moneda, sin convertir**: deuda pendiente + órdenes confirmadas sin facturar + el documento que se digita.
- Si la línea de la moneda del documento no está activada, ese documento no tiene control. Una moneda distinta de S/ y US$ tampoco tiene control.
- Los checks **Bloquear Orden de Venta** y **Bloquear Cotización/Orden de Compra** siguen siendo uno por contacto y valen para las dos líneas.
- El aviso de crédito de la cotización de venta lo calcula este módulo por moneda y reemplaza al aviso estándar de Odoo, que convertía todo a soles.
