# Qué pedidos aceptar cuando las horas no alcanzan

Hay más pedidos que horas. Cada pedido se acepta completo o se rechaza, deja un margen y ocupa horas. Algunos ya están comprometidos y se tienen que hacer. Se quiere el mayor margen posible.

## Reglas
1. La suma de horas de los aceptados no puede pasar de `horas_disponibles`.
2. Los pedidos con `obligatorio` verdadero se aceptan siempre, aunque su margen sea negativo.
3. `margen_maximo` es la mayor suma de márgenes posible. Se permite no aceptar ninguno de los no obligatorios.
4. `horas_usadas`: puede haber varias selecciones con el mismo margen; se informa la menor cantidad de horas entre ellas.
5. Si los obligatorios solos no caben, `factible` es falso y lo demás es null.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `horas_disponibles` (entero ≥ 0, horas), `pedidos` (lista de `{"margen": entero (pesos, puede ser negativo), "horas": entero ≥ 0, "obligatorio": booleano}`).

Salida: `factible` (booleano), `margen_maximo` (entero o null, pesos), `horas_usadas` (entero o null, horas).
