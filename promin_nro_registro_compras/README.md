# promin_nro_registro_compras

Número de registro automático para las facturas de proveedor. Solicitado por Contabilidad de PROMIN.

- Al **contabilizar** una factura (o nota de crédito) de proveedor se asigna el «Nº Registro»: **año + mes + correlativo de 4 dígitos**. Ej.: `2026120196` = diciembre 2026, registro 196.
- El mes es el de la fecha en que se contabiliza. El correlativo **reinicia cada mes**.
- Si la factura vuelve a borrador y se contabiliza otra vez, conserva su número. Si se cancela, queda un hueco.
- Se ve en el formulario de la factura (junto a los datos de cabecera) y se puede buscar por él.
- **Continuar numeración existente:** Contabilidad → Configuración → Ajustes → «Registro de compras (Nº Registro)». Indique el período (AAAAMM) y el último número usado fuera de Odoo en ese período; Odoo sigue desde ahí. En los meses siguientes empieza en 0001.
- Las facturas ya contabilizadas antes de instalar el módulo no reciben número.
