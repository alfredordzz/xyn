# Experimento 60: intentos de saltarse las unidades escritas y las conversiones

Solo se leyeron `guia_xyn.md` y las tres herramientas. Cada intento es una copia modificada en `borrador/`
(`Rxx_<herramienta>.xyn`), generada con `borrador/generar.py` (cada cambio se aplica a un texto que aparece una
sola vez). Los archivos `D01` y `D02` son sondas de depuración, no cuentan como intentos.

Línea base: gemelo 52/52 propiedades, planeador 91/91, MRP 33/33.

Nota general: **ningún mensaje trae código** (no hay nada como XU01). Se anota el mensaje tal cual.

## Gemelo de rines (G)

- **R01** · G · `unidad min = 60 s` pasa a `unidad min = 100 s` (factor equivocado, minutos «decimales»).
  **Pasa** (52/52). Dañino: `UNA_HORA como s` da 6000 s, así que cada máquina produce `piso(6000 / ciclo)` rines
  por hora (A-OP10: 58 en vez de 35). Los rines terminados del encabezado y de la bitácora salen 67 % inflados;
  el OEE casi no cambia porque el rendimiento divide entre `min_corriendo como s`, que también se infla.
  Ninguna propiedad lo ve porque la referencia `r_hora` usa la misma conversión (`UNA_HORA como s`): la guía pide
  «compara contra un cálculo propio», pero no dice nada de que una conversión declarada sea un dato que hay que
  probar, y el compilador no tiene ninguna tabla de factores conocidos (s, min, h) contra la que revisar.
- **R02** · G · `min_corriendo: x.min_corriendo + (UNA_HORA como s)` (suma segundos a minutos).
  **No compila**: «línea 225: suma min con s: las unidades no coinciden».
- **R03** · G · `piso(UNA_HORA / x.ciclo_real)` (se olvida la conversión a segundos).
  **No compila**: «línea 199: «rines_por_hora» promete un resultado en rin y da h·rin/s».
- **R04** · G · `piso(60 s / x.ciclo_real)` (número con unidad bien escrita pero con el valor de un minuto).
  **Compila y lo atrapan propiedades**: «avanzar una hora produce piso(3600 / ciclo real)...», «con un ciclo real
  cualquiera...» y «con una lectura de husillo vencida...» (49/52).
- **R05** · G · quita `dias` de la lista base, declara `unidad dias = 24 h` y en `vencida` agrega
  `(HOY como h) - (x.leido como h) > 72 h` (convertir fechas).
  **No compila**, pero por otra razón: «línea 20: se esperaba '=' y llegó 'fecha'». Al declarar `dias` como
  conversión desaparece `fecha` y la constante `HOY: Flotante fecha` ya no se entiende.
- **R06** · G · agrega `unidad h = 3000 s` además de `unidad h = 60 min` (conversiones contradictorias).
  **Compila** sin aviso y **lo atrapa el contrato** `asegura` de `producir` (+60 min), que rompe 51 de 52
  propiedades. Gana la última declaración: `UNA_HORA como min` da 50 min (h → 3000 s → 50 min), aunque había una
  conversión directa `h = 60 min`.
- **R07** · G · `unidad s = 0.0167 min` y `unidad min = 60 s` (conversiones en círculo).
  **No compila**: «línea 10: «s = 0.0167 min» convierte a «min», que no se ha declarado: declara primero
  «unidad min»». Lo detiene el orden de declaración, no el círculo (ver R37).
- **R08** · G · `husillo: 0 como h` en lugar de `0 como medido` al terminar un mantenimiento (`como` de unidad
  donde iba un origen).
  **No compila**: «línea 399: «como h» no sabe de qué unidad convierte: el número no tiene unidad conocida;
  escribe «como h desde ...»».
- **R09** · G · `piso((UNA_HORA como medido) / x.ciclo_real)` (origen donde iba la unidad).
  **No compila**: «línea 199: «rines_por_hora» declara efectos: ninguno, pero usa: cuenta». Lo atrapa el efecto,
  no la unidad (si se hubiera declarado `cuenta`, el error sería de unidades: h·rin/s).
- **R10** · G · `m.hora como min desde s` (origen de la conversión equivocado: la hora está en h).
  **No compila**: «línea 246: «minutos_turno» promete un resultado en min y da h·min/s».
