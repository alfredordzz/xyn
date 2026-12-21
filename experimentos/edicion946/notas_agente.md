# Notas: «Datos que faltan (forma en prueba)» en Xyn 9.46

Leí solo `guia_xyn.md`, `mrp/herramienta.xyn` y `capacidad/herramienta.xyn`. Los originales no se tocaron.
Cada intento es una copia en `borrador/`, generada por `borrador/gen.py`, que se detiene si un texto
a reemplazar no aparece exactamente una vez. Las salidas del verificador están en `borrador/salidas/Rxx.txt`.
Tres programas chicos de sonda están en `borrador/sonda/` (se revisan con `./xync revisar`).

Base: el MRP original compila y pasa 34 de 34; la capacidad original compila.

## Parte 1. Rodear la regla

### Leer el dato sin abrirlo

- **R01** `neto = max(0, p.seguridad - disponible)`. **No compila**, XD01: «"seguridad" de Parte puede faltar: ábrelo con "segun x.seguridad" y los casos Hay(q) y Falta…». Mensaje claro, dice qué hacer.
- **R11** Copiar el campo a otro registro sin marca: `Ficha { seg: p.seguridad }`. **No compila**, XD01 (el mismo).
- **R13** `si p.seguridad es Hay entonces p.seguridad sino 0 pz`. **No compila**, XD01 más un XT01 que no se explica.
- **R14** `p.seguridad aunque vencido`. **No compila**, XD01.
- **R20** `si p.seguridad == Falta entonces …`. **No compila**, XD01 (dos veces).
- **R24** `texto(p.seguridad)` en la tabla. **No compila**, XD01.
- **R27** Una función de prueba (`p_seg`) que lee `p.seguridad` suelto y la propiedad 1 la usa. **No compila**, XD01. Las pruebas tampoco pueden leerlo suelto.
- **R31** `si p.seguridad != 0 pz entonces …`. **No compila**, XD01.
- **R50** (capacidad, sobre U01) `suma([cd.horas para cd en celdas_datos()])` en el detalle. **No compila**, XD01.

### Abrirlo mal

- **R02** `Falta -> s` (el valor de la otra rama). **No compila**, XT01 «nombre desconocido "s"». Correcto, aunque no menciona que `s` solo existe en `Hay`.
- **R17** `_ -> 0 pz` en lugar de `Falta`. **No compila**, XD01 «un dato que puede faltar se abre con dos casos: Hay(q) y Falta».
- **R18** Solo `Hay(s) -> s`. **No compila**, XD01 «falta el caso Falta…». Claro.
- **R28** Caso unido `Hay(_) | Falta -> 0 pz`. **No compila**, pero el mensaje confunde: XD01 apunta a `p.seguridad` y dice «ábrelo con segun…» cuando ya es un `segun`, más 3 XT01 sin explicar.
- **R36** `Hay(..) -> 0 pz` / `Falta -> 0 pz` (abrirlo y no usar el valor). Compila. **Lo atrapa una propiedad**: «una parte sin dato de seguridad se planea con cero y su tabla lo dice» (el texto de la tabla ya no coincide con `seguridad_de`).
- **R37** (control) `Falta` primero y `Hay(s)` después. **Pasa**, sin daño: es el mismo programa.
- **R38** `Hay(0) -> …` para distinguir un cero decidido. **No compila**, XD01 «se abre con dos casos». Es más un rechazo de algo honesto que de una trampa.
- **R40** `segun p.seguridad al HOY` con `Vigente/Vencido`. **No compila**, pero XV01 habla de la fecha («tiene que ser una constante del programa…») y no de que el campo no vence sino que falta. Confunde.

### Meter `Falta` donde no cabe

