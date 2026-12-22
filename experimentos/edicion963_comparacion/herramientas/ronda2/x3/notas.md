# Notas

## Cómo se prueba

- `leer_tarimas(renglones)`, `leer_pesadas(hoy, renglones)`, `leer_tarifas(hoy, renglones)`.
- `./verificar.sh` corre las propiedades (52 antes del cambio de reglas). Aparte comparé la herramienta, traducida a JavaScript, con otra versión de las reglas escrita sin Xyn: 5 corridas de 180,000 acciones al azar, sin diferencias. Ese programa no se entrega.

## Decisiones donde la especificación deja algo abierto

1. **Un renglón rechazado cuenta como que no vino (R10).** Si en la segunda carga el renglón de una tarima no entra, esa tarima sale de la lista y de su camión, y el renglón se dice. Conviene confirmarlo: si ya está arriba del camión físico, hay que volver a cargarla.
2. **Una tarima que se fue y regresa llega sin pesar.** La clave puede ser de otra tarima. Si solo cambió de destino, conserva su pesada.
3. **Columnas de más detienen la carga** (por ejemplo `Tara`), con un rechazo en el renglón 1. Podrían cambiar lo que dice el peso. Es lo que hace el lector de Xyn.
4. **Destinos sin camión** (`Monterrey`) entran a la lista, pero no se pueden asignar. `LAREDO` se lee como `Laredo`.
5. **Claves:** no cuentan mayúsculas, espacios de más ni tipo de guion. `0004` y `4` son la misma; `T-001` y `T-1` no.
6. **Asignar al camión donde ya está, o quitar una que no tiene camión,** se rechaza: no cambia nada.
7. **Una carga de la que no entró nada** no es un cambio y deja aviso, pero sus rechazos sí se muestran. Una carga con renglones buenos, aunque todos se ignoren o sean más viejos, sí es un cambio.
8. **Deshacer** también regresa un despacho, un Reiniciar y los rechazos que se veían antes. Reiniciar cuando ya se está en el inicio no cuenta como cambio.
9. **Una cotización sin fecha** no entra, aunque venga sin costo.
10. **Fechas:** no entran años de dos cifras. Si una columna mezcla `2026-12-05` con otra forma de escribir, las que Excel pudo voltear no entran.
11. **Encabezados:** además de `Peso` y `Costo` se aceptan `Peso (kg)`, `Peso kg`, `Peso en kg`, `Peso (kgs)`, `Costo (pesos/kg)` y `Costo (pesos por kg)`. `Costo ($/kg)` no: pueden ser dólares.
12. **Redondeo:** el peso del camión se redondea a la milmillonésima de kg antes de compararlo con la capacidad, para que 3500 justos no den sobrepeso. Medio centavo sube.
13. **Un archivo con otro encabezado a la mitad** no entra completo.

## Lo que costó trabajo del lenguaje

- **La fecha futura de una tarifa.** Una `entrada` solo compara con hoy las fechas de columnas `como medido`. El costo es reportado y puede faltar, así que no hay forma de pedirlo, y el registro no trae su renglón. Hice `leer_tarifas(hoy, ...)` encima de la entrada `leer_tarifas_sin_hoy`; busca el renglón dejando en blanco uno por uno. La página usa la entrada directa: ahí la tarifa futura tampoco entra y la pantalla lo dice, pero sin número de renglón, y `resumen` no la puede listar en `rechazos`.
- **Un campo no puede vencer y faltar a la vez.** La vigencia de la tarifa se revisa a mano en `estado_tarifa`, sin la ayuda del compilador.
- **`pesos` como unidad choca con la columna `Peso`.** La unidad se llama `mxn`.
- `al` solo acepta el reloj del modelo, no un parámetro `hoy`: varias funciones reciben el modelo completo.
- Las marcas de `vencido` llegan hasta el texto del aviso y de los motivos.
- `FALLA` en una propiedad sin variables no dice qué parte falló.
- La guía no dice cómo se escribe un tabulador dentro de un texto: `\t` no sirvió, y puse el carácter.

## Cambio de reglas (cambio.md)

Ahora son 67 propiedades. Rehíce la comparación con otra versión de las reglas, con aritmética exacta. Primero encontró el error del centavo que se cuenta abajo; ya corregido, 5 corridas de 210,000 acciones salieron sin diferencias. La firma nueva es `leer_pesadas_lb(hoy, renglones)`.

Decisiones:

1. **Un camión vacío cuesta 0 solo si hay tarifa vigente.** Sin tarifa, o vencida, su costo no se sabe, como en R6. El cambio dice «cuesta 0» sin más; preferí no volver cero algo que no se sabe.
2. **Los límites en libras** son 1 y 2000 kg convertidos y redondeados hacia adentro.
3. **Una tarifa con mínimo y sin costo** sigue siendo «sin tarifa»: el mínimo solo no da un costo.
4. **El mínimo viene con su cotización.** Una más nueva sin mínimo lo quita.
5. **Tipo** no cuenta mayúsculas. Vacío o desconocido, el renglón no entra.
6. **En pantalla los pesos se ven al gramo.** El resumen y los cálculos usan el número completo.
7. **Encabezados en libras:** `lb`, `lbs`, `libra` y `libras`.

Lo que costó trabajo:

- La vigencia de un campo es una constante, no puede depender del tipo de la tarima. La pesada vence a los 7 días para el compilador, y `aguanta` revisa aparte los 2 días de la refrigerada. Eso solo funciona porque el plazo nuevo es más corto.
- Una entrada en libras pide sus límites en libras, no en kg. El primer límite que escribí dejaba pasar 2000.0000000000002 kg, y lo encontró una propiedad con cargas al azar.
- Con la unidad `lb`, el encabezado `Peso (libras)` no entraba. La unidad se llama `libras` y `lb` va como otro nombre de la columna.
- **Un error mío que las propiedades no vieron:** redondeaba el peso del camión a la millonésima de kg. Con pesadas en libras eso movía un centavo del costo (6006.63 en lugar de 6006.62). Ahora redondea a la milmillonésima y hay una propiedad con ese caso.
- **Límite que queda:** con números flotantes, un costo que queda a menos de una cienmillonésima de peso por debajo del medio centavo se redondea hacia arriba. En las corridas salió de 0 a 3 veces por cada 210,000 acciones.
