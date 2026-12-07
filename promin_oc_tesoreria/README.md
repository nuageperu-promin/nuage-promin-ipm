# promin_oc_tesoreria — Envío de la orden de compra a Tesorería

Odoo 19. Depende de `purchase`.

## Qué hace
- En la orden de compra **confirmada** (o cerrada) aparece el botón **Envío a Tesorería**.
- Al pulsarlo guarda la fecha y hora en el campo **Tesorería** (y quién la envió) y lo deja en el chatter:
  «Orden de compra enviada a Tesorería el dd/mm/aaaa hh:mm por <usuario>».
- La lista de órdenes de compra tiene la columna **Tesorería** (opcional, visible por defecto) con la fecha de envío.
- Filtros de búsqueda: «Enviadas a Tesorería» y «Pendientes de enviar a Tesorería».

## Reglas
- Solo órdenes confirmadas o cerradas. Una orden ya enviada oculta el botón y no se reenvía.
- La fecha no se copia al duplicar una orden.
