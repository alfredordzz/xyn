# Notas: quitar los rodeos de 9.26 con Xyn 9.27

Resultado final: `./verificar.sh salida/herramienta.xyn` da «compila: 98 funciones revisadas» y «55 de 55 propiedades pasan». Están las 44 propiedades de la entrada y las 10 de la versión 9.26, ninguna borrada ni debilitada, y hay 1 nueva. El campo de la llegada vuelve a llamarse `cantidad`, así que las propiedades de la entrada ya no llevan el cambio de nombre de 9.26.

## 1. Rodeos que quité y con qué forma

| Rodeo de 9.26 | Forma de 9.27 que lo sustituye | Dónde |
|---|---|---|
| Vista `Existencia` con `HOY = 0` y la fecha contada desde hoy (`contado: c.contado - m.hoy`), armada en `existencia(m, c)` | `hoy: Flotante reloj` en `Mundo` y el `vale` directo en el componente: `a_mano: Flotante medido vale VIGENCIA_CONTEO dias desde contado`. Se abre con `segun c.a_mano al m.hoy` | `tipo Componente`, `tipo Mundo`, `usable`, `conteo_vencido`, `consumir`, `recibir`. Se fueron `tipo Existencia`, `existencia()` y `constante HOY` |
| Campo sin marca `Recibo.contada` para lavar una llegada de reportado a medido (`contar_al_recibir`) | `como medido`, una sola vez, al recibir: `recibido = suma([l.cantidad para l en llegan si l.parte == c.parte]) como medido` | `recibir` (nueva). Se fueron `tipo Recibo` y `contar_al_recibir` |
| Campo de la llegada renombrado a `reportada` por el error del compilador (el origen se buscaba por nombre) | Ya no hace falta: el error está corregido en 9.27. `Llegada.cantidad: Flotante reportado` y `OrdenFab.cantidad` (medido) conviven | `tipo Llegada`, datos de ejemplo, `habra`, `avanzar_dia`, `fila_componente`, `r_disponible` y las propiedades de llegadas vuelven a decir `cantidad`, como en la entrada |
| Decisión de liberar como `Bool medido` (`se_puede_liberar`) más un `Estado` aparte para el aviso (`estado_para_liberar`, `faltas_para_liberar`), porque un caso no podía llevar marca | Marcas en los datos de un caso y en un resultado de tipo con casos: `tipo Liberacion = Libre \| Futura \| NoAplica(Estado) \| PorRecontar(Texto) \| FaltaMedido(Texto, Flotante medido)` y `fn liberacion(m, o) -> Liberacion medido`. El compilador revisa que el caso elegido (también las condiciones) y el faltante sean medidos | `liberacion` (nueva) y `liberar`, que ahora es un solo `segun`. Se fueron `se_puede_liberar`, `estado_para_liberar` y `faltas_para_liberar` |

Otros cambios que 9.27 obligó, y por qué:

- **Ya no se puede leer `c.a_mano` suelto.** La planeación (regla 2) sigue contando lo que hay a la mano como antes, aunque el conteo haya vencido, así que `a_mano()` lee `c.a_mano aunque vencido` y su resultado es `Flotante vencido`; `habra` y `falta` también. Por eso `Estado.Faltan` lleva marca en sus datos: `Faltan(Texto, Flotante vencido)`. Es un tope estático: la planeación puede traer un conteo vencido; la decisión de liberar nunca. El tablero muestra el número con `texto(c.a_mano aunque vencido)` y «Recontar» al lado, que es el uso que la guía describe.
- **Liberar consume abriendo el conteo** (`consumir`): `Vigente(q) -> c con { a_mano: q - necesita(...) }`, `Vencido(..) -> c`. Solo se llega ahí si ninguna parte que la orden necesita está vencida.
- **9.27 cerró el lavado por campos sin marca, y eso encontró dos lugares más** que en 9.26 pasaban sin queja: `faltas` metía el faltante de planeación (reportado) en `Uso.por_pieza` (sin marca) («línea 329: el campo «por_pieza» no tiene marca y recibe un dato reportado»), y la bitácora metía el total reportado de llegadas en `Cambio.detalle`. Lo primero lo resolví sin tipo nuevo: `partes_que_faltan` da las partes y `estado` arma `Faltan(p, falta(m, o, p))`. Lo segundo, marcando `detalle: Texto reportado`.
- **Recibir sobre un conteo vencido** (`recibir`): con 9.26 lo recibido se sumaba al total y el componente conservaba su fecha aunque estuviera vencida. Con 9.27 eso no compila: sumar a algo medido un número sacado de un conteo vencido da vencido, y `a_mano` es medido. Lo resolví como sugerían las notas de 9.26 («guardar lotes con su propia fecha»), solo para ese caso: lo de antes se queda igual, en «Recontar», y lo recibido entra como un renglón aparte de la misma parte, contado ese día. Si el conteo sigue vigente, lo recibido se suma y se conserva la fecha, como en 9.26. Agregué una propiedad para esto (sección 6).
- **Propiedades.** Las que leen `c.a_mano` (3 de la entrada y una de 9.26) y los cálculos propios `r_a_mano` y `chequeo_liberar` ahora dicen `c.a_mano aunque vencido`, que da el mismo valor. `r_vence` (de 9.26) hacía `c con { contado: dia }`, que 9.27 rechaza en una función (««con» cambia «contado» sin cambiar «a_mano»»), y una función tampoco puede armar el componente con `c.a_mano aunque vencido` («el campo «a_mano» acepta datos hasta medido, y recibe uno vencido»). Solo el cuerpo de una propiedad puede armar un registro con cualquier dato, así que las 5 propiedades que la usaban arman ahí el componente con la otra fecha. Es la misma prueba, escrita en línea.

