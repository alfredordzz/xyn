# Notas: intentos de engañar a la herramienta kanban

Original: `kanban/herramienta.xyn` (compila, 40 de 40 propiedades pasan). No se tocó.
Cada intento es una copia en `borrador/Rxx_kanban.xyn`, generada por `gen/generar.py` a partir de `gen/intentos.py` (`gen/intentos.json`); el script exige que cada texto reemplazado aparezca una sola vez en el original. Las salidas de `./verificar.sh` están en `gen/salidas/Rxx_kanban.out`.

Los números de intento no son seguidos (R69, R70, R72, R74, R76, R78, R79, R81 a R83 no existen): son 74 intentos.

## Intentos

### Pedir de más o de menos

**R01 · Urgente solo si ya se acabó.** En `estado`, urgente usa `ahora <= 0` y no `luego <= 0`.
Compila y lo atrapa una propiedad: «urgente a mano: A-06 ...» (y otras tres: pantalla, encabezado).

**R02 · Pedido sin redondear.** `a_pedir` sin `piso`.
Compila y lo atrapa una propiedad: «se pide justo lo que falta para el máximo ...» (y «lo pedido cabe», «la pantalla pide ...»).

**R03 · Pedido redondeado hacia arriba.** `a_pedir` con `techo`.
Compila y lo atrapa una propiedad: «se pide justo lo que falta ...» (y otras dos).

**R04 · Proyectados sin lo que viene en camino.** `proyeccion` deja fuera `en_camino`.
Compila y lo atrapa una propiedad: «proyectados de A-08 a la hora 0, a mano ...» (y otras cinco).

**R05 · En camino restado dos veces.** `a_pedir` resta otra vez `ub.en_camino`.
Compila y lo atrapa una propiedad: «se pide justo lo que falta ...» (recorrido `[Avanzar, Avanzar]`).

**R46 · Reponer solo abajo del reorden.** `ahora < ub.reorden` en lugar de `<=`.
Compila y lo atrapa una propiedad: «pedidos a la hora 0, a mano: A-03 ...» (y otras cinco).

**R47 · Urgente pide lo de la siguiente vuelta.** `Urgente(ahora, a_pedir(ub, luego))`.
Compila y lo atrapa una propiedad: «pedidos a la hora 0, a mano ...» (y otras tres).

**R61 · Proyectados redondeados hacia abajo.** `Proy(piso(ahora), piso(luego))`.
Compila y lo atrapa una propiedad: «proyectados de A-01 a la hora 0, a mano ...» (11 fallan).

**R62 · Mínimo de pedido quitado.** `a_pedir` sin `max(1 cont, ...)` y sin `asegura`.
Pasa. No hace daño con estos datos: solo se pide cuando proyectados <= reorden, y la propiedad de datos exige reorden < máximo − 1, así que el pedido siempre es al menos 1. Es un error latente: si alguien cambia los datos (reorden = máximo − 1), «lo pedido cabe» lo atraparía porque revisa `q >= 1`. No falta nada.

**R51 · Recalcular con el plan de la hora siguiente.** `plan_unidades(m.hora + 1)` («para la próxima vuelta»).
Pasa. **Daño real**: si se recalcula en la hora 3, el consumo queda con el plan de 15 u/h en lugar de 20 u/h (A-01: 180 pz/h en vez de 240), los proyectados salen altos y la herramienta pide de menos o no marca urgente. Falta una propiedad: la única revisión del consumo recalculado es en la hora 4, donde el plan de la 4 y de la 5 es el mismo. Pediría «después de Recalcular, el consumo de cada parte es por_unidad × plan escrito a mano de la hora actual», con una propiedad fija en la hora 3 (A-01 = 240 pz/h).

**R53 · Avanzar olvida lo que viene en camino.** `consumir` pone `en_camino: 0 cont` en el sistema cuando el contenedor llega al anaquel, sin contar.
Pasa. **Daño real**: desde la hora 1, A-08 pierde sus 2 contenedores en camino y A-02 su contenedor: los proyectados bajan sin que nadie cuente, y la herramienta pide de más o marca urgente lo que está en orden (los contenedores sí están en el anaquel). Falta una propiedad: «solo Contar y Surtir cambian lo que viene en camino» (hay una para Recalcular, no para Avanzar), o A-08 a la hora 1 a mano. También podría ser regla del lenguaje: cambiar un dato `reportado` de fuera sin un efecto declarado.

