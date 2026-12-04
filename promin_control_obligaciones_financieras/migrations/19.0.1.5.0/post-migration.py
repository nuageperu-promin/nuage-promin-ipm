# -*- coding: utf-8 -*-
def migrate(cr, version):
    """Los asientos de obligaciones se creaban sin fecha de comprobante (invoice_date) y el campo
    «Tipo Cambio ($)» de la cabecera, que se calcula con esa fecha, mostraba 1.000. Se completa con la
    fecha contable en los asientos ya creados. No cambia ningún importe ni apunte contable."""
    cr.execute("""
        UPDATE account_move
           SET invoice_date = date
         WHERE promin_obligacion_id IS NOT NULL
           AND invoice_date IS NULL
    """)