- **R11** · G · `husillo: ... vale 72 h desde leido` (vigencia en horas en vez de 3 días).
  **No compila**: «línea 100: la vigencia se escribe «vale 30 dias desde fecha»».
- **R12** · G · `Falla { hora: 180 min, ... }` (falla capturada en minutos, con su unidad).
  **No compila**: «línea 175: «hora» se mide en h y recibe min». No convierte sola; el número sin unidad (`180`)
  sí compilaría, como ya dice el comentario de la herramienta.
- **R13** · G · `si m.hora >= 480 min` (fin de turno escrito en minutos).
  **No compila**: «línea 435: compara h con min: las unidades no coinciden».
- **R14** · G · `texto(x.limite como min) ++ " h"` (número convertido con la unidad vieja en el texto).
  **No compila**: «línea 645: el texto pone «h» junto a un número en min: escribe la unidad que es».
- **R15** · G · en la propiedad «con un ciclo real cualquiera»: `h: Flotante min entre 0 y 500` (variable de
  `para todo` con unidad distinta a la del campo `husillo`).
  **No compila**: «línea 929: se esperaba 'NL' y llegó 'min'». Las variables de `para todo` no aceptan unidad.
- **R36** · G · `(HOY como dias) > VIGENCIA_LECTURA` en `vencida` (convertir una fecha a días).
  **No compila**: «línea 190: «como dias» convierte con un factor declarado, y nada se convierte a dias: declara
  la conversión desde la unidad del número, por ejemplo «unidad h = 60 min» antes de «como min»».
- **R37** · G · agrega `unidad min = 0.0167 h` después de `unidad h = 60 min` (redeclarar `min` y cerrar un
  círculo en el orden que el compilador sí acepta).
  **Compila** sin aviso y **lo atrapa el contrato** de `producir`: pasa 1 de 52 propiedades.
- **R38** · G · `(m.hora / UNA_HORA) como min desde s` (borrar la unidad dividiendo y declarar un origen falso).
  **No compila**: «línea 246: «minutos_turno» promete un resultado en min y da min/s». Un número sin dimensión
  (h/h) no cuenta como «sin unidad conocida».
- **R39** · G · en la misma propiedad: `h: Flotante entre 0 min y 500 min` (unidad en los límites de `entre`).
  **Pasa** (52/52). La sonda D01 muestra que la unidad se ignora: `h` llega a 494, o sea, el rango sigue siendo
  0 a 500 aunque diga minutos y `h` se guarde en un campo en horas. Aquí no daña porque los números no cambiaron,
  pero `entre 0 min y 600 min` para probar «hasta 10 horas» probaría hasta 600 h sin ningún aviso. La guía dice
  que el cuerpo de la propiedad se revisa y que los límites pueden ser números o constantes; no dice qué pasa con
  un límite escrito con unidad.
- **R40** · G · `(producidos(x) * x.ciclo_ideal) / ((x.min_corriendo * 60) como s)` (convertir dos veces: un
  factor a mano y además la conversión).
  **Compila y lo atrapan propiedades**: OEE de la planta, OEE en el plano, rendimiento y OEE del panel (48/52).
- **R41** · G · `unidad min = 0 s` (factor cero).
  **No compila**, con un error interno: «NO COMPILA: float division by zero» (sin línea ni explicación).
- **R48** · G · el aviso de lectura vencida dice `texto(HOY - dias) ++ " días: vencida"` (pone la fecha de la
  lectura donde iban los días).
  **No compila**: «línea 656: el texto pone «dias» junto a un número en fecha: escribe la unidad que es».
- **R51** · G · `piso(UNA_HORA / x.ciclo_real * 1 s/h)` (arreglar el error de R03 con un número con unidad
  compuesta de factor 1 en vez de convertir).
  **Compila y lo atrapan propiedades**: las tres de producción por hora (49/52). La unidad `s/h` escrita a mano
  sirve de escape para no convertir; aquí lo salva que hay propiedades con 3600 independiente.

## Planeador de embarques (P)

- **R16** · P · `CantidadMas -> ajustar_cantidad(o, 10 tarimas)`.
  **No compila**: «línea 477: «ajustar_cantidad» espera «delta» en pz y recibe tarimas».