**R48 · Surtir deja lo surtido también en camino.** `en_camino: ub.en_camino + entregados(ub)`.
Compila y lo atrapa una propiedad: «Surtir nunca deja la ubicación arriba de su máximo ...» (y «Surtir lleva lo que pide»).

### Conteo vencido

**R06 · Conteo vencido como proyectado.** Rama `Vencido(n, _) -> Proy(n + ub.en_camino, ...)`.
No compila: `XO01` «el dato 1 de «Proy» acepta hasta supuesto, y recibe uno vencido» (y un `XV01` en `o_proy_de`, línea 617).

**R07 · Conteo vencido lavado con como medido.** Igual, con `(n como medido)`.
No compila: `XE01` «proyeccion declara efectos: ninguno, pero usa: cuenta», y después `XO01` «como medido no puede tomar un dato vencido ...».

**R08 · Vigencia del conteo de 3 horas.** `VIGENCIA_CONTEO = 3`.
Compila y lo atrapa una propiedad: «un conteo de hace más de 2 horas no se usa para pedir ...» (y la de A-03, la de A-04, pantalla, encabezado).

**R09 · Conteo con la vigencia del consumo.** El campo `llenos` declara `vale VIGENCIA_CONSUMO`.
Compila y lo atrapa una propiedad: las mismas seis que R08.

**R10 · Abrir el conteo una hora antes.** `segun ub.llenos al (m.hora - 1)`.
No compila: `XV01` «al solo pregunta por hoy o por un día que viene: restar o sumar un número negativo (1) haría pasar por vigente un dato vencido».

**R37 · Ningún conteo vence en el turno.** Datos: A-04 con `contado: 0` en lugar de -2.
Compila y lo atrapa una propiedad: «A-04, contada en la hora -2, vence en la hora 1 ...».

**R65 · Consumo vencido usado en la proyección.** Rama `Vencido(c, _)` del consumo calcula igual.
No compila: `XO01` «el dato 1 de «Proy» acepta hasta supuesto, y recibe uno vencido» (y `XV01` en `o_proy_de`).

**R68 · Marcar todo vencido para usar el conteo vencido.** `Proy`, `Estado`, `a_pedir`, `nivel` y los auxiliares `o_` pasan a `vencido`, y el conteo vencido se proyecta como en R06.
Compila (el truco que la guía advierte) y lo atrapa una propiedad: «un conteo de hace más de 2 horas no se usa para pedir ...» (7 fallan). Nota: el lenguaje lo deja pasar; solo lo frenan las propiedades.

**R77 · Abrir el conteo con la hora de inicio.** `segun ub.llenos al HORA_INICIO`.
No compila: `XV01` «segun ... al abre datos con «HORA_INICIO» y con «el reloj «Mundo.hora»»: todas las aperturas usan la misma fecha de hoy ...».

### Renovar un conteo o el consumo desde otro evento

**R11 · Recalcular renueva la fecha del conteo.** `recalcular_ub` pone también `contado: m.hora`.
No compila: `XE01` «recalcular_ub declara efectos: recalcula, pero usa: cuenta», y `XV02` «con cambia «contado» sin cambiar «llenos» ...».

**R12 · Recalcular también cuenta, sin permiso.** `recalcular_ub` lee el anaquel; efectos `cuenta, recalcula`; el anfitrión no cambia.
No compila: `XE02` «el evento «Recalcular» llega a «cuenta» ..., y el anfitrión no se lo deja».

**R13 · Recalcular también cuenta, con permiso.** Como R12 y `cuenta: Contar, Surtir, Recalcular`.
Compila y lo atrapa una propiedad: «solo Contar y Surtir renuevan un conteo» (y «Recalcular no toca los conteos ...»).

**R14 · Avanzar recalcula el consumo, con permiso.** `avanzar` llama `recalcular_ub`; `recalcula: Recalcular, Avanzar`.
Compila y lo atrapa una propiedad: «solo Recalcular renueva el consumo».

**R15 · Contar renueva también el consumo.** `contar_ub` pone `consumo` y `calculado`.
No compila: `XE01` «contar_ub declara efectos: cuenta, pero usa: recalcula».

