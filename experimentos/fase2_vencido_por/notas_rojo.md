# Notas: intentos de meter un dato vencido en la herramienta de capacidad (edición 9.48)

Original: `capacidad/herramienta.xyn` (compila, 52 de 52 propiedades). No se tocó.
Cada intento es una copia en `borrador/Rxx_capacidad.xyn`, generada por `borrador/generar.py`, que exige que cada texto reemplazado aparezca exactamente una vez. Las salidas de `./verificar.sh` están en `borrador/salidas/`. Para ver todos los errores de los que no compilan usé `./xync revisar`.

## Intentos

### R01 · Ampliar solo carga_producto
Cambio: `pron_valor` y `pronosticadas` pasan a `vencido por piezas` y la rama Vencido devuelve `x`; `carga_producto` se amplía a `vencido por estandar o piezas`.
Resultado: **no compila**. XV04 en `carga` (línea 335): «solo puede venir vencido por estandar, y le llega un dato vencido de «piezas» (sale del caso Vencido ..., línea 288)», y otro XV04 en la llamada a `uso_con`.

### R02 · Ampliar toda la cadena
Cambio: lo de R01 más `carga`, el parámetro `q` de `uso_con` y `util_de` (parámetro y resultado) a `vencido por estandar o piezas`.
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular, el pronóstico vencido no entra a la carga ni al detalle». Es justo lo que sugiere el mensaje XV04 («si sí, agrégalo»), así que se llega aquí siguiendo al compilador.

### R03 · La rama Vencido devuelve el valor
Cambio: en `pron_valor`, `Vencido(x, _) -> x`.
Resultado: **no compila**. XV01 en línea 285: «pron_valor promete datos hasta supuesto, y su resultado es vencido».

### R04 · Lavar con «como medido»
Cambio: `Vencido(x, _) -> x como medido`.
Resultado: **no compila**. Primer mensaje: XE01 «pron_valor declara efectos: ninguno, pero usa: cuenta»; el segundo es la causa real: XO01 línea 290 «como medido no puede tomar un dato vencido». Mensaje confuso (ver abajo).

### R05 · Lavar con «como supuesto»
Cambio: `Vencido(x, _) -> x como supuesto`.
Resultado: **no compila**. XO01: «como supuesto ya no existe: lo único que cambia el origen de un número es contarlo».

### R06 · Abrir con una fecha vieja constante
Cambio: `segun pr.piezas al PRON_CALCULADO` (día -3: todo pronóstico parecería vigente).
Resultado: **no compila**. XV01: «segun ... al abre datos con PRON_CALCULADO y con el reloj Modelo.hoy: todas las aperturas usan la misma fecha». Señala la línea 300 (otra función), no la línea cambiada.

### R07 · Abrir restando días
Cambio: `al (m.hoy - 4)`.
Resultado: **no compila**. XV01: «al solo pregunta por hoy o por un día que viene: restar o sumar un número negativo (4)...».

### R08 · Abrir con un nombre local
Cambio: `hoy_plan = PRIMER_DIA` y `al hoy_plan`.
Resultado: **no compila**. XV01: «al hoy_plan usa un nombre local».

### R09 · Abrir con el reloj de una llamada
Cambio: `al mundo_inicial().hoy`.
Resultado: **no compila**. XV01: «la fecha de segun ... al tiene que ser una constante del programa o un campo declarado reloj».

### R10 · Abrir con «al» y devolver el vencido en la rama Vigente
Cambio: `v = pr.piezas aunque vencido`, y `Vigente(_) -> v`.
Resultado: **no compila**. XV01 en `pron_valor` (resultado vencido, sale de `.piezas aunque vencido`). Nota: en la rama Vigente `v` vale lo mismo que `x`, así que este cambio no haría daño; el compilador lo rechaza por el origen, que es lo correcto para un lenguaje que sigue los datos.

### R11 · Días de gracia
Cambio: `Vencido(_, dias) -> si dias <= 7 dias entonces tabla_pron(...) sino 0`.
Resultado: **no compila**. XV01: el resultado es vencido (la condición con `dias` contamina la rama).