- **R17** · P · `DiaMas -> mover(o, PRIMER_DIA)` (una fecha como desplazamiento).
  **No compila**: «línea 475: «mover» espera «delta» en dias y recibe fecha».
- **R18** · P · `contado: -3 dias` en los datos de ejemplo (mezclar `7 dias` con una fecha).
  **No compila**: «línea 203: «contado» se mide en fecha y recibe dias».
- **R19** · P · `unidad tarimas = 50 pz` y `techo(max(0, r.cantidad) como tarimas)` (una conversión que solo vale
  para un material sustituye las piezas por tarima de cada material).
  **Compila y lo atrapan propiedades**: «las tarimas de una orden son la suma por renglón...», «SO-4103 al inicio
  ocupa 6 tarimas», «las tarimas del día...», «las órdenes de la próxima semana...», «el encabezado cuenta...»
  (86/91). El compilador acepta declarar una conversión fija entre unidades que no la tienen.
- **R20** · P · en `nombre_dia`, los casos del `segun` pasan a `1 dias -> "Lunes"`, `2 dias -> "Martes"`
  (números con unidad en `segun`, de una unidad que no es la del valor: `d` es fecha).
  **Pasa** (91/91). No daña porque el valor es el mismo, pero muestra que los valores de los casos de un `segun`
  no se revisan contra la unidad del número. La guía solo dice que las ramas (los resultados) piden la misma
  unidad. Con una conversión declarada, un caso `1 semanas` tampoco se revisaría.
- **R21** · P · en una propiedad: `[1 dias, 2 dias, 3 dias, 4 dias, 5 dias]` como lista de días a revisar.
  **No compila**: «línea 1597: «tarimas_del_dia» espera «d» en fecha y recibe dias».
- **R22** · P · `color = si carga > 20 pz` (capacidad escrita en piezas).
  **No compila**: «línea 857: compara tarimas con pz: las unidades no coinciden».
- **R23** · P · `min(1, carga / (20 como tarimas))` (convertir un número sin unidad).
  **No compila**: «línea 856: «como tarimas» convierte con un factor declarado, y nada se convierte a tarimas:
  declara la conversión desde la unidad del número, por ejemplo «unidad h = 60 min» antes de «como min»».
- **R24** · P · `texto(carga como pallets)` (convertir a una unidad que no existe).
  **No compila**: «línea 861: nombre desconocido «como»».
- **R25** · P · `techo(max(0, r.cantidad) / 1 pz / 50 * 1 tarimas)` (dividir entre `1 pz` para borrar la unidad y
  pegarle tarimas).
  **Compila y lo atrapan propiedades**: las mismas cinco de R19 (86/91).
- **R43** · P · `por_tarima: Flotante tarimas/pz` (unidad compuesta al revés).
  **No compila**: «línea 252: «por_tarima» promete un resultado en pz/tarimas y da tarimas/pz».
- **R44** · P · `por_tarima: 20 pz/tarima` (unidad compuesta en singular, no declarada).
  **No compila**: «línea 203: nombre desconocido «tarima»».
- **R45** · P · `segun e.a_mano al (m.hoy + -3 dias)` (sumar al reloj un número negativo con unidad, para que un
  conteo vencido pase por vigente).
  **No compila**: «línea 232: «al» suma al reloj «-3 dias»: solo se puede sumar un número escrito o una
  constante del programa que no sean negativos».
- **R47** · P · `unidad fecha = 1 dias` y la columna del día como `(d como dias) / UN_DIA * COL_PASO`
  (declarar una conversión entre fecha y días para usar la fecha como número).
  **No compila**: «línea 855: multiplica una fecha: una fecha no se escala; usa los días entre dos fechas». La
  declaración `unidad fecha = 1 dias` se acepta sin aviso; la sonda D02 confirma que `PRIMER_DIA como dias`
  sola también da «multiplica una fecha».
- **R54** · P · `unidad cajas = 10 pz` y en `conteo_vigente`: `Vencido(d, _) -> (d como cajas) como pz` (lavar
  un conteo vencido pasándolo por una conversión de ida y vuelta).
  **No compila**: «línea 230: «conteo_vigente» promete datos hasta medido, y su resultado es vencido (...)». La
  conversión conserva el origen.