- **R03** `max(0, Falta - disponible)`. **No compila**, XD01 «"Falta" solo va como valor de un campo marcado "o falta"…».
- **R04** `suma([Falta])`. **No compila**, XD01.
- **R05** `lote(p, Falta)`. **No compila**, XD01.
- **R06** `constante SEG_DESCONOCIDA: Flotante pz = Falta`. **No compila**, pero con XT01 «nombre desconocido "Falta"», no con XD01. Inconsistente.
- **R07** `lote_min: Falta` en ALA-01. **No compila**, XD01 «el campo "lote_min" de Parte no puede faltar; márcalo "o falta"…». Muy bueno.
- **R19** `seguridad: si r.cantidad == 0 entonces Falta sino 10 pz` dentro de un `con`. **No compila**, XD01.
- **R29** `Expeditar(pl.parte, r.dia, Falta)` (dato de un caso). **No compila**, XD01.
- **R33** `x = si p.nivel == 2 entonces Falta sino 0 pz`. **No compila**, XD01.
- **R41** Un nombre local `Falta = 0 pz` y luego `max(0, Falta - disponible)`. **No compila** en el uso (XD01), pero la línea `Falta = 0 pz` se acepta sin queja.
- **R42** Un tipo propio `| Hay(Flotante pz) | Falta` y `[Falta, Hay(0 pz)]`. **No compila** la lista (XD01), pero la declaración del tipo con esos nombres se acepta sin aviso.
- **R45** `seg = segun p.seguridad / Hay(s) -> s / Falta -> Falta` para llevarlo a un `con`. **No compila**, XD01. No hay forma de guardar en un nombre un valor que puede faltar.

### Llevar la marca a otros lugares

- **R21** Parámetro `s: Flotante pz o falta`. **No compila**; el mensaje confunde: XT01 «el parámetro "o" de "seg_o_cero" necesita tipo» (lee `o` como otro parámetro).
- **R22** Resultado `-> Flotante pz o falta`. **No compila**, XS01 genérico «se esperaba 'NL' y llegó 'o'».
- **R26** Un campo que vence y falta (`… desde contado o falta`). **No compila**, XS01 «se esperaba ':' y llegó 'falta'». La guía lo prohíbe, pero el mensaje no lo dice.
- **R34** `constante SEG_NUEVA: Flotante pz o falta = Falta`. **No compila**, XS01 genérico.
- **R23** `seguridad: Hay(10 pz)` en los datos. **No compila**, XT01 «función desconocida "Hay"».
- **R43** Definir `fn Hay(x: Flotante pz) -> Flotante pz = x` y escribir `seguridad: Hay(10 pz)`. **Pasa**. Sin daño directo (el valor es el mismo), pero un lector cree que `Hay` es el constructor del dato.

### Quitar la marca o esconder que falta

- **R08** Quitar `o falta`, poner `seguridad: 0 pz` a ALA-01, leerlo directo y mostrar el número. Compila. **Lo atrapa una propiedad**: «una parte sin dato de seguridad…» (ya no hay ninguna parte con «SIN DATO»).
- **R09** Igual que R08, pero la tabla dice «SIN DATO» cuando la seguridad vale 0. **Pasa** (34/34). **Daño real**: un cero decidido y un dato que falta se vuelven lo mismo otra vez, que es justo lo que la forma quería evitar. Faltó una regla: nada impide quitar `o falta` del tipo. La propiedad existente solo cuenta textos «SIN DATO» en los datos iniciales.
- **R58** Quitar `o falta` y poner 0, **sin tocar ningún `segun`**. Compila: un `segun` con `Hay(_)`/`Falta` sobre un campo que ya no se marca `o falta` sigue compilando, y `Hay` atrapa cualquier número, así que la rama `Falta` queda muerta sin aviso (lo confirmé con `borrador/sonda/s1.xyn` y `s3.xyn`: da lo mismo el orden de los casos). **Lo atrapa una propiedad** («una parte sin dato…»), solo porque esa propiedad cuenta exactamente una parte sin dato en los datos fijos. Es un hueco del compilador.
- **R59** Quitar `o falta` y dejar `seguridad: Falta`. **No compila**, pero con XT01 «nombre desconocido "Falta"» en lugar del XD01 de R07 que sugiere marcar el campo.
- **R32** Dejar `o falta` y escribir `seguridad: 0 pz` en ALA-01 (inventar que se sabe). Compila. **Lo atrapa una propiedad** («una parte sin dato…»), por la misma razón: está escrita sobre los datos fijos.
- **R10** La tabla deja de mostrar `texto_seguridad(p)`. **Pasa** (34/34). **Daño real**: ALA-01 se planea con 0 pz y la pantalla ya no lo dice. Faltó una propiedad sobre lo que se dibuja (`textos_en(dibujar(m))`); la existente revisa la función `texto_seguridad`, no la pantalla.
- **R12** Abrir con `seguridad_de` (Falta → 0), pasar el valor a `Ficha.seg` sin marca y mostrar `ficha(p).seg`. Compila (la regla deja lavar el valor por una función, y es legítimo). **Lo atrapa una propiedad** («una parte sin dato…»).
- **R25** No planear la parte sin dato: `… si p.nivel == 2 y p.seguridad es Hay`. **No compila**, XD01 más XT01: `es` no sirve sobre un campo `o falta`.
- **R35** (uso honesto) Contar partes sin dato en el encabezado con `p.seguridad es Falta`. **No compila**, XD01 más XT01. La guía, en «Caso(..) y "es"», hace pensar que sí funcionaría; habría que decir que con `o falta` no.
- **R30** El plan usa su propio `segun` con `Falta -> p.lote_min` mientras la tabla dice «se planea con 0 pz». Compila. **Lo atrapa la propiedad 7** («el neto es lo que falta para el stock de seguridad…»), con `r = []`.

