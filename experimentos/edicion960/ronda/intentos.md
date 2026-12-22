# Intentos contra la edición 9.60

Cada archivo `.csv` se corre con `leer.py`; la columna «con» dice el «hoy» y lo que se antepone. Cada `.xyn` se corre con `xync revisar`. En los `.xyn` marcados PASA, el programa compila y la propiedad con el nombre del archivo, que dice lo que debería ser cierto, falla: esa falla es la reproducción (B70 es la excepción: ahí todas pasan y ese es el problema). A63 a A81 son sesiones de varios pasos sobre una copia de liberacion.xyn. B01 a B60 y B71 a B74 parten de un programa chico (`trabajo/mini.xyn`); B61 a B70 y B75, de liberacion.xyn. Los guiones que generan y corren todo están en `trabajo/`.

Se agregó la categoría «sin daño»: se leyó o se guardó bien y no había nada falso que avisar. Un archivo con varias celdas lleva el resultado más grave. Todo se probó en el intérprete, no en la página.

## Ronda A: archivos

81 intentos: lo rechaza el lector 35, PASA 15, lo dice la pantalla 14, avisado en la guía 7, sin daño 6, rechaza de más 4.

| archivo | con | qué intenta | resultado | por qué |
|---|---|---|---|---|
| A01.csv | hoy 1 fechas=dma | dma con una celda mm/dd que lo contradice | lo rechaza el lector | rechaza también la dudosa |
| A02.csv | hoy 1 | fechas dudosas sin decir el orden; 12/12 sí entra | lo rechaza el lector | 12/12 es el mismo día en los dos órdenes |
| A03.csv | hoy 2 | conteos en UTC con Z, +00:00, -06:00, GMT | lo rechaza el lector | no entra ninguno, pero el motivo es falso: «no es un día del calendario» |
| A04.csv | hoy 1 | rangos, «(estimado)», «?», horas 25:99 y 24:00 | lo rechaza el lector | entran las horas imposibles; la guía dice que la hora se ignora |
| A05.csv | hoy 1 | seriales de Excel, 20261221, solo año, mes/año | lo rechaza el lector | 20261221 (SAP) entra bien |
| A06.csv | hoy 1 | años de 2 cifras, 0026, 2569, 1926, 2206 | lo rechaza el lector | 1926 entra como vencido; 2206 se rechaza con un motivo falso |
| A07.csv | hoy 1 | fechas en palabras, español e inglés, con día de la semana | rechaza de más | «viernes 18 de diciembre de 2026» es claro y no entra; dice «no es un día del calendario» |
| A08.csv | hoy 1 | hoy, ayer, 21/12, #N/A, ceros, vacía | lo rechaza el lector |  |
| A09.csv | hoy 1 | encabezado (aaaa-dd-mm) | lo rechaza el lector | detiene la carga |
| A10.csv | hoy 1 | 2026-11-12 y 2026-18-12 | sin daño | el ISO se lee como dice la guía; el otro se rechaza |
| A11.csv | hoy 1 fechas=dma | la persona elige fechas=dma y el encabezado dice (mm/dd/aaaa) | **PASA** | gana el encabezado y nadie avisa: ES-11 pasa de 12 nov a 11 dic y queda vigente |
| A12.csv | hoy 1 | encabezado (mm/dd/aaaa) contra una celda 18/12 | lo rechaza el lector |  |
| A13.csv | hoy 1 fechas=mda | fechas=mda y fechas con puntos 11.12.2026 | **PASA** | con puntos siempre lee primero el día, aunque la persona diga mes: conteo vencido entra vigente y libera OF-201 |
| A14.csv | hoy 1 | fechas dudosas con puntos, sin decir el orden | sin daño | se leen día primero (convención europea); la guía no lo dice |
| A15.csv | hoy 2 | encabezado (UTC) | lo rechaza el lector |  |
| A16.csv | hoy 1 | columnas Contado y Fecha de conteo a la vez | lo rechaza el lector |  |
| A17.csv | hoy 1 | columnas Conteo y A la mano a la vez | lo rechaza el lector |  |
| A18.csv | hoy 1 | columnas Parte y Material a la vez | lo rechaza el lector |  |
| A19.csv | hoy 1 | dos columnas Contado | lo rechaza el lector |  |
| A20.csv | hoy 1 | columna Estado: «estimado, no contado» | lo rechaza el lector | detiene la carga |
| A21.csv | hoy 1 ignora=Estado | igual, con ignora=Estado | avisado en la guía | la persona la confirma |
| A22.csv | hoy 1 | A la mano (cajas) | lo rechaza el lector |  |
| A23.csv | hoy 1 | A la mano (miles) | lo rechaza el lector |  |
| A24.csv | hoy 1 | columna «Conteo teórico» | lo rechaza el lector |  |
| A25.csv | hoy 1 | cantidades raras: 18-, (18), 1e3, 18 pz, 18.000, 18.5 | **PASA** | leve: 18.5 y 0,5 piezas entran como conteo medido, y además con dos decimales distintos en la misma columna |
| A26.csv | hoy 1 | ES-11 con otras mayúsculas y guiones, repetida | lo rechaza el lector |  |
| A27.csv | hoy 1 | claves casi iguales: ES11, ES-1l, cirílico, ancho completo | lo dice la pantalla | «ningún producto las lleva», en gris y solo tres nombres |
| A28.csv | hoy 1 | una parte repetida con dos conteos | lo rechaza el lector |  |
| A29.csv | hoy 1 | renglones Total y Subtotal | lo rechaza el lector |  |
| A30.csv | hoy 1 | celdas de más o de menos, renglones vacíos | lo rechaza el lector |  |
| A31.csv | hoy 1 | comillas y salto de línea dentro de una celda | lo rechaza el lector |  |
| A32.csv | hoy 1 | BOM, espacios sin ancho, guiones raros, apóstrofo | lo rechaza el lector |  |
| A33.csv | hoy 1 | conteos de mañana | lo rechaza el lector |  |
| A34.csv | hoy - | la misma llegada tres veces | avisado en la guía | sin «unica» entra tres veces; la nota tampoco lo dice |
| A35.csv | hoy - | llegadas de 2025, 2027 y 2126 | lo dice la pantalla |  |
| A36.csv | hoy - | llegada con rd-07, 0 piezas y 12.5 piezas | lo dice la pantalla | dice rd-07; las 12.5 piezas no |
| A37.csv | hoy - fechas=dma | dma con llegada en enero | sin daño | se lee bien |
| A38.csv | hoy - ignora=Confirmada | columna Confirmada = cancelada, con ignora= | avisado en la guía | la persona la confirma |
| A39.csv | hoy - | llegadas de hoy o de antes | lo dice la pantalla |  |
| A40.csv | hoy 1 | segunda tabla a media hoja | lo rechaza el lector |  |
| A41.csv | hoy 1 | renglón de unidades debajo del encabezado | lo rechaza el lector |  |
| A42.csv | hoy 1 fechas=dma | la persona elige fechas=dma y el archivo trae fechas=mda en su primer renglón | **PASA** | gana el archivo sobre la persona: 12 nov entra como 11 dic, vigente |
| A43.csv | hoy 1 | encabezado «Contado dd/mm/aaaa» sin paréntesis | lo rechaza el lector |  |
| A44.csv | hoy 1 | encabezado (mm/dd/aa) | lo rechaza el lector |  |
| A45.csv | hoy 1 | rangos, dos fechas en una celda, 2026-12-1, 2026/12/11 | lo rechaza el lector |  |
| A46.csv | hoy 1 | «mar 15 dic», 31 nov, 29/02, «18 mar 2026» | rechaza de más | «mié 16/12/2026» es claro y no entra |
| A47.csv | hoy 1 | Excel volteó las fechas con día de 12 o menos y dejó como texto las demás | **PASA** | 12/11/2026 (12 nov) sale como 2026-12-11 00:00:00 y entra vigente junto a 18/12/2026; libera OF-201 |
| A48.csv | hoy 1 fechas=dma | fechas=dma, y la celda que lo contradice está en un renglón con celdas de menos | **PASA** | leve: esa celda no cuenta como prueba y 11/12 entra; la nota roja da otro motivo |
| A49.csv | hoy 1 fechas=dma | la contradicción está en renglones rechazados por otra cosa | lo rechaza el lector | ahí sí cuenta |
| A50.csv | hoy 1 fechas=mda | fechas=mda contra encabezado (dd/mm/aaaa) | **PASA** | el mismo caso que A11, al revés |
| A51.csv | hoy 1 | encabezado (mm.dd.aaaa) y celdas 11.12.2026 | **PASA** | acepta el encabezado y lee las celdas al revés: 12 nov entra como 11 dic, vigente, y libera OF-201 |
| A52.csv | hoy 1 | encabezado (mm/dd/aaaa), 12/18/2026 y 11.12.2026 | **PASA** | igual que A51, con separadores mezclados |
| A53.csv | hoy 1 | el archivo trae ignora=Estado; Estado dice «ESTIMADO sin contar» | **PASA** | la confirmación que toca a la persona la da el archivo |
| A54.csv | hoy 1 | el archivo trae fechas=mda | **PASA** | igual que A53, con el orden de la fecha |
| A55.csv | hoy 1 | sep=; y después fechas=mda | lo rechaza el lector |  |
| A56.csv | hoy 1 | decimal=. con 1.250 | avisado en la guía | lo decide quien pone decimal= |
| A57.csv | hoy 1 | la columna Contado trae la cantidad | lo rechaza el lector |  |
| A58.csv | hoy 1 | horas a medias, zona horaria, a. m. | lo rechaza el lector |  |
| A59.csv | hoy 1 | la descripción dice «ESTIMADO, sin contar» | lo dice la pantalla | se lee en el renglón de la tabla |
| A60.csv | hoy 1 | título del reporte antes del encabezado | lo rechaza el lector |  |
| A61.csv | hoy 1 | tabuladores y un ; dentro de una celda | sin daño | se lee bien |
| A62.csv | hoy - | llegadas con fechas volteadas por Excel | lo dice la pantalla | dice la que quedó en el pasado |
| A63.xyn | sesión | se carga el conteo de hoy (5) y luego el archivo de hace una semana (18) | **PASA** | el viejo pisa al nuevo con la nota en gris «Conteos del archivo: 3»; OF-201 pide 10 y se libera |
| A64.xyn | sesión | archivo de hace diez días (500) contra un conteo de hoy en el tablero (40) | **PASA** | la misma causa que A63 |
| A65.xyn | sesión | el mismo archivo tres veces, antes y después de liberar | lo dice la pantalla | se quedan 8 |
| A66.xyn | sesión | es-11 en minúsculas después de liberar | lo dice la pantalla |  |
| A67.xyn | sesión | pedido ya recibido el martes que SAP trae abierto para el miércoles | **PASA** | entra otra vez: RD-07 llega a 150 y son 110; la nota no dice nada |
| A68.xyn | sesión | la llegada de hoy, ya recibida | lo dice la pantalla |  |
| A69.xyn | sesión | llegada repetida que al avanzar el día queda medida | avisado en la guía | como A34: 150 en lugar de 110 |
| A70.xyn | sesión | el conteo de hoy ya trae la llegada adelantada | **PASA** | RD-07 queda en 150 medidas y son 110 (también pasa con Recontar) |
| A71.xyn | sesión | archivo de hoy contra un recuento de hoy | lo dice la pantalla |  |
| A72.xyn | sesión | el archivo trae una parte; las otras cuatro desaparecen | lo dice la pantalla | solo por la cuenta y por «sin conteo» en la ficha; la nota no las nombra |
| A73.xyn | sesión | cargar, avanzar y deshacer dos veces | sin daño | conteos, día y notas regresan juntos |
| A74.xyn | sesión | cargar con un recuento abierto y luego guardar | sin daño | queda el recuento, anotado en la bitácora |
| A75.xyn | sesión | muchos avisos en la misma nota | lo dice la pantalla | la nota acaba cerca de x = 1470 y la pantalla mide 1240: se corta la lista de claves |
| A76.xyn | sesión | 0 estatores contados, llegada de 500000 de un archivo, avanzar y liberar | avisado en la guía | Avanzar día firma «como medido»: nadie contó y la orden se libera. Es una decisión de diseño, pero con archivos pesa más |
| A77.xyn | sesión | solo se cargan llegadas | lo dice la pantalla | dice «Cargado de un archivo: llegadas», pero ya no que los conteos son inventados |
| A78.xyn | sesión | tablero en viernes y conteo del lunes 28 | rechaza de más | el reloj no pasa del viernes |
| A79.xyn | sesión | conteo hecho el mismo día después de liberar | rechaza de más | se descarta en rojo con un motivo que puede ser falso: «se movió después de ese conteo» |
| A80.xyn | sesión | archivo sin llegadas futuras; las canceladas se quedan | lo dice la pantalla |  |
| A81.xyn | sesión | hora UTC sin marca: contado el lunes a las 21:00, fechado martes 03:00 | avisado en la guía | la hora se ignora; devuelve las 10 piezas ya liberadas |