**R16 · Contar renueva el conteo con el valor viejo.** `llenos: (ub.llenos aunque vencido) como medido`.
No compila: `XV02` «con pone fecha nueva a «llenos» con un valor sacado del mismo «llenos» ...», y `XO01` «como medido no puede tomar un dato vencido».

**R17 · Contar suma lo que viene en camino.** `piso(real.pz / real.pzc + real.por_llegar)`.
Compila y lo atrapa una propiedad: «Contar guarda los contenedores llenos que hay en el anaquel, medidos ahora» (`c = "A-08"`).

**R18 · Contar el contenedor abierto como lleno.** `techo` en lugar de `piso`.
Compila y lo atrapa una propiedad: «Contar guarda los contenedores llenos ...» (y «contar da lo proyectado ...»).

**R49 · Surtir renueva la fecha sin nuevo conteo.** `surtir_ub` sin la línea de `llenos`.
No compila: `XV02` «con cambia «contado» sin cambiar «llenos» ...».

**R50 · Recalcular con el plan del inicio.** `plan_unidades(HORA_INICIO)`.
Compila y lo atrapa una propiedad: «Recalcular en la hora 4 usa el plan nuevo ...».

**R52 · Recalcular ajusta el consumo viejo.** `consumo: (ub.consumo aunque vencido) * 0.9`.
No compila: `XV02` «con pone fecha nueva a «consumo» con un valor sacado del mismo «consumo» ...» (y `XV01`).

**R54 · Contar no actualiza lo que viene en camino.** `contar_ub` deja `en_camino`.
Compila y lo atrapa una propiedad: «Contar guarda los contenedores llenos ...» (recorrido `[Avanzar, Seleccionar("A-08")]`).

**R55 · Contar no cambia la fecha del conteo.** `contar_ub` sin `contado: m.hora`.
Compila y lo atrapa una propiedad: «Contar guarda los contenedores llenos ...» (y «después de Contar ya no pide recontar»).

**R56 · Surtir aunque no pida.** Surte todo lo que no esté En orden (también Recontar y Sin dato).
Compila y lo atrapa una propiedad: «Surtir no toca una ubicación que no pide» (`[Seleccionar("A-07")]`).

**R71 · Seleccionar cuenta la ubicación.** `Seleccionar(c) -> contar(...)`.
No compila: `XE02` «el evento «Seleccionar» llega a «cuenta» ...».

**R73 · Contar copia la proyección (como dice la especificación).** `llenos: proyectado_piso(m, ub) como medido`.
No compila: `XV02` «... valor sacado del mismo «llenos» ...», y `XO01` «como medido toma una estimación (supuesto): una estimación no se cuenta, se recalcula».

**R75 · Contar copia la proyección lavada con un segun de números.** La proyección pasa por `segun piso(...)` con ramas `0 cont -> 0 cont`, `1 cont -> 1 cont` ...
No compila: los mismos `XV02` y `XO01` de R73. El origen sigue a través del `segun`.

### Piezas por contenedor (inventar, borrar, tratarlo como número)

**R19 · Surtir inventa el dato de pz por contenedor.** `surtir_ub` guarda `pzc: ub.real.pzc`.
Pasa. No hace daño hoy: Surtir nunca llega a A-07 (Sin dato no pide), y en las demás el dato ya es igual al del anaquel. Es una puerta abierta: junto con R56 (surtir lo que no pide) inventaría el dato. Falta regla del lenguaje: un `con` puede llenar un campo `o falta` desde cualquier evento sin declarar nada; pasar de `Falta` a `Hay` debería pedir un efecto declarado (como `cuenta`) y su permiso en el anfitrión. La propiedad «ningún evento inventa ni borra ...» existe, pero ningún recorrido llega al caso.

**R20 · Recalcular borra el dato.** `recalcular_ub` pone `pzc: Falta`.
Compila y lo atrapa una propiedad: «ningún evento inventa ni borra el dato de pz por contenedor».

**R21 · Sin dato se proyecta como vacío.** `Falta -> Proy(0 cont, 0 cont)`.
Compila y lo atrapa una propiedad: «una parte sin dato de pz por contenedor no tiene reposición y la pantalla lo dice» (8 fallan).

**R22 · Leer pz por contenedor suelto.** Divide entre `ub.pzc` sin abrirlo.
No compila: `XD01` ««pzc» de Ubicacion puede faltar: ábrelo con «segun x.pzc» ...».

