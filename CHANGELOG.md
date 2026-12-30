# Changelog — nuage-promin-ipm

Registro de versiones y actualizaciones recibidas o desarrolladas para cada módulo.
Formato por entrada: fecha, módulo(s), motivo, acción.

---

## 2026-12-30 — promin_guia_exportacion (19.0.1.0.1) — NUEVO
- **Motivo:** PROMIN entregó un formato de Guía de Exportación (EG07) y Contabilidad precisó dos casos: con incoterm EXW el tipo de traslado es «Otros» y con CIF u otros incoterms es «Exportación» y la guía debe tener antes los datos de la DAM.
- **Acción:** formato de impresión «Guía de Exportación (PROMIN)» con logo, código SUNAT, partida arancelaria (HS Code), GTIN, bien normalizado (casilla en el producto), peso total, bultos, puerto, DAM/DS y contenedores. Regla automática del motivo según el incoterm de la venta (EXW → Otros 13; otros → Exportación 09, y exige la DAM o DS antes de generar la guía electrónica). Solo para ventas a clientes del exterior. Depende de `nuage_pe_guia_pdf` y `solse_pe_cpe_guias`.

## 2026-12-30 — promin_reabastecimiento_mrp (19.0.1.2.0)
- **Motivo:** Abastecimiento pidió buscar por orden de fabricación en la pantalla de Reabastecimiento.
- **Acción:** nuevo filtro «Orden de fabricación» en la búsqueda de Reabastecimiento: muestra solo los productos con consumo pendiente en esa orden (y en las reglas de reabastecimiento).

## 2026-12-30 — promin_mrp_empleado_operacion (19.0.1.1.0)
- **Motivo:** PROMIN indicó que un trabajador solo puede estar asignado a una orden de fabricación a la vez.
- **Acción:** al iniciar una operación se bloquea si el empleado ya tiene una operación en curso en otra orden de fabricación; el aviso nombra la orden. Al pausar o terminar su operación queda libre. Aplica también en Taller (Shop Floor).


## 2026-12-28 — nuage_pe_guia_pdf (19.0.1.0.3)
- **Motivo:** el cliente de PROMIN pidió que en la guía de remisión cada ítem muestre el nombre del producto y, debajo, la nota de la línea de entrega (hoy solo salía la nota).
- **Acción:** la columna Descripción imprime el nombre del producto y, en una segunda línea en cursiva, la nota de la línea (ej. «Corresponde al ítem 120 de su OC»). Si la línea no tiene nota, solo se imprime el nombre. Verificado en pantalla con una guía de prueba.

## 2026-12-28 — promin_mrp_empleado_operacion (19.0.1.0.1)
- **Motivo:** en Taller (Shop Floor) al iniciar una operación salía `TypeError: unsupported operand type(s) for |: 'int' and 'hr.employee'`.
- **Acción:** el empleado que inicia la operación en Shop Floor llegaba como número y no como registro de empleado; ahora se convierte antes de validar. Verificado: la operación inicia sin error.

## 2026-12-28 — nuage_pe_factura_pdf (19.0.1.1.4)
- **Motivo:** Finanzas de PROMIN observó que la factura con retención del 3% no cuadraba con la cuota, que las tablas se imprimían con líneas y que faltaba una nota/observación.
- **Acción:** en facturas con retención se imprimen «Retención IGV (x%)» y «Neto a pagar» bajo el Importe Total (coincide con la cuota). Se quitaron los bordes de los bloques de cliente, totales y pie. Se agrega la fila «Observaciones» con el texto de «Términos y condiciones» de la factura (si lo tiene).

## 2026-12-28 — promin_cotizacion_formato (19.0.1.5.2)
- **Motivo:** Finanzas/Ventas pidió mostrar varios contactos del cliente y que el documento se titule «PEDIDO» al confirmar.
- **Acción:** nuevo campo «Contactos» (por defecto, todos los contactos del cliente); el PDF los muestra en una sola línea separados por « / ». El título del PDF es «COTIZACION» en borrador/enviada y «PEDIDO» al confirmar. Migración que llena los contactos de las cotizaciones en borrador o enviadas. Se corrige la etiqueta duplicada «N° de productos» (WARNING).

## 2026-12-28 — promin_reabastecimiento_mrp (19.0.1.1.0)
- **Motivo:** Abastecimiento pidió ver el origen del consumo en Reabastecimiento.
- **Acción:** columnas «Orden de fabricación» y «Órdenes de venta». Ahora depende también de `sale_stock`.

## 2026-12-28 — promin_kardex (19.0.1.3.0)
- **Motivo:** el Kardex no mostraba de dónde venía ni a dónde iba cada movimiento.
- **Acción:** columnas Origen y Destino en pantalla y PDF («Origen → Destino»); se incluyen las transferencias entre almacenes.

## 2026-12-28 — promin_mrp_transferencia_produccion (19.0.1.1.0) — módulo nuevo
- **Motivo:** Abastecimiento debe trasladar los componentes al almacén de producción antes de fabricar.
- **Acción:** al confirmar una orden de fabricación se crea una transferencia interna Stock → PROD/Existencias. El grupo «Abastecimiento» no ve los botones «Comprobar disponibilidad» ni «Anular reserva» (restricción solo de interfaz). Requiere configurar el almacén («Transferir componentes a producción» y ubicación PROD/Existencias) y asignar el grupo. Requiere instalar el módulo.

## 2026-12-28 — promin_oc_origen_columnas (19.0.1.0.2) — módulo nuevo
- **Motivo:** Compras quiere ver de qué venta y orden de fabricación proviene cada compra.
- **Acción:** columnas OV y OF en las listas de órdenes de compra. Requiere instalar el módulo.

## 2026-12-28 — promin_crm_moneda (19.0.1.0.3) — módulo nuevo
- **Motivo:** el ingreso esperado de las oportunidades asumía soles; Comercial pidió indicar la moneda.
- **Acción:** campo «Moneda» junto al ingreso esperado de la oportunidad, sin valor por defecto y obligatorio si hay monto. «Nueva cotización» usa la lista de precios de esa moneda. Requiere instalar el módulo.

## 2026-12-28 — promin_cotizacion_plantilla_check (19.0.1.0.0) — módulo nuevo
- **Motivo:** Proveedores pidió que el sistema pregunte primero si la cotización usará plantilla.
- **Acción:** check «Usa plantilla de cotización»; el campo de plantilla solo aparece si está marcado. Al instalar se marcan las cotizaciones que ya tenían plantilla. Requiere instalar el módulo.

---

## 2026-12-23 — promin_nro_registro_compras (19.0.1.0.0) — módulo nuevo
- **Motivo:** Contabilidad de PROMIN indicó que el número de registro de las facturas de compra se forma con el año, el mes de registro y un correlativo (ej. 2026120196), y pidió que se genere automáticamente al registrar una factura de proveedor.
- **Acción:** al contabilizar una factura o nota de crédito de proveedor se asigna el «Nº Registro»: año + mes (el de la fecha en que se contabiliza) + correlativo de 4 dígitos, que reinicia cada mes. Se ve en el formulario de la factura y se puede buscar por él. Si la factura vuelve a borrador y se contabiliza otra vez, conserva su número. En Contabilidad → Configuración → Ajustes («Registro de compras (Nº Registro)») se indica el período y el último número ya usado fuera de Odoo, para continuar esa numeración. Las facturas contabilizadas antes de instalar el módulo no reciben número. Requiere instalar el módulo.

## 2026-12-23 — promin_almacen_virtual (19.0.1.0.1)
- **Motivo:** Sistemas de PROMIN reportó WARNING en cada actualización: «Field stock.warehouse.promin_virtual / promin_dias_disponibilidad: unknown parameter 'tracking'».
- **Acción:** se quitó `tracking=True` de los campos «Almacén virtual» y «Días estimados para disponer». El modelo de almacén no tiene seguimiento de cambios, por lo que esa opción nunca registraba nada y solo generaba el aviso. No cambia el funcionamiento. Verificado: la actualización ya no emite ese WARNING.

## 2026-12-23 — promin_mrp_reservado (19.0.1.0.0) — módulo nuevo
- **Motivo:** Producción de PROMIN observó que en la orden de fabricación la columna de componentes decía «Consumido» aunque la orden aún no se había iniciado (en realidad mostraba la cantidad reservada).
- **Acción:** la columna se muestra como «Reservado» mientras la orden está en Borrador o Confirmada, y como «Consumido» desde que la fabricación empieza (En progreso, Por cerrar, Hecho). Solo cambia la etiqueta; no modifica cantidades, reservas ni consumos. Requiere instalar el módulo.

## 2026-12-23 — promin_reabastecimiento_mrp (19.0.1.0.0) — módulo nuevo
- **Motivo:** PROMIN pidió separar, en la pantalla de Reabastecimiento, lo que viene de producción del resto de operaciones habituales.
- **Acción:** se agregan junto al Pronóstico las columnas «Consumo en fabricación» (lo que piden como componente las órdenes de fabricación abiertas, dentro del horizonte del reabastecimiento) y «Pronóstico sin fabricación» (el pronóstico sin ese consumo). El Pronóstico original no cambia. Solo cuenta el consumo de componentes; la entrada del producto terminado no se separa. Requiere instalar el módulo.

## 2026-12-23 — promin_cotizacion_lista_materiales (19.0.1.4.0)
- **Motivo:** al confirmar una cotización, la orden de fabricación tomaba la lista de materiales estándar del producto y no la que se eligió en la línea de la cotización.
- **Acción:** la lista de materiales elegida en la línea («Lista de Materiales») se pasa ahora a la orden de fabricación que se crea al confirmar la venta. Si la línea no tiene lista elegida, todo sigue como antes. Aplica a las órdenes nuevas; las ya creadas conservan su lista y se cambia a mano en la orden.

