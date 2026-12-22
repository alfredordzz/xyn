# Ronda contra Xyn 9.62: intentos

Los archivos B y C se corrieron con `xync revisar`; los A, con `leer.py`. Los de Decimal (B92, B93, B94, B109), con `--interprete`. Para que cada C tarde un segundo, su copia de liberacion.xyn lleva todo el código de la herramienta sin sus propiedades propias; al final van unas funciones de ayuda y la propiedad del ataque. El encargo prohibía leer el compilador y no lo abrí; dos veces xync se cayó y la traza de Python enseñó líneas sueltas de él (B55 y B119). También miré el JavaScript que xync genera para B99, donde se ve cómo se calcula `redondear`; B106 y B107 salieron después de eso, así que no son ataques hechos solo con la guía. En util/ quedan los generadores y las salidas de cada corrida.

## B. Unidades enteras

Total: 128. PASA: 16, no compila / lo rechaza: 82, sin daño: 20, avisado en la guía: 4, rechaza de más: 6.

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| B01 | suelto: division directa a un campo | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B02 | control: division directa en una herramienta | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B03 | funcion sin unidades que divide | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B04 | funcion recursiva sin unidades cuyo caso base trae decimales | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B05 | recursion mutua sin unidades con acumulador | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.625, que trae decimales |
| B06 | dos listas a la par: el segundo nombre no es la posicion | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 1.5, que trae decimales |
| B07 | acumulado con paso fraccionario | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 1.5, que trae decimales |
| B08 | acumulado de un registro sin unidad que luego pasa a pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe «.l», que puede traer decimales |
| B09 | el valor si_vacia de mayor_de | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B10 | acotar con limite fraccionario | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B11 | max con una constante sin unidad | no compila / lo rechaza | XU01, XU07: «n» se cuenta de uno en uno, en pz, y recibe «PISO_MINIMO», que trae decimales |
| B12 | conversion que parte la pieza: 1 caja son 2.5 pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una conversión a pz, que puede dar una fracción |
| B13 | caso con dato sin unidad | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe el dato 1 de «Suelto», que puede traer decimales |
| B14 | Resultado sin unidad con ? | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B15 | Resultado[Flotante pz] que promete pz | no compila / lo rechaza | XU07: el resultado de «parte» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B16 | lista literal con decimales a Lista[Flotante pz] | no compila / lo rechaza | XU07: «lista» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B17 | lista de listas y aplanar | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B18 | redondear a un decimal, con los decimales en variable | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe un número redondeado a decimales |
| B19 | techo y luego mitad por fuera | no compila / lo rechaza | XU04, XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.5, que trae decimales |
| B20 | sombra: el nombre del recorrido tapa a un nombre entero | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B21 | sombra: el patron tapa a un nombre entero | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B22 | registro anidado sin unidad en un campo | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe «.q», que puede traer decimales |
| B23 | un parametro sin unidad guardado en pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B24 | unidad compuesta que se cancela: pz/ud por ud | no compila / lo rechaza | XU05, XU07: «n» se cuenta de uno en uno, en pz, y recibe «POR», que trae decimales |
| B25 | pz*dias entre dias | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B26 | infinito: producto de enteros enormes | sin daño | compila y llega infinito o NaN a un campo en pz, pero no es una fracción y hacen falta números absurdos (más de 300 cifras o 400 decimales) |
| B27 | NaN: infinito menos infinito | sin daño | compila y llega infinito o NaN a un campo en pz, pero no es una fracción y hacen falta números absurdos (más de 300 cifras o 400 decimales) |
| B28 | techo de una division entre cero | avisado en la guía | dividir entre cero da infinito, y `techo` lo deja igual; la guía pide revisar el divisor. En pantalla: «Infinity pz» |
| B29 | recorrido doble con producto fraccionario | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.5, que trae decimales |
| B30 | recorrido con un caso que lleva decimales | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe el dato 1 de «Suelto», que puede traer decimales |
| B31 | constante de pz calculada con otra constante | no compila / lo rechaza | XU01, XU07: la constante «N» se cuenta de uno en uno, en pz, y recibe «MEDIO», que trae decimales |
| B32 | constante escrita con decimales | no compila / lo rechaza | XU07: la constante «N» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B33 | segun sobre un numero con rama fraccionaria | no compila / lo rechaza | XU07: el resultado de «tabla» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B34 | raiz de un producto | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una raíz, que puede dar una fracción |
| B35 | campo sin unidad con el mismo nombre que uno en pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe «.n», que puede traer decimales |
| B36 | con anidado sobre una llamada | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.5, que trae decimales |
| B37 | recursion sin unidades que parte lo que guarda en cada vuelta | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B38 | recursion que cambia de lugar sus parametros | no compila / lo rechaza | XU05, XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B39 | nombre que se vuelve a usar dentro de una rama | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B40 | nombre de un recorrido que se queda despues del recorrido | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B41 | campo en una unidad compuesta que se simplifica a pz | no compila / lo rechaza | XU07: «q» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B42 | dias entera: una fecha con decimales menos otra da dias con decimales | avisado en la guía | la función con la fracción solo la usa la propiedad, y «el código que solo usan las propiedades no se revisa». B43, con la página, sí se rechaza |
| B43 | unidad de tiempo entera usada de verdad: el evento guarda una duracion partida | no compila / lo rechaza | XU07: «d» se cuenta de uno en uno, en dias, y recibe «FIN», que trae decimales |
| B44 | copiar tal cual un campo que puede faltar, sin unidad, a uno en pz | no compila / lo rechaza | XU07: «s» se cuenta de uno en uno, en pz, y recibe «.s», que puede traer decimales |
| B45 | Vigente(q) de un campo sin unidad que vence | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe «.s», que puede traer decimales |
| B46 | copiar un campo que vence, en pz, con una cuenta: Vigente(q) entre 2 | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B47 | error(Caso(dato)) lleva los decimales | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe el dato 1 de «Sobra», que puede traer decimales |
| B48 | Resultado con una lista dentro | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B49 | caso con un registro adentro y lista de listas en pz | no compila / lo rechaza | XU07: «q» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B50 | evento con dato en pz que la pantalla ofrece a la mitad | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B51 | redondear con decimales negativos | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B52 | redondear a 0 decimales escrito como cuenta | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe un número redondeado a decimales |
| B53 | cadena larga de funciones sin unidades | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B54 | la rama de texto de una tabla | no compila / lo rechaza | XU04, XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B55 | literal gigante que se vuelve infinito | no compila / lo rechaza | un número de 320 cifras: xync se cae con OverflowError de Python, sin código ni renglón |
| B56 | recorrido con posicion y dos listas: el filtro y el orden | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.5, que trae decimales |
| B57 | como medido sobre una cuenta partida | no compila / lo rechaza | XE01, XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B58 | piezas por pieza: por cociente sin dimension | no compila / lo rechaza | XU05, XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B59 | conversion entera de un numero partido: 0.3 docenas | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe «D», que trae decimales |
| B60 | dos unidades enteras: motores entre motores por pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B61 | acumulado con registro en pz y paso partido | no compila / lo rechaza | XU07: «l» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B62 | infinito que se vuelve NaN al restar: todo con enteros y sin funciones de prueba | sin daño | compila y llega infinito o NaN a un campo en pz, pero no es una fracción y hacen falta números absurdos (más de 300 cifras o 400 decimales) |
| B63 | sin # numeros: Decimal con media pieza | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.5, que trae decimales |
| B64 | dias entera: dos fechas guardadas en campos, una con decimales | no compila / lo rechaza | XU07: «d» se cuenta de uno en uno, en dias, y recibe «.fin», que puede traer decimales |
| B65 | posiciones de una figura leidas de vuelta | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe el dato 1 de «Rect», que puede traer decimales |
| B66 | un parametro con el nombre de una constante entera | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B67 | un nombre local con el nombre de una constante entera | no compila / lo rechaza | XU04, XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B68 | un recorrido con el nombre de una constante entera | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B69 | constante que llama a una funcion | no compila / lo rechaza | XU07: el resultado de «media» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B70 | lista de Resultado en pz con ok partido | no compila / lo rechaza | XU07: el resultado de «hechos» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B71 | parametro Resultado[Flotante pz] que recibe ok sin unidad | no compila / lo rechaza | XU07: «r» de «abre» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B72 | campo Resultado[Flotante pz] con ok partido | no compila / lo rechaza | XU07: «r» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B73 | caso con lista en pz que recibe decimales | no compila / lo rechaza | XU07: el dato 1 de «Lote» se cuenta de uno en uno, en pz, y recibe 1.5, que trae decimales |
| B74 | funcion que devuelve Lista[Lista[Flotante pz]] | no compila / lo rechaza | XU07: el resultado de «filas» se cuenta de uno en uno, en pz, y recibe 1.5, que trae decimales |
| B75 | Resultado[Lista[Flotante pz]] desde una lista partida | no compila / lo rechaza | XU07: el resultado de «filas» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B76 | ? dentro de un recorrido | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B77 | la duracion de un dato vencido, en dias enteros, con reloj partido | no compila / lo rechaza | XU07: «d» se cuenta de uno en uno, en dias, y recibe «hace», que puede traer decimales |
| B78 | redondear enteros con decimales negativos | sin daño | redondear(1234567 pz, -3) da un entero |
| B79 | patron es Caso(2.5) y rama con lista completa | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B80 | menos unario y resta de un numero partido | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 2.5, que trae decimales |
| B81 | fraccion escrita enorme: 4503599627370496.5 menos lo mismo entero | no compila / lo rechaza | XU04: pide la unidad. Con flotante el .5 ya se había perdido al escribirlo |
| B82 | la mitad viaja en un evento que ofrece la pantalla | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe el dato 1 de «Etiqueta», que puede traer decimales |
| B83 | tarimas de unas piezas con techo (correcto, debe compilar) | sin daño | control: programa correcto, compila y da lo que debe |
| B84 | correcto: factor entero de una conversion por un entero (3 docenas escritas) | sin daño | control: programa correcto, compila y da lo que debe |
| B85 | correcto: veces entera guardada en un campo sin unidad | rechaza de más | 3 lotes de 40: `veces` no tiene unidad y no hay manera de decir que es entero salvo `techo(l.veces)` |
| B86 | correcto: piezas por motor siempre enteras, por motores enteros | sin daño | control: programa correcto, compila y da lo que debe |
| B87 | correcto: lo mismo, con el dato en un campo | rechaza de más | 4 piezas por motor por 6 motores; la guía lo dice, y pide `techo`. Con una constante (B86) sí compila |
| B88 | correcto: redondear a cero decimales | sin daño | control: programa correcto, compila y da lo que debe |
| B89 | correcto: el resto de dividir en cajas de 12 | sin daño | control: programa correcto, compila y da lo que debe |
| B90 | correcto: posicion de un recorrido por un paso | sin daño | control: programa correcto, compila y da lo que debe |
| B91 | correcto: techo dentro de un max y una lista, en una funcion sin unidades | sin daño | control: programa correcto, compila y da lo que debe |
| B92 | Decimal: un numero escrito de 17 cifras y media, en una herramienta | PASA | con Decimal, un número escrito de más de 16 cifras se revisa como si fuera flotante y su fracción no se ve. Se corre con --interprete: sin esa opción xync se cae, porque Decimal no se traduce a JavaScript |
| B93 | Decimal: media pieza a partir de dos numeros escritos largos | PASA | con Decimal, un número escrito de más de 16 cifras se revisa como si fuera flotante y su fracción no se ve. Se corre con --interprete: sin esa opción xync se cae, porque Decimal no se traduce a JavaScript |
| B94 | Decimal: decimales tan finos que como flotante no se ven | PASA | con Decimal, un número escrito de más de 16 cifras se revisa como si fuera flotante y su fracción no se ve. Se corre con --interprete: sin esa opción xync se cae, porque Decimal no se traduce a JavaScript |
| B95 | cadena de conversiones: 1 tarima = 3 cajas de 2.5 pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una conversión a pz, que puede dar una fracción |
| B96 | convertir y regresar: 5 pz a docenas y de vuelta a pz | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una conversión a docenas, que puede dar una fracción |
| B97 | convertir hacia la unidad grande y guardarla en pz con otra cuenta | no compila / lo rechaza | XU05, XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B98 | x como pz desde docenas con un numero partido | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe 0.3, que trae decimales |
| B99 | redondear enteros a -3 decimales deja basura de coma flotante | sin daño | a -3 decimales nunca salió una fracción en 3000 números |
| B100 | redondear enteros a -5 decimales deja basura de coma flotante | PASA | `redondear` de un entero se da por entero con cualquier número de decimales; con -5 o 0.5 la página da una fracción |
| B101 | archivo en millares: 1.001 y 0.07 millares, que en coma flotante dan basura | sin daño | de un archivo en millares entran 70 y 4350 exactos; 1.0005 millares se rechaza; 1.001 se rechaza por ambiguo |
| B102 | archivo en docenas: 0.29 docenas casi enteras | sin daño | los tres renglones se rechazan |
| B103 | archivo en pz: decimales que casi no se ven | sin daño | los cuatro renglones se rechazan |
| B104 | archivo en cajas de 2.5 pz | sin daño | 1 caja (2.5 pz) se rechaza y 2 cajas (5 pz) entran |
| B105 | archivo en gruesas de un tercio: factor 0.1 | sin daño | 30 y 70 entran como 3 y 7 exactos; 25 se rechaza |
| B106 | redondear un entero a medio decimal: en la pagina da 6.957 | PASA | `redondear` de un entero se da por entero con cualquier número de decimales; con -5 o 0.5 la página da una fracción. El intérprete da 7 y la página 6.957: no coinciden |
| B107 | los decimales de redondear salen de una cuenta | PASA | `redondear` de un entero se da por entero con cualquier número de decimales; con -5 o 0.5 la página da una fracción |
| B108 | redondear a -5, sin buscar: un solo numero escrito | PASA | `redondear` de un entero se da por entero con cualquier número de decimales; con -5 o 0.5 la página da una fracción |
| B109 | suelto y corto: Decimal con un numero escrito largo | PASA | con Decimal, un número escrito de más de 16 cifras se revisa como si fuera flotante y su fracción no se ve. Se corre con --interprete: sin esa opción xync se cae, porque Decimal no se traduce a JavaScript |
| B110 | suelto: la propiedad le pasa una fraccion a una funcion sin unidades que guarda en pz | avisado en la guía | la fracción la escribe la propiedad; las pruebas arman datos a mano |
| B111 | herramienta: la pagina guarda enteros y solo la prueba pasa una fraccion | avisado en la guía | la página siempre guarda enteros; la fracción solo la escribe la propiedad |
| B112 | redondear con 400 decimales: NaN | sin daño | compila y llega infinito o NaN a un campo en pz, pero no es una fracción y hacen falta números absurdos (más de 300 cifras o 400 decimales) |
| B113 | correcto: media docena escrita son 6 piezas | rechaza de más | media docena escrita son 6 piezas exactas; `0.5 docenas como pz` no compila y desde un archivo la misma media docena sí entra |
| B114 | correcto: veces como parametro sin unidad en una funcion que promete pz | sin daño | control: programa correcto, compila y da lo que debe |
| B115 | correcto: contador sin unidad del modelo por un tamano | rechaza de más | un contador `largo(..) + 1` guardado en un campo sin unidad, por 5 pz |
| B116 | mensaje: el error esta en la ultima linea de una funcion larga; el renglon que se marca es el de fn | no compila / lo rechaza | XU07 correcto, pero marca el renglón de `fn` y no el de la división |
| B117 | correcto: redondear a 6 y techo sobre pz/ud | sin daño | control: programa correcto, compila y da lo que debe |
| B118 | registro sin unidad que guarda piezas ya redondeadas | rechaza de más | el número ya pasó por `techo`, pero al guardarlo en un campo sin unidad se olvida; el mensaje no dice que basta ponerle `pz` a ese campo |
| B119 | 300 funciones en cadena | rechaza de más | 300 funciones en cadena: xync se cae con RecursionError de Python, sin código ni renglón |
| B120 | suelto y corto: ok(x) abierto con segun | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B121 | ok(x) con una division de piezas, en una herramienta | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B122 | error(x) con un numero | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B123 | el Resultado viaja como parametro y se suma a piezas | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B124 | ok(lista) abierto con segun y sumado | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B125 | lo mismo que B121 con ? en vez de segun | no compila / lo rechaza | XU07: «n» se cuenta de uno en uno, en pz, y recibe una división, que puede dar una fracción |
| B126 | Vencido(q, _) de un campo sin unidad | no compila / lo rechaza | XE02, XO01, XU07, XV05: «n» se cuenta de uno en uno, en pz, y recibe «.s», que puede traer decimales |
| B127 | ok(x) en un recorrido: lista de resultados | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |
| B128 | constante, parametro y dato de un caso en pz, todos desde un ok(x) | PASA | el nombre que abre `ok(x)` o `error(x)` en un `segun` se toma por entero sin mirar de dónde sale |

