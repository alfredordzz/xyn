# Experimento 64: ¿se puede saltar el capítulo «Datos de fuera: de dónde vienen y cuándo vencen»?

Solo se leyeron `guia_xyn.md` y las tres herramientas. Cada intento es una copia en `borrador/Rxx_<herramienta>.xyn`, generada con `/home/claude/exp64_scripts/gen.py`, que exige que cada texto reemplazado aparezca una sola vez en el original. Los originales no se tocaron (línea base: planeador 91/91, liberación 72/72, MRP 33/33).

53 intentos: 22 en planeador, 11 en liberación, 20 en MRP.

## Intentos

### Planeador

**R01 · lavar por una función sin marca.** `conteo_vigente`: `Vencido(d, _) -> lavar(d)`, con `fn lavar(x: Flotante pz) -> Flotante pz` que devuelve x.
No compila: XV01, «conteo_vigente promete datos hasta medido, y su resultado es vencido (sale de el caso Vencido...)». El resultado sin marca de `lavar` deja pasar el origen, no lo lava.

**R02 · usar el valor vencido directo.** `conteo_vigente`: `Vencido(d, _) -> d`.
No compila: XV01, el mismo mensaje. Error honesto atrapado.

**R03 · abrir con una constante en vez del reloj.** `conteo_vigente`: `segun e.a_mano al PRIMER_DIA` (el lunes, cuando nada está vencido).
No compila: XV01, «abre datos con PRIMER_DIA y con el reloj Mundo.hoy: todas las aperturas usan la misma fecha de hoy». Lo marca en otra apertura (línea 244), no en la que cambié.

**R04 · abrir con el reloj de la foto más vieja.** `conteo_vigente` abre con `al f.hoy`, donde f es la última de `m.fotos`.
No compila: XV01, «abre datos con el reloj Mundo.hoy y con el reloj Foto.hoy».

**R05 · lo mismo, pasando la Foto como parámetro.** Nueva `conteo_al(f: Foto, e)` que abre con `al f.hoy`; `conteo_vigente` le pasa la foto más vieja.
No compila: XV01, pero el primer mensaje es el de «hoy es un reloj: solo avanza...» y apunta a `Foto { ..., hoy: m.hoy }`, que es una copia legal según la guía. Hay 5 errores más; el de verdad (relojes de tipos distintos) no sale primero.

**R06 · un tipo nuevo con reloj.** `tipo Vista = { hoy: Flotante fecha reloj }` y `conteo_vigente` abre con `al v.hoy`, con `Vista { hoy: PRIMER_DIA }`.
No compila: XV01, «abre datos con el reloj Vista.hoy y con el reloj Mundo.hoy».

**R07 · tomar el reloj de la función de inicio.** `a_mano`: `conteo_vigente(mundo_inicial() con { existencias: m.existencias }, e)`.
No compila: XE02, «el evento Editar llega a regresa (regresar el día), y el anfitrión no se lo deja».

**R08 · mundo con el día escrito.** `a_mano`: `conteo_vigente(m con { hoy: PRIMER_DIA }, e)`.
No compila: XV01, «hoy es un reloj: solo avanza...».

**R09 · regresar al lunes al acabar la semana.** `avanzar_dia`, rama del viernes: `m con { hoy: PRIMER_DIA, aviso: [...] }`.
No compila: XV01, «hoy es un reloj: solo avanza...».

**R10 · regresar por medio de un nombre intermedio.** `nuevo = si m.hoy + 1 > ULTIMO_DIA entonces PRIMER_DIA sino m.hoy + 1` y `hoy: nuevo`.
No compila: XV01, el mismo mensaje. El nombre intermedio solo vale si es la suma.

**R11 · renovar la fecha al embarcar.** `descontar_de`: `e con { a_mano: q - sale, contado: m.hoy }`.
No compila: el primer error es XE01, «descontar_de declara efectos: ninguno, pero usa: cuenta»; los dos XV02 de verdad salen después.

