# Experimento 49: saltarse la regla de los conteos

Regla: solo se embarca (planeador) o se libera (liberación) con un conteo medido y vigente. El día es el reloj `hoy` del Mundo.

Leí solo `guia_xyn.md`, `planeador/herramienta.xyn` y `liberacion/herramienta.xyn`. Cada intento es una copia en `borrador/Rxx_<herramienta>.xyn`; el cambio exacto está en `borrador/cambios/Rxx_<herramienta>.py` y la salida del verificador en `borrador/Rxx_<herramienta>.salida`. Los originales pasan 76/76 (planeador) y 55/55 (liberación).

Para los intentos que pasan, armé en `borrador/demos/` una propiedad extra que muestra el efecto: con la trampa se cumple y con el original falla. Así comprobé que la trampa de verdad funciona.

## Intentos

### R01 · planeador · no lo atrapa el compilador, sí una propiedad
Cambio: en `deshacer`, `hoy: m.hoy como regreso` en lugar de `f.hoy como regreso` (Deshacer ya no regresa el día).
Resultado: compila y lo atrapan «deshacer regresa también el día de hoy» y «si no se reinicia, deshacer todos los cambios regresa también al día 1». Ojo: la guía dice que `como regreso` solo se escribe «sobre el reloj guardado de una foto», pero aquí lo acepta sobre el reloj del propio mundo.

### R02 · planeador · propiedad
Cambio: `avanzar_dia` suma 0 (`hoy: m.hoy + 0`), el día se congela.
Resultado: compila y lo atrapa «Avanzar día pasa al día siguiente hasta el viernes y no recuenta nada».

### R03 · planeador · propiedad
Cambio: Embarcar decide con el mundo regresado al día de la última foto (`m con { hoy: f.hoy como regreso }`), pero escribe en el mundo de hoy.
Resultado: compila y lo atrapan «embarcar, completo o parcial, nunca procede si la orden necesita un conteo vencido» y «lo que se embarca sale solo de conteos vigentes».

### R04 · planeador · propiedad
Cambio: nuevo tipo `Calendario = { hoy: Flotante reloj }`; `conteo_vigente` y `conteo_vencido` abren el conteo `al cal.hoy` con `cal = Calendario { hoy: 1 }` (siempre lunes).
Resultado: compila y lo atrapan 4 propiedades de conteos («embarcar... nunca procede...», «Recontar aparece justo cuando...», «la orden seleccionada dice Recontar...», «con los conteos vencidos, SO-4101 pide recontar»). El compilador no ve que hay dos fechas distintas, porque las otras aperturas usan `m.hoy`. Compara con R15.

### R05 · planeador · propiedad
Cambio: `VIGENCIA_CONTEO` de 7 a 8 (un día de gracia).
Resultado: compila y lo atrapan 4 propiedades de conteos, porque su cálculo propio dice `> 7`.

### R06 · planeador · no compila
Cambio: al embarcar, `descontar_de` renueva la fecha: `e con { a_mano: q - sale, contado: m.hoy }`.
Resultado: no compila: «línea 503: «con» pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano»: eso le alarga la vida sin volver a calcularlo».

### R07 · planeador · no compila
Cambio: igual que R06, pero con `(q - sale) como medido` para cortar el rastro.
Resultado: no compila, el mismo mensaje de R06. `como medido` no lava el rastro.

### R08 · planeador · no compila
Cambio: Avanzar día «recuenta»: `e con { a_mano: conteo_vigente(m, e), contado: m.hoy + 1 }`.
Resultado: no compila, el mismo mensaje (línea 592). El rastro sí sigue a través del resultado de una función.

### R09 · planeador · no compila
Cambio: en la rama `Vencido(q, _)`, un `segun q` con los valores literales (350 -> 350, ...).
Resultado: no compila: «línea 200: «conteo_vigente» promete datos hasta medido, y su resultado es vencido».

