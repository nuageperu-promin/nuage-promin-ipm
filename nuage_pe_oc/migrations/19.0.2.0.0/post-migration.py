# -*- coding: utf-8 -*-
def migrate(cr, version):
    """Vincula cada OC con su tipo según el texto antiguo (pma → PMA, etc.)."""
    cr.execute("""SELECT 1 FROM information_schema.columns
                   WHERE table_name='purchase_order' AND column_name='nuage_tipo_oc_legacy'""")
    if not cr.fetchone():
        return
    cr.execute("""UPDATE purchase_order po
                     SET nuage_tipo_oc = t.id
                    FROM nuage_oc_tipo t
                   WHERE lower(t.codigo) = po.nuage_tipo_oc_legacy""")
    cr.execute("""UPDATE purchase_order po
                     SET nuage_tipo_oc = (SELECT id FROM nuage_oc_tipo WHERE codigo = 'PML' LIMIT 1)
                   WHERE po.nuage_tipo_oc IS NULL AND po.nuage_tipo_oc_legacy IS NOT NULL""")
    cr.execute("ALTER TABLE purchase_order DROP COLUMN nuage_tipo_oc_legacy")
