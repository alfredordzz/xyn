# Mover producto por una red de almacenes al menor costo

Hay puntos que tienen producto, puntos que lo piden y puntos de paso, unidos por tramos con capacidad y costo. Se quiere entregar lo pedido con el menor costo de transporte.

## Reglas
1. Cada nodo tiene un saldo: positivo es lo que puede enviar, negativo lo que pide, 0 es de paso. Por cualquier nodo puede pasar producto de otros.
2. Cada tramo va en un solo sentido, mueve de 0 a `capacidad` unidades enteras y cuesta `costo` por unidad. Puede haber varios tramos entre los mismos nodos.
3. Lo que entra a un nodo más lo que él envía es igual a lo que sale más lo que él consume. No se tiene que enviar todo lo disponible: lo que sobra se queda en su origen sin costo.
4. Primero se entrega la **mayor cantidad posible** del total pedido. Entre las formas de lograrlo se escoge la más barata.
5. `alcanza` es verdadero si se entrega todo lo pedido.

Puede haber varios planes con el mismo costo; solo se pide el costo.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `nodos` (lista de enteros, unidades; el nodo i es la posición i desde 0), `tramos` (lista de `{"de": entero, "a": entero, "capacidad": entero ≥ 0 (unidades), "costo": entero ≥ 0 (pesos por unidad)}`).

Salida: `entregado` (entero, unidades), `faltante` (entero, unidades pedidas que no llegan), `costo` (entero, pesos), `alcanza` (booleano).
