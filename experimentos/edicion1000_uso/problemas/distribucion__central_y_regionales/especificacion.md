# Reabasto de almacenes regionales desde un almacén central

Varios almacenes regionales piden a uno central y el central pide a la planta. Hay que programar los envíos de cada regional, sumar lo que le piden al central y programar los pedidos de éste a la planta.

## Reglas
1. Todo almacén sigue la misma cuenta, semana por semana: si inventario − demanda de la semana queda por debajo de su inventario de seguridad, recibe esa semana el menor número de lotes completos que lo regresa a la seguridad o más. Cierre = inventario + recibido − demanda.
2. Lo que se recibe en la semana t se pide en la semana t − `plazo`.
3. La demanda del central en cada semana es la suma de lo que los regionales **piden** en esa semana, no de lo que reciben. No tiene otra demanda.
4. Si t − `plazo` es menor que 1, el pedido ya debía estar hecho. Se cuenta como pedido en la semana 1 (y así pasa a la demanda del central), se suma en `vencido` de ese almacén y el plan no es factible. La cuenta del inventario sigue como si llegara en t.
5. No se programan pedidos para semanas posteriores al horizonte.
6. `factible` es verdadero si ningún almacén tiene pedidos vencidos.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada:
- `central`: `{"inventario": entero ≥ 0, "lote": entero ≥ 1, "seguridad": entero ≥ 0 (piezas), "plazo": entero ≥ 0 (semanas)}`
- `regionales`: lista no vacía de `{"nombre": texto, "inventario", "lote", "seguridad", "plazo" (igual que el central), "demanda": lista de enteros ≥ 0 (piezas por semana)}`; todas las demandas tienen el mismo largo

Salida:
- `regionales`: lista, en el mismo orden, de `{"nombre": texto, "pedidos": lista de enteros (piezas, en la semana en que se pide), "cierre": lista de enteros (piezas), "vencido": entero (piezas)}`
- `central`: `{"demanda", "pedidos", "cierre": listas de enteros (piezas por semana), "vencido": entero (piezas)}`
- `factible`: booleano