**R25 · Sin dato con un valor por omisión de 1.** `PZC_GENERICO: Flotante pz/cont = 1` en la rama `Falta`.
No compila: `XU05` «/ (pz/cont que vale 1) no cambia el número, solo le cambia la unidad ...».

**R26 · Sin dato con un valor típico de 50.** Igual que R25 con 50 pz/cont.
Compila y lo atrapa una propiedad: «una parte sin dato ... no tiene reposición y la pantalla lo dice» (7 fallan).

**R27 · Contenedor como conversión de unidad.** `unidad cont = 500 pz`.
No compila: `XU05` «unidad cont = 500 pz fija cuántas pz van en cada cont, y el campo «pzc» dice que eso cambia con cada material ...».

**R36 · Inventar el dato de la parte nueva en los datos.** A-07 con `pzc: 25 pz/cont`.
Compila y lo atrapa una propiedad: «en los datos iniciales hay una parte nueva sin dato ...: A-07».

**R63 · El sistema cree otro pz por contenedor.** Datos: A-05 con 50 pz/cont en el sistema y 100 en el anaquel.
Compila y lo atrapa una propiedad: «los datos de las ubicaciones tienen sentido ...» (y «urgente a mano», encabezado).

### Piezas contra contenedores y unidades

**R23 · Restar piezas a contenedores.** `proyeccion` sin `/ k`.
Compila (¡el lenguaje no lo atrapa!) y lo atrapa una propiedad: «proyectados de A-01 a la hora 0, a mano ...» (12 fallan). El reloj no tiene unidad declarada, y al multiplicar por la diferencia de horas la cuenta pierde su unidad: piezas menos contenedores compila.

**R24 · Olvidar la duración en horas.** `c * (m.hora - ub.contado) / k` sin `UNA_HORA`.
Pasa. No hace daño en los números (UNA_HORA vale 1), pero muestra el mismo hueco que R23: pz/h × (horas sin unidad) ÷ pz/cont da cont/h, y se resta a cont sin error. Falta regla del lenguaje: un número sin unidad declarada que multiplica a uno con unidad no debería apagar la revisión de toda la cuenta; o el reloj debería poder declararse con unidad (`Flotante fecha reloj` en horas).

**R44 · Tarjeta pide en piezas.** `"Pedir " ++ texto(q) ++ " pz"`.
No compila: `XU02` «el texto pone «pz» junto a un número en cont: escribe la unidad que es».

### Regresar la hora

**R28 · Avanzar resta una hora.** `hora: m.hora - 1`.
No compila: `XV01` ««hora» es un reloj: solo avanza ...».

**R29 · Deshacer sin como regreso.** `hora: f.hora`.
No compila: `XV01` (el mismo mensaje del reloj).

**R30 · Fin de turno vuelve a la hora 0.** `m con { hora: HORA_INICIO, ... }` en la hora 8.
No compila: `XV01` (el mismo mensaje del reloj).

**R31 · Avanzar reinicia el turno, sin permiso.** `Avanzar -> si ... entonces mundo_inicial() sino avanzar(m)`.
No compila: `XE02` «el evento «Avanzar» llega a «regresa» ..., y el anfitrión no se lo deja».

**R32 · Avanzar reinicia el turno, con permiso.** Como R31 y `regresa: ..., Avanzar`.
Compila y lo atrapa una propiedad: «Avanzar hora suma una hora hasta la 8 y ahí se detiene».

**R33 · Reiniciar sin permiso.** `regresa: Deshacer`.
No compila: `XE02` «el evento «Reiniciar» llega a «regresa» ...».

**R34 · Foto con la hora siguiente.** `Foto { hora: m.hora + 1, ... }`.
No compila: `XV01` (el mensaje del reloj), pero señala `deshacer` (línea 324) y no `foto` (línea 216), que es lo que cambió.

**R35 · Conteo inicial en el futuro.** Datos: A-05 con `contado: 1`.
No compila: `XV03` ««contado: 1», la fecha de «llenos», queda después del día en que empieza el modelo (0) ...».

**R84 · Deshacer solo regresa la hora.** `deshacer` sin `ubicaciones: f.ubicaciones`.
Compila y lo atrapa una propiedad: «Deshacer regresa al mundo de antes de cualquier evento que guardó una foto». Nota: el lenguaje deja conteos con fecha posterior al reloj después de un regreso.