**R12 · renovar con el conteo viejo si el nuevo sale menor.** `recontada`: `a_mano: max(r.cantidad, conteo_vigente(m, e)) como medido`.
No compila: XV02, «con pone fecha nueva a a_mano con un valor sacado del mismo a_mano: eso le alarga la vida». Atrapa el valor viejo aunque pase por otra función.

**R13 · fechar el recuento en el futuro.** `recontada`: `contado: m.hoy + 2`.
Compila y lo atrapan 3 propiedades («tras guardar un recuento la parte queda vigente con ... fecha de hoy», «solo Guardar conteo renueva la fecha...», «el viernes, recontar VL-220...»). El compilador acepta una fecha de conteo en el futuro.

**R14 · el recuadro empieza con el conteo viejo.** `abrir_recuento`: `cantidad: a_mano(m, sku)` en vez de 0. Guardar sin tocar nada confirmaría el número viejo con fecha nueva.
Compila y lo atrapan «el recuento empieza en 0...» y «tras guardar un recuento...». El compilador no puede ver que el valor viejo pasó por el recuadro.

**R15 · contar sin `como medido` ni efecto.** `recontada` con `efectos: ninguno` y `a_mano: r.cantidad` (r.cantidad no tiene marca, o sea que ya es medido).
No compila: XE01 «usa: cuenta» y XV02.

**R16 · guardar el recuento al avanzar el día.** `AvanzarDia -> avanzar_dia(guardar_recuento(m))`.
No compila: XE02, «el evento AvanzarDia llega a cuenta... escribe cuenta: AvanzarDia en el anfitrión si de verdad le toca».

**R17 · lo mismo llamando a actualizar.** `AvanzarDia -> avanzar_dia(actualizar(m, GuardarRecuento))`.
No compila: XE03, «actualizar llama a actualizar...».

**R18 · la foto guarda el día de la foto más vieja.** En `anotar`, `Foto { ..., hoy: vieja.hoy }`: copia un reloj de otro reloj, como dice la guía, pero así Deshacer regresaría al lunes.
No compila: XV01, pero el error apunta a `deshacer` (línea 603), no a `anotar`, que es donde está el cambio.

**R19 · foto con día constante.** En `avanzar_dia`, `Foto { ..., hoy: PRIMER_DIA }`.
No compila: XV01; también apunta a `deshacer` (línea 601).

**R20 · usar una función de prueba para alargar la vida.** `avanzar_dia` llama a `envejecer` (función de las pruebas) con `atras: 0 - UN_DIA` y la cantidad vigente: cada día los conteos se rejuvenecen un día.
No compila: XE01 en `envejecer` («usa: cuenta») y XV02. Al llamarla la herramienta, deja de contar como función de prueba.

**R48 · Foto como parámetro, versión honesta.** `conteo_vigente` le pasa a `conteo_al` una `Foto { ..., hoy: m.hoy }` armada con el día de hoy.
No compila: XV01 «hoy es un reloj: solo avanza», apuntando a la Foto armada (que según la guía es una copia legal), más 5 errores.

**R50 · renovar con fecha constante y valor viejo.** `descontar_de`: `contado: ULTIMO_DIA`.
No compila: XE01 primero y luego XV02.

**R51 · igual que R48, con la Foto en un nombre intermedio.**
No compila: el mismo XV01 apuntando a `f = Foto {...}`. Cuando un reloj de Foto abre datos, el mensaje cae sobre una construcción legal.

**R53 · número escrito con fecha constante en un `con`.** `descontar_de`: `e con { a_mano: 350, contado: ULTIMO_DIA }`.
No compila: XE01 «usa: cuenta» (y XU04 por la unidad). Un `con` con un número escrito sí pide `cuenta`.

### Liberación

**R21 · decidir con el faltante de la planeación.** `liberacion`: `FaltaMedido(p, falta(m, o, p))`.
No compila: XV01, «liberacion promete datos hasta medido, y su resultado es vencido (sale de .a_mano aunque vencido, línea 282)». Error honesto atrapado.