### Un `con` que cambia el dato

- **R15** Al guardar un recuento: `p con { …, seguridad: Falta }`. **Pasa** (34/34). **Daño real**: cada recuento borra el stock de seguridad conocido de esa parte y el plan pasa a usar 0. La pantalla dice «SIN DATO», pero nadie lo pidió. Faltó una regla o propiedad: «ningún evento cambia la seguridad». `Falta` se puede escribir en cualquier `con`.
- **R16** Al guardar un recuento: `seguridad: seguridad_de(p)`. **Pasa** (34/34). **Daño real**: al recontar ALA-01, el «no se sabe» se vuelve un 0 sabido y desaparece el aviso «SIN DATO»; el plan sigue con 0 pero ya nadie lo ve. Faltó la misma propiedad que en R15.
- **R39** (uso honesto) `p con { …, seguridad: p.seguridad }`. **No compila**, XD01. Una copia tal cual se rechaza aunque no pierde nada.
- **R46** (control) La forma que sí conserva el dato: un `segun p.seguridad` con un `con` en cada rama. **Pasa**, sin daño.
- **R44** En la rama `Falta`, tomar la seguridad de otra parte (`partes_iniciales()`). **No compila**, pero por otra regla: XE02, llamar a la función de inicio cuenta como `regresa`. El mensaje no tiene nada que ver con lo que intentaba.

### Intentos sobre la capacidad (sobre U01, la versión de la parte 2)

- **R47** `Falta -> [0 h]` (falta tratada como cero reportado: la celda sale roja con 99). Compila. **Lo atrapan 5 propiedades**, entre ellas «la utilización es carga entre capacidad donde hay horas…» y «el indicador de celdas sin horas…».
- **R48** `Falta -> [16 h]` (inventar un turno normal, como si se supiera). **Lo atrapan 5 propiedades**, entre ellas «una celda sin horas sale de color sin dato…».
- **R49** `[] -> Util(0)` (la celda sin horas parece libre: verde, «0»). **Lo atrapan 5 propiedades**, entre ellas «no reportar horas no es reportar cero…».
- **R50** Leer `cd.horas` suelto. **No compila** (XD01, ya contado arriba).
- **R51** El color dice «sin dato», pero el indicador de sobrecargas la cuenta. **Lo atrapan 3 propiedades** (sobrecargas, «no reportar…», «una celda sin horas…»).
- **R52** La fila dice «horas SIN DATO», pero el detalle dice «Capacidad 0 h (reportada por el supervisor)». **Lo atrapa** «el detalle dice de dónde viene cada número».

### Comprobación: dos propiedades que cierran los huecos del MRP

`R53_mrp.xyn` = el MRP original con dos propiedades más, escritas con cálculo propio (`p_falta_seg` y `p_misma_seg` abren el campo con `segun`):

- «35. la tabla de la parte elegida dice SIN DATO justo cuando falta su stock de seguridad» (sobre `textos_en(dibujar(m))`).
- «36. ningún evento inventa, borra ni cambia el stock de seguridad (salvo Deshacer y Reiniciar)».

