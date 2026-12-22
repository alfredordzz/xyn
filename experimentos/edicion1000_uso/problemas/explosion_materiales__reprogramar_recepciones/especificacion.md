# Reacomodar las órdenes abiertas antes de pedir más

Un artículo tiene órdenes de compra abiertas con fecha. La planta quiere mover esas fechas para que cada orden llegue justo cuando hace falta, y saber cuánto falta por pedir cuando ya se usaron todas.

## Reglas
1. Se recorren las semanas en orden. Se abre con el inventario del cierre anterior (en la semana 1, `inventario_inicial`).
2. Si el inventario no cubre el requerimiento de la semana, se traen a esa semana órdenes abiertas completas, una por una, hasta cubrirlo o hasta que se acaben. El orden es el de su semana original; si empatan, el de la lista. No se parten órdenes y no hay límite para adelantarlas.
3. Si ya no quedan órdenes y todavía falta, lo que falta es el requerimiento neto de la semana y el cierre es 0. Lo que falta no se arrastra: se supone que se pedirá aparte.
4. Si el inventario cubre la semana, no se trae ninguna orden, aunque su fecha original sea esa.
5. Una orden que nunca hizo falta en el horizonte se propone cancelar.
6. Una semana con requerimiento 0 nunca trae órdenes.

Acción de cada orden: `"adelantar"` si la semana nueva es menor que la original, `"aplazar"` si es mayor, `"dejar"` si es la misma, `"cancelar"` si no se usó.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada:
- `inventario_inicial` (entero ≥ 0, piezas)
- `requerimientos` (lista de enteros ≥ 0, piezas por semana)
- `ordenes` (lista de `{"semana": entero desde 1, "cantidad": entero > 0, piezas}`); la semana original puede caer fuera del horizonte

Salida:
- `recepciones_ajustadas`, `inventario_cierre`, `netos` (listas de enteros, piezas por semana)
- `acciones` (lista, en el mismo orden que `ordenes`, de `{"accion": texto, "semana_nueva": entero o null}`; null si se cancela)
