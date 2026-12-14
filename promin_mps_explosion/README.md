# promin_mps_explosion

Explosión de Materiales del Programa maestro de producción (MPS). Pide mes y año, toma de cada producto del MPS la
cantidad de la fila «Reabastecimiento» de ese mes, la explota con la lista de materiales elegida en el MPS y resume por
material: cantidad necesaria, existencia actual (en el almacén del MPS) y cantidad a reabastecer
(necesidad − existencia, sin bajar de cero). Un solo nivel de lista; los kits se abren hasta sus componentes.

Menú: Manufactura → Planeación → Explosión de Materiales (lo crea el hook de instalación).
Acción para el botón del MPS: `promin_mps_explosion.action_promin_mps_explosion_wizard`.
