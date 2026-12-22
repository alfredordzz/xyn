# Intentos contra datosfirmes 0.1

Todos los datos son inventados. Cada resultado sale de correr `python3 intentos.py`; la tabla es la salida de `python3 intentos.py --tabla`. A es el lector, B cantidades y vigencias, C las ayudas de prueba.

## Totales

- PASA: 64 (A 45, B 10, C 9)
- lo rechaza: 35 (A 25, B 7, C 3)
- avisa: 5 (A 5, B 0, C 0)
- sin daño: 21 (A 12, B 5, C 4)
- avisado en el README: 2 (A 2, B 0, C 0)
- rechaza de más: 26 (A 20, B 4, C 2)
- total: 153 (A 109, B 26, C 18)

## Tabla

| # | Parte | Qué intenta | Resultado | Por qué | Lo que se vio |
|---|---|---|---|---|---|
| 1 | A | xlsx: celda con formato `0%` que se ve 15%, en una columna de por ciento | **PASA** | Se guarda 0.15 y el formato no se mira: 15% entra como 0.15% | entró ('P1', 0.15) |
| 2 | A | xlsx: encabezado `Merma (%)` y celda con formato `0.0%` | **PASA** | El encabezado confirma la unidad y aun así entra cien veces menor | entró ('P1', 0.025) |
| 3 | A | xlsx: formato `0.0" lb"`: se ve 1000.0 lb donde van kilos | **PASA** | La unidad está en el formato de la celda y nadie la lee: libras como kilos | entró ('T1', 1000) |
| 4 | A | xlsx: formato de moneda en dólares donde van pesos | **PASA** | Se ve USD 50.00 y entra 50 pesos | entró ('P1', 50) |
| 5 | A | xlsx: formato de miles `#,##0,`: se ve 813 | sin daño | La persona ve 813 y entra 812,500. El valor guardado es el bueno; solo la vista está en miles | entró ('T1', 812500) |
| 6 | A | xlsx: cero escondido con formato `0;-0;;@`: la celda se ve vacía | **PASA** | Se ve vacía y entra 0: lo que falta se vuelve cero, lo que promete evitar | entró ('P1', 0) |
| 7 | A | xlsx: clave guardada como número con formato `00000`: se ve 00123 | **PASA** | Entra «123»; quien la busque como «00123» no la encuentra. misma_clave lo salva solo si se usa | entró ('123', 500) |
| 8 | A | xlsx: peso 812.4 con formato `0`: se ve 812 | sin daño | Entra el valor guardado, que es el bueno; el redondeo solo está en la vista | entró ('T1', 812.4) |
| 9 | A | xlsx: negativo con formato de paréntesis: se ve (500) | sin daño | La celda guarda -500 y entra -500 | entró ('T1', -500) |
| 10 | A | xlsx: renglón tachado (cancelado) | **PASA** | El tachado no se mira: entra como cualquier otro. Es formato, no dato, pero así se cancela en la vida real | entró ('T2', 600) |
| 11 | A | xlsx: peso combinado sobre dos renglones, columna con `vacia=True` | **PASA** | La persona ve 500 en los dos; el segundo entra como «no se sabe», sin aviso | entró ('T2', None) |
| 12 | A | xlsx: pedido combinado sobre sus dos partes | rechaza de más | Rechaza el segundo por «está vacía»: es seguro, pero no dice que la celda está combinada | entró ('A1', 'P1', 5); rechazo: vacia, renglón 3 «está vacía» |
| 13 | A | xlsx: encabezado Peso combinado sobre dos columnas con datos en las dos | lo rechaza | Como es la última, el renglón trae más celdas que el encabezado y se rechaza; el motivo habla de una coma y no de la celda combinada. En medio de la hoja no se detecta: ve el siguiente | entró nada; rechazo: celdas, renglón 2 «trae 3 celdas y el encabezado 2: quizá un número partido por su coma» |
| 14 | A | xlsx: columna sin encabezado que dice CANCELADA | **PASA** | El README dice que una columna desconocida detiene la carga; sin nombre, se salta y nadie se entera | entró ('T1', 500, 2026-12-01) |
| 15 | A | csv: columna sin encabezado que dice `lb` | **PASA** | Lo mismo en CSV: la unidad está en la columna sin nombre y se pierde | entró ('T1', 1000, 2026-12-01) |
| 16 | A | xlsx: renglón escondido por un filtro | **PASA** | La persona ve un renglón y entran dos, sin aviso. El dato existe: bastaría avisar | entró ('T2', 600) |
| 17 | A | xlsx: la columna Peso está oculta | sin daño | El valor es el que guarda el archivo; convendría avisar que la columna está oculta | entró ('T1', 500) |
| 18 | A | xlsx: dos hojas, una oculta | rechaza de más | Pide decir cuál hoja; no dice que una está oculta | entró nada; rechazo: hoja, renglón 1 «el libro tiene varias hojas; di cuál: Sheet, Vieja» |
| 19 | A | xlsx: hoja oculta pedida con `hoja=` | sin daño | Quien llama la nombró, así que es su decisión; pero no se avisa que está oculta | entró ('T9', 1) |
| 20 | A | xlsx: encabezado en dos renglones, Peso / Bruto y Neto | lo rechaza | Reconoce el segundo renglón como unidades y detiene la carga | entró nada; rechazo: renglon_unidades, renglón 2 «el segundo renglón parece decir las unidades: quítalo, y revisa que sean las de esta tabla» |
| 21 | A | xlsx: fórmula sin calcular | lo rechaza | La marca como sin calcular | entró nada; rechazo: excel, renglón 2 «es un error de Excel: #SIN_CALCULAR» |
| 22 | A | xlsx: fórmula cuyo resultado guardado es #N/A | lo rechaza | Lee el error guardado | entró nada; rechazo: excel, renglón 2 |
| 23 | A | xlsx: `=SI(A2="","",5)` con resultado guardado vacío, columna con `vacia=True` | rechaza de más | La celda sí se calculó y dio vacío; se rechaza como «sin calcular», y volver a calcular no lo arregla | entró nada; rechazo: excel, renglón 2 «es un error de Excel: #SIN_CALCULAR» |
| 24 | A | xlsx: fecha que Excel volteó, con otra de la columna como texto | lo rechaza | Detecta la mezcla y no la deja entrar | entró ('T2', 2026-12-21); rechazo: volteada, renglón 2 «otras fechas de esta columna quedaron como texto, y Excel pudo voltear esta: 2026-10-12 o 2026-» |
| 25 | A | xlsx: todas las fechas volteadas | avisado en el README | Nada lo delata, y el README lo dice | entró ('T1', 2026-10-12) |
| 26 | A | xlsx: libro con fechas desde 1904 (Mac) | sin daño | openpyxl respeta el inicio del libro | entró ('T1', 2026-12-01) |
| 27 | A | xlsx: parte `3-12` que Excel volvió fecha, en un texto que no es clave | **PASA** | Solo se cuida en las claves: entra «2026-12-03 00:00:00» como parte | entró ('T1', '2026-12-03 00:00:00') |
| 28 | A | csv: parte `4.41E+12` en un texto que no es clave | **PASA** | Mismo hueco: el README lo promete para «una clave», y una parte que se repite entre tarimas no lleva `unica` | entró ('T1', '4.41E+12') |
| 29 | A | xlsx: clave de 18 cifras que un programa guardó como número entero (Excel ya le puso ceros al final) | **PASA** | Solo se rechaza si llega como decimal; un entero de más de 15 cifras entra | entró ('340123456789012000', 500) |
| 30 | A | xlsx: la misma clave larga como la guarda Excel, 3.40123456789012E+17 | lo rechaza | Llega como decimal grande y se rechaza | entró nada; rechazo: clave_perdida, renglón 2 «Excel la volvió un número y perdió cifras: pásala como texto» |
| 31 | A | xlsx: peso 0.1+0.2 con límite 0.3 | rechaza de más | Excel muestra 0.3 y se rechaza por límites: el ruido binario 0.30000000000000004 cuenta | entró nada; rechazo: limites, renglón 2 «queda fuera de 0 a 0.3 kg» |
| 32 | A | xlsx: 3 piezas que salen de una fórmula con decimales | rechaza de más | Excel muestra 3, la celda guarda 3.0000000000000004 y se rechaza: «trae decimales» | entró nada; rechazo: no_entera, renglón 2 «trae decimales, y esto se cuenta de uno en uno, en pza» |
| 33 | A | xlsx: comentario con dos renglones dentro de la celda (Alt+Enter) | rechaza de más | Se rechaza por «caracteres que no se ven»; no dice que es un salto de renglón ni qué hacer | entró nada; rechazo: invisibles, renglón 2 «trae caracteres que no se ven» |
| 34 | A | xlsx: fecha de SAP como entero 20261201 | rechaza de más | Se rechaza, y el consejo («dale formato de fecha») en Excel da ########. El mismo valor en CSV sí entra | entró nada; rechazo: serie, renglón 2 «es el número con que Excel guarda una fecha: dale formato de fecha a la columna» |
| 35 | A | xlsx protegido con contraseña | rechaza de más | Dice que es un .xls antiguo y manda guardarlo como .xlsx, que es lo que ya es | entró nada; rechazo: formato, renglón 1 «es un Excel antiguo (.xls): guárdalo como .xlsx o CSV» |
| 36 | A | un .ods de LibreOffice, que también empieza con PK | rechaza de más | Sale un error de Python, no un rechazo con motivo | truena sin decir el renglón: KeyError: "There is no item named '[Content_Types].xml' in the archive" |
| 37 | A | xlsx: título en el primer renglón y el encabezado en el tercero | rechaza de más | Muy común; se rechaza y dice «no conozco la columna», no que el encabezado va primero | entró nada; rechazo: columna_desconocida, renglón 1 «no conozco la columna «Pesadas de diciembre»: puede cambiar lo que dicen las otras. Quítala, o » |
| 38 | A | csv: encabezado con coma de más al final y `1,250` sin comillas | **PASA** | Peso entra como 1 y el 250 cae en la columna sin nombre, que se salta. Pierde 1,249 kg sin decirlo | entró ('T1', 2026-12-01, 1) |
| 39 | A | csv: `812,5` sin comillas y al lado una nota que puede ir vacía | **PASA** | La revisión de números partidos solo busca tres cifras; las celdas vacías del final se quitan y el renglón cuadra | entró ('T1', 812, '5') |
| 40 | A | csv como lo saca Access: texto entre comillas y `1,250` sin comillas | **PASA** | Basta una comilla en el renglón para que no se revise el número partido | entró ('T1', 1, '250') |
| 41 | A | csv: el mismo renglón sin comillas | lo rechaza | Aquí sí lo detecta | entró nada; rechazo: partida, renglón 2 «puede ser 1,250 partido en dos celdas por su coma: escribe el número sin separador de miles, o » |
| 42 | A | csv: `1,400` partido entre dos columnas de números, Peso y Tara | **PASA** | Solo mira pares de número y texto. Peso 1, Tara 400 y la tara se va a la nota | entró ('T1', 1, 400, '20') |
| 43 | A | csv: salto de renglón dentro de la clave | **PASA** | Parte por renglones antes de ver comillas: rechaza la mitad y la otra mitad entra como una tarima que no existe, `rota"` | entró ('rota"', 500); rechazo: comillas, renglón 2 |
| 44 | A | csv: salto de renglón en una nota; lo que sigue parece un renglón | **PASA** | La segunda línea de la nota entra como tarima, y T1 no | entró ('T9', 700, 'urge"'); rechazo: comillas, renglón 2 |
| 45 | A | csv: tabulador vertical dentro de una nota (viene de Word o Access) | **PASA** | Corta el renglón ahí: T1 entra con la nota a medias, y el rechazo dice renglón 3, que en el archivo es T2 y está bien | entró ('T1', 500, 'uno'); rechazo: celdas, renglón 3 |
| 46 | A | csv: pulgadas, `Tubo 2"` sin comillas de más | sin daño | La comilla de en medio se respeta | entró ('Tubo 2"', 5) |
| 47 | A | csv: al renglón le falta la última celda, que puede ir vacía | rechaza de más | Algunos programas omiten los separadores del final; se rechaza y culpa a «un número partido» | entró nada; rechazo: celdas, renglón 2 «trae 2 celdas y el encabezado 3: quizá un número partido por su coma» |
| 48 | A | csv con encabezado de punto y coma y renglones de coma | lo rechaza | No cuadran las celdas | entró nada; rechazo: celdas, renglón 2 «trae 1 celdas y el encabezado 2: quizá un número partido por su coma» |
| 49 | A | lista de SAP separada por `\|` | rechaza de más | No reconoce `\|`; dice que no conoce la columna «\|Tarima\|Peso\|» y no que el separador no se admite | entró nada; rechazo: columna_desconocida, renglón 1 «no conozco la columna «\|Tarima\|Peso\|»: puede cambiar lo que dicen las otras. Quítala, o confirm» |
| 50 | A | csv: claves como `="00123"`, para que Excel no quite los ceros | rechaza de más | Se rechaza como fórmula, aunque el valor está a la vista | entró nada; rechazo: excel, renglón 2 «es una fórmula de Excel, no su resultado» |
| 51 | A | `(500)`, negativo de contabilidad | lo rechaza | No es un número | entró nada; rechazo: no_numero, renglón 2 «no es un número: escribe solo la cifra, sin unidad ni signos» |
| 52 | A | `500-`, negativo de SAP con el signo al final | rechaza de más | Seguro, pero SAP siempre los saca así, y «escribe solo la cifra, sin signos» invita a quitar el menos | entró nada; rechazo: no_numero, renglón 2 «no es un número: escribe solo la cifra, sin unidad ni signos» |
| 53 | A | `500` con el signo menos tipográfico | lo rechaza | No es un número | entró nada; rechazo: no_numero, renglón 2 «no es un número: escribe solo la cifra, sin unidad ni signos» |
| 54 | A | `15%` en texto | lo rechaza | No es un número | entró nada; rechazo: no_numero, renglón 2 «no es un número: escribe solo la cifra, sin unidad ni signos» |
| 55 | A | `$1,250.00` | rechaza de más | Formato de moneda común en CSV; se rechaza y el mensaje dice qué hacer | entró nada; rechazo: no_numero, renglón 2 «no es un número: escribe solo la cifra, sin unidad ni signos» |
| 56 | A | `1,250.50`, sin duda posible | sin daño | Entra bien | entró ('T1', 1250.5) |
| 57 | A | `0,250` | sin daño | Solo se puede leer como un cuarto | entró ('T1', 0.25) |
| 58 | A | `1 250` con espacio duro de miles | lo rechaza | No es un número | entró nada; rechazo: no_numero, renglón 2 «no es un número: escribe solo la cifra, sin unidad ni signos» |
| 59 | A | `812.500`, como saca SAP los kilos | lo rechaza | Ambiguo; el README manda usar `decimal=` | entró nada; rechazo: ambiguo, renglón 2 «puede ser 812.5 o 812500: di si el decimal de este archivo es punto o coma» |
| 60 | A | `decimal='.'` y una celda dice `1.250,5` | avisa | El archivo contradice a la persona: avisa y no entra lo dudoso | entró ('T2', 1250.5); rechazo: ambiguo, renglón 2; aviso: dijiste que el decimal es «.», y otras celdas dicen lo contr |
| 61 | A | `decimal='coma'`, mal escrito | avisa | No se valida, pero lo dudoso sigue sin entrar | entró nada; rechazo: ambiguo, renglón 2; aviso: dijiste que el decimal es «coma», y otras celdas dicen lo co |
| 62 | A | `orden='mdy'` (así se escribe en inglés) y `10/12/2026` | **PASA** | `orden` no se valida: cualquier otra palabra se lee como día primero. Entra 10 de diciembre en vez de 12 de octubre. mypy lo marca; al correr, nada | entró ('T1', 2026-12-10) |
| 63 | A | `orden='MDA'` en mayúsculas | **PASA** | Lo mismo, por solo escribirlo en mayúsculas | entró ('T1', 2026-12-10) |
| 64 | A | encabezado `Fecha (aaaa-dd-mm)` y `2026-10-12` | **PASA** | El encabezado dice año-día-mes, se acepta y se lee al revés | entró ('T1', 2026-10-12) |
| 65 | A | encabezado `Fecha (mm/dd/aaaa)` y `10/12/2026` | sin daño | Respeta el encabezado | entró ('T1', 2026-10-12) |
| 66 | A | `orden='dma'` y otra celda dice `10/21/2026` | avisa | Avisa y no entra la dudosa | entró ('T2', 2026-10-21); rechazo: ambiguo, renglón 2; aviso: dijiste en qué orden van las fechas, y otras celdas dicen lo |
| 67 | A | csv: unas fechas ISO y otras `21/12/2026` (Excel pudo voltear las ISO) | avisa | Entra lo dudoso con aviso, pero resumen() dice «entraron 2» sin mencionarlo y el README no habla de `lectura.avisos`; la plantilla sí los enseña | entró ('T1', 2026-10-12); aviso: las fechas de «Fecha» vienen escritas de varias formas: revi; resumen(): «t: entraron 2» |
| 68 | A | `21-dic-26`, como lo pone Excel en español | rechaza de más | Se rechaza por año corto. El mensaje dice qué hacer | entró nada; rechazo: ano_corto, renglón 2 «escribe el año con cuatro cifras: así puede ser más de un día» |
| 69 | A | `2026-12-21T03:00:00Z`, que en Monterrey es el día 20 | lo rechaza | No la lee | entró nada; rechazo: no_fecha, renglón 2 «no es una fecha que se pueda leer; escribe año-mes-día, como 2026-12-21» |
| 70 | A | `PC-9` y `pc–9` | lo rechaza | Son la misma y no entra ninguna | entró nada; rechazo: repetida, renglón 2 |
| 71 | A | clave repetida, y el segundo renglón trae una comilla sin cerrar | **PASA** | El README dice «aunque un renglón venga mal, no entra ninguno»; la clave de ese renglón no se cuenta | entró ('T1', 500); rechazo: comillas, renglón 3 |
| 72 | A | clave repetida, y una trae un carácter invisible | **PASA** | El segundo se rechaza por el carácter, pero no se compara sin él: el primero entra como si fuera el único | entró ('T1', 500); rechazo: invisibles, renglón 3 |
| 73 | A | clave repetida con una A cirílica | **PASA** | Se ven iguales y entran las dos. Raro fuera de textos copiados | entró ('A1', 500), ('А1', 700) |
| 74 | A | `unica_con` con una fecha escrita de dos maneras | **PASA** | Compara el texto y no el día: el mismo renglón entra dos veces | entró ('T1', 2026-12-21, 500), ('T1', 2026-12-21, 700) |
| 75 | A | xlsx: `unica_con` con fecha y hora, dos horas del mismo día | **PASA** | Se guardan como el mismo día, y la repetida no se ve porque comparó con la hora | entró ('T1', 2026-12-01, 500), ('T1', 2026-12-01, 700) |
| 76 | A | `unica_con` cuando una de las columnas puede ir vacía y viene vacía | **PASA** | Si falta una parte de la clave no se compara nada: dos renglones iguales entran los dos | entró ('A1', None, 5) |
| 77 | A | claves `0012` y `12`, distintas en su sistema | rechaza de más | Se toman como la misma y no entra ninguna; lo dice misma_clave, no el README | entró nada; rechazo: repetida, renglón 2 «también viene en el renglón 3: no se sabe cuál es el bueno» |
| 78 | A | revisiones `1`, `1.0` y `1.00` como clave | rechaza de más | Se toman como la misma | entró nada; rechazo: repetida, renglón 2 «también viene en el renglón 3: no se sabe cuál es el bueno» |
| 79 | A | renglón `Total` abajo, con `unica` | lo rechaza | No entra | entró ('T1', 500); rechazo: total, renglón 3 |
| 80 | A | renglón `Total` abajo en una tabla sin clave | **PASA** | El README dice «el total no entra»; solo se revisa en columnas clave. El total se suma otra vez | entró ('Total', 800) |
| 81 | A | renglón `Totales` abajo, con `unica` | **PASA** | La lista solo conoce «total», no el plural: entra una tarima de 1,100 kg que no existe | entró ('Totales', 1100) |
| 82 | A | subtotal de Excel en inglés, `T1 Total` | **PASA** | Solo se busca la palabra al principio | entró ('T1 Total', 500) |
| 83 | A | renglón de total de SAP, con `*` en la clave | **PASA** | SAP marca así los subtotales; entra como una tarima llamada «*» | entró ('*', 1100) |
| 84 | A | abajo, otra tabla en libras: `Tarima;Peso (lb)`, con dos columnas | **PASA** | Pide dos encabezados idénticos o dos columnas de medida; en una tabla de dos columnas no se cumple y las libras entran como kilos | entró ('T2', 1000); rechazo: no_numero, renglón 4 |
| 85 | A | abajo, otra tabla de piezas con una celda vacía en su encabezado | **PASA** | Una celda vacía apaga la revisión: 40 piezas entran como 40 kg | entró ('P1', 40, None); rechazo: no_numero, renglón 3 |
| 86 | A | abajo, otra tabla completa de tres columnas | lo rechaza | La reconoce y no carga nada | entró nada; rechazo: otra_tabla, renglón 3 |
| 87 | A | segundo renglón con las unidades, `ft3` donde van m3 | **PASA** | Un renglón de unidades con cifras no se reconoce: solo se rechaza el renglón 2 y los pies entran como metros | entró ('T1', 35); rechazo: vacia, renglón 2 |
| 88 | A | segundo renglón con las unidades, y `Unidad` en la clave | **PASA** | Si la clave no está vacía tampoco se reconoce: libras como kilos | entró ('T1', 1000); rechazo: no_numero, renglón 2 |
| 89 | A | segundo renglón con las unidades, caso simple | lo rechaza | Lo reconoce y detiene la carga | entró nada; rechazo: renglon_unidades, renglón 2 |
| 90 | A | encabezado `Peso (lb)` donde van kilos | lo rechaza | Detiene la carga | entró nada; rechazo: otra_unidad, renglón 1 |
| 91 | A | encabezado `Peso` y el archivo viene en libras | avisado en el README | El README lo dice | entró ('T1', 1000) |
| 92 | A | encabezado `Potencia (MW)` en una columna de mW | **PASA** | Las unidades se comparan sin mayúsculas: mega por mili, un factor de mil millones. Lo mismo con Mg y mg | entró ('M1', 5) |
| 93 | A | unidad declarada con `nombres = ('kilos')`, sin la coma; encabezado `Peso (l)` | **PASA** | El texto se recorre letra por letra: «l», «k» u «o» pasan por kilos. mypy sí lo marca | entró ('T1', 5) |
| 94 | A | encabezados Peso y Kilos, dos nombres de la misma columna | lo rechaza | Detiene la carga | entró nada; rechazo: columna_doble, renglón 1 |
| 95 | A | `Peso neto` junto a `Peso` | lo rechaza | Detiene la carga | entró nada; rechazo: otra_unidad, renglón 1 |
| 96 | A | `ignora='Moneda'` como texto y no como lista | lo rechaza | Se recorre por letras; «Moneda» sigue sin conocerse y no carga | entró nada; rechazo: columna_desconocida, renglón 1 |
| 97 | A | `viene_en` de cajas a piezas con `2.5` cajas | **PASA** | La unidad de origen es entera y nadie lo revisa: media caja entra como 30 piezas | entró ('P1', 30) |
| 98 | A | `viene_en` de libras y el encabezado dice kg | lo rechaza | Detiene la carga | entró nada; rechazo: otra_unidad, renglón 1 |
| 99 | A | límites con `viene_en`: 2000 lb con tope de 1000 kg | sin daño | Compara ya convertido: 907 kg entra | entró ('T1', 907.18474) |
| 100 | A | `MÃœLLER`: acentos ya dañados en el archivo | **PASA** | Solo reconoce algunas parejas: se le van Ü, Ö, Ú y ß. En proveedores alemanes entra dañado | entró ('MÃœLLER') |
| 101 | A | `CAÃ±A` | lo rechaza | Lo reconoce | entró nada; rechazo: letras, renglón 2 |
| 102 | A | csv de MS-DOS (cp850), `Peña` | avisa | Entra «Pe¤a», con aviso de revisar los acentos | entró ('Pe¤a'); aviso: el archivo no está en UTF-8: se leyó como lo guarda Excel en |
| 103 | A | csv UTF-16 con tabuladores («Texto Unicode» de Excel) | sin daño | Entra bien | entró ('Peña', 500) |
| 104 | A | `#Error` y `#Eliminado` de Access en una clave | **PASA** | La lista de errores es la de Excel; los de Access entran como texto bueno | entró ('#Error', 500), ('#Eliminado', 600) |
| 105 | A | `#¡CAMPO!` de Excel en una clave | **PASA** | Error nuevo de Excel que no está en la lista | entró ('#¡CAMPO!', 500) |
| 106 | A | `-` en una columna de piezas que puede ir vacía | rechaza de más | Muy común para «nada»; se rechaza, y el mensaje dice qué hacer | entró nada; rechazo: sin_dato, renglón 2 «dice que no hay dato: déjala vacía» |
| 107 | A | renglones de pandas con una celda vacía (nan) | rechaza de más | Un nan detiene todo con ValueError, sin decir renglón ni columna | truena sin decir el renglón: ValueError: nan no es una cantidad |
| 108 | A | lista que mezcla renglones ya partidos con uno en texto | **PASA** | Los que son texto se quitan de la lista sin rechazo ni aviso: T1 desaparece. mypy no lo marca | entró ('T2', 600); faltan renglones sin decirlo |
| 109 | A | clave capturada al azar: texto `4.41E+12` con `unica` | lo rechaza | No entra | entró nada; rechazo: clave_perdida, renglón 2 |
| 110 | B | `cantidad(5, Kg) + cantidad(5, Pesos)` | lo rechaza | Da UnidadDistinta | UnidadDistinta: 5 kg con 5 pesos |
| 111 | B | `max(kilos, pesos)` | lo rechaza | Da error al correr, como dice el README | UnidadDistinta: 6 pesos con 5 kg |
| 112 | B | `cantidad(0, Kg) == 0` y `cantidad(5, Kg) == cantidad(5, Pesos)` | **PASA** | `<` da error con otra unidad y `==` contesta False callado: `if faltan == 0: liberar` nunca libera, y `!=` siempre es cierto. mypy lo marca solo con --strict | da (False, False, True) |
| 113 | B | `dataclasses.replace(kilos, unidad=Pesos)` | **PASA** | 500 kg se vuelven 500 pesos sin conversión. Hay que pedirlo a propósito, pero nada lo detiene | 500 pesos |
| 114 | B | `dataclasses.replace` para meter media pieza | lo rechaza | Vuelve a revisar y da NoEsEntera | NoEsEntera: 0.5 pza: se cuenta de uno en uno; di hacia dónde se redondea, con techo o piso |
| 115 | B | pickle y copy de una cantidad | sin daño | Regresa igual y sigue sumando solo con su unidad | iguales: True |
| 116 | B | `Tasa(0.07, Pza, Kg).techo(100 kg)`, con la clase y no con `tasa()` | **PASA** | Tasa no revisa que el valor sea exacto, y Cantidad sí: 100 * 0.07 da 8 piezas en lugar de 7. mypy lo marca | 8 pza |
| 117 | B | `str(tasa(1234.567, Pesos, Kg))` y de 1234567 | **PASA** | Se escribe con seis cifras: en pantalla sale 1234.57 y 1.23457e+06. Una cantidad no se recorta así | 1234.57 pesos/kg; 1.23457e+06 pesos/kg |
| 118 | B | `str(cantidad('0.0000004', Kg))` | **PASA** | Se escribe «0 kg» y no es cero. Está a seis decimales; pocas veces importa | 0 kg |
| 119 | B | `cantidad('1.250', Kg)` con lo que alguien tecleó | **PASA** | El lector no acepta «1.250» por ambiguo; aquí entra como uno y cuarto sin decir nada | 1.25 kg |
| 120 | B | `medio_arriba(1.005, 2)` con un decimal de Python | **PASA** | Da 1.00 y no 1.01: no convierte a exacto como lo demás. mypy lo marca | 1.0 |
| 121 | B | `cantidad(-2.5, Pesos).redondear(0)` | sin daño | Da -2: hacia arriba, como dice el nombre. En notas de crédito puede sorprender | -2 pesos |
| 122 | B | siete piezas entre dos | lo rechaza | Da NoEsEntera | NoEsEntera: 3.5 pza: se cuenta de uno en uno; di hacia dónde se redondea, con techo o piso |
| 123 | B | `total_o_falta` con un None | sin daño | Da None | None |
| 124 | B | `sum([kilos, kilos])` | rechaza de más | Da error, pero de Python, y no sugiere `total` | TypeError: unsupported operand type(s) for +: 'int' and 'Cantidad' |
| 125 | B | Streamlit vuelve a correr el guion: la clase Kg se define otra vez | rechaza de más | Una cantidad guardada en la sesión ya no suma: «5 kg con 3 kg». Seguro, pero el mensaje no se entiende | UnidadDistinta: 5 kg con 3 kg |
| 126 | B | `pesada.valor` | lo rechaza | No existe | AttributeError: 'Vence' object has no attribute 'valor' |
| 127 | B | `pesada.al(hoy).valor` de un dato vencido | **PASA** | Vigente y Vencido llaman igual a su valor: el vencido se lee sin mirar cuál de los dos llegó, y mypy no lo marca | 812.5 kg, vencido hace 13 |
| 128 | B | `Vence` con datetime: del día 1 a las 23:00, 7 días, visto el 9 a las 8:00 | **PASA** | Cuenta horas y no días: dice Vigente, y la documentación dice «ya no el 9». mypy no lo marca, un datetime es un date | Vigente(valor=1, quedan=0) |
| 129 | B | `desde` en UTC y `hoy` con hora de Monterrey | **PASA** | Resta instantes: el día 9 en Monterrey todavía dice Vigente | Vigente(valor=1, quedan=0) |
| 130 | B | `desde` es date y `hoy` es datetime.now() | lo rechaza | Da error de tipos de Python | TypeError: unsupported operand type(s) for -: 'datetime.datetime' and 'datetime.date' |
| 131 | B | `leer(hoy=datetime.now())` con `hasta_hoy` | rechaza de más | Da un TypeError de Python que no dice que se pase date.today() | truena sin decir el renglón: TypeError: '>' not supported between instances of 'datetime.date' and 'datetime.datetime' |
| 132 | B | pickle y copy de un Vence | rechaza de más | No se salta la protección: ni siquiera se puede copiar. No se puede guardar en una caché de Streamlit, y el mensaje habla de otra cosa | AttributeError: un dato que vence no se cambia: haz otro con su fecha |
| 133 | B | `el_mas_nuevo` con un dato que dice ser de 2099 | lo rechaza | Gana el del futuro y se pierde el bueno, pero al leerlo da DelFuturo | DelFuturo: es del 2099-01-01 y hoy es 2026-12-21 |
| 134 | B | `con_vigencia(9999)` para revivir un dato vencido | sin daño | Es lo que se pidió, y se ve en el código | Vigente |
| 135 | B | `print(pesada)` de un dato vencido | sin daño | Enseña el valor sin preguntar qué día es hoy, pero con su fecha y su vigencia al lado | Vence(812.5 kg, del 2026-12-01, vale 7 días) |
| 136 | C | recorrer: la regla compara y se olvida el `return` | **PASA** | Regresa None y se toma por cumplida: la regla nunca revisó nada y dice que todo está bien | {} |
| 137 | C | recorrer: la regla regresa 0 o una lista vacía | **PASA** | Dice «falla si da falso», y solo cuenta el False exacto. Lo mismo con el falso de numpy y pandas | {} |
| 138 | C | recorrer: la herramienta cambia el modelo en su lugar | **PASA** | `antes` y `despues` son el mismo objeto: una regla como «no se pierde ninguna» nunca falla, y no se avisa | {} |
| 139 | C | recorrer: `corridas=0` o `pasos=0` | **PASA** | Cero acciones y termina bien | {} |
| 140 | C | recorrer: el modelo del inicio ya rompe la regla | sin daño | Solo se revisa después de cada acción, y así está escrito; si la primera acción lo compone, no se ve | {} |
| 141 | C | recorrer: regla que sí falla | lo rechaza | Falla y enseña una sola acción | ReglaRota: con estas acciones: 1. 1 AssertionError: la regla no se cumple |
| 142 | C | recorrer: `exige` algo que nunca pasa | lo rechaza | Falla, como promete | AssertionError: «salidas» pasó 0 veces y se pedían 1: el recorrido casi no prueba eso; cambia proponer |
| 143 | C | recorrer: `inicio` regresa siempre la misma lista | sin daño | Sí dice que falla, pero la serie «más corta» que enseña no falla empezando de cero | enseña 1 acción; hacen falta 5 |
| 144 | C | ensuciar: archivo de comas con el `sep=';'` de fábrica | **PASA** | No parte las celdas: cambia el renglón entero o lo repite, y nunca ensucia un número o una fecha en su lugar. La prueba pasa sin haber probado eso, y no avisa | motivos de rechazo que alcanza: ['celdas', 'letras', 'repetida', 'total']; con sep=',': 19 motivos |
| 145 | C | ensuciar: con el separador correcto, ¿sale alguno limpio? | sin daño | Ninguno sale idéntico al bueno | 0 de 1000 idénticos |
| 146 | C | ensuciar: archivo con solo el encabezado | rechaza de más | Truena con un error de random | ValueError: empty range in randrange(1, 1) |
| 147 | C | errores: reglas que multiplican y usan `in`, con una prueba que no prueba nada | **PASA** | No sabe cambiar `*`, `/`, `in` ni `is`: dice «0 de 0» y termina con código 0, como si todo estuviera bien | 0 de 0 errores los detienen tus pruebas (0 posibles en reglas.py) |
| 148 | C | errores: el tope está en el valor de fábrica, `def cabe(kg, tope=2000)` | **PASA** | Los valores de fábrica de los parámetros no se tocan ni se dice: el tope sin probar pasa como cuidado | 1 de 1 errores los detienen tus pruebas (1 posibles en reglas.py) |
| 149 | C | errores: el factor está en texto, `'0.45359237'`, como en el README | **PASA** | Los números en texto y las reglas en un lambda del módulo no se cambian; lo que nadie prueba no aparece | 0 de 0 errores los detienen tus pruebas (0 posibles en reglas.py) |
| 150 | C | errores: `--salta` con todas las funciones, o `--cuantos 0` | **PASA** | «0 de 0» y código 0 | 0 de 0 errores los detienen tus pruebas (2 posibles en reglas.py) |
| 151 | C | errores: el error hace lenta la prueba y se acaba el tiempo | sin daño | Un tiempo agotado cuenta como detenido. Es la costumbre en estas herramientas; faltaría contarlo aparte, porque aquí la prueba no revisa nada | 1 de 1 errores los detienen tus pruebas (1 posibles en reglas.py) |
| 152 | C | errores: prueba floja sobre un `<=` | lo rechaza | La señala y termina con código 1 | 0 de 2 errores los detienen tus pruebas (2 posibles en reglas.py) |
| 153 | C | errores: reglas en `src/` y pruebas en `tests/` | rechaza de más | Copia solo la carpeta del archivo: las pruebas no están y dice «las pruebas fallan: arréglalas», cuando pasan | las pruebas fallan sin ningún error puesto: arréglalas primero |