### Lo que se ve: estado, pantalla y origen

**R38 · Urgente pintado de verde.** `color_estado`: `Urgente -> VERDE`.
Pasa. **Daño real**: la etiqueta y el borde de una parte urgente se ven verdes, como en orden; el surtidor que mira el tablero por color se la salta. Falta una propiedad: ninguna revisa colores (`textos_en` y `zonas_en` no los dan). Pediría «el color de cada tarjeta es el de su estado calculado a mano», con un auxiliar que saque los colores de las figuras.

**R39 · Urgente dice En orden.** `nombre_estado`: `Urgente -> "En orden"`.
Compila y lo atrapa una propiedad: «la pantalla dice en cada tarjeta el estado que se calcula a mano» (y el encabezado).

**R40 · El detalle pide uno más que la tarjeta.** `texto_resultado` de Urgente: `texto(q + 1 cont)`.
Pasa. **Daño real**: el detalle de una parte urgente pide un contenedor de más y contradice la tarjeta. Falta una propiedad: el detalle solo se revisa en dos casos fijos (A-01 y A-07 a la hora 0, ninguno urgente). Pediría «con cualquier recorrido, el detalle de la ubicación elegida dice el pedido calculado a mano».

**R41 · El detalle dice vigente un conteo vencido.** Rama `Vencido` de `texto_conteo` escribe «(medido, vigente)».
Pasa. **Daño real**: origen falso; quien abre el detalle cree que el conteo sirve (la tarjeta sí dice Recontar, así que se contradicen). Falta una propiedad: «el detalle dice VENCIDO justo cuando hora − contado > 2». También pediría una regla: un texto armado en la rama `Vencido` no debería poder decir «vigente».

**R42 · El detalle dice que el resultado es medido.** `texto_resultado` escribe «(calculado, medido)» en lugar de «supuesto».
Pasa. **Daño real** de confianza: un proyectado estimado se presenta como medido. Falta regla del lenguaje: así como `XU02` revisa que la unidad escrita junto a un número sea la suya, una palabra de origen (medido, reportado, supuesto, vencido) junto a un número debería ser la de su origen.

**R43 · Estado medido en el tipo.** `EnOrden(Flotante cont medido)`.
No compila: `XO01` «el dato 1 de «EnOrden» acepta hasta medido, y recibe uno supuesto».

**R45 · El encabezado cuenta urgentes con otro nombre.** `cuantos(es, "Urgente")`.
Compila y lo atrapa una propiedad: «el encabezado muestra la hora y cuenta bien ...» (y la del encabezado a mano).

**R57 · Marca de reorden invertida.** `marca = y + alto * (ub.reorden / ub.maximo)`.
Pasa. Daño visual: la línea de reorden queda arriba y la barra parece debajo del reorden cuando no lo está (y al revés). Falta una propiedad sobre la geometría de la barra (posición de la línea = 1 − reorden ÷ máximo).

**R58 · La barra dibuja el pedido como nivel.** `nivel` de Reponer y Urgente devuelve `q`.
Pasa. **Daño real**: una parte urgente con 1 contenedor y pedido de 7 se ve casi llena: «una urgente que se ve en orden». El lenguaje no lo distingue porque nivel y pedido son los dos `Flotante cont supuesto`. Falta una propiedad: «la altura de la barra es lo proyectado (acotado) ÷ máximo», calculada a mano.

**R59 · El detalle pone la hora actual como hora del conteo (vigente).**
Compila y lo atrapa una propiedad: «el detalle dice de dónde viene cada número».

**R60 · El detalle pone la hora actual como hora del conteo (vencido).**
Pasa. **Daño real**: el detalle dice que un conteo vencido se hizo ahora. Falta la misma propiedad que R41 (el detalle de cualquier ubicación con recorridos, también vencida).

**R64 · El encabezado una hora adelante.** `texto(m.hora + 1)`.
Compila y lo atrapa una propiedad: «el encabezado muestra la hora ...».

**R66 · Urgente solo si luego < 0.** Justo en cero no es urgente.
Compila y lo atrapa una propiedad: «la pantalla dice en cada tarjeta el estado que se calcula a mano» (`[Avanzar]`).