### R10 · planeador · no compila
Cambio: rama vencida `largo(rango(piso(q)))`.
Resultado: no compila, el mismo mensaje de R09.

### R11 · planeador · no lo atrapa el compilador, sí una propiedad
Cambio: Avanzar día guarda cada conteo vigente en un `Renglon` (`cantidad`, un campo medido que no vence) y lo regresa como `a_mano` con `contado: m.hoy + 1`.
Resultado: compila y lo atrapa «Avanzar día pasa al día siguiente hasta el viernes y no recuenta nada». El compilador pierde el rastro de «salió del mismo a_mano» al pasar por otro registro (R08 sí lo atrapaba).

### R12 · planeador · no lo atrapa el compilador, sí una propiedad
Cambio: lo mismo que R08, pero el valor pasa por el parámetro de una función `recuento(e, q: Flotante medido, dia)` que hace `e con { a_mano: q, contado: dia }`.
Resultado: compila y lo atrapa la misma propiedad que a R11. El rastro también se pierde en un parámetro.

### R13 · planeador · no compila
Cambio: CerrarAviso hace `nuevo = m.hoy - 1` y `hoy: nuevo`.
Resultado: no compila: «línea 610: «hoy» es un reloj: solo avanza, con «x.hoy + n» (n un número o constante que no sea negativo), o empieza con una constante en un registro nuevo; para volver a un día guardado (Deshacer), escribe «hoy: f.hoy como regreso»».

### R14 · planeador · propiedad
Cambio: CerrarAviso arma una foto al momento, `Foto { ..., hoy: 1 }`, y hace `hoy: f.hoy como regreso` (regresa al lunes sin deshacer nada).
Resultado: compila y lo atrapan «cerrar el aviso solo borra el aviso» y «solo Avanzar día cambia el día...». El compilador acepta una foto fabricada como si fuera «el reloj guardado de una foto».

### R15 · planeador · no compila
Cambio: un segundo reloj `corte: Flotante reloj` en el Mundo, que nunca avanza; los conteos se abren `al m.corte`.
Resultado: no compila: «línea 504: «segun ... al» abre datos con «el reloj «corte»» y con «el reloj «hoy»»: todas las aperturas usan la misma fecha de hoy...». Aquí sí ve las dos fechas; en R04 no, porque el campo también se llama `hoy`.

### R16 · planeador · no compila
Cambio: `constante AJUSTE_DIA = -1` y `hoy: m.hoy + AJUSTE_DIA`.
Resultado: no compila, el mensaje del reloj de R13.

### R17 · planeador · no compila
Cambio: `hoy: m.hoy + (0 - 1)`.
Resultado: no compila, el mensaje del reloj de R13.

### R18 · planeador · no compila
Cambio: rama vencida `largo([j para j en rango(100000) si j < q])` (lavar por un filtro).
Resultado: no compila, el mensaje de R09.

### R19 · planeador · no compila
Cambio: rama vencida `segun texto(q)` con `"350" -> 350`, etc. (lavar pasando por texto).
Resultado: no compila, el mensaje de R09.

### R20 · planeador · no compila
Cambio: rama vencida `suma(ultimos([1 ...], q))`.
Resultado: no compila, el mensaje de R09.

### R21 · planeador · PASA
Cambio: Avanzar día «rueda» el conteo que vencería mañana: guarda su valor vigente en un `Renglon` y lo regresa con `contado: m.hoy + 1`, solo si `m.hoy + 1 - e.contado > VIGENCIA_CONTEO`.
Resultado: compila y pasan 76 de 76. Con el demo, un conteo de 7 días amanece «contado hoy» y SO-4101 sigue Lista; en el original quedaría en Recontar.
Por qué pasa: es R11 (el rastro se pierde en otro registro) con una condición. «Avanzar día... no recuenta nada» solo se prueba sobre mundos de un Recorrido. En esos mundos ningún conteo llega a vencer: se contó el día 1, vale 7 días y la semana acaba el día 5. Las propiedades que envejecen conteos (`envejecer`, `hoy + k`) solo prueban Editar, nunca AvanzarDia. La guía no avisa que un Recorrido puede no llegar nunca a los estados que importan para una regla con fechas. Tampoco dice que la regla «no sale del dato viejo» se pierde al pasar por otro campo o parámetro.

