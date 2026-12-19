# Notas sobre el módulo de punto de reorden

## Decisiones donde la especificación no era clara

1. **Lote 0 o negativo.** La regla «redondeado hacia arriba al siguiente múltiplo del lote» no dice qué pasa con `lote: 0` (dividir entre cero en flotante da infinito o NaN). Lo dejé como contrato: `cantidad_a_pedir` tiene `requiere: m.lote > 0 y m.demanda >= 0`, y `revision` y `resumen` exigen lo mismo para toda la lista. Así un dato malo detiene el programa con un error que dice quién lo mandó, en vez de producir un pedido NaN.
2. **Demanda negativa.** Con demanda negativa el «Pedir ya» podría dar `máximo − posición` negativo. Lo incluí en el mismo `requiere` (demanda ≥ 0). Con demanda ≥ 0 y estado «Pedir ya», la posición queda en o bajo el punto de reorden, así que lo que falta es al menos 30 días de demanda y la cantidad nunca sale negativa (`asegura: resultado >= 0`).
3. **«El siguiente múltiplo» cuando lo que falta ya es múltiplo exacto.** Lo interpreté como `techo(falta / lote) * lote`: si falta exactamente 200 y el lote es 20, se piden 200, no 220. La propiedad lo dice como «el menor múltiplo que llega al máximo» (`q >= falta y q - lote < falta`).
4. **Frontera de «Vigilar».** Interpreté el «si no» del estado como un `si / sino si` en orden: demanda 0 primero (aunque la posición sea 0 ≤ reorden 0, RF-106 es «Bien», no «Pedir ya»), después «Pedir ya» con `<=`, después «Vigilar» con `<=`.
5. **Resumen.** `pedir`, `vigilar` y `bien` son conteos, pero la especificación los tipa como `Flotante`; respeté el tipo. `valor_total` suma el valor de todas las filas (las que no piden suman 0).
6. **Empate de cobertura por clave.** RF-102 (100/6) y RF-105 (2500/150) dan los dos 16.666666666666668 en flotante, así que el desempate por clave sí entra en juego; también RF-107/RF-112 (10) y RF-101/RF-108 (15). Comparé claves con `<` de texto tal cual (por códigos de carácter), sin normalizar mayúsculas, porque la especificación no lo pide.
7. **Una función extra.** Agregué `maximo`, `fila_de`, `mat` (constructor corto para la tabla) y `valido` (para las propiedades). No cambian la interfaz pedida.

Resultado de los datos de la especificación (fijado en la propiedad de caso fijo): 5 «Pedir ya» (RF-104: 110, RF-107: 108, RF-101: 250, RF-102: 200, RF-111: 130), 2 «Vigilar» (RF-110, RF-112), 5 «Bien», valor total 120 730 pesos.

## Lo que me estorbó de Xyn

1. **Un nombre intermedio en una propiedad se evalúa antes del descarte con `o`.** Mi primera versión decía:

       fs = revision(ms)
       (no todas([valido(m) para m en ms])
        o (largo(fs) == largo(ms) y ...))

   La intención era descartar las listas inválidas, pero `fs = revision(ms)` corre antes y rompe el `requiere` de `revision` con `lote: 0`; el verificador lo contó como falla (contraejemplo `ms = [Material { ..., lote: 0, ... }]`). La guía dice que hay que descartar con `o`, y también que el cuerpo puede nombrar valores intermedios, pero no avisa que las dos cosas juntas no sirven. Lo resolví filtrando la lista primero (`vs = [m para m en ms si valido(m)]`), que además no desperdicia casos.

2. **Igualdad exacta de flotantes en una propiedad.** `reorden(m) == d * e + d * s` falló con `d = 3, e = 28, s = 7.861087523821833`, porque `d * (e + s)` y `d * e + d * s` no redondean igual. Un rango `entre 0 y 15` arma también valores no enteros. Tuve que escribir `abs(reorden(m) - (d * e + d * s)) <= 0.000001`. La guía advierte de NaN, pero no de que la distributiva no se cumple; un rango de enteros (`entero entre`) o una comparación aproximada de la biblioteca ayudarían.

3. **Pares consecutivos sin índices.** Para probar que la revisión va ordenada necesito comparar cada fila con la siguiente. Sin índices, lo armé con dos listas a la par:

       siguientes = ultimos(fs, max(largo(fs) - 1, 0))
       todas([... para a, b en fs, siguientes])

   Funciona, pero el `max(..., 0)` lo puse a ciegas, porque la guía no dice qué hace `ultimos` con un número negativo (la lista vacía da `largo - 1 = -1`).

4. **El orden con `por` es «forma en prueba».** `revision` depende de `[f para f en filas por f.cobertura, f.clave]`; si la quitan, habría que escribir un ordenamiento recursivo. Es justo el caso para el que existe, así que la usé.

5. **Constructor de registro largo.** Escribir doce `Material { clave: ..., descripcion: ..., ... }` con nueve campos cada uno es ruidoso; hice una función `mat(...)` de nueve parámetros, que a su vez repite cada campo como `clave: clave`. No hay forma corta para campos con el mismo nombre que la variable.

6. **Textos como estados.** La especificación exige `estado: Texto`, así que no pude usar un tipo con casos y perdí la revisión de `segun` completo. Usé constantes (`PEDIR_YA`, `VIGILAR`, `BIEN`) y una propiedad que afirma que el estado siempre es uno de los tres.

7. **Conteos en Flotante.** `largo(...)` da un número del módulo; con `# numeros: flotante` eso encaja con `pedir: Flotante` sin conversión, pero un conteo en flotante se lee raro.