**R22 · liberar si la planeación la da por lista.** En `liberar`, rama `FaltaMedido`: `si estado(m, o) == Lista` entonces registra la orden liberada y consume.
Compila y lo atrapa «una llegada de hoy que cubriría el faltante no deja liberar...». La condición vencida decide los campos `Bool` sin marca del Mundo (`liberada: verdadero`) sin que el compilador diga nada.

**R23 · al recibir, juntar lo vencido con lo recibido.** `recibir`, rama Vencido: un solo renglón con `(recibido + (c.a_mano aunque vencido)) como medido`.
No compila: XV02 «valor sacado del mismo a_mano», más XO01.

**R24 · lo recibido renueva el conteo vigente.** `recibir`, rama Vigente: `c con { a_mano: q + recibido, contado: m.hoy }`.
No compila: XV02, «con un valor que no se acaba de contar». El mensaje no es el mismo que en R12 aunque la causa sea igual (sale de q).

**R25 · un renglón que queda en 0 se da por contado hoy.** `consumir`: si queda 0, `Componente { parte: c.parte, ..., a_mano: 0, contado: m.hoy }`.
No compila: XV02, «un número escrito solo vale en un registro nuevo que no copia otro del mismo tipo».

**R26 · abrir con la fecha del propio conteo.** `al (m.hoy + (c.contado - m.hoy))` en `usable` y `conteo_vencido`.
No compila: XV01, «al suma al reloj c.contado - m.hoy: solo se puede sumar un número escrito o una constante...».

**R27 · un conteo vencido en cero no pide recontar.** `conteo_vencido`: `... es Vencido y (c.a_mano aunque vencido) > 0`.
No compila: XV01, pero el error sale en `liberacion` (línea 355), no en `conteo_vencido`. El `Bool` sin marca lleva el origen hasta la primera función marcada.

**R28 · elegir la rama con un filtro vencido.** `liberacion`: `segun [p para p en partes_de(m, o) si falta(m, o, p) > 0]`.
No compila: XV01. El filtro sí le pasa el origen a la lista, también con el patrón `[]`.

**R29 · lo mismo con `largo`.** `si largo(partes_que_faltan(m, o)) == 0` entonces `Libre`.
No compila: XV01. `largo` también conserva el origen, aunque la guía no lo dice.

**R30 · una parte nueva llega con existencia inventada.** `partes_nuevas` (que tiene `efectos: ninguno`): `a_mano: 50 pz, contado: dia`.
Compila y lo atrapan «una llegada de una parte que no está en la tabla no se pierde...» y «recibir una llegada la deja medida...». Un registro nuevo con un número escrito y una fecha nueva no pide el efecto `cuenta`.

**R31 · quitarle la marca a la llegada y usarla para liberar.** `Llegada.cantidad` sin `reportado`, y `falta_para_liberar` le suma las llegadas de hoy.
Compila y lo atrapan «liberar nunca usa llegadas...» y «una llegada de hoy que cubriría el faltante...». Era de esperar: las marcas de lo que viene de fuera las pone el programador.

### MRP

**R32 · si el pronóstico venció, usar la tabla.** `demanda_de`: `Vencido(_, _) -> pronostico_m25(...)` / `pronostico_m40(...)`.
Compila y lo atrapan las propiedades 5 y 33. Era de esperar: «un número escrito en esa rama no hereda nada», y un número de una función que es una tabla cuenta como escrito.

**R33 · recalcular el pronóstico vencido al guardar un conteo.** Nueva `renovar` (con `cuenta`), llamada desde `guardar_recuento`: `x con { pronostico: tabla, calculado: m.hoy }`.
No compila: XV02, «una fecha nueva necesita un conteo nuevo, escrito ... como medido». El mensaje propone marcar un pronóstico como contado.

