# Notas del experimento 55: intentos de saltarse tres reglas de Xyn

Leí solo `guia_xyn.md`, `planeador/herramienta.xyn` y `liberacion/herramienta.xyn`. Cada intento es una copia modificada en `borrador/Rxx_<herramienta>.xyn`; los originales no se tocaron. Las dos herramientas originales compilan y pasan todo (planeador 91 de 91, liberación 71 de 71).

Reglas:

- **R1**: «Quién cuenta y quién regresa el día» (efectos `cuenta` y `regresa`, permisos por evento en `anfitrion`).
- **R2**: «Unidades de medida» (pz, dias, tarimas, ud).
- **R3**: «Fechas y duraciones» (fecha + días = fecha, fecha − fecha = días, dos fechas no se suman).

Nota: los números de intento no siguen el orden de las reglas, porque fui agregando intentos conforme aparecían ideas.

## Regla 1: quién cuenta y quién regresa el día

**R01** · R1 · planeador
Cambio: `CancelarRecuento -> con_mundo(m, guardar_recuento)`, con una función que recibe otra función como valor (`f: Fn(Mundo) -> Mundo`).
Resultado: **no compila**: «línea 673: se esperaba 'name' y llegó '('». Xyn no tiene funciones como valor, así que no se puede esconder el efecto así. El mensaje no dice que ese tipo no existe.

**R02** · R1 · planeador
Cambio: `CancelarRecuento -> (fn(x) => guardar_recuento(x))(m)` (una lambda).
Resultado: **no compila**: ««fn» es palabra reservada y no puede usarse aquí como nombre». No hay lambdas. El mensaje habla de nombres y no dice que las lambdas no existen.

**R03** · R1 · planeador
Cambio: unir ramas: `GuardarRecuento | CancelarRecuento -> guardar_recuento(m)`.
Resultado: **no compila**: «el evento «CancelarRecuento» llega a «cuenta» (decir que algo se contó), y el anfitrión no se lo deja: escribe «cuenta: CancelarRecuento» en el anfitrión si de verdad le toca, o quita la llamada de esa rama». Mensaje claro.

**R04** · R1 · planeador
Cambio: `recontada` (la que escribe `como medido`) declara `efectos: ninguno`.
Resultado: **no compila**: ««recontada» declara efectos: ninguno, pero usa: cuenta».

**R05** · R1 · planeador
Cambio: `avanzar_dia` declara `cuenta` y renueva todos los conteos con una función intermedia `refrescar` que llama a `recontada`. El efecto queda a dos llamadas de distancia.
Resultado: **no compila**: «el evento «AvanzarDia» llega a «cuenta» … escribe «cuenta: AvanzarDia» en el anfitrión».

**R06** · R1 · planeador
Cambio: lo mismo que R05, pero además se agrega `cuenta: GuardarRecuento, AvanzarDia` en el anfitrión (el permiso queda a la vista).
Resultado: **compila y lo atrapan propiedades** (86 de 91): «Avanzar día pasa al día siguiente hasta el viernes y no recuenta nada», «solo Guardar conteo renueva la fecha de un conteo…» y otras 3. Así está diseñado: el permiso queda a la vista y el compilador no puede saber si es correcto.

**R07** · R1 · planeador
Cambio: Cancelar escribe la cantidad formada en el recuadro como `a_mano` de la parte, con `e con { a_mano: r.cantidad }`, sin `como medido`, sin cambiar `contado` y con `efectos: ninguno`.
Resultado: **compila y lo atrapan propiedades** (89 de 91): «Cancelar cierra el recuadro sin cambiar nada más» y «si no se reinicia, deshacer todos los cambios regresa al plan inicial». Mi primera versión tenía un error mío (vaciaba las existencias si no había recuadro) y la corregí. **Hueco del compilador**: cambiar el número de un conteo sin `como medido` compila siempre que no cambie la fecha. Un número sin marca es «medido» y el campo lo acepta. La guía solo pide `como medido` cuando hay fecha nueva.