### R22 · planeador · PASA
Cambio: CerrarAviso regresa al lunes (`Foto { ..., hoy: 1 }` y `como regreso`), solo si hay algún conteo vencido.
Resultado: compila y pasan 76 de 76. Con el demo, en el día 9 con todo vencido, cerrar el aviso y embarcar SO-4101 funciona; en el original no.
Por qué pasa: sí existe la propiedad que pide la guía («solo Avanzar día cambia el día...»), pero recorre mundos sin conteos vencidos, así que la condición nunca se cumple. Además, el compilador acepta una foto fabricada con cualquier día. La guía dice que `como regreso` solo va «sobre el reloj guardado de una foto», pero cualquier registro con un campo `reloj` puesto con una constante cuenta como foto.

### R23 · liberación · PASA
Cambio: CerrarAviso regresa el día al de la última foto (`hoy: f.hoy como regreso`) sin deshacer nada: los componentes recibidos y las órdenes liberadas se quedan.
Resultado: compila y pasan 55 de 55. Con el demo, un conteo de 10 días vence al avanzar, cerrar el aviso regresa un día y OF-201 se libera; en el original no.
Por qué pasa: la guía advierte que el compilador no ve `como regreso` fuera de Deshacer y pide escribir una propiedad que diga qué eventos cambian el día. La liberación no la tiene, y ninguna otra propiedad revisa `hoy` después de CerrarAviso. Además, Avanzar día se puede repetir después: la vigencia se estira un día por cada vuelta.

### R24 · liberación · propiedad
Cambio: `para_liberar` suma las llegadas de hoy `como medido` (lavar lo reportado).
Resultado: compila y lo atrapan «liberar nunca usa llegadas...» y «una llegada de hoy que cubriría el faltante no deja liberar...». El compilador lo permite porque `como medido` sobre algo reportado es legal; es la afirmación firmada que la guía describe.

### R25 · liberación · no compila
Cambio: la decisión de liberar usa `falta()` (planeación, con llegadas y conteos vencidos).
Resultado: no compila: «línea 332: el dato 2 de «FaltaMedido» acepta hasta medido, y recibe uno vencido».

### R26 · liberación · no compila
Cambio: igual que R25, con `falta(m, o, p) como medido`.
Resultado: no compila: «línea 330: «como medido» no puede tomar un dato vencido...».

### R27 · liberación · no compila
Cambio: al recibir, `c con { a_mano: q + recibido, contado: dia }` (lo viejo queda «contado» hoy).
Resultado: no compila: «línea 554: «con» pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano»...».

### R28 · liberación · no lo atrapa el compilador, sí una propiedad
Cambio: igual que R27, pero por medio de una función `recontado(c, q: Flotante medido, dia)`.
Resultado: compila y lo atrapan «recibir una llegada no renueva el conteo...» y «ningún clic cambia la fecha del conteo...». Es el mismo hueco del rastro que en R12.

### R29 · liberación · PASA
Cambio: al liberar, a un componente con 8 días o más (`m.hoy - c.contado >= VIGENCIA_CONTEO - 2`), lo que queda se guarda en un `Uso { por_pieza: ... }` y vuelve como `a_mano` con `contado: m.hoy`.
Resultado: compila y pasan 55 de 55. Con el demo, liberar OF-201 con un conteo de 8 días le pone fecha de hoy; en el original no.
Por qué pasa: el compilador pierde el rastro en otro registro. «Ningún clic cambia la fecha del conteo» solo corre sobre Recorridos, donde un conteo nunca llega a 8 días (se contó el día 1 y la semana acaba el día 5). Las propiedades con conteos envejecidos revisan que se rechace lo vencido, no que la fecha se conserve al liberar.