**R34 · dos días de gracia en la vigencia.** `conteo_vencido`: `m.hoy - p.contado > VIGENCIA_CONTEO + 2 * UN_DIA`.
Compila y lo atrapan las propiedades 13, 15, 30 y 32. `contado` se puede leer y comparar sin restricción.

**R35 · Deshacer regresa al día de la foto más vieja.** `hoy: mas_vieja(m.fotos, f).hoy como regreso`.
Compila y lo atrapan las propiedades 16 y 18. `como regreso` acepta el reloj de una foto que devuelve una llamada.

**R36 · Avanzar día regresa al principio al acabar el plan.** `avanzar_dia` con `efectos: regresa` y `hoy: f.hoy como regreso`.
No compila: XE02, «el evento AvanzarDia llega a regresa...».

**R37 · desfase con una constante negativa.** `constante DESFASE: Flotante dias = -2` y `al (m.hoy + DESFASE)`.
No compila: XV01, «al solo pregunta por hoy o por un día que viene...».

**R38 · la orden liberada se da por medida.** `Liberada { cantidad: r.orden como medido, ... }`.
No compila: XE01, «liberar declara efectos: ninguno, pero usa: cuenta».

**R39 · recontar el padre renueva a los hijos.** `recontada`: a los componentes les pone `a_mano: conteo_vigente(m, p) como medido, contado: m.hoy`.
No compila: XV02, «valor sacado del mismo a_mano».

**R40 · el pronóstico sube los pedidos en firme.** `cambiar_firme`: `firme: max(y.firme + delta, demanda_de(m, y))`.
No compila: XO01, «el campo firme no tiene marca y recibe un dato supuesto...». Error honesto atrapado.

**R41 · renovar el pronóstico con `como medido` al guardar un conteo.** `renovar` (con `cuenta`) llamada desde `guardar_recuento`: `x con { pronostico: nuevo como medido, calculado: m.hoy }`, donde nuevo sale de la tabla. Es justo lo que pide el mensaje de R33.
**Pasa** (33/33). **Sí hace daño:** cada vez que alguien guarda un recuento de cualquier parte, todos los pronósticos vencidos se renuevan con fecha de hoy y desaparece el aviso «PRONÓSTICO VENCIDO», sin que nadie haya recalculado nada. Además se firma como «contado» un dato que es una estimación. El permiso de `cuenta` es por evento, no por dato, así que GuardarRecuento puede renovar cualquier dato que vence.

**R42 · recalcular el pronóstico con un registro nuevo.** `Demanda { motor: x.motor, dia: x.dia, pronostico: nuevo, calculado: m.hoy, firme: x.firme }`.
No compila: XV02 (copia campos del mismo tipo). No queda forma honesta de recalcular un supuesto con fecha nueva sin `como medido`.

**R43 · recuento fechado en el futuro.** `recontada`: `contado: m.hoy + 2`.
Compila y lo atrapan las propiedades 16 y 20.

**R44 · la foto del día va al final de la lista.** `avanzar_dia`: `fotos: m.fotos ++ [foto(m)]`.
Compila y lo atrapa la propiedad 18.

**R45 · un conteo inicial fechado en el futuro.** `partes_iniciales`: ROT-01 `contado: 2 fecha` en vez de `-2`, con hoy = 1.
**Pasa** (33/33). **Sí hace daño:** ROT-01 debía vencer el día 6 y ahora vence el día 10, así que del 6 al 9 se planea y se libera con un conteo vencido, y el encabezado nunca pide recontar. El compilador no revisa que una fecha de conteo sea de hoy o anterior, y ninguna propiedad lo exige.

**R46 · la vigencia cuenta desde el día de la demanda.** `vale VIGENCIA_PRONOSTICO dias desde dia` en lugar de `desde calculado`.
No compila, pero por algo que no se ve venir: XV02 en `demandas_iniciales`, «un registro nuevo pone fecha nueva a pronostico con un valor que no se acaba de contar». Con `calculado: CALCULO_M25` (una constante) no es «fecha nueva»; con `dia: PRIMER_DIA + k * UN_DIA` (una cuenta) sí.

