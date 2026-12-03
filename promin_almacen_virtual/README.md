# promin_almacen_virtual 19.0.1.0.0

Almacenes virtuales de PROMIN (aduanero, Miami, tránsito): no mueven Kardex, pero Comercial ve su stock con un plazo estimado para disponer.

- Ficha del almacén: check **Almacén virtual** y **Días estimados para disponer**.
- Al instalar: ADUA = 3 días, MIAM = 12, TRANS = 45 (si existen esos códigos).
- **Stock por almacén** (Ventas → Reportes e Inventario → Reportes): cantidad y disponible por producto y almacén, columna Disponibilidad (Inmediato / N días), filtros virtuales/físicos.
- `promin_kardex` 1.1.0+: el Kardex de «todos los almacenes» excluye los virtuales.
- **No cambia la valorización contable.** Que no valoricen se resuelve con el tipo de ubicación (ver conversación con PROMIN).