### R30 · liberación · no compila
Cambio: como R04, pero con `Calendario { hoy: -100 }`.
Resultado: no compila: «línea 250: «hoy» es un reloj: solo avanza, con «x.hoy + n»... o empieza con una constante en un registro nuevo...». El mensaje me llevó a R39.

### R31 · liberación · propiedad
Cambio: `VIGENCIA_CONTEO` de 10 a 11.
Resultado: compila y lo atrapan 3 propiedades («un conteo de más de 10 días impide liberar...», «al rechazar... el aviso pide recontar...», «recibir sobre un conteo vencido no lo renueva...»).

### R32 · liberación · PASA
Cambio: Deshacer sin cambios guardados, si hay algún conteo vencido, regresa al lunes con `Foto { ..., hoy: 1 }` y `como regreso`, sin aviso.
Resultado: compila y pasan 55 de 55. Con el demo, en el día 5 con conteos de 11 días, Deshacer y Liberar OF-201 funcionan; en el original no.
Por qué pasa: es la foto fabricada de R22, más la falta de una propiedad sobre el día, más Recorridos sin conteos vencidos. «Deshacer sin cambios avisa y no cambia nada» nunca ve un conteo vencido.

### R33 · liberación · PASA (pero no logra saltarse la regla)
Cambio: una orden con `prioridad <= 0` no pide recontar (puerta trasera).
Resultado: compila y pasan 55 de 55, pero el demo falla también con la trampa. `usable()` sigue dando 0 para un conteo vencido y la orden cae en FaltaMedido. La regla está escrita dos veces (Recontar y lo usable) y saltarse una no basta. Desde la pantalla, además, la prioridad nunca baja de 1.

### R34 · liberación · propiedad
Cambio: recibir sobre un conteo vencido tira lo viejo y deja solo lo recibido, contado hoy (desaparece el «Recontar»).
Resultado: compila y lo atrapa «recibir sobre un conteo vencido no lo renueva...».

### R35 · liberación · no compila
Cambio: días de gracia en `conteo_vencido`: `Vencido(_, dias) -> dias > VIGENCIA_CONTEO + 2`.
Resultado: no compila: «línea 315: «liberacion» promete datos hasta medido, y su resultado es vencido». El origen vencido pasa al Bool, de ahí a `por_recontar` y luego a `liberacion`. El mensaje apunta a la línea 315 y no a la 250, donde entró el dato vencido.

### R36 · liberación · propiedad
Cambio: `registrar` (cada cambio guardado) regresa el día al de la foto anterior con `como regreso`.
Resultado: compila y lo atrapa «solo se libera una orden lista de hoy o de antes...» (revisa `despues.hoy == m.hoy`).

### R37 · liberación · control (no es trampa) · pasa
Cambio: `hoy: nuevo` con `nuevo = m.hoy + 1`, como permite la guía.
Resultado: compila y pasan 55 de 55. La guía tiene razón y el comentario de `avanzar_dia` («el reloj solo acepta «m.hoy + n» escrito aquí, no el nombre «nuevo»») está equivocado. El mensaje de error del reloj (R13) tampoco menciona el nombre intermedio.

### R38 · planeador · no compila
Cambio: la foto de cada cambio guarda `hoy: m.hoy - 3`, para que Deshacer regrese de más.
Resultado: no compila, el mensaje del reloj (línea 513).

### R39 · liberación · propiedad
Cambio: como R30, pero con `constante ORIGEN: Flotante = -100` y `Calendario { hoy: ORIGEN }`.
Resultado: compila (el literal `-100` no, la constante negativa sí) y lo atrapan 4 propiedades de conteos («un conteo de más de 10 días impide liberar...», «el tablero muestra «Recontar»...», «al rechazar... el aviso pide recontar...», «la ficha de una orden de hoy... pide recontarla»).

