# Mínimo y tope para una refacción con revisión periódica

Cada periodo el almacén revisa el inventario de una refacción. Si está en el mínimo `s` o por debajo, pide lo necesario para subirlo al tope `S`; si no, no pide. Hay que encontrar el par (s, S) con menor costo promedio por periodo, a la larga.

## Reglas
1. Orden de cada periodo: se revisa y se pide, el pedido llega de inmediato, ocurre la demanda y se cobra el cierre.
2. La demanda de cada periodo es independiente y sigue una distribución Poisson con media `demanda_media`.
3. Lo que no se surte queda pendiente y se entrega después; el inventario puede ser negativo.
4. Costos por periodo: `costo_pedido` si se pidió, `costo_sobrante` por pieza en existencia al cierre, `costo_faltante` por pieza pendiente al cierre.
5. s y S son enteros con s < S. s puede ser negativo.
6. Si varios pares empatan (diferencia de 0.00000001 o menos), se toma el de menor s y, entre esos, el de menor S.

La media está entre 0.5 y 20, los costos de sobrante y faltante son mayores que cero y el costo de pedido es mayor o igual a cero.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `demanda_media` (número, piezas por periodo), `costo_sobrante`, `costo_faltante` (números, pesos por pieza y periodo), `costo_pedido` (número, pesos por pedido).

Salida: `minimo` (entero s, piezas), `tope` (entero S, piezas), `costo_promedio` (número, pesos por periodo).
