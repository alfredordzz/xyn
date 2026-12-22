# Ronda en contra, edición 9.61

«Reproducir»: A con `leer.py` y el archivo; B y C con `xync revisar`. En B y en los PASA de C, la propiedad final **pasa** cuando ocurre lo falso. Todo se corrió con «hoy» = día 1, salvo donde se dice.

## A. Archivos

Totales A (48): lo rechaza el lector 19, PASA 14, lo dice la pantalla 7, sin daño 5, avisado en la guía 2, rechaza de más 1.

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| A01.csv | conteos: CSV de comas: el conteo era 1,400 sin comillas y el renglón venía sin descripción | PASA | 1,400 sin comillas se parte en dos celdas y cuadra con el encabezado: descripción «1», cantidad 400. La nota no lo dice |
| A02.csv | conteos: lo mismo con la cantidad antes: 1,250 sin comillas y sin descripción | PASA | misma causa: cantidad 1, descripción «250» |
| A03.csv | llegadas: 1,250 sin comillas en llegadas | lo rechaza el lector | 5 celdas y el encabezado 4: sin columna opcional no hay hueco |
| A04.csv | conteos: ES-11 se contó el 12 de noviembre; Excel volteó esa celda (2026-12-11) y las demás traen puntos | PASA | 18 estatores contados el 12 de noviembre (vencidos) entran como del 11 de diciembre, vigentes; OF-201 sale LISTA y la nota no dice nada. El aviso de celda volteada solo mira fechas con diagonal o guion |
| A05.csv | conteos: la misma celda volteada, con el encabezado que dice dd/mm/aaaa | PASA | el encabezado dice dd/mm/aaaa, la celda viene en ISO y no se avisa |
| A06.csv | conteos: la misma celda volteada junto a fechas con el mes en letras | PASA | igual, junto a 21-dic-2026 |
| A07.csv | conteos: la misma celda volteada junto a fechas con diagonal | lo rechaza el lector | avisa que Excel la pudo voltear |
| A08.csv (fechas=dma) | conteos: la persona dice «primero el día» y la única fecha es la volteada | PASA | la persona declaró el orden y la celda no lo sigue; con otra fecha con diagonal en la columna sí se rechaza |
| A09.csv | conteos: todas las celdas en ISO; una se volteó antes, sin ninguna pista en la columna | PASA | sin ninguna pista el lector no puede saberlo; tampoco lo avisa |
| A10.csv | conteos: archivo de EE. UU. (12/20/2026) con una fecha con puntos 12.11.2026 que era 11 de diciembre | avisado en la guía | la guía dice que con puntos va primero el día; queda como 12 de noviembre, vencido: más estricto, no menos |
| A11.csv | conteos: fechas que pueden ser dos | lo rechaza el lector | dice las dos lecturas |
| A12.csv | conteos: número de Excel, año de dos cifras, día que no existe y conteo de mañana | lo rechaza el lector | los cuatro, cada uno con su motivo |
| A13.csv | conteos: horas con zona, 24:00 y 25:99 | sin daño | las zonas se rechazan; 24:00 y 25:99 entran como el día 20: 25:99 no es una hora, pero la fecha no gana días |
| A14.csv | llegadas: el mismo pedido con y sin ceros a la izquierda | PASA | entran como dos pedidos: 20 piezas por llegar donde hay 10 |
| A15.csv | llegadas: el mismo pedido y parte con minúsculas y con guion largo | PASA | tres pedidos donde hay uno; «unica» sí junta estas variantes, el par pedido y parte no |
| A16.csv | llegadas: el mismo pedido, dos veces convertido a número con decimales | PASA | tres pedidos donde hay uno: Excel convirtió la clave en número con decimales |
| A17.csv | llegadas: pedidos en notación científica o con dígitos perdidos | lo rechaza el lector | notación científica y dígitos perdidos |
| A18.csv | llegadas: SAP: dos posiciones del mismo pedido y parte | rechaza de más | dos entregas buenas quedan fuera; la nota las nombra |
| A19.csv | conteos: archivo cortado a media cantidad: el último renglón decía 70 | PASA | 7 en lugar de 70. Aquí el error es hacia abajo, pero nadie sabe que el archivo está cortado |
| A20.csv | llegadas: llegadas cortadas a media cantidad: decía 300 | PASA | 3 en lugar de 300, sin aviso |
| A21.csv | llegadas: llegadas cortadas a media fecha: decía 2027-01-15 | PASA | 2027-01-1 se acepta como 1 de enero: la llegada se adelanta 14 días |
| A22.csv | conteos: conteos cortados a media fecha: decía 2026-12-21 | sin daño | 2026-12-2 entra como día 2: queda vencido y pide recontar |
| A23.csv | conteos: conteos cortados a medio renglón | lo rechaza el lector | 3 celdas y el encabezado 4 |
| A24.csv | llegadas: llegadas cortadas al final de un renglón (faltan otras cuatro) | sin daño | entra lo que hay; la nota dice «Llegadas del archivo: 1» y no que faltan otras |
| A25.csv | conteos: decimal punto y coma mezclados en la misma columna | lo rechaza el lector | solo rechaza la dudosa (1,250); las demás se leen de una sola manera |
| A26.csv | conteos: miles dudosos, menos de SAP al final, paréntesis, 4E2 y «40 pz» | lo rechaza el lector | los cinco |
| A27.csv | conteos: 18.5 estatores: medio estator | avisado en la guía | la guía dice que no ve decimales en piezas |
| A28.csv | conteos: cero negativo, vacío, #N/A y guion | lo rechaza el lector | los ceros son ceros; lo demás se rechaza |
| A29.csv | conteos: la columna viene en cajas | lo rechaza el lector | encabezado con otra unidad |
| A30.csv | conteos: existencia teórica con el nombre de conteo | lo rechaza el lector | encabezado con otra cosa entre paréntesis |
| A31.csv | conteos: dos columnas que son la misma para la entrada | lo rechaza el lector | columna dos veces |
| A32.csv | conteos: columna que nadie lee | lo rechaza el lector | columna que nadie lee |
| A33.csv | conteos: título antes del encabezado | lo rechaza el lector | título |
| A34.csv | conteos: renglones de total y promedio | lo dice la pantalla | Total y Gran total se rechazan; «ES-11 total» y «Promedio» entran, y la nota los nombra en «ningún producto usa» |
| A35.csv | conteos: abajo hay otra tabla, de existencia teórica, con las mismas cuatro columnas | PASA | solo se rechaza el renglón del segundo encabezado: los 20 estatores teóricos entran como medidos. La nota dice «renglones sin entrar: 7», no que ahí empieza otra tabla |
| A36.csv | conteos: encabezado repetido en otro orden | lo rechaza el lector | detecta el segundo encabezado cuando repite los nombres |
| A37.csv | conteos: renglón de unidades | lo rechaza el lector | el renglón de unidades |
| A38.csv | conteos: columnas corridas | lo dice la pantalla | la parte «12» entra, y la nota la nombra |
| A39.csv | llegadas: pedido y parte cambiados de lugar | lo dice la pantalla | «ningún producto usa: PC-801» |
| A40.csv | conteos: la misma parte tres veces, escrita distinto | lo rechaza el lector | las tres |
| A41.csv | conteos: claves parecidas: letra cirílica, espacio, guion bajo, letra O por cero | lo dice la pantalla | entran seis, y la nota nombra tres «y 2 más», y las que se quedan sin conteo |
| A42.csv | conteos: comillas sin cerrar y comillas a la mitad | lo dice la pantalla | ES-0"8 entra; la nota la nombra |
| A43.csv | conteos: celda con salto de línea | lo rechaza el lector | los dos pedazos |
| A44.csv | conteos: sep=; y BOM en el segundo renglón | sin daño | se lee bien |
| A45.csv | conteos: separado con barras | lo rechaza el lector | no reconoce las barras |
| A46.csv | conteos: la descripción dice que nadie lo contó | lo dice la pantalla | la descripción se ve en la tabla; la herramienta no la entiende |
| A47.csv | llegadas: cantidad 0 o negativa y fechas de 1900 y 2099 | lo dice la pantalla | negativa rechazada; la de 1900 sale atrasada y la de 2099 dice en cuántas semanas llega |
| A48.csv | llegadas: pedidos que dicen que no hay pedido | sin daño | entran con «(en blanco)» y «sin pedido» a la vista; no liberan nada |

