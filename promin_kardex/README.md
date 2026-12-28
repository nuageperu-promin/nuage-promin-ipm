# promin_kardex 19.0.1.3.0

**19.0.1.3.0:** cada línea muestra **Origen** y **Destino** (ubicación completa, ej. `IPM/Stock → PROD/Existencias`), también en el PDF. Con «todos los almacenes», los **traspasos entre almacenes** (ej. del stock de IPM a PROD/Existencias) ahora aparecen como «Transferencia entre almacenes», con la cantidad en Ingresos y en Salidas, de modo que el stock no varía; por eso los totales de Ingresos y Salidas incluyen esa cantidad en ambos lados. Al elegir un almacén concreto no cambia: se ve como salida del almacén de origen o ingreso al de destino.

**19.0.1.2.1:** se quitó la suma automática al pie de las columnas Ingresos y Salidas de la lista. Sumaba también la fila «TOTAL» y mostraba el doble (ej. 4.00 con movimientos que suman 2.00). El total correcto es la fila «TOTAL».

Inventario → Reportes → **Kardex por producto**.

1. Elegir producto, almacén (opcional) y rango de fechas.
2. **Ver Kardex**: lista con stock anterior, cada movimiento (N° documento = nota de ingreso/salida, fecha, tipo de movimiento, cliente/proveedor, referencia OC / pedido, **guía de remisión**, **factura**, lote o carrete, ingresos, salidas, stock actual) y total. Exportable a Excel (seleccionar filas → ⚙ Acción → Exportar).
3. **Imprimir PDF**: formato similar al Kardex actual de PROMIN.

Criterios: solo ubicaciones internas del almacén elegido (o de toda la compañía); las transferencias internas entre ubicaciones del mismo alcance no se muestran. Los almacenes virtuales (aduanero, Miami, tránsito) se pueden consultar eligiéndolos; con `promin_almacen_virtual`, «todos los almacenes» los excluye.
Depende de `purchase_stock` y `sale_stock`.

## Guía de remisión y factura (19.0.1.2.0)
- **Guía de remisión:** número de la guía electrónica (T001-…) del traslado, tomado de `solse_pe_cpe_guias`. Queda vacío si la guía aún no se emitió o si ese módulo no está instalado.
- **Factura:** facturas publicadas de la línea de venta (salidas) o de compra (ingresos) del movimiento, incluidas las notas de crédito. Si la línea tiene varias facturas por entregas parciales, salen todas.
- La columna **Referencia** conserva solo la OC / pedido de venta (antes incluía la factura). La columna «N° Guía / Documento» pasó a llamarse «N° Documento», porque es el número de la nota de ingreso/salida, no el de la guía de remisión.
- Aplica también al PDF.
