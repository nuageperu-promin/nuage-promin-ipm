# promin_limite_compra — Límites de compra por comprador

Odoo 19. Depende de `purchase`.

## Qué hace
Compras → Configuración → **Límites por comprador**: una tabla con el monto máximo de una orden de compra, en
S/ y en US$, por comprador (y compañía).

- Al **confirmar** una orden de compra cuyo total (con impuestos) supera el límite de su comprador, el sistema
  no la deja confirmar y muestra «Fuera del monto permitido» con el monto de la orden y el límite.
- Mientras la orden está en borrador se muestra un aviso amarillo si ya supera el límite.
- Una orden ya confirmada tampoco puede subir por encima del límite (por ejemplo, agregando líneas).

## Reglas
- El comprador es el campo **Comprador** de la orden.
- Orden en US$ → se compara con el límite en US$. Orden en soles u otra moneda → se compara (convertida a soles
  a la fecha de la orden) con el límite en S/.
- Límite en 0 = sin límite en esa moneda. Comprador sin fila en la tabla = sin límite.
- Se compara el **total con impuestos** de la orden.
- Solo el responsable de Compras (grupo Administrador de compras) edita la tabla; los demás compradores la leen.
