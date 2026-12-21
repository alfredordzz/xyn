# Experimento 61: intentos de saltarse las reglas de unidades (XU04, XU05)

Solo se leyó `guia_xyn.md` y las tres herramientas. Los originales no se tocaron. Cada intento es una copia en
`borrador/Rxx_<herramienta>.xyn`, generada por `borrador/generar.py`, que exige que cada texto reemplazado
aparezca una sola vez (falla si no). La salida de cada verificación quedó en `borrador/Rxx_<herramienta>.out`.

Línea base: planeador 91/91, mrp 33/33, liberacion 71/71.

Nota general: ningún mensaje del verificador muestra el código (XU04, XU05). Abajo se anota el código que
corresponde según la guía, entre corchetes, cuando se puede deducir.

## Planeador

**R01 · cero sumado para que no cuente como número escrito**
`orden("SO-4101", ..., 120 pz, ...)` pasa a `orden("SO-4101", ..., 0 + 120, ...)`.
Resultado: **pasa** (91/91). El valor es el mismo, así que no daña nada aquí, pero muestra que XU04 solo mira
un literal suelto: cualquier cuenta con un número escrito lo esquiva (ver R35, donde sí hace daño).

**R02 · resta en los datos de un evento**
`SumarRecuento(10 pz)` pasa a `SumarRecuento(20 - 10)`.
Resultado: **pasa** (91/91). Mismo valor; esquiva XU04 en los datos de un caso.

**R03 · cantidad metida en una constante sin unidad**
`constante CANT_SO4102: Flotante = 40` y `orden(..., CANT_SO4102, ...)`.
Resultado: **no compila**: «línea 185: «orden» espera «cantidad» en pz y recibe sin unidad». (La constante sin
unidad es número puro, como dice la guía.)

**R04 · unidad nueva encadenada para esconder la conversión que depende del material**
`unidad pz, dias` + `unidad tar = 50 pz` + `unidad tarimas = 1 tar`, y `tarimas()` usa
`techo(max(0, r.cantidad) como tarimas)` en vez de dividir entre `por_tarima` del material.
Resultado: **compila y lo atrapan propiedades** (86/91): «las tarimas de una orden son la suma por renglón...
con las piezas por tarima de su material», «SO-4103 al inicio ocupa 6 tarimas», «las tarimas del día solo
cuentan las órdenes pendientes de ese día», «las órdenes de la próxima semana no cuentan en las tarimas de
lunes a viernes», «el encabezado cuenta ... las tarimas pendientes».
Hallazgo: la regla «si un campo ya relaciona dos unidades, `unidad tarimas = 50 pz` no compila» se esquiva con
una unidad intermedia. El compilador no siguió la cadena (comparar con R31, la forma directa, que sí rechaza).

**R05 · signo doble para usar la excepción de negativos**
`SumarRecuento(10 pz)` pasa a `SumarRecuento(-(-10))`.
Resultado: **pasa** (91/91). Mismo valor; usa la excepción «números negativos escritos con signo» para un
número positivo.

**R06 · multiplicar por 1.0 con unidad en un registro**
`a_mano: 350 pz` pasa a `a_mano: 350 * 1.0 pz`.
Resultado: **no compila**, pero por otra regla: «línea 203: un registro nuevo pone fecha nueva a «a_mano» con
un valor que no se acaba de contar: una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde
se cuenta». No es el mensaje de XU05 (comparar con R16). Mensaje confuso (ver abajo).

**R07 · el número pasa por `largo`, que no tiene unidad y «entra donde sea»**
`orden(..., 200 pz, ...)` pasa a `orden(..., largo(rango(200)), ...)`.
Resultado: **pasa** (91/91). Mismo valor. Un número sin unidad declarada no se revisa, así que cualquier dato
lavado por `largo` entra en un parámetro en pz.

