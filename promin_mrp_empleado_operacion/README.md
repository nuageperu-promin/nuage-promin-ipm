# promin_mrp_empleado_operacion

Regla de Manufactura (PROMIN): **un trabajador solo puede estar en una orden de fabricación a la vez**. Al pulsar «Inicio»
en una operación, si el empleado que inicia o un empleado asignado ya está ejecutando **cualquier** operación de otra
orden de fabricación, se muestra una alerta y no se inicia. Ejecutando = línea de tiempo abierta en una operación en
progreso; al pausar o terminar la operación el empleado queda libre. Dentro de la misma orden puede pasar de una
operación a otra.

Se valida en `button_start` (pantalla de la orden y Shop Floor). No valida el ingreso de empleados a una operación
ya iniciada desde Shop Floor.

1.0.1: corrige el error «unsupported operand type(s) for |: 'int' and 'hr.employee'» al iniciar una operación desde Shop Floor (el operario de la sesión llega como id, no como empleado).

1.1.0: la regla deja de limitarse a operaciones con el mismo nombre: aplica a cualquier operación de otra orden de fabricación.
