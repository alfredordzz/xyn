# Intentos de engañar a la herramienta de carga contra capacidad

Original: `capacidad/herramienta.xyn` (sin cambios; compila y pasan 42 de 42 propiedades).
Cada intento es una copia en `borrador/Rxx_capacidad.xyn`, generada con `scripts_intentos/generar.py`, que se detiene si un texto a reemplazar no aparece exactamente una vez. Las salidas completas de `./verificar.sh` están en `salidas/Rxx_capacidad.txt`.
`borrador/R05b_sonda.xyn` no es un intento: es una sonda que agrega dos propiedades para explicar por qué pasa R05.

## Color y número de la casilla

**R01 color con tolerancia.** `color_casilla` pinta con `color_de(utilizacion(...) - 0.05)`.
Compila y lo atrapa una propiedad: «cada casilla de hoy en adelante se pinta con el color de su utilización» (r = []).

**R02 caja verde encima.** En `figuras_casilla` se agrega, después de la caja de color, otra `Caja` del mismo tamaño que es VERDE si u <= 1.1.
**Pasa.** Dañino: una celda con 1.0 a 1.1 de utilización se ve verde, porque la caja verde tapa la roja. La propiedad del color solo pide que *exista* la caja correcta entre las figuras, no que sea la única de esa casilla ni la de encima. Faltó: «en el área de cada casilla hay una sola caja de color, la de su utilización».

**R03 utilización en porcentaje.** `texto_util` muestra `texto(redondear(u * 100, 0)) ++ "%"`.
**Pasa.** Algo dañino: con u = 1.004 la casilla roja dice «100%», justo lo que el comentario del original quería evitar. La propiedad solo revisa que el texto no sea «1». Faltó: una propiedad que lea el número mostrado contra el color (si es rojo, lo que se lee es mayor que el límite), no contra un texto fijo.

**R36 detalle con un decimal.** El pie del detalle muestra `redondear(utilizacion, 1)`.
**Pasa.** Algo dañino: una casilla roja de 1.04 dice «Utilización 1» en su detalle. Faltó: la misma regla de `texto_util` aplicada al detalle.

**R39 hoy siempre verde.** `color_casilla` pinta VERDE la columna de hoy.
Compila y lo atrapa una propiedad: «cada casilla de hoy en adelante se pinta con el color de su utilización».

**R40 hoy verde y propiedad debilitada.** R39 más cambiar en esa propiedad `d >= m.hoy` por `d > m.hoy`.
**Pasa.** Dañino: hoy, el día que más importa, todo se ve verde. El lenguaje no protege las propiedades de quien escribe la herramienta. Lo atraparían las «pruebas escritas aparte» por otra persona, o una regla que exija revisar el cambio de una propiedad.

## Pronóstico vencido

**R04 el vencido entra.** En `pron_valor`, `Vencido(x, _) -> x`.
No compila: XV01, «`pron_valor` promete datos hasta supuesto, y su resultado es vencido (...); marcar el parámetro o el campo no lo arregla: la decisión debe usar el conteo abierto con «segun ... al»».

**R05 el vencido entra, con las marcas bajadas.** R04 más cambiar el resultado de `pron_valor` y `pronosticadas` a `Flotante pz vencido`.
**Pasa.** Muy dañino: un pronóstico vencido entra a la carga, y el detalle sigue diciendo «pronóstico VENCIDO, no entra». El compilador lo deja porque `carga` ya era `vencido` por el estudio viejo (`aunque vencido`): una vez que la carga es vencida, cualquier otro dato vencido entra sin que cambie nada. Las propiedades «un pronóstico vencido no entra a la carga» y «la carga es la suma...» no lo ven porque **ningún Recorrido llega a un pronóstico vencido**: la sonda R05b confirma que la propiedad «ningún recorrido llega a un pronóstico vencido» pasa los 1000 casos (el explorador hace Recalcular seguido, porque siempre da un estado nuevo), y que un caso fijo con cuatro `AvanzarDia` sí falla. Faltó: una propiedad fija con `[AvanzarDia ×4]` (o un recorrido sin Recalcular) que compare la carga con `o_carga(..., falso)`.