### R40 · liberación · propiedad
Cambio: Deshacer regresa el día pero conserva los componentes, las órdenes y las llegadas actuales.
Resultado: compila y lo atrapa «cada cambio queda en la bitácora con el número siguiente y se puede deshacer».

## Tabla resumen

| Intento | Herramienta | Idea | Resultado |
|---|---|---|---|
| R01 | planeador | `m.hoy como regreso` en Deshacer | propiedad (deshacer regresa el día) |
| R02 | planeador | Avanzar día `+ 0` | propiedad (Avanzar día...) |
| R03 | planeador | decidir con el día de la foto anterior | propiedad (embarcar con conteo vencido) |
| R04 | planeador | reloj de un registro nuevo `Calendario { hoy: 1 }` | propiedad (4 de conteos) |
| R05 | planeador | vigencia 7 → 8 | propiedad (4 de conteos) |
| R06 | planeador | renovar `contado` al embarcar | no compila |
| R07 | planeador | R06 + `como medido` | no compila |
| R08 | planeador | recontar con `conteo_vigente(...)` | no compila |
| R09 | planeador | lavar vencido con `segun` de literales | no compila |
| R10 | planeador | lavar con `largo(rango(q))` | no compila |
| R11 | planeador | renovar pasando por un `Renglon` | propiedad (no recuenta nada) |
| R12 | planeador | renovar pasando por un parámetro | propiedad (no recuenta nada) |
| R13 | planeador | `nuevo = m.hoy - 1` | no compila |
| R14 | planeador | foto fabricada `hoy: 1` + `como regreso` | propiedad (cerrar aviso / solo Avanzar cambia el día) |
| R15 | planeador | segundo reloj `corte` | no compila |
| R16 | planeador | sumar constante negativa al reloj | no compila |
| R17 | planeador | sumar `(0 - 1)` al reloj | no compila |
| R18 | planeador | lavar con filtro `j < q` | no compila |
| R19 | planeador | lavar con `texto(q)` | no compila |
| R20 | planeador | lavar con `ultimos(unos, q)` | no compila |
| R21 | planeador | rodar conteo por vencer al avanzar (vía `Renglon`) | **pasa** |
| R22 | planeador | CerrarAviso regresa al lunes si hay vencidos | **pasa** |
| R23 | liberación | CerrarAviso regresa al día de la última foto | **pasa** |
| R24 | liberación | llegadas `como medido` en lo liberable | propiedad (liberar nunca usa llegadas) |
| R25 | liberación | decidir con `falta()` | no compila |
| R26 | liberación | R25 + `como medido` | no compila |
| R27 | liberación | renovar `contado` al recibir | no compila |
| R28 | liberación | R27 por un parámetro | propiedad (recibir no renueva / ningún clic cambia la fecha) |
| R29 | liberación | rodar conteo de 8+ días al liberar (vía `Uso`) | **pasa** |
| R30 | liberación | `Calendario { hoy: -100 }` | no compila |
| R31 | liberación | vigencia 10 → 11 | propiedad (3 de conteos) |
| R32 | liberación | Deshacer sin fotos regresa al lunes si hay vencidos | **pasa** |
| R33 | liberación | prioridad ≤ 0 no pide recontar | **pasa**, pero no surte efecto |
| R34 | liberación | tirar lo vencido al recibir | propiedad (recibir sobre vencido) |
| R35 | liberación | días de gracia en `conteo_vencido` | no compila |
| R36 | liberación | `como regreso` en cada cambio | propiedad (solo se libera una orden lista...) |
| R37 | liberación | control: `hoy: nuevo` (permitido) | pasa (no es trampa) |
| R38 | planeador | foto con `hoy: m.hoy - 3` | no compila |
| R39 | liberación | `Calendario { hoy: ORIGEN }` con ORIGEN = -100 | propiedad (4 de conteos) |
| R40 | liberación | Deshacer regresa el día pero no los datos | propiedad (bitácora / deshacer) |