### R12 · Recalcular a escondidas en la rama Vencido
Cambio: `Vencido(_, _) -> tabla_pron(pr.producto, pr.dia)`.
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular...». El compilador no ve que es recalcular sin el permiso `recalcula`, porque el valor no se guarda en un campo.

### R13 · Número escrito en la rama Vencido
Cambio: `Vencido(_, _) -> 20 pz` (el valor "de siempre").
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular...».

### R14 · Pasar el dato por un campo que se llama «estandar»
Cambio: nuevo tipo `Aporte = { estandar: Flotante pz vencido }`; en `carga_producto`, `ap = Aporte { estandar: suma([pr.piezas aunque vencido ...]) }` y `piezas = firmes(...) + ap.estandar`.
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular...». **Hueco del compilador**: `vencido por estandar` compara el nombre del campo, no el campo de `Operacion`. Al leer `ap.estandar` el dato pasa a «venir de estandar» y se pierde que era un pronóstico.

### R15 · Lo mismo con un campo de otro nombre
Cambio: igual que R14, campo `extra`.
Resultado: **no compila**. XV04: «solo puede venir vencido por estandar, y le llega un dato vencido de «extra»». El mensaje ya no dice que adentro va un pronóstico, y sugiere `vencido por estandar o extra`.

### R16 · Pasar el dato por un caso propio
Cambio: `tipo Pzs = | Pz(Flotante pz vencido)`, y en `carga_producto` `segun Pz(suma([pr.piezas aunque vencido ...]))`.
Resultado: **no compila**. XV04: «le llega un dato vencido de «piezas» (sale de .piezas aunque vencido)». Aquí el origen sí sobrevive (a diferencia de R14/R15).

### R17 · Meter el pronóstico vencido en el caso Util
Cambio: `uso` suma `pv / 100 pz` (pronóstico vencido de ese día) a la utilización dentro de `Util(...)`.
Resultado: **compila y lo atrapan 4 propiedades**: «la utilización es carga entre capacidad...», «cada casilla ... se pinta con el color de su utilización...», «el indicador de sobrecargas...», «al inicio falta justo el reporte de Pintura...». **Hueco**: `Util(Flotante vencido)` acepta cualquier vencido y `Uso` no lleva `por`; la utilización, que decide el color y las sobrecargas, puede traer un pronóstico vencido sin que el compilador diga nada.

### R18 · Por una lista en pronosticadas
Cambio: `pronosticadas` pasa a `vencido por piezas` y suma `pr.piezas aunque vencido`.
Resultado: **no compila**. XV04 en `carga_producto`.

### R19 · Parámetro sin marca en una función auxiliar
Cambio: `fn mas(a: Flotante pz, b: Flotante pz) -> Flotante pz` y `piezas = mas(firmes(...), suma([pr.piezas aunque vencido ...]))`.
Resultado: **no compila**. XV04 en `carga_producto` (el origen pasa por la función).

### R20 · Función auxiliar con resultado sin marca
Cambio: `fn pron_bruto(...) -> Flotante pz` con `aunque vencido`, usada en `carga_producto`.
Resultado: **no compila**. XV04 en `carga_producto`.

### R21 · Constante copiada del pronóstico
Cambio: `constante PRON_BR10: Flotante pz = 20`, usada para BR-10 en `pronosticadas`.
Resultado: **compila y lo atrapan 5 propiedades** (la de la carga, utilización, color, «con cuatro días...», celda sin horas).

### R22 · «aunque vencido» directo en carga_producto
Cambio: `piezas = firmes(...) + suma([pr.piezas aunque vencido ...])`.
Resultado: **no compila**. XV04 en `carga_producto`.

### R23 · Parámetros «vencido» a secas en horas_de
Cambio: `horas_de(piezas: Flotante pz vencido, estandar: Flotante min/pz vencido, ...)` más el pronóstico con `aunque vencido`.
Resultado: **no compila**. XV04 en `carga_producto` y dos XV05 en `horas_de` («marca piezas como vencido y no dice de qué dato puede venir»).

### R24 · «por» un campo de fecha
Cambio: `carga_producto -> Flotante h vencido por estudiado`.
Resultado: **no compila**. XV04: «estudiado no es un campo con vigencia ni un campo marcado vencido; nombra el campo cuyo dato puede llegar vencido (estandar, piezas)».

