from . import models


def post_init_hook(env):
    """Marca como virtuales los almacenes de PROMIN que no mueven Kardex."""
    plazos = {'ADUA': 3, 'MIAM': 12, 'TRANS': 45}
    for code, dias in plazos.items():
        env['stock.warehouse'].search([('code', '=', code)]).write({
            'promin_virtual': True, 'promin_dias_disponibilidad': dias})
