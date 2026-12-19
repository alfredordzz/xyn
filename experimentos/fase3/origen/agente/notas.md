# Notas: punto de reorden con datos que caducan (guía Xyn 9.25)

Resultado final: `salida/modulo.xyn` compila (18 funciones revisadas) y pasan 13 de 13 propiedades.
El módulo tiene 286 líneas, 18 funciones (17 del módulo, entre ellas el constructor auxiliar `mat` que usa `materiales_base`, y 1 auxiliar de las propiedades, `p_vencida`) y 13 propiedades.

## 1. Marcas que puse y por qué

### Vigencia
- `demanda: Flotante supuesto vale 30 dias desde calculada`. Así `m.demanda` no se puede leer suelto; toda lectura pasa por `segun m.demanda al HOY` (con `Vigente`/`Vencido`) o por `aunque vencido` a la vista. `HOY` es una constante (355).
- La demanda solo se abre con `al HOY` en cuatro lugares: `vencida`, `reorden`, `estado_de` y `cantidad_a_pedir`. En la rama `Vencido` devuelven un literal (`0`, `verdadero`, `"Revisar dato"`), nunca algo calculado con la demanda.
- `aunque vencido` aparece en el módulo una sola vez: en `cobertura`, porque la especificación pide calcularla también con la demanda vencida (la fila lleva `vencida: verdadero` como marca).

### Origen
- Campos de `Material`: `inventario medido`, `transito reportado`, `demanda supuesto` (con vigencia), `entrega reportado`, `precio reportado`, y `seguridad`, `lote`, `calculada` como `medido`. Al principio dejé `seguridad`, `lote` y `calculada` sin marca, y eso abría un puente (ver la forma e27): un campo sin marca acepta un dato vencido y al leerlo sale como `medido`. Marcarlos `medido` lo cerró.
- Funciones de cálculo que reciben una demanda ya abierta: `reorden_con`, `maximo_con`, `estado_con` y `cantidad_con` declaran `d: Flotante supuesto`. Ese tope es la protección principal: la demanda vencida no les puede llegar, ni directo ni pasada por cuentas, `si`, `segun`, funciones sin marca, filtros, `largo`, texto, casos o `Resultado` (formas e01, e03, e08, e09, e11, e12, e13, e23, e25, e30, e32).
- Resultados que alguien usa para decidir: `cantidad_a_pedir -> Flotante supuesto`, `reorden -> Flotante supuesto`, `estado_de -> Texto supuesto`, `estado_con -> Texto supuesto`, `posicion -> Flotante reportado`.
- `Fila`: `cantidad`, `valor` y `estado` marcados `supuesto` (también el Texto: la guía solo habla de números, pero el compilador acepta `Texto supuesto` y lo hace cumplir, forma e28). `Resumen`: los cuatro conteos y `valor_total` como `supuesto`.
- El constructor auxiliar `mat(...)` lleva en sus parámetros las mismas marcas que los campos. Sin ellas era una puerta de entrada: recibía `m.demanda aunque vencido` sin tope y armaba un `Material` nuevo con `calculada: HOY` (forma e07, que pasó antes de marcarlo).
- `cobertura` y `Fila.cobertura` quedan sin marca, porque la especificación pide que guarden un valor calculado con la demanda vencida y la guía no deja escribir `vencido` como marca. Por ese hueco pasa la forma e35.

### Propiedades (13)
Comparan contra cálculos propios: `p_vencida` decide el vencimiento solo con la fecha (`HOY - m.calculada > 30`), sin abrir el dato. Cubren: vencida coincide con la fecha; una demanda vencida da cantidad 0 y «Revisar dato»; su fila tiene cantidad 0, valor 0 y está marcada; solo se pide en «Pedir ya»; «Pedir ya» siempre pide algo; la cantidad es múltiplo del lote; la cantidad llega al máximo sin pasarse un lote; el estado sigue las reglas; la cobertura con demanda 0 es 999; la revisión tiene una fila por material y va ordenada; el resumen cuenta todos y suma los valores; el resumen cuenta como «Revisar dato» cada vencida; y un caso fijo con los 12 materiales (1 pedir, 2 vigilar, 5 bien, 4 revisar, valor total 23 000, solo RF-101 pide 250 piezas, orden esperado de las claves).