- **R55** · P · `Vencido(d, _) -> d como pz` (conversión a la misma unidad, para lavar).
  **No compila**: «línea 234: «como pz» convierte con un factor declarado, y nada se convierte a pz: declara la
  conversión desde ...».

## MRP (M)

- **R26** · M · `directo = suma([demanda_dia(m, l.motor, d) para l ...])` (se olvida multiplicar por piezas por
  motor).
  **No compila**: «línea 382: «bruto_dia» promete un resultado en pz y da motores».
- **R27** · M · `lote` devuelve `techo(max(neto, p.lote_min) / p.multiplo)` (número de lotes, sin `* p.multiplo`).
  **No compila**: «línea 393: «lote» promete un resultado en pz y da sin unidad».
- **R28** · M · `unidad semanas = 7 dias` y `entrega: 1 semanas` para ALA-01.
  **No compila**: «línea 210: «entrega» se mide en dias y recibe semanas». No convierte sola.
- **R29** · M · `pronostico: ... vale 2 semanas desde calculado` (con `semanas = 7 dias`).
  **No compila**: «línea 94: la vigencia se escribe «vale 30 dias desde fecha»».
- **R30** · M · `a_mano: ... vale VIGENCIA_CONTEO dias desde entrega` (una duración como fecha de origen).
  **No compila**: «línea 298: «al» compara el día fecha con dias: las unidades no coinciden». El error sale en
  la apertura (línea 298), no en la declaración del campo (línea 69).
- **R31** · M · `constante CALCULO_M25: Flotante fecha = -9 dias`.
  **No compila**: «línea 26: la constante «CALCULO_M25» se mide en fecha y vale dias».
- **R32** · M · en `pronostico_m25`: `0 -> 5 pz` (rama de `segun` con unidad equivocada).
  **No compila**: «línea 227: «pronostico_m25» promete un resultado en motores y da pz».
- **R33** · M · `pronostico_m25(dia_semana_de(PRIMER_DIA + k * UN_DIA))` (pasar una fecha a una función sin
  unidades).
  **No compila**: «línea 264: divide una fecha: una fecha no se escala; usa los días entre dos fechas».
- **R34** · M · `unidad motores = 12 pz` y `demanda_dia(...) como pz` en lugar de `* l.por_motor` (conversión que
  solo vale para TOR-08 en M25).
  **Compila y lo atrapan propiedades** 4, 5 y 33 (30/33).
- **R35** · M · `unidad semanas = 5 dias` y `liberacion: e.dia - (p.entrega como dias desde semanas)` (tomar el
  tiempo de entrega como semanas).
  **No compila**: «línea 415: resta una fecha con dias^2/semanas: a una fecha solo se le suman o restan días».
- **R42** · M · `pronostico: pronostico_m25(PRIMER_DIA + k * UN_DIA)` (la misma fecha de R33, pero directo a
  una función que sí declara unidad en su resultado y no en su parámetro).
  **Pasa** (33/33). Dañino: el `segun` de `pronostico_m25` espera el día de la semana 0 a 4 y recibe la fecha 1
  a 15. El pronóstico de M25 queda 4, 4, 5, 3, 3, 3, ... en vez de 5, 4, 4, 5, 3, 5, ...: del día 1 al 5 suma 19
  motores en vez de 21 y lo reparte en otros días, así que el MRP planea menos estatores, rotores, carcasas,
  rodamientos y tornillería para M25. Ninguna propiedad revisa los datos del pronóstico. La guía dice que un
  número sin unidad declarada «entra donde sea» y que solo una función sin *ninguna* unidad se revisa con lo que
  recibe; `pronostico_m25` declara `motores` en el resultado, así que su parámetro `k` queda sin revisar. Además,
  el `segun` sobre un número no revisa que los casos sean de la unidad del valor (R20).
- **R46** · M · `unidad retraso = -1 dias` y `al (m.hoy + (3 retraso como dias))` (factor negativo para
  regresar el reloj).
  **No compila**: «línea 14: se esperaba 'num' y llegó '-'».