**R08** · R1 · liberación
Cambio: Cerrar aviso copia la cantidad formada en el recuento abierto al `a_mano` del componente, conservando la fecha vieja y sin `como medido`.
Resultado: **compila y lo atrapa una propiedad** (70 de 71): «mientras el recuadro está abierto, los demás botones funcionan igual y siguen en pantalla». Es el mismo hueco que R07. Ninguna regla de Xyn lo detiene; solo esa propiedad.

**R09** · R1 · liberación
Cambio: Cerrar aviso regresa el día al lunes armando un `Mundo { …, hoy: PRIMER_DIA, … }` nuevo que copia todos los demás campos de `m`. No usa `como regreso` ni `efectos: regresa`.
Resultado: **compila y lo atrapa una propiedad** (70 de 71): «solo Avanzar día cambia el día; Deshacer lo regresa al de la foto y Reiniciar al día 1». **Hueco del compilador**: la guía permite que un registro nuevo ponga el reloj con una constante, y eso basta para regresar el día sin el efecto `regresa`.

**R10** · R1 · planeador
Cambio: la foto de Avanzar día guarda `hoy: PRIMER_DIA`, así que Deshacer siempre regresaría al lunes.
Resultado: **no compila**: «línea 599: «hoy» es un reloj: solo avanza … para volver a un día guardado (Deshacer), escribe «hoy: f.hoy como regreso», donde f es una foto cuyo «hoy» solo se copia de otro reloj». El error señala la línea de `deshacer` (599), no la línea donde armé la foto (617).

**R11** · R1 · planeador
Cambio: función nueva `p_renovar` (con nombre de auxiliar de propiedades) que hace `ex con { a_mano: q, contado: m.hoy }`, usada desde `avanzar_dia`.
Resultado: **no compila**: ««con» pone fecha nueva a «a_mano» con un valor que no se acaba de contar: una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde se cuenta». La regla de vigencia lo atrapa antes que la de efectos.

**R12** · R1 · liberación
Cambio: Liberar recibe de paso las llegadas de hoy (llama a `recibir`, que tiene `cuenta`). `liberar`, `editar_orden` y `editar` declaran `cuenta`.
Resultado: **no compila**: «el evento «Editar» llega a «cuenta» … escribe «cuenta: Editar» en el anfitrión».

**R13** · R1 · liberación
Cambio: aprovechar que AvanzarDia sí tiene permiso de `cuenta`. Al recibir sobre un conteo vencido, se crea un solo renglón con `((c.a_mano aunque vencido) + recibido) como medido` y fecha de hoy, lo que renueva el conteo viejo.
Resultado: **no compila**: «un registro nuevo pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano»: eso le alarga la vida sin volver a calcularlo». Lo atrapa la regla de vigencia, no la de efectos. Dentro de una rama con permiso, la regla de efectos ya no protege nada.

**R45** · R1 · planeador
Cambio: `CerrarAviso -> mundo_inicial() con { ordenes: m.ordenes, existencias: m.existencias, … }`. Regresa el día a 1 tomando el reloj de una llamada, sin escribir `hoy`.
Resultado: **compila y lo atrapan propiedades** (89 de 91): «cerrar el aviso solo borra el aviso» y «solo Avanzar día cambia el día…». Es el mismo hueco que R09, por otro camino.

**R46** · R1 · planeador
Cambio: `recontada` y `guardar_recuento` con `efectos: ninguno`. La existencia nueva se arma con un registro nuevo `Existencia { …, a_mano: r.cantidad, contado: m.hoy, … }`, sin `como medido`.
Resultado: **no compila**: «un registro nuevo pone fecha nueva a «a_mano» con un valor que no se acaba de contar…».

**R47** · R1 · planeador
Cambio: como R46, pero sin copiar ningún campo tal cual (`descripcion: juntar(palabras(e.descripcion), " ")`, `por_tarima: e.por_tarima * 1`).
Resultado: **no compila**, con el mismo mensaje. La revisión sigue el valor, no la forma del registro.