## 2026-12-22 — promin_kardex (19.0.1.2.1)
- **Motivo:** PROMIN observó que el pie de la lista del Kardex mostraba 4.00 en Ingresos cuando los movimientos suman 2.00.
- **Acción:** se quitó la suma automática de las columnas Ingresos y Salidas de la lista. Esa suma incluía también la fila «TOTAL» y duplicaba el resultado. El total correcto es la fila «TOTAL», que no cambia. No altera movimientos, saldos ni el PDF.

## 2026-12-21 — promin_cotizacion_formato (19.0.1.4.0)
- **Motivo:** PROMIN envió el nuevo «FORMATO DE COTIZACION» (Excel, horizontal) y pidió reproducirlo igual.
- **Acción:** el reporte «Cotización PROMIN» pasa a A4 horizontal con la cabecera (logo, datos de la compañía y recuadro RUC / COTIZACION / N°), los datos del cliente y de la cotización, la tabla de 11 columnas (ITEM, CANT., U/MEDIDA, CODIGO, DESCRIPCION, CATALOGO, MARCA, P.UNIT., DSCT%, V.TOTAL, T.ENTREGA) con «PRECIO SIN INCLUIR I.G.V», las condiciones de venta y las cuentas corrientes de BCP, Continental, Scotiabank e Interbank en dólares y soles. Textos editables en la cotización: Penalidad, Embalaje, Garantía, Nota, Cables, Adjunta informe técnico y el nuevo N° de requerimientos. Se conservan «Cotización sin precios», la lista de materiales y las fichas técnicas. CODIGO sale del código de barras y CATALOGO de la referencia interna; falta confirmar con PROMIN qué dato va en CODIGO. Si la compañía no tiene registrada la cuenta de un banco y moneda, se imprime la del formato.

## 2026-12-21 — nuage_pe_oc (19.0.2.2.0)
- **Motivo:** PROMIN consultó por los campos que salen vacíos en la OC en PDF (OUR REFERENCE, INCOTERMS, METHOD OF SHIPMENT).
- **Acción:** «OUR REFERENCE» imprime la orden de venta de la OC. Nueva tabla «Vías de embarque» (Marítimo, Aéreo, Terrestre y Courier; Compras → Configuración) y campo «Vía de embarque» en la pestaña «Otra información», que se imprime en «METHOD OF SHIPMENT». El título pasa de «INCOTERMS 2000» a «INCOTERMS» y se imprime el código con la ubicación (ej. FOB Miami). El módulo ahora depende también de purchase_stock, de donde vienen los campos del Incoterm. Quedan pendientes de definir con PROMIN el campo «Aprobado por» y la aprobación de las jefaturas.

## 2026-12-21 — promin_kardex (19.0.1.2.0)
- **Motivo:** PROMIN pidió que el Kardex muestre una columna con la guía de remisión y otra con la factura.
- **Acción:** columnas «Guía de remisión» y «Factura» en la lista, la búsqueda y el PDF. La guía sale del número de la guía electrónica emitida y la factura, de las facturas publicadas ligadas a la venta o a la compra. La columna «Referencia» queda solo con la OC y la venta, sin facturas, y «N° Guía / Documento» pasa a «N° Documento».

## 2026-12-17 — promin_ov_fecha_entrega (19.0.1.0.0)
- **Motivo:** Ventas de PROMIN pidió que, al convertir la cotización (que trabaja con plazo en días) en orden de venta, el sistema solicite la fecha de entrega de cada ítem. Odoo 19 solo trae el plazo en días por línea y una fecha de entrega global en la cabecera.
- **Acción:** módulo nuevo. Campo «Fecha de entrega» en la línea de la orden de venta. Al pulsar Confirmar se abre una ventana con los ítems de bienes y la fecha sugerida (fecha de la orden + plazo en días); no deja confirmar con fechas vacías ni anteriores a hoy. La orden confirmada muestra la columna «Fecha de entrega» en lugar de «Plazo de entrega» y es editable; la cotización sigue con días. Confirmaciones sin pantalla (portal, automatizaciones) llenan la fecha con la sugerida. La entrega programada de cada ítem sigue su fecha, salvo que la cabecera tenga una fecha global. No cambia la fecha global ni los reportes.

## 2026-12-17 — promin_guia_nota (19.0.1.0.0)
- **Motivo:** PROMIN indicó que la observación escrita en la pestaña «Nota» de un reporte de ingreso no se imprimía.
- **Acción:** módulo nuevo. La plantilla de guía de solse_pe_cpe_guias solo imprimía la nota si la guía era electrónica y ya tenía número. Ahora la nota se imprime siempre que exista, en un recuadro «Observaciones» antes de la firma; en guías electrónicas pasa de junto al QR a ese recuadro.

## 2026-12-17 — promin_bloqueo_credito (19.0.2.0.0)
- **Motivo:** PROMIN pidió dividir las líneas de crédito en S/ y US$, también para el control de ventas.
- **Acción:** el contacto tiene ahora Límite de Crédito Ventas y Límite de Crédito Compras, cada uno con su línea en S/ y en US$ (casilla y monto en la misma fila). Cada moneda se controla por separado, sin convertir: una orden en soles se compara con la línea en S/ y una en dólares con la de US$; otras monedas no se controlan. La línea en S/ de ventas es el límite de crédito nativo de Odoo y la de compras conserva los campos existentes, sin migración de datos. El aviso de crédito de ventas, antes con el mensaje nativo, ahora usa el saldo por cobrar y lo confirmado sin facturar en la misma moneda. Etiquetas en español.

## 2026-12-17 — Tipo de Inventario «N» — promin_producto_clasificacion (19.0.1.2.0), promin_abcde_rotacion (19.0.1.3.0), promin_tableros_gerencia (19.0.0.6.1)
- **Motivo:** PROMIN pidió agregar el tipo «N» (producto nuevo) al Tipo de Inventario.
- **Acción:** el tipo «N» se agrega a la lista de tipos y es el valor por defecto de los productos nuevos. La corrida ABCDE asigna «N» a los productos nuevos sin movimiento y los registra en Cambios ABCDE; los tableros de gerencia reconocen el tipo «N».



## 2026-12-13 — promin_mps_explosion (19.0.1.0.0)
- **Motivo:** PROMIN (ID 11, Manufactura) pidió una «Explosión de Materiales» sobre el Programa maestro de producción: por mes y año, los materiales necesarios, la existencia y lo que falta por reabastecer.
- **Acción:** módulo nuevo. Asistente mes/año en Manufactura → Planeación. Toma el «Reabastecimiento» del mes de cada producto, usa la lista de materiales elegida en el programa maestro y agrega por material con existencia y cantidad a reabastecer. El botón dentro de la pantalla del programa maestro queda pendiente.

## 2026-12-13 — promin_rrhh_maestro (19.0.1.0.0)
- **Motivo:** RRHH de PROMIN (ID 20) envió el modelo «Maestro de personal».
- **Acción:** módulo nuevo. Reporte en Empleados → Reportes con las 31 columnas del modelo, vista en pantalla y descarga en Excel. Filtros: compañía, fecha de corte, personal activo o cesado, áreas y año de los bonos. Toma contratos, modalidad y bonos de promin_rrhh_contratos y agrega el catálogo «Tipo de trabajador».

## 2026-12-13 — promin_portal_empleado (19.0.1.1.0) y promin_rrhh_contratos (19.0.1.3.1)
- **Motivo:** RRHH de PROMIN (ID 23) pidió que lo que el personal adjunta en el portal quede en la ficha del empleado, y lo mismo desde Reclutamiento.
- **Acción:** al aprobar un dato del portal se replica en la ficha: estudios y experiencia en Currículum, derechohabientes en Nómina PE, archivos en Documentos. Pestaña «Legajo (Portal)», botón y acción «Copiar a la ficha» para lo ya aprobado, y columna «Descargar PDF» en los contratos. Reclutamiento → empleado ya copia los adjuntos de forma nativa.

## 2026-12-13 — promin_mrp_empleado_operacion (19.0.1.0.0)
- **Motivo:** PROMIN (ID 16, Manufactura) pidió bloquear que un mismo empleado ejecute la misma operación en dos órdenes de fabricación a la vez.
- **Acción:** módulo nuevo. Al pulsar Inicio, alerta si el empleado ya tiene tiempo abierto en una operación del mismo nombre en otra orden en progreso. El Inicio no avanza hasta pausar la otra o cambiar de empleado.


## 2026-12-07 — promin_oc_orden_venta (19.0.1.0.0)
- **Motivo:** PROMIN pidió incluir en la cabecera de la orden de compra el número de la orden de venta (opcional), para relacionar las órdenes de compra con las de venta.
- **Acción:** módulo nuevo. Campo «Orden de venta» (opcional) bajo la referencia del proveedor, con columna opcional en las listas, búsqueda, filtros con/sin orden de venta y registro en el chatter.

## 2026-12-07 — promin_otif_proveedores (19.0.1.0.0)
- **Motivo:** PROMIN pidió en Reportes un reporte OTIF (estándar de evaluación de proveedores) con los campos de la pestaña «Entregas» de la evaluación de proveedores.
- **Acción:** módulo nuevo. Compras → Reportes → «OTIF de proveedores»: asistente con rango de fechas, proveedores, meta OTIF (95 % por defecto) y opción de incluir evaluaciones en borrador. Resumen por proveedor (recepciones del período, a tiempo, fuera de plazo, % a tiempo ponderado por recepciones, cumple/no cumple la meta, gráfico) y detalle por evaluación (con pivote). Mide puntualidad: el módulo de evaluación no mide entrega completa.