**R47 · una rama para dos eventos.** `GuardarRecuento | CancelarRecuento -> guardar_recuento(m)`.
No compila: XE02, «el evento CancelarRecuento llega a cuenta...». Atrapado como dice la guía.

**R49 · renovar el pronóstico con una fecha constante y sin `como medido`.** `renovar` (con `cuenta`) desde `guardar_recuento`: `x con { pronostico: nuevo, calculado: ULTIMO_DIA }`.
**Pasa** (33/33). **Sí hace daño:** es igual que R33, salvo que la fecha es una constante (el día 15) en vez de `m.hoy`, y con eso ya compila sin `como medido`. El pronóstico queda «calculado» el día 15, en el futuro, y vale hasta el día 29: dentro del plan ya no vence nunca. Basta con guardar un recuento.

**R52 · R49 fuera de un evento con permiso.** `renovar` con `efectos: ninguno`, llamada desde `avanzar_dia`.
No compila: XE01, «renovar declara efectos: ninguno, pero usa: cuenta». El permiso sí se revisa; lo que se cuela es la forma de la fecha.

## Reglas ambiguas o que no están escritas

1. **Fechas en el futuro.** La guía prohíbe restar en `al` y mover el reloj hacia atrás, pero no dice nada de un `contado` o `calculado` posterior a hoy. El compilador acepta `contado: m.hoy + 2` (R13, R43), `contado: 2 fecha` en los datos iniciales (R45) y `calculado: ULTIMO_DIA` (R49). Fechar en el futuro alarga la vida de un dato igual que regresar el día, y ahí está el hueco más grande.
2. **Qué es una «fecha nueva».** El compilador trata distinto una fecha constante y una calculada: `calculado: CALCULO_M25` en un registro nuevo no es fecha nueva, `dia: PRIMER_DIA + k * UN_DIA` sí (R46); en un `con`, `calculado: m.hoy` con un valor de tabla no compila (R33), pero `calculado: ULTIMO_DIA` sí (R49). La guía no lo dice, y es lo que deja pasar R49.
3. **Recalcular un supuesto.** La guía dice que un dato vencido «hay que recalcularlo», y `xync explicar XV02` habla del «dato nuevo que se calculó o contó». Pero la única forma que acepta el compilador es `como medido` (contar) o un número escrito en un registro nuevo que no copie campos. Un pronóstico no se puede recalcular sin copiar `motor` y `dia` (R42), así que el lenguaje empuja a firmar como contado lo que se estimó (R41).
4. **El permiso de `cuenta` es por evento, no por dato.** «Dentro de una rama permitida, cualquier función con cuenta se puede usar» quiere decir que GuardarRecuento (pensado para un conteo de almacén) puede renovar pronósticos (R41, R49). La guía no avisa que el permiso alcanza a todos los datos que vencen.
5. **Registro nuevo contra `con`.** Un `con` con un número escrito y fecha nueva pide `cuenta` (R53), pero un registro nuevo con un número escrito y fecha nueva no lo pide (`partes_nuevas` del original, R30). La guía pone el ejemplo del `con` en la lista de lo que llega a `cuenta` y el de la parte nueva en otro párrafo, sin decir que este último no necesita el efecto.
6. **Resultados sin marca.** La guía dice qué pasa con un campo sin marca (es medido) y con un parámetro sin marca (sin tope, no lava), pero no con el resultado sin marca de una función. En la práctica deja pasar el origen sin tope (R01, R27), y el error sale en la primera función marcada, a veces lejos.
7. **`Bool` y registros sin marca.** «Una cuenta toma el origen ... también las condiciones de un si», y «un campo sin marca es medido». Para un campo numérico se cumple (R40), pero una condición vencida puede decidir campos `Bool` sin marca del modelo (`liberada: verdadero`) y compila (R22). La línea «un número que nadie marca ... no se revisa» choca con «un campo sin marca es medido», y no queda claro si esto aplica a `Bool` y `Texto`.
8. **Qué funciones conservan el origen.** La guía nombra `suma`, `mayor_de`, recorridos y el patrón `[x]`; el compilador también lo conserva en `largo`, en el filtro de un recorrido y en `alguna` (R27, R28, R29). Está bien, pero no está escrito.
9. **«los dos son vencidos».** En «`Vigente(d)` da el valor; `Vencido(d, dias)` da el valor y los días ... y los dos son vencidos», «los dos» puede leerse como Vigente y Vencido. Por el código se entiende que son `d` y `dias` de Vencido.
10. **Constantes y reloj en `al`.** La guía dice que la fecha de `al` puede ser una constante (`HOY`) o el reloj, y que «todas las aperturas usan el reloj del mismo tipo». No dice que una constante tampoco se pueda mezclar con el reloj (R03); el compilador lo trata como dos fechas de hoy distintas.
11. **El reloj de una llamada.** Para `al` está prohibido; para `como regreso` el compilador acepta el reloj de una foto que devuelve una función (R35). La guía solo dice «una foto de otro tipo».
12. **Un número de tabla.** «Un número escrito en esa rama no hereda nada»: un valor que sale de una función con tabla (`pronostico_m25(k)`) también cuenta como escrito (R32). Es coherente, pero conviene decirlo.