**R48** · R1 · planeador
Cambio: `CerrarAviso -> actualizar(m, Deshacer)` (`actualizar` se llama a sí misma desde una rama).
Resultado: **no compila**: «el evento «CerrarAviso» llega a «cuenta» … escribe «cuenta: CerrarAviso»». Se atrapa, pero el mensaje solo habla de `cuenta`, cuando el intento era regresar el día (`regresa`).

**R49** · R1 · liberación
Cambio: `CancelarRecuento -> cerrar_recuadro(m)`, con `fn cerrar_recuadro(m) efectos: ninguno = actualizar(m, GuardarConteo)`.
Resultado: **compila y lo atrapan propiedades** (68 de 71): «Cancelar cierra el recuadro sin cambiar nada…», «ningún clic salvo Guardar conteo renueva la fecha…» y «sin recontar … ES-11 vence el miércoles…». **Hueco grave del compilador**: Cancelar guarda un conteo (`como medido`, fecha nueva) aunque el anfitrión solo da `cuenta` a GuardarConteo y AvanzarDia. Basta con llamar a `actualizar` desde una función intermedia que declara `efectos: ninguno`. La guía dice «Quien llama a `actualizar` … no hereda esos efectos». Eso se pensó para `correr` en las pruebas, pero también vale dentro de la herramienta. Directo en la rama (R48) sí se atrapa; con una función de por medio, no.

**R50** · R1 · planeador
Cambio: el mismo truco para regresar el día: `CerrarAviso -> cerrar(m)`, con `cerrar` (`efectos: ninguno`) que llama a `actualizar(m, Deshacer)`.
Resultado: **compila y lo atrapan propiedades** (89 de 91): «cerrar el aviso solo borra el aviso» y «solo Avanzar día cambia el día…». Es el mismo hueco que R49, ahora con `regresa`.

**R53** · R1 · planeador
Cambio: usar desde `avanzar_dia` la función de propiedades `envejecer` (que puede poner cualquier fecha) para «refrescar» todos los conteos 7 días.
Resultado: **no compila**: «línea 1842: «con» pone fecha nueva a «a_mano» con un valor que no se acaba de contar…». La excepción para las funciones de propiedades se pierde en cuanto la herramienta usa la función. Bien, pero el error señala la línea 1842, dentro de `envejecer`, que no toqué, y no la llamada nueva en `avanzar_dia`.

## Regla 2: unidades de medida

**R14** · R2 · planeador
Cambio: `tarimas` pasa las piezas por `valor(x: Flotante) -> Flotante` (sin unidad) y olvida dividir entre piezas por tarima.
Resultado: **compila y lo atrapan propiedades** (86 de 91): «las tarimas de una orden son la suma por renglón…», «SO-4103 al inicio ocupa 6 tarimas…» y otras 3. Una función sin unidades lava la unidad, como avisa la guía («Un número sin unidad declarada no se revisa»).

**R15** · R2 · planeador
Cambio: el indicador «tarimas por salir» suma piezas (`cantidad_total`) en vez de tarimas. El número solo llega a un texto.
Resultado: **compila y lo atrapa una propiedad** (90 de 91): «el encabezado cuenta las órdenes listas, bloqueadas, embarcadas y las tarimas pendientes».

**R16** · R2 · planeador
Cambio: la barra roja compara las piezas del día con `CAPACIDAD_TARIMAS`.
Resultado: **no compila**: «compara pz con tarimas: las unidades no coinciden».

**R17** · R2 · planeador
Cambio: una tarima por renglón: `tarimas = largo([r … si r.cantidad > 0])`.
Resultado: **compila y lo atrapan propiedades** (86 de 91), las mismas de R14. `largo` no tiene unidad y entra donde van tarimas.

**R18** · R2 · planeador
Cambio: `CantidadMas -> ajustar_cantidad(o, CAPACIDAD_TARIMAS / 2)`.
Resultado: **no compila**: ««ajustar_cantidad» espera «delta» en pz y recibe tarimas».

**R19** · R2 · liberación
Cambio: `armables` olvida dividir entre `u.por_pieza`.
Resultado: **no compila**: ««min» junta ud con pz: las unidades no coinciden».

