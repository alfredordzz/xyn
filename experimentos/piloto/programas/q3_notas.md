# Notas del módulo de punto de reorden

## Decisiones donde la especificación no era clara

1. **Demanda negativa.** La especificación solo dice qué pasa con demanda 0. Traté cualquier demanda `<= 0` como «sin demanda» (cobertura 999, estado «Bien», cantidad 0), con la función `sin_demanda(m)`. Una demanda negativa no tiene sentido y así no sale una cobertura negativa. La propiedad de la cobertura 999 solo afirma el caso `m.demanda != 0 o ...`, que es lo que la especificación dice.
2. **Lote 0 o negativo.** «Redondear al siguiente múltiplo del lote» no está definido con lote 0. Lo hice un contrato: `cantidad_a_pedir` lleva `requiere: m.lote > 0`, y el mismo requisito sube a `revision` y `resumen` (`requiere: todas([m.lote > 0 para m en ms])`). Por eso cada propiedad con materiales al azar empieza con `m.lote <= 0 o ...` o `no todas([m.lote > 0 para m en ms]) o ...`.
3. **«Pedir ya» con faltante 0 o negativo.** No pasa: con demanda > 0, posición <= reorden < máximo, así que `máximo − posición > 0` y la cantidad siempre es al menos un lote. La propiedad «solo «Pedir ya» lleva cantidad, y siempre lleva» lo comprueba.
4. **Fronteras.** «Menor o igual» en los dos umbrales, como dice la especificación. RF-101 cae justo en la frontera (posición 120 = reorden 120) y queda «Pedir ya»; tiene un caso fijo propio.
5. **Desempate del orden.** Hay dos empates de cobertura en los datos: RF-107 y RF-112 (10), RF-101 y RF-108 (15). Además 100/6 (RF-102) y 2500/150 (RF-105) dan el mismo flotante, 16.666666666666668, así que también empatan y van por clave. Si en otro motor esas divisiones no coincidieran, el orden dependería del redondeo y no de la clave. Lo dejé como está, porque la especificación pide ordenar por la cobertura calculada.
6. **Conteos del `Resumen` como `Flotante`.** La especificación los declara `Flotante`, y `largo` da un número, así que no hace falta convertir nada.
7. **Funciones auxiliares que no están en la especificación:** `mat` (constructor posicional para la tabla), `sin_demanda`, `maximo`, `valor_pedido`, `fila_de`, `cuantos_en` y, solo para las propiedades, `cerca`, `es_entero`, `en_orden`, `veces` y `mismas_claves`. Los textos de estado son constantes (`PEDIR_YA`, `VIGILAR`, `BIEN`), y también 30, 7 y 999.
8. **Resultados esperados.** Calculé a mano (y con un script aparte) las doce filas: pedir 5 (RF-104, RF-107, RF-101, RF-102, RF-111), vigilar 2 (RF-110, RF-112), bien 5, valor total 120,730 pesos. Están en dos propiedades fijas.

## Lo que me estorbó de Xyn

1. **`y` / `o` al final de la línea no continúan la expresión.** La guía lo dice, pero lo pasé por alto y la primera compilación falló con un mensaje poco claro: `NO COMPILA: línea 200: expresión inesperada 'NL'`, en
   ```
   largo(filas) == 12 y
       todas([...])
   ```
   Tuve que encerrar siete afirmaciones de propiedades entre paréntesis: `(largo(filas) == 12 y ...)`. El mensaje podría decir «`y` al final de la línea no continúa; usa paréntesis», como hacen otros mensajes de la guía.
2. **Los nombres intermedios de una propiedad se evalúan antes del filtro `o`.** Escribí
   ```
   claves = [m.clave para m en ms]
   filas = [f.clave para f en revision(ms)]
   (no todas([m.lote > 0 para m en ms]) o ...)
   ```
   y falló con `ms = [Material { ..., lote: 0, ... }]`: `revision(ms)` rompió su contrato al calcular `filas`, antes de que el `o` lo descartara. Tuve que meter la llamada dentro de la rama del `o`, pasándola a una función auxiliar (`mismas_claves`) o repitiendo `resumen(ms)` tres veces en vez de nombrarlo una (`resumen(ms).pedir + resumen(ms).vigilar + resumen(ms).bien`). Falta una forma de «descartar este caso» antes de los nombres intermedios.
3. **Construir registros largos con nombres.** `Material` tiene nueve campos; la tabla de doce materiales con `Material { clave: ..., descripcion: ..., ... }` habría sido muy larga, así que escribí `mat(...)`, un constructor posicional que repite cada campo dos veces (`clave: clave, ...`).
4. **Comparar flotantes.** No hay una función de «casi igual», así que escribí `cerca(a, b)` con tolerancia relativa para el valor total (sumas de 4.2, 0.6, 1.8...) y `es_entero(x)` con `redondear(x, 0)` para comprobar «múltiplo del lote».
5. **Comparar pares consecutivos.** Para probar el orden de `revision` no hay índices; usé el recorrido de dos listas a la par con la cola de un patrón de lista:
   ```
   segun filas
       [] -> verdadero
       [_, ...resto] -> todas([... para a, b en filas, resto])
   ```
   Funciona, pero pide un `segun` solo para sacar la cola.

## Comprobación

- `verificar.sh salida/modulo.xyn`: compila 19 funciones y pasan las 17 propiedades de 17.
- Probé un mutante (`redondear` en lugar de `techo` en la cantidad): fallaron 4 propiedades, entre ellas la de múltiplo del lote, con un contraejemplo de demanda 1 y lote 1000.