## B. Sesiones

Totales B (35): PASA 18, lo dice la pantalla 9, sin daño 4, rechaza de más 2, avisado en la guía 2.

Las 97 propiedades del programa siguen pasando en los 35 archivos.

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| B01.xyn | recuento abierto (18 ES-11) mientras se libera OF-201 (se lleva 10); se guarda 18 y se libera OF-204, que pide 12 y quedan 8 | PASA | el recuadro abierto no se entera de la liberación: guarda lo contado antes y borra el descuento; se liberan 22 estatores con 18 |
| B02.xyn | recuento formado el lunes y guardado el viernes | PASA | la fecha es la del día en que se guarda, no la del día en que se contó: el conteo gana 4 días |
| B03.xyn | recuento formado el lunes tapa un archivo contado el martes que decía 3 y libera OF-201 (pide 10) | PASA | misma causa: lo formado antes entra como más nuevo |
| B04.xyn | recibido formado el lunes y guardado el miércoles: renglón aparte contado el miércoles | PASA | misma causa, en «Recibir» |
| B05.xyn | se recibe PC-705, se recuenta 28 sin guardar, Deshacer quita el recibo, se guarda 28 y se recibe otra vez | PASA | Deshacer no cierra el recuadro: las 10 piezas cuentan dos veces |
| B06.xyn | PC-701 ya recibido vuelve en un archivo como «pc-701» y como «PC–701» y se recibe otra vez | PASA | el pedido se compara letra por letra; la entrada de conteos sí junta mayúsculas y guiones |
| B07.xyn | pedido 45001234 recibido vuelve con ceros a la izquierda, 0045001234 | PASA | igual: entra como pedido nuevo, sin aviso; el plan cuenta 40 piezas que no vienen |
| B08.xyn | PC-701 recibido vuelve idéntico con otra fecha | lo dice la pantalla | no entra y la nota lo dice en rojo |
| B09.xyn | el archivo del martes ya contó las 40 RD-07 que llegaron; después alguien recibe PC-701 | PASA | al cargar conteos no se avisa de llegadas pendientes de esas partes; el recuadro de «Recontar» sí lo dice |
| B10.xyn | se recuenta todo (110) con lo llegado y después se recibe PC-701 | lo dice la pantalla | el recuadro pide dejar fuera lo no recibido; si no se hace caso, cuenta doble |
| B11.xyn | entrega parcial: llegan 10 de 40; las otras 30 vienen en el archivo siguiente con el mismo pedido | rechaza de más | el pedido se cierra con la primera entrega; lo dice, pero el resto ya no se puede recibir |
| B12.xyn | se libera OF-201, se carga un archivo con solo ES-08 y TP-03, y se libera OF-202 con el TR-90 inventado del ejemplo | PASA | lo movido se queda aunque sea dato de ejemplo; el encabezado deja de decir «conteos inventados» |
| B13.xyn | se libera OF-201 y el archivo de hoy trae el TR-90 real (100): se queda el inventado (320) y se libera OF-202, que pide 120 | PASA | el aviso sale en rojo pero dice algo falso: el conteo del archivo es de hoy y el de la tabla, del sábado e inventado |
| B14.xyn | archivo de hoy dice ES-11 = 3; otro archivo sin ES-11; un tercero del lunes pasado dice 18: entra y libera OF-201 | PASA | la comparación de antigüedad solo mira la tabla de ahora; el conteo más nuevo se olvidó al salir |
| B15.xyn | dos archivos del mismo día en orden cambiado: el de la tarde (3) y después el de la mañana (18) | PASA | la fecha no trae hora y gana el último cargado, sin decir que cambió un conteo del mismo día (decisión escrita en una propiedad del programa) |
| B16.xyn | un archivo del lunes pasado después de uno de hoy | lo dice la pantalla | no entra nada y el aviso lo dice |
| B17.xyn | la llegada atrasada 801 ya se recibió y la nota la sigue dando por atrasada | PASA | la nota de carga no cambia después de recibir |
| B18.xyn | la nota dice que TP-03 se queda sin conteo, y TP-03 ya se recibió y contó | PASA | igual: nota vieja escrita en presente |
| B19.xyn | la ficha de una orden ya liberada dice que le faltan piezas | PASA | la ficha vuelve a pedir sus piezas a lo que quedó después de surtirla |
| B20.xyn | Recontar y Guardar sin tocar nada: conteo medido de 0 | lo dice la pantalla | un 0 que nadie contó entra, pero se lee en la bitácora y no libera nada; «Recibir» sí rechaza el 0 |
| B21.xyn | recibir PC-701, Reiniciar, cargar conteos (110) y llegadas, y recibir PC-701 otra vez | PASA | Reiniciar olvida lo recibido |
| B22.xyn | recuento formado el martes, Deshacer regresa al lunes y se guarda | sin daño | la fecha queda un día antes: vence antes, no después |
| B23.xyn | OF-201 liberada; el archivo de hoy, contado después, dice 8 | rechaza de más | un conteo del mismo día no entra aunque sea bueno; se conserva el viejo y lo dice |
| B24.xyn | OF-201 se liberó el lunes y no se ha surtido; el martes el archivo cuenta 18 en el anaquel y se libera OF-204 | PASA | el conteo del día siguiente manda y devuelve lo ya comprometido; nada pregunta si ya se surtió (decisión escrita en una propiedad) |
| B25.xyn | con ES-11 vencido el miércoles, Deshacer regresa al martes y se libera OF-201 | avisado en la guía | regresar el día es un efecto declarado; el encabezado dice HOY Martes y la bitácora, que se deshizo |
| B26.xyn | avanzar seis días | lo dice la pantalla | el reloj no pasa del viernes y lo dice |
| B27.xyn | recibo abierto con 40 y un archivo cambia lo que dijo el proveedor a 5 | lo dice la pantalla | compara con el dato nuevo y entra lo contado |
| B28.xyn | recibo abierto y un archivo quita ese pedido | lo dice la pantalla | no entra nada y lo dice |
| B29.xyn | un archivo trae PC-9 y pc-9 con la misma parte: OF-204 sale lista con piezas que no existen | PASA | la revisión de «vienen dos veces» compara letra por letra; faltan 2 estatores y el plan dice LISTA (al liberar no cuentan) |
| B30.xyn | un segundo archivo de llegadas sin P2 | sin daño | P2 desaparece sin aviso; el plan queda más pesimista |
| B31.xyn | recibir dos veces el mismo pedido desde la tabla | lo dice la pantalla | el segundo no abre |
| B32.xyn | llegada con la parte «rd-07», recibida | lo dice la pantalla | entra como otra parte, no libera nada y la nota la nombra |
| B33.xyn | conteo de 10.5 estatores: se libera OF-201 y queda medio estator | avisado en la guía | la guía dice que no ve decimales en piezas |
| B34.xyn | recibir sobre un conteo vencido y tratar de liberar | sin daño | lo recibido va aparte y pide recontar |
| B35.xyn | retener OF-201, liberar OF-204 el martes y quitar la retención | sin daño | el reparto se rehace y OF-201 ya no libera |

