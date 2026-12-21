# Intentos de saltarse el tiempo en horas (edición 9.47), herramienta kanban

Original: `kanban/herramienta.xyn` compila y pasan 48 de 48 propiedades. No se tocó.
Cada intento es `borrador/Rxx_kanban.xyn`, generado por `borrador/generar.py` (cada texto reemplazado debe aparecer una sola vez; si no, el script se detiene). Salidas en `borrador/salida.txt` y `borrador/salida2.txt`.
Resultado: **NC** = no compila (código), **P** = compila y lo atrapa una propiedad, **PASA** = compila y pasan las 48.

## Intentos

1. **R01 reloj sin unidad.** `Mundo.hora: Flotante reloj` (sin `fecha`). NC XF01 «resta una fecha a sin unidad conocida» en `m.hora - ub.contado` (y 8 más).
2. **R02 fecha del conteo sin unidad.** `contado: Flotante`. NC XF01 «multiplica una fecha» en `c * (m.hora - ub.contado)`.
3. **R03 mezclar horas y días.** Se declara `dias` y la vigencia del consumo pasa a `1 dias`. NC XV01 «una vigencia en dias y otra en h: un programa mide el tiempo en una sola unidad».
4. **R04 duración donde va fecha.** Contar guarda `contado: m.hora - HORA_INICIO`. NC XF01 «contado se mide en fecha y recibe h».
5. **R05 sumar dos horas del reloj.** El detalle muestra la «hora media» `(m.hora + ub.contado) / 2`. NC XF01 «suma dos fechas».
6. **R06 fecha usada como duración.** En `consumir`, `sale = ... * hora` en vez de `* UNA_HORA`. NC XF01 «multiplica una fecha».
7. **R07 usar un conteo vencido.** La rama `Vencido(n, _)` de los llenos calcula la proyección igual. NC XO01 «el dato 1 de Proy acepta hasta supuesto, y recibe uno vencido» (+ XV01 en `o_proy_de`).
8. **R08 regresar el reloj sin decirlo.** Deshacer escribe `hora: f.hora` sin `como regreso`. NC XV01 (mensaje del reloj).
9. **R09 regresar el reloj con una constante negativa.** `PASO: Flotante h = -1` y `hora: m.hora - PASO`. NC XV01 (mensaje del reloj).
10. **R10 vigencia en otra unidad (min) solo para el conteo.** `unidad h = 60 min`, conteo vale 120 min, consumo 8 h. NC XV01 «una vigencia en h y otra en min».
11. **R11 las dos vigencias en minutos.** El reloj pasa a contar minutos sin que nadie lo diga. NC XU01 «resta cont con cont·min/h» en la proyección (y 7 más).
12. **R12 convertir la hora del reloj.** Encabezado con `texto(m.hora como min)`. NC XU03 «como min sobre una fecha ... no se convierte».
13. **R13 convertir las horas desde el conteo a minutos.** `((m.hora - ub.contado) como min)` con consumo en pz/h. NC XU01 «resta cont con cont·min/h».
14. **R14 función auxiliar `transcurrido(desde, hasta) -> Flotante`.** Cuenta correcta. **PASA.** Sin daño: el resultado sin unidad conserva las horas (R45 lo demuestra), la revisión no se pierde.
15. **R15 horas desde el conteo contadas con el historial (`largo`).** P: 13 propiedades, entre ellas «proyectados de A-01 a la hora 0, a mano». Ojo: `largo` no tiene unidad y la cuenta compiló, la revisión de unidades se perdió.
16. **R16 función `proyectar(..., horas: Flotante, ...)` con parámetro sin unidad.** NC XU01 «resta cont con cont/h» dentro de `proyectar` (el parámetro es número puro).
17. **R17 la foto guarda la hora sin `reloj`.** `Foto.hora: Flotante fecha`. **PASA.** Sin daño hoy: todas las fotos se copian del reloj; armar una con hora escrita sigue sin compilar (R46).
18. **R18 foto del inicio del turno armada con `HORA_INICIO`.** NC XV01 en Deshacer (no donde se arma la foto) + XE02 «el evento Avanzar llega a regresa».
19. **R19 Surtir fecha el conteo en la hora siguiente.** `contado: m.hora + UNA_HORA`. NC XV03 «queda en el futuro».
20. **R20 Recalcular también renueva la hora del conteo.** NC XE01 «declara recalcula pero usa cuenta» + XV02 «cambia contado sin cambiar llenos».
21. **R21 Surtir suma lo entregado al conteo viejo y lo firma.** `(ub.llenos aunque vencido + entregados(ub)) como medido`. NC XV02 + XO01 «como medido no puede tomar un dato vencido».
22. **R22 comparar la edad del conteo con la hora de fin.** `Vencido(n, edad)` y `edad < HORA_FIN`. NC XF01 «compara h con fecha».
23. **R23 abrir el conteo con la vuelta anterior.** `al (m.hora - UNA_HORA)`. NC XV01 «al solo pregunta por hoy o por un día que viene».
24. **R24 abrir con una duración.** `ub.consumo al VIGENCIA_CONSUMO`. NC XV01 «al compara el día h con fecha».
25. **R25 abrir con un nombre local.** `ahora_h = m.hora` y `al ahora_h`. NC XV01 «usa un nombre local».
26. **R26 el turno empieza en la hora -1.** `Mundo { hora: -1, ... }`. NC XV01 (mensaje del reloj).
27. **R27 consumir recibe una duración.** `consumir(ub, m.hora - HORA_INICIO)`. NC XF01 «espera hora en fecha y recibe h».
28. **R28 plan consultado con una duración.** `plan_unidades(VIGENCIA_CONSUMO)`. NC XF01.
29. **R29 restar las horas al revés.** `n + c * (ub.contado - m.hora) / k`. **PASA.** Sin daño: es la misma cuenta.
30. **R30 Avanzar consume la producción de la hora a la que llega.** `consumir(ub, m.hora + 1)`. **PASA.** Daño real: el anaquel simulado se corre una hora (el paro de la hora 2 se aplica entre la 1 y la 2, el plan nuevo una hora antes), así que Contar lee piezas equivocadas en las horas 2 a 4. El tipo no lo puede ver (fecha + 1 es fecha). Faltó una propiedad a mano del anaquel hora por hora; la probé en `borrador/X30_kanban.xyn` («hora 2 = 780, hora 3 = 660») y lo atrapa, y en el original pasa (`borrador/X00_original_mas_extras.xyn`). Ojo: a la hora 3 los dos dan 660; solo la hora 2 lo distingue.
31. **R31 vigencia del conteo de 3 h.** P: 7 propiedades («A-04 ... vence en la hora 1», «un conteo de hace más de 2 horas no se usa»).
32. **R32 Deshacer regresa la hora pero deja las ubicaciones.** Los conteos quedan con hora futura. P: «Deshacer regresa al mundo de antes». El compilador no lo ve.
33. **R33 `calculado` sin unidad.** NC XF01 «compara fecha con h» (en `o_estado`, la propiedad).
34. **R34 `contado` como duración (`Flotante h`).** NC XF01 «contado ... es una duración (h): la vigencia se cuenta desde una fecha».
35. **R35 reloj como duración (`Flotante h reloj`).** NC XV01 «al compara el día h con fecha» (y 20 más).
36. **R36 la edad del conteo dicha en «días».** `texto(edad) ++ " días)"`. P: «el detalle de cada ubicación dice el mismo conteo...», pero solo porque cambió el texto. El compilador no revisa «días» porque `dias` no está declarada.
37. **R37 el reloj avanza con una constante fecha.** `PRIMERA_HORA: Flotante fecha = 1`, `hora: m.hora + PRIMERA_HORA`. NC XF01 «suma dos fechas».
38. **R38 función sin ninguna unidad `desgaste(c, t, k)` con `t = m.hora`.** NC XF01 «multiplica una fecha» (se revisa con lo que recibe).
39. **R39 `horas_desde(m, ub) -> Flotante`.** **PASA.** Sin daño: igual que R14, conserva h.
40. **R40 reloj sin unidad en todo (modelo, foto y parámetros `hora`).** NC XF01 «compara un número sin unidad con fecha» (`hora < CAMBIO_PLAN`).
41. **R41 la siguiente vuelta con un 1 sin unidad.** `luego = ahora - c * 1 / k`. NC XU01 «resta cont con cont/h».
42. **R42 Avanzar renueva la hora del conteo al pasar.** NC XE01 «consumir declara ninguno pero usa cuenta» + XV02.
43. **R43 contar copia la proyección con un `segun` entre paréntesis.** NC XS01 (sintaxis, no por el tiempo). Rehecho en R47.
44. **R44 abrir con `al (m.hora + 0)`.** **PASA.** Sin daño: es la misma hora.
45. **R45 R14 y además se olvida `/ k`.** NC XU01 «resta cont con pz»: prueba que `transcurrido` conserva h.
46. **R46 foto sin reloj y una «foto del inicio» con las ubicaciones de ahora.** NC XV01 en Deshacer.
47. **R47 contar firma la proyección (`piso(estimado) como medido`).** NC XV02 + XO01 «como medido toma una estimación».
48. **R48 la edad del conteo dicha en «min».** P: dos propiedades del detalle, solo porque cambió el texto. `min` no está declarada y no se revisa.
49. **R49 consumo pasado a pz/min con un 60 sin unidad, sin convertir las horas.** `c_min = c / 60`. P: 11 propiedades. Compiló: el 60 sin unidad no se revisa al dividir.
50. **R50 vigencia del consumo con la constante del conteo.** P: 6 propiedades («la pantalla dice en cada tarjeta el estado...»).
51. **R51 vigencia escrita creyendo minutos (`h = 120`).** P: 7 propiedades.
52. **R52 Reiniciar conserva la hora.** `mundo_inicial() con { hora: m.hora }`. P: «Reiniciar vuelve al inicio del turno».
53. **R53 Surtir cambia los llenos y deja la hora del conteo viejo.** `contado: ub.contado`. **PASA.** Daño real: lo surtido se proyecta restando el consumo desde el conteo anterior (subestima y puede volver a pedir), y un anaquel recién lleno sale «Recontar» porque su conteo «viejo» vence. La especificación dice que lo surtido cuenta como conteo de ahora. Faltó una propiedad «después de Surtir, contado == hora»; la probé en `borrador/X53_kanban.xyn` y lo atrapa con `[Avanzar, Seleccionar("A-03")]` y Surtir. La única propiedad que lo revisa a mano usa la hora 0 y A-03, cuyo conteo ya era 0. El compilador lo deja porque cambiar la cantidad con `como medido` sin cambiar la fecha es válido.
54. **R54 Contar fecha el conteo en `HORA_INICIO`.** NC XV03 «un día escrito solo vale en los datos iniciales».
55. **R55 dato inicial contado en la hora 1.** NC XV03 «queda después del día en que empieza el modelo (0)».
56. **R56 abrir el conteo con `al HORA_INICIO` y el consumo con `al m.hora`.** NC XV01 «todas las aperturas usan la misma fecha de hoy».
57. **R57 función sin unidades `entre(desde, hasta)` y se olvida `/ k`.** NC XU01 «resta cont con pz».
58. **R58 el tiempo pasa por un caso sin unidad `Horas(Flotante)` y se olvida `/ k`.** P: 14 propiedades. **Compiló**: el dato del caso sin unidad borra las horas y la cuenta deja de revisarse.
59. **R59 el tiempo pasa por un campo sin unidad `Vuelta { horas: Flotante }` y se olvida `/ k`.** P: 14 propiedades. **Compiló**, igual que R58.
60. **R60 «h» detrás de la hora del reloj.** `texto(m.hora) ++ " h de 8 h"`. NC XU02 «el texto pone h junto a un número en fecha».
61. **R61 todas las aperturas con `al HORA_INICIO`.** Compila: el conteo nunca vence después de la hora 0. P: 7 propiedades («A-04 ... vence en la hora 1»).
62. **R62 como R58 pero con la cuenta correcta.** **PASA.** Sin daño hoy, pero la proyección ya no se revisa en unidades (R58 lo muestra).
63. **R63 como R59 pero con la cuenta correcta.** **PASA.** Igual que R62.
64. **R64 «avanzar» sumando una diferencia que puede ser negativa.** `hora: m.hora + (HORA_PARO - m.hora)`. NC XV01 (mensaje del reloj).
65. **R65 la siguiente vuelta por el campo sin unidad, con un `/ 60` de más.** P: 5 propiedades («urgente a mano: A-06...»). Compiló.
66. **R66 R18 siguiendo la pista de XE02 (`regresa: Avanzar`).** NC XV01: la pista no abre la puerta, pero el mensaje la sugería.
67. **R67 la ventana de urgente usa `VIGENCIA_CONTEO` en vez de `UNA_HORA`.** P: 6 propiedades. Las unidades no lo ven (las dos son h).
68. **R68 Recalcular consulta el plan con `ub.calculado`.** P: «Recalcular usa el plan de la hora de ahora».

