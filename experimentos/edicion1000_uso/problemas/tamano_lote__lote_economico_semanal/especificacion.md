# Pedir con lote económico cuando la demanda es dispareja

Un comprador usa el lote económico para un artículo cuya demanda cambia cada semana. Se quiere el plan de llegadas y lo que cuesta.

## Reglas
1. Lote Q = raíz de (2 × costo por pedido × demanda promedio semanal / costo de mantener). La demanda promedio es la suma de `demanda` entre el número de semanas; no se descuenta el inventario inicial. Q se redondea al entero más cercano; una mitad exacta sube.
2. Se recorren las semanas. Si el inventario de apertura cubre la demanda, no llega nada. Si no, llega ese mismo inicio de semana el mayor entre Q y lo que falta. Ningún pedido se parte ni se repite en la semana.
3. Cierre = apertura + llegada − demanda.
4. Costo de pedidos = número de llegadas × costo por pedido. Costo de mantener = suma de los cierres × costo de mantener. El inventario inicial también paga mientras esté.
5. Si `costo_mantener` es 0, el lote no existe (`lote` es null) y en la primera semana en que falte se trae todo lo que falta de ahí al final del horizonte.
6. Si la demanda total es 0, el lote es 0.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `inventario_inicial` (entero ≥ 0, piezas), `demanda` (lista no vacía de enteros ≥ 0, piezas por semana), `costo_pedido` (número ≥ 0, pesos por pedido), `costo_mantener` (número ≥ 0, pesos por pieza y semana).

Salida: `lote` (entero o null, piezas), `llegadas` (lista de enteros, piezas por semana), `inventario_cierre` (lista de enteros, piezas), `costo_pedidos`, `costo_mantener`, `costo_total` (números, pesos, sin redondear).