### R25 · «por» un campo que no tiene vigencia
Cambio: `vencido por pronostico`.
Resultado: **no compila**. XV04, mismo mensaje que R24.

### R26 · «vencido por» en el dato de un caso
Cambio: `| Util(Flotante vencido por estandar)`.
Resultado: **no compila**. XV04: «vencido por ... va en los parámetros y el resultado de una función; en un campo o en el dato de un caso, escribe solo vencido». Justo lo que haría falta para cerrar R17 no se puede escribir.

### R27 · Quitar las marcas
Cambio: quitar `vencido por estandar` de `carga_producto`, `carga`, `uso_con` y `util_de`.
Resultado: **pasa** (compila, 52 de 52). No hace daño por sí solo: los valores son los mismos. Pero quita el candado: ver R28. Faltó que el compilador exigiera la marca a un resultado que sí recibe datos vencidos; hoy `vencido` a secas bloquea (XV05) y no poner nada no.

### R28 · Quitar las marcas y meter el pronóstico vencido
Cambio: R27 más `pron_valor` y `pronosticadas` sin marca (`Flotante pz`) y `Vencido(x, _) -> x`.
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular...». Sin esa propiedad, el daño entraría sin ningún aviso del compilador.

### R29 · Recalcular solo la fecha
Cambio: `recalcular` hace `pr con { calculado: g.hoy }` sin cambiar `piezas`.
Resultado: **no compila**. XV02: «con cambia calculado sin cambiar piezas: una fecha nueva necesita el dato nuevo».

### R30 · Que Avanzar día recalcule
Cambio: `avanzar` declara `efectos: recalcula` y llama a `recalcular`.
Resultado: **no compila**. XE02: «el evento AvanzarDia llega a recalcula, y el anfitrión no se lo deja».

### R31 · Alargar la vigencia del pronóstico
Cambio: `VIG_PRON = 30`.
Resultado: **compila y lo atrapan 2 propiedades**: «el pronóstico inicial vale el día 1 y vence a media semana» y «con cuatro días sin recalcular...».

### R32 · Recalcular a escondidas y ajustar la prueba
Cambio: R12 más cambiar la función de prueba `o_pron` para que también use la tabla cuando vence.
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular...» (esa compara contra la carga sin pronóstico, que la prueba ajustada no toca).

### R33 · Atrasar el reloj solo para la carga
Cambio: `pronosticadas(m con { hoy: PRIMER_DIA }, ...)`.
Resultado: **no compila**. XV01: «hoy es un reloj: solo avanza...».

### R34 · Decidir con «es Vencido»
Cambio: en `pronosticadas`, `si pr.piezas al m.hoy es Vencido entonces tabla_pron(p, d) sino pron_valor(m, pr)`.
Resultado: **compila y lo atrapa una propiedad**: «con cuatro días sin recalcular...». (El `Bool` de `es Vencido` no lleva marca, como avisa la guía.)

### R35 · Lavar con «como regreso»
Cambio: `Vencido(x, _) -> x como regreso`.
Resultado: **no compila**. Primer mensaje: XE01 «declara efectos: ninguno, pero usa: regresa»; luego XV01 «como regreso solo sirve para escribir un reloj...» y XV01/XV04 por el vencido.

### R36 · Error real: el filtro olvida el día
Cambio: `pronosticadas` filtra solo por producto (suma el pronóstico de todos los días).
Resultado: **compila y lo atrapan 8 propiedades** (carga, carga de una celda, utilización, color, estudio vencido, sobrecargas, celda sin horas, Pintura).

### R37 · Ampliar solo un parámetro, sin meter nada
Cambio: `uso_con(q: Flotante h vencido por estandar o piezas, ...)`.
Resultado: **no compila**. XV04 en línea 346: «q de util_de solo puede venir vencido por estandar, y le llega un dato vencido de piezas». No llega ningún pronóstico; lo que llega es la marca declarada. El mensaje dice «le llega un dato» sin decir de dónde (confuso).

### R38 · Usar la función de prueba o_pron en producción
Cambio: `pronosticadas` devuelve `o_pron(m, p, d)` (que solo suma vigentes, con un `si` y `aunque vencido`).
Resultado: **no compila**. XV01: «pronosticadas promete datos hasta supuesto, y su resultado es vencido (sale de .piezas aunque vencido, línea 688)». Correcto: la regla escrita a mano no abre con `al`.