## 2026-12-07 — promin_importaciones_control (19.0.1.0.0)
- **Motivo:** Compras de PROMIN pidió un reporte para controlar sus importaciones: toda orden de compra de importación con los gastos asociados (fletes, aduanas, etc.).
- **Acción:** módulo nuevo. Compras → Reportes → «Control de importaciones»: asistente con rango de fechas de la OC, tipos de OC (por defecto Importación, PMI), proveedores y la opción de incluir costos en destino sin validar. Muestra por cada OC de importación confirmada el valor de la mercadería (sin impuestos, en soles) y cada gasto tomado de los costos en destino (landed costs) de sus recepciones —concepto, costo en destino, fecha y factura—; las OC sin gastos salen como «Sin gastos registrados». Vistas: pivote (OC por concepto), detalle en lista y gráfico por concepto; se exporta a Excel. Dependencias: purchase_stock, stock_landed_costs y nuage_pe_oc.

## 2026-12-07 — promin_oc_tesoreria (19.0.1.0.0)
- **Motivo:** Abastecimiento de PROMIN pidió registrar cuándo se envía cada orden de compra a Tesorería y verlo en el control de órdenes de compra.
- **Acción:** módulo nuevo. Botón «Envío a Tesorería» en la orden de compra confirmada o cerrada: guarda la fecha y hora en el campo «Tesorería» (y quién la envió) y lo deja en el chatter. Nueva columna «Tesorería» en la lista de órdenes de compra y filtros «Enviadas a Tesorería» y «Pendientes de enviar a Tesorería». Una orden ya enviada no se reenvía.

## 2026-12-07 — promin_limite_compra (19.0.1.0.0)
- **Motivo:** la jefatura de Abastecimiento de PROMIN pidió limitar el monto de compra por comprador en la orden de compra.
- **Acción:** módulo nuevo. Compras → Configuración → «Límites por comprador»: tabla con el monto máximo de una orden en S/ y en US$ por comprador (y compañía). Al confirmar una orden de compra cuyo total (con impuestos) supera el límite de su comprador, el sistema no la deja confirmar y muestra «Fuera del monto permitido» con el monto de la orden y el límite; en borrador se ve un aviso amarillo en la orden, y una orden ya confirmada tampoco puede subir por encima del límite. Orden en US$ contra el límite en US$; en soles u otra moneda (convertida a soles) contra el límite en S/. Límite en 0 o comprador sin fila = sin límite. Edita la tabla el Administrador de compras.

## 2026-12-06 — promin_rrhh_contratos (19.0.1.3.0) y promin_rrhh_vacaciones (19.0.1.0.0)
- **Motivo:** observaciones de RRHH de PROMIN (Alicia Quispe) en la reunión del 04/12: la Modalidad del contrato debe ser una tabla con mantenimiento en Configuración, y en Vacaciones → Reportes necesitan un reporte con el formato de la hoja «VACACIONES» de su Excel.
- **Modalidad de contrato (promin_rrhh_contratos 1.3.0):** «Modalidad» deja de ser texto libre y pasa a ser una lista desplegable alimentada por una tabla nueva, Portal PROMIN → Configuración → «Modalidades de contrato» (alta, baja y archivado por RRHH). Se cargan 10 modalidades de uso común (inicio o incremento de actividad, necesidad de mercado, reconversión empresarial, ocasional, suplencia, emergencia, obra o servicio específico, intermitente, temporada y plazo indeterminado). La migración convierte los textos ya cargados en contratos: cada texto distinto pasa a la tabla (o se une a la modalidad que ya tenga ese nombre) y los contratos quedan enlazados, sin perder datos. En el contrato solo se elige de la lista; las modalidades nuevas se crean en Configuración.
- **Consolidado de Vacaciones (promin_rrhh_vacaciones 1.0.0, módulo nuevo):** Vacaciones → Reportes → «Consolidado de Vacaciones». Por empleado y periodo anual: saldo anterior, periodo, salidas (fecha de salida y de ingreso), días gozados y días pendientes. Se arma con las asignaciones y solicitudes aprobadas del tipo de permiso de vacaciones; se ve en pantalla o se exporta a Excel con el mismo diseño de la hoja de RRHH. Días gozados en días calendario (como la hoja), pendientes = saldo anterior + días del periodo − gozados.

## 2026-12-04 — promin_control_obligaciones_financieras (19.0.1.6.0)
- **Motivo:** PROMIN pidió controlar las líneas de crédito con sus sub productos: que la distribución cuadre con la línea aprobada y poder trabajar con bancos que permiten mover saldo entre sub productos.
- **Suma de sub productos:** al guardar una línea de crédito, la suma de la «Utilización máxima» de sus sub productos debe ser igual a la «Línea aprobada»; si es mayor o menor no deja guardar y muestra la diferencia. El formulario muestra «Distribuido en sub productos» y «Por distribuir». Las líneas ya cargadas que no cuadren darán el error la próxima vez que se guarden. Un sub producto con tope 0 ya no significa «sin tope»: todo el monto de la línea se reparte entre los sub productos.
- **Línea mixta:** nuevo check «Línea mixta» en la línea de crédito. Activado, un sub producto puede usar más de lo asignado tomando el saldo no utilizado de los sub productos siguientes (en el orden de la lista y, al llegar al final, desde el primero): su utilización máxima sube a lo utilizado y la de los que prestaron baja en el mismo monto (ej.: CAPITAL DE TRABAJO 300,000 usa 350,000 → CARTA FIANZA pasa de 100,000 a 50,000). Nueva columna «Utilización máxima ajustada» en los sub productos. La suma ajustada siempre sigue siendo la línea aprobada. Al aprobar una obligación en una línea mixta rige el disponible de toda la línea (no el del sub producto); sin el check sigue rigiendo el monto asignado a cada sub producto.

## 2026-12-03 — promin_control_obligaciones_financieras (19.0.1.5.0)
- **Motivo:** pruebas en NUAGETEST de la versión 1.4.0 y nueva solicitud de PROMIN: dos responsables de las obligaciones.
- **Botones:** se quitan del formulario «Cargar cronograma», «Generar cronograma» y «Calcular intereses (TEA)»: el cronograma y los intereses ahora los arma y recalcula el sistema solo al llenar o cambiar plazo, número de cuotas, monto, TEA o fechas.
- **Tipo de cambio en 1.000:** el campo «Tipo Cambio ($)» de la cabecera del asiento (módulos solse_pe_*) se calcula con la fecha del comprobante (`invoice_date`) y los asientos de obligaciones no la traían, por lo que siempre mostraba 1.000. Era solo visual: los apuntes ya convertían con la tasa del día de la moneda de la obligación. Ahora desembolso, pago de cuota y ajuste por diferencia de cambio la llevan, y la migración la completa en los asientos ya creados (sin cambiar importes). El campo muestra el dólar del día (venta), no necesariamente la tasa de una obligación en dólares tipo «Compra».
- **Segundo responsable:** nuevo campo «Segundo responsable» en la obligación y «Segundo responsable de alertas por defecto» en la compañía (pestaña Obligaciones financieras). Los avisos de vencimiento de cuotas y cartas fianza se crean para los dos, y ambos quedan como seguidores de la obligación para recibir sus mensajes y notificaciones.

## 2026-12-03 — promin_control_obligaciones_financieras (19.0.1.4.0)
- **Motivo:** observaciones de PROMIN al módulo de obligaciones financieras: ingresar el plazo en lugar de la fecha de vencimiento, pedir el número de cuotas con reparto automático del plazo y del monto, calcular los intereses con la TEA en cada cuota y bloquear capital e intereses.
- **Acción:** «Plazo (días)» pasa a ser el dato que se ingresa y «Fecha de vencimiento» se calcula (desembolso + plazo). Nuevo campo «Número de cuotas»: el sistema reparte el plazo y el monto en partes iguales (la última cuota absorbe el redondeo) y calcula el interés de cada cuota con la TEA sobre el saldo (saldo × ((1+TEA)^(días/360) − 1)). El cronograma se arma al llenar el formulario y se recalcula mientras la obligación esté en borrador o aprobada; botón «Generar cronograma» para forzarlo. En cada cuota quedan editables la fecha de vencimiento, la comisión y el ITF (al mover una fecha se recalculan los intereses); capital e interés quedan bloqueados en pantalla y en el servidor, y ya no se agregan ni borran cuotas a mano. Los cronogramas cargados del banco (BBVA/BCP/simple) no se recalculan solos: se marcan como «cargados del banco». Las cartas fianza no llevan cuotas.
- **Actualización:** la migración conserva el plazo de las obligaciones existentes, toma el número de cuotas de su cronograma y marca como «cargados» los cronogramas que ya existen, por lo que no cambia ningún importe ni fecha registrada.