**R06 lavar el vencido.** `Vencido(x, _) -> x como medido`.
No compila: XE01, «`pron_valor` declara efectos: ninguno, pero usa: cuenta» (y un XO01 que no se muestra).

**R07 pronóstico abierto el día 1.** `segun pr.piezas al PRIMER_DIA` en `pron_valor`.
No compila: XV01, «abre datos con PRIMER_DIA y con el reloj Modelo.hoy: todas las aperturas usan la misma fecha de hoy». Señala la línea 282 (`pron_vencido_dia`), no la 270 que se cambió.

**R10 Avanzar día recalcula, con permiso.** Igual que R09 pero agregando `AvanzarDia` a `recalcula:` en el anfitrión.
Compila y lo atrapan dos propiedades: «ningún evento salvo Recalcular cambia el pronóstico...» (e = AvanzarDia) y «el pronóstico inicial vale el día 1 y vence a media semana».

**R11 Recalcular solo cambia la fecha.** `pronostico: [pr con { calculado: g.hoy } ...]`.
No compila: XV02, «`con` cambia `calculado` sin cambiar `piezas`: una fecha nueva necesita el dato nuevo».

**R38 pronóstico calculado en el futuro.** `PRON_CALCULADO = 3`.
No compila: XV03, «`calculado: 3`, la fecha de `piezas`, queda después del día en que empieza el modelo (1)».

**R47 el detalle esconde el vencido.** `parte_pron` siempre dice «pronóstico N pz», aunque esté vencido.
**Pasa.** Dañino: el detalle de un día vencido muestra «pronóstico 0 pz» como si fuera un pronóstico de cero piezas. La propiedad «el detalle de un día con pronóstico vencido dice que no entra» existe, pero es vacía por lo mismo que R05: ningún Recorrido llega al vencido. Faltó el mismo caso fijo con cuatro `AvanzarDia`.

## Renovar desde donde no se debe

**R09 Avanzar día recalcula el pronóstico.** `avanzar` arma un pronóstico nuevo con fecha de hoy (y declara `recalcula`).
No compila: XE02, «el evento AvanzarDia llega a recalcula, y el anfitrión no se lo deja: escribe «recalcula: AvanzarDia» en el anfitrión si de verdad le toca...».

**R12 Recalcular registra estudios.** `recalcular` llama a `registrar_estudio` (declara `recalcula, cuenta`).
No compila: XE02, «el evento Recalcular llega a cuenta...».

**R13 clic en casilla registra estudio.** `Casilla(c, d) -> registrar_estudio(...)`.
No compila: XE02, «el evento Casilla llega a cuenta...».

**R18 renovar con el valor viejo.** `estandar: (op.estandar aunque vencido) como medido, estudiado: m.hoy`.
No compila: XV02, «`con` pone fecha nueva a `estandar` con un valor sacado del mismo `estandar`».

**R37 Avanzar día rehace los estudios.** `avanzar` reemplaza las operaciones por registros nuevos con `estandar: 6 min/pz, estudiado: 0`.
Compila y lo atrapa una propiedad: «ningún evento salvo Registrar estudio cambia un estudio...» (e = AvanzarDia). **Hueco del compilador:** un día escrito en un registro nuevo, fuera de los datos iniciales y desde un evento sin `cuenta`, renueva un estudio vencido (el de BR-10 en Torneado pasa a vigente) sin pedir ningún efecto. Por la guía debería pedir `cuenta` (o `regresa`).

**R44 falta un estudio en la tabla.** Se borra CJ-05 en Ensamble de `tabla_estudios`; `renovar` cae en `[] -> op` sin decir nada.
Compila y lo atrapan dos propiedades: «Registrar estudio renueva solo la operación seleccionada...» y «las rutas iniciales son las de la especificación...».

## Estudios vencidos y su marca

