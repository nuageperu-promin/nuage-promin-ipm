# promin_crm_moneda

Odoo 19. Depende de `crm` y `sale_crm`. Solicitado por PROMIN: al crear una oportunidad la moneda no debe venir fija en S/;
debe poder elegirse.

- Campo **Moneda** en la oportunidad (al lado del Ingreso esperado), **vacío al crearla**. El **Ingreso esperado** se muestra en esa moneda.
- Es obligatoria cuando el ingreso esperado es mayor a 0. Está junto al Ingreso esperado de la oportunidad (el lead no muestra ingreso esperado en Odoo).
- **Nueva cotización** usa la lista de precios de esa moneda, si existe una (de la compañía o sin compañía).
- Las oportunidades anteriores quedan sin moneda hasta que se elija; su ingreso esperado se verá sin símbolo.

Limitación: Odoo calcula los totales del tablero (Kanban) y los reportes del CRM en la moneda de la compañía. Si se mezclan
oportunidades en soles y dólares, esos totales suman importes de monedas distintas sin convertirlos.