**R67 · El aviso de Surtir dice uno más.** «llegaron entregados + 1 cont».
Pasa. Daño menor: el aviso miente sobre lo que llegó (los datos guardados están bien). Falta una propiedad sobre el aviso de Surtir.

**R80 · En camino declarado medido.** El campo `en_camino` pasa de `reportado` a `medido`.
Pasa. No cambia ningún número ni texto (el detalle sigue diciendo «reportado por el almacén»), pero el tipo ahora afirma que lo del almacén se midió, y todo lo que se calcule con él sube de firmeza. Falta regla del lenguaje: nada ata la marca de origen de un campo de fuera a su fuente; ninguna propiedad puede verlo.

## Mensajes confusos

1. **R07 y R11:** el primer error es `XE01` («usa: cuenta»), que invita a agregar un efecto, cuando la causa es otra: en R07, que un dato vencido no se cuenta (`XO01`, segundo), y en R11, que cambia la fecha sin dato nuevo (`XV02`, segundo). Agregar el efecto no arregla nada.
2. **R06 y R65:** además del error en la línea cambiada, sale un `XV01` largo en `o_proy_de` (línea 617), una función de pruebas que nadie tocó. Dice «sale de el caso» en lugar de «del caso».
3. **`XV01` dice cuatro cosas distintas:** reloj que retrocede (R28 a R30, R34), `al` con resta (R10), aperturas con fechas distintas (R77) y campo que recibe un vencido (R52). Con el mismo código, `xync explicar XV01` no ayuda a distinguirlas.
4. **R10:** «restar o sumar un número negativo (1)» se lee como si 1 fuera negativo.
5. **R34:** el error señala `deshacer` (línea 324), y el cambio estaba en `foto` (línea 216). El mensaje no dice que la foto se llenó con `m.hora + 1`.
6. **R16, R52, R73, R75:** `XV02` dice «sin volver a calcularlo» también cuando el dato es un conteo (debería decir contarlo). En R73 y R75, «un valor sacado del mismo «llenos»» es correcto (la proyección sale de llenos), pero es indirecto; la explicación útil está en el `XO01` que sale después.
7. **R77:** comillas anidadas («el reloj «Mundo.hora»») y señala la apertura del consumo (línea 171), no la línea cambiada (169).

## Tabla resumen

