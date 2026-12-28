# promin_cotizacion_plantilla_check

Odoo 19. Depende de `sale_management`. Solicitado por PROMIN: antes de pedir la plantilla de cotización, el sistema
pregunta con un check si la cotización usará plantilla.

- Check **Usa plantilla de cotización** (desmarcado por defecto) justo encima de «Plantilla de cotización».
- El campo **Plantilla de cotización** solo se muestra si el check está marcado; si no, no se solicita.
- Al desmarcar el check se quita la plantilla (y la plantilla por defecto de la compañía solo se aplica si está marcado).
- Las cotizaciones existentes que ya tenían plantilla quedan marcadas al instalar.
- Las líneas ya cargadas por una plantilla no se borran al desmarcar el check.