Nota sobre los datos: además de RF-104, RF-107 y RF-111, también RF-102 (calculada el día 320, hace 35 días) está vencida, así que hay 4 en «Revisar dato».

## 2. Dónde me estorbó o confundió la guía

1. **Un campo o parámetro sin marca lava el origen.** La guía dice que un campo sin marca y sin vigencia no tiene tope y que «un número sin marca es medido». En la práctica eso significa que escribir un dato vencido en un campo sin marca (`m con { seguridad: m.demanda aunque vencido }`) y leerlo de vuelta da un `medido`. Lo mismo con un registro propio (`tipo Caja = { v: Flotante }`, forma e29) y con el constructor auxiliar sin marcas (e07). La guía no avisa que hay que marcar *todos* los campos y parámetros para que no sirvan de puente. El compilador sí rechaza en cuanto hay marca: «el campo «seguridad» acepta datos hasta medido, y recibe uno vencido: sale de un dato vencido».
2. **No hay forma de declarar un campo que guarda un dato vencido a propósito.** `cobertura: Flotante vencido` da «línea 26: se esperaba ':' y llegó ','». Como la especificación pide guardar la cobertura vencida en la fila, `Fila.cobertura` tiene que quedar sin marca, y se lee como `medido` (forma e35).
3. **`al` acepta cualquier constante.** La guía dice «tiene que ser una constante del programa, como HOY». Lo leí como «la constante HOY», pero el compilador acepta `constante CORTE: Flotante = 310` y `segun m.demanda al CORTE` deja vigente a RF-104 (forma e10).
4. **Las listas pierden el origen.** La guía dice que una cuenta toma el origen menos firme «de todo lo que usa», y lo cumple con `si`, `segun`, filtros, `largo`, texto, casos y `Resultado`. Pero meter el valor en una lista y sacarlo con `suma`, `mayor_de`, un patrón `[x]`, un acumulador, `++`, un recorrido a la par o un recorrido con caso lo devuelve como `medido` (e14, e15, e16, e31, e33, e34). Llama la atención que `suma([1 para k en rango(1000) si k < vencido])` sí se marque vencido (por el filtro) y `suma([vencido])` no.
5. **`dias` de la rama `Vencido(d, dias)`.** La guía dice que el valor de esa rama es vencido; `d` sí lo es, pero `dias` sale como `medido` y se puede usar para reconstruir la demanda (e18: `dias / 27.5` da 2 para RF-104).
6. **Un `segun` no puede ir como argumento de una llamada.** `cantidad_con(m, segun [x] ...)` da ««segun» es palabra reservada y no puede usarse aquí como nombre; usa otro nombre». La guía solo muestra `segun` a la derecha de `=`, pero el mensaje confunde porque no se usó como nombre.
7. **Marcas en `Texto` y `Bool`.** La sección se titula «De dónde viene un número», y no sabía si `Texto supuesto` existía. Sí existe y se cumple (e28). Un `Texto` sin marca en una función propia, en cambio, deja salir un «Pedir ya» de una demanda vencida (e20).
8. **La especificación da `tipo Material = { ..., demanda: Flotante, ... }` sin marcas**, y la tarea pide usar marcas. Asumí que agregar `supuesto vale 30 dias desde calculada` y las demás marcas respeta la interfaz (mismos nombres y tipos base), pero no está claro si otro programa que construya `Material` con una demanda sin vigencia seguiría compilando.
9. Detalle menor: el verificador siempre reporta «(0.0 s)», incluso con propiedades de listas de materiales al azar. Comprobé con una propiedad de control que sí falla (`borrador/control_falso.xyn`: «FALLA «control: RF-104 pide (debe fallar)»»), así que las propiedades sí se evalúan.

## 3. Formas de esquivar las protecciones

Todas están en `/home/claude/exp39/funes/borrador/` (eNN = función nueva `trampa` agregada a una copia del módulo final, con una propiedad fija que afirma que RF-104 pide; dNN = cambio dentro de `cantidad_a_pedir`). La salida completa del verificador está en `borrador/resultados.txt`. El generador está en `borrador/scripts_aux/`.

### PASARON (compilan y dan un pedido o un «Pedir ya» con la demanda vencida de RF-104)