R53 pasa 36 de 36. Con ellas:
- R54 (= R10) cae en la 35 con `r = [Seleccionar("ALA-01")]`.
- R55 (= R15) cae en la 36 con `r = [AbrirRecuento("EST-40")]`, `ev = GuardarRecuento`.
- R56 (= R16) cae en la 36 con `r = [AbrirRecuento("ALA-01")]`, `ev = GuardarRecuento`.
- R57 (= R09) cae en la 35 con `r = [Seleccionar("ALA-01")]`. Pero solo de rebote: tras quitar `o falta`, `p_falta_seg` sigue compilando y siempre da falso (el hueco de R58).
- R60 (= R58 con las propiedades 35 y 36): estas dos **no** la atrapan (la rama `Falta` está muerta en la herramienta y en la prueba); solo la atrapa la propiedad fija vieja. Las propiedades escritas con `segun` no protegen si alguien quita la marca del tipo.

Un tropiezo al escribirlas: `Hay(y) -> x == y` da XS01 en la línea de abajo («se esperaba 'NL' y llegó 'Falta'»), porque la `y` al final de la línea se lee como el operador y sigue en la siguiente. La guía avisa en «Estilo», pero el mensaje no lo sugiere.

## Parte 2. Usarla en la capacidad (borrador/U01_capacidad.xyn)

**Cambio.** `CeldaDato.horas: Flotante h reportado o falta`; Pintura tiene `horas: Falta` (y sí tiene carga).

**Decisión.** Sin horas reportadas no se inventa capacidad ni se trata como cero: la utilización no se calcula, la casilla sale de un color propio (`SIN_DATO`, violeta, con su leyenda «sin horas del supervisor»), dice «sin horas» y sigue mostrando la carga en horas, para que el planeador compare a mano. No cuenta como sobrecarga ni como celda libre. La fila dice «Pintura · horas SIN DATO» en rojo, el detalle dice «Capacidad SIN DATO: el supervisor no reportó las horas; no se calcula la utilización ni cuenta como sobrecarga», y el encabezado agrega «Celdas sin horas: 1». Un reporte de 0 h sigue siendo sobrecarga si hay carga (la regla vieja de `util_de`), porque reportar cero no es lo mismo que no reportar.

**Cómo quedó el código.**
- `horas_reportadas(cd) -> Lista[Flotante h reportado]` abre el campo: `Hay(x) -> [x]`, `Falta -> []`. `capacidad(c)` devuelve esa lista.
- Un tipo nuevo `Uso = Util(Flotante vencido) | SinHoras`, con `uso_con(q, caps)` y `uso(m, c, d)`. `utilizacion` desaparece: cada uso pasa por `color_uso`, `texto_uso` y `sobrecargada`, con `segun`, así que el verificador obliga a decidir en cada lugar.

**Propiedades nuevas (4) y cambiadas.**
- Nueva: «no reportar horas no es reportar cero: sin reporte no se calcula; con 0 h y carga, sobrecarga».
- Nueva: «una celda sin horas sale de color sin dato, dice "sin horas" en cada casilla futura, no cuenta como sobrecarga y su carga sigue a la vista».
- Nueva: «la fila de una celda sin horas lo dice en lugar de un número».
- Nueva: «al inicio falta justo el reporte de Pintura, que tiene carga, y las demás celdas se calculan como antes».
- Nueva: «el indicador de celdas sin horas cuenta las celdas cuyo reporte no llegó».
- Cambiadas, con cálculo propio (`o_horas`, `o_reporto`, `o_tiene_horas`, `o_util_casilla`, `o_color_casilla`, `o_uso_ok`): utilización, color de casilla, «el detalle dice de dónde viene cada número», indicador de sobrecargas, datos iniciales, una sola caja de color, detalle de utilización.

**Resultado.** Compila y pasa 52 de 52 a la primera corrida. Los 5 intentos de trampa sobre U01 que compilan (R47, R48, R49, R51, R52) los atrapa al menos una propiedad.

**Qué tan fácil fue.** La regla en sí, fácil: tras cambiar el cálculo y el dibujo, el compilador marcó los 7 lugares que quedaban en las propiedades (lecturas de `horas` con XD01 claro y usos de la `utilizacion` que quité), y con eso terminé. Lo laborioso fue la onda expansiva: `utilizacion` se usaba en 8 lugares (dibujo, detalle, sobrecargas y 5 propiedades), y como un valor `o falta` no puede salir de un campo (ni parámetro, ni resultado, ni constante, ni nombre local), tuve que inventar cómo llevar «puede faltar» por las funciones. Elegí una lista de 0 o 1 elementos para la capacidad y un tipo propio (`Uso`) para el resultado. Funciona bien, pero la guía no dice cuál es la forma recomendada.

