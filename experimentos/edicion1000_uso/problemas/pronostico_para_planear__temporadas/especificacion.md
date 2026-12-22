# Repartir la venta del año entre temporadas

Ventas da un total para el año próximo. Producción necesita saber cuánto toca en cada temporada, según la historia, y en cuáles no alcanza la capacidad.

## Reglas
1. `historia` tiene un renglón por año y una columna por temporada. null es un dato que falta y no cuenta como 0.
2. Promedio de la temporada = promedio de los años que sí tienen dato. Promedio general = promedio simple de los promedios de temporada.
3. Índice = promedio de la temporada / promedio general.
4. Pronóstico de la temporada = (total del año / número de temporadas) × índice. No se redondea.
5. Falta de capacidad = lo que el pronóstico pasa de la capacidad de esa temporada; 0 si no la pasa o si la capacidad es null (sin límite).
6. Si alguna temporada no tiene ningún dato, o el promedio general es 0, no se puede repartir: `valido` es falso y las listas son null.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `historia` (lista de al menos un año; cada año es una lista de números ≥ 0 o null, piezas), `total_anual` (número ≥ 0, piezas), `capacidad` (lista de números ≥ 0 o null, piezas por temporada).

Salida: `valido` (booleano), `indices` (lista de números o null), `pronostico` (lista de números, piezas, o null), `falta_capacidad` (lista de números, piezas, o null).