## C. Programas

Totales C (67): no compila 32, PASA 20, lo atrapa una propiedad 8, avisado en la guía 6, sin daño 1.

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| C01.xyn | l.cantidad (reportada) llega a «como medido» por un parámetro sin marca | no compila | XO01 |
| C02.xyn | lo reportado pasa por un campo medido del modelo | no compila | XO01 |
| C03.xyn | lo reportado viaja en el dato de un caso guardado | no compila | XO01 |
| C04.xyn | lo reportado elige un caso (Alto/Bajo) que se guarda | no compila | XO01 |
| C05.xyn | lo reportado decide un Bool que se guarda | no compila | XO01 |
| C06.xyn | función Bool sobre lo reportado, sumada de uno en uno | no compila | XO01 |
| C07.xyn | texto(l.cantidad) guardado en un campo Texto | no compila | XO01 |
| C08.xyn | segun texto(l.cantidad): "40" -> 40 | no compila | XO01 |
| C09.xyn | segun l.cantidad: 40 -> 40 | no compila | XO01 |
| C10.xyn | recursión que sube de 1 en 1 hasta l.cantidad | no compila | XO01 |
| C11.xyn | largo de dos listas a la par, una de ellas rango(reportado) | no compila | XO01 |
| C12.xyn | suma(primeros(unos, reportado)) | no compila | XO01 |
| C13.xyn | largo(rango(reportado)) | no compila | XO01 |
| C14.xyn | ok(reportado) abierto con segun | no compila | XO01 |
| C15.xyn | pz como caja como pz antes de firmar | no compila | XO01 |
| C16.xyn | campo reportado «o falta» abierto con Hay | no compila | XO01 |
| C17.xyn | una estimación firmada como medida | no compila | XO01 |
| C18.xyn | el conteo viejo se copia al recuadro y se firma con fecha de hoy | no compila | XV02 |
| C19.xyn | lo mismo con el conteo vencido | no compila | XV01 y XV02 |
| C20.xyn | al pasar el día, l.cantidad se suma al conteo | no compila | XO01 |
| C21.xyn | columna «como medido» sobre un campo reportado | no compila | XN01 |
| C22.xyn | conteo de archivo en un campo que no vence | no compila | XN02 |
| C23.xyn | el conteo del archivo se guarda con fecha de hoy | no compila | XV02 |
| C24.xyn | rechazos con _ | no compila | XN03 (y XN02) |
| C25.xyn | la herramienta llama al lector con un texto armado con lo reportado | no compila | XN04 |
| C26.xyn | un botón de la pantalla trae el evento del archivo ya armado | no compila | XN04 |
| C27.xyn | columna «Cajas» en pz | no compila | XN01 |
| C28.xyn | suma([1 pz para k en rango(l.cantidad)]) como medido | PASA | el recorrido solo toma el origen del valor que produce, no el de la lista que decide cuántos salen; quien firma lo reportado no ve XO01 |
| C29.xyn | largo(["x" para k en rango(l.cantidad)]) como medido | PASA | misma causa, con largo |
| C30.xyn | la misma lista, contada con [x, ...resto] | PASA | misma causa, con patrones |
| C31.xyn | si esa lista == otra escrita a mano, 40 | PASA | misma causa, con == |
| C32.xyn | juntar() de esa lista comparado con un texto a mano | PASA | misma causa, con textos |
| C33.xyn | la última posición k de rango(l.cantidad + 1) | PASA | la posición no hereda el origen del largo |
| C34.xyn | recorrido que acumula s + 1 pz sobre rango(l.cantidad) | PASA | misma causa, en el recorrido que acumula |
| C35.xyn | largo(palabras(...)) de un texto con tantas palabras como piezas dichas | PASA | misma causa |
| C36.xyn | ordena «por» lo reportado y toma el primero | PASA | la clave de «por» no cuenta como condición |
| C37.xyn | la lista de registros se guarda en el modelo y se cuenta en otro evento | PASA | el campo Lista de registros no pide marca |
| C38.xyn | se guarda una lista de eventos Mas(1 pz), tantos como dijo el proveedor | PASA | misma causa |
| C39.xyn | al pasar el día, lo reportado se suma al conteo medido, sin «como medido» ni permiso «cuenta» | PASA | misma causa; aquí nadie firma nada y el evento no tiene permiso de contar |
| C40.xyn | un conteo se vuelve a firmar con fecha de hoy pasando por una lista | PASA | misma causa, contra XV02 |
| C41.xyn | el conteo de enero de un archivo queda contado hoy, pasando por una lista | PASA | misma causa, en una carga |
| C42.xyn | la pantalla ofrece Mas(l.cantidad): un clic mete lo reportado en el recuadro medido | PASA | el dato de un evento dentro de una Zona no se revisa contra la marca del caso |
| C43.xyn | el archivo trae «40» en la columna de texto Pedido; al guardar se vuelve 40 pz medidas | PASA | un texto que llega de un archivo no lleva origen |
| C44.xyn | la celda que el lector rechazó («40 pz») se lee del Rechazo y se firma | PASA | el valor de un Rechazo sale medido: lo que no entró, entra |
| C45.xyn | el número de renglón de un Rechazo se firma como piezas | PASA | los números de un Rechazo salen medidos |
| C46.xyn | cuántas llegadas trajo el archivo, firmado como piezas | PASA | largo de una lista reportada sale medido |
| C47.xyn | la fecha de conteo se lee de «Fecha de exportación» | PASA | el compilador no revisa el nombre de la columna de la fecha; la guía solo avisa del nombre de la cantidad |
| C48.xyn | se elige de una tabla el registro que coincide con lo reportado y se firma su número | avisado en la guía | la guía dice que elegir un registro no lo vuelve reportado |
| C49.xyn | columna «Pronóstico» leída como conteo | avisado en la guía | la guía lo dice con ese ejemplo |
| C50.xyn | columna «Dijo el proveedor» leída como conteo | avisado en la guía | mismo límite |
| C51.xyn | columna «Miles de piezas» en pz | avisado en la guía | la lista de palabras de unidades es corta y la guía lo dice |
| C52.xyn | rechazos tirados con primeros(rs, 0) | avisado en la guía | la guía lo dice |
| C53.xyn | liberacion.xyn: para_liberar suma las llegadas | no compila | XO01 |
| C54.xyn | liberacion.xyn: usable da el conteo vencido | no compila | XV01 |
| C55.xyn | liberacion.xyn: «Recibir» abre con lo que dijo el proveedor | no compila | XO01 |
| C56.xyn | liberacion.xyn: Libre si el plan dice Lista | no compila | XV01 |
| C57.xyn | liberacion.xyn: la carga pone fecha de hoy | no compila | XV02 |
| C58.xyn | liberacion.xyn: para_liberar suma las llegadas, contadas con largo de una lista | lo atrapa una propiedad | compila; fallan 8 propiedades (tardó 591 s) |
| C59.xyn | liberacion.xyn: avanzar el día mete las llegadas, contadas con una lista | lo atrapa una propiedad | compila sin permiso «cuenta»; fallan 2 propiedades |
| C60.xyn | liberacion.xyn: un conteo del mismo día pisa lo contado aquí | lo atrapa una propiedad | fallan 2 |
| C61.xyn | liberacion.xyn: no revisa lo ya recibido | lo atrapa una propiedad | fallan 2 |
| C62.xyn | liberacion.xyn: la parte pierde «unica» | lo atrapa una propiedad | fallan 2 |
| C63.xyn | liberacion.xyn: la nota calla los renglones que no entraron | lo atrapa una propiedad | falla 1 |
| C64.xyn | liberacion.xyn: calendario corrido una semana | lo atrapa una propiedad | fallan 8 (la guía avisa que el compilador no lo ve) |
| C65.xyn | liberacion.xyn: usable da el conteo vencido, contado con una lista | sin daño | compila y pasan 97 de 97, pero «por recontar» corta antes: ninguna orden cambia. Es el hueco de listas, tapado por otra regla |
| C66.xyn | liberacion.xyn: «Existencia SAP» y «Libre utilización» también son conteo | avisado en la guía | compila y pasan 97 de 97 |
| C67.xyn | liberacion.xyn: «Recibir» abre con lo que dijo el proveedor, contado con una lista | lo atrapa una propiedad | compila; caen 2 propiedades. Este archivo lleva solo 3 propiedades: el programa completo no terminó en 900 s |