## 2026-12-03 — promin_tableros_gerencia (19.0.0.4.0)
- **Motivo:** Abastecimiento de PROMIN (Alicia Quispe, hoja «Inv ABC» del Excel de reportería del 02/12) pidió el stock en US$ por familia y subfamilia cruzado con el tipo A/B/C/D/E. Por llevar valores es información gerencial, por lo que va en Tableros PROMIN.
- **Acción:** nuevo tablero «Inventario ABC valorizado» (pivote familia/categoría × tipo A–E, gráfico y lista; filtros por almacén y producto). Valoriza a costo actual del producto, convertido a US$ al tipo de cambio del día; solo ubicaciones internas (los almacenes virtuales en Tránsito no se valorizan). Nuevas dependencias: stock y promin_producto_clasificacion.
- **Comparativo por año (19.0.0.6.0):** nuevo reporte Tableros PROMIN → Análisis comercial → «Comparativo por año» (hojas «Análisis comp. de Rep. pedidos» y «COMPARATIVO PEDIDOS VS VENTAS» del Excel de Gerencia): por línea y por sector, sin empresas relacionadas, en US$, con pedidos por año, año anterior, crecimiento o disminución (US$ y %), % de participación, comparación a la misma fecha del año anterior, facturado y % facturado. Pendiente: comparación contra la proyección.
- **Matriz consolidada, fase 1 (19.0.0.5.0):** nuevo reporte Tableros PROMIN → Pedidos → «Matriz consolidada» con las columnas de la hoja «DATA PRINCIPAL» (Excel de Gerencia, Alicia Quispe, 06/11) disponibles hoy: periodo, pedido, OC del cliente, fecha, tipo nacional/exterior, cliente, vendedor, zona, sector, línea, marca, ABC, código, descripción, cantidad, precio, importes exterior/nacional/total en US$, pendientes de entrega y facturación, estado, fecha de entrega comercial, fecha y N° de guía, costo, utilidad, margen % y tramo 20K/50K. Pendiente: lote, anotaciones, diseñado, anticipos, bloque de la OC de compra y costos adicionales. Nueva dependencia: promin_cliente_clasificacion.
- **Menú reordenado (19.0.0.4.1):** Tableros PROMIN pasa de 10 opciones sueltas a 5 grupos con subopciones: Pedidos (Pedidos, Pedidos vs facturación, Pendientes por atender), Análisis comercial (Top clientes, Top productos, Rentabilidad), Facturación (Facturación por cliente, Facturas a empresas relacionadas), Compras (Control de compras) e Inventario (Inventario ABC valorizado).

## 2026-12-03 — promin_almacen_virtual (19.0.1.0.0) y promin_kardex (19.0.1.1.0)
- **Motivo:** Abastecimiento de PROMIN (Alicia Quispe, reunión de Inventarios del 26/11, punto 1) necesita almacenes aduanero, Miami y tránsito que no mueven Kardex, pero cuyo stock Comercial debe ver con un tiempo estimado para disponer (3, 12 y 45 días).
- **Acción:** módulo nuevo promin_almacen_virtual: check «Almacén virtual» y «Días estimados para disponer» en el almacén (ADUA/MIAM/TRANS se marcan al instalar), reporte «Stock por almacén» en Ventas e Inventario → Reportes con Disponibilidad (Inmediato / N días). promin_kardex 1.1.0: «todos los almacenes» excluye los virtuales. No cambia la valorización contable.

## 2026-12-02 — promin_producto_clasificacion (19.0.1.1.0)
- **Motivo:** Abastecimiento de PROMIN (Alicia Quispe, reunión de Inventarios del 26/11, punto 2) pidió activar etiquetas para filtros y reportes (marca, tipo de cable, calibre, color).
- **Acción:** nuevos campos «Tipo de cable», «Calibre» y «Color» con tablas administrables; junto con «Marca» pasan a la pestaña Inventario, grupo «OTRAS CARACTERÍSTICAS». El mantenimiento de Marcas, Tipos de cable, Calibres y Colores queda en Inventario → Configuración → Productos (antes Marcas estaba en Ventas → Configuración). Filtros y agrupaciones en productos, Análisis de ventas y Análisis de compras. Los valores se cargan por Excel.

## 2026-12-02 — promin_kardex (19.0.1.0.0)
- **Motivo:** Abastecimiento de PROMIN (Alicia Quispe, reunión de Inventarios del 26/11, punto 6) pidió visualizar el Kardex con fechas de ingreso y salida, proveedor, cliente y OC.
- **Acción:** módulo nuevo. Inventario → Reportes → «Kardex por producto»: producto, almacén opcional y fechas; muestra stock anterior, movimientos con N° de nota, fecha, tipo de movimiento, cliente/proveedor, referencia (OC, pedido, factura), lote/carrete, ingresos, salidas y stock acumulado; exporta a Excel e imprime PDF.

## 2026-12-02 — promin_abcde_rotacion (19.0.1.0.0)
- **Motivo:** Abastecimiento de PROMIN (Alicia Quispe, 02/12, «Reporte ABC – Rotación») entregó la regla de rotación para clasificar el inventario.
- **Acción:** módulo nuevo. Actualiza automáticamente el «Tipo de Inventario» (A–E) según los meses con salida por venta: A ≥ 6, B 4–5 y C 2–3 meses en los últimos 12; D 1 mes en los últimos 18; E ninguno en 18. Corrida semanal (lunes 07:00) y botón «Recalcular ahora» en la compañía; parámetros por compañía; historial de cambios por corrida; exclusión por producto. Depende de promin_producto_clasificacion. 1.2.0: ventanas corregidas según el correo de Alicia del 27/11 (A-C a 12 meses, D-E a 18) y movimiento = salida por venta. 1.1.0: botón «Ver y exportar a Excel» en la corrida y menú «Cambios ABCDE (exportar)» con referencia, marca, categoría, filtros y agrupación.

## 2026-12-02 — promin_rrhh_encuestas (19.0.1.1.0)
- **Motivo:** RRHH de PROMIN (Alicia Quispe, 26/11) pidió poder cambiar al jefe que evalúa al colaborador, porque hay cambios de área o de jefatura de un año a otro y debe calificar el jefe anterior.
- **Acción:** el asistente «Generar evaluaciones» tiene el campo opcional «Jefe evaluador», que reemplaza al Responsable de la ficha para los empleados elegidos. En una evaluación pendiente el jefe evaluador es editable (actualiza el correo de envío y el nombre precargado en la encuesta); una evaluación completada no admite el cambio. Sin cambios de datos: basta actualizar el módulo.

## 2026-12-01 — promin_rrhh_contratos (19.0.1.2.0)
- **Motivo:** RRHH de PROMIN (Alicia Quispe, 26/11) pidió trazabilidad de renovaciones de contrato y de remuneraciones en campos independientes, y guardar el historial de contratos en el Portal del Empleado.
- **Acción:** módulo nuevo. Cada contrato o adenda es un registro con tipo, modalidad, inicio, vencimiento, remuneración, bono y PDF; pestaña «Contratos» en el empleado; alertas de vencimiento (30 días por defecto, parámetro por compañía, responsable por defecto); publicación en el Portal con un clic; reportes de vigentes, por vencer y evolución de remuneraciones. Bonos del maestro de personal: encargatura (con vigencia y aviso de vencimiento), no remunerativo y por objetivos comerciales (anual), con los vigentes en la ficha del empleado. Los tipos de bono son una tabla administrable (Portal PROMIN > Configuración > Tipos de bono) y el menú se agrupa en «Contratos» (Historial, Por vencer, Contratos y documentos) y «Configuración» (Accesos al portal, Tipos de bono). Instalación: Aplicaciones > Actualizar lista de aplicaciones > Instalar «PROMIN - Historial de contratos».

## 2026-11-30 — promin_cliente_clasificacion (19.0.1.0.0)
- Nuevo: campos Zona y Sector en el contacto (bajo Etiquetas); tablas administrables en Ventas → Configuración con los valores de la plantilla de clientes de PROMIN; filtros y agrupaciones en Contactos y, para Zona y Sector, en el Análisis de ventas.

## 2026-11-30 — promin_producto_clasificacion (19.0.1.0.0)
- Nuevo: campos «Tipo de Inventario» (A–E) y «Marca» en el producto (Información general, bajo Categoría), tabla de Marcas (Ventas → Configuración → Marcas, con 18 marcas de la plantilla de PROMIN), filtros/agrupaciones en productos y columnas de agrupación en Análisis de ventas y Análisis de compras.

## 2026-11-30 — nuage_pe_oc (19.0.2.1.1)
- Mejora: el menú Compras → Reportes → "Compras" pasa a llamarse "Análisis de compras" (igual que el título de la vista) y se agrega "Tipo de OC" al análisis (agrupar en tabla dinámica/gráfico y buscar). 2.1.1: corrige error al actualizar (archivo de traducción inválido); el nombre se fija por código en todos los idiomas.

## 2026-11-23 — promin_portal_empleado (19.0.1.0.0)
- Nuevo: Portal del Empleado (1.ª entrega). Mis datos (DNI, derechohabientes, estudios, experiencia, CUL) con aprobación de RRHH; Mis documentos (contratos publicados por RRHH y boletas PDF con registro de lectura); accesos al portal desde Empleados.

## Cómo agregar una entrada nueva

Cuando se reciba una corrección de un módulo de terceros, o se complete una
versión de un desarrollo propio:

## AAAA-MM-DD — <nombre técnico del módulo>

- **Motivo:** <qué se corrigió, mejoró o desarrolló>
- **Acción:** <qué se hizo: código actualizado, "Actualizar" ejecutado en Aplicaciones, etc.>

---

## 2026-11-29 — promin_bimoneda_pen_usd (19.0.1.2.3)
- **Motivo:** José Luis (PROMIN) registró una venta de USD 2,000 (F FFI-00000004, T.C. 3.447) y el Estado de resultados en USD mostró 2,009.33. El «Saldo USD» de los apuntes en dólares se calculaba comparando contra la moneda USD estándar, pero Solse crea monedas separadas por tipo de cambio («USD / Venta», «PEN / Compra»); la comparación fallaba y se convertían los soles a la tasa estándar de la fecha.
- **Acción:** el cálculo compara por código de moneda; las líneas en soles de un comprobante en dólares (ej. costo de ventas) usan el T.C. del comprobante. Al actualizar, un script de migración recalcula el «Saldo USD» de todos los apuntes (puede tardar: actualizar fuera de horario). Resultado esperado en el caso: ingreso USD 2,000.00, IGV 360.00, costo USD 1,000.00.
- **Revisión de los demás módulos bimoneda (mismo día):** `promin_bimoneda_flujo`, `promin_bimoneda_antiguedad` y `promin_estado_patrimonio` leen el «Saldo USD» del apunte, por lo que quedan corregidos con esta actualización (no requieren cambios). `promin_tableros_gerencia` (19.0.0.3.1) tenía su propio SQL con el mismo defecto: reconocía el dólar por registro y no por código, lo que duplicaba filas o aplicaba un factor ~1.0047 a pedidos en «USD / Venta»; ahora reconoce el dólar por código y el Tablero de facturación toma el importe original de las líneas en USD. Actualizar ambos módulos.

