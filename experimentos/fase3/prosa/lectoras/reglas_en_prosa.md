**Posicion** de m (material):
Da inventario de m más transito de m.

**Reorden** de m (material):
Da demanda de m por (entrega de m más seguridad de m).

**Maximo** de m (material):
Da reorden de m más demanda de m por 30.

**Cobertura** de m (material):
- Si demanda de m es 0: 999.
- En otro caso: posicion de m entre demanda de m.

**Estado** de m (material):
- Si demanda de m es 0: «Bien».
- Si posicion de m es a lo más reorden de m: «Pedir ya».
- Si posicion de m es a lo más reorden de m más demanda de m por 7: «Vigilar».
- En otro caso: «Bien».

**Redondear a lote** de falta (flotante), lote (flotante):
- Solo vale si lote es mayor que 0.
- Llamemos q a (falta entre lote) redondeado hacia arriba al entero por lote.
- Si q es menor que falta: q más lote.
- En otro caso: q.
- Promete que lo que da es al menos falta.

**Cantidad a pedir** de m (material):
- Solo vale si lote de m es mayor que 0.
- Si estado de m es «Pedir ya»: redondear a lote del mayor entre maximo de m menos posicion de m y 0, lote de m.
- En otro caso: 0.
- Promete que lo que da es al menos 0.

**Fila** de m (material):
- Solo vale si lote de m es mayor que 0.
- Llamemos q a cantidad a pedir de m.
Da un fila con clave igual a clave de m, estado igual a estado de m, cobertura igual a cobertura de m, cantidad igual a q, valor igual a q por precio de m.

**Revision** de ms (lista[material]):
- Solo vale si se cumple para todos [lote de m es mayor que 0, para cada m de ms].
- Llamemos filas a [fila de m, para cada m de ms].
Da [fila, para cada fila de filas, ordenados por cobertura de fila y luego por clave de fila].

**Resumen** de ms (lista[material]):
- Solo vale si se cumple para todos [lote de m es mayor que 0, para cada m de ms].
- Llamemos filas a [fila de m, para cada m de ms].
Da un resumen con pedir igual a cuántos hay en [f, para cada f de filas que cumple que estado de f es «Pedir ya»], vigilar igual a cuántos hay en [f, para cada f de filas que cumple que estado de f es «Vigilar»], bien igual a cuántos hay en [f, para cada f de filas que cumple que estado de f es «Bien»], valor total igual a la suma de [valor de f, para cada f de filas].

