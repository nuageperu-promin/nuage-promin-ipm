# promin_guia_exportacion — Guía de Exportación (PROMIN)

Odoo 19. Depende de `stock`, `sale_stock`, `solse_pe_cpe_guias` y `nuage_pe_guia_pdf`.

## Qué hace
1. **Formato «Guía de Exportación (PROMIN)»** (Imprimir en la transferencia): QR y razón social, hora de emisión, motivo
   y descripción del motivo, destinatario con su tipo de documento (ej. DOC.IDENT.PAIS.RESIDENCIA-NO.D), tabla de bienes
   (bien normalizado, código de bien, código SUNAT, partida arancelaria, GTIN, descripción con la nota de la línea,
   unidad de medida, cantidad), peso bruto, DAM, contenedores y precintos, datos del traslado y observaciones.
2. **Motivo según incoterm.** Entregas a un cliente del exterior con incoterm en la venta: **EXW → Otros (13)**,
   **cualquier otro incoterm → Exportación (09)**. Se aplica al confirmar la entrega o al generar la guía, solo si el
   motivo sigue en el valor por defecto (Venta); lo que el usuario cambie a mano se respeta. Completa la
   «Descripción del motivo» si está vacía (ej. «VENTA INCOTERM EXW-LIMA»).
3. **DAM obligatoria.** Con motivo Exportación (09) no se puede emitir la guía sin un documento relacionado tipo
   DAM (50) o DS (52).
4. Casilla **«Bien normalizado»** en el producto (por defecto NO): la guía imprime SI o NO.

## Datos que usa
- Partida arancelaria: `HS Code` del producto. Código SUNAT: categoría UNSPSC. GTIN: código de barras.
- Destinatario: la empresa del contacto (la extranjera); punto de llegada: dirección del contacto de la entrega
  (en EXW, la de Lima).
- Hora de emisión: la de validación de la transferencia, en hora de Lima.