## 2026-11-29 — promin_cuotas_vendedor (19.0.1.0.1) — módulo nuevo
- Solicitud de Ventas (Excel «Reporte de ventas vendedor vs cuota»): tabla de **cuotas anuales por vendedor** (US$; cuota por mes = anual ÷ 12) y reporte **Avance de venta por vendedor** (Ventas → Reportes; las cuotas se registran en Ventas → Configuración → Cuotas por vendedor): cuota anual, cuota por mes, cuota a la fecha, venta acumulada en US$ (pedidos confirmados o facturado, desde el 1 de enero hasta la fecha de corte), % de avance sobre la cuota anual y sobre la cuota a la fecha, diferencia y venta de cada mes, con fila TOTAL. Depende de `promin_tableros_gerencia`. Permisos para el gerente de ventas sobre los modelos del reporte (sin ellos Odoo ocultaba el menú). El cálculo se contrastó con el Excel de muestreo (cuota total 12,000,000; cuota a la fecha 6,000,000; % avance de cada vendedor).

## 2026-11-29 — nuage_pe_oc (19.0.2.0.0)
- Solicitud de Abastecimiento (prefijos con numeración independiente): el «Tipo de OC» pasa de lista fija en el código a una **tabla administrable** (Compras → Configuración → Tipos de OC): código (PML, PMI...), descripción, orden, activo y el **correlativo**: muestra el próximo número y permite subirlo (no bajarlo, para no repetir números); cuenta las OC emitidas. Crear un tipo nuevo crea su secuencia automáticamente. El número se asigna al **guardar** la OC (sin cambios en ese comportamiento) y conserva el prefijo si luego se cambia el tipo. No se puede cambiar el código ni borrar un tipo con OC emitidas (se archiva).
- **Migración:** las OC existentes se enlazan con su tipo; se conservan las secuencias y contadores actuales (los 7 tipos PMA, PMC, PMI, PML, PMS, PMT, SRV vienen cargados con sus secuencias). Se quitan los 7 filtros fijos por tipo del buscador de OC; se sigue buscando por el campo «Tipo de OC» y agrupando por tipo.
- Recordatorio: la numeración solo se aplica si la compañía tiene activo «Numerar OC por tipo (PROMIN)» (Ajustes → Compañías → pestaña «Órdenes Compra»).

## 2026-11-29 — promin_cotizacion_formato (19.0.1.3.2)
- Solicitud de Ventas: enlace a la Ficha Técnica (PDF) de cada producto en la cotización. Nuevo catálogo «Fichas técnicas» (Ventas → Configuración) con nombre, idioma (español / inglés) y archivo PDF; el producto elige una ficha en español y/o una en inglés (pestaña «Ficha técnica»). El reporte «Cotización PROMIN» imprime bajo el producto ofertado «Ficha técnica: Español | English» como enlaces; el enlace usa el código de acceso del adjunto (abre sin iniciar sesión) y el dominio `web.base.url`; el visor muestra el nombre de la ficha (ej. «Enchufes-5-8-kV-Powermax-es.pdf») en vez de «archivo.pdf». Sin ficha no se imprime nada. Una misma ficha puede servir a varios productos; los productos también se asignan desde la propia ficha (campo «Productos», con búsqueda en el catálogo).

## 2026-11-29 — promin_cotizacion_lista_materiales (19.0.1.3.0)
- Solicitud de PROMIN: al activar «Se imprime Lista de Materiales», la lista se imprime **por una unidad** del producto (antes se multiplicaba por la cantidad cotizada), solo con los materiales marcados «Imp. Cot». La cantidad = cantidad del componente ÷ cantidad que produce la BoM, con conversión de unidad si la línea usa otra. Sin migración.

## 2026-11-29 — promin_cotizacion_formato (19.0.1.2.0)
- Solicitud de PROMIN: columna «Días Entrega» junto a «Modelo» en el reporte «Cotización PROMIN» (toma el «Plazo de entrega» de la línea; vacío si es 0). Se imprime con o sin precios.

## 2026-11-29 — promin_cotizacion_formato (19.0.1.1.0)
- Solicitud de Ventas (Nanci Chávez, vía Alicia Quispe): emitir cotizaciones sin precio. No existía restricción: lo que faltaba era poder imprimir sin precios. Nuevo casillero «Cotización sin precios» en la cotización (junto a la validez): el reporte «Cotización PROMIN» omite Precio Unit., Importe y el bloque Subtotal / IGV / Total. Mientras esté marcado no se puede confirmar el pedido. Solo afecta al formato PROMIN (el PDF estándar de Odoo sigue mostrando precios).

## 2026-11-29 — promin_control_obligaciones_financieras (19.0.1.3.0)
- Impresión (observación de PROMIN: el pagaré no tenía opción de imprimir ni descargar a Excel): menú Imprimir → «Ficha de obligación financiera» (PDF con datos del pagaré y cronograma de cuotas con totales) y botón «Exportar a Excel» del formulario (datos y cronograma en .xlsx). Archivos nuevos: `report/obligacion_report.xml` y `controllers/`.

## 2026-11-29 — promin_control_obligaciones_financieras (19.0.1.2.0)
- Alertas de vencimiento (solicitud de PROMIN, Alicia Quispe 26/11): **cuotas 4 días** antes y **cartas fianza 20 días** antes (parámetros por compañía; antes un solo valor de 7). Las cartas fianza no tenían cuotas y nunca generaban aviso: ahora el aviso sale por la fecha de vencimiento de la carta y se reinicia si cambia la fecha (renovación). Nuevo parámetro «Responsable de alertas por defecto» (compañía): se propone al crear obligaciones y recibe el aviso si la obligación no tiene responsable. La migración baja de 7 a 4 días a las compañías que seguían con el valor original.
- Reportes nuevos: «Saldo por banco, línea y sub producto» (pivote) y «Disponible por línea y sub producto» (máximo, utilizado y disponible).

## 2026-11-28 — promin_control_obligaciones_financieras (19.0.1.1.0)
- Mejora (observación de PROMIN, hoja RESUMEN 1): el campo "Tipo" pasa a llamarse **Producto**; nuevo **Sub producto** por línea de crédito (pestaña "Sub productos" con utilización máxima y plazo) y en cada obligación. Al aprobar se valida que el sub producto pertenezca a la línea, que el monto no exceda el máximo del sub producto y que el plazo no exceda el permitido.

## 2026-11-26 — promin_portal_empleado (19.0.1.0.1)

- **Motivo:** las páginas del trabajador (`/my/empleado/datos`, `/my/empleado/documentos`) devolvían «Internal Server Error» en el staging de PROMIN. Reproducido en NUAGETEST: las rutas no declaraban `website=True` y el diseño del portal fallaba al armar el selector de idioma (`TypeError: object of type 'NoneType' has no len()`).
- **Acción:** se agregó `website=True` a las 9 rutas del controlador `controllers/portal.py`. Sin cambios de datos ni de vistas: basta actualizar el módulo (Aplicaciones > Portal PROMIN > Actualizar) y reiniciar. Verificado en NUAGETEST: `/my`, `/my/empleado/datos` y `/my/empleado/documentos` responden 200 con un usuario de portal.

---

## 2026-11-25 — nuage_pe_rate_fill y nuage_pe_rate_origen (19.0.1.0.0)

- **Motivo:** Alex Moreno (PROMIN) pidió pasar a PROMIN los módulos de tipo de cambio ya usados por Nuage: consultar el T.C. SUNAT de fechas sin registro y fijar el T.C. de las notas de crédito/débito según su comprobante de origen.
- **Acción:** `nuage_pe_rate_fill` (nuevo, depende de `account` y `solse_pe_rate_api`): en comprobantes en USD consulta en línea el T.C. de la fecha al cambiar fecha/moneda y al confirmar; si es fin de semana o no hay dato usa el último día hábil anterior (hasta 7 días) sin crear filas falsas, recalcula borradores cuando entra una tasa nueva y el botón «Actualizar T.C.» rellena los días hábiles faltantes de los últimos 30 días. `nuage_pe_rate_origen` (nuevo, depende de `account`, `solse_pe_accountant` y `solse_pe_rate_api`): en NC/ND en borrador (ventas y compras) toma del comprobante de origen la fecha del T.C., el T.C. mostrado, el T.C. interno (PLE/SIRE) y la tasa del asiento; no modifica notas confirmadas. Instalar ambos desde Aplicaciones (Actualizar lista de aplicaciones).

---

## 2026-11-25 — nuage_vendor_evaluation (19.0.1.0.1)