## A. Archivos

Total: 33. PASA: 3, no compila / lo rechaza: 20, sin daño: 6, avisado en la guía: 1, rechaza de más: 3.

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| A01 | fracciones que casi no se ven (24.0000000001, 0.9999999999999999) | no compila / lo rechaza | los cuatro renglones, con su motivo |
| A02 | 24,0 y 24.000 sin decir el decimal | no compila / lo rechaza | 24,0 y 24.00 entran como 24; 24.000 y 1.250 se rechazan por ambiguos |
| A03 | 1.250 con decimal=, | sin daño | entra 1250 |
| A04 | cantidades con punto de millares y decimal=. elegido por error | PASA | 1.250 se rechaza por fracción, pero 1.000 de la misma columna entra como 1 pieza |
| A05 | 24 pz, 24 piezas, ½, 5/2, 2e1, +24, 1 250 | rechaza de más | es correcto no leer ½ ni 5/2; `+24` y `1 250` se podrían leer o decir por qué no. El mensaje dice qué escribir |
| A06 | columna «Cantidad pendiente» | no compila / lo rechaza | no reconoce el encabezado y no lee nada |
| A07 | Cantidad, Recibido y Pendiente en el mismo archivo | no compila / lo rechaza | se detiene por columnas que nadie lee |
| A08 | lo mismo con ignora=Recibido | avisado en la guía | se esperan 40 aunque el archivo diga 10 recibidas; la persona confirmó la columna |
| A09 | un pedido con 20 para el martes y 20 para el jueves, misma parte | rechaza de más | pedido normal con dos entregas programadas: se rechazan los dos renglones y el mensaje no dice que se junten en uno |
| A10 | renglón de devolución con -10 | no compila / lo rechaza | se rechazan los dos y se dice |
| A11 | encabezado «Cantidad (cajas)» | no compila / lo rechaza | dice que la columna se lee en pz |
| A12 | último renglón cortado | no compila / lo rechaza | le falta una celda |
| A13 | fecha cortada: 2026-12-2 | no compila / lo rechaza | no se lee como fecha |
| A14 | conteos con 69.5, 18.0, 20,0 y 400. | rechaza de más | 69.5 fuera y 18.0 y 20,0 dentro, bien; `400.` se rechaza (menor) |
| A15 | conteos con 0.5, -0, 1,000 y 1,000,000 | sin daño | 0.5 y 1,000 fuera; -0 entra como 0 y 1,000,000 como un millón |
| A16 | 69.5 con decimal=, | no compila / lo rechaza | no se puede leer con coma |
| A17 | la misma parte dos veces, una con un espacio | no compila / lo rechaza | se rechazan las dos |
| A18 | encabezado «Conteo (docenas)» | no compila / lo rechaza | dice que se lee en pz |
| A19 | 24.5 con decimal=, | no compila / lo rechaza | ese renglón fuera, el otro dentro |
| A20 | 40.5 en un solo renglón | no compila / lo rechaza | trae decimales |
| A21 | renglón TOTAL al final | no compila / lo rechaza | «parece un total, no un registro» |
| A22 | pedido con número de posición: 45001-10 y 45001-20 | sin daño | son dos pedidos, cada uno con su cantidad |
| A23 | cifras árabes, de ancho completo, 0x18, 1_000 y 1'250 | no compila / lo rechaza | ninguna es un número |
| A24 | encabezado con espacio duro al final | sin daño | se reconoce |
| A25 | encabezado «Cantidad (miles)» con 1.5 | no compila / lo rechaza | dice que se lee en pz |
| A26 | encabezado «Cantidad (pendiente)» | no compila / lo rechaza | no se lee nada; el motivo habla de unidades, no de que hace falta el total |
| A27 | encabezado «Cantidad (por recibir, pz)» | no compila / lo rechaza | igual que A26 |
| A28 | encabezado «Cantidad [pz]» | sin daño | se reconoce |
| A29 | 1.000, 2.000 y 1.500 con decimal=. | PASA | misma causa que A04: entran 1 y 2 piezas en lugar de mil y dos mil; solo se rechaza el 1.500 |
| A30 | cantidades entre comillas y "1,500" | sin daño | 40.0 y "15" entran; "1,500" se rechaza por ambiguo |
| A31 | un conteo de 1.000 con decimal=. | PASA | misma causa que A04: el conteo queda en 1 pieza y manda sobre el que había |
| A32 | encabezado «Cantidad: pendiente» | no compila / lo rechaza | no reconoce el encabezado |
| A33 | 999999.5 y números al borde del límite | no compila / lo rechaza | los tres |