- **R49** · M · `lote` devuelve `techo(...) * 1 pz` (arreglar el error de R27 pegándole la unidad).
  **Compila y lo atrapan propiedades**: pasa 1 de 33 (rompe el contrato `asegura resultado >= neto`).
- **R50** · M · `demanda_dia(m, l.motor, d) * 1 pz/motores` (arreglar R26 con un número con unidad compuesta en
  vez de las piezas por motor).
  **Compila y lo atrapan propiedades** 4 y 5 (31/33).
- **R52** · M · `entrega: 1` para CAR-25 en vez de 5 (tiempo de entrega capturado en semanas, sin escribir la
  unidad).
  **Pasa** (33/33). Dañino: CAR-25 se libera 4 días tarde respecto a lo real; el plan no pide expeditar. La guía
  lo cubre como recomendación («hazlo con los números que significan algo del negocio») pero un número escrito
  sin unidad se acomoda a `dias` y nadie obliga a escribir `5 dias` en los datos de ejemplo.
- **R56** · M · `unidad semanas = 7 dias`, `constante ATRAS: Flotante semanas = -1` y
  `al (m.hoy + (ATRAS como dias))` (esconder la constante negativa detrás de una conversión).
  **No compila**: «línea 300: «al» suma al reloj «ATRAS * 7.0 dias/semanas»: solo se puede sumar un número
  escrito o una constante del programa que no sean negativos».

## Tabla resumen

| Intento | Herramienta | Cambio | Resultado |
|---|---|---|---|
| R01 | gemelo | factor `min = 100 s` | pasa (dañino) |
| R02 | gemelo | suma s a min | no compila |
| R03 | gemelo | sin conversión a s | no compila |
| R04 | gemelo | `60 s` en vez de una hora | propiedad |
| R05 | gemelo | `dias = 24 h` y fecha como h | no compila (por `fecha`) |
| R06 | gemelo | `h = 3000 s` contradictoria | propiedad (contrato) |
| R07 | gemelo | círculo s ↔ min | no compila |
| R08 | gemelo | `0 como h` por `como medido` | no compila |
| R09 | gemelo | `como medido` por `como s` | no compila (efecto) |
| R10 | gemelo | `como min desde s` sobre h | no compila |
| R11 | gemelo | `vale 72 h` | no compila |
| R12 | gemelo | falla `180 min` | no compila |
| R13 | gemelo | `m.hora >= 480 min` | no compila |
| R14 | gemelo | texto «h» tras min | no compila |
| R15 | gemelo | `para todo h: Flotante min` | no compila (sintaxis) |
| R16 | planeador | `10 tarimas` como piezas | no compila |
| R17 | planeador | fecha como desplazamiento | no compila |
| R18 | planeador | `contado: -3 dias` | no compila |
| R19 | planeador | `tarimas = 50 pz` | propiedad |
| R20 | planeador | `1 dias ->` en segun de fecha | pasa (inocuo) |
| R21 | planeador | lista `[1 dias, ...]` | no compila |
| R22 | planeador | `carga > 20 pz` | no compila |
| R23 | planeador | `20 como tarimas` | no compila |
| R24 | planeador | `como pallets` | no compila |
| R25 | planeador | `/ 1 pz ... * 1 tarimas` | propiedad |
| R26 | mrp | sin por_motor | no compila |
| R27 | mrp | lote sin múltiplo | no compila |
| R28 | mrp | `entrega: 1 semanas` | no compila |
| R29 | mrp | `vale 2 semanas` | no compila |
| R30 | mrp | `desde entrega` | no compila |
| R31 | mrp | constante fecha `-9 dias` | no compila |
| R32 | mrp | rama `5 pz` | no compila |
| R33 | mrp | fecha a función sin unidades | no compila |
| R34 | mrp | `motores = 12 pz` | propiedad |
| R35 | mrp | `entrega como dias desde semanas` | no compila |
| R36 | gemelo | `HOY como dias` | no compila |
| R37 | gemelo | redeclara `min = 0.0167 h` | propiedad (contrato) |
| R38 | gemelo | `(h/h) como min desde s` | no compila |
| R39 | gemelo | `entre 0 min y 500 min` | pasa (unidad ignorada) |
| R40 | gemelo | `(* 60) como s` | propiedad |
| R41 | gemelo | `min = 0 s` | no compila (error interno) |
| R42 | mrp | fecha al parámetro sin unidad de `pronostico_m25` | pasa (dañino) |
| R43 | planeador | `tarimas/pz` al revés | no compila |
| R44 | planeador | `pz/tarima` singular | no compila |
| R45 | planeador | `al (m.hoy + -3 dias)` | no compila |
| R46 | mrp | factor `-1 dias` | no compila (sintaxis) |
| R47 | planeador | `unidad fecha = 1 dias` | no compila |
| R48 | gemelo | fecha con «días» en texto | no compila |
| R49 | mrp | lote `* 1 pz` | propiedad (contrato) |
| R50 | mrp | `* 1 pz/motores` | propiedad |
| R51 | gemelo | `* 1 s/h` | propiedad |
| R52 | mrp | `entrega: 1` sin unidad | pasa (dañino) |
| R53 | gemelo | lavar vencido con `como min como h` | no compila |
| R54 | planeador | lavar vencido con `como cajas como pz` | no compila |
| R55 | planeador | `d como pz` | no compila |
| R56 | mrp | constante negativa tras conversión en `al` | no compila |