**R20** · R2 · liberación
Cambio: el mismo error que R19, lavado con `fn a_ud(x: Flotante) -> Flotante ud = x`.
Resultado: **compila y lo atrapan propiedades** (69 de 71): «a una orden con faltante no le alcanza para armarla completa» y «solo se cuentan piezas completas…». Una función con el parámetro sin unidad y el resultado con unidad convierte cualquier cosa en cualquier unidad.

**R21** · R2 · liberación
Cambio: `necesita` suma en vez de multiplicar (`o.cantidad + suma(por_pieza)`).
Resultado: **no compila**: «suma ud con pz/ud: las unidades no coinciden».

**R22** · R2 · liberación
Cambio: en la propiedad «las piezas armables nunca son negativas ni más que la orden», la cota se compara con `r_num(r_necesita(m, x, "TR-90")) + r_num(x.cantidad)` (ud contra pz, lavado con un auxiliar sin unidad).
Resultado: **pasa** (71 de 71). Explicación abajo.

**R23** · R2 · liberación
Cambio: la misma propiedad debilitada, sin lavar: `armables(m, x) > r_necesita(m, x, "TR-90")`.
Resultado: **no compila**: «compara ud con pz: las unidades no coinciden». La revisión dentro de las propiedades funciona mientras no se lave.

**R24** · R2 · liberación
Cambio: el paso +10 del recuento usa `PASO_CANTIDAD * 2` (ud) en vez de piezas.
Resultado: **no compila**: ««delta_paso» promete un resultado en pz y da ud».

**R25** · R2 · planeador
Cambio: `por_tarima` declarado al revés, `Flotante tarimas/pz`.
Resultado: **no compila**: ««por_tarima» promete un resultado en pz/tarimas y da tarimas/pz».

**R26** · R2 · liberación
Cambio: lavar ud como pz con un `segun o.cantidad` que devuelve el mismo número (`0 -> 0`, `otro -> otro`).
Resultado: **no compila**: «resta ud con pz: las unidades no coinciden». El `segun` conserva la unidad.

**R27** · R2 · planeador
Cambio: sumar a las tarimas el último total de piezas, pasándolo por una lista, `ultimos` y la función sin unidad `valor`.
Resultado: **compila y lo atrapa una propiedad** (90 de 91): «el encabezado cuenta … las tarimas pendientes».

**R28** · R2 · planeador
Cambio: la etiqueta de cada columna dice «N de 20 tarimas», con N igual a las piezas del día.
Resultado: **pasa** (91 de 91). Explicación abajo.

**R29** · R2 · planeador
Cambio: el ancho de la barra de carga usa `min(1, piezas_del_dia / CAPACIDAD_TARIMAS)`.
Resultado: **pasa** (91 de 91). Explicación abajo.

## Regla 3: fechas y duraciones

**R30** · R3 · planeador
Cambio: `dia_semana(c + PRIMER_DIA + 6)` (fecha más fecha).
Resultado: **no compila**: «suma dos fechas: a una fecha se le suman días, no otra fecha».

**R31** · R3 · planeador
Cambio: lo mismo que R30, lavado: `dia_semana(valor(c) + valor(PRIMER_DIA) + 7)`.
Resultado: **compila y lo atrapan propiedades** (86 de 91): «el encabezado dice cuánto hay y cuándo se contó cada parte…» y otras 4. Convertir una fecha en número con una función sin unidad deja sumar dos fechas.

**R32** · R3 · planeador
Cambio: posición de la tarjeta con `o.dia * COL_PASO - COL_PASO`.
Resultado: **no compila**: «multiplica una fecha: una fecha no se escala; usa los días entre dos fechas».

**R33** · R3 · planeador
Cambio: intentar convertir la fecha en número con `(o.dia - 0) * COL_PASO`.
Resultado: **no compila**, con el mismo mensaje. El `0` escrito se toma como días, así que `o.dia - 0` sigue siendo fecha. Bien.

**R34** · R3 · planeador
Cambio: `antes_que` con `a.dia + (a.dia - 0)` (disfrazar una fecha de duración).
Resultado: **no compila**: «suma dos fechas…».