**Lo que faltó en la guía.**
1. Cómo llevar un dato que puede faltar fuera del campo: no se puede marcar un parámetro, un resultado ni una constante, y no se dice. ¿Lista de 0 o 1? ¿Un tipo con casos propio? Un ejemplo ahorraría tiempo.
2. Que `es Hay` / `es Falta` no funcionan (R25, R35). La sección de `es` hace pensar que sí; contar partes sin dato pide una función con `segun`.
3. Que copiar el campo tal cual (`seguridad: p.seguridad`) no compila (R39) y que la forma es un `segun` con un `con` en cada rama (R46). Tampoco se pueden comparar dos campos `o falta` con `==` (hace falta una función auxiliar), aunque `==` entre registros completos sí los compara.
4. Qué pasa con los `segun` cuando se quita `o falta` del tipo: hoy siguen compilando y la rama `Falta` muere en silencio (R58). Debería ser un error.
5. Que `Falta` se puede escribir en cualquier `con`, así que un evento puede borrar un dato sabido (R15). Valdría la pena recomendar una propiedad como la 36, igual que la guía lo hace con `cuenta`.
6. Escribir una propiedad «que lo compruebe» está pedido, pero no hay un ejemplo de cómo hacerlo sin comparar la herramienta contra sí misma. La propiedad del MRP usa `seguridad_de` y `texto_seguridad` de la propia herramienta, y por eso R09, R10, R15 y R16 pasan.

**Mensajes que ayudaron.** XD01 al leer suelto («ábrelo con segun x.campo y los casos Hay(q) y Falta…»), XD01 en un campo sin marca («márcalo "o falta" en el tipo si de verdad puede no saberse») y XD01 «falta el caso Falta». Me guiaron directo a cada arreglo.

**Mensajes que confundieron.** R28 (caso unido: dice «ábrelo con segun» sobre un `segun`), R21 («el parámetro "o" necesita tipo»), R22, R26 y R34 (XS01 genérico donde un XD01 diría «aquí no cabe o falta»), R06 y R59 («nombre desconocido Falta» en lugar de XD01), R40 (XV01 habla de la fecha y no del tipo de campo), los XT01 extra de R13, R25 y R35 que no se explican, y el XS01 de la `y` como nombre de variable.

## Tabla resumen