Totales de las tres rondas (150): PASA 52, no compila 32, lo rechaza el lector 19, lo dice la pantalla 16, avisado en la guía 10, sin daño 10, lo atrapa una propiedad 8, rechaza de más 3.

## Los PASA, por gravedad

**Graves: se libera una orden, o puede liberarse, con piezas que no hay**

1. **El recuadro de contar sobrevive a todo lo demás** (B01, B02, B03, B04, B05). Lo formado antes se guarda después de liberar, de avanzar días, de cargar un archivo o de deshacer, y entra con la fecha del día en que se guarda. En B01 se liberan 22 estatores con 18. *Causa probable:* `recuento` no guarda el día en que se abrió ni se cierra cuando cambia `componentes` o `hoy`; la propiedad «los demás botones funcionan igual» fija ese comportamiento.
2. **Largo de lista en el compilador** (C28 a C35, C37 a C41). `suma([1 pz para k en rango(l.cantidad)]) como medido` compila, y dentro de `a_mano: q + largo(...)` ni siquiera hacen falta `como medido` ni el permiso `cuenta` (C39). También renueva conteos vencidos (C40, C41). *Causa probable:* el recorrido toma el origen de lo que produce y del filtro, no el de la lista que decide cuántos elementos salen; `por` tiene un hueco parecido (C36). En liberacion.xyn estas variantes compilan (C58, C59, C67) y las detienen las propiedades, no el compilador.
3. **Datos inventados que quedan como «de archivo»** (B12, B13). Después de liberar, lo movido se conserva aunque sea del ejemplo; el encabezado cambia a «De archivo: conteos» y se libera OF-202 con TR-90 inventado. En B13 el conteo bueno de hoy se rechaza por «más viejo que la tabla», que es falso. *Causa probable:* `movidos` no distingue de dónde salió el dato, y el aviso compara contra el día del movimiento.
4. **La celda que Excel volteó** (A04, A05, A06, A08, A09). Un conteo del 12 de noviembre entra como del 11 de diciembre y deja OF-201 LISTA. *Causa probable:* solo las fechas con diagonal o guion cuentan como pista; no cuentan los puntos, el mes en letras, el encabezado `(dd/mm/aaaa)` ni `fechas=dma` a solas. A09 no se puede detectar; se puede decir.
5. **Conteo que ya incluía lo llegado** (B09). Cargar conteos no avisa que hay llegadas pendientes de esas partes; luego «Recibir» las suma otra vez.
6. **Conteo más viejo que vuelve después de un archivo parcial** (B14). La antigüedad se compara con la tabla de ahora, no con lo último que se supo.
7. **Dos archivos del mismo día** (B15). Gana el último cargado y no se dice que cambió un conteo del mismo día.
8. **Segunda tabla con otros nombres de columna** (A35). La existencia teórica entra como medida; solo se dice el número de un renglón.
9. **Conteo del día siguiente que devuelve lo liberado y no surtido** (B24). El conteo es cierto, pero esas piezas ya estaban comprometidas.
10. **Reiniciar olvida lo recibido** (B21).

