# -*- coding: utf-8 -*-
def migrate(cr, version):
    """El plazo pasa a ser el dato que se ingresa (antes se calculaba desde el vencimiento) y el vencimiento
    pasa a calcularse. Se conserva el plazo actual de cada obligación; el número de cuotas se toma del
    cronograma que ya tiene y los cronogramas existentes se marcan como cargados, para que el sistema
    no los recalcule ni cambie sus importes."""
    cr.execute("ALTER TABLE promin_obligacion ADD COLUMN IF NOT EXISTS plazo_dias integer")
    cr.execute("""
        UPDATE promin_obligacion
           SET plazo_dias = GREATEST(fecha_vencimiento - fecha_desembolso, 1)
         WHERE plazo_dias IS NULL
    """)
    cr.execute("ALTER TABLE promin_obligacion ADD COLUMN IF NOT EXISTS nro_cuotas integer")
    cr.execute("""
        UPDATE promin_obligacion o
           SET nro_cuotas = GREATEST((SELECT count(*) FROM promin_obligacion_cuota c
                                       WHERE c.obligacion_id = o.id), 1)
         WHERE nro_cuotas IS NULL
    """)
    cr.execute("ALTER TABLE promin_obligacion ADD COLUMN IF NOT EXISTS cronograma_importado boolean")
    cr.execute("""
        UPDATE promin_obligacion o
           SET cronograma_importado = EXISTS (SELECT 1 FROM promin_obligacion_cuota c
                                               WHERE c.obligacion_id = o.id)
         WHERE cronograma_importado IS NULL
    """)