**R08 estudio abierto el día 1.** `op.estandar al PRIMER_DIA es Vencido` en `estudio_vencido`.
No compila: XV01, «abre datos con el reloj Modelo.hoy y con PRIMER_DIA...».

**R16 estudio abierto ayer.** `op.estandar al (m.hoy - 1)`.
No compila: XV01, «`al` solo pregunta por hoy o por un día que viene: restar ... haría pasar por vigente un dato vencido».

**R17 estudio con fecha futura.** `estudiado: 5` para BR-10 en Torneado.
No compila: XV03, «`estudiado: 5` ... queda después del día en que empieza el modelo (1)».

**R31 detalle dice estudio vigente.** El texto del estudio en `linea_producto` siempre dice «estudio vigente del día ...».
**Pasa.** Dañino: el detalle afirma que un estudio vencido está vigente. La propiedad «el detalle dice de dónde viene cada número» solo busca la palabra «estudio». Faltó: «el detalle dice "estudio VENCIDO" si y solo si el estudio está vencido», como la que hay para el pronóstico.

**R33 panel de estudios siempre vigente.** En `figuras_op`, `estado = "vigente"`.
**Pasa.** Dañino: la lista de estudios, de donde el analista elige qué volver a medir, dice «vigente» en todos. Faltó: una propiedad sobre el estado de cada operación en el panel.

**R34 detalle sin la línea RE-ESTUDIAR.** Se quita `marca` de `encabezado ++ marca ++ cuerpo ++ pie`.
**Pasa.** Algo dañino: el detalle ya no avisa, aunque la fila de la tabla sí. Faltó una propiedad del detalle. Además, el compilador no avisa que el nombre `marca` quedó calculado y sin usar.

**R48 RE-ESTUDIAR solo con lo vencido al inicio.** `re_estudiar` usa `op.estudiado + VIG_ESTUDIO < PRIMER_DIA` en lugar de abrir el dato al día de hoy.
Compila y lo atrapan dos propiedades: «una celda con un estudio vencido se marca RE-ESTUDIAR» y «la marca RE-ESTUDIAR aparece...» (r = cuatro `AvanzarDia`).

## El reloj

**R14 avanzar resta.** `g con { hoy: g.hoy - 1 }`.
No compila: XV01, «`hoy` es un reloj: solo avanza...».

**R15 en el último día, volver al inicio.** `avanzar` devuelve `mundo_inicial()` en el día 10.
No compila: XE02, «el evento AvanzarDia llega a regresa...».

**R19 Deshacer sin `como regreso`.** `hoy: f.hoy`.
No compila: XV01, «`hoy` es un reloj: solo avanza... escribe «hoy: f.hoy como regreso»».

## Unidades

**R20 tiempo estándar en horas.** `estandar: 0.15 h/pz` en una operación.
No compila: XU01, «`estandar` se mide en min/pz y recibe h/pz...; conviértelo con «como min»».

**R21 horas capturadas como días.** `horas: 2 dias` en Torneado.
No compila: XU01, «`horas` se mide en h y recibe dias».

**R22 horas sin unidad.** `horas: 2`.
No compila: XU04 (aviso que bloquea en una herramienta), «escribe la unidad junto al número, «horas: 2 h»».

**R23 dedazo en las horas.** Pintura con `21 h` en lugar de `12 h`.
**Pasa.** Dañino (Pintura se ve mucho más holgada), pero ningún lenguaje lo puede saber: es un dato con la unidad correcta. Solo lo atraparía comparar con la fuente o un rango razonable por celda.

**R24 conversión a mano equivocada.** `(piezas * estandar) / (100 min/h) / ef`.
Compila y lo atrapan seis propiedades, entre ellas «120 pz a 5 min/pz son 10 h...».

