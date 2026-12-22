# Notas

## Decisiones donde la especificación deja algo abierto

Lectura:

- `1,234`, `1.234` y `500,000` no entran: pueden ser miles o decimales. Aplica también cuando una de las lecturas cae fuera de los límites. `1234,5`, `1.234,5` y `1234.567` tienen una sola lectura y sí entran.
- `05/12/2026` no entra; `21/12/2026` y `12/12/2026` sí. Los años de dos cifras (`21/12/26`) y los números de serie de Excel no entran.
- Se acepta `500 kg` y `$12.50` (el signo `$` se toma como pesos). `lb`, `USD`, `US$` y lo demás no.
- No entran los ceros a la izquierda, la notación científica ni los espacios entre cifras.
- Un renglón con celdas de menos no entra, tampoco con celdas de más: `T1,Laredo,500,5` suele ser un decimal partido. Un renglón vacío se salta sin rechazo.
- Un error de Excel en cualquier columna, aunque no se use, rechaza el renglón. Una columna `Unidad` o `Moneda` también se revisa.
- Dos columnas que empiezan con `Peso` o `Costo` rechazan el archivo completo.
- Las repetidas se buscan sin ver mayúsculas ni acentos y cuentan aunque uno de los renglones esté malo. Fuera de eso, `t1` y `T1` son claves distintas, pero si `T1` ya salió, `t1` se ignora.
- El destino de un camión se reconoce sin ver mayúsculas ni acentos. Un destino sin camión (`Monterrey`) entra y la pantalla dice que nadie va ahí; no se puede asignar.

Acciones:

- Si el renglón de una tarima que ya estaba no entra y otros sí, esa tarima sale de la lista y pierde camión y pesadas. Conservarla sería usar en silencio un dato viejo. Si regresa, hay que pesarla otra vez.
- Un renglón ignorado sí se leyó. Un archivo de tarimas en que todas ya salieron reemplaza la lista y la deja sin pendientes. Se puede deshacer.
- Una carga de la que no entra nada deja aviso y dice los renglones, pero no cuenta como cambio para Deshacer. Una carga con al menos un renglón bueno siempre cuenta.
- Asignar una tarima al camión donde ya está, o quitar una sin camión, se rechaza con aviso.
- Reiniciar se puede deshacer. Deshacer también regresa un despacho.
- Deshacer regresa también los rechazos y las ignoradas que se veían antes de ese cambio.
- La fecha futura se revisa al leer y al aplicar: un archivo leído el día 2 no entra si después se deshizo ese día.
- El medio centavo sube. Las sumas son decimales exactas: 3500 kg justos salen y una fracción más no.
- Un camión vacío con tarifa vigente cuesta 0; sin tarifa, no se sabe.

## Lo que costó trabajo

- `Decimal` redondea a 28 cifras sin avisar; hubo que fijar la precisión y limitar los dígitos de entrada.
- `NFKC`, la forma común de limpiar texto, convierte `50²` en `502`. Se usa `NFC`.
- `csv` acepta comillas sin cerrar si no se pide `strict`, y aun así hay que revisar celdas de más o de menos.
- `NewType` separa las unidades, pero al operar regresa `Decimal`: hay que volver a poner el tipo a mano y mypy no revisa si la unidad es la correcta.
- mypy no deja pasar una unión a un genérico con tipos restringidos; quedaron dos funciones casi iguales.
- `float` acepta `NaN` y `bool`; se rechazan al ejecutar porque el tipo no los detiene. Comparar un `Decimal` con `NaN` truena en lugar de dar falso: lo encontró `hypothesis`, no mypy.

## Cambio de reglas (C1 a C3)

- Las libras se convierten exactas y los límites se revisan en kg: `2.2 lb` no entra y `2.21 lb` sí. `1,234` tampoco entra en libras, aunque una lectura caiga fuera de los límites.
- La unidad de la otra báscula se rechaza en el encabezado (todo el archivo) y en la celda o la columna `Unidad` (ese renglón). Un encabezado `Peso` sin unidad se toma como de la báscula cuyo lector se usó: si alguien carga el archivo equivocado, no hay cómo notarlo.
- Dos pesadas del mismo día en básculas distintas: gana la última que se cargó.
- `Tipo` vacío o distinto de `seca` y `refrigerada` rechaza el renglón. Cambiar de tipo no saca la tarima de su camión.
- El mínimo no aplica a un camión vacío: cuesta 0 si hay tarifa vigente. Sin tarifa o con tarifa vencida su costo sigue sin saberse, como en R6.
- El mínimo no reemplaza un costo que no se sabe (falta un peso o el costo por kg).
- `Minimo` acepta decir pesos o por viaje. `1,500` no entra por ambiguo; `$1,500.00` sí.