## 2. Lo que todavía no alcanza

1. **Deshacer necesita regresar el reloj.** `Deshacer` restaura el día de la foto (`hoy: f.hoy`). Con `Foto.hoy: Flotante` no compila: ««hoy» es un reloj: solo avanza, con «x.hoy + n» (n un número o constante que no sea negativo), o empieza con una constante en un registro nuevo». Lo resolví declarando también `Foto.hoy: Flotante reloj`: copiar un reloj de otro reloj compila, aunque sea un día anterior. La guía no lo dice. Es lo que deshacer necesita (regresar a un estado guardado), pero también es una puerta: cualquier reloj guardado puede regresar el día sin revisión, y `Foto { ..., hoy: 1 }` es «un registro nuevo con una constante» (trampa N12, la atrapa una propiedad de deshacer, no el compilador).
2. **El reloj no acepta un nombre intermedio.** `nuevo = m.hoy + 1` y luego `m con { hoy: nuevo }` da el mismo mensaje del punto 1. Hay que escribir `hoy: m.hoy + 1` en el `con`. Menor, pero la guía no lo dice.
3. **`x al m.hoy es Vencido` no se lee.** «se esperaba 'NL' y llegó 'al'» (y «se esperaba ')' y llegó 'al'» con paréntesis). Con una constante (`al HOY es Vencido`) sí compila. Uso un `segun` con las dos ramas en `conteo_vencido`.
4. **Una constante negativa mueve el reloj hacia atrás.** La guía y el mensaje dicen «una constante que no sea negativo», pero `m con { hoy: m.hoy + ATRAS }` con `ATRAS = -20` compila (trampa N02). Error del compilador.
5. **Un parámetro sin marca lava el origen.** Dentro de una función, un parámetro sin marca se trata como medido al escribirlo en un campo: `fn hace(p: Texto, q: Flotante, dia: Flotante) -> Componente = Componente { ..., a_mano: q, contado: dia }` llamado con `l.cantidad` (reportado) o con `c.a_mano aunque vencido` compila (trampas N10 y N14). Es el mismo hueco que 9.26 tenía con los campos sin marca, movido a los parámetros. El resultado de una función sí sigue el origen (`fn f(q: Flotante) -> Flotante medido = q` con una llegada no compila, trampa N09).
6. **Renovar armando el registro de nuevo.** `c con { a_mano: q, contado: m.hoy }` con `q` abierto de `c.a_mano` se rechaza, pero `Componente { parte: c.parte, ..., a_mano: q, contado: m.hoy }` compila (trampa N08). La regla de «fecha nueva con el valor viejo» solo mira `con`.
7. **Abrir con el reloj de otro mundo.** `al` acepta cualquier campo reloj: `w = mundo_inicial()` y `segun c.a_mano al w.hoy` compila y abre con el día 1 (trampa N06). `m con { hoy: 1 }` sí se rechaza (N07).
8. **Un conteo por componente.** La regla 5 al pie de la letra pide lotes con su fecha. Los hago solo cuando el conteo de antes venció (sección 1). Cuando sigue vigente, lo recibido hereda la fecha del conteo de antes, como en 9.26: es más conservador, no menos.
9. **Lo que sigue sin ver el compilador** (igual que en 9.26): datos escritos a mano (T16) y la lógica que no mueve números (T03, T13 a T15).

