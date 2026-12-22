# Cuánto tener de un producto que solo se vende una vez

Un producto se compra para un solo periodo: lo que sobra se tira y lo que falta se pierde. Hay que decidir hasta qué nivel llenar.

## Reglas
1. Costo esperado con nivel y: `costo_sobrante` × (piezas que sobran en promedio) + `costo_faltante` × (piezas que faltan en promedio).
2. Los niveles son enteros ≥ 0. `nivel_ideal` es el menor nivel cuya probabilidad de cubrir toda la demanda es mayor o igual a faltante / (faltante + sobrante). Las comparaciones aceptan un error de 0.000000001 a favor.
3. Ya hay `existencia` piezas que no se pueden devolver. Se compra lo que falte para llegar al ideal; si la existencia ya lo iguala o lo pasa, no se compra.
4. El costo esperado y la probabilidad de cubrir se calculan con el nivel que de verdad queda (existencia + compra). La compra misma no se cobra aparte.
5. La demanda viene de una de dos formas: Poisson con cierta media, o una tabla de valores enteros con sus probabilidades (suman 1, valores distintos, en cualquier orden).

`costo_sobrante` es mayor que cero y `costo_faltante` mayor o igual a cero.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada:
- `demanda`: `{"tipo": "poisson", "media": número > 0 (piezas)}` o `{"tipo": "tabla", "valores": [enteros ≥ 0, piezas], "probabilidades": [números]}`
- `costo_sobrante`, `costo_faltante` (números, pesos por pieza), `existencia` (entero ≥ 0, piezas)

Salida: `nivel_ideal` (entero, piezas), `compra` (entero, piezas), `costo_esperado` (número, pesos), `probabilidad_de_cubrir` (número de 0 a 1).