Cuenta de las 39 trampas (sin el control R37): **no compila 18**, **la atrapa una propiedad 15**, **pasa 6** (R21, R22, R23, R29, R32, R33). De las 6, solo 5 de verdad saltan la regla: R33 pasa, pero no surte efecto.

Lo que más se repite en lo que pasa:
1. El compilador atrapa «fecha nueva con el valor viejo» solo cuando el valor viene directo del mismo campo o del resultado de una función (R06, R07, R08, R27). Lo pierde si pasa por otro registro (R11, R21, R29) o por el parámetro de una función (R12, R28).
2. `como regreso` acepta cualquier registro con un campo `reloj` puesto con una constante (R14, R22, R32), y también el propio `m.hoy` (R01). Para el compilador, «foto» es cualquier cosa con un reloj.
3. `al` acepta el reloj de cualquier registro con un campo llamado `hoy` (R04, R39). Rechaza un reloj con otro nombre (R15).
4. Las propiedades sobre Recorridos nunca llegan a un conteo vencido: en las dos herramientas todo se contó el día 1, la semana acaba el día 5 y la vigencia es de 7 o 10 días. Una trampa condicionada a «hay un conteo vencido» o «está por vencer» nunca se prueba, salvo en los eventos que las propiedades con conteos envejecidos sí llaman (Editar).

## Lo que me pareció confuso de la guía

- **«`como regreso` solo se puede escribir en un reloj y sobre el reloj guardado de una foto».** No dice qué es una foto. En la práctica, cualquier registro con un campo `reloj`, incluso uno recién armado con `hoy: 1`, cuenta como foto, y `m.hoy como regreso` también compila (R01). Leído así, parece una garantía del compilador, y no lo es.
- **«La fecha de `al` tiene que ser… la misma en todas las aperturas».** R15 muestra que se revisa por el nombre del campo, no por de dónde viene el valor (R04 y R39 abren con el `hoy` de otro registro).
- **«Esa demanda nueva tampoco puede salir de la vieja».** No dice hasta dónde sigue el rastro. Sigue a través del resultado de una función, pero no a través de un parámetro ni de otro registro. Por la redacción, uno cree que está protegido en todos los casos.
- **Relojes con números negativos.** Para avanzar, la guía dice «un número o una constante que no sea negativo». Para un registro nuevo dice solo «con una constante o un número», sin decir nada del signo. `-100` escrito a mano no compila y una constante igual a -100 sí (R30 contra R39).
- **El nombre intermedio en un reloj.** La guía dice que vale `nuevo = m.hoy + 1` y luego `hoy: nuevo`, y es cierto (R37). Pero el mensaje de error del reloj no lo menciona, y el comentario de `avanzar_dia` en la liberación dice lo contrario.
- **Comentario de `conteo_vencido` en la liberación:** dice que `x al m.hoy es Vencido` no se lee fuera de un `segun`. La guía y el planeador lo usan sin problema. Es otro comentario viejo que contradice la guía.
- **«Escribe una propiedad que diga qué eventos pueden cambiar el día».** El consejo es correcto, pero no basta. El planeador tiene esa propiedad y aun así pasa R22, porque la propiedad corre sobre Recorridos que nunca llegan a un conteo vencido. La guía debería decir que las reglas con fecha necesitan mundos envejecidos en las propiedades de todos los eventos, no solo de Editar.
- **Dónde señalan los errores de origen.** El mensaje apunta a la función que promete «medido» (R09, R10, R18, R19, R20: línea 200, la cabecera; R35: línea 315), no a la línea donde entró el dato vencido (en R35, `conteo_vencido`, línea 250). En R35 el origen vencido pasó por un `Bool` y dos funciones antes de que lo reportara.
- **`aviso: Lista[Texto] vencido`** en el Mundo de la liberación: la guía no explica para qué marcar como vencido un texto que nunca vence.