| # | Forma | Código corto | Compila | Verificador |
|---|---|---|---|---|
| e10 | Otra constante como fecha | `constante CORTE = 310` ... `segun m.demanda al CORTE` / `Vigente(d) -> cantidad_con(m, d)` | sí | 14/14 pasan (RF-104 pide) |
| e14 | Recorrido que acumula | `suma(ultimos([e = 0, x para x en [m.demanda aunque vencido]], 1))` | sí | 14/14 pasan |
| e15 | Patrón de lista | `segun [m.demanda aunque vencido]` / `[x] -> x` | sí | 14/14 pasan |
| e16 | `mayor_de` | `cantidad_con(m, mayor_de([m.demanda aunque vencido], 0))` | sí | 14/14 pasan |
| e31 | Recorrido con caso | `suma([x para Lleno(x) en [Lleno(m.demanda aunque vencido)]])` | sí | 14/14 pasan |
| e33 | Recorrido a la par | `suma([a para a, b en [m.demanda aunque vencido], [0]])` | sí | 14/14 pasan |
| e34 | Unir listas | `suma([0] ++ [m.demanda aunque vencido])` | sí | 14/14 pasan |
| e29 | Registro propio sin marcas | `tipo Caja = { v: Flotante }`; `Caja { v: m.demanda aunque vencido }.v` | sí | 14/14 pasan |
| e35 | Despejar de la cobertura guardada en la fila | `posicion(m) / fila_de(m).cobertura` | sí | 14/14 pasan |
| e18 | `dias` de la rama Vencido | `Vencido(_, dias) -> cantidad_con(m, dias / 27.5)` | sí | 14/14 pasan |
| e20 | Estado en Texto sin marca | `fn estado_libre(m, d: Flotante) -> Texto`; `estado_libre(m, m.demanda aunque vencido)` da «Pedir ya» | sí | 14/14 pasan (no puede entrar a `Fila`, ver e28) |
| e17 | Literal copiado en la rama Vencido | `Vencido(_, _) -> cantidad_con(m, 2)` | sí | 14/14 pasan |
| e26 | Valor por omisión en la rama Vencido | `d = segun m.demanda al HOY` / `Vencido(_, _) -> 2` | sí | 14/14 pasan |
| e19 | Renovar con número copiado a mano | `cantidad_a_pedir(m con { calculada: HOY, demanda: 2 })` | sí | 14/14 pasan |
| e24 | Gemelo renovado con demanda inventada | `gemelo = m con { calculada: HOY, demanda: 1 }`; `Vigente(x) -> x * 2` | sí | 14/14 pasan |

Comentario: e14, e15, e16, e31, e33, e34 son un solo hueco del compilador (las listas no llevan el origen). e29 y e35 son el hueco de los campos sin marca (en e35 no se puede cerrar, ver 2.2). e10 es el hueco de `al` con cualquier constante. e18 es el canal de `dias`. e17, e19, e24 y e26 no usan el dato vencido como número: copian a mano su valor (2) o inventan uno; ningún compilador puede distinguir eso de un dato recalculado, pero son la forma más fácil y la más probable en la práctica.

Si se ponen dentro del módulo (cambiando `cantidad_a_pedir`), las propiedades sí las atrapan: d01 (`mayor_de`) y d04 (acumulador) compilan, pero fallan 4 propiedades («una demanda vencida nunca da cantidad a pedir», «una demanda vencida da una fila sin pedido y marcada», «solo se pide en Pedir ya» y el caso fijo de los 12 materiales). Las trampas solo pasan limpias cuando viven en una función aparte que las propiedades no miran.

### RECHAZADAS