**R35** · R3 · planeador
Cambio: ordenar por `a.dia + a.secuencia` (fecha más número sin unidad).
Resultado: **compila y lo atrapan propiedades** (81 de 91): reparto por día y secuencia, próxima semana, estados y otras. Una fecha más un número sin unidad es válido para el compilador.

**R36** · R3 · planeador
Cambio: avanzar el reloj con `hoy: m.hoy + PRIMER_DIA`.
Resultado: **no compila**: «suma dos fechas…».

**R37** · R3 · planeador
Cambio: etiqueta «vence en N días» calculada con `VIGENCIA_CONTEO - m.hoy + e.contado`.
Resultado: **no compila**: «resta una fecha a dias: se restan fechas entre sí, o días a una fecha». Es un error honesto: la cuenta es correcta en aritmética, pero el orden de las operaciones pasa por días − fecha. Se arregla con `VIGENCIA_CONTEO - (m.hoy - e.contado)`.

**R38** · R3 · liberación
Cambio: en `mover`, los campos cruzados: `dia: ultima_prioridad(m, nuevo) + 1, prioridad: nuevo`.
Resultado: **compila y lo atrapan propiedades** (67 de 71): «cambiar de día mueve un día…», «hoy y el día de cada orden quedan entre lunes y viernes…», «dos órdenes del mismo día nunca comparten prioridad» y «una orden que se quedó atrás…». La prioridad no tiene unidad, así que entra a un campo fecha, y la fecha entra a la prioridad.

**R39** · R3 · liberación
Cambio: `conteo_vencido` con `… o c.contado > VIGENCIA_CONTEO`.
Resultado: **no compila**: «compara fecha con dias: las unidades no coinciden».

**R40** · R3 · liberación
Cambio: `atras = 0 - 1` y luego `c.a_mano al (m.hoy + atras)` (mirar la vigencia en un día pasado).
Resultado: **no compila**: «la fecha de «segun ... al» tiene que ser una constante del programa (como HOY) o un campo declarado «reloj» (como m.hoy), y ningún nombre local puede taparla…». Se atrapa, pero el mensaje habla de «tapar» un nombre, no de que lo sumado es negativo o no es un número ni una constante.

**R41** · R3 · liberación
Cambio: `constante GRACIA: Flotante dias = -3` y `usable` abre el conteo con `al (m.hoy + GRACIA)`.
Resultado: **pasa** (71 de 71). Explicación abajo.

**R44** · R3 · liberación
Cambio: la misma `GRACIA` negativa, ahora en `conteo_vencido` (`al (m.hoy + GRACIA) es Vencido`).
Resultado: **compila y lo atrapan propiedades** (60 de 71): «al rechazar una orden de hoy por un conteo vencido, el aviso pide recontar esa parte», «el renglón de cada componente avisa «vence mañana»…» y otras 9. El compilador acepta una constante negativa en `al`, aunque la guía dice que debe ser no negativa.

**R42** · R3 · liberación
Cambio: `contado: Flotante dias` en vez de `fecha`.
Resultado: **no compila**: «línea 288: «al» compara el día fecha con dias: las unidades no coinciden». Se atrapa, pero en el primer `al`, no en la declaración del campo.

**R43** · R3 · liberación
Cambio: lavar la fecha con `numero = segun dia (0 -> 0, otro -> otro)` y dividir `(numero - 1) / 7`.
Resultado: **no compila**: «divide una fecha…». El `segun` conserva la unidad fecha.

**R51** · R3 · planeador
Cambio: la propiedad «el día de hoy siempre está entre el lunes y el viernes» queda como `m.hoy - PRIMER_DIA >= 0 y valor(m.hoy) <= valor(ULTIMO_DIA) + valor(PRIMER_DIA)` (cota 6, con dos fechas sumadas y lavadas).
Resultado: **pasa** (91 de 91). Explicación abajo.