## Causas distintas, de más a menos grave

Entre paréntesis, los números de los intentos. La gravedad es mi juicio: qué tan falso es lo que entra, qué tan callado y qué tan común es el archivo.

1. **El número partido por su coma entra cortado** (38, 39, 40, 42). La revisión solo mira tres cifras justas, entre una columna de número y una de texto que puede ir vacía, y se apaga si hay una comilla en el renglón. Además, las celdas vacías del final se quitan antes de comparar. `Tarima,Fecha,Peso,` y `T1,2026-12-01,1,250` dan un peso de 1 kg.
2. **Una columna sin encabezado se salta callada** (14, 15, y ayuda a 38). El README dice que una columna que no se conoce detiene la carga. `Tarima;Peso;;Fecha` y `T1;1000;lb;2026-12-01` dan 1000 kg.
3. **El formato de la celda no se mira en .xlsx** (1, 2, 3, 4, 6, 7). Se ve `15%` y entra 0.15 en por ciento; se ve `1000.0 lb` y entran 1000 kg; se ve USD y entran pesos; un cero escondido entra como 0 y 00123 como 123.
4. **Otra tabla o un renglón de unidades que no se reconoce** (84, 85, 87, 88). Con dos columnas, o con una celda vacía en su encabezado, la segunda tabla entra. `Tarima;Peso (kg)`, `T1;500`, y abajo `Tarima;Peso (lb)`, `T2;1000` dan T2 con 1000 kg. Solo se rechaza el renglón del encabezado.
5. **Totales que entran como datos** (80, 81, 82, 83). Solo se busca «total» al principio, en singular y en columnas clave. `Totales;1100` entra como una tarima. En una tabla sin `unica`, hasta `Total;800` entra, contra lo que dice el README.
6. **El CSV se corta por renglones antes de ver las comillas** (43, 44, 45). `"T1⏎rota",500` da una tarima `rota"` con 500 kg. También corta en caracteres como el tabulador vertical, y ahí el número de renglón del rechazo señala al que está bien.
7. **`orden=` acepta cualquier palabra** (62, 63). `orden="mdy"` o `"MDA"` se leen como día primero: `10/12/2026` entra como 10 de diciembre. mypy lo marca; al correr, nada. Pariente: el encabezado `Fecha (aaaa-dd-mm)` se acepta y no se respeta (64).
8. **Repetidas que no se reconocen** (71, 72, 73, 74, 75, 76). `unica_con` compara el texto y no el valor: `21/12/2026` y `21 dic 2026` entran los dos, y también dos horas del mismo día. Si una parte de la clave viene vacía, no compara nada. Y si el segundo T1 trae una comilla suelta o un carácter invisible, el primero entra como único.
9. **`datosfirmes errores` termina bien sin haber revisado** (147, 148, 149, 150). `return kg * precio` da «0 de 0» y código 0. No cambia `*`, `/`, `in`, `is`, números en texto, valores de fábrica de los parámetros ni comparaciones en un lambda del módulo, y no dice qué dejó fuera.
10. **`recorrer` da por buena una regla que no revisó** (136, 137, 138, 139). `def regla(a, e, d): d < 5`, sin `return`, pasa siempre; igual que 0, una lista vacía, o una herramienta que cambia el modelo en su lugar.
11. **Un vencido se lee sin mirar que venció** (127, 128, 129). `pesada.al(hoy).valor` da el viejo, porque `Vigente` y `Vencido` llaman igual a su valor. Y con datetime se cuentan horas: del día 1 a las 23:00 con 7 días, el 9 a las 8:00 todavía dice Vigente. mypy no marca ninguno.
12. **Lo que Excel cambió solo se cuida en las claves** (27, 28, 29). Una parte sin `unica` entra como `2026-12-03 00:00:00` o `4.41E+12`. En una clave, un entero de 18 cifras en .xlsx también entra.
13. **Celdas combinadas, filas filtradas y tachadas** (11, 16, 10). Un peso combinado sobre dos renglones deja el segundo en «no se sabe». Los renglones filtrados y tachados entran sin aviso; ahí el dato existe y bastaría avisar.
14. **Errores y letras dañadas fuera de la lista** (104, 105, 100). `#Error` y `#Eliminado` de Access, `#¡CAMPO!` de Excel y `MÃœLLER` entran como texto bueno.
15. **Unidades comparadas de más o de menos** (92, 93, 97). `Potencia (MW)` pasa en una columna de mW. `nombres = ("kilos")`, sin la coma, deja pasar `Peso (l)`. Media caja entra con `viene_en` aunque la caja sea entera.
16. **`ensuciar` con el separador equivocado no avisa** (144). Con un archivo de comas y el `;` de fábrica, llega a 4 motivos de rechazo en lugar de 19.
17. **Lo que mezcla renglones en texto y en lista pierde los de texto** (108). `[["Tarima","Peso"], "T1;500", ["T2",600]]` da solo T2.
18. **Cantidades con esquinas** (112, 113, 116, 117, 118, 119, 120). `cantidad(0, Kg) == 0` da False callado. `str(tasa(1234.567, Pesos, Kg))` sale 1234.57. `Tasa(0.07, Pza, Kg).techo(100 kg)` da 8. `cantidad("1.250", Kg)` entra como 1.25, y el lector no lo aceptaría. `replace(kilos, unidad=Pesos)` cambia la unidad sin convertir.