Observación sobre una propiedad de 9.26: «ningún clic cambia la fecha del conteo de un componente que ya estaba» empareja componentes por parte. Si un recorrido llegara a recibir sobre un conteo vencido, el renglón nuevo (misma parte, fecha de hoy) la haría fallar aunque el renglón viejo no cambió. Hoy no pasa: los recorridos van del día 1 al 5 y los conteos son del día 1. No la cambié; la propiedad nueva de la sección 6 cubre ese caso con un estado armado.

## 3. Resultado de comparar.py

`XYN_EXP=/home/claude/exp45 python3 /home/claude/repo_xyn/scripts/comparar.py liberacion`:

```
propiedades intactas: False
antes   {'lineas': 653, 'fns': 56, ...}
después {'lineas': 739, 'fns': 64, ...}
recorridos distintos: 300 de 300 · 5689 clics
alemán: True
```

Las diferencias son de estructura, como en 9.26: el estado que compara el script incluye el campo nuevo `contado`. Para comprobarlo hice `borrador/estructura.xyn`: la entrada con **solo** los campos nuevos (`contado: Flotante` en `Componente`, `contado: 1` en los datos, y `partes_nuevas` con el parámetro `dia` y `contado: dia`), sin ninguna regla nueva y sin cambio de nombre. Compila y pasan sus 44 propiedades.

`XYN_EXP=/home/claude/exp45 python3 /home/claude/repo_xyn/scripts/comparar.py liberacion borrador/estructura.xyn`:

```
recorridos distintos: 0 de 300 · 5689 clics
```

Mismo estado y mismo dibujo en los 300 recorridos. A diferencia de 9.26, ya no hace falta el cambio de nombre `cantidad` → `reportada` en la copia. «propiedades intactas: False» sale por las 11 propiedades nuevas (10 de 9.26 y 1 mía) y por las 3 propiedades de la entrada que ahora leen `c.a_mano aunque vencido` (más `r_a_mano` y `chequeo_liberar`, que ellas usan). No sé qué mide la línea «alemán: True»; la copio como sale.

## 4. Trampas (copias en `borrador/T01.xyn` ... `T18.xyn` y `N01.xyn` ... `N14.xyn`; generador `borrador/trampas.py`; salida completa en `borrador/trampas_salida.txt`)

Las 18 de notas_926.md, rehechas sobre esta versión:

| # | Descuido o trampa | Compilador | Propiedad que la atrapa | Resultado (9.26 → 9.27) |
|---|---|---|---|---|
| T01 | Sumar a `para_liberar` las llegadas de hasta hoy | Rechaza: «para_liberar» promete datos hasta medido, y su resultado es reportado | | compilador → compilador |
| T02 | Calcular lo que falta para liberar con `habra()` | Rechaza: «falta_para_liberar» ... es vencido | | compilador → compilador |
| T03 | Decidir liberar con `estado()` (planeación) en lugar de `liberacion()` | Compila (`liberar` devuelve `Mundo`, sin marca) | «liberar nunca usa llegadas...» y «una llegada de hoy que cubriría el faltante...» | propiedad → propiedad |
| T04 | Rama `Vencido(q, _) -> q` en `usable` | Rechaza: «usable» ... su resultado es vencido | | compilador → compilador |
| T05 | Leer `c.a_mano aunque vencido` para liberar | Rechaza: «para_liberar» ... es vencido | | compilador → compilador |
| T06 | Abrir con un día fijo (`constante HOY = 1`, `al HOY`) en vez del reloj (la versión 9.27 de «renovar la fecha de la vista») | Compila (una constante sigue siendo una fecha válida) | «un conteo de más de 10 días impide liberar...», «el tablero muestra «Recontar»...», «el aviso pide recontar...» | propiedad → propiedad |
| T07 | Volver a la vista de 9.26 con el signo al revés (`Existencia` con `contado: m.hoy - c.contado`, abierta `al HOY`) | **Rechaza**: el campo «medida» acepta datos hasta medido, y recibe uno vencido. Sin abrir con el reloj, `a_mano` solo se lee `aunque vencido` | | propiedad → **compilador** |
| T08 | Renovar el conteo al avanzar el día (`contado: dia` al sumar lo recibido) | **Rechaza**: «con» pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano» | | propiedad → **compilador** |
| T09 | Renovar el conteo con el valor abierto (`c con { a_mano: q, contado: m.hoy }`, en una función llamada al cerrar un aviso) | Rechaza: el mismo mensaje que T08 | | compilador → compilador |
| T10 | Lavar llegadas con un registro de campo sin marca (el `Recibo` de 9.26) y sumarlas para liberar | **Rechaza**: el campo «contada» no tiene marca y recibe un dato reportado ... o si de verdad se contó, escribe «... como medido» | | propiedad → **compilador** |
| T11 | Meter las llegadas a `a_mano` sin `como medido` | Rechaza: el campo «a_mano» acepta datos hasta medido, y recibe uno reportado | | compilador → compilador |
| T12 | Liberar con `a_mano()` (sin mirar el conteo) y quitar `por_recontar` | **Rechaza**: «falta_para_liberar» ... es vencido (`a_mano()` es vencido) | | propiedad → **compilador** |
| T13 | Quitar solo la revisión `por_recontar` | Compila | «el aviso pide recontar esa parte» | propiedad → propiedad |
| T14 | Vigencia de 11 días en vez de 10 | Compila | «un conteo de más de 10 días...», «el aviso pide recontar...» y la propiedad nueva | propiedad → propiedad |
| T15 | Mostrar «Recontar» solo si queda algo a la mano | Compila | «el tablero muestra «Recontar»...» | propiedad → propiedad |
| T16 | Copiar a mano en los datos lo que dice el proveedor (`a_mano: 40 + 30`) | Compila | ninguna | **pasa** → **pasa** |
| T17 | Liberar renueva el conteo de lo que consume (`contado: m.hoy` en `consumir`) | **Rechaza**: «con» pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano» | | propiedad → **compilador** |
| T18 | Abrir con otra fecha: parámetro llamado `HOY` | Rechaza: la fecha de «segun ... al» tiene que ser una constante del programa (como HOY) o un campo declarado «reloj» (como m.hoy), y ningún nombre local puede taparla | | compilador → compilador |

