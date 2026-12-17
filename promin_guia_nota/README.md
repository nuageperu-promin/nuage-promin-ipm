# promin_guia_nota

Pedido de PROMIN: la observación escrita en la pestaña **Nota** del traslado (por ejemplo, un reporte de ingreso) no salía en el PDF.

La plantilla de guía de `solse_pe_cpe_guias` solo imprimía la nota si la guía era electrónica y ya tenía número. Este módulo imprime la nota siempre que exista, en un recuadro **OBSERVACIONES** antes de la firma. En guías electrónicas la nota pasa de junto al QR a ese recuadro.