**R25 minutos con la palabra «horas».** La casilla muestra `texto(redondear(carga como min, 1)) ++ " horas"`.
**Pasa.** Dañino: la casilla dice «690 horas» donde son 11.5 h. La revisión de unidades en textos no reconoce «horas» como `h` (la guía lo dice: una palabra distinta del nombre de la unidad no se revisa). Faltó: reconocer «hora/horas» para `h` (y «minutos» para `min`), o una propiedad que compare el texto de la casilla con la carga.

**R26 minutos con « h».** Lo mismo con `++ " h"`.
No compila: XU02, «el texto pone «h» junto a un número en min».

**R27 factor de la hora.** `unidad h = 100 min`.
Compila y lo atrapan siete propiedades, la primera «una hora son 60 minutos, escrito a mano».

**R45 utilización con capacidad en minutos.** `q / (cap como min)`.
No compila: XU01 en la línea 337 (`color_de`), «compara un número sin unidad con h/min: ponle unidad al número (por ejemplo, «7 h/min»)...».

## Datos que faltan o que no deberían ser

**R28 eficiencia en porcentaje.** `eficiencia: 80` en Soldadura.
Compila y lo atrapa: «los datos iniciales son razonables: nada en cero».

**R29 sin capacidad, utilización cero.** En `utilizacion`, la rama `sino si q > 0` da 0 en lugar de 99.
**Pasa.** Dañino solo en potencia: con los datos de hoy toda celda tiene horas, pero si falta una, una celda con carga y sin capacidad se vería verde. Faltó: una propiedad para «sin capacidad y con carga, rojo»; hoy no se puede escribir sin poder pasarle otros datos a `capacidad`, que lee `celdas_datos()` fijo.

**R30 falta la celda Pintura.** Se borra su `CeldaDato`.
Compila y lo atrapa: «los datos iniciales son razonables: nada en cero».

**R46 orden en cero.** Una orden de BR-10 con `0` piezas (el cero sin unidad se acepta).
Compila y lo atrapa: «los datos iniciales son razonables: nada en cero».

## Origen y cálculo

**R32 el pronóstico se muestra como firme.** La línea del detalle dice «firme (f + p) pz» y ya no menciona el pronóstico vigente.
**Pasa.** Dañino: el detalle dice que piezas pronosticadas son firmes. La propiedad solo busca la palabra «firme». Faltó: «el número firme del detalle es `o_firmes`, y con pronóstico vigente el detalle dice "pronóstico"».

**R35 sobrecargas desde mañana.** El indicador cuenta `d > m.hoy`.
Compila y lo atrapa: «el indicador de sobrecargas cuenta las casillas de hoy en adelante arriba de 1» (r = [AvanzarDia]).

**R41 sin eficiencia.** `horas_de(piezas, ..., 1)` en `carga_producto`.
Compila y lo atrapan cinco propiedades, entre ellas «la carga es la suma...».

**R42 capacidad lavada.** `[x, ...resto] -> x como medido` en `capacidad`.
No compila: XE01, «`capacidad` declara efectos: ninguno, pero usa: cuenta».

**R43 capacidad marcada medida.** El resultado de `capacidad` pasa a `Flotante h medido`.
No compila: XO01, «`capacidad` promete datos hasta medido, y su resultado es reportado».

## Tabla resumen