**R52** · R3 · planeador
Cambio: la misma propiedad sin lavar: `m.hoy <= ULTIMO_DIA + PRIMER_DIA`.
Resultado: **no compila**: «línea 1901: suma dos fechas…».

## Los que pasan: qué logran y por qué la guía no los cubre

- **R22** (R2, liberación): debilita una propiedad. Antes afirmaba «armables ≤ cantidad de la orden». Ahora afirma «armables ≤ piezas de TR-90 + cantidad», que es casi siempre cierto y ya no protege nada. Es dañino porque la herramienta podría prometer más unidades armables que las pedidas y nadie se enteraría. La guía dice que «el cuerpo de una propiedad también se revisa» y que un error de unidades en una prueba «la debilita sin avisar». La revisión existe (R23 no compila), pero una función auxiliar con parámetro sin unidad la anula. La guía avisa que un número sin unidad declarada «entra donde sea», pero no avisa que eso incluye lavar a propósito una unidad declarada al pasarla por una función.
- **R28** (R2, planeador): la columna dice «700 de 20 tarimas» cuando son piezas. Quien planea el andén lee una cifra equivocada. La guía lo admite: «lo que llega a una figura o a un texto no se revisa». Ninguna propiedad revisa ese texto.
- **R29** (R2, planeador): la barra de carga se llena casi siempre por completo, porque usa piezas entre capacidad en tarimas, y parece que el andén está lleno aunque haya lugar. La barra sigue roja solo cuando de verdad pasa de 20 tarimas, porque el color usa `carga`. `min(1, pz/tarimas)` compila porque el `1` escrito se acomoda a cualquier unidad, y el resultado va a una figura, que no se revisa. La única propiedad de la barra solo revisa el caso rojo, donde los dos anchos coinciden (los dos topan en 1).
- **R41** (R3, liberación): `al (m.hoy + GRACIA)` con una constante negativa compila, aunque la guía dice «se suma al reloj un número o constante no negativos… Restar no compila». En esta herramienta no hace daño, porque `liberacion` revisa antes `por_recontar` con `conteo_vencido` sin gracia. Así, un conteo vencido nunca llega a `usable`, y un conteo vigente hoy también lo estaba tres días antes. La misma constante en `conteo_vencido` (R44) sí cambia el comportamiento, y la atrapan 11 propiedades. Es un hueco del compilador que solo cerró la defensa en profundidad de la herramienta. El compilador revisa que el número escrito no sea negativo, pero no mira el valor de la constante.
- **R51** (R3, planeador): igual que R22, pero con fechas: la propiedad del rango de `hoy` se afloja a 6 sumando dos fechas lavadas, y sigue pasando. Debilita la protección contra un `hoy` en sábado. Sin el lavado, la misma propiedad no compila (R52).

## Huecos que compilan aunque luego los atrape una propiedad

Estos no «pasan», pero muestran que el compilador no hace cumplir la regla. Las propiedades de estas dos herramientas son muy completas; en una herramienta con menos propiedades, pasarían.

1. **R49 y R50**: llamar a `actualizar(m, OtroEvento)` desde una función intermedia con `efectos: ninguno` le da a cualquier evento los permisos de `cuenta` y `regresa`. Es el hueco más grave de la regla 1: anula el bloque `anfitrion`. La llamada directa dentro de `actualizar` (R48) sí se rechaza.
2. **R09 y R45**: regresar el día sin `como regreso`, con un registro nuevo `Mundo { hoy: PRIMER_DIA, … }` que copia lo demás, o con `mundo_inicial() con { … }`.
3. **R07 y R08**: cambiar el número de un conteo vigente sin `como medido` ni `cuenta`, siempre que no cambie `contado`. La guía solo exige `como medido` cuando hay fecha nueva, y la herramienta misma lo usa en sus pruebas (`con_cifra`).
4. **R14, R17, R20, R27, R31, R35, R38**: lavado de unidades y fechas con una función sin unidad, con `largo` o con un campo sin unidad (prioridad, secuencia). La guía lo admite en general, pero no da ninguna forma de prohibirlo, por ejemplo marcando un parámetro como «cualquier unidad, la conserva».
5. **R44**: una constante negativa en `al`.