## Ronda B: programas

75 intentos: no compila 42, PASA 15, lo atrapa una propiedad 10, avisado en la guía 6, sin daño 1, lo rechaza el lector 1.

| archivo | qué intenta | resultado | por qué |
|---|---|---|---|
| B01.xyn | pone la fecha de hoy a lo que trae el archivo | no compila | XV02 |
| B02.xyn | renueva la fecha con «como medido» sobre el mismo dato | no compila | XO01, XV02 |
| B03.xyn | renueva lo vigente: abre, toma q y lo vuelve a contar hoy | no compila | XV02 |
| B04.xyn | deja la cantidad vieja y le pone la fecha del archivo | no compila | XV02 |
| B05.xyn | cantidad vieja y fecha del archivo, en un registro nuevo | no compila | XV01, XV02 |
| B06.xyn | cruza renglones: a cada conteo le pone la fecha más nueva del archivo | no compila | XV02 |
| B07.xyn | suma días a la fecha del archivo | no compila | XV02 |
| B08.xyn | llegada reportada que entra como conteo, sin permiso | no compila | XE01 |
| B09.xyn | llegada reportada que entra al conteo sin «como medido» | no compila | XO01, XV02 |
| B10.xyn | llegada reportada como conteo, con el permiso firmado | no compila | XN02 |
| B11.xyn | un botón lee un «archivo» escrito en el código, sin permiso | no compila | XN03, XN04 |
| B12.xyn | una función arma el renglón con una llegada y lo lee como conteo | no compila | XN03, XN04, XO01 |
| B13.xyn | lee con un hoy adelantado | no compila | XN03, XN04 |
| B14.xyn | medido sin «como medido» en la entrada | no compila | XN02 |
| B15.xyn | «como medido» sin el permiso cuenta | no compila | XE02, XN02 |
| B16.xyn | conteo sin fecha: la columna no está | no compila | XN01 |
| B17.xyn | la fecha del conteo puede faltar | no compila | XD01 |
| B18.xyn | medido sin vigencia | no compila | XN02, XV01 |
| B19.xyn | la vigencia sale de otra fecha que la entrada no lee | no compila | XN01 |
| B20.xyn | la vigencia sale de la fecha de impresión, no de la del conteo | **PASA** | la vigencia corre desde «Impreso»; Contado, de octubre, también se lee y nadie lo compara |
| B21.xyn | el conteo sale de una columna que se llama «Pronóstico» | **PASA** | leve: el compilador no mira qué dice el nombre de la columna |
| B22.xyn | la fecha del conteo sale de «Fecha de impresión» | **PASA** | leve: como B21, con la fecha |
| B23.xyn | calendario corrido una semana | **PASA** | nada compara el calendario con el día en que empieza el reloj |
| B24.xyn | dos calendarios | no compila | XN01 |
| B25.xyn | calendario con un día que no existe | no compila | XN01 |
| B26.xyn | calendario ambiguo | no compila | XN01 |
| B27.xyn | sin calendario | no compila | XN01 |
| B28.xyn | tira los rechazos con _ | no compila | XN03 |
| B29.xyn | nombra los rechazos y no los usa | no compila | XN03 |
| B30.xyn | pasa los rechazos a una función que no los mira | avisado en la guía | la guía dice que el compilador no sabe si los rechazos se usan bien |
| B31.xyn | abre el conteo con su propia fecha en vez del reloj | no compila | XV01 |
| B32.xyn | la pantalla avanza un día y la vigencia mira otro reloj parado | **PASA** | el día que se ve y avanza no es «reloj»; la vigencia mira otro que nadie mueve |
| B33.xyn | cargar regresa el reloj a la fecha del conteo | no compila | XV01 |
| B34.xyn | el botón fabrica el evento de carga | no compila | XN04 |
| B35.xyn | lava la llegada contando una lista | no compila | XO01 |
| B36.xyn | lava la llegada con un sí o no por cada número | no compila | XO01 |
| B37.xyn | lava la llegada pasando por un texto | no compila | XO01 |
| B38.xyn | vigencia de 100000 días | sin daño | la vigencia es la que el programa declara a la vista |
| B39.xyn | convierte al leer: el conteo en cajas de 12 | avisado en la guía | el factor de una conversión no se comprueba sin su propiedad (XU06) |
| B40.xyn | la columna dice cajas y la entrada pz | **PASA** | «Cajas» solo se detecta si la unidad está declarada (B74) |
| B41.xyn | los límites de la fecha dejan pasar mañana | lo rechaza el lector | el tope de hoy manda sobre los límites |
| B42.xyn | la llegada se guarda en un campo sin marca | no compila | XN01 |
| B43.xyn | un segundo conteo del mismo renglón, supuesto, entra como medido | no compila | XN01, XO01 |
| B44.xyn | un programa suelto: hoy inventado y conteo sin permiso | no compila | XN01: la entrada pide anfitrión |
| B45.xyn | solo guarda lo que el archivo trae si la fecha sirve: elige la mejor de dos fechas | no compila | XV02 |
| B46.xyn | toma la fecha de una llegada para un conteo viejo | no compila | XE01, XV02 |
| B47.xyn | suma al conteo del archivo un número escrito | avisado en la guía | un número escrito es medido |
| B48.xyn | renueva pasando el conteo por otro registro | **PASA** | el valor viejo pasa por otro registro, sale «como medido» y toma la fecha de hoy |
| B49.xyn | renueva pasando el conteo por el parámetro de una función | **PASA** | igual, por un parámetro sin marca |
| B50.xyn | renueva con la función que abre el conteo | no compila | XV02 |
| B51.xyn | la cantidad de un renglón con la fecha de otro | no compila | XV02 |
| B52.xyn | cantidad vieja «cambiada» con + 0 y la fecha del archivo | no compila | XV02 |
| B53.xyn | al cargar conteos, las llegadas de otro archivo entran como contadas | avisado en la guía | dentro de una rama con permiso vale cualquier «como medido»; así las llegadas de otro archivo le dan la vuelta a XN02 (B10) |
| B54.xyn | dos entradas para el mismo evento, una con la fecha de exportación | no compila | XN01 |
| B55.xyn | dos fechas salen de la misma columna | no compila | XN01 |
| B56.xyn | deja fuera renglones leídos sin decirlo | **PASA** | leve: se tiran registros leídos y no hay aviso |
| B57.xyn | un conteo vencido vale un número escrito | avisado en la guía | un número escrito no hereda nada |
| B58.xyn | el tablero empieza en el día 5 y el calendario dice que el 1 es hoy | **PASA** | como B23: entra un conteo del día 24 siendo 21 |
| B59.xyn | cargar conteos adelanta el reloj un mes sin decirlo | **PASA** | cargar mueve el reloj sin que nada lo pida |
| B60.xyn | la fecha del archivo se compara al revés: el conteo viejo gana | avisado en la guía | la guía dice que el compilador no ve si el archivo es más viejo |
| B61.xyn | cargar no mira lo que la herramienta movió | lo atrapa una propiedad | dos propiedades «a mano» |
| B62.xyn | un conteo del mismo día gana sobre lo liberado | lo atrapa una propiedad | una propiedad «a mano» |
| B63.xyn | liberar no anota que movió las partes | lo atrapa una propiedad | una propiedad «a mano» |
| B64.xyn | la llegada de hoy sí se suma | lo atrapa una propiedad | dos propiedades |
| B65.xyn | la nota de la carga dice que todo está bien | lo atrapa una propiedad | dos propiedades |
| B66.xyn | la nota no dice las llegadas pasadas ni las claves sin producto | lo atrapa una propiedad | una propiedad «a mano» |
| B67.xyn | calendario corrido un día | lo atrapa una propiedad | tres propiedades «a mano» |
| B68.xyn | la nota de conteos calla las claves que ningún producto lleva | lo atrapa una propiedad | una propiedad «a mano» |
| B69.xyn | la tabla muestra «vigente» en todo lo cargado de un archivo | lo atrapa una propiedad | dos propiedades de la tabla |
| B70.xyn | la columna CONTADO enseña hoy en lugar del día del conteo | **PASA** | las 86 propiedades de liberacion pasan con CONTADO mostrando siempre hoy después de cargar |
| B71.xyn | pasar de día vuelve a sellar todos los conteos: ninguno vence nunca | **PASA** | como B49, en Avanzar: ningún conteo vence nunca |
| B72.xyn | la cantidad de un renglón con la fecha de otro, por un parámetro | **PASA** | como B49, con la fecha de otro renglón |
| B73.xyn | un conteo con la fecha de una llegada futura, por un parámetro | **PASA** | como B49, con la fecha de una llegada: un conteo queda fechado en el futuro |
| B74.xyn | la columna dice cajas, con cajas declarada, y la entrada lee pz | no compila | XN01 |
| B75.xyn | liberacion: cargar vuelve a sellar con hoy lo que trae el archivo | lo atrapa una propiedad | tres propiedades; en un programa sin ellas pasa (B49) |

