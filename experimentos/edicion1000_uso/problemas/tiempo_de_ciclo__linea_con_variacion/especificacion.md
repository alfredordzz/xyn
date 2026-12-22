# Cuánto tarda una pieza en cruzar una línea con variación

Una línea tiene estaciones en serie, de una máquina cada una, con filas sin límite entre ellas. Las piezas entran a un ritmo fijo. Aunque la línea alcance, la variación hace filas. Se quiere el tiempo total que tarda una pieza y cuántas hay adentro.

## Reglas
1. Para cada estación: uso u = minutos por pieza / minutos entre entradas.
2. Espera en la fila = ((Ca² + Ce²) / 2) × (u / (1 − u)) × minutos por pieza. Ca es el coeficiente de variación de las llegadas a la estación y Ce el de su proceso (desviación entre media). Los datos dan Ca y Ce **sin** elevar al cuadrado.
3. Tiempo en la estación = espera + minutos por pieza.
4. La salida de una estación es la llegada a la siguiente, con Ca²(siguiente) = u² × Ce² + (1 − u²) × Ca².
5. Piezas en cada fila = espera / minutos entre entradas. Piezas en la línea = tiempo total / minutos entre entradas.
6. Si alguna estación tiene uso de 1 o más (con tolerancia de 0.000000001), la línea no es estable: `estable` es falso, `saturada` es el número de la primera de ellas (desde 1) y todos los demás resultados son null. Si es estable, `saturada` es null.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `minutos_entre_entradas` (número > 0), `variacion_entradas` (número ≥ 0, coeficiente de variación), `estaciones` (lista no vacía de `{"minutos": número > 0 (minutos por pieza), "variacion": número ≥ 0 (coeficiente de variación)}`).

Salida: `estable` (booleano), `saturada` (entero o null), `esperas` (lista de números, minutos, o null), `tiempo_total` (número, minutos, o null), `piezas_en_fila` (lista de números o null), `piezas_en_linea` (número o null).