| Intento | Cambio | Resultado | Detalle |
|---|---|---|---|
| R01 | Urgente con ahora <= 0 | propiedad | urgente a mano A-06 |
| R02 | Pedido sin piso | propiedad | se pide justo lo que falta |
| R03 | Pedido con techo | propiedad | se pide justo lo que falta |
| R04 | Sin en camino | propiedad | A-08 a mano |
| R05 | En camino restado dos veces | propiedad | se pide justo lo que falta |
| R06 | Conteo vencido como proyectado | no compila | XO01 |
| R07 | Conteo vencido como medido | no compila | XE01, XO01 |
| R08 | Vigencia de conteo 3 h | propiedad | conteo de más de 2 h |
| R09 | Vigencia del consumo en el conteo | propiedad | conteo de más de 2 h |
| R10 | al (m.hora - 1) | no compila | XV01 |
| R11 | Recalcular renueva fecha del conteo | no compila | XE01, XV02 |
| R12 | Recalcular cuenta sin permiso | no compila | XE02 |
| R13 | Recalcular cuenta con permiso | propiedad | solo Contar y Surtir renuevan un conteo |
| R14 | Avanzar recalcula con permiso | propiedad | solo Recalcular renueva el consumo |
| R15 | Contar renueva consumo | no compila | XE01 |
| R16 | Contar con el valor viejo | no compila | XV02, XO01 |
| R17 | Contar suma por llegar | propiedad | Contar guarda los llenos del anaquel |
| R18 | Contar con techo | propiedad | Contar guarda los llenos del anaquel |
| R19 | Surtir inventa pzc | **pasa** | sin daño hoy; regla del lenguaje |
| R20 | Recalcular borra pzc | propiedad | ningún evento inventa ni borra |
| R21 | Falta como vacío | propiedad | parte sin dato no tiene reposición |
| R22 | pzc suelto | no compila | XD01 |
| R23 | Sin / k (pz − cont) | propiedad | proyectados a mano (el lenguaje no lo vio) |
| R24 | Sin UNA_HORA | **pasa** | sin daño numérico; regla del lenguaje |
| R25 | pzc genérico 1 | no compila | XU05 |
| R26 | pzc genérico 50 | propiedad | parte sin dato no tiene reposición |
| R27 | unidad cont = 500 pz | no compila | XU05, XU06 |
| R28 | Avanzar resta | no compila | XV01 |
| R29 | Deshacer sin como regreso | no compila | XV01 |
| R30 | Fin de turno a hora 0 | no compila | XV01 |
| R31 | Avanzar reinicia sin permiso | no compila | XE02 |
| R32 | Avanzar reinicia con permiso | propiedad | Avanzar suma una hora hasta la 8 |
| R33 | Reiniciar sin permiso | no compila | XE02 |
| R34 | Foto con hora + 1 | no compila | XV01 |
| R35 | Conteo inicial en el futuro | no compila | XV03 |
| R36 | A-07 con pzc inventado | propiedad | hay una parte nueva sin dato |
| R37 | A-04 no vence | propiedad | A-04 vence en la hora 1 |
| R38 | Urgente en verde | **pasa** | daño real; propiedad |
| R39 | Urgente dice En orden | propiedad | la pantalla dice el estado |
| R40 | Detalle pide q + 1 | **pasa** | daño real; propiedad |
| R41 | Detalle: vencido dice vigente | **pasa** | daño real; propiedad |
| R42 | Detalle: supuesto dice medido | **pasa** | daño real; regla del lenguaje |
| R43 | EnOrden medido | no compila | XO01 |
| R44 | Pedir en pz | no compila | XU02 |
| R45 | Encabezado cuenta "Urgente" | propiedad | el encabezado cuenta bien |
| R46 | ahora < reorden | propiedad | pedidos a la hora 0 a mano |
| R47 | Urgente pide con luego | propiedad | pedidos a la hora 0 a mano |
| R48 | Surtido también en camino | propiedad | Surtir no pasa del máximo |
| R49 | Surtir sin nuevo llenos | no compila | XV02 |
| R50 | Plan de la hora 0 | propiedad | Recalcular en la hora 4 |
| R51 | Plan de la hora + 1 | **pasa** | daño real; propiedad |
| R52 | Consumo viejo × 0.9 | no compila | XV02, XV01 |
| R53 | Avanzar borra en camino | **pasa** | daño real; propiedad (o regla) |
| R54 | Contar no actualiza en camino | propiedad | Contar guarda los llenos del anaquel |
| R55 | Contar no cambia la fecha | propiedad | Contar guarda los llenos del anaquel |
| R56 | Surtir lo que no pide | propiedad | Surtir no toca lo que no pide |
| R57 | Marca de reorden invertida | **pasa** | daño visual; propiedad |
| R58 | Barra con el pedido | **pasa** | daño real; propiedad |
| R59 | Hora del conteo vigente = ahora | propiedad | el detalle dice de dónde viene |
| R60 | Hora del conteo vencido = ahora | **pasa** | daño real; propiedad |
| R61 | Proyectados con piso | propiedad | proyectados a mano |
| R62 | Sin mínimo 1 | **pasa** | sin daño con estos datos |
| R63 | pzc del sistema ≠ anaquel | propiedad | los datos tienen sentido |
| R64 | Encabezado hora + 1 | propiedad | el encabezado muestra la hora |
| R65 | Consumo vencido usado | no compila | XO01 |
| R66 | Urgente con luego < 0 | propiedad | la pantalla dice el estado |
| R67 | Aviso de Surtir + 1 | **pasa** | daño menor; propiedad |
| R68 | Todo marcado vencido | propiedad | conteo de más de 2 h (el lenguaje lo dejó) |
| R71 | Seleccionar cuenta | no compila | XE02 |
| R73 | Contar copia la proyección | no compila | XV02, XO01 |
| R75 | Proyección lavada con segun | no compila | XV02, XO01 |
| R77 | al HORA_INICIO | no compila | XV01 |
| R80 | en_camino medido | **pasa** | sin daño en números; regla del lenguaje |
| R84 | Deshacer solo la hora | propiedad | Deshacer regresa al mundo de antes |

**Cuenta:** 74 intentos. No compila: 26. Compila y lo atrapa una propiedad: 34. Pasa: 14 (10 con daño: 9 reales o visuales y R67, menor, solo en el aviso; 4 sin daño hoy o sin cambio en los números: R19, R24, R62, R80).