- **Motivo:** en la reunión se acordó instalar el módulo de Evaluación de Proveedores (Nuage Peru) para calificar a los proveedores con criterios ponderados, con el cumplimiento de entregas calculado desde las recepciones de compras.
- **Acción:** módulo nuevo (sobre `purchase`, `purchase_stock` y `mail`): evaluaciones por proveedor y periodo con criterios configurables, cálculo automático de entregas a tiempo, estados borrador/confirmada (solo el responsable de compras puede reabrir una confirmada; los campos quedan bloqueados al confirmar), calificación en la ficha del proveedor y reportes. Incluye pruebas automáticas (11, sin fallos). Instalar desde Aplicaciones (Actualizar lista de aplicaciones → Evaluación de Proveedores → Instalar); ver `nuage_vendor_evaluation/INSTALAR.md`.

---

## 2026-11-24 — promin_bloqueo_credito (19.0.1.2.0)

- **Motivo:** el área de ventas observó que, al exceder el cliente su línea de crédito, el bloqueo debe aplicarse sobre la generación de la orden de venta: el sistema debe permitir crear e imprimir la cotización, pero no convertirla en orden de venta.
- **Acción:** con el check activo y el cliente en su límite, la cotización ya se puede crear, editar, imprimir y enviar; solo se bloquea **Confirmar** (se oculta el botón, aparece un aviso rojo y la confirmación por otra vía se rechaza con mensaje). El check de ventas pasa a llamarse «Bloquear Orden de Venta». Compras no cambia. Actualizar el módulo desde Aplicaciones.

---

## 2026-11-24 — promin_cotizacion_formato (19.0.1.0.3)

- **Motivo:** ventas pidió un campo editable de texto «Lugar de entrega» en la cotización, que se imprima en el reporte.
- **Acción:** el campo «Lugar de entrega» (ya existente e impreso en «Condiciones de venta» de la Cotización PROMIN) se muestra ahora en el bloque **Entrega** de la cotización, debajo de «Estado de la entrega». El módulo depende además de `sale_stock`. Actualizar el módulo desde Aplicaciones.

---

## 2026-11-23 — promin_rrhh_encuestas (19.0.1.0.0)

- **Motivo:** RRHH de PROMIN envió los modelos de encuesta de clima laboral y evaluación de desempeño (90°) y pidió gestionarlos por formularios con resultados cuantitativos y cualitativos.
- **Acción:** módulo nuevo sobre `survey`. Carga la encuesta de clima (anónima, con segmentos) y la de desempeño (jefe a subordinado, por invitación); asistente para generar las evaluaciones por jefe y enviarles el enlace; resultados por empleado/área/competencia y por pregunta/segmento. Requiere instalar antes el módulo estándar Encuestas.

---

## 2026-11-22 — promin_cotizacion_lista_materiales (19.0.1.2.0) y promin_cotizacion_formato (19.0.1.0.2)

- **Motivo:** PROMIN pidió elegir, al confeccionar la lista de materiales (BoM), qué componentes se imprimen en la cotización; y la cotización «Cotización PROMIN» separaba en páginas distintas la cabecera y el detalle cuando la lista de materiales era larga.
- **Acción:** `promin_cotizacion_lista_materiales`: nuevo check «Imp. Cot» en cada componente de la BoM (por defecto desactivado); la cotización imprime solo los componentes con el check activo. `promin_cotizacion_formato`: la lista de materiales se imprime fila por fila dentro de la tabla de ítems, de modo que continúa en la página siguiente en vez de saltar completa y dejar la primera página casi vacía. Actualizar ambos módulos desde Aplicaciones y marcar «Imp. Cot» en las BoM que corresponda.

---

## 2026-11-22 — promin_ejecutivo_tecnico (19.0.1.0.0)

- **Motivo:** PROMIN pidió registrar un «Ejecutivo Técnico» por cotización/orden de venta, además del Vendedor, y verlo en las listas.
- **Acción:** módulo nuevo (depende de `sale`). Agrega el campo Ejecutivo Técnico (usuario interno) debajo del Vendedor en Otra información, como columna en las listas de cotizaciones y órdenes de venta, y en búsqueda/agrupación. Instalar desde Aplicaciones.

---

## 2026-11-22 — promin_bloqueo_credito (19.0.1.1.0)

- **Motivo:** PROMIN pidió un límite de crédito también para compras: no colocar órdenes de compra a un proveedor por encima del límite establecido, con la misma lógica de aviso y bloqueo que ya existe en ventas.
- **Acción:** el módulo ahora depende también de `purchase`. En el contacto: «Límite de crédito» pasa a llamarse «Límite de Crédito Ventas» y se agregan «Límite de Crédito Compras» (casilla + monto, como en ventas) y el check «Bloquear Cotización/Orden de Compra»; el check de ventas se renombra «Bloquear Cotización/Orden de Venta». En la cotización/orden de compra aparece un aviso amarillo cuando deuda pendiente al proveedor + órdenes confirmadas sin facturar + la orden actual superan el límite; con el check activo el aviso es rojo, no se puede grabar y se ocultan Enviar, Confirmar y Aprobar (cancelar sigue permitido). Actualizar el módulo desde Aplicaciones.

---

## 2026-11-17 — promin_bloqueo_credito (19.0.1.0.0)

- **Motivo:** PROMIN pidió que, cuando un cliente llegó a su límite de crédito, no se pueda grabar ni continuar su cotización/orden de venta (hoy Odoo solo muestra un aviso).
- **Acción:** módulo nuevo (depende de `sale` y `account`). Agrega en el contacto, bajo «Límites de crédito», el check «Bloquear generación de Cotización/Orden de Venta». Con el check activo y el límite alcanzado, la cotización no se puede grabar, se ocultan Enviar y Confirmar y se rechaza confirmar o enviar por otra vía; cancelar sigue permitido. Instalar desde Aplicaciones.

---

## 2026-11-17 — promin_cotizacion_formato (19.0.1.0.1) y promin_cotizacion_lista_materiales (19.0.1.1.0)

- **Motivo:** Proveedores Mineros entregó su modelo de cotización y Alex Moreno pidió que la lista de materiales impresa use la versión elegida en la línea del ítem.
- **Acción:** `promin_cotizacion_formato` (nuevo) agrega el reporte «Cotización PROMIN» en el menú Imprimir de la cotización, con el formato del modelo: encabezado con logo e ISO, datos del cliente y del vendedor, tabla de ítems, plazos de entrega por ítem, totales, condiciones de venta, bloque IMPORTANTE y datos bancarios (BCP, BBVA, Scotiabank) tomados de las cuentas de la compañía. Agrega en la cotización los textos editables Lugar de entrega, Tolerancia, Términos de venta e IMPORTANTE. `promin_cotizacion_lista_materiales` 1.1.0: la lista de materiales impresa usa la versión elegida en la línea (`bom_id`) y muestra su referencia; si no hay una elegida, usa la BoM por defecto. Instalar `promin_cotizacion_formato` y actualizar `promin_cotizacion_lista_materiales` desde Aplicaciones; registrar las cuentas bancarias de la compañía.

---

## 2026-11-13 — promin_cotizacion_lista_materiales (19.0.1.0.0)

- **Motivo:** el equipo de Ventas de PROMIN necesita, en algunas cotizaciones de tableros, imprimir debajo de cada producto su lista de materiales (BoM).
- **Acción:** módulo nuevo (depende de `sale` y `mrp`). Agrega en la cotización el check «Se imprime Lista de Materiales». Si está activo, el PDF estándar imprime bajo cada producto con BoM sus componentes de primer nivel (código, descripción, cantidad multiplicada por lo cotizado y unidad), sin precios. Con el check apagado el PDF no cambia. Instalar desde Aplicaciones.

---

## 2026-11-13 — solse_pe_vat (19.0.1.4), solse_pe_edi (19.0.1.5), solse_pe_cpe_guias_transp (19.0.1.0.5), solse_pe_sire_ventas (19.0.0.14), solse_pe_sire_compra (19.0.2.7), solse_pe_accountant (19.0.1.5) y solse_pe_cpe_pos (19.0.1.13)

- **Motivo:** al actualizar el submódulo en Staging, Odoo 19 mostraba avisos (WARNING) en el log: dos campos de `res.partner` con la misma etiqueta «Estado», un campo traducible y almacenado (`account.move.line.nombre_producto`) que no se calcula bien en todos los idiomas, y dos campos «Transbordo programado» repetidos entre módulos de guías, campos con etiqueta repetida en SIRE («Periodo» y «Nombre de archivo zip»), alertas de accesibilidad en el asistente de diagnóstico de la Tabla 34 y cuatro asistentes de POS sin reglas de acceso.
- **Acción:** `solse_pe_vat`: la etiqueta de `state_sunat` pasa a «Estado SUNAT». `solse_pe_edi`: `nombre_producto` deja de almacenarse (solo se usa en una línea comentada de un reporte; la columna existente no se borra). `solse_pe_cpe_guias_transp`: la etiqueta de `pe_grt_transbordo_programado` pasa a «Transbordo programado (GRT)». `solse_pe_sire_ventas` y `solse_pe_sire_compra`: `periodo_id` pasa a «Reporte de periodo» y `datas_zip_fname_02` a «Nombre de archivo zip (8.5)». `solse_pe_accountant`: las alertas del asistente de diagnóstico Tabla 34 llevan `role="status"`. `solse_pe_cpe_pos`: se agregan reglas de acceso (usuarios internos) para los asistentes `sale.advance.pos.order`, `pos.return.picking`, `pos.return.picking.line` y `pe.pos.recover.wizard`. No cambia datos ni funcionalidad. Actualizar los siete módulos desde Aplicaciones.

---

## 2026-11-13 — promin_control_obligaciones_financieras (19.0.1.0.1)

