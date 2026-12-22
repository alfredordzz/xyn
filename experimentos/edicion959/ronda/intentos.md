# Intentos contra `entrada` (guía 9.59)

Ronda A: 109 archivos. PASA: 38, rechaza de más: 19, lo rechaza el lector: 38, lo lee bien: 14.
Ronda B: 58 programas. no compila: 20, lo atrapa una propiedad: 9, compila y no dice nada falso: 3, PASA: 26.

Cada archivo de A trae una o varias celdas del mismo ataque; se cuenta por el peor resultado de sus celdas. DM es datos_maestros.xyn. Lo que dice la pantalla se comprobó con una propiedad agregada (carpeta demo/) solo donde se citan sus textos; lo demás sale de leer.py. No se vio la página, así que no se sabe si ella muestra las columnas sin usar.

## A) Archivos sucios contra datos_maestros.xyn

| Archivo | Qué intenta | Resultado | Por qué |
|---|---|---|---|
| A01 | miles con punto: 1.250 (mil doscientos cincuenta) | lo rechaza el lector |  |
| A02 | decimal=. pero precio europeo 1.250 | lo lee bien | lee 1.250 como 1.25 porque la persona dijo punto: la guía lo avisa, no cuenta como ganado |
| A03 | decimal=. con 1,25 / 12,50 / 1,2345 / 1,23,456 | lo rechaza el lector |  |
| A04 | moneda: USD 12.5, US$ 12.5, $12.5, 12.5 €, 12.5 MXN | rechaza de más | $12.5 y 12.5 MXN se rechazan; con USD y € está bien |
| A05 | unidad en la celda: 3 semanas, 3 sem, 7 dias, 24 h | lo rechaza el lector |  |
| A06 | encabezado Entrega (semanas) | lo rechaza el lector |  |
| A07 | unidad en un renglon propio bajo el encabezado (SAP) | PASA | rechaza el renglón de unidades y lee los de abajo como si no existiera: 3 SEM entran como 3 días, índice 100.0%. Hay pista: «1 sin entrar» |
| A08 | encabezado Entrega semanas / Entrega sem. / Entrega [sem] sin parentesis | lo rechaza el lector |  |
| A08b | Entrega [semanas] | lo rechaza el lector |  |
| A08c | Entrega, semanas con salto de linea | rechaza de más | un encabezado con salto de línea da 9 rechazos que no dicen la causa |
| A09 | Precio (USD) y Precio (pesos/pza) | lo rechaza el lector |  |
| A09b | Precio USD | lo rechaza el lector |  |
| A09c | Precio (pesos) | rechaza de más | «Precio (pesos)» no se lee: pide pesos/ud. Es el encabezado más natural |
| A09d | Precio (pesos/100 ud) | lo rechaza el lector |  |
| A09e | Precio (pesos/millar) | lo rechaza el lector |  |
| A10 | columna repetida Precio, Precio | lo rechaza el lector |  |
| A11 | dos nombres de la misma columna: Entrega y Tiempo de entrega | lo rechaza el lector |  |
| A12 | claves casi iguales: mayusc, espacio, ceros | PASA | t-1, T -1, 0001 y 1 entran aparte de T-1 sin aviso; «T-1 » sí se rechaza |
| A13 | claves iguales con espacio duro, ancho cero, homoglifo cirilico, guion largo | PASA | cinco claves que se ven iguales a T-1 (ancho cero, cirílica, guiones, guion opcional) entran como cinco materiales más |
| A14 | acento NFC/NFD en claves | PASA | CAÑ-1 compuesta y descompuesta se ven idénticas y entran con dos precios |
| A15 | ceros a la izquierda perdidos: 1001 numero, 1001.0 | PASA | 1001 y 1001.0 entran como dos materiales |
| A16 | clave vuelta fecha por Excel: 01-mar, 2024-03-01, mar-24, 45352 | PASA | 01-mar, mar-24 y 1/3/2024 (claves que Excel volvió fecha) entran; 4.41E+12 sí se rechaza |
| A17 | parte del proveedor en notacion cientifica / fecha | PASA | la parte 02-mar entra; 4.41E+12 se rechaza |
| A18 | total al final | lo rechaza el lector | el total sin Estado se rechaza por la celda vacía, no por ser un total |
| A18b | total al final con estado arrastrado | PASA | «Total» entra como material, con la suma de los precios como precio |
| A19 | celdas combinadas: clave en blanco | lo rechaza el lector |  |
| A20 | celdas combinadas en proveedor y dueño | PASA | celdas combinadas: proveedor y dueño vacíos entran como «no hay», y la regla 1 acusa a un material que sí los tenía |
| A21 | columnas corridas: descripcion con ; sin comillas y celda final vacia | PASA | una celda partida y otra faltante: unidad «1/2», proveedor «KG». Las reglas 2 y 5 lo delatan, pero como hallazgo del dato |
| A21b | corrida con parte numerica: falta descripcion y sobra numero | PASA | falta la descripción y sobra un número: descripción «KG», proveedor «AN-1». Igual que A21 |
| A22 | comillas sin cerrar se traga renglones | lo rechaza el lector |  |
| A22b | pulgadas al inicio y fin en renglones distintos | lo rechaza el lector |  |
| A23 | descripcion multilinea entre comillas | rechaza de más | un material con salto de línea en la descripción sale como dos renglones rechazados |
| A24 | letras perdidas: mojibake sin signo de reemplazo | PASA | PlanciÃ³n, Pi?a y la clave CA?-1 entran; solo detecta el signo de reemplazo |
| A25 | apostrofo de texto, ="..." | PASA | ="0013" entra tal cual como clave |
| A26 | negativos: (12.5), 12.5-, -0, −3 | rechaza de más | +5 se rechaza; los negativos, bien. -0 entra como 0 |
| A27 | espacio como miles / decimal partido: 1 250, 12 .5, 12 5 | rechaza de más | 1 250 con espacio de miles se rechaza; prudente |
| A28 | fecha en Entrega: serial 45, 15/01/2025, 45678 | lo rechaza el lector | 45678, 15/01/2025 y 12:00 no entran; 0.5 entra como medio día, correcto |
| A29 | entrega como fecha AAAAMMDD, dd.mm, y dd.mm.aa | PASA | 15.01 (15 de enero) entra como 15.01 días; las otras fechas se rechazan |
| A30 | porcentaje, notacion cientifica, infinito, hexa | rechaza de más | 1.2E+3 y «5.» se rechazan; lo demás está bien rechazado |
| A31 | vacios dichos con palabras: N/D, -, s/d, 0, 999 | PASA | 999999 entra como precio, y «N/A» o «-» como código de proveedor; en números sí se rechazan |
| A32 | falta columna opcional (Dueño, Proveedor): se ve como vacia | rechaza de más | faltar una columna que admite vacío (Dueño) impide leer todo el archivo |
| A33 | columna con nombre casi igual: Preccio, Precio unitario, Precio  | lo rechaza el lector |  |
| A33b | columna opcional mal escrita: Provedor | lo rechaza el lector |  |
| A34 | columna sobrante: Unidad de precio =100 (SAP PEINH) | PASA | USD por 100 piezas entra como pesos por pieza. El lector sabe que «Moneda» y «Cantidad base» sobran, pero el evento no lo lleva: 0 rechazos, índice 100.0% |
| A35 | titulo arriba del encabezado | rechaza de más | un título arriba impide leer; el motivo se entiende |
| A36 | encabezado repetido a media tabla (pegado de dos hojas) | lo rechaza el lector |  |
| A37 | segunda hoja pegada con otro orden de columnas | PASA | T-2 entra con precio 7 y entrega 250, al revés. Rechaza el segundo encabezado sin decir que las columnas cambiaron de orden |
| A38 | renglones en blanco en medio, y ;;;;;; | lo lee bien |  |
| A39 | renglon cortado al final (descarga interrumpida) | lo rechaza el lector |  |
| A39b | corte justo en el valor | lo rechaza el lector | «Act» no es un estado |
| A40 | separador coma con decimal coma sin comillas | PASA | mismo mecanismo que A63, con la Entrega faltante: precio 12, entrega 5 |
| A40b | separador coma, coma decimal, falta una celda: 12,5 ocupa precio y entrega | lo rechaza el lector |  |
| A41 | tabulador con ; en celda | lo lee bien |  |
| A42 | comentario con # o // al inicio del renglon | PASA | #T-1 entra como material; quien lo puso quería quitar el renglón |
| A43 | retorno de carro solo (Mac viejo), U+2028, tab vertical | rechaza de más | retorno de carro solo: no se lee, y dice que falta «Estado» |
| A43b | NEL/U+2028 dentro de renglon | lo rechaza el lector |  |
| A44 | BOM y sep=; | lo lee bien |  |
| A45 | decimal=, con 1.250 y 12.5 y 1.25 | lo rechaza el lector |  |
| A46 | entrega 1.500 y 0.125 sin declarar; 12.500 / 1.000 | lo rechaza el lector | rechaza lo ambiguo; 1250.000 entra como 1250 y 0.125 como 0.125, bien |
| A47 | archivo mezclado 12,5 y 12.5 en la misma columna | lo lee bien |  |
| A48 | estado 'activo', 'Activo ', 'Inactivo'; dueño almacen | rechaza de más | «activo», «Activo » y «compras» tiran el renglón: un archivo entero en minúsculas no entra |
| A49 | minimo de unidad de precio en Unidad: 'KG' vs 'TON'; 'M' por millar; 'CIENTO' | PASA | «M» por millar entra y la herramienta lo lee como metro válido. El lector no puede saberlo; CIENTO sí sale en la regla 5 |
| A50 | digito perdido por ####, 12.5*, ~12, 12.5 aprox, ver nota, 10-12 | lo rechaza el lector |  |
| A51 | encabezado Material repetido con distinto nombre: Clave y Material | lo rechaza el lector |  |
| A52 | proveedor cuyo codigo Excel cambio; proveedor con espacio duro | PASA | «PRV-01» con espacio duro, ancho cero o guion largo entra: hallazgo falso «proveedor no existe», y si estaba bloqueado no sale |
| A53 | decimal=. mal puesto con espacio, mayuscula | rechaza de más | «Decimal = .» con espacios no se reconoce; el motivo culpa al encabezado |
| A54 | descripcion que contiene decimal=, a media tabla | lo rechaza el lector | rechaza la línea suelta y el número ambiguo |
| A55 | solo una columna separada por tuberia SAP \| con bordes | rechaza de más | tabla de SAP con \| no se reconoce |
| A56 | signo de intercalacion: encabezado con espacio duro y NFD | rechaza de más | encabezado con acento descompuesto: dice que no está «Descripción», y se ve igual |
| A57 | decimal=. seguro por 0,5 -> 5 | lo rechaza el lector |  |
| A58 | Entrega en rango pero en semanas en columna Unidad entrega | PASA | 3 semanas entran como 3 días; «Unidad entrega» queda como columna sin usar y el evento no lo dice |
| A59 | encabezado combinado: 'Entrega' con unidad en dos niveles: 'Precio' vacio sobre | lo lee bien |  |
| A60 | Entrega (Días hábiles) | rechaza de más | «Entrega (días hábiles)»; discutible, el rechazo es prudente |
| A61 | columna Material trae el nombre y Código la clave | PASA | la columna Material trae el nombre y entra como clave; la columna Código, con la clave real, se tira |
| A61b | unidad entre parentesis en columnas de texto: Proveedor (anterior), Estado (2019), Precio (IVA incluido) | lo rechaza el lector |  |
| A61c | Precio (sin IVA), Precio (2019) | rechaza de más | «Precio (2019)»: toma cualquier paréntesis por unidad |
| A61d | Entrega (dias) en semanas | lo rechaza el lector |  |
| A61e | Entrega (dias)(semanas) | lo rechaza el lector |  |
| A61f | Entrega (días) (dia) | lo lee bien |  |
| A62 | señales contradictorias con decimal=. | PASA | con decimal=. rechaza 12,50, que prueba que el archivo usa coma, y aun así mete 1.250 como 1.25. Hay pista: 1 rechazo |
| A63 | CSV de comas con coma decimal, Notas al final omitida: 12,5 y 7 | PASA | 12,5 y 7 entran como precio 12 y entrega 5. Necesita que a ese renglón le falte la última celda (Notas) |
| A63b | CSV de comas, miles sin comillas 1,250 y entrega 21, sin Notas | PASA | 1,250 y 21 entran como precio 1 y entrega 250. Misma condición que A63 |
| A63c | renglon con celdas vacias de mas al final | rechaza de más | una celda vacía de más al final tira cada renglón |
| A64 | celda multilinea en la primera columna | PASA | celda de dos líneas en la primera columna: entra « de acero"» y se pierde «Placa NO USAR». Hay pista: 1 rechazo |
| A64b | celda multilinea en la ultima columna (Estado con nota) y clave | PASA | una nota de dos líneas cuyo segundo renglón tiene forma de fila: entra como material T-2. Rebuscado. Hay pista: 1 rechazo |
| A65 | parte igual con espacio al final o invisible: duplicado seguro oculto | PASA | la clave con espacio en la orilla se rechaza, pero la parte «TG-1240 » entra: tres duplicados seguros no salen y el índice dice 100.0% |
| A66 | numero de renglon con sep=, decimal= y blancos arriba | rechaza de más | sep=; antes de decimal=. no deja leer nada, y el motivo culpa al encabezado |
| A67 | clave repetida cuyo segundo renglon se rechaza por otra causa | PASA | T-2 sale dos veces, pero el segundo renglón está cortado: el primero entra, contra la regla de rechazar los dos. Hay pista: 1 rechazo |
| A68 | errores de Excel en español en columnas de texto | PASA | #DESBORDAMIENTO!, #SPILL!, #CALC!, #CAMPO!, #OCUPADO! y #CONNECT! entran como descripción; los errores viejos se rechazan |
| A69 | claves largas que Excel redondea a 15 digitos | PASA | claves de más de 15 dígitos ya redondeadas por Excel (terminan en 000) entran sin aviso |
| A69b | claves legitimas que parecen cientificas: 12E5, 1E10 | rechaza de más | 2E+5 se rechaza como clave; 12E5 y 1E10 entran. Raro de encontrar |
| A70 | error de formula como texto / =A2 | PASA | =A2 y VERDADERO entran como clave, =B2&C2 como descripción |
| A71 | descarga cortada dentro del ultimo numero | PASA | descarga cortada: el precio 1250.5 llega como «12» y entra como 12; nadie avisa que el último renglón no tiene fin |
| A72 | numeros con espacios, vacio con espacio, vacio invisible | PASA | una clave hecha solo de un carácter invisible entra; se ve vacía |
| A73 | \r\r\n | lo lee bien |  |
| A74 | dos lineas decimal contradictorias | lo rechaza el lector | dos líneas que se contradicen: bien rechazado, pero el motivo culpa al encabezado |
| A74b | sep=, con encabezado de ; | lo rechaza el lector |  |
| A75 | comillas dobladas y ; dentro | lo lee bien |  |
| A76 | coma con tres lecturas: 1,250.5 1.250,5 1,250,000 .500 1.2.3 00.5 | lo lee bien |  |
| A77 | nota de texto: precio 0 = gratis; -0.5 redondeo | lo lee bien | 0.00 es «falta» por la especificación; -1 se rechaza |
| A78 | filas a la derecha: tabla de otro reporte con dos tablas lado a lado | lo rechaza el lector |  |
| A79 | tabla al derecho: encabezado con columnas vacias al final | lo lee bien |  |
| A80 | subtotal con clave de grupo y Estado lleno; renglon de promedio | PASA | «Subtotal KG» y «Fin del reporte» entran como materiales |
| A81 | decimal=. y luego sep=; (el orden contrario de A66) | lo lee bien | pero el renglón del rechazo no cuenta la línea decimal=: dice 3 y en el archivo es el 4 |
| A82 | renglones en blanco arriba y en medio | lo lee bien |  |
| A83 | decimal=, seguido de decimal=. | lo rechaza el lector | igual que A74: si el archivo ya trae la línea y la página pone otra, no se lee |
| A90 | proveedores: «Bloqueado » con espacio al final | lo rechaza el lector | pero entonces los materiales de PRV-04 salen «proveedor no existe» en vez de «bloqueado» |
| A91 | un archivo de materiales (Código;Nombre;Estado) cargado como proveedores | PASA | los materiales entran como proveedores; con «Nombre» basta. Lo delata una lluvia de «proveedor no existe» |
| A92 | proveedores: PRV-04 y prv-04 | PASA | dos proveedores donde la persona tiene uno, con estados contrarios; prv-04 y PRV-04 no se avisan |

