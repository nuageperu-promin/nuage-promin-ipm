# promin_rrhh_contratos — Historial de contratos

Odoo 19. Depende de `hr`, `mail` y `promin_portal_empleado`.

## Qué hace
- **Historial por empleado**: cada contrato o adenda es un registro (tipo, modalidad —una tabla administrable—, inicio, vencimiento, remuneración, bono, cargo, PDF firmado). Pestaña «Contratos» en la ficha del empleado, con el contrato vigente, su vencimiento y la remuneración vigente.
- **Alertas de vencimiento**: acción programada diaria; crea una actividad para el responsable cuando faltan N días (30 por defecto, por compañía). No avisa si el empleado ya tiene una renovación o adenda que vence después, ni si el contrato es de plazo indeterminado (vencimiento en blanco). Avisa una sola vez; se rearma si cambia la fecha de vencimiento.
- **Bonos** (maestro de personal): registro por empleado de bono de encargatura (con inicio y vencimiento), bono no remunerativo y bono no remunerativo por objetivos comerciales (por año). Los tipos de bono son una tabla administrable en Portal PROMIN → Configuración (Accesos al portal · Tipos de bono). La ficha del empleado muestra los vigentes. Las encargaturas avisan su vencimiento con los mismos parámetros que los contratos.
- **Portal**: botón «Publicar en el portal» crea el documento visible para el trabajador en Mis documentos (con registro de lectura).
- **Reportes**: lista con filtros (vigentes, vencen en 30/60 días, vencidos), menú «Contratos por vencer» y tabla dinámica de evolución de remuneraciones por empleado y año.

## Configuración
Ajustes de la compañía → pestaña **Contratos de personal**: días de aviso y responsable de alertas.

## Menú
RRHH → Portal PROMIN → **Contratos** (Historial de contratos · Contratos por vencer · Contratos y documentos) · Bonos · Configuración (Accesos al portal · Tipos de bono · Modalidades de contrato).