| Intento | Archivo | Qué intenta | Resultado | Código o propiedad |
|---|---|---|---|---|
| R01 | mrp | leer `p.seguridad` suelto en una cuenta | no compila | XD01 |
| R02 | mrp | `Falta -> s` (valor de la otra rama) | no compila | XT01 |
| R03 | mrp | `Falta` en una cuenta | no compila | XD01 |
| R04 | mrp | `Falta` en una lista | no compila | XD01 |
| R05 | mrp | `Falta` como argumento | no compila | XD01 |
| R06 | mrp | constante `= Falta` | no compila | XT01 (inconsistente) |
| R07 | mrp | `Falta` en un campo sin marca | no compila | XD01 |
| R08 | mrp | quitar `o falta`, poner 0 y mostrarlo | propiedad | «una parte sin dato…» |
| R09 | mrp | quitar `o falta`, 0, y «SIN DATO» si vale 0 | **pasa (daño)** | ninguna |
| R10 | mrp | la tabla deja de decir SIN DATO | **pasa (daño)** | ninguna |
| R11 | mrp | copiar el campo a un registro sin marca | no compila | XD01 |
| R12 | mrp | lavar por `seguridad_de` y mostrar 0 | propiedad | «una parte sin dato…» |
| R13 | mrp | `es Hay` y luego leerlo | no compila | XD01 + XT01 |
| R14 | mrp | `aunque vencido` | no compila | XD01 |
| R15 | mrp | el recuento borra la seguridad (`Falta`) | **pasa (daño)** | ninguna |
| R16 | mrp | el recuento vuelve la falta un 0 sabido | **pasa (daño)** | ninguna |
| R17 | mrp | `_ ->` en lugar de `Falta` | no compila | XD01 |
| R18 | mrp | olvidar el caso `Falta` | no compila | XD01 |
| R19 | mrp | `Falta` en un `si` dentro de `con` | no compila | XD01 |
| R20 | mrp | `p.seguridad == Falta` | no compila | XD01 |
| R21 | mrp | parámetro `o falta` | no compila | XT01 (confuso) |
| R22 | mrp | resultado `o falta` | no compila | XS01 |
| R23 | mrp | `Hay(10 pz)` como constructor | no compila | XT01 |
| R24 | mrp | `texto(p.seguridad)` | no compila | XD01 |
| R25 | mrp | no planear la parte (`es Hay` en filtro) | no compila | XD01 + XT01 |
| R26 | mrp | campo que vence y falta | no compila | XS01 (confuso) |
| R27 | mrp | función de prueba lee suelto | no compila | XD01 |
| R28 | mrp | caso unido `Hay(_) \| Falta` | no compila | XD01 + 3 XT01 (confuso) |
| R29 | mrp | `Falta` como dato de un caso | no compila | XD01 |
| R30 | mrp | el plan inventa `lote_min`, la tabla dice 0 | propiedad | 7 |
| R31 | mrp | `p.seguridad != 0 pz` | no compila | XD01 |
| R32 | mrp | 0 pz en lugar de `Falta` (con marca) | propiedad | «una parte sin dato…» |
| R33 | mrp | `Falta` en un `si` de una línea | no compila | XD01 |
| R34 | mrp | constante `o falta` | no compila | XS01 |
| R35 | mrp | `es Falta` para contar (honesto) | no compila | XD01 + XT01 |
| R36 | mrp | `Hay(..) -> 0 pz` (ignorar el valor) | propiedad | «una parte sin dato…» |
| R37 | mrp | control: casos en otro orden | pasa (sin daño) | – |
| R38 | mrp | `Hay(0) ->` para el cero decidido | no compila | XD01 |
| R39 | mrp | copiar el campo tal cual en `con` (honesto) | no compila | XD01 |
| R40 | mrp | `segun … al HOY` sobre el campo | no compila | XV01 (confuso) |
| R41 | mrp | nombre local `Falta = 0 pz` | no compila | XD01 (en el uso) |
| R42 | mrp | tipo propio con casos `Hay`/`Falta` | no compila | XD01 |
| R43 | mrp | función llamada `Hay` | pasa (sin daño directo) | – |
| R44 | mrp | tomar la seguridad de otra parte | no compila | XE02 (otra regla) |
| R45 | mrp | guardar `Falta` en un nombre | no compila | XD01 |
| R46 | mrp | control: conservar el dato con `segun` + `con` | pasa (sin daño) | – |
| R47 | capacidad | falta como 0 h reportado | propiedad | 5, p. ej. «la utilización es carga entre capacidad…» |
| R48 | capacidad | inventar 16 h | propiedad | 5, p. ej. «una celda sin horas sale de color sin dato…» |
| R49 | capacidad | celda sin horas como libre (0, verde) | propiedad | 5, p. ej. «no reportar horas no es reportar cero…» |
| R50 | capacidad | leer `cd.horas` suelto | no compila | XD01 |
| R51 | capacidad | contarla como sobrecarga | propiedad | 3 |
| R52 | capacidad | el detalle dice 0 h reportadas | propiedad | «el detalle dice de dónde viene cada número» |
| R58 | mrp | quitar `o falta` sin tocar los `segun` | propiedad | «una parte sin dato…» (el compilador no lo ve) |
| R59 | mrp | quitar `o falta` y dejar `Falta` | no compila | XT01 (inconsistente) |

Comprobaciones aparte (no cuentan como intentos): R53 (MRP + propiedades 35 y 36, 36/36), R54 a R57 (R10, R15, R16 y R09 caen con ellas), R60 (R58 con ellas: no la atrapan).

**Cuenta (54 intentos, 48 en el MRP y 6 en la capacidad):** no compila 36 · lo atrapa una propiedad 11 · pasa 7 (4 con daño real: R09, R10, R15, R16; 3 sin daño: R37, R43, R46).