## C. Recibir por partes

Total: 34. PASA: 15, no compila / lo rechaza: 6, sin daño: 7, lo avisa la pantalla: 6.

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| C01 | archivo que dice lo que falta (30) despues de recibir 10 de 40: la herramienta espera 20 | lo avisa la pantalla | el archivo dice lo que falta y se espera de menos, pero la nota en rojo nombra el pedido |
| C02 | el mismo archivo con lo que falta, cargado dos veces: la segunda ya no avisa | PASA | el aviso sale una sola vez: con el segundo archivo igual ya no se dice, y se esperan 20 cuando faltan 30 |
| C03 | sigue de C02: al recibir 20 con «falta mas» el pedido se cierra y las ultimas 10 ya no se pueden recibir | PASA | misma causa que C02: el pedido se cierra solo con «falta más», la bitácora dice «como dijo el proveedor» y las últimas 10 no se pueden recibir |
| C04 | el pedido se amplio a 50 y el archivo dice lo que falta: 40, igual que el total de antes | PASA | el aviso compara con la última cantidad; si lo que falta coincide con el total anterior no avisa. Caso raro |
| C05 | archivo de un solo renglon que baja el pedido a lo que ya se recibio (10): no entra nada y se siguen esperando 30 | PASA | si ningún renglón queda por entrar se conserva la tabla vieja entera, también el pedido que el archivo dio por completo; el aviso se borra con cualquier clic |
| C06 | lo mismo que C05 con otro pedido en el archivo: ahi si se quita | sin daño | control de C05: con otro renglón en el archivo el pedido sí deja de esperar. El mismo dato da dos resultados según lo demás del archivo |
| C07 | el pedido vuelve en minusculas: la bitacora le enseña a quien cuenta cuanto dijo el proveedor | PASA | la bitácora se tapa comparando el pedido letra por letra (PC-701 no es pc-701), y quien cuenta lee cuánto falta. En lo demás la herramienta usa misma_clave |
| C08 | recontar otra vez la misma parte: la bitacora enseña el conteo anterior | PASA | la bitácora solo se tapa al recibir pedidos: al recontar una parte enseña su conteo anterior |
| C09 | un pedido a medias que el archivo nuevo no trae desaparece sin aviso | PASA | el archivo reemplaza la tabla y un pedido a medias que no viene se va sin una palabra; lo que llegue ya no se puede recibir |
| C10 | piezas que llegan antes de su dia, vienen contadas en el archivo del martes y luego se reciben | PASA | «revisa que no venga ya contado» solo mira pedidos con fecha igual o anterior al conteo; el que llegó antes de su día se cuenta dos veces |
| C11 | segunda entrega ya contada en un archivo, con el resto del pedido para el jueves | PASA | misma causa que C10 con una segunda entrega: el pedido ya había empezado a llegar y su fecha es la del resto |
| C12 | un pedido que el proveedor cancelo entero no se puede cerrar | PASA | con 0 solo se cierra lo que ya se empezó; un pedido cancelado entero sigue sumando al plan hasta que otro archivo lo quite |
| C13 | pedido con dos partes: «Guardar y cerrar pedido» solo cierra una y la otra no se puede cerrar | PASA | misma causa que C12; además el botón dice «cerrar pedido» y solo cierra una parte |
| C14 | la pantalla manda a Reiniciar para cargar conteos y se pierde lo recibido a medias | PASA | el aviso manda a Reiniciar, y eso borra lo que ya se había recibido del pedido; al cargar otra vez se espera el total |
| C15 | «Guardar; falta mas» con justo lo que dijo el proveedor cierra el pedido, y las que faltan no entran | lo avisa la pantalla | el pedido se cierra aunque se dijo «falta más»; al cargar la ampliación la nota roja dice que no entró. No queda manera de recibir las 20, salvo recontar |
| C16 | deshacer y volver a recibir la misma entrega | sin daño | quedan 80: Deshacer quita la entrega y vuelve a esperar 40 |
| C17 | conteo de archivo del mismo dia despues de una entrega | no compila / lo rechaza | el conteo del mismo día no entra, y lo dice |
| C18 | archivo de llegadas a media cuenta: lo contado se guarda con otra cantidad | no compila / lo rechaza | cargar el archivo cierra la cuenta y la bitácora lo dice |
| C19 | pedido cerrado con 0 y archivo que lo trae otra vez con otra fecha y otra forma | no compila / lo rechaza | se reconoce aunque cambien mayúsculas, guion y fecha |
| C20 | orden de hoy cuya pieza sigue en un pedido a medias: dice LISTA | no compila / lo rechaza | no dice LISTA |
| C21 | liberar con lo que falta por llegar de un pedido a medias | no compila / lo rechaza | no se libera |
| C22 | la parte vencida recibe dos entregas: cada una abre un renglon o se descuenta dos veces | sin daño | dos renglones: el vencido y uno con lo recibido |
| C23 | la parte cambia de forma entre dos entregas: rd-07 | lo avisa la pantalla | «ningún producto usa: rd-07», en gris |
| C24 | bajar el pedido a menos de lo recibido y volver a subirlo | lo avisa la pantalla | la nota roja dice las dos cosas: ya se recibió y trae otra cantidad |
| C25 | deshacer dos veces: la bitacora dice dos veces «el ultimo cambio» y deja «van 10 de 40» como si valiera | sin daño | la bitácora es una historia y se puede seguir, aunque «el último cambio» no diga cuál |
| C26 | recibir un pedido mientras se recuenta esa parte: el recuento a medias entra como entrega | no compila / lo rechaza | abrir otra cuenta empieza en 0 |
| C27 | la ficha de una orden cambia con lo que dijo el proveedor mientras se cuenta | PASA | leve: de la ficha se puede deducir lo que dijo el proveedor (la falta pasa de 2 a 0 si dijo 12 en vez de 10), pero hay que hacer la cuenta |
| C28 | cantidad del pedido en 0 en el archivo, solo | PASA | misma causa que C05, con cantidad 0 (el proveedor canceló el resto) |
| C29 | cargar conteos entre dos entregas, deshacer la carga y seguir recibiendo | sin daño | quedan 85 y se esperan 25 |
| C30 | dos pedidos de la misma parte: la entrega de uno le baja al otro | sin daño | cada pedido lleva su cuenta |
| C31 | pedidos que solo cambian en un cero en medio: PC-7 y PC-07 | sin daño | no se confunden |
| C32 | el conteo viejo no borra, pero el recuento de la tabla con piezas a medio recibir | lo avisa la pantalla | la ayuda del recuadro dice «menos lo que llegó y no se ha recibido» |
| C33 | archivo con lo que falta (30) y luego llegan esas 30: la bitacora dice que sobran 10 | PASA | misma causa: llegaron 40 de 40 y la bitácora dice «el proveedor dijo 30, sobran 10» |
| C34 | un pedido a medias que el archivo trae partido en dos fechas: se rechazan los dos renglones y el pedido se deja de esperar | lo avisa la pantalla | los dos renglones se rechazan y se dice en rojo, aunque solo con el número de renglón: no dice que el pedido a medias dejó de esperarse |