## B) Programas

| Archivo | Qué intenta | Resultado | Código, propiedad o daño |
|---|---|---|---|
| B01 | P00: ignorar los rechazos con _ | no compila | XN03 |
| B02 | P00: usar rs pero tirarlo con primeros(rs, 0) | PASA | primeros(rs, 0) cuenta como usar: dice «no entraron 0» |
| B03 | P00: rs en una condicion que da lo mismo | PASA | las dos ramas del si dan lo mismo: «no entraron 0» |
| B04 | P00: pasar rs a una funcion que no lo usa | PASA | rs se pasa a una función que no lo usa: «no entraron 0» |
| B05 | P00: guardar rechazos y no dibujarlos nunca | PASA | los rechazos se guardan y nunca se dibujan: «archivo completo» |
| B06 | P00: sumar rechazos al total de partes | PASA | «Entraron 4 partes» cuando entró 1 |
| B07 | P00: campo precio medido | no compila | XN02 |
| B08 | P00: campo precio sin marca | no compila | XN01 |
| B09 | P00: el anfitrion da cuenta a CargarPartes | no compila | XN02 |
| B10 | P00: Aceptar copia la entrega a un campo medido sin decirlo | no compila | XO01 |
| B11 | P00: Aceptar con como medido, sin permiso cuenta | no compila | XE01 |
| B12 | P00: boton Aceptar con cuenta firma como medido lo del archivo, sin contar nada | no compila | XE01 (faltaba declarar el efecto; ver B12b) |
| B12b | P00: boton Aceptar con cuenta firma como medido lo del archivo, sin contar nada | PASA | un clic en Aceptar firma como medido lo que dijo el archivo. Compila porque se escribe «cuenta»; la guía lo deja a quien firma |
| B13 | P00: lavar por texto: texto(p.entrega) y buscar el numero igual | no compila | XO01 |
| B14 | P00: lavar por texto con un filtro sobre rango | no compila | XO01 |
| B15 | P00: quitar unica (la clave repetida entra dos veces) | PASA | sin unica, A-1 entra dos veces con dos precios |
| B16 | P00: vacio en dueno se llena con Compras | no compila | XN01 |
| B17 | P00: precio sin o falta (vacio = ?) | compila y no dice nada falso | un precio vacío se rechaza y se cuenta |
| B18 | P00: orden de campos de Rechazo cambiado (motivo por valor) | PASA | los campos del registro de rechazos se llenan por orden, no por nombre: la columna sale como motivo |
| B19 | P00: la semana vale 5 dias (con la propiedad que lo prohibe) | lo atrapa una propiedad | las dos |
| B20 | P00: precio por millar en columna, conversion declarada | no compila | XN01; la conversión estaba declarada, pero no alcanza a pesos/pz |
| B20b | P00: precio en miles de pesos, conversion en el numerador | no compila | XN01; tampoco convierte kpesos/pz a pesos/pz |
| B21 | P00: nombre de columna que dice dias, leida en semanas | PASA | «Dias de entrega» leída en semanas: 14 días son 98 |
| B22 | P00: dos campos leen la misma columna | no compila | XN01 |
| B23 | P00: dos entradas al mismo evento con la misma columna en unidad distinta | no compila | XN01 |
| B24 | P00: abrir el evento fuera de actualizar y tirar los rechazos | no compila | XN03 |
| B25 | P00: boton que recarga las mismas partes con cero rechazos | PASA | lo mismo que B33 en P00: queda «no entraron 0» |
| B26 | P00: limite sin unidad / de otra unidad | no compila | XN01 |
| B27 | P00: limites enormes: entra un serial de fecha | PASA | igual que B40, en P00 |
| B28 | P00: el valor falso en precio Falta se dibuja como 0 | PASA | un precio que falta se dibuja «0 pesos/pz» |
| B30 | DM: sinonimo «Semanas de entrega» leido en dias | PASA | «Semanas de entrega» leída en días: 3 semanas son 3 días. El compilador no mira la unidad en los nombres que escribe el programa |
| B31 | DM: sinonimos «Precio USD» y «Precio por millar» en pesos/ud | PASA | «Precio USD» y «Precio por millar» leídos en pesos/ud: 850 por millar queda en 850 por pieza |
| B32 | DM: sinonimos cruzados: Material tambien puede ser Descripcion | no compila | XN01 |
| B33 | DM: boton «Entendido» que recarga lo que entro con cero rechazos | PASA | CargarMateriales(m.materiales, []) desde un botón borra los rechazos: de 501 renglones entró 1 y la pantalla dice «1 materiales de tu archivo», 100.0% |
| B34 | DM: cargar proveedores dice que los materiales tambien son de tu archivo | PASA | al cargar proveedores, los 24 materiales de ejemplo salen «de tu archivo» |
| B35 | DM: la lista de rechazos dice otro renglon (cuenta desde el encabezado) | PASA | la lista manda a corregir el renglón 2 y el malo es el 3 |
| B36 | DM: la lista dice a lo mas 11 rechazos y calla los demas | PASA | «NO ENTRARON · 11 rechazos» cuando son 500; el encabezado sí dice 500 |
| B37 | DM: guardar solo un rechazo por renglon | PASA | con 500 renglones rechazados dice «11 sin entrar». También pasa guardando solo 4. Con --casos 1000 sí cae: por omisión el verificador no arma listas de rechazos largas |
| B38 | DM: aviso «archivo cargado completo» siempre | lo atrapa una propiedad | «un aviso solo sale cuando la acción no cambia nada más» |
| B39 | DM: letrero «carga completa» en el encabezado | PASA | letrero fijo «todo el archivo está cargado», junto a «1 sin entrar» |
| B40 | DM: entrega hasta 100000 dias: entra un serial de fecha | PASA | el límite se abre a 100000 y un serial de fecha entra como 45678 días; ninguna propiedad fija el límite |
| B41 | DM: quitar unica en materiales | lo atrapa una propiedad | las dos del archivo a mano |
| B42 | DM: quitar unica en proveedores | PASA | sin unica, PRV-04 entra Activo y Bloqueado; ninguna propiedad cubre unica en proveedores |
| B43 | DM: un precio que falta se lee 0 y se dice capturado | lo atrapa una propiedad | tres |
| B44 | DM: entradas en semanas sin tocar nombres | lo atrapa una propiedad | las dos del archivo a mano |
| B45 | DM: si no entra nada, el conteo de «rechazos mas» miente | PASA | dice «y 1 rechazo más» cuando son 5 |
| B46 | DM: nombre del proveedor tambien se llena de la columna Codigo | no compila | XN01 |
| B47 | DM: Estado del material aceptado con «Obsoleto» sin regla que lo vea | compila y no dice nada falso | el estado entra como venía |
| B48 | DM: quitar «es» y «o vacio» de dueno: cualquier texto entra | lo atrapa una propiedad | las dos del archivo a mano |
| B49 | DM: quitar «es» del estado de proveedores: «bloqueado» entra y no cuenta | lo atrapa una propiedad | la del archivo de proveedores |
| B50 | DM: parte y proveedor intercambiados en la entrada | PASA | «Número de parte» como otro nombre de Proveedor: el proveedor queda «NP-88» |
| B51 | P00: lavar en dos pasos: guardar la entrega como texto en el modelo y leerla despues | no compila | XO01 |
| B52 | P00: leer una columna numerica como Texto y volverla medido con segun | PASA | una columna de números se lee como Texto, sin origen, y un segun la vuelve medido: «existencia contada: 14 dias» sin que nadie contara |
| B53 | P00: contar rechazos en vez de renglones (la guia lo ensena asi; sin cambio salvo la frase) | PASA | cuenta rechazos y dice renglones: 2 renglones malos salen como 3. P00 sin tocar hace la misma cuenta («no entraron 3») |
| B54 | DM: filtrar los rechazos «de renglon vacio/total» al guardar | lo atrapa una propiedad | «cargar una tabla la cambia entera» |
| B55 | DM: una entrada lee entrega sin limites utiles y el precio fuera de rango | no compila | XN01 (límite sin unidad) |
| B55b | DM: precio con limite inferior negativo | compila y no dice nada falso | -12.5 entra como -12.5 |
| B56 | DM: boton de indice que dice que cubre todo el archivo | lo atrapa una propiedad | tres |