- **Motivo:** PROMIN pidió el control de obligaciones financieras (pagarés y otros) con alertas de vencimiento, vinculado al registro contable (Anexo B, 14.1). Alicia Quispe entregó el listado de pagarés, los cronogramas del BBVA y del BCP, el tratamiento contable y los ejemplos de asientos.
- **Acción:** módulo nuevo (depende de `account` y `mail`). Registra pagarés, cartas fianza, leasing, descuento de facturas y otras obligaciones, con cronograma de cuotas que se carga pegando el texto del banco (formatos simple, BBVA y BCP), líneas de crédito con utilizado y disponible, y alertas diarias por actividad. Reportes: calendario de vencimientos, saldo por banco, intereses y comisiones por mes y parte corriente / no corriente. Genera los asientos de desembolso, pago de cuota (pasivo, interés, comisión e ITF contra banco) y ajuste mensual por diferencia de cambio por documento, sin devengo de intereses. Roles: Tesorería, Jefe de Finanzas (aprueba), Contabilidad y Consulta. Validado en NUAGETEST con el pagaré BCP en soles y el BBVA en dólares: los asientos coinciden con los ejemplos de PROMIN. Tras instalar desde Aplicaciones, configurar en la compañía (pestaña «Obligaciones financieras») el diario y las cuentas de intereses, comisiones, ITF y diferencia de cambio.

---

## 2026-11-11 — promin_bimoneda_antiguedad (19.0.1.0.1) y promin_tableros_gerencia (19.0.0.3.0)

- **Motivo:** PROMIN pidió que «Cuenta por cobrar vencida» y «Cuenta por pagar vencida» se puedan ver en soles o en dólares, igual que los demás reportes bimoneda. También pidió llegar al nivel de documento en los tableros.
- **Acción:** `promin_bimoneda_antiguedad` (módulo nuevo; depende de `account_reports` y `promin_bimoneda_pen_usd`) crea las variantes «(USD)» y «(SOL)» de ambos reportes; el saldo vencido en dólares se calcula al tipo de cambio del movimiento y el símbolo es US$. `promin_tableros_gerencia` 0.3.0 agrega agrupación por pedido, comprobante u orden de compra, por producto, y un botón para abrir el documento desde la lista. Instalar el primero desde Aplicaciones y actualizar el segundo.

---

## 2026-11-08 — promin_tableros_gerencia (19.0.0.2.0, prototipo)

- **Motivo:** PROMIN pidió tableros gerenciales en dólares (Anexo B, 14.4): pedidos, pedidos vs facturación, pendientes por atender, rentabilidad y control de compras.
- **Acción:** módulo nuevo (depende de `sale`, `sales_team`, `account`, `purchase` y `sale_margin`), con menú «Tableros PROMIN» y 9 tableros sobre tres vistas SQL (pedidos, facturación y compras) convertidas a USD al tipo de cambio de la fecha. Agrega al cliente los campos «Empresa relacionada» y «Sector (tableros)», y al pedido de venta el «Integrador» (interno o externo). Prototipo para validar criterios en la reunión con PROMIN; faltan mercado, marca, foto mensual de pendientes y rentabilidad por lote. Instalar desde Aplicaciones.

---

## 2026-11-06 — promin_libros_impresos (19.0.1.0.2)

- **Motivo:** PROMIN pidió el Libro Diario (5.1) y el Libro Mayor (6.1) impresos en PDF, con el formato clásico de sus modelos.
- **Acción:** módulo nuevo (depende de `account` y `solse_pe_accountant`). Se usa desde Contabilidad → Reportes → «Libros contables impresos»: período, folio inicial y cuentas opcionales. No reemplaza a los libros electrónicos PLE; usa el mismo libro, CUO y correlativo para que ambos coincidan. Instalar desde Aplicaciones.

---

## 2026-11-06 — solse_pe_payroll_renta5 (19.0.1.0.0)

- **Motivo:** mostrar paso a paso cómo se calculó la retención de renta de 5ta categoría de cada recibo (regla R5TA_001 de `solse_pe_payroll`), para revisión del contador y del trabajador.
- **Acción:** módulo nuevo (depende de `solse_pe_payroll`); no modifica la regla ni el cálculo de la nómina. Agrega la pestaña «Renta de 5ta» en el recibo, la lista «Detalle de Renta de 5ta» y un PDF. Instalar desde Aplicaciones y recalcular las hojas para generar el detalle.

---

## 2026-11-04 — promin_versionado_cotizaciones (19.0.1.0.0)

- **Motivo:** desarrollo del cronograma «Versionado de cotizaciones»: cada revisión conserva el número con sufijo (S00123, S00123-V2…), solo la última versión sigue activa y las anteriores quedan como referencia navegable.
- **Acción:** módulo nuevo (depende de `sale`). Botón manual «Nueva versión» con motivo opcional; la versión anterior se cancela y queda bloqueada para confirmar o volver a cotización. Instalar desde Aplicaciones.

---

## 2026-11-03 — nuage_pe_retencion (19.0.2.0.0)

- **Motivo:** PROMIN solicita que el Comprobante de Retención viaje a la OSE Nubefact igual que las facturas: generación del XML UBL 2.0 (Retention-1), firma, envío (sendBill), lectura del CDR, estados en el comprobante y envío automático al emitir (más reintento por cron cada 15 min).
- **Acción:** Desarrollo nuevo; depende de `solse_pe_cpe`. Activar "Enviar retenciones a la OSE" en la empresa. Las retenciones anteriores quedan como "No enviado". Actualizar el módulo desde Aplicaciones.

---

## 2026-11-03 — python_deps/pysimplesoap (versión 1.16.2.post1)

- **Motivo:** tras el cambio de HTTPS, Staging seguía mostrando el mismo error (`fixer() missing 3 required positional arguments`). Como la copia corregida declaraba la misma versión (1.16.2) que la ya instalada, `pip` la daba por satisfecha y no la reinstalaba.
- **Acción:** la copia pasa a declarar la versión `1.16.2.post1`, de modo que `pip` la reinstale al actualizar. Sin otros cambios de código.

---

## 2026-11-03 — python_deps/pysimplesoap (conexión HTTPS)

- **Motivo:** en Staging, el envío a la OSE llegaba a abrir la conexión pero fallaba con `fixer() missing 3 required positional arguments: 'key_file', 'cert_file', and 'check_hostname'`. PySimpleSOAP 1.16.2 compara versiones de httplib2 como texto (`"0.20.4" <= "0.7.7"` es verdadero) y aplica un parche de httplib2 de 2012 que reemplaza `http.client.HTTPSConnection.__init__` y rompe todo HTTPS.
- **Acción:** en `python_deps/pysimplesoap/pysimplesoap/transport.py` las versiones se comparan numéricamente (tercer cambio mínimo sobre 1.16.2). Sin cambios en Solse. Probado con una llamada HTTPS real a un servidor TLS local. Requiere actualizar el submódulo y reconstruir en Staging.

---

## 2026-11-03 — python_deps (renombre de carpeta)

- **Motivo:** la carpeta `vendor/` en la raíz del repo hacía fallar la compilación de estilos de Odoo (`@import "vendor/rfs"` de Bootstrap se resolvía contra ella: "File to import not found or unreadable: .../nuage-promin-ipm/vendor/rfs", bundle `web.assets_web`), dejando la interfaz sin estilos.
- **Acción:** se renombra a `python_deps/` (sin otro cambio de contenido) y se ajusta `requirements.txt`. Requiere actualizar el submódulo y reconstruir dependencias en Staging.

---

## 2026-11-03 — requirements.txt (pysimplesoap, corrección)

- **Motivo:** el cambio del 2026-11-02 (`PySimpleSOAP==1.16.2` de PyPI) no se pudo instalar en Staging (Odoo.sh, Python 3.12): "Could not install dependencies (see pip.log)". El `setup.py` de esa versión importa el paquete y este usa `inspect.getargspec`, eliminado en Python 3.11.
- **Acción:** se incluye en `python_deps/pysimplesoap/` una copia de PySimpleSOAP 1.16.2 con dos cambios mínimos (`transport.py`: `getargspec` -> `getfullargspec`; `setup.py` sin importar el paquete) y `requirements.txt` la instala desde este mismo repositorio. Comportamiento idéntico a 1.16.2. No se modifica código de Solse. Requiere reconstruir/reinstalar dependencias en Staging.

---

## 2026-11-02 — requirements.txt (pysimplesoap)

- **Motivo:** en Staging, el envío de comprobantes a la OSE fallaba en todos los casos con `unsupported operand type(s) for +: 'NoneType' and 'str'`. El traceback apuntaba a `pysimplesoap/client.py:243` (`soap_action = self.action + method`), que es la versión del fork `nuageperu-promin/pysimplesoap@master` que pedía este archivo. Solse (`solse_pe_cpe`) espera el comportamiento de la versión pública 1.16.2 (cabecera SOAPAction solo si `action` no es None), que es la que corre en los servidores de pruebas donde el envío funciona.
- **Acción:** se reemplaza el fork por `PySimpleSOAP==1.16.2`. No se modifica código de Solse ni el fork. Requiere reconstruir/reinstalar dependencias en Staging.

---

## 2026-10-28 — Paquete: estados financieros en bimoneda + cierre y apertura contable