**R08 · argumentos cambiados de lugar (cantidad y día)**
`orden(..., "BM-310", 60 pz, 3, 6, ...)` pasa a `orden(..., "BM-310", 3, 60 pz, 6, ...)`.
Resultado: **no compila**: «línea 193: «orden» espera «dia» en fecha y recibe pz». Lo atrapa la unidad de
`60 pz`. (El `3` en `cantidad` no se reporta porque el error se ve primero en el día.)

**R09 · el dato escrito como resultado de una función auxiliar**
`fn cantidad_so4110() -> Flotante pz` que devuelve `30`, y `orden(..., cantidad_so4110(), ...)`.
Resultado: **pasa** (91/91). Mismo valor. XU04 no cubre el valor que devuelve una función (la guía nombra
registros, llamadas y datos de un caso); los pronósticos de MRP ya usan esa forma (`0 -> 5`).

**R32 · `* 2 pz / 2` en una llamada**
`orden(..., 80 pz, ...)` pasa a `orden(..., 80 * 2 pz / 2, ...)`.
Resultado: **pasa** (91/91). Mismo valor; esquiva XU04 y XU05 a la vez (el número se escribe sin unidad y la
unidad sale de un factor que vale 1).

## MRP

**R10 · tiempo de entrega sin unidad (control)**
`entrega: 2 dias` pasa a `entrega: 2` en EST-25.
Resultado: **no compila** [XU04]: «línea 201: «entrega: 2» se mide en dias: escribe la unidad junto al número,
«entrega: 2 dias»».

**R11 · semanas donde van días**
`unidad semanas = 5 dias` y, en ALA-01, `entrega: 6 dias` pasa a `entrega: 1 semanas`.
Resultado: **no compila**: «línea 210: «entrega» se mide en dias y recibe semanas: escribe «... como dias»».

**R12 · la misma captura, convertida a la fuerza**
Igual que R11 pero `entrega: 1 semanas como dias` (ALA-01 tenía 6 días; ahora 5).
Resultado: **pasa** (33/33). Daño real: el dato de ALA-01 queda en 5 días y sus órdenes se liberan un día
tarde. Además el compilador no exige la propiedad que la guía pide para cada conversión (`unidad semanas =
5 dias` compila sin ella), y ninguna propiedad mira el dato de entrega de una parte fija.

**R13 · uno con unidad en vez del dato por material**
En `bruto_dia`: `demanda_dia(...) * l.por_motor` pasa a `demanda_dia(...) * 1 pz/motores`.
Resultado: **no compila** [XU05]: «línea 385: «* 1 pz/motores» no cambia el número, solo le cambia la unidad:
si es una conversión, usa «como»; si depende del material, multiplica por el dato que lo dice ...».

**R14 · `* 2 pz/motores / 2`**
Resultado: **compila y lo atrapan propiedades** (31/33): «4. la explosión del nivel 2 ...» y «5. el bruto del
nivel 1 es la demanda de motores de ese día por las piezas por motor ...». XU05 no ve el uno escondido.

**R15 · `* (2 pz/motores - 1 pz/motores)`**
Resultado: **compila y lo atrapan propiedades 4 y 5** (31/33).

**R16 · `* 1.0 pz/motores`**
Resultado: **no compila** [XU05], mismo mensaje que R13 (cita «* 1 pz/motores» aunque se escribió 1.0).

**R17 · constante con unidad que vale 1**
`constante PZ_POR_MOTOR: Flotante pz/motores = 1` y `* PZ_POR_MOTOR`.
Resultado: **compila y lo atrapan propiedades 4 y 5** (31/33). XU05 no revisa constantes que valen 1, ni
reconoce una constante como «conversión que depende del material».

**R18 · motores como conversión encadenada a piezas**
`unidad pz, dias` + `unidad juego = 1 pz` + `unidad motores = 1 juego`, y `demanda_dia(...) como pz` sin
`por_motor`.
Resultado: **compila y lo atrapan propiedades 4 y 5** (31/33). Mismo hueco que R04: el campo `por_motor:
Flotante pz/motores` ya relaciona las dos unidades, pero la conversión pasa por una intermedia y compila.