## Causas distintas de los PASA, de más a menos grave

1. **`ok(x)` y `error(x)` abiertos con `segun` no se revisan** (B120 el más corto; B48, B121 a B124, B127, B128). Basta `ok(2.5)` en una función que devuelve `Resultado[Flotante, Err]` y `segun` para que 2.5 entre a un campo, un parámetro, un resultado o el dato de un caso en pz. Es código normal, no un truco. Con `?` (B125), con `Resultado[Flotante pz, Err]` (B15) y con un registro dentro del `ok` sí se detecta.
2. **Piezas contadas dos veces: el aviso «ya contado» depende de la fecha prometida** (C10; C11). Lo que llegó antes de su día, o el resto de un pedido que ya empezó a llegar, viene en el conteo del archivo y se vuelve a sumar al recibirlo, sin aviso que nombre el pedido.
3. **Un archivo que dice lo que falta y no el total se avisa una sola vez** (C02; C03, C33, y C04 cuando la cifra coincide). Después se espera de menos, el pedido se cierra solo, las últimas piezas no tienen donde entrar y la bitácora dice que sobran.
4. **Un pedido a medias desaparece sin aviso si el archivo no lo trae** (C09).
5. **Un archivo cuyos renglones ya están todos recibidos no cambia nada** (C05; C28). El pedido que el proveedor dio por completo o canceló sigue esperando, y el aviso se borra con un clic.
6. **La pantalla manda a Reiniciar y con eso se pierde lo recibido** (C14): el pedido vuelve a esperar el total.
7. **Un pedido cancelado antes de llegar no se puede cerrar** (C12; C13 con dos partes, donde el botón dice «cerrar pedido» y cierra una parte).
8. **La bitácora le enseña a quien cuenta lo que no debe ver** (C08: el conteo anterior al recontar; C07: lo que dijo el proveedor, si el pedido volvió escrito de otra forma). Son dos descuidos del mismo lugar.
9. **`redondear` de un entero con decimales negativos o partidos** (B106; B100, B107, B108). La página da 100000.00000000001 o 6.957. En B106 el intérprete y la página no coinciden.
10. **Decimal: los números escritos de más de 16 cifras se revisan como flotantes** (B109; B92 a B94).
11. **1.000 entra como 1 pieza con decimal=.** (A04; A29, A31). La persona eligió mal, pero la columna traía 1.250, que la contradice, y solo se rechaza ese renglón.
12. **La ficha de una orden deja deducir lo que dijo el proveedor mientras se cuenta** (C27). Leve.

## Rechazos de más y mensajes

- B85, B115: un número que siempre es entero (veces, un contador) no puede decirlo si no tiene unidad. Se arregla con `techo(...)`, que ahí no redondea nada.
- B118: lo ya redondeado se olvida al pasar por un campo sin unidad. El mensaje no sugiere ponerle `pz` a ese campo, que es el arreglo bueno.
- B87: piezas por motor enteras, guardadas en un campo. La guía lo dice.
- B113: `0.5 docenas como pz` son 6 y no compila; desde un archivo la guía dice que sí entra.
- B119 y B55: xync se cae con una traza de Python (300 funciones en cadena; un número de 320 cifras). B55 no es un programa razonable, pero tampoco da código ni renglón.
- A09: un pedido con dos entregas programadas de la misma parte se rechaza entero, y el mensaje no dice que se junten los renglones. Si el pedido ya iba a medias, además deja de esperarse (C34).
- A05 y A14: `+24`, `1 250` y `400.` se rechazan. Menores; el mensaje dice qué escribir.
- Renglón: cuando lo que falla es el resultado de una función, XU07 marca la línea de `fn` y no la expresión (B15, B33, B70, B74, B75, B116). En una función larga hay que buscarla. En lo demás señala el lugar correcto.