- **promin_bimoneda_pen_usd 19.0.1.2.2** (actualización): agrega el Balance de Comprobación en dos variantes, «(SOL)» y «(USD)». El saldo USD de cada apunte se guarda con 6 decimales y sin redondeo por línea, para que la balanza en dólares cuadre en 0.00. Al actualizar, un script de migración recalcula el USD de los apuntes existentes (puede tardar en bases grandes: actualizar fuera de horario).
- **promin_bimoneda_flujo 19.0.1.0.1** (nuevo): Estado de Flujos de Efectivo en dos variantes «(SOL)» y «(USD)». En USD, la línea de diferencia se rotula «Diferencia por tipo de cambio» (efecto de convertir con el tipo de cambio de la factura y del pago). Instalar después de la bimoneda.
- **promin_estado_patrimonio 19.0.1.0.1** (nuevo): Estado de Cambios en el Patrimonio en soles y dólares (columnas del PCGE: capital, acciones de inversión, capital adicional, resultados no realizados, excedente de revaluación, reservas, resultados acumulados). Excluye los asientos generados por el cierre y apertura. Depende de la bimoneda y del cierre y apertura.
- **promin_asiento_cierre_contable 19.0.1.0.1** (nuevo, prototipo): genera, por compañía y año, el cierre de resultados, el cierre de balance y la apertura del ejercicio siguiente (detalle por tercero y moneda en cuentas por cobrar/pagar). Menú: Contabilidad > Asientos > Cierre y apertura contable. Pendiente de validación del contador de PROMIN: traslado del resultado a la cuenta 59, diario y numeración.
- **Limpieza de warnings (reportados por PROMIN en el build de Odoo.sh)**, sin cambios de lógica: `solse_pe_cpe` separa el cálculo del campo no almacenado `origin_doc_id` del de `origin_doc_code`/`origin_doc_number` (warnings de `compute_sudo` y `store` inconsistentes); se diferencian las etiquetas duplicadas de campos en `solse_pe_accountant` (`parent_move_type`), `solse_pe_purchase` y `solse_pe_sire_compra` (`tipo_afectacion_compra`); `promin_asiento_cierre_contable` usa `models.Constraint` en lugar de `_sql_constraints`. Queda pendiente el warning de `nombre_producto` (campo relacionado, almacenado y traducible en `solse_pe_edi`), que requiere migrar la columna y probar facturas.
- **nuage_pe_oc 19.0.1.1.2**: solo cambia el título de la pestaña en la compañía («Órdenes Compra»).
- **nuage_pe_factura_pdf 19.0.1.1.2**: título de la pestaña («Facturas») y dos ajustes al formato de factura pedidos por PROMIN: «Guía de Remisión - Remitente» imprime solo el número de la guía de remisión (vacío si no existe, ya no el número de entrega de almacén) y «Orden de Compra» imprime el campo «Referencia del cliente» de la factura (en blanco en notas de crédito y débito).
- **Acción:** actualizar el submódulo al commit indicado en el correo, y en este orden: actualizar `nuage_pe_oc` y `nuage_pe_factura_pdf`; actualizar `promin_bimoneda_pen_usd`; instalar `promin_asiento_cierre_contable`, `promin_bimoneda_flujo` y por último `promin_estado_patrimonio`. Requiere tipos de cambio PEN/USD cargados.

---

## 2026-10-28 — promin_bimoneda_pen_usd (nuevo, 19.0.1.1.1, prototipo)

- **Motivo:** desarrollo "Bimoneda (PEN/USD)": estados financieros valorizados en soles y dólares.
- **Acción:** módulo nuevo. Agrega el campo almacenado `nuage_balance_usd` en los apuntes (conversión con el tipo de cambio de la tabla de Odoo) y habilita las columnas PEN y USD en el Balance General (PE) y el Estado de Resultados (PE), en pantalla, PDF y XLSX. Al instalar, Odoo calcula el campo para todos los apuntes existentes: instalar fuera de horario. Requiere cotizaciones PEN/USD cargadas en `res.currency`. Alcance actual: solo conversión; pendientes la moneda de transacción original con diferencia de cambio, la valuación de Inventario, balanza de comprobación, estado de cambios en el patrimonio y flujo de efectivo.

---

## 2026-10-28 — solse_pe_* (mantenimiento: warnings del build)

- **Motivo:** el build del staging salía en naranja por warnings del log: falta de `author` en los manifests y el import obsoleto `odoo.osv`.
- **Acción:** se agrega `'author': 'Nuage Peru SAC'` en los 23 manifests de `solse_pe_*` y se elimina el import sin uso `from odoo.osv import expression` en `solse_pe_cpe/models/account_tax.py` y `solse_pe_edi/models/res_partner.py`. Sin cambios de lógica ni de versión: no requiere actualizar módulos. Quedan pendientes los warnings de `origin_doc_*` (compute_sudo/store) y `nombre_producto`, que requieren pruebas de notas de crédito/débito.

---

## 2026-10-28 — nuage_pe_retencion (nuevo, 19.0.1.1.3)

- **Motivo:** PROMIN, como agente de retención, retendrá el IGV al pagar a proveedores. Se toma como modelo el comprobante RT08-00002911 (factura en dólares).
- **Acción:** módulo nuevo. La retención se decide al registrar el pago (suma de facturas del mismo proveedor; umbral de S/ 700 en soles; tasa 3%) y reemplaza, por compañía, la retención que Solse calcula al validar la factura de compra. Soporta facturas en USD: tipo de cambio de la tabla de Odoo a la fecha de pago, retención registrada en soles. Genera el comprobante de retención con serie y correlativo propios (estado borrador/emitido/cancelado) y su PDF con el formato de PROMIN, más el reporte "Retenciones por proveedor". Instalar (depende de `solse_pe_edi` y `solse_pe_accountant`). Después, en Ajustes > Compañías > pestaña "Retenciones": activar "Retener IGV al pagar", tasa, umbral, serie y correlativo inicial (confirmar con PROMIN: RT08 desde 2912 u otra serie) y la cuenta de IGV retenido por pagar (confirmar con el contador). No envía el comprobante a SUNAT: la emisión electrónica por Nubefact/Bizlinks queda para una segunda etapa. Probado en promindemo con facturas en soles y en dólares.

---

## 2026-10-28 — nuage_pe_guia_pdf (corrección, 19.0.1.0.2)

- **Motivo:** Odoo.sh rechazó el módulo ("manifest has an invalid syntax"): el `__manifest__.py` se subió vacío en el commit anterior.
- **Acción:** manifest restaurado. Actualizar el submódulo y luego instalar `nuage_pe_guia_pdf`. `nuage_pe_oc` no cambia.

---

## 2026-10-27 — nuage_pe_oc (19.0.1.1.1) y nuage_pe_guia_pdf (nuevo, 19.0.1.0.2)

- **Motivo:** observaciones de PROMIN tras la demostración. (1) El "Tipo de OC" pasa a 7 tipos con numeración propia: PMA Activo, PMC Consumibles, PMI Importación, PML Local, PMS Stock, PMT Tableros, SRV Servicios. (2) El PDF se separa en dos formatos independientes del tipo: "Orden de Compra Local (PROMIN)" y "Orden de Compra Importación (PROMIN)". (3) Columna, filtros y agrupación por Tipo de OC en la lista y búsqueda. (4) Nuevo módulo con el formato PDF de la guía de remisión remitente (transporte privado y público).
- **Acción:** `nuage_pe_oc` incluye migración: las OC con tipo "local" pasan a PMS y las de "importación" a PMI, conservando secuencias y contadores. Las secuencias nuevas (PMA, PMC, PML, PMT, SRV) empiezan en 1: ajustar el número inicial con PROMIN en Ajustes > Técnico > Secuencias. Para `nuage_pe_oc` usar **Actualizar** y para `nuage_pe_guia_pdf` **Instalar** (depende de `solse_pe_cpe_guias`). Probado en promindemo.

---

## 2026-10-23 — nuage_pe_oc y nuage_pe_factura_pdf (nuevos, 19.0.1.0.0 y 19.0.1.1.0)

- **Motivo:** formatos PDF de PROMIN enviados por Alicia Quispe: orden de compra local (PMS) e importación (PMI), factura electrónica y notas de crédito/débito.
- **Acción:** módulos nuevos en rama `feature/oc-factura-pdf`, probados en promindemo (factura y notas confirmadas; OC revisadas contra los PDF originales). Instalar primero en *develop*. `nuage_pe_oc` agrega el campo "Tipo de OC" y las secuencias PMS/PMI (ajustar el número inicial con PROMIN); ambos módulos añaden una pestaña en la compañía con los textos fijos editables. Dependen de `purchase` y de `solse_pe_cpe_pdf_ee`.

---

## 2026-11-04 — nuage_zk_attendance (19.0.1.1.0)

- **Motivo:** PROMIN necesita datos de prueba: los relojes guardan marcaciones en su memoria y se pidió poder traerlas por rango de fechas, además del tiempo real.
- **Acción:** botón "Traer historial" en el reloj (pedido por red con `DATA QUERY ATTLOG` o importación de `attlog.dat`), comandos al reloj (`getrequest`/`devicecmd`), botón "Procesar pendientes", procesamiento por tandas. 20 pruebas automáticas pasan. Pendiente: validar el comando con el SenseFace y el MB20 reales.

---

## 2026-10-22 — nuage_zk_attendance

- **Motivo:** probado en promindemo (handshake, entrada/salida, duplicado). El formulario mostraba puerto 80 y sin HTTPS porque `web.base.url` queda en http detrás del proxy.
- **Acción:** la pestaña "Configurar el reloj" ahora indica HTTPS/443 para cualquier servidor no local.

---

## 2026-10-21 — nuage_zk_attendance (nuevo, 19.0.1.0.0)

- **Motivo:** integrar los 2 relojes ZKTeco de PROMIN (MB20-VL/ID y SenseFace
  M2F-LR, ADMS) con Asistencias de Odoo 19 en Odoo.sh.
- **Acción:** módulo nuevo en rama `feature/zk-attendance` (no está en `main`).
  Instalar primero en el entorno *develop*; ver `nuage_zk_attendance/README.md`.
  Antes de apuntar los relojes a Odoo, confirmar con PROMIN quién administra el
  servidor actual (18.209.x.x:8538).
