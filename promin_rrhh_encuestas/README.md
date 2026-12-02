# promin_rrhh_encuestas

Encuestas de RRHH de PROMIN sobre el módulo estándar **Encuestas** (`survey`): clima laboral y evaluación de desempeño.

## Clima laboral
- Encuesta pública (enlace compartible) **anónima**: datos demográficos (área, puesto, sexo, edad, estudios, antigüedad), 13 afirmaciones en escala 1-5 y un comentario opcional.
- Las opciones de **Área** salen de los departamentos de RRHH (Encuestas > acción «Sincronizar áreas con departamentos»).
- Resultados: **Evaluaciones PROMIN > Clima laboral > Resultados** (tabla dinámica y gráfico por pregunta, agrupables por área, puesto, sexo, edad, estudios y antigüedad).

## Evaluación de desempeño (jefe a subordinado)
- **Evaluaciones PROMIN > Desempeño > Generar evaluaciones**: crea una evaluación por empleado dirigida a su jefe (campo *Responsable* del empleado), rellena evaluado/jefe/área y envía el enlace por correo al jefe. No duplica evaluaciones ya generadas.
- **Jefe evaluador editable**: al generar, el campo opcional «Jefe evaluador» asigna a todos los empleados elegidos un jefe distinto de su Responsable actual (p. ej. el jefe anterior tras un cambio de área). En una evaluación pendiente se puede cambiar el jefe desde su ficha; se actualiza el correo de envío y el nombre precargado, y luego se reenvía el enlace con «Enviar enlace al jefe». Una evaluación ya completada no cambia de evaluador: se genera otra.
- Contenido: valores (4), competencias generales (10), competencias específicas (2, solo si el evaluado es jefe), fortaleza y área de mejora.
- Resultados: **Desempeño > Resultados** (promedios de valores, competencias y total por empleado y por área; filtros de pendientes/completadas).
- Desde la lista se puede reenviar el enlace al jefe (acción «Enviar enlace de evaluación al jefe»).

## Permisos
Grupo **Encuestas / Administrador** para ver el menú y generar evaluaciones.

## Notas
- Las encuestas se cargan una sola vez (no se pisan cambios al actualizar); para otro semestre/año, **duplicar** la encuesta de desempeño.
- Promedios: cada ítem calificado vale 1-5; el promedio total es el de todos los ítems calificados.
