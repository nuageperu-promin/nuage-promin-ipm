# -*- coding: utf-8 -*-
def migrate(cr, version):
    """El tipo de OC pasa de lista fija (texto) a tabla (Many2one): se guarda el texto antiguo aparte."""
    cr.execute("""SELECT data_type FROM information_schema.columns
                   WHERE table_name='purchase_order' AND column_name='nuage_tipo_oc'""")
    fila = cr.fetchone()
    if fila and fila[0] in ('character varying', 'text'):
        cr.execute("ALTER TABLE purchase_order RENAME COLUMN nuage_tipo_oc TO nuage_tipo_oc_legacy")