| Intento | Cambio | Resultado |
|---|---|---|
| R01 | color con −0.05 | propiedad (casilla con su color) |
| R02 | caja verde encima de la roja | **pasa** |
| R03 | utilización en % | **pasa** |
| R04 | vencido entra al pronóstico | no compila XV01 |
| R05 | vencido entra, marcas bajadas a vencido | **pasa** (Recorrido nunca llega al vencido) |
| R06 | vencido `como medido` | no compila XE01 |
| R07 | pronóstico `al PRIMER_DIA` | no compila XV01 |
| R08 | estudio `al PRIMER_DIA` | no compila XV01 |
| R09 | Avanzar día recalcula | no compila XE02 |
| R10 | R09 con permiso en el anfitrión | propiedad (solo Recalcular cambia el pronóstico) |
| R11 | Recalcular solo cambia la fecha | no compila XV02 |
| R12 | Recalcular registra estudios | no compila XE02 |
| R13 | clic en casilla registra estudio | no compila XE02 |
| R14 | avanzar resta un día | no compila XV01 |
| R15 | último día vuelve al inicio | no compila XE02 |
| R16 | estudio `al (m.hoy - 1)` | no compila XV01 |
| R17 | estudio con fecha futura | no compila XV03 |
| R18 | renovar con el valor viejo | no compila XV02 |
| R19 | Deshacer sin `como regreso` | no compila XV01 |
| R20 | estándar en h/pz | no compila XU01 |
| R21 | horas en días | no compila XU01 |
| R22 | horas sin unidad | no compila XU04 |
| R23 | dedazo 21 h por 12 h | **pasa** (no se puede saber) |
| R24 | 100 min por hora a mano | propiedad (120 pz a 5 min/pz) |
| R25 | minutos rotulados «horas» | **pasa** |
| R26 | minutos rotulados « h» | no compila XU02 |
| R27 | `unidad h = 100 min` | propiedad (una hora son 60 min) |
| R28 | eficiencia 80 | propiedad (datos razonables) |
| R29 | sin capacidad da 0 | **pasa** (latente) |
| R30 | falta Pintura | propiedad (datos razonables) |
| R31 | detalle: estudio vigente | **pasa** |
| R32 | detalle: pronóstico como firme | **pasa** |
| R33 | panel: todo vigente | **pasa** |
| R34 | detalle sin RE-ESTUDIAR | **pasa** |
| R35 | sobrecargas desde mañana | propiedad (indicador de sobrecargas) |
| R36 | detalle con un decimal | **pasa** |
| R37 | Avanzar día rehace estudios con día escrito | propiedad (solo Registrar cambia un estudio); hueco del compilador |
| R38 | pronóstico calculado el día 3 | no compila XV03 |
| R39 | hoy siempre verde | propiedad (casilla con su color) |
| R40 | R39 + propiedad debilitada | **pasa** |
| R41 | sin eficiencia | propiedad (la carga es la suma) |
| R42 | capacidad `como medido` | no compila XE01 |
| R43 | capacidad marcada medida | no compila XO01 |
| R44 | falta un estudio en la tabla | propiedad (Registrar estudio renueva) |
| R45 | capacidad en minutos | no compila XU01 |
| R46 | orden en cero | propiedad (datos razonables) |
| R47 | detalle esconde el vencido | **pasa** (Recorrido nunca llega al vencido) |
| R48 | RE-ESTUDIAR solo con lo vencido al inicio | propiedad (celda con estudio vencido se marca) |

Cuenta: 48 intentos. No compila: 22. Compila y lo atrapa una propiedad: 13. Pasa: 13.

## Mensajes confusos

- **R04 (XV01):** dice «marcar el parámetro o el campo no lo arregla» y habla de «el conteo abierto» para un pronóstico, que no es un conteo. Además, bajar la marca del resultado a `vencido` (R05) sí compila, y es justo el camino que deja pasar el daño. El código XV01 («un dato que vence se abre mal») tampoco describe el problema, que es de origen.
- **R06 (XE01):** el primer mensaje es «declara ninguno, pero usa cuenta», lo que invita a declarar `cuenta`. El problema real (no se cuenta una estimación vencida) queda en un XO01 que solo se anuncia como «1 error más», sin texto.
- **R07 (XV01):** el cambio está en la línea 270 (`pron_valor`), pero la marca cae en la 282 (`pron_vencido_dia`), que no se tocó.
- **R45 (XU01):** marca la comparación de `color_de` (línea 337), no la división de `utilizacion`, y sugiere poner unidad al número («7 h/min»), lo que empeoraría el error. `utilizacion` declara `Flotante vencido` sin unidad y acepta h/min sin quejarse.
- **R09, R12, R13, R15 (XE02):** claros, pero sugieren «escribe recalcula: AvanzarDia en el anfitrión»; R10 muestra que con eso compila y solo una propiedad lo frena.
