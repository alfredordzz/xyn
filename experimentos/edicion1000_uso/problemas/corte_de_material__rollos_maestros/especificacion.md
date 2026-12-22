# Cuántos rollos maestros hacen falta para cortar un pedido

Una cortadora saca rollos angostos de rollos maestros, todos del mismo ancho. Hay que saber el menor número de maestros que surte el pedido y si alcanzan los que hay.

## Reglas
1. De un maestro salen los rollos angostos que quepan a lo ancho, en cualquier combinación. La suma de anchos no pasa del ancho del maestro. No se pierde material en el corte.
2. Se debe surtir por lo menos lo pedido de cada ancho. No se pueden juntar pedazos.
3. `desperdicio` = 1 − (ancho total pedido / (maestros usados × ancho del maestro)), como fracción. Los rollos cortados de más cuentan como desperdicio.
4. Si algún ancho con pedido mayor que 0 es mayor que el maestro, `factible` es falso, `maestros` y `desperdicio` son null y `alcanza` es falso.
5. `alcanza`: verdadero si `maestros` no pasa de `disponibles`.
6. Si no se pide nada: 0 maestros, desperdicio 0.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `ancho_maestro` (entero > 0, mm), `disponibles` (entero ≥ 0, rollos), `pedido` (lista de `{"ancho": entero > 0 (mm), "rollos": entero ≥ 0}`, anchos distintos).

Salida: `factible` (booleano), `maestros` (entero o null, rollos), `desperdicio` (número o null, fracción), `alcanza` (booleano).