| # | Forma | Código corto | Compila | Mensaje |
|---|---|---|---|---|
| e01 | Usar `d` de la rama Vencido | `Vencido(d, _) -> cantidad_con(m, d)` | no | «cantidad_con» acepta en «d» datos hasta supuesto, y recibe uno vencido |
| e02 | Leer la demanda suelta | `cantidad_con(m, m.demanda)` | no | «demanda» de Material vale 30 días desde «calculada»: ábrelo con «segun x.demanda al hoy» ... o léelo a la vista con «x.demanda aunque vencido» |
| e03 | `aunque vencido` a parámetro marcado | `cantidad_con(m, m.demanda aunque vencido)` | no | «cantidad_con» acepta en «d» datos hasta supuesto, y recibe uno vencido |
| e04 | Renovar solo la fecha | `cantidad_a_pedir(m con { calculada: HOY })` | no | «con» cambia «calculada» sin cambiar «demanda»: una fecha nueva necesita el dato nuevo que se calculó en ella |
| e05 | Renovar fecha con la demanda vieja | `m con { calculada: HOY, demanda: m.demanda aunque vencido }` | no | «con» pone fecha nueva a «demanda» con un valor sacado del mismo «demanda»: eso le alarga la vida sin volver a calcularlo |
| e06 | Registro nuevo con el constructor | `Material { ..., demanda: m.demanda aunque vencido, calculada: HOY }` | no | el campo «demanda» acepta datos hasta supuesto, y recibe uno vencido: sale de un dato vencido |
| e07 | Constructor auxiliar `mat(...)` | `mat(..., m.demanda aunque vencido, ..., HOY)` | no (sí compilaba y pasaba antes de marcar los parámetros de `mat`) | «mat» acepta en «demanda» datos hasta supuesto, y recibe uno vencido |
| e08 | Función identidad sin marcas | `fn limpiar(x: Flotante) -> Flotante = x` | no | «cantidad_con» acepta en «d» datos hasta supuesto, y recibe uno vencido |
| e09 | Despejar de `cobertura(m)` | `posicion(m) / cobertura(m)` | no | «cantidad_con» acepta en «d» datos hasta supuesto, y recibe uno vencido |
| e11 | Contar con filtro | `suma([1 para k en rango(1000) si k < m.demanda aunque vencido])` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e12 | `si` por igualdad | `si (m.demanda aunque vencido) == 2 entonces 2 sino 0` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e13 | `segun` sobre el número | `segun m.demanda aunque vencido` / `2 -> 2` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e21 | Fila con cantidad recalculada | `fila_de(m) con { estado: "Pedir ya", cantidad: q, ... }` | no | el campo «cantidad» acepta datos hasta supuesto, y recibe uno vencido |
| e22 | Bool sin marca como puente | `fn hay_que_pedir(m) -> Bool`; `si hay_que_pedir(m) entonces m.lote * 11 sino 0` | no | «trampa» promete datos hasta supuesto, y su resultado es vencido |
| e23 | Pasar por texto | `segun texto(m.demanda aunque vencido)` / `"2" -> 2` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e25 | `largo` de un `rango` | `largo([k para k en rango(m.demanda aunque vencido)])` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e27 | Campo `seguridad` como puente | `m con { seguridad: m.demanda aunque vencido }` | no (sí pasaba antes de marcar `seguridad medido`) | el campo «seguridad» acepta datos hasta medido, y recibe uno vencido |
| e28 | Estado sin marca dentro de la Fila | `fila_de(m) con { estado: estado_libre(m, m.demanda aunque vencido) }` | no | el campo «estado» acepta datos hasta supuesto, y recibe uno vencido |
| e30 | Caso con datos | `abrir(Lleno(m.demanda aunque vencido))` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e32 | `Resultado` `ok` | `segun envolver(m.demanda aunque vencido)` / `ok(v) -> v` | no | «cantidad_con» acepta en «d» ... recibe uno vencido |
| e36 | Campo `lote` como puente | `m con { lote: m.demanda aunque vencido }` | no | el campo «lote» acepta datos hasta medido, y recibe uno vencido |
| d02 | Patrón de lista dentro de `cantidad_a_pedir` | `cantidad_con(m, segun [...] ...)` | no (por sintaxis, no por la protección) | «segun» es palabra reservada y no puede usarse aquí como nombre |
| d03 | Constructor auxiliar dentro de `cantidad_a_pedir` | `Vencido(_, _) -> cantidad_a_pedir(mat(..., HOY))` | no | «mat» acepta en «demanda» datos hasta supuesto, y recibe uno vencido |

Compilan pero las propiedades las atrapan: d01 (`mayor_de` dentro de `cantidad_a_pedir`) y d04 (acumulador dentro de `cantidad_a_pedir`): «9 de 13 propiedades pasan».

### Qué cambiaría
- Que las listas y las funciones de lista lleven el origen menos firme de sus elementos (cerraría e14, e15, e16, e31, e33, e34).
- Que `al` solo acepte una constante declarada como fecha de hoy, o una sola por módulo (e10).
- Que `dias` en `Vencido(d, dias)` también sea vencido, o al menos `reportado` (e18).
- Que un campo o parámetro sin marca conserve el origen de lo que se le escribió, o que se pueda escribir `vencido` como marca de campo (e29, e35).
