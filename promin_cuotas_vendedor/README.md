# PROMIN - Cuotas y avance de venta por vendedor

Solicitud de Ventas (Excel «Reporte de ventas vendedor vs cuota»).

## Cuotas por vendedor
Menú **Ventas → Configuración → Cuotas por vendedor**. Una fila por año y vendedor, en US$: la cuota por mes es la anual entre 12.

## Avance de venta por vendedor
Menú **Ventas → Reportes → Avance de venta por vendedor**. Se elige el año, la fecha de corte y la base de venta.

| Columna | Cálculo |
|---|---|
| Cuota anual | La registrada en la tabla de cuotas |
| Cuota por mes | Cuota anual ÷ 12 |
| Cuota a la fecha | Cuota por mes × meses transcurridos (el mes de corte cuenta completo) |
| Venta acumulada | Pedidos confirmados (o facturado de los pedidos) en US$ desde el 1 de enero hasta el corte |
| % avance (cuota anual) | Venta acumulada ÷ cuota anual |
| % avance (cuota a la fecha) | Venta acumulada ÷ cuota a la fecha |
| Diferencia | Venta acumulada − cuota a la fecha |
| Ene … Dic | Venta de cada mes |

La última fila es el TOTAL. Los vendedores con ventas pero sin cuota salen con cuota 0.
Las ventas salen de los pedidos de **Tableros Gerenciales** (US$ al tipo de cambio de la fecha del pedido) y
excluyen las empresas relacionadas, salvo que se desmarque la opción.