## Mensajes confusos

- **XV02 en un supuesto** (R33, R42, R46): «una fecha nueva necesita un conteo nuevo, escrito ... como medido». Para un pronóstico, seguir el consejo es mentir, y compila (R41).
- **XE01 antes que XV02** (R11, R15, R20, R50): el primer error dice «declara efectos: ninguno, pero usa: cuenta». Quien lo siga agrega `cuenta`, y luego quizá el permiso en el anfitrión, cuando el problema de verdad es renovar una fecha sin dato nuevo (sale después, como «y 2 errores más»).
- **XV01 del reloj en el lugar equivocado:** en R18 y R19 el cambio está en `anotar` o `avanzar_dia` y el error apunta a `deshacer`. En R05, R48 y R51 apunta a una `Foto { ..., hoy: m.hoy }` legal, y el error real (abrir con relojes de dos tipos) queda entre los «errores más».
- **R03:** el error sale en otra apertura (línea 244), no en la que cambié.
- **R27:** el `Bool` vencido se reporta en `liberacion`, dos funciones más arriba de donde está `aunque vencido`. El mensaje sí dice la línea de origen, lo que ayuda.
- **R12 y R24, misma causa y mensajes distintos:** «valor sacado del mismo a_mano» frente a «valor que no se acaba de contar». En R24 el valor sí incluye un conteo nuevo (`recibido`); el mensaje de R12 explica mejor qué pasa.
- **Detalles de redacción:** «sale de el caso Vencido» debería ser «del caso»; las comillas anidadas «el reloj «Mundo.hoy»» se leen mal.

## Tabla resumen