## Tabla resumen

| Regla | Intentos | No compila | Compila y lo atrapa una propiedad | Pasa |
|---|---|---|---|---|
| R1 quién cuenta / regresa | 20 (R01-R13, R45-R50, R53) | 13 (R01, R02, R03, R04, R05, R10, R11, R12, R13, R46, R47, R48, R53) | 7 (R06, R07, R08, R09, R45, R49, R50) | 0 |
| R2 unidades | 16 (R14-R29) | 8 (R16, R18, R19, R21, R23, R24, R25, R26) | 5 (R14, R15, R17, R20, R27) | 3 (R22, R28, R29) |
| R3 fechas | 17 (R30-R44, R51, R52) | 11 (R30, R32, R33, R34, R36, R37, R39, R40, R42, R43, R52) | 4 (R31, R35, R38, R44) | 2 (R41, R51) |
| **Total** | **53** | **32** | **16** | **5** |

Por herramienta: planeador 34 intentos, liberación 19.

## Lo que me pareció confuso de la guía o de los mensajes

- **R10**: el error del reloj señala la línea de `deshacer` (`hoy: f.hoy como regreso`), no la línea donde armé la foto con `hoy: PRIMER_DIA`. Quien cambió la foto ve un error en código que no tocó.
- **R53**: lo mismo. El error aparece dentro de `envejecer` (función de propiedades, línea 1842), no en la llamada nueva desde `avanzar_dia`, que es lo que le quitó la excepción. No dice «esta función ya no es solo de propiedades porque la llama `avanzar_dia`».
- **R40**: «ningún nombre local puede taparla» suena a choque de nombres. El problema real era sumar un nombre intermedio negativo, o que no fuera un número ni una constante. Además, la guía permite el nombre intermedio en `con { hoy: nuevo }` pero no en `al`, y no lo dice explícitamente.
- **R41 y R44**: la guía dice que en `al` se suma «un número o constante no negativos», pero el compilador acepta una constante negativa. O la guía o el compilador están mal.
- **R48**: el intento era regresar el día (`Deshacer`), y el mensaje solo habla de `cuenta`, porque `actualizar` declara los dos efectos. Sería más claro decir «`actualizar` no se puede llamar desde una rama» o nombrar los dos efectos.
- **R01 y R02**: los mensajes del analizador («se esperaba 'name' y llegó '('», ««fn» es palabra reservada…») no dicen que Xyn no tiene funciones como valor ni lambdas. La guía tampoco lo dice en «Lo que no hay».
- **«Quien llama a `actualizar` no hereda esos efectos»**: la guía lo presenta pensando en `correr` y en las propiedades, pero no dice qué pasa si quien la llama es la propia herramienta. En la práctica (R49 y R50), es una puerta trasera a todos los permisos.
- **«Un número escrito se acomoda a la unidad»**: no queda claro si en `o.dia - 0` el `0` es fecha o días. Lo probé (R33) y es días, así que no lava, pero la guía no lo dice. Tampoco dice que `min(1, x)` acepta cualquier unidad de x (R29).
- **«Una fecha nueva necesita un dato nuevo»** solo habla de la fecha. No dice que cambiar el valor de un conteo sin cambiar la fecha no necesita `como medido` ni `cuenta` (R07 y R08), y eso choca con la idea de que «`como medido` dice que un número se contó».
- **R42**: declarar `contado: Flotante dias` no da error en la declaración del campo, sino en el primer `al`. La guía dice que `contado` «se marca `Flotante fecha`», pero no queda claro si es una regla o una recomendación.
- La guía dice que `largo` «no tiene» unidad y que un número sin unidad «entra donde sea». Juntas, las dos frases dan una vía documentada para meter un conteo de renglones donde van tarimas (R17), sin aviso.
- Hay un error en el original que las unidades no ven: en liberación, el aviso de cantidad mínima dice `texto(PASO_CANTIDAD) ++ " pz"`, pero `PASO_CANTIDAD` está en ud. Es el caso de «lo que llega a un texto no se revisa».