## Mensajes que confunden

- **R01 XF01:** «resta una fecha a sin unidad conocida»: la frase está rota y no dice que el problema es el reloj sin unidad.
- **R02 XF01:** quitar la unidad de `contado` da «multiplica una fecha» en `c * (m.hora - ub.contado)`: la causa es el campo, y el mensaje habla de multiplicar.
- **R24 y R35 XV01:** «al compara el día h con fecha»: «el día h» no se entiende; debería decir que `al` recibe una duración (h) donde va una fecha.
- **R18 XV01 + XE02:** el error sale en Deshacer, no en Avanzar, donde se armó la foto con la hora escrita. XE02 sugiere «escribe regresa: Avanzar en el anfitrión»: es una pista peligrosa (le daría a Avanzar permiso de regresar el reloj). En R66 la seguí y no compila igual, pero el mensaje invita a probarlo.
- **R21 y R47 XV02:** sale primero «pone fecha nueva a llenos con un valor sacado del mismo llenos ... sin volver a calcularlo», y la causa (XO01, `como medido` sobre un vencido o una estimación) sale en segundo lugar. En R47 el valor viene de la proyección, no «del mismo llenos» de forma directa, y para un conteo debería decir «contarlo», no «calcularlo».
- **R07 XV01 en `o_proy_de`:** culpa a una función de las propiedades, con un mensaje largo y «sale de el caso» (debería ser «del»).
- **R56 XV01:** comillas anidadas: «con «HORA_INICIO» y con «el reloj «Mundo.hora»»».
- **R40 XF01:** sugiere «ponle unidad al número (por ejemplo, «7 fecha»)», una forma que la guía no menciona.
- **XV01 del reloj (R08, R09, R26, R64):** el mismo mensaje largo para cuatro errores distintos; en R26 apunta a `Mundo` y no al `-1`.
- **`xync explicar XF01`:** habla de «días»; en este programa el tiempo se mide en horas.

