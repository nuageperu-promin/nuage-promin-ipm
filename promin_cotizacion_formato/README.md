# promin_cotizacion_formato

**Versión 19.0.1.4.0: nuevo formato horizontal.** El reporte **Cotización PROMIN** se imprime en A4 horizontal y reproduce
el «FORMATO DE COTIZACION» entregado por PROMIN (Excel de diciembre de 2026):
- Cabecera: logo, datos de la compañía y recuadro RUC / COTIZACION / N°.
- Cliente: CLIENTE, CONTACTO (si el cliente es una persona de una empresa), C.PAGO, VENDEDOR, N° DE REQS, L.ENTREGA, MONEDA,
  E-MAIL y MOVIL (del vendedor), REFERENCIA, F.EMISION y VALIDEZ.
- Tabla de 11 columnas: ITEM, CANT., U/MEDIDA, CODIGO (código de barras del producto), DESCRIPCION, CATALOGO (referencia
  interna), MARCA, P.UNIT., DSCT%, V.TOTAL y T.ENTREGA (plazo de entrega de la línea, en días). Se completa con filas en
  blanco hasta 8 ítems y termina en «PRECIO SIN INCLUIR I.G.V».
- Condiciones: PENALIDAD, EMBALAJE, GARANTIA, IMPORTANTE, NOTA, ADJ.INF.TECNICO, CABLES y CABLES TOLERANCIA (textos editables
  en la pestaña «Otra información», grupo «Cotización PROMIN»), enlace de condiciones comerciales y cuentas corrientes
  (BCP, Continental, Scotiabank e Interbank, en dólares y soles).
- Se conservan «Cotización sin precios», la lista de materiales bajo cada ítem y los enlaces a fichas técnicas.
- **Varios contactos** (1.5.0): campo **Contactos** debajo del cliente en la cotización; se eligen entre los contactos de la empresa
  cliente (o se crean desde ahí) y se imprimen todos, separados por « / », en CONTACTO. Por defecto se cargan **todos los contactos** de la empresa cliente (se pueden quitar los que no correspondan);
  si el cliente de la cotización es una persona de una empresa, esa persona queda como contacto. Quién puede crear clientes y contactos depende de los permisos de usuario.
- **PEDIDO al confirmar** (1.5.0): el recuadro superior del reporte dice COTIZACION hasta confirmar y PEDIDO desde que está confirmada
  (también el nombre del archivo PDF).
- Campo nuevo **N° de requerimientos** en la cotización, junto a la referencia del cliente.
- Las cuentas se leen de Contabilidad > Configuración > Cuentas bancarias de la compañía (por nombre del banco y moneda);
  si falta alguna se imprime la del formato de PROMIN.

Lo que sigue describe el modelo anterior; las diferencias están arriba.

Reporte **Cotización PROMIN** en el menú Imprimir de la cotización, con el modelo entregado por Proveedores Mineros.

Contenido del PDF:
- Logo, sello ISO 9001 y direcciones (fijos en el reporte).
- Cliente (con correo y teléfono), número y fecha de cotización («12 de mayo del 2027»), referencia y «Elaborado por» (vendedor).
- Tabla: IT, Cant., UM, Producto Solicitado (descripción de la línea), Producto Ofertado (nombre del producto), Modelo (código interno), Precio Unit. e Importe. Sin columna Marca ni «Ver ficha».
- Si la cotización tiene el check «Se imprime Lista de Materiales», debajo de cada ítem se imprime su BoM (versión elegida en la línea).
- Plazo de entrega por ítem, agrupado por días (campo «Plazo de entrega» de la línea).
- Subtotal, IGV y TOTAL.
- Condiciones de venta: Moneda (lista de precios), Forma de pago (términos de pago), Validez (días hasta el vencimiento), y los textos editables Lugar de entrega, Tolerancia, Términos de venta e IMPORTANTE (pestaña «Otra información» > «Cotización PROMIN»), con el texto de PROMIN por defecto.
- Datos para emisión de OC: cuentas de la compañía de BCP, BBVA y Scotiabank (Soles y Dólares). Se reconocen por el nombre del banco; la cuenta sin moneda cuenta como Soles. Registrarlas en Contabilidad > Configuración > Cuentas bancarias.

El PDF estándar de Odoo no cambia.