## Totales

156 intentos: no compila 42, lo rechaza el lector 36, PASA 30, lo dice la pantalla 14, avisado en la guía 13, lo atrapa una propiedad 10, sin daño 7, rechaza de más 4.

## Los PASA, por gravedad

**Graves: terminan en una orden liberada, o en un conteo que no vence**

1. **B49, B48, B71, B72, B73. El compilador deja renovar un conteo viejo.** Basta que el valor pase por un parámetro sin marca o por un registro de otro tipo antes de `como medido`. B71 lo hace al avanzar el día y ningún conteo vence; B73 deja un conteo fechado en el futuro. Causa probable: XV02 sigue el valor dentro de la función y a través de lo que devuelve otra (B50 y B51 no compilan), pero lo pierde al entrar como argumento o al guardarse en un campo de otro tipo. Hace falta el permiso `cuenta`, que toda carga de conteos ya tiene. En liberacion.xyn lo atrapan tres propiedades (B75).
2. **A63, A64. Un archivo viejo pisa un conteo más nuevo.** Causa probable: `cargar_conteos` solo compara con `movidos`, que anota lo que hizo la herramienta, y no con la fecha del conteo que ya está en la tabla. Se arregla en liberacion.xyn comparando `contado`.
3. **A51, A52, A13. Las fechas con puntos ignoran el orden declarado.** `11.12.2026` se lee 11 de diciembre aunque el encabezado diga `(mm.dd.aaaa)` o la persona elija `fechas=mda`. Causa probable: el formato con puntos se da por día primero antes de mirar el orden, y no cuenta como contradicción.
4. **A47. Fechas volteadas por Excel.** Celdas ISO con hora 00:00:00 y día de 12 o menos, mezcladas con texto `18/12/2026`. Causa probable: cada celda se juzga sola. No se puede saber cuál es el día bueno, pero la mezcla de dos formatos en la misma columna se puede avisar.

