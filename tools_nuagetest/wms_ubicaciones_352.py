# Prepara en NUAGETEST las ubicaciones 352 Zona 1 y Zona 2 para el WMS (zona, pasillo, módulo, nivel)
# y pone stock de prueba en 4 ubicaciones. SOLO NUAGETEST (no es producción). Guarda los cambios.
import re
def p(t): print('#> ' + str(t))
env = env(context=dict(env.context, allowed_company_ids=[6]))
try:
    wh = env['stock.warehouse'].search([('company_id', '=', 6), ('code', '=', 'IPM')], limit=1) \
        or env['stock.warehouse'].search([('company_id', '=', 6)], limit=1)
    p('Almacen: %s' % wh.name)
    Zone = env['nuage.wms.zone']
    zonas = {}
    for z in ('1', '2'):
        code = '352-Z%s' % z
        zona = Zone.search([('code', '=', code), ('warehouse_id', '=', wh.id)], limit=1)
        if not zona:
            zona = Zone.create({'name': '352 Zona %s' % z, 'code': code, 'warehouse_id': wh.id, 'zone_type': 'reserve'})
        zonas[z] = zona
    pat = re.compile(r'^352-Z(\d+)-(\d+)-([A-E])$')
    n = 0
    for loc in env['stock.location'].search([('barcode', '=like', '352-Z%'), ('company_id', '=', 6)]):
        m = pat.match(loc.barcode or '')
        if not m or m.group(1) not in zonas:
            continue
        loc.write({'wms_zone_id': zonas[m.group(1)].id, 'wms_slot_type': 'reserve',
                   'wms_aisle': 'Zona %s' % m.group(1), 'wms_bay': m.group(2),
                   'wms_level': ord(m.group(3)) - 64})
        n += 1
    p('Ubicaciones configuradas para el WMS: %s' % n)
    # stock de prueba (10 unidades) en las ubicaciones de las reglas importadas
    Q = env['stock.quant']
    for cod, barcode in (('LUE30', '352-Z1-39-C'), ('2626', '352-Z1-42-C'), ('4447', '352-Z1-52-D'), ('5555', '352-Z1-47-C')):
        prod = env['product.product'].search([('default_code', '=', cod), ('company_id', '=', 6)], limit=1)
        loc = env['stock.location'].search([('barcode', '=', barcode), ('company_id', '=', 6)], limit=1)
        if prod and loc:
            if not prod.is_storable:
                prod.is_storable = True
                p('Activado rastrear inventario en %s (solo prueba)' % cod)
            Q._update_available_quantity(prod, loc, 10)
            p('Stock de prueba: %s +10 en %s' % (cod, loc.complete_name))
        else:
            p('OMITIDO %s (producto o ubicacion no encontrados)' % cod)
    env.cr.commit()
    p('LISTO (guardado)')
except Exception:
    import traceback; p(traceback.format_exc())
    env.cr.rollback()
