# Notas: módulo de punto de reorden en Xyn

Resultado final: `verificar.sh salida/modulo.xyn` da «compila: 11 funciones revisadas» y «11 de 11 propiedades pasan». Hicieron falta 2 llamadas al verificador.

## Decisiones donde la especificación no era clara

1. **Lote 0 o negativo.** La regla «redondeado hacia arriba al siguiente múltiplo del lote» no dice qué pasa con lote 0 (en Flotante, `falta / 0` da infinito y la cantidad sería infinito o NaN). Decidí que es un dato inválido y lo puse como contrato: `cantidad_a_pedir` lleva `requiere: m.lote > 0`, y `revision`, `resumen` y la auxiliar `fila_de` llevan `requiere: todas([m.lote > 0 para m en ms])`. Así el error se ve con el material que lo causó en vez de un `Infinity` en el reporte. Los doce materiales de la tabla cumplen.
2. **Máximo menor que la posición.** Si el estado es «Pedir ya», la posición es menor o igual al punto de reorden y por lo tanto al máximo, así que `máximo − posición` no debería ser negativo. Con demanda negativa (dato sin sentido) sí podría. Puse `max(maximo(m) - posicion(m), 0)` y `asegura: resultado >= 0` para que nunca se pida una cantidad negativa.
3. **Falta exacta múltiplo del lote.** «Al siguiente múltiplo» lo leí como «al múltiplo más cercano que no sea menor», es decir `techo(falta / lote) * lote`: si falta 200 con lote 20 se piden 200, no 220.
4. **Falta 0 en «Pedir ya».** Solo pasa si posición = punto de reorden = máximo, o sea demanda 0, y con demanda 0 el estado es «Bien». No hay caso real.
5. **Demanda negativa.** La especificación solo habla de demanda 0. Con demanda negativa la cobertura sale negativa y el estado se calcula con las mismas fórmulas; no le puse contrato porque la especificación no lo pide y otro programa llama estas funciones.
6. **Orden por cobertura con flotantes.** RF-102 (100/6) y RF-105 (2500/150) dan la misma cobertura en flotante (16.666...67), así que el desempate por clave decide: RF-102 antes que RF-105. Igual RF-107 y RF-112 (10) y RF-101 y RF-108 (15). La especificación no dice si se redondea la cobertura antes de ordenar; no la redondeé.
7. **Estados como `Texto`.** El tipo `Fila` de la especificación pide `estado: Texto`, así que no usé un tipo con casos (que habría sido lo natural en Xyn y daría `segun` completos). Puse los tres textos en constantes (`PEDIR_YA`, `VIGILAR`, `BIEN`) para no repetirlos.
8. **Conteos del resumen como `Flotante`.** `Resumen` pide `pedir`, `vigilar` y `bien` como `Flotante`; los llené con `largo(...)`, que el verificador aceptó como número del módulo.
9. **Funciones auxiliares.** Agregué `mat` (constructor corto para la tabla), `maximo` y `fila_de`. Los nombres pedidos están todos y con la firma exacta.

Valores esperados (calculados aparte, antes de escribir el módulo): Pedir ya = RF-104 (110 pzas, 34,100), RF-107 (108, 44,280), RF-101 (250, 23,000), RF-102 (200, 12,200), RF-111 (130, 7,150); Vigilar = RF-110, RF-112; Bien = 5; valor total 120,730.

## Lo que me estorbó de Xyn

1. **`o` no parece cortar la evaluación.** La guía recomienda descartar valores sin sentido con `o` (`k > 0 o costo(...) == ...`), pero lo escribí así:

       para todo m: Material
           f = fila_de(m)
           (m.lote <= 0 o
            ((f.estado == "Pedir ya" o f.cantidad == 0) y f.valor == f.cantidad * m.precio))

   y falló con `m = Material { ..., lote: 0, ... }`. El nombre `f = fila_de(m)` se calcula antes de la afirmación, así que el contrato se rompe aunque el `o` diera verdadero. Me pasó lo mismo en las dos propiedades sobre `Lista[Material]` (con `filas = revision(ms)` y `r = resumen(ms)` nombrados arriba). No sé si el problema es solo el nombre intermedio o que `o` evalúa los dos lados; la guía no dice si `o`/`y` cortan. Lo resolví con un `si` de bloque dentro de la propiedad:

       si m.lote <= 0
           verdadero
       sino
           f = fila_de(m)
           ...

   Funciona, pero `si ... verdadero sino ...` es una forma torpe de decir «solo para valores válidos». Una forma de declarar el descarte (algo como «para todo m: Material donde m.lote > 0») ayudaría, y la guía debería decir que los nombres intermedios se calculan siempre.

2. **Aritmética de flotantes en propiedades.** Escribí la regla «demanda × (entrega + seguridad)» en la propiedad como `dem * ent + dem * seg` para no copiar la función, y falló con `dem = 98.39778347277135, ent = 4, seg = 15`: en flotante la distributiva no es exacta. La guía pide «compara contra un cálculo propio», pero con `Flotante` y `==` el cálculo propio tiene que ser casi la misma expresión, o hace falta una tolerancia que Xyn no ofrece (no hay `casi_igual`; habría que escribir `abs(a - b) <= 0.000001`). Acabé usando `dem * (ent + seg)`, que se parece mucho a la función.

3. **Rangos y registros.** `entre a y b` solo sirve para números sueltos, no para los campos de un registro. Para probar con datos con sentido tuve que armar el `Material` a mano desde cinco variables con rango (`mat("X-1", "Prueba", inv, tra, dem, ent, seg, 10, 1)`), y las propiedades sobre `Material` al azar tienen que descartar con `si`.

4. **Múltiplo del lote con flotantes.** `techo(falta / lote) * lote` es correcto para estos datos, pero con decimales (por ejemplo lote 0.1) la división puede dar 3.0000000000000004 y pedir un lote de más. El módulo es `flotante` por la especificación; con `Decimal` esto no pasaría. Para la propiedad de múltiplo usé `lotes == piso(lotes)`, que pasa con los valores que arma el verificador (sobre todo extremos y enteros) pero sería frágil con lotes decimales.

5. **Pares consecutivos.** Para afirmar que la revisión está ordenada, recorrí la lista contra sí misma desplazada: `para a, b en filas, ultimos(filas, largo(filas) - 1)`. Funciona porque el recorrido doble avanza hasta la más corta, pero no hay una forma directa de «cada elemento con el siguiente». Además, con la lista vacía (que sí llega a esa rama, porque `todas([])` es verdadero) se evalúa `ultimos(filas, -1)`, cuyo comportamiento la guía no describe; la propiedad pasó, así que no da error, pero lo tuve que suponer.

6. **Sin `segun` sobre el estado.** Como el estado tiene que ser `Texto`, perdí la revisión de casos completos: si mañana se agrega un cuarto estado, el `resumen` lo contaría en ninguno de los tres campos sin que el verificador avise. Lo cubre en parte la propiedad «pedir + vigilar + bien == largo(ms)».
