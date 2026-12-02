# -*- coding: utf-8 -*-
def migrate(cr, version):
    """1.1.0 -> 1.2.0: el tipo de bono pasa de lista fija a tabla; conserva el tipo de los bonos ya cargados."""
    cr.execute("""SELECT 1 FROM information_schema.columns
                  WHERE table_name = 'promin_rrhh_bono' AND column_name = 'tipo'""")
    if cr.fetchone():
        cr.execute("""UPDATE promin_rrhh_bono b SET tipo_id = t.id
                      FROM promin_rrhh_bono_tipo t WHERE t.code = b.tipo AND b.tipo_id IS NULL""")
