# Repartir las horas de la semana para que todo se agote al mismo tiempo

Una celda fabrica varios artículos para inventario y la semana próxima tiene un número fijo de horas. Se reparten para que, al cierre de la semana, el inventario de todos alcance para el mismo tiempo de venta.

## Reglas
1. Horas de un artículo = piezas × horas por pieza. Con los artículos que participan: T = (horas disponibles + inventario en horas − pronóstico en horas) / pronóstico en horas. T es el tiempo de agotamiento, en semanas de venta después de cerrar la semana.
2. Plan del artículo = pronóstico × (1 + T) − inventario, en piezas y con decimales.
3. Si algún plan sale menor que cero (más allá de −0.000000001), ese artículo ya tiene de sobra. Se sacan **todos** los que salieron negativos, se vuelve a calcular T con los que quedan y se repite hasta que ninguno salga negativo. Un artículo que salió no regresa y su plan es 0.
4. Al final, `plan_piezas` es el plan redondeado al entero más cercano (una mitad exacta sube) y `plan_horas` es el plan **sin redondear** × horas por pieza.
5. `alcanza` es verdadero si T es mayor o igual a 0: lo que hay más lo que se hará cubre el pronóstico de la semana.
6. Si el pronóstico de los que participan suma 0 horas, no hay reparto: `tiempo_agotamiento` es null, todos los planes son 0, `excluidos` queda vacía y `alcanza` es verdadero.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `horas_disponibles` (número ≥ 0, horas), `articulos` (lista de `{"nombre": texto, "horas_por_pieza": número > 0, "inventario": entero ≥ 0 (piezas), "pronostico": entero ≥ 0 (piezas por semana)}`).

Salida: `tiempo_agotamiento` (número o null, semanas), `plan_piezas` (lista de enteros, piezas), `plan_horas` (lista de números, horas), ambas en el orden de entrada; `excluidos` (lista de nombres, en el orden de entrada), `alcanza` (booleano).
