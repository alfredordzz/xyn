# Plan de lotes de costo mínimo en varios periodos

Una línea fabrica un artículo con demanda conocida y distinta en cada periodo. Hay que saber cuánto cuesta, como mínimo, cumplir toda la demanda a tiempo.

## Reglas
1. En cada periodo se puede fabricar cualquier cantidad entera, de 0 a `capacidad` (sin límite si es null). Lo fabricado sirve para la demanda del mismo periodo o de los siguientes.
2. Toda la demanda se entrega en su periodo: no hay atrasos.
3. Fabricar en un periodo, sea cuanto sea, cuesta `costo_preparar` de ese periodo. No fabricar no cuesta.
4. Cada pieza que queda al cierre de un periodo cuesta `costo_mantener`.
5. Se empieza con `inventario_inicial`. Lo que sobre al final del horizonte se permite y paga su cierre.
6. Si por la capacidad no se puede cumplir, no hay plan: `factible` es falso, `costo_minimo` es null y `primer_periodo_sin_cubrir` es el primer periodo cuya demanda acumulada supera el inventario inicial más la capacidad acumulada. Si se puede, ese campo es null.

Puede haber varios planes con el mismo costo; por eso se pide solo el costo.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `inventario_inicial` (entero ≥ 0, piezas), `demanda` (lista no vacía de enteros ≥ 0, piezas por periodo), `costo_preparar` (lista de números ≥ 0, pesos, uno por periodo), `costo_mantener` (número ≥ 0, pesos por pieza y periodo), `capacidad` (entero ≥ 0 o null, piezas por periodo).

Salida: `factible` (booleano), `costo_minimo` (número o null, pesos), `primer_periodo_sin_cubrir` (entero desde 1, o null).
