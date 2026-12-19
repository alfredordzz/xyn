# Notas: módulo de punto de reorden en Xyn

## Resultado

- `modulo.xyn`: 255 líneas, 14 funciones (las 8 de la especificación más `mat`, `maximo`, `fila_de`, `cerca`, `p_material`, `p_antes`), 13 propiedades. Las 13 pasan.
- Llamadas a `verificar.sh`: 5 (4 sobre el módulo y 1 sobre una copia mutada a propósito, que borré después).

## Decisiones donde la especificación no era clara

1. **Lote cero o negativo.** «Múltiplo del lote» no tiene sentido con lote 0 (división entre cero, que en flotante da infinito o NaN). Puse `requiere: m.lote > 0` en `cantidad_a_pedir` y en una función auxiliar, y `requiere: todas([m.lote > 0 para m en ms])` en `revision` y `resumen`. Ningún material base lo rompe.
2. **Pedido ya múltiplo exacto.** Tomé «redondeado hacia arriba al siguiente múltiplo del lote» como `techo(falta / lote) * lote`: si lo que falta ya es múltiplo, se pide eso mismo y no un lote más.
3. **Lo que falta, negativo.** Con demanda positiva, «Pedir ya» implica posición ≤ reorden < máximo, así que lo que falta siempre es positivo. Pero con datos sin sentido (demanda negativa) podría dar negativo, y como la función asegura `resultado >= 0`, escribí `max(maximo(m) - posicion(m), 0)`. No cambia nada con datos reales.
4. **Demanda 0.** La regla de estado dice «Bien» primero, así que la cantidad es 0 y la cobertura es 999, aunque el inventario sea 0 (RF-106).
5. **`resumen` con conteos `Flotante`.** La especificación pide `pedir`, `vigilar` y `bien` como `Flotante`. `largo` da un número y con `# numeros: flotante` todos los números son `Flotante`, así que compiló sin conversión.
6. **Empates de cobertura.** RF-102 (100/6) y RF-105 (2500/150) dan los dos 16.666666666666668 en punto flotante, y el desempate por clave los deja en ese orden. RF-107 y RF-112 empatan en 10, igual que RF-101 y RF-108 en 15. La propiedad fija revisa el orden completo.
7. **Datos esperados.** Calculé aparte, a mano, los valores de los 12 materiales: 5 «Pedir ya» (RF-104: 110 piezas, RF-107: 108, RF-101: 250, RF-102: 200, RF-111: 130), 2 «Vigilar» (RF-110, RF-112), 5 «Bien», valor total 120,730 pesos. Las dos propiedades fijas comparan contra esos números, no contra las funciones.
8. **Función `maximo`.** La especificación no la pide en su lista, pero es una regla con nombre. La agregué como auxiliar sin cambiar los nombres pedidos.

## Lo que me estorbó de Xyn

1. **Un `para todo` con muchas variables no puede partirse en varias líneas.** Escribí:

       para todo inv: Flotante entre 0 y 3000, tra: Flotante entre 0 y 3000, dem: Flotante entre 1 y 100,
                 ent: Flotante entre 0 y 30, seg: Flotante entre 0 y 10

   El verificador dijo `línea 198: sangría inconsistente`. Según la guía, una línea solo sigue si hay un paréntesis, corchete o llave abierto, o si termina en un operador, y la coma no es ninguno de los dos. Tuve que juntar todo en una línea; la más larga mide unos 230 caracteres (seis variables con rango más el `cuando`).