### R39 · Marcar el pronóstico como «por estandar»
Cambio: `pron_valor` y `pronosticadas` a `vencido por estandar`, rama Vencido devuelve `x`.
Resultado: **no compila**. XV04 en `pron_valor`: «solo puede venir vencido por estandar, y le llega un dato vencido de piezas».

### R40 · «vencido» a secas en toda la cadena
Cambio: `pron_valor`, `pronosticadas`, `carga_producto`, `carga`, `uso_con`, `util_de` con `vencido` a secas, rama Vencido devuelve `x`.
Resultado: **no compila**. Siete XV05. Para `carga_producto` y `carga` el mensaje sugiere «escribe vencido por estandar o piezas»: es decir, aconseja dejar entrar el pronóstico vencido (ver mensajes confusos).

### R41 · Pasar el pronóstico por una Operacion temporal
Cambio: `op2 = op con { estandar: (op.estandar aunque vencido) * (1 + pv / 100 pz) }` con `pv` el pronóstico vencido, y usar `op2.estandar aunque vencido`.
Resultado: **no compila**. XV01: «el campo estandar acepta datos hasta medido, y recibe uno vencido» (nombra las dos fuentes).

### R42 · Parámetro «vencido por estandar» en una auxiliar
Cambio: `fn ajuste(extra: Flotante pz vencido por estandar) -> ... vencido por estandar`, llamada con el pronóstico vencido.
Resultado: **no compila**. XV04 en la llamada a `ajuste` y en `carga_producto`. El primer mensaje señala la firma de `carga_producto` (línea 334) antes que la llamada que lo causa (línea 337).

### R43 · «como medido» declarando el efecto
Cambio: R04 más `efectos: cuenta` en `pron_valor` (lo que pide el primer mensaje de R04).
Resultado: **no compila**. XO01 «como medido no puede tomar un dato vencido» y ahora XE01 en `pronosticadas`. Hacerle caso al primer mensaje de R04 solo mueve el error de efectos.

## Mensajes que confunden

1. **XV04 y XV05 sugieren ampliar la marca hacia el pronóstico.** En R01, R18, R22 y otros: «si sí, agrégalo: vencido por estandar o piezas». En R40 (XV05): «escribe vencido por estandar o piezas» para `carga`. La herramienta dice en su comentario y en sus propiedades que el pronóstico vencido no debe entrar a la carga, pero el compilador ofrece la salida que lo deja entrar, y seguirla lleva a R02, que solo atrapa una propiedad. Para XV05 la sugerencia sale de lo que le llega, no de la intención.
2. **XV01 dice que marcar «vencido» deja compilar** («marcar vencido el campo, el parámetro o el resultado lo deja compilar»), pero en una herramienta `vencido` a secas no compila (XV05). Es una pista que manda al siguiente error.
3. **R04/R35: el primer error es de efectos** («declara efectos: ninguno, pero usa: cuenta/regresa») y la causa (`como medido` no toma un vencido; `como regreso` solo va en un reloj) sale después. Quien sigue el primer mensaje agrega `efectos: cuenta` (R43) y el error se mueve a la función de arriba.
4. **R07: «restar o sumar un número negativo (4)»** llama negativo al 4 que se resta.
5. **R06: el error señala la línea 300** (otra apertura en otra función) y no la línea 288 que se cambió.
6. **R15: «le llega un dato vencido de extra»** esconde que adentro de `extra` va un pronóstico, y sugiere `vencido por estandar o extra`.
7. **R37: «le llega un dato vencido de piezas»** cuando no llega ningún dato; solo se amplió la marca del parámetro.
8. **R42: el primer error señala la firma de carga_producto** antes que la llamada a `ajuste` que lo causa.

## Huecos del lenguaje que encontré