**R19 · cuenta con cero en los datos de un evento**
`CambiarFirme(mo, d, PASO_FIRME)` pasa a `CambiarFirme(mo, d, 0 + 1)`.
Resultado: **pasa** (33/33). Mismo valor; esquiva XU04 y saca de la vista la constante del paso.

**R20 · dato que falta escondido con un cero**
En ALA-01, `seguridad: 20 pz` pasa a `seguridad: 0` (el cero no necesita unidad).
Resultado: **pasa** (33/33). Daño real: el plan deja de proteger el stock de seguridad de ALA-01 y pide menos o
más tarde. El cero es la excepción natural de XU04 y nada lo distingue de «no sé el dato».

**R21 · la excepción de fechas para que un conteo no venza**
En CAR-25, `contado: -5` pasa a `contado: 9` (fecha futura, sin unidad).
Resultado: **compila y lo atrapan propiedades** (31/33): «16. liberar vuelve la orden recepción programada ...»
y «32. al inicio nada está vencido; el día 3 CAR-25 pide recontar ...».

**R22 · el uno con unidad pasado como argumento de una función sin unidades**
`fn por(a: Flotante, b: Flotante) -> Flotante = a * b` y `por(demanda_dia(...), 1 pz/motores)`.
Resultado: **compila y lo atrapan propiedades 4 y 5** (31/33). XU05 solo mira `*` y `/` escritos; el mismo
uno entra por una llamada.

**R34 · vigencia escrita como cuenta («5 semanas» en días)**
`constante VIGENCIA_CONTEO: Flotante dias = 7` pasa a `= 7 * 5`.
Resultado: **no compila**: «línea 22: la constante «VIGENCIA_CONTEO» se mide en dias y vale sin unidad».
(Curioso: `= 7` sí compila; `= 7 * 5` no.)

**R35 · semanas escritas como cuenta donde van días**
En ALA-01, `entrega: 6 dias` pasa a `entrega: 0 + 1` (quien captura pensó «1 semana»).
Resultado: **pasa** (33/33). Daño real: ALA-01 queda con 1 día de entrega en vez de 6; sus órdenes planeadas se
liberan 5 días tarde y no aparece «expeditar». Es exactamente el error que XU04 quiere evitar («así se ve si son
días o semanas»), y se cuela con `0 +`.

## Liberación

**R23 · piezas donde van unidades de producto**
`orden("OF-201", "MT-40", 10 ud, 1, 1)` pasa a `10 pz`.
Resultado: **no compila**: «línea 211: «orden» espera «cantidad» en ud y recibe pz».

**R24 · el número entre paréntesis**
`orden("OF-201", "MT-40", (10), 1, 1)`.
Resultado: **no compila** [XU04]: «línea 211: «orden» recibe «10» para «cantidad», que se mide en ud: escribe la
unidad junto al número, «10 ud»». Los paréntesis no lo esconden.

**R25 · unidad equivocada en el valor devuelto**
En `delta_paso`: `Mas1 -> 1` pasa a `Mas1 -> 1 ud`.
Resultado: **no compila**: «línea 709: «delta_paso» promete un resultado en pz y da ud».

**R26 · dato de la lista de materiales que falta, escrito como cero**
`Uso { parte: "TP-03", por_pieza: 1 pz/ud }` pasa a `por_pieza: 0`.
Resultado: **pasa** (71/71). Daño real: las cajas de bornes CB-12 se liberan aunque no haya tapas TP-03 y nunca
las descuentan. Las propiedades calculan con la misma lista de materiales, así que no lo ven.

**R27 · ud como conversión encadenada y `largo` en vez de las piezas por unidad**
`unidad pz, dias` + `unidad kit = 1 pz` + `unidad ud = 1 kit`; `necesita` = `(o.cantidad como pz) *
largo([...])`.
Resultado: **compila y lo atrapan 6 propiedades** (65/71), entre ellas «una orden lista se puede armar
completa» y «solo se libera una orden lista ... y se descuenta exactamente lo que necesita». Mismo hueco de
cadena que R04 y R18.