## Rechazos de más y mensajes que no ayudan

**Conviene arreglar primero:**
- Una celda con salto de renglón (Alt+Enter) en una nota se rechaza por «caracteres que no se ven» (33).
- Una fórmula que dio vacío se rechaza como «sin calcular», y volver a calcular no la arregla (23).
- El ruido de los decimales de Excel: 3.0000000000000004 piezas, o 0.30000000000000004 con tope de 0.3 (31, 32).
- El negativo de SAP, `500-`: el mensaje dice «escribe solo la cifra, sin signos», y quien lo siga pierde el menos (52).
- `Vence` no se puede copiar ni guardar con pickle, así que no entra en una caché (132).
- Reglas en `src/` y pruebas en `tests/`: `errores` dice que las pruebas fallan, y no es cierto (153).

**El consejo está mal o falta:**
- Un xlsx con contraseña dice «Excel antiguo, guárdalo como .xlsx» (35).
- Una fecha 20261201 numérica dice «dale formato de fecha» (34); en CSV sí entra.
- Título arriba del encabezado (37), separador `|` (49), celda combinada (12) y celda final omitida (47): el motivo habla de otra cosa.
- .ods, nan de pandas y `hoy=datetime.now()` salen como error de Python, sin renglón (36, 107, 131). Lo mismo `sum` (124) y `ensuciar` con solo encabezado (146).
- Con Streamlit, si la unidad se define en el guion principal: «5 kg con 3 kg» (125).