2. **Un `segun` no puede ir dentro de un recorrido.** Para revisar el orden quise recorrer pares `[a, b]` con un `segun par` dentro de `todas([...])`. El verificador dijo `línea 233: «segun» es palabra reservada y no puede usarse aquí como nombre`. La guía muestra el `segun` solo como cuerpo o a la derecha de `=`. Lo resolví con una función `p_antes(a, b)` y el recorrido a la par `[p_antes(a, b) para a, b en fs, siguientes]`, que además quedó más corto.
3. **Listas de tipos mezclados.** Empecé una tabla de esperados como `[["RF-104", "Pedir ya", 110, 34100], ...]` y la quité antes de verificar, porque una `Lista[T]` es de un solo tipo y no hay tuplas. La propiedad fija quedó como cuatro listas paralelas (claves, estados, cantidades, valores), que es menos legible que una tabla.
4. **Comparar flotantes.** La guía no trae una función de tolerancia, así que escribí `cerca(a, b)` con un error relativo de 1e-6. La usé para la cobertura, el máximo y la suma de valores. Para «la cantidad es múltiplo del lote» comparé `q / lote` con `redondear(q / lote, 0)` dentro de esa tolerancia.
5. **Construir un `Material` en una propiedad** pide los nueve campos con nombre. Para que las propiedades fueran cortas escribí `mat(...)` (posicional, también la uso en `materiales_base`) y `p_material(...)`, con clave y descripción fijas.
6. **Variables al azar dentro de un registro.** Un `para todo m: Material` arma campos al azar sin rango, así que en las propiedades de reglas preferí armar el material con números que llevan `entre`, para quedarme en valores con sentido y en las fronteras. `Lista[Material]` sí la usé al azar, filtrada con `cuando todas([m.lote > 0 para m en ms])`.

## Registro de llamadas a `verificar.sh`

| # | Archivo | Resultado | Por qué |
|---|---------|-----------|---------|
| 1 | `modulo.xyn` con solo la propiedad fija de los 12 renglones | compila, 1 de 1 pasan | — |
| 2 | `modulo.xyn` con las demás propiedades | **NO COMPILA**: `línea 198: sangría inconsistente` | `para todo` partido en dos líneas después de una coma (estorbo 1) |
| 3 | `modulo.xyn` con los `para todo` en una sola línea | **NO COMPILA**: `línea 233: «segun» es palabra reservada y no puede usarse aquí como nombre` | `segun` dentro de un recorrido (estorbo 2) |
| 4 | `modulo.xyn` con `p_antes` | compila, 14 funciones, **13 de 13 pasan** | — |
| 5 | `mutante.xyn` (copia con `<` en vez de `<=` en «Pedir ya» y `piso` en vez de `techo`) | compila, 9 de 13 pasan: fallan las dos fijas, «justo en el punto de reorden es Pedir ya…» (contraejemplo dem 1, ent 0, seg 0) y «Pedir ya pide el menor múltiplo…» (inv 0, tra 0, dem 1, ent 0, seg 0, lot 1) | Fallos esperados: comprueba que las propiedades detectan esos dos errores. Borré la copia. |

Ninguna propiedad falló sobre el módulo real.

## Propiedades

1. Los doce materiales, renglón por renglón (orden, estado, cantidad, valor).
2. El resumen de la especificación: 5, 2, 5 y 120,730.
3. Posición = inventario + tránsito.
4. Reorden y máximo.
5. Sin demanda: cobertura 999, «Bien», cantidad 0.
6. Con demanda: cobertura × demanda = posición.
7. El estado coincide con un cálculo propio de las fronteras.
8. Fronteras exactas: en el reorden es «Pedir ya»; con 1 y con 7 días de demanda arriba, «Vigilar»; con 8, «Bien».
9. «Pedir ya» pide un múltiplo del lote, llega al máximo, y con un lote menos ya no llega.
10. Fuera de «Pedir ya», cantidad 0.
11. La revisión tiene una fila por material (mismo conteo por clave) y queda ordenada por cobertura y después por clave.
12. Valor de cada fila = cantidad × precio.
13. El resumen cuenta cada material una vez y su valor total es la suma de cantidad × precio.

La propiedad 12 usa `cantidad_a_pedir`, la misma función que alimenta la fila, así que solo revisa la multiplicación. La cantidad en sí la prueban las propiedades 1, 9 y 10 contra cálculos propios.
