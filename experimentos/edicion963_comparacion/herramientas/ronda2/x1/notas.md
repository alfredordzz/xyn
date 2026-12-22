# Notas

## Decisiones donde la especificación deja algo abierto

- **Tarima con destino sin camión** (por ejemplo Monterrey): entra, porque el dato se lee bien, pero ningún camión la acepta y la pantalla lo dice.
- **Claves escritas distinto** («t1», «T1 », «T-1» con otro guion): son la misma tarima, al leer y al capturar. «laredo» se guarda como «Laredo».
- **Columna que la herramienta no lee** («Notas»): no entra nada del archivo. Es lo que hace el lector de Xyn, y puede cambiar lo que dicen las otras columnas.
- **Unidad dentro de la celda** («850 kg», «$3.5»): ese renglón no entra.
- **Renglón rechazado de una tarima que ya estaba:** la tarima sale de la lista y de su camión, porque la lista queda con lo que sí entró. El rechazo se dice.
- **Tarima que se fue y regresa:** llega sin camión y sin pesada; hay que pesarla otra vez.
- **Archivo de tarimas con solo tarimas ya despachadas:** se leyó bien, así que reemplaza la lista: las demás salen. Se puede deshacer.
- **Archivo del que no entra nada:** no es un cambio (no se deshace) y deja aviso, pero sus rechazos sí se muestran.
- **Asignar al camión donde ya está, o quitar una que no tiene camión:** se rechaza, porque no cambia nada.
- **Reiniciar** se puede deshacer. **Deshacer** también regresa un despacho, y regresa los rechazos y las ignoradas de entonces.
- **Cotización sin costo:** el motivo es `SIN_TARIFA`, aunque tenga más de 30 días.
- **Costo de 0 pesos por kg:** es una tarifa válida, está dentro de los límites.
- **Redondeo:** la mitad sube. Antes se quita la basura del flotante (el peso a 9 decimales), para que 3500 kg justos no den sobrepeso.

## Límites que conviene saber

- `03.01.2027`, con puntos, el lector lo toma como 3 de enero, sin dudar. Con diagonales sí lo rechaza. No lo cambié.
- `Pesar` a mano existe como evento, pero la pantalla no tiene botón: Xyn solo tiene clics y los eventos de la interfaz son fijos. Un botón con un peso ya escrito ofrecería un peso que nadie midió. Mientras tanto se carga un archivo de pesadas de un renglón.
- La pantalla muestra 52 tarimas y dice cuántas no caben.

## Lo que costó trabajo del lenguaje

- Con una unidad `pesos`, el compilador cree que la columna «Peso» viene en dinero y no compila (XN01). La unidad se llama `mxn`; el encabezado «Costo (pesos/kg)» se acepta como otro nombre de la columna.
- Un dato no puede vencer y faltar a la vez (XD01), y el costo hace las dos cosas. Además, una entrada solo recibe el día de hoy si algún campo vence, y sin eso no se rechaza una cotización de mañana con su renglón. Lo resolví poniendo la vigencia en el destino cotizado. La guía no lo explica; salió probando.
- `al hoy` con un parámetro no compila: hay que pasar el modelo entero y escribir `al m.hoy`.
- El origen no se sigue por caso: aunque `DeBascula` solo lleva datos medidos, al abrir el tipo todo sale vencido. El peso con que sale un camión se calcula aparte, solo con pesadas vigentes. Quedó mejor: el compilador garantiza que no se guarda un peso vencido.
- `"\t"` no es un tabulador dentro de un texto y no avisa: hay que poner el carácter.
- Dos listas a la par no caben dentro de un segundo `para`.

## Cómo se probó

- 28 propiedades en `herramienta.xyn`, también con 2000 casos y con el intérprete.
- Aparte, un modelo de las reglas escrito en JavaScript, con enteros, comparó `resumen` tras cada paso en 12,000 recorridos al azar, sin diferencias. Los dos los escribí yo, así que comparten mi lectura de la especificación. No se entrega.
- Ocho cambios a propósito en las reglas (vigencias, fronteras, posiciones): las propiedades detectaron los ocho.

# Cambio de reglas (C1, C2, C3)

## Decisiones

- **Vigencia de la refrigerada:** Xyn pide una sola vigencia por dato. Se guarda la de 7 días y la refrigerada se abre 5 días adelante (7 - 5 = 2). Se decide con el tipo que la tarima tiene hoy, así que cambiar de tipo no toca la pesada. Si cambia `VIGENCIA_PESADA`, hay que cambiar también `ADELANTO_REFRIGERADA`.
- **Tipo vacío o desconocido:** el renglón no entra. «SECA» se lee como «seca».
- **Mínimo:** viaja con su cotización completa. Una cotización más nueva sin mínimo lo quita, y un mínimo sin costo por kg no es tarifa (`SIN_TARIFA`). Con peso desconocido, el costo no se sabe aunque haya mínimo.
- **Camión vacío:** cuesta 0 solo si hay tarifa vigente; sin ella el costo no se sabe, como antes.
- **Libras:** se guardan en kg sin redondear; la pantalla muestra hasta 5 decimales. Los límites se escriben en libras (2.2046... y 4409.2452...), porque la entrada los pide en la unidad de la columna.
- Se aceptan los encabezados «Peso (lb)», «(lbs)» y «(libras)» en la báscula de libras; en la de kg, ninguno de ellos.

## Lo que costó trabajo

- Agregar una columna obligatoria rompe todos los archivos escritos en las propiedades: hubo que cambiar cada uno.
- El nombre de la unidad decide qué encabezados se entienden. Con `lb`, «Peso (libras)» no entraba, y agregarlo como otro nombre de la columna no compila (XN01). Con la unidad llamada `libras` y los otros nombres escritos, entran todos. Lo encontró una propiedad.
- `lb` y `kg` eran nombres de variables en una propiedad: al cambiar la unidad hubo que renombrarlos.