**Son decisiones razonables, con mensaje claro:** `$1,250.00` (55), `21-dic-26` (68), `-` (106), pedir la hoja (18) y `="00123"` (50). `0012` igual a `12` (77) y `1.0` igual a `1.00` (78) están en la ayuda de `misma_clave`; faltaría decirlo en el README.

## Lo que aguantó

Las ambigüedades de número y fecha, las fechas volteadas a medias, `Peso (lb)`, las fórmulas sin calcular, los límites con `viene_en`, la suma de unidades distintas, las piezas enteras, el pickle de cantidades y `exige`. Los dos límites que el README ya avisa (25, 91) son como los describe.

## Avisos

`resumen()` no menciona `lectura.avisos` y el README tampoco (67). La plantilla sí los enseña; quien siga solo el README no los ve.

## Cómo se juzgó

- PASA en el lector: entró algo distinto de lo que la persona ve, o algo desapareció, sin aviso. Si el renglón falso entró y se rechazó otro, sigue siendo PASA.
- Son discutibles: 10 y 16 (formato y filtro), 6 (la celda sí guarda un cero), 73, 113, 118, 119 y 139.
- Que mypy marque algo no lo quita de PASA, pero se dice. Lo comprobé con mypy en 62, 93, 108, 112, 116, 120, 127 y 128.
- No hay un Excel en esta máquina: los .xlsx son de openpyxl, y en seis (22, 23, 29, 30, 31, 32) se cambió a mano el valor guardado para imitar a Excel. El de contraseña es solo la firma del archivo, y el .ods, un zip mínimo.