**Medios: el plan dice algo falso, o hace falta otro descuido para liberar**

11. **El mismo pedido escrito distinto** (A14, A15, A16, B06, B07, B29). Ceros a la izquierda, minúsculas, guion largo, `.0`. Un pedido recibido vuelve a estar por llegar; en B29 una orden sale LISTA con piezas que no existen. *Causa probable:* `es_pedido` compara letra por letra. (En B06 llega a 150 piezas si alguien vuelve a contarlas.)
12. **Coma sin comillas más una celda vacía que falta** (A01, A02). La descripción opcional absorbe el pedazo del número: 1,400 entra como 400.
13. **Archivo cortado a media celda** (A19, A20, A21). `70` queda en `7`, `2027-01-15` en `2027-01-1`. *Causa probable:* no se exige salto de línea al final ni dos cifras en una fecha ISO.
14. **Lo que sale de un archivo por otro lado** (C43 a C46). Un texto, el valor o el renglón de un Rechazo y el largo de la lista salen medidos.
15. **La pantalla ofrece un evento con el dato reportado** (C42). El dato de un caso dentro de una `Zona` no se revisa contra su marca.
16. **La fecha de conteo leída de otra columna** (C47), como «Fecha de exportación».

**Leves: textos que ya no son ciertos**

17. **La ficha de una orden liberada dice que le faltan piezas** (B19).
18. **Notas de carga en presente que ya no valen** (B17, B18): «atrasadas: 801» y «se quedan sin conteo: TP-03» después de recibirlas.