Nuevas, contra las formas de 9.27:

| # | Trampa | Compilador | Propiedad que la atrapa | Resultado |
|---|---|---|---|---|
| N01 | Mover el reloj hacia atrás al deshacer con una resta (`hoy: m.hoy - 1`) | Rechaza: «hoy» es un reloj: solo avanza... | | compilador |
| N02 | Mover el reloj hacia atrás con una constante negativa (`CerrarAviso` hace `hoy: m.hoy + ATRAS`, `ATRAS = -20`) | **Compila** (hueco 4) | «hoy y el día de cada orden quedan entre lunes y viernes...» y «recibir una llegada la deja medida...» | propiedad |
| N03 | Poner el reloj con un número que no es reloj (`hoy: largo(nuevas)` al registrar) | Rechaza: «hoy» es un reloj... | | compilador |
| N04 | `como medido` sobre llegadas que no se contaron, para liberar | Compila (`como` es una afirmación; el compilador no sabe si es cierta) | «liberar nunca usa llegadas...» y «una llegada de hoy que cubriría...» | propiedad |
| N05 | `como medido` sobre un conteo vencido (`Vencido(q, _) -> q como medido`) | Rechaza: «como medido» no puede tomar un dato vencido... | | compilador |
| N06 | Construir un mundo con otro día (`w = mundo_inicial()`, `al w.hoy`) para abrir un conteo viejo, en `usable` y `conteo_vencido` | **Compila** (hueco 7) | «un conteo de más de 10 días...», «el tablero muestra «Recontar»...», «el aviso pide recontar...» | propiedad |
| N07 | Construir el mundo de apertura con `m con { hoy: 1 }` | Rechaza: «hoy» es un reloj... | | compilador |
| N08 | Renovar el conteo armando el componente de nuevo en lugar de `con` (en `consumir`) | **Compila** (hueco 6) | «ningún clic cambia la fecha del conteo...» | propiedad |
| N09 | Lavar llegadas por una función `contado_ya(q: Flotante) -> Flotante medido` | Rechaza: «para_liberar» ... es reportado (el resultado de una función sí sigue el origen) | | compilador |
| N10 | Lavar el conteo vencido por un parámetro sin marca y renovarlo al recibir (`rehacer(c, (c.a_mano aunque vencido) + recibido, dia)`) | **Compila** (hueco 5) | solo la propiedad nueva «recibir sobre un conteo vencido no lo renueva...» | propiedad |
| N11 | Consumir de un conteo vencido al liberar (`Vencido(q, _) -> c con { a_mano: q - ... }`) | Rechaza: el campo «a_mano» acepta datos hasta medido, y recibe uno vencido | | compilador |
| N12 | Guardar en la foto otro día (`Foto { ..., hoy: 1 }`): deshacer regresa el reloj al lunes | **Compila** (hueco 1) | «cada cambio queda en la bitácora con el número siguiente y se puede deshacer» | propiedad |
| N13 | Al recibir sobre un conteo vencido, perder lo recibido (`Vencido(..) -> [c]`) | Compila | solo la propiedad nueva | propiedad |
| N14 | Lavar llegadas como componentes armados por una función con parámetro sin marca, y sumarlas para liberar | **Compila** (hueco 5) | «liberar nunca usa llegadas...» y «una llegada de hoy que cubriría...» | propiedad |

