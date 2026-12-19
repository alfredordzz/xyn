# Notas: punto de reorden en Xyn

## Decisiones donde la especificación no era clara

1. **Demanda negativa.** La especificación solo dice qué pasa con demanda 0. Traté `demanda <= 0` igual que 0: cobertura 999 y estado «Bien» (`si m.demanda <= 0 entonces COBERTURA_SIN_DEMANDA sino ...`). Así una demanda negativa nunca da una cobertura negativa ni un pedido.
2. **Lote de 0 o negativo.** «Múltiplo del lote» no tiene sentido con lote 0. En lugar de un `requiere: m.lote > 0` (que obligaría a cada llamador y a cada propiedad con `Lista[Material]` al azar a descartar esos casos), pido el faltante sin redondear. Es una decisión mía; en los datos todos los lotes son positivos.
3. **Ruido de punto flotante al redondear al lote.** Con lote no entero, `techo(faltante / lote)` puede subir un lote de más cuando la división da 2.0000000001. El verificador lo encontró (lote = 412.3529893632354). Lo resolví con `techo(redondear(faltante / m.lote, 9)) * m.lote`. La especificación no pide redondear la cantidad ni el valor a centavos; los dejé sin redondear (por ejemplo, el valor de una fila es `cantidad * precio` tal cual, aunque el precio sea 4.2).
4. **Faltante negativo.** En «Pedir ya» la posición nunca pasa del máximo si la demanda es positiva, pero puse `max(maximo(m) - posicion(m), 0)` por si llegan días de entrega negativos.
5. **Orden de `revision`.** La cobertura se compara como número exacto, sin redondear. Hay empates reales que se resuelven por clave: RF-107 y RF-112 (10), RF-101 y RF-108 (15), RF-102 y RF-105 (100/6 = 2500/150). Si la cobertura se redondeara antes de ordenar, podrían aparecer empates distintos.
6. **Conteos del `Resumen`.** Son `Flotante` porque así lo pide la especificación; uso `largo(...)`, que da un número.
7. **Funciones extra.** Agregué `maximo`, `valor_de`, `fila_de` y `mat` (constructor corto para los datos), y `prueba`, `en_orden` y `fila_de_clave` para las propiedades. No están en la lista de la especificación, pero no chocan con sus nombres.

Resultado con los doce materiales (lo prueba la propiedad fija): 5 «Pedir ya» (RF-101: 250, RF-102: 200, RF-104: 110, RF-107: 108, RF-111: 130), 2 «Vigilar» (RF-110, RF-112), 5 «Bien», valor total 120 730 pesos.

## Lo que me estorbó de Xyn

1. **`y` al final de la línea no continúa la expresión.** Lo escribí así la primera vez:

       largo(filas) == largo(ms) y en_orden(filas) y
           todas([...])

   La guía lo advierte (`y` y `o` pueden ser nombres), pero es lo natural al partir una condición larga. Tuve que envolver toda la afirmación entre paréntesis en tres propiedades.
2. **No hay forma de decir «entero» en un rango.** `para todo lote: Flotante entre 1 y 500` también da lotes como 412.35. Los lotes reales son enteros, pero no pude pedirlo; tuve que meter tolerancias (`abs(lotes - redondear(lotes, 0)) < 0.000001`, `holgura = 0.000001 * (1 + q)`) en la propiedad y en la función.
3. **`# numeros: flotante` en un módulo sin interfaz.** La guía dice que `Flotante` sirve para programas con interfaz y que para dinero conviene `Decimal`. Este módulo calcula pesos y no tiene interfaz, pero la especificación obliga a usar `Flotante`. Eso es lo que trae el ruido del punto 3 de arriba y obliga a comparar con `abs(a - b) < ε` en vez de `==`.
4. **Sin índices ni pares consecutivos.** Para revisar que la lista va ordenada tuve que recorrer la lista junto con su cola: `segun filas` → `[_, ...resto]` → `para a, b en filas, resto`. Funciona, pero no se lee a la primera.
5. **Construir un `Material` es largo.** El registro tiene nueve campos y no hay constructor posicional, así que escribí `mat(...)` con nueve parámetros para que la tabla de datos se pareciera a la de la especificación.
6. **Un `Material` al azar casi nunca tiene sentido.** `para todo m: Material` arma números al azar, también negativos y enormes. Para las reglas armé cada material desde números con rango (`prueba(inv, tra, dem, ...)`) y dejé `Lista[Material]` libre solo en las propiedades de `revision` y `resumen`, que deben valer con cualquier dato.
