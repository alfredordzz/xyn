# Notas: módulo de punto de reorden en Xyn

## Decisiones donde la especificación no era clara

1. **Demanda negativa o casi cero.** La regla dice «si la demanda es 0». Lo tomé literal: `si m.demanda == 0 entonces SIN_DEMANDA sino posicion(m) / m.demanda`. Con una demanda negativa la cobertura sale negativa y el estado cae en «Pedir ya» o «Vigilar» según las comparaciones. No puse `requiere: m.demanda >= 0` porque otro programa llama estas funciones y un contrato roto detiene el programa; la especificación no pide eso.
2. **Lote 0 o negativo.** «Múltiplo del lote» no tiene sentido con lote 0 (dividir entre 0 en flotante da infinito y `techo(inf) * 0` da NaN). Decidí que con `lote <= 0` se pide lo que falta, sin redondear (`al_lote`). Tampoco puse `requiere`, por la misma razón.
3. **Lo que falta siempre es positivo en «Pedir ya».** Con demanda > 0, posición ≤ reorden < máximo, así que `máximo − posición > 0` y no hace falta `max(0, …)`. Con demanda negativa sí podría salir negativo; no lo acoté (ver punto 1).
4. **Empates de cobertura.** En los datos hay empates reales: RF-107 y RF-112 (10 días), RF-101 y RF-108 (15), y RF-102 (100/6) con RF-105 (2500/150), que en flotante dan el mismo `16.666666666666668`. Por eso el orden por clave importa; lo fija la propiedad del caso de la especificación.
5. **Conteos del resumen como `Flotante`.** La especificación los pide así; `largo` devuelve número y en un módulo `# numeros: flotante` ya es `Flotante`, sin conversión.
6. **Valor del pedido.** No lo redondeé a centavos; la especificación no lo pide. Con los datos da 120 730 exactos (5 en «Pedir ya», 2 en «Vigilar», 5 en «Bien»).
7. **Estados como texto.** La firma exige `estado: Texto`, así que no usé un tipo con casos (que daría `segun` completo). Los tres textos son constantes (`PEDIR_YA`, `VIGILAR`, `BIEN`); en las propiedades escribí los literales a propósito, para no compartir la constante con lo que se prueba.

Funciones auxiliares que agregué además de las pedidas: `mat` (constructor corto para la tabla), `maximo`, `al_lote`, `fila_de` y `p_mat` (material de prueba).

## Lo que me estorbó de Xyn

1. **`para todo` largo no se puede partir.** Escribí
   ```
   para todo inv: Flotante entre 0 y 5000, tra: Flotante entre 0 y 5000,
             dem: Flotante entre 1 y 500, lote: Flotante entre 1 y 1000
   ```
   y el verificador respondió `NO COMPILA: línea 149: sangría inconsistente`. Una coma al final no continúa la línea (solo paréntesis abiertos u operadores), y la guía no dice cómo partir un `para todo`. Quedó una línea de ~150 caracteres (línea 146 del módulo).
2. **`y` / `o` al final de línea no continúan.** La guía lo advierte, pero es fácil caer: hay que envolver cada condición larga en paréntesis, `(conteo == largo(ms) y\n r.pedir == ... y\n ...)`. Lo corregí antes de compilar.
3. **`y` dentro de `entre 0 y 5000`.** Funciona, pero en `para todo a: Flotante entre 0 y 5000, b: ...` la misma palabra hace de separador de rango y luego, en el cuerpo, de conjunción. Se lee raro.
4. **Comparar flotantes en propiedades.** Para «la cantidad es múltiplo del lote» tuve que escribir tolerancias a mano (`abs(lotes - redondear(lotes, 0)) < 0.000001`, `q >= falta - tolerancia`). Xyn no trae una comparación aproximada y `redondear(x, 0)` es la única forma de saber si algo es entero.
5. **Revisar que una lista está ordenada.** Sin índices, comparé cada fila con la siguiente recorriendo dos listas a la par: `para a, b en fs, ultimos(fs, max(0, largo(fs) - 1))`. Funciona, pero no es evidente; un `ordenada_por` o un `cola(xs)` ayudaría.
6. **Precios en la propiedad de valor.** `Fila` no trae precio, así que para comprobar `valor = cantidad × precio` tuve que volver a ordenar los materiales con la misma clave `por cobertura(m), m.clave` y recorrer las dos listas a la par. Usa `cobertura`, que es una de las funciones probadas.
7. **`por` está marcado «en prueba; se quitará si las herramientas no la usan».** `revision` depende de él; sin `por` habría que escribir un ordenamiento recursivo.

## Verificación

`/home/claude/exp33/q5/verificar.sh salida/modulo.xyn` → `compila: 13 funciones revisadas`, `12 de 12 propiedades pasan`. Dos llamadas: la primera falló por el `para todo` partido en dos líneas.