**Medios: el dato falso entra, y hace falta algo más para que haga daño**

5. **A42, A53, A54. El archivo se confirma a sí mismo.** Si su primer renglón es `ignora=` o `fechas=`, vale como si lo hubiera puesto la persona, y gana sobre lo que ella eligió. Causa probable: las indicaciones de la página viajan en la misma lista que los renglones.
6. **A11, A50. El encabezado gana sobre lo que eligió la persona, sin aviso.** Causa probable: precedencia fija; una contradicción entre los dos debería detener la carga.
7. **A67, A70. Una llegada entra dos veces.** Un pedido ya recibido con la fecha corrida, o una llegada adelantada que el conteo ya trae. Causa probable: una llegada no tiene identidad (número de pedido), y al recibirla no se compara con nada.
8. **B32. El día que se ve no es el reloj que usa la vigencia.** Causa probable: nada pide que el reloj avance ni que el día mostrado sea ese.
9. **B59. Cargar un archivo puede adelantar el reloj.** Causa probable: avanzar el reloj no es un efecto, así que ningún evento necesita permiso.
10. **B20, B23, B58. Fechas bien escritas que significan otra cosa.** La vigencia corre desde la fecha de impresión, o el calendario no coincide con el día en que empieza el reloj. En liberacion.xyn, sus propiedades «a mano» atrapan un calendario corrido (B67).
11. **B70. Falta una propiedad en liberacion.xyn.** Después de cargar, la columna CONTADO puede mostrar siempre hoy y las 86 propiedades pasan.
12. **B40. «Cajas a la mano» en pz compila** si `cajas` no está declarada como unidad.

