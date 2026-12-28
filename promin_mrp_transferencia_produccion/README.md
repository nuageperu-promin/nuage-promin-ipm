# promin_mrp_transferencia_produccion

Odoo 19. Depende de `mrp`. Solicitado por PROMIN: que los componentes de una orden de fabricación pasen primero del
Stock del almacén PROMIN a las Existencias de PRODUC (PROD/Existencias), para que Abastecimiento indique qué componentes
puede atender.

## Configuración
Inventario → Configuración → Almacenes → almacén de fabricación (PROMIN): marcar **Transferir componentes a producción**
e indicar las **Existencias de producción** (ej. PROD/Existencias).

## Funcionamiento
Al **confirmar** una orden de fabricación de ese almacén:
- Se crea una **transferencia interna** `Stock del almacén → Existencias de producción` con los componentes
  (se ve en Misceláneo → «Transferencia de componentes» de la orden).
- La orden toma los componentes de las Existencias de producción; quedan «en espera de otra operación» y se reservan
  cuando Abastecimiento valida la transferencia. Abastecimiento valida lo que puede atender (el resto queda pendiente).
- Si la orden se **cancela**, se cancela la transferencia que aún no se validó.

## Alcance y límites
- Transfiere los componentes que son bienes; no recalcula la transferencia si se agregan o cambian componentes después de confirmar.
- Los sobrantes quedan en las Existencias de producción.
- Solo órdenes confirmadas después de activar la opción; las anteriores no se modifican.

## Disponibilidad: solo Abastecimiento (1.1.0)
- En las órdenes con transferencia de componentes, los botones **Comprobar disponibilidad** y **Anular reserva** solo los ve el grupo
  **«Abastecimiento: gestiona disponibilidad de componentes»**. Producción (los demás usuarios) no los ve.
- Los administradores del sistema pertenecen al grupo automáticamente. Para el resto, se asigna el grupo al usuario
  (Ajustes → Usuarios → pestaña de permisos del usuario).
- La restricción es de interfaz: oculta los botones; no impide acciones internas del sistema.
- Botón **Transferencia** en la orden, que abre la transferencia interna de los componentes (donde Abastecimiento valida).
