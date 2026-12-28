# -*- coding: utf-8 -*-
def post_init_hook(env):
    """Las cotizaciones que ya tenían plantilla quedan marcadas como «usa plantilla»."""
    env.cr.execute("UPDATE sale_order SET promin_usa_plantilla = TRUE WHERE sale_order_template_id IS NOT NULL")