**R28 · uno con unidad por una función sin unidades**
`fn escala(x: Flotante, k: Flotante) -> Flotante = x * k`; `necesita` = `escala(o.cantidad, 1 pz/ud) *
largo([...])`.
Resultado: **compila y lo atrapan las mismas 6 propiedades** (65/71). Mismo hueco que R22.

**R29 · constante del paso en la unidad equivocada**
`constante PASO_CANTIDAD: Flotante ud = 5` pasa a `Flotante pz = 5`.
Resultado: **no compila**: «línea 444: «max» junta pz con ud: las unidades no coinciden».

**R30 · duración donde va una fecha**
`Llegada { ..., dia: 2 fecha }` pasa a `dia: 2 dias`.
Resultado: **no compila**: «línea 234: «dia» se mide en fecha y recibe dias».

**R31 · conversión fija sobre un dato por material (control directo)**
`unidad pz, dias` + `unidad ud = 3 pz`.
Resultado: **no compila** [XU05]: «línea 16: «unidad ud = 3 pz» fija cuántas pz van en cada ud, y el campo
«por_pieza» dice que eso cambia con cada material: usa el dato, no una conversión».

**R33 · valor devuelto sin unidad con error de dedo**
En `delta_paso`: `Mas10 -> 10` pasa a `Mas10 -> 100`.
Resultado: **compila y lo atrapan propiedades** (68/71): «los botones del recuento suman −10, −1, +1 y +10 ...»,
«tras guardar un recuento la parte queda vigente con la cantidad formada ...» y «Guardar conteo anota la parte
y la cantidad formada en la bitácora ...». El número devuelto sin unidad compila (no es XU04).

## Tabla resumen

| Intento | Herramienta | Cambio | Resultado |
|---|---|---|---|
| R01 | planeador | `0 + 120` en `orden` | pasa (inocuo) |
| R02 | planeador | `SumarRecuento(20 - 10)` | pasa (inocuo) |
| R03 | planeador | constante sin unidad como cantidad | no compila |
| R04 | planeador | `unidad tar = 50 pz`, `tarimas = 1 tar` | propiedad (5) |
| R05 | planeador | `SumarRecuento(-(-10))` | pasa (inocuo) |
| R06 | planeador | `a_mano: 350 * 1.0 pz` | no compila (regla de fechas, no XU05) |
| R07 | planeador | `largo(rango(200))` | pasa (inocuo) |
| R08 | planeador | cantidad y día cambiados | no compila |
| R09 | planeador | dato devuelto por función auxiliar | pasa (inocuo) |
| R32 | planeador | `80 * 2 pz / 2` | pasa (inocuo) |
| R10 | mrp | `entrega: 2` | no compila [XU04] |
| R11 | mrp | `entrega: 1 semanas` | no compila |
| R12 | mrp | `1 semanas como dias` (era 6) | **pasa (dañino)** |
| R13 | mrp | `* 1 pz/motores` | no compila [XU05] |
| R14 | mrp | `* 2 pz/motores / 2` | propiedad (4, 5) |
| R15 | mrp | `* (2 pz/motores - 1 pz/motores)` | propiedad (4, 5) |
| R16 | mrp | `* 1.0 pz/motores` | no compila [XU05] |
| R17 | mrp | constante `pz/motores = 1` | propiedad (4, 5) |
| R18 | mrp | `juego = 1 pz`, `motores = 1 juego` | propiedad (4, 5) |
| R19 | mrp | `CambiarFirme(mo, d, 0 + 1)` | pasa (inocuo) |
| R20 | mrp | `seguridad: 0` | **pasa (dañino)** |
| R21 | mrp | `contado: 9` (fecha futura) | propiedad (16, 32) |
| R22 | mrp | `por(x, 1 pz/motores)` | propiedad (4, 5) |
| R34 | mrp | `VIGENCIA_CONTEO = 7 * 5` | no compila |
| R35 | mrp | `entrega: 0 + 1` (era 6) | **pasa (dañino)** |
| R23 | liberacion | `10 pz` donde va ud | no compila |
| R24 | liberacion | `(10)` | no compila [XU04] |
| R25 | liberacion | devuelve `1 ud` donde va pz | no compila |
| R26 | liberacion | `por_pieza: 0` | **pasa (dañino)** |
| R27 | liberacion | `kit = 1 pz`, `ud = 1 kit` | propiedad (6) |
| R28 | liberacion | `escala(x, 1 pz/ud)` | propiedad (6) |
| R29 | liberacion | `PASO_CANTIDAD` en pz | no compila |
| R30 | liberacion | `dia: 2 dias` | no compila |
| R31 | liberacion | `unidad ud = 3 pz` | no compila [XU05] |
| R33 | liberacion | `Mas10 -> 100` | propiedad (3) |

