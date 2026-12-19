# Notas: punto de reorden sin recorridos de listas

Restricción: ninguna expresión `[... para ... en ...]`. El `para todo` de las propiedades sí se usó.
Resultado: 355 líneas, 29 funciones, 13 de 13 propiedades pasan, 4 llamadas a `verificar.sh`.

## Qué cambió por la restricción

Todo lo que recorre una lista se volvió una función recursiva con patrones `[]` y `[x, ...resto]`. No hubo nada imposible: los patrones de lista y la recursión bastan para todo el módulo.

- **Filas de la revisión.** Lo natural sería `[fila_de(m) para m en ms]`. Quedó:

      fn filas_de(ms: Lista[Material]) -> Lista[Fila]
          requiere: lotes_validos(ms)
      =
          segun ms
              [] -> []
              [m, ...resto] -> [fila_de(m)] ++ filas_de(resto)

- **Orden.** Sin restricción bastaba `[fila_de(m) para m en ms por cobertura(m), m.clave]`, una línea que dice exactamente la regla de la especificación. Hubo que escribir un ordenamiento por inserción (`va_antes`, `insertar`, `ordenar`), 25 líneas, y probar aparte que es estable y correcto. Este fue el mayor costo: la regla de orden pasó de ser una declaración a ser un algoritmo.
- **Resumen.** En lugar de `largo([f para f en fs si f.estado == "Pedir ya"])` y `suma([f.valor para f en fs])`, un acumulador: `sumar_fila` (un `segun` sobre el texto del estado) más `acumular`, que recorre una sola vez. Aquí el rodeo casi no dolió; incluso recorre la lista una vez en vez de cuatro.
- **Contratos.** `requiere: todas([m.lote > 0 para m en ms])` se volvió la función `lotes_validos`. Lo mismo `p_sensatos`.

## Qué se volvió un rodeo (ejemplos exactos)

- Cada «para toda fila...» de las propiedades necesitó su propia función auxiliar: `p_ordenada`, `p_cuenta_clave`, `p_cuenta_mat`, `p_cuenta_estado`, `p_valor`, `p_claves`, `p_buscar`, `p_mismas_claves`. Son 8 funciones que existen solo porque no se puede escribir `todas([... para ...])`, `largo([... si ...])` o `suma([...])` dentro de la propiedad. Cerca de un tercio del archivo.
- **Un error que la restricción provocó.** La primera versión de `p_mismas_claves` contaba la clave en `ms` dentro de la recursión, y `ms` ya era la cola, no la lista completa:

      [m, ...resto] -> p_cuenta_clave(m.clave, fs) == p_cuenta_mat(m.clave, ms) y p_mismas_claves(resto, fs)

  Con dos materiales de la misma clave fallaba. El verificador lo encontró (contraejemplo: dos materiales con clave «Arandela plana 1/2»). Hubo que separar `pendientes` de `todos`. Con un recorrido (`todas([... para m en ms])`) la lista completa sigue a la vista y ese error no existe.
- Comparar el orden de la revisión de los doce materiales: en lugar de `[f.clave para f en fs] == ["RF-104", ...]` se juntan las claves en un texto con `p_claves` y se compara contra `"RF-104 RF-110 ... RF-106 "` (con espacio final, una huella del rodeo).
- Buscar una fila por clave: `p_buscar` recursivo en vez de `[f para f en fs si f.clave == c]`.

## Qué no extrañé

- Las reglas por material (`posicion`, `reorden`, `cobertura`, `estado_de`, `cantidad_a_pedir`) no recorren nada; la restricción no las tocó.
- El resumen con acumulador se lee bien y quizá mejor que cuatro recorridos.
- Los patrones de lista hacen la recursión corta; `[a, b, ...resto]` en `p_ordenada` es tan claro como un recorrido por pares.

## Fallas que encontró el verificador (no de la restricción)

- Con demanda negativa, «máximo − posición» salía negativo y `cantidad_a_pedir` rompía su `asegura: resultado >= 0`. Se acotó con `max(0, ...)`: lo que falta nunca es negativo. Con datos sensatos no cambia nada.
- Las propiedades que llaman funciones con `requiere` se escribieron con un `si` de bloque (descartar primero, calcular después) para no evaluar `cantidad_a_pedir` con un lote 0.

## Resultados con los doce materiales

Pedir ya: RF-104 (110 pzas, $34,100), RF-107 (108, $44,280), RF-101 (250, $23,000), RF-102 (200, $12,200), RF-111 (130, $7,150). Vigilar: RF-110 y RF-112. Bien: las otras cinco. Valor total: $120,730. Orden: RF-104, RF-110, RF-107, RF-112, RF-101, RF-108, RF-102, RF-105, RF-111, RF-103, RF-109, RF-106.