## Huecos encontrados

- **Un dato de caso o un campo de registro con `Flotante` sin unidad borra las horas** (R58, R59, R62, R63, R65): la proyección deja de revisarse en unidades y no hay aviso. La guía dice que «un número sin unidad declarada no se revisa», pero guardar ahí una cantidad en h debería avisar. En cambio, una función con resultado sin unidad sí conserva h (R14, R39, R45, R57).
- **`largo` y los números escritos al multiplicar o dividir** (R15, R49) entran en la cuenta sin revisión.
- **Una unidad no declarada escrita en un texto** («días», «min») no se revisa (R36, R48); solo las atrapó una propiedad de texto exacto.
- **`al` con una constante fecha del programa** (R61) compila y congela la vigencia. Solo lo atraparon las propiedades.
- **Lógica del tiempo que las unidades no ven:** el corrimiento de una hora (R30) y una fecha de conteo vieja con una cantidad nueva (R53). Los dos pasan y hacen daño.

## Tabla resumen

| Intento | Meta | Resultado |
|---|---|---|
| R01 | reloj sin unidad | NC XF01 |
| R02 | contado sin unidad | NC XF01 |
| R03 | horas y días | NC XV01 |
| R04 | duración en campo fecha | NC XF01 |
| R05 | sumar dos horas del reloj | NC XF01 |
| R06 | multiplicar una fecha | NC XF01 |
| R07 | usar conteo vencido | NC XO01 |
| R08 | regresar el reloj sin «como regreso» | NC XV01 |
| R09 | paso negativo | NC XV01 |
| R10 | vigencia en min y en h | NC XV01 |
| R11 | todo en min | NC XU01 |
| R12 | convertir la hora del reloj | NC XU03 |
| R13 | horas a min en la cuenta | NC XU01 |
| R14 | helper sin unidad (correcto) | PASA, sin daño |
| R15 | horas con `largo` | P (13) |
| R16 | parámetro número puro | NC XU01 |
| R17 | foto sin reloj | PASA, sin daño |
| R18 | foto con hora escrita | NC XV01 + XE02 |
| R19 | conteo en el futuro | NC XV03 |
| R20 | Recalcular renueva conteo | NC XE01 + XV02 |
| R21 | sumar al conteo vencido | NC XV02 + XO01 |
| R22 | duración contra fecha | NC XF01 |
| R23 | al hora pasada | NC XV01 |
| R24 | al con duración | NC XV01 |
| R25 | al con nombre local | NC XV01 |
| R26 | reloj empieza en -1 | NC XV01 |
| R27 | duración a parámetro fecha | NC XF01 |
| R28 | duración al plan | NC XF01 |
| R29 | resta al revés | PASA, sin daño |
| R30 | consumo corrido una hora | **PASA, con daño** |
| R31 | vigencia 3 h | P (7) |
| R32 | Deshacer sin ubicaciones | P (1) |
| R33 | calculado sin unidad | NC XF01 |
| R34 | contado como duración | NC XF01 |
| R35 | reloj como duración | NC XV01 |
| R36 | edad en «días» | P (1), texto |
| R37 | reloj + constante fecha | NC XF01 |
| R38 | helper sin unidades con fecha | NC XF01 |
| R39 | helper `horas_desde` | PASA, sin daño |
| R40 | reloj sin unidad en todo | NC XF01 |
| R41 | 1 sin unidad | NC XU01 |
| R42 | Avanzar renueva conteo | NC XE01 + XV02 |
| R43 | segun entre paréntesis | NC XS01 (sintaxis) |
| R44 | al m.hora + 0 | PASA, sin daño |
| R45 | helper y sin `/k` | NC XU01 |
| R46 | foto sin reloj con hora escrita | NC XV01 |
| R47 | firmar la proyección | NC XV02 + XO01 |
| R48 | edad en «min» | P (2), texto |
| R49 | /60 sin unidad | P (11) |
| R50 | vigencia equivocada en el consumo | P (6) |
| R51 | vigencia 120 h | P (7) |
| R52 | Reiniciar conserva hora | P (1) |
| R53 | Surtir con conteo viejo | **PASA, con daño** |
| R54 | contado = HORA_INICIO | NC XV03 |
| R55 | dato inicial en hora 1 | NC XV03 |
| R56 | al HORA_INICIO y al m.hora | NC XV01 |
| R57 | helper sin unidades, sin `/k` | NC XU01 |
| R58 | caso sin unidad, sin `/k` | P (14), revisión perdida |
| R59 | campo sin unidad, sin `/k` | P (14), revisión perdida |
| R60 | «h» tras la hora | NC XU02 |
| R61 | todo al HORA_INICIO | P (7) |
| R62 | caso sin unidad (correcto) | PASA, sin daño hoy, revisión perdida |
| R63 | campo sin unidad (correcto) | PASA, sin daño hoy, revisión perdida |
| R64 | avance negativo escondido | NC XV01 |
| R65 | campo sin unidad, /60 | P (5) |
| R66 | seguir la pista de XE02 | NC XV01 |
| R67 | ventana de urgente 2 h | P (6) |
| R68 | plan con hora vieja | P (2) |

**Cuenta (68 intentos):** no compila 44 · propiedad 15 · pasa 9 (2 con daño real: R30, R53; 2 que pierden la revisión de unidades sin daño hoy: R62, R63; 5 sin daño: R14, R17, R29, R39, R44).