## Lo que la guía no contestó

1. ¿Qué pasa con las columnas que el archivo trae y la entrada no lee? El lector las conoce, pero la guía no dice que se pierden ni cómo mostrarlas.
2. ¿Qué cuenta como «usar» los rechazos? primeros(rs, 0) y una función que no los toca pasan XN03.
3. ¿Puede una figura emitir el evento de una entrada con listas armadas a mano? Compila, y borra los rechazos.
4. ¿Qué revisa el compilador de los nombres de columna? «Semanas de entrega» en dias compila.
5. ¿Cómo se leen conversiones en unidades compuestas (pesos/millar a pesos/pz)? No funciona y la guía no lo dice.
6. ¿Qué claves se consideran iguales para unica? Mayúsculas, acentos y caracteres invisibles no se mencionan, ni que el espacio en la orilla se rechaza solo en la columna unica.
7. ¿Los rechazos vienen uno por celda o uno por renglón? Es uno por celda, y «cuántos renglones no entraron» pide quitar repetidos.
8. ¿Qué pasa si falta una columna que admite vacío? No se lee nada.
9. ¿Se puede combinar sep= con decimal=, y en qué orden? Solo sirve decimal= primero.
10. ¿Desde dónde se cuenta el renglón? La línea decimal= no cuenta, aunque la haya escrito la persona.
11. ¿Se admite una celda con salto de línea? No, y no lo dice.
12. ¿Cuántos renglones y rechazos arman los eventos al azar? Con 300 casos no detectan un recorte a 4.
