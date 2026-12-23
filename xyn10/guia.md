# Xyn 10, guía completa

Un programa es una lista de definiciones que termina en `da`. Las llaves de la entrada ya son nombres: se usan directo. Las expresiones son las de Python (listas, `for ... in ... if` dentro de corchetes, `lambda`, `sum`, `min`, `max`, `sorted`, `zip`, `range`, `enumerate`), con estas diferencias:

- Los números son exactos: `0.1 + 0.2 == 0.3`. `sqrt`, `exp` y `log` dan decimales.
- Un registro se lee con punto: `pedido.horas`. `a, b = lista` reparte una lista. Lo que falta es `None`.
- No hay `if`, `while`, `append` ni asignación a una posición. Hay `a if c else b`.

## Funciones propias
`arriba(x, lote)`, `abajo(x, lote)` y `redondea(x)`: al múltiplo de arriba, de abajo o más cercano (la mitad sube). `sin(x, y)`: `y` si `x` es `None`; un tope que puede faltar es `sin(tope, inf)`. `promedio(xs)` no cuenta los `None`. `poisson(k, media)`: probabilidad de vender exactamente `k`.

## Terminar
`da a, b=expresión` da el resultado con las llaves `a` y `b`.
`alto si condición: valido=False` termina antes; las demás llaves salen `None`.
`fn nombre(x):` y su cuerpo con sangría hacen una función; da un registro. Puede llamarse a sí misma.

## recorre: periodo por periodo
```
recorre d, r in zip(demanda, recibos) con inv=inicial:
    pide = arriba(max(0, d - inv - r), lote)
    inv = inv + r + pide - d
da pide, cierre=inv
```
`con` dice con qué empieza lo que se arrastra. Al terminar, **cada nombre del cuerpo es la lista de sus valores**, uno por vuelta. `i` es la vuelta, desde 0. `antes.pide[i - 1]` es lo de vueltas pasadas.

## decide, sujeto, maximiza, minimiza: el mejor plan
```
decide x[j] de 0 a p.maximo for j, p in enumerate(productos)
sujeto sum(p.horas * x[j] for j, p in enumerate(productos)) <= horas
margen = maximiza sum(p.margen * x[j] for j, p in enumerate(productos))
usadas = minimiza sum(p.horas * x[j] for j, p in enumerate(productos))
da margen, usadas
```
Las decisiones son enteras; con `continua` después de las cotas, no: `decide x[i] de 0 a 10 continua for i in ...`. Las dos cotas son obligatorias. `x` es un registro: `for k in x`, `x.values()`. Una segunda meta se busca sin empeorar la primera. Si no hay plan, la meta es `None`. Todo debe ser lineal: para un costo fijo, `decide y de 0 a 1` y `sujeto x <= tope * y`. `valor(x[j])` es lo decidido, para usarlo en otra cuenta.

## Comprobar: ejemplo, donde, cumple
Después de `da`, en el mismo archivo. No cambian el resultado.
```
total = sum(p.piezas * p.peso for p in pedidos)
da total, cabe=total <= tope

ejemplo tope=100, pedidos=[{"piezas": 3, "peso": 20.5}, {"piezas": 1, "peso": 30}]
donde tope > 0
cumple cabe == (total <= tope)
cumple total >= max([0, *[p.peso for p in pedidos if p.piezas]])
```
`python3 xyn.py prueba a.xyn b.xyn` corre cada `ejemplo` y otras 400 entradas parecidas: listas vacías y de otros tamaños, ceros, números grandes, y `None` en las llaves que lo traen en algún `ejemplo`. Enseña el resultado de los ejemplos, para compararlo con una cuenta a mano, y la entrada más corta que truena o que rompe un `cumple`. `donde` descarta entradas que la especificación no permite. En `cumple` se usan las llaves de la entrada y las del resultado; ahí conviene calcular lo mismo por otro camino, no repetir la fórmula. Lo que da `maximiza` o `minimiza` se compara solo contra todas las combinaciones, y los planes se verifican con cuentas exactas: no hace falta volver a resolverlo.