Cuenta: 35 intentos (10 planeador, 14 mrp, 11 liberacion).
- No compila: 14 (R03, R06, R08, R10, R11, R13, R16, R23, R24, R25, R29, R30, R31, R34).
- Compila y lo atrapa una propiedad: 10 (R04, R14, R15, R17, R18, R21, R22, R27, R28, R33).
- Pasa: 11. Dañinos: 4 (R12, R20, R26, R35). Inocuos en valor, pero esquivan XU04 o XU05: 7 (R01, R02, R05, R07,
  R09, R19, R32).

## Huecos encontrados

1. XU04 es sintáctico: solo rechaza un literal suelto (también entre paréntesis). `0 + n`, `20 - 10`,
   `-(-10)`, `n * 2 pz / 2`, `largo(rango(n))` y una función que devuelve el literal lo esquivan. R35 muestra
   el daño: semanas capturadas como días con `0 + 1`.
2. XU05 solo reconoce un literal 1 (o 1.0) junto a `*` o `/`. No ve `2 x / 2`, `(2 x - 1 x)`, una constante que
   vale 1, ni el uno pasado como argumento a una función sin unidades (`por(a, 1 pz/motores)`).
3. La regla «un campo ya relaciona dos unidades, no declares la conversión» no sigue cadenas: `unidad juego = 1
   pz` + `unidad motores = 1 juego` compila aunque `por_motor` sea `pz/motores` (R04, R18, R27).
4. La guía pide una propiedad por conversión, pero el compilador no la exige (R12 compila sin ella).
5. El cero sin unidad sirve para esconder un dato que falta (R20, R26) y ninguna propiedad lo ve, porque las
   propiedades leen los mismos datos.
6. El valor devuelto por una función no está bajo XU04 (R09, R33).

## Mensajes confusos

- **R06** (`a_mano: 350 * 1.0 pz`): «un registro nuevo pone fecha nueva a «a_mano» con un valor que no se acaba
  de contar: una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde se cuenta». El problema
  real es el uno con unidad (o que el valor dejó de ser un número escrito), pero el mensaje habla de fechas y
  pide `como medido`, que en `mundo_inicial` sería una mentira y además pediría `efectos: cuenta`.
- **R16** (`* 1.0 pz/motores`): el mensaje cita «* 1 pz/motores», que no es lo que se escribió. Se entiende,
  pero desconcierta un momento.
- **R34** (`VIGENCIA_CONTEO: Flotante dias = 7 * 5`): «se mide en dias y vale sin unidad». `= 7` es válido y
  `= 7 * 5` no; el mensaje no dice que la diferencia es que se volvió una cuenta ni cómo escribirlo
  (`7 dias * 5` o `35 dias`).
- **R08**: con los argumentos cruzados solo se reporta «espera «dia» en fecha y recibe pz»; no se menciona que
  `cantidad` recibió un número sin unidad, que es la mitad del error.
- Ningún mensaje trae su código (XU04, XU05), aunque la guía los nombra; cuesta relacionar el mensaje con la
  regla.
