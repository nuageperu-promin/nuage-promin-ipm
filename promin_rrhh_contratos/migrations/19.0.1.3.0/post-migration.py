# -*- coding: utf-8 -*-
def migrate(cr, version):
    """1.2.0 -> 1.3.0: la modalidad pasa de texto libre a tabla. Cada texto distinto que ya estaba
    cargado se vuelve una modalidad (o se une a la que ya tiene ese nombre) y se asigna al contrato."""
    cr.execute("""SELECT 1 FROM information_schema.columns
                  WHERE table_name = 'promin_rrhh_contrato' AND column_name = 'modalidad'""")
    if not cr.fetchone():
        return
    cr.execute("""SELECT DISTINCT btrim(modalidad) FROM promin_rrhh_contrato
                  WHERE modalidad IS NOT NULL AND btrim(modalidad) <> '' AND modalidad_id IS NULL""")
    for (texto,) in cr.fetchall():
        cr.execute("""SELECT id FROM promin_rrhh_contrato_modalidad
                      WHERE lower(btrim(name)) = lower(%s) ORDER BY id LIMIT 1""", (texto,))
        fila = cr.fetchone()
        if fila:
            modalidad_id = fila[0]
        else:
            cr.execute("""INSERT INTO promin_rrhh_contrato_modalidad
                              (name, sequence, active, create_uid, write_uid, create_date, write_date)
                          VALUES (%s, 200, TRUE, 1, 1, now() at time zone 'utc', now() at time zone 'utc')
                          RETURNING id""", (texto,))
            modalidad_id = cr.fetchone()[0]
        cr.execute("""UPDATE promin_rrhh_contrato SET modalidad_id = %s
                      WHERE modalidad_id IS NULL AND lower(btrim(modalidad)) = lower(%s)""", (modalidad_id, texto))
