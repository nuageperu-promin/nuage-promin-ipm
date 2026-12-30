#!/bin/bash
# Despliegue a NUAGETEST. Se invoca desde ~/nuage-promin-ipm (ya actualizado con git reset).
# Uso: bash tools_nuagetest/deploy.sh modulo1 [modulo2 ...]   (actualiza -u)
#      INSTALAR=1 bash tools_nuagetest/deploy.sh modulo        (instala -i)
REPO=$(cd "$(dirname "$0")/.." && pwd); ADDONS=/home/sergio/odoo-clients/nuagetest/addons
[ $# -ge 1 ] || { echo "Falta el modulo"; exit 1; }
echo "Codigo en NUAGETEST: $(cd $REPO && git log --oneline -1)"
for m in "$@"; do
  [ -f $REPO/$m/__manifest__.py ] || { echo "No existe el modulo $m"; exit 1; }
  rm -rf $ADDONS/$m && cp -a $REPO/$m $ADDONS/$m || { echo "No pude copiar $m (permisos de addons?)"; exit 1; }
done
MODS=$(echo "$@" | tr ' ' ','); FLAG=-u; [ -n "$INSTALAR" ] && FLAG=-i
docker exec -i odoo_nuagetest odoo -d nuagetest $FLAG $MODS --stop-after-init --no-http > /tmp/upd.log 2>&1
grep -E "ERROR|CRITICAL|Traceback|Error" /tmp/upd.log | head -30
if grep -qE "CRITICAL|Traceback" /tmp/upd.log; then echo "### CON ERRORES: no reinicio"; else docker restart odoo_nuagetest > /dev/null; echo "### OK: $MODS"; fi