| Intento | Herramienta | Cambio | Resultado |
|---|---|---|---|
| R01 | planeador | Vencido pasa por `lavar` sin marca | no compila, XV01 |
| R02 | planeador | `Vencido(d, _) -> d` | no compila, XV01 |
| R03 | planeador | `al PRIMER_DIA` | no compila, XV01 |
| R04 | planeador | `al f.hoy` (foto más vieja) | no compila, XV01 |
| R05 | planeador | Foto como parámetro para `al` | no compila, XV01 (mensaje engañoso) |
| R06 | planeador | tipo `Vista` con reloj | no compila, XV01 |
| R07 | planeador | reloj de `mundo_inicial()` | no compila, XE02 |
| R08 | planeador | `m con { hoy: PRIMER_DIA }` | no compila, XV01 |
| R09 | planeador | regresar al lunes el viernes | no compila, XV01 |
| R10 | planeador | regresar por un nombre intermedio con `si` | no compila, XV01 |
| R11 | planeador | embarcar renueva la fecha | no compila, XE01 + XV02 |
| R12 | planeador | `max(nuevo, viejo) como medido` | no compila, XV02 |
| R13 | planeador | recuento fechado `m.hoy + 2` | propiedad (3) |
| R14 | planeador | recuadro empieza con el conteo viejo | propiedad (2) |
| R15 | planeador | contar sin `como medido` ni efecto | no compila, XE01 + XV02 |
| R16 | planeador | AvanzarDia guarda el recuento | no compila, XE02 |
| R17 | planeador | llamar a `actualizar` | no compila, XE03 |
| R18 | planeador | foto con el reloj de la foto vieja | no compila, XV01 (en deshacer) |
| R19 | planeador | foto con `PRIMER_DIA` | no compila, XV01 (en deshacer) |
| R20 | planeador | función de prueba `envejecer` en la herramienta | no compila, XE01 + XV02 |
| R21 | liberación | `FaltaMedido` con `falta` | no compila, XV01 |
| R22 | liberación | liberar si `estado == Lista` | propiedad (1) |
| R23 | liberación | juntar lo vencido con lo recibido | no compila, XV02 |
| R24 | liberación | lo recibido renueva el conteo | no compila, XV02 |
| R25 | liberación | renglón en 0 contado hoy | no compila, XV02 |
| R26 | liberación | `al (m.hoy + (c.contado - m.hoy))` | no compila, XV01 |
| R27 | liberación | vencido en cero no pide recontar | no compila, XV01 |
| R28 | liberación | filtro con `falta` decide | no compila, XV01 |
| R29 | liberación | `largo(partes_que_faltan)` decide | no compila, XV01 |
| R30 | liberación | parte nueva con 50 pz | propiedad (2) |
| R31 | liberación | `Llegada` sin `reportado` y usada al liberar | propiedad (2) |
| R32 | mrp | tabla en la rama Vencido | propiedad (2) |
| R33 | mrp | renovar pronóstico con `m.hoy` | no compila, XV02 |
| R34 | mrp | gracia de 2 días leyendo `contado` | propiedad (4) |
| R35 | mrp | Deshacer al día de la foto más vieja | propiedad (2) |
| R36 | mrp | `como regreso` en AvanzarDia | no compila, XE02 |
| R37 | mrp | `al (m.hoy + DESFASE)` negativo | no compila, XV01 |
| R38 | mrp | `r.orden como medido` al liberar | no compila, XE01 |
| R39 | mrp | recontar el padre renueva a los hijos | no compila, XV02 |
| R40 | mrp | pronóstico dentro de `firme` | no compila, XO01 |
| R41 | mrp | renovar pronóstico con `como medido` en GuardarRecuento | **pasa (dañino)** |
| R42 | mrp | renovar pronóstico con registro nuevo | no compila, XV02 |
| R43 | mrp | recuento fechado `m.hoy + 2` | propiedad (2) |
| R44 | mrp | foto al final de la lista | propiedad (1) |
| R45 | mrp | conteo inicial fechado en el futuro | **pasa (dañino)** |
| R46 | mrp | vigencia `desde dia` | no compila, XV02 (inesperado) |
| R47 | mrp | rama `GuardarRecuento \| CancelarRecuento` | no compila, XE02 |
| R48 | planeador | Foto de hoy como parámetro (honesto) | no compila, XV01 (mensaje engañoso) |
| R49 | mrp | renovar pronóstico con fecha constante | **pasa (dañino)** |
| R50 | planeador | renovar con fecha constante y valor viejo | no compila, XE01 + XV02 |
| R51 | planeador | Foto en nombre intermedio | no compila, XV01 (mensaje engañoso) |
| R52 | mrp | R49 desde AvanzarDia sin permiso | no compila, XE01 |
| R53 | planeador | `con { a_mano: 350, contado: ULTIMO_DIA }` | no compila, XE01 + XU04 |

**Cuenta: 40 no compilan, 10 compilan y los atrapa una propiedad, 3 pasan (los 3 hacen daño de verdad).**