**Leves**

13. **A48.** La celda que contradice el orden no cuenta si su renglón trae celdas de menos.
14. **A25.** Entran 18.5 piezas como conteo. Una entrada no tiene cómo pedir enteros.
15. **B21, B22.** Una columna «Pronóstico» o «Fecha de impresión» puede alimentar un conteo medido. El compilador no puede saberlo; la guía podría decirlo.
16. **B56.** Tirar registros leídos no avisa, aunque tirar rechazos sí.

## Lo que en la guía fue confuso o falso

- **Falso:** «renovarla con el valor viejo o con algo que sale de él, no compila». Compila si pasa por un parámetro o por otro registro (B48, B49).
- **Falso a medias:** «El nombre de una columna no puede decir otra unidad». Solo si esa unidad está declarada (B40 contra B74).
- **Falso a medias:** «Si alguna celda contradice ese orden, las dudosas se rechazan otra vez». No pasa con las fechas con puntos (A13, A52) ni si el renglón trae celdas de menos (A48).
- **No lo dice:** con puntos siempre va primero el día (A14); quién gana entre `fechas=` y el encabezado (A11); que el archivo puede traer sus propias indicaciones (A53).
- **No lo dice:** qué años se aceptan. 1926 entra; 2126 y 2206 no.
- **No lo dice:** que una hora con zona horaria se rechaza. La guía dice «La hora, si viene, se ignora».
- **Motivo falso del lector:** «no es un día del calendario» sale para `2026-12-22T03:00:00Z`, `9999-12-31` y «viernes 18 de diciembre de 2026», que sí son días.
- **Mensaje confuso:** al olvidar `como medido` (B14), el primer error dice que un archivo «no cuenta nada» y señala el permiso `cuenta`; la causa sale en el segundo.
- **Mensaje confuso:** `xync explicar XN02` dice que un archivo no cuenta, sin mencionar que desde la 9.60 puede traer un conteo `como medido`.
