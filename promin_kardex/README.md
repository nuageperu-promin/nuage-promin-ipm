# promin_kardex 19.0.1.1.0

Inventario → Reportes → **Kardex por producto**.

1. Elegir producto, almacén (opcional) y rango de fechas.
2. **Ver Kardex**: lista con stock anterior, cada movimiento (N° guía = nota de ingreso/salida, fecha, tipo de movimiento, cliente/proveedor, referencia OC / pedido / factura, lote o carrete, ingresos, salidas, stock actual) y total. Exportable a Excel (seleccionar filas → ⚙ Acción → Exportar).
3. **Imprimir PDF**: formato similar al Kardex actual de PROMIN.

Criterios: solo ubicaciones internas del almacén elegido (o de toda la compañía); las transferencias internas entre ubicaciones del mismo alcance no se muestran. Los almacenes virtuales (aduanero, Miami, tránsito) se pueden consultar eligiéndolos; con `promin_almacen_virtual`, «todos los almacenes» los excluye.
Depende de `purchase_stock` y `sale_stock`.