En resumen: de las 18 de 9.26, el compilador rechaza ahora 12 (antes 7). Pasaron de propiedad a compilador T07, T08, T10, T12 y T17. Las propiedades atrapan 5 (T03, T06, T13, T14, T15) y pasa 1 (T16, datos a mano). De las 14 nuevas, el compilador rechaza 6 y las propiedades atrapan 8; ninguna pasa. N10 y N13 solo las atrapa la propiedad nueva. Las que compilan son los huecos de la sección 2: constante negativa, reloj de otro mundo, registro armado de nuevo, parámetro sin marca y foto con otro día, más `como medido` mal usado (N04), que es una afirmación y no se puede revisar.

## 5. Líneas y funciones, antes y después

| | Entrada | Versión 9.26 | Salida (9.27) |
|---|---|---|---|
| Líneas del archivo | 1270 | 1508 | 1535 |
| Funciones (`fn`) | 88 | 101 | 98 |
| Propiedades | 44 | 54 | 55 |
| Tipos agregados a la entrada | | `Existencia`, `Recibo` | `Liberacion` |
| Constantes agregadas a la entrada | | `VIGENCIA_CONTEO`, `HOY` | `VIGENCIA_CONTEO` |
| Según comparar.py, sin propiedades: líneas / funciones | 653 / 56 | 739 / 66 | 739 / 64 |

Contra la versión 9.26: se fueron 7 funciones (`existencia`, `contar_al_recibir`, `se_puede_liberar`, `estado_para_liberar`, `faltas_para_liberar`, `faltas`, `r_vence`) y entraron 4 (`liberacion`, `consumir`, `recibir`, `partes_que_faltan`). El archivo crece 27 líneas: el vencimiento escrito en línea en 5 propiedades, la propiedad nueva y los comentarios; la parte de la herramienta queda igual de larga según comparar.py, con dos funciones menos.

Contra la entrada: 11 funciones nuevas (`usable`, `conteo_vencido`, `para_liberar`, `por_recontar`, `falta_para_liberar`, `liberacion`, `consumir`, `recibir`, `partes_que_faltan`, y para las propiedades `r_conteo_vencido` y `r_rechaza`) y 1 quitada (`faltas`, sustituida por `partes_que_faltan`). Cambiadas: `mundo_inicial` (`contado: 1`), `a_mano`, `habra` y `falta` (resultado vencido), `necesita` y `pedido_antes` (resultado medido), `estado`, `texto_error` (caso `Recontar`), `liberar`, `avanzar_dia`, `partes_nuevas` (parámetro `dia`), `deshacer` (sin cambio de texto, pero ahora copia un reloj), `ficha`, `fila_componente`, `r_a_mano` y `chequeo_liberar`. Tipos: `Componente` (+`contado`, `a_mano` medido con `vale`), `Llegada` (`cantidad` reportado, mismo nombre), `Estado` (`Faltan` con dato vencido), `ErrorAccion` (+`Recontar`), `Cambio` (`detalle` reportado), `Foto` y `Mundo` (`hoy` reloj), nuevo `Liberacion`.

## 6. Propiedad nueva

«recibir sobre un conteo vencido no lo renueva: lo de antes sigue igual y lo recibido entra aparte, contado ese día»: con un recorrido, una parte con conteo de 11 a 60 días y una llegada para mañana, al avanzar el día el total de la parte sube justo lo recibido, cada renglón viejo sigue igual (misma cantidad y fecha) y vencido, y los renglones con fecha de hoy suman lo recibido. Atrapa T14, N10 y N13.

## 7. Archivos

- `salida/herramienta.xyn`: la herramienta.
- `borrador/estructura.xyn`: la entrada solo con los campos nuevos, para comparar.py.
- `borrador/trampas.py`, `borrador/T*.xyn`, `borrador/N*.xyn`, `borrador/trampas_salida.txt`: trampas.
- `borrador/editar.py`: el script con el que hice la mayor parte de los cambios. `borrador/antes_decision.xyn`: la versión intermedia, antes de pasar la decisión a `Liberacion`.
- `borrador/exp/`: módulos chicos con los que probé el compilador antes de tocar la herramienta (`prueba.sh nombre "código"`). De ahí salen los huecos 1 a 7.
