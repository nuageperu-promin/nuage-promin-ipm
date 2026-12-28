# promin_mrp_empleado_operacion

Requerimiento ID 16 de Manufactura (PROMIN). Al pulsar «Inicio» en una operación, si el empleado que inicia o un
empleado asignado ya está ejecutando la misma operación (mismo nombre) en otra orden de fabricación, se muestra una
alerta y no se inicia. Ejecutando = línea de tiempo abierta en una operación en progreso.

Se valida en `button_start` (pantalla de la orden y Shop Floor). No valida el ingreso de empleados a una operación
ya iniciada desde Shop Floor.

1.0.1: corrige el error «unsupported operand type(s) for |: 'int' and 'hr.employee'» al iniciar una operación desde Shop Floor (el operario de la sesión llega como id, no como empleado).
