# Notas

`herramienta.xyn` trae la herramienta y sus 56 propiedades. `leer_pesadas`, `leer_pesadas_lb` y `leer_tarifas` reciben primero el día de hoy: `leer_tarifas(hoy, renglones)`.

## Lo que la especificación deja abierto

- **Destinos.** Solo se aceptan Laredo y Saltillo, sin contar mayúsculas. Un renglón con otro destino no entra y se dice.
- **Columnas de más.** El lector de Xyn detiene el archivo completo (renglón 1), porque una columna que nadie lee puede cambiar lo que dicen las otras.
- **Unidades en el encabezado.** Pasan `Peso (kg)`, `Costo (pesos/kg)`, `Costo (pesos por kg)` y `Costo (mxn/kg)`. `Costo ($/kg)` no: puede ser en dólares.
- **Números de dos lecturas.** `1,250` y `1.250` no entran, aunque otro renglón use claramente un decimal.
- **Claves casi iguales** (mayúsculas, espacios, tipo de guion, ceros a la izquierda de un número) son la misma tarima.
- **Repetidas.** Si una de las dos además trae un error, tampoco entra la otra.
- **Tarima de la lista que llega con un renglón rechazado.** Sale de la lista y de su camión: su dato de hoy no se sabe. El renglón queda en `rechazos`.
- **Tarima que sale de la lista y vuelve después.** Regresa sin pesada: hay que pesarla otra vez.
- **Carga en la que no entra nada.** No cambia nada, deja aviso y no se deshace, pero `rechazos` e `ignoradas` sí son los de ese archivo.
- **Carga de pesadas o tarifas donde todo se ignora o es más viejo.** Igual: no es un cambio y el aviso lo dice. Si solo una parte es más vieja, la carga se hace y la pantalla dice cuáles no entraron.
- **Archivo de tarimas donde todas ya salieron.** Reemplaza la lista: las pendientes que no vienen se van. Si no había pendientes, no es un cambio.
- **Asignar al camión donde ya está, o quitar una que no tiene camión.** Se rechaza con aviso, para que Deshacer no tenga pasos vacíos.
- **Deshacer** también regresa una salida, y regresa los rechazos e ignoradas que se veían antes. **Reiniciar** borra la historia: no se deshace.
- **Cotización más nueva sin costo.** El motivo es `SIN_TARIFA`, aunque tenga más de 30 días.
- **Archivo leído con un día posterior al de la herramienta.** Se rechaza completo.
- **Redondeo.** Medio centavo sube. Antes de comparar con la capacidad se quita la basura de sumar flotantes (sexto decimal de kg).
- **Pantalla.** Para pesar con clics se teclea el peso con botones. Eso agrega tres eventos que no son cambios: `Teclear`, `BorrarCaptura` y `OtraPagina`.

## Lo que costó trabajo

- **Un campo no puede vencer y faltar a la vez**, y la tarifa necesita las dos cosas. El costo quedó `o falta` y lo que vence es el destino de la cotización. Funciona, y así el lector recibe el día y rechaza fechas futuras, pero no es natural.
- **La marca `vencido` se extiende por la condición.** Buscar una tarifa comparando su destino volvía vencido el costo vigente. Hubo que separar `tarifa_vigente` de `tarifa_vencida`.
- **Choque de nombres de campo.** `Declarada.peso` daba XV01 («recibe uno vencido») sin que le llegara nada vencido. Se quitó al llamarlo `declarado`. Parece que el origen se mezcla entre campos del mismo nombre en registros distintos; el mensaje no lo sugiere.
- **La unidad `pesos` choca con la columna «Peso»** (XN01), así que la moneda se llama `mxn`.
- **La cuenta del costo está dos veces** (al planear y al salir), porque una función no puede dar vencido en un caso y vigente en otro. Una propiedad revisa que coincidan.
- `redondear(1.005, 2)` da 1: hay que quitar la basura en centavos antes de redondear.
- Menores: un texto no acepta `\"` ni `\t`, y un recorrido solo lleva dos `para`. La guía no dice ninguna de las dos cosas con claridad.

## Cómo se revisó

Además de las propiedades (también con `--casos 2000` antes de agregar las tres últimas, que son casos fijos), se cambió la herramienta a propósito de 20 maneras: vigencias, comparaciones, límites, capacidades y redondeos. Cinco no las veía ninguna propiedad; se agregaron casos y ahora caen todas. No se abrió la pantalla en un navegador.

## El cambio de reglas (cambio.md)

Decisiones:

- **Camión vacío sin tarifa vigente.** Su costo sigue sin saberse (R6). Con tarifa vigente cuesta 0, aunque haya mínimo.
- **Mínimo sin costo por kg.** El destino queda `SIN_TARIFA`: el mínimo solo no alcanza para cobrar.
- **Una cotización nueva con el mínimo vacío** quita el mínimo anterior.
- **Tipo vacío o desconocido.** El renglón no entra. Una tarima que ya salió conserva el tipo con que salió.
- **Encabezados.** La báscula en libras acepta `Peso`, `Peso (lb)`, `Peso (lbs)`, `Peso (libra)` y `Peso (libras)`. `Minimo` también puede llevar acento, `(pesos)` o `(mxn)`.
- **Límites en libras.** Son 1 y 2000 kg convertidos: 2.2046226218487757 y 4409.245243697551.
- La suma de kg se redondea ahora al octavo decimal, porque una pesada en libras trae más decimales.

Lo que costó trabajo:

- **Una vigencia que depende de otro dato** no se puede declarar: `vale` lleva una sola constante. La refrigerada pregunta si la pesada valdría dentro de 5 días (7 menos 2). Si cambia la vigencia de 7 días, hay que cambiar también esos 5.
- Los límites de una entrada no aceptan otra unidad, así que 1 y 2000 kg quedaron escritos en libras a mano.
- Con la unidad `lb`, el compilador no reconoce «libras» en el encabezado; con la unidad `libras` y el alias `Peso (lb)` pasan los dos.
- Las columnas nuevas obligaron a tocar casi todos los archivos escritos en las propiedades viejas.