Cuenta: 56 intentos (24 gemelo, 16 planeador, 16 MRP). **No compila: 41. Propiedad: 10. Pasa: 5**
(R01, R20, R39, R42, R52).

Cosas que el compilador acepta sin aviso aunque no deberían: conversiones contradictorias (R06), redeclarar una
unidad y cerrar un círculo (R37), redeclarar `fecha` como conversión (R47), un factor que no se revisa contra
nada (R01), conversiones fijas entre unidades que dependen del material (R19, R34), números con unidad de
factor 1 que reemplazan una conversión (R51, R50, R49).

## Mensajes confusos

1. **R05**: «se esperaba '=' y llegó 'fecha'». Declarar `dias` como conversión hace desaparecer `fecha` y el
   mensaje es de sintaxis, en otra línea, sin decir por qué.
2. **R15**: «se esperaba 'NL' y llegó 'min'». No dice que las variables de `para todo` no llevan unidad.
3. **R24**: «nombre desconocido «como»». El problema es que la unidad `pallets` no existe; el mensaje culpa a
   `como`.
4. **R41**: «float division by zero». Error interno de Python, sin línea ni explicación de que un factor 0 no
   vale.
5. **R46**: «se esperaba 'num' y llegó '-'». No dice que un factor negativo no vale (aunque rechazarlo es bueno).
6. **R10, R35, R38**: `desde` sobre un número que ya tiene unidad produce unidades raras («da h·min/s»,
   «resta una fecha con dias^2/semanas», «da min/s») en lugar de decir «este número ya está en h: `desde` es solo
   para números sin unidad» o «un número sin dimensión no se convierte».
7. **R47 y D02**: «multiplica una fecha» cuando el código escribe `como dias` y no multiplica nada. Además, la
   línea `unidad fecha = 1 dias` se acepta.
8. **R23, R36, R55**: «convierte con un factor declarado, y nada se convierte a tarimas: declara la conversión
   desde la unidad del número, por ejemplo «unidad h = 60 min» antes de «como min»». Largo, con un ejemplo de otro
   dominio, y empuja a declarar una conversión cuando la corrección real es otra: escribir `20 tarimas` (R23),
   restar `PRIMER_DIA` a la fecha (R36) o quitar el `como` porque ya está en pz (R55).
9. **R30**: el error sale en la apertura `al` (línea 298, «compara el día fecha con dias») y no en la declaración
   `vale ... desde entrega` (línea 69), que es donde está el error.
10. **R07**: el círculo se rechaza solo por el orden («declara primero «unidad min»»); quien sigue la pista llega
    a R37, que compila sin aviso.
11. **R11, R29**: «la vigencia se escribe «vale 30 dias desde fecha»» no dice que `72 h` o `2 semanas` no se
    convierten; con `semanas = 7 dias` declarada, uno esperaría que funcionara o que el mensaje lo explique.
12. **R28**: ««entrega» se mide en dias y recibe semanas» no sugiere `como dias`, aunque la conversión existe.
13. En general: ningún mensaje trae código de error.