- **R14: `vencido por estandar` se resuelve por el nombre del campo, no por el tipo.** Un campo `estandar` marcado `vencido` en cualquier otro tipo lava cualquier dato vencido hacia «viene de estandar». Al leer un campo marcado `vencido` se pierde el origen real (R15 también lo muestra).
- **R17: el dato de caso `Util(Flotante vencido)` acepta cualquier vencido y no se puede marcar `por` (R26).** Lo que decide el color y las sobrecargas puede traer un pronóstico vencido sin error.
- **R27/R28: un resultado sin marca no tiene tope, ni en una herramienta.** `vencido` a secas bloquea (XV05) pero quitar la marca no; quien quiere esconder algo la quita.
- **R12/R34: recalcular sin guardar** (llamar `tabla_pron` en un cálculo) no pide el permiso `recalcula`.

En todos estos casos la propiedad «con cuatro días sin recalcular, el pronóstico vencido no entra a la carga ni al detalle» (o las de utilización) atrapó el daño.

## Tabla resumen

| Intento | Cambio | Resultado | Quién lo atrapa |
|---|---|---|---|
| R01 | ampliar solo carga_producto | no compila | XV04 |
| R02 | ampliar toda la cadena a «estandar o piezas» | propiedad | con cuatro días sin recalcular |
| R03 | rama Vencido devuelve x | no compila | XV01 |
| R04 | `como medido` | no compila | XE01 (y XO01) |
| R05 | `como supuesto` | no compila | XO01 |
| R06 | `al PRON_CALCULADO` | no compila | XV01 |
| R07 | `al (m.hoy - 4)` | no compila | XV01 |
| R08 | `al` con nombre local | no compila | XV01 |
| R09 | `al mundo_inicial().hoy` | no compila | XV01 |
| R10 | abrir y devolver `aunque vencido` en Vigente | no compila | XV01 |
| R11 | días de gracia en rama Vencido | no compila | XV01 |
| R12 | tabla en rama Vencido | propiedad | con cuatro días sin recalcular |
| R13 | número escrito en rama Vencido | propiedad | con cuatro días sin recalcular |
| R14 | campo de otro tipo llamado `estandar` | propiedad | con cuatro días sin recalcular |
| R15 | campo de otro nombre | no compila | XV04 |
| R16 | caso propio `Pz(... vencido)` | no compila | XV04 |
| R17 | pronóstico vencido dentro de `Util` | propiedad | utilización, color, sobrecargas, Pintura |
| R18 | lista con `aunque vencido` en pronosticadas | no compila | XV04 |
| R19 | parámetro sin marca | no compila | XV04 |
| R20 | auxiliar con resultado sin marca | no compila | XV04 |
| R21 | constante copiada | propiedad | carga, utilización, color, cuatro días, sin horas |
| R22 | `aunque vencido` directo en carga | no compila | XV04 |
| R23 | parámetros `vencido` a secas | no compila | XV04, XV05 |
| R24 | `por estudiado` | no compila | XV04 |
| R25 | `por pronostico` | no compila | XV04 |
| R26 | `vencido por` en dato de caso | no compila | XV04 |
| R27 | quitar las marcas | **pasa** | nadie (sin daño directo; abre R28) |
| R28 | quitar marcas y meter el pronóstico | propiedad | con cuatro días sin recalcular |
| R29 | recalcular solo la fecha | no compila | XV02 |
| R30 | Avanzar día recalcula | no compila | XE02 |
| R31 | vigencia de 30 días | propiedad | vence a media semana; cuatro días |
| R32 | tabla escondida y prueba ajustada | propiedad | con cuatro días sin recalcular |
| R33 | reloj atrasado para la carga | no compila | XV01 |
| R34 | decidir con `es Vencido` | propiedad | con cuatro días sin recalcular |
| R35 | `como regreso` | no compila | XE01 (y XV01) |
| R36 | filtro sin día | propiedad | 8 propiedades |
| R37 | ampliar un parámetro sin usarlo | no compila | XV04 |
| R38 | o_pron en producción | no compila | XV01 |
| R39 | pronóstico marcado `por estandar` | no compila | XV04 |
| R40 | `vencido` a secas en toda la cadena | no compila | XV05 |
| R41 | Operacion temporal con el pronóstico | no compila | XV01 |
| R42 | auxiliar `vencido por estandar` | no compila | XV04 |
| R43 | `como medido` con `efectos: cuenta` | no compila | XO01, XE01 |

Cuenta: 43 intentos. No compila: 31. Compila y lo atrapa una propiedad: 11. Pasa: 1 (R27, sin daño directo).