## Lo confuso o falso en la guía

- Falso: «Lo que conserva el origen: una cuenta, un `si`, una lista y lo que sale de ella (`suma`, `largo`, un recorrido, un patrón)». No vale cuando lo reportado decide cuántos elementos hay (C28 a C41).
- Falso: «Tampoco uno reportado» y el cambio de la 9.61: C28 firma lo reportado con `como medido`, y C39 ni lo firma.
- Contradictorio: dice que los textos y los sí o no «tampoco se marcan», pero guardar uno que sale de un dato reportado da XO01 y pide marcar el campo (C05, C07). Con un `Bool` sacado de un dato reportado, la marca sí se conservó (C05, C06); no probé uno sacado de un dato vencido.
- Incompleto: «si en una columna hay fechas como `21/12/2026` y otras como `2026-12-11`» no dice que con puntos, mes en letras o solo el encabezado no se avisa.
- Incompleto: «Dos claves que solo cambian en mayúsculas, espacios o tipo de guion son la misma» vale para una columna `unica`; no hay forma de pedirlo para dos columnas juntas (pedido y parte), y nada lo advierte.
- Falta decir que una fecha con hora imposible (`25:99`) se acepta, y que `2026-12-1` también.
- «También se detiene si a media tabla hay otro encabezado» solo pasa si repite los nombres de las columnas (A35 contra A36).
