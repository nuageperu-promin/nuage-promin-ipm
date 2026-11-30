# -*- coding: utf-8 -*-
def migrate(cr, version):
    """Aviso de cuotas: el valor por defecto pasa de 7 a 4 días (solicitud de PROMIN).
    Solo se toca a las compañías que seguían con el valor original."""
    cr.execute("UPDATE res_company SET promin_obl_dias_alerta = 4 WHERE promin_obl_dias_alerta = 7")
