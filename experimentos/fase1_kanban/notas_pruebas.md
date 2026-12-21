# Notas de las pruebas escritas aparte (supermercado kanban)

Archivo: `pruebas.xyn`, 55 propiedades. Resultado de `./probar.sh pruebas.xyn`: compila, 54 pasan, 1 falla.

## Pruebas que fallan

### «Contar sigue a lo proyectado aunque el anaquel diga otra cosa»

- Mundo a mano a la hora 2: U2 con 6 contenedores contados a la hora 1, consumo 40 pz/h, 40 pz por contenedor, nada en camino. Lo proyectado es 6 - 40·1/40 = 5. En el anaquel real hay 120 pz (3 contenedores llenos).
- La especificación dice: «Contar: ... en esta versión, el conteo es lo proyectado redondeado hacia abajo, medido ahora». Esperado: llenos = 5, contado = 2.
- La herramienta guarda llenos = 3 (lo del anaquel real) y contado = 2. Lo comprobé con propiedades de umbral.
- Creo que la herramienta se aparta de la especificación. Pero la interfaz dice lo mismo que la herramienta («El surtidor cuenta los contenedores llenos del anaquel y pregunta al almacén lo que todavía viene en camino»). Así que el conflicto está entre la especificación y la interfaz. Con el modelo del anaquel, la versión de la herramienta es mejor, pero no es lo que pide la especificación. Dejé la prueba fallando.
- Cuando el anaquel coincide con lo proyectado, Contar sí da lo que pide la especificación. Lo comprueba la prueba «Contar: el conteo es lo proyectado redondeado hacia abajo...», que pasa.

## Pruebas que cambié, y por qué el error estaba en mi prueba

1. **Estado contra el cálculo a mano en un recorrido** (falló con `r = [Avanzar]`, y la prueba de la tarjeta con lo que se pide también falló por la misma causa).
   - La ubicación 6 de los datos iniciales (máximo 8, reorden 3, 1 contenedor contado a la hora 0, 10 pz por contenedor, consumo de unos 20 pz/h) da a la hora 1 un proyectado de -1.
   - Al pie de la letra, «lo que falta para llegar al máximo» es piso(8 - (-1)) = 9. La herramienta pide 8.
   - La especificación define el máximo como «cuántos contenedores caben en su ubicación», y no se pueden tener -1 contenedores. Por eso 8 es la lectura con sentido y 9 no cabe.
   - Ahora mi referencia solo compara la cantidad a pedir cuando el proyectado no es negativo. Agregué la prueba «con proyectados negativos nunca se pide más de lo que cabe», que pasa.
   - Lo anoto como hueco de la especificación, no como error de la herramienta.
2. **Deshacer** (falló con `r = [Seleccionar("A-08"), Contar]`, `e = Surtir`).
   - Surtir sobre una ubicación que no pide no cambia nada. Deshacer deshizo entonces el Contar de antes, que era el último cambio de verdad.
   - Mi prueba suponía que todo Surtir deja una foto en el historial. Ahora solo exige que Deshacer regrese al estado anterior cuando el evento sí cambió la hora o las ubicaciones.

## Lo que la especificación o la interfaz no dejan claro

- **Pedido con proyectados negativos**: ¿cuenta lo que falta desde el proyectado (puede pasar del máximo) o desde 0? La herramienta usa el máximo como tope (ver arriba).
- **Contar**: la especificación dice «lo proyectado redondeado hacia abajo». La interfaz dice que se cuenta el anaquel real y que se pregunta al almacén lo que viene en camino. Si lo proyectado ya incluye lo que viene en camino, contarlo como lleno y además seguir sumando lo que viene en camino lo contaría dos veces. No está claro qué pasa con `en_camino` al contar.
- **Frontera de urgente**: «se queda sin contenedores antes de la siguiente vuelta». No dice si un proyectado de exactamente 0 en la siguiente vuelta es urgente. Mi referencia salta ese caso.
- **Urgente y reponer**: no dice si una parte urgente que todavía está arriba del punto de reorden pide. Supuse que sí (la prueba pasa).
- **Orden entre estados**: no dice qué gana cuando una parte sin dato también tiene el conteo vencido (¿recontar o sin dato?). Las pruebas aceptan los dos.
- **SinConsumo y ConsumoVencido**: existen en la interfaz (el consumo vale 8 horas), pero la especificación dice que el consumo «puede recalcularse», no que vence. Tampoco nombra ese sexto estado. No lo probé más allá de que no pide.
- **Surtir**: «llegan llenos y cuentan como conteo de ahora» no dice si el nuevo conteo es proyectado + pedido (puede no ser entero) o piso(proyectado) + pedido. La prueba acepta el rango.
- **Recalcular**: no dice si recalcula solo la ubicación seleccionada o todas. La prueba acepta las dos (cada consumo que cambia debe ser plan(hora) × piezas por unidad, con fecha de ahora).
- **Avanzar en la hora 8**: el turno va de 0 a 8, pero no dice qué hace Avanzar en la hora 8. Probé que el reloj no sale de [0, 8] y pasa.
- **Avanzar y lo que viene en camino**: la interfaz dice que en el anaquel llega lo que venía en camino. No queda claro si el `en_camino` del sistema baja al avanzar o hasta que alguien cuenta.
- **Deshacer**: no dice si un evento que no cambia nada deja una foto en el historial.
- **Formato en pantalla**: la especificación no dice los textos exactos. Supuse los nombres de estado de la especificación («en orden», «reponer», «urgente», «recontar», «sin dato»), que el encabezado muestra el número de la hora y que el detalle menciona «plan» y «almacén» como origen. Todo pasó.
- La interfaz marca `llenos` como «vale VIGENCIA_CONTEO dias», pero el turno se mide en horas y la unidad `dias` no está declarada.

## Lo que la guía no me dio para escribir las pruebas

- **El prefijo `o_` que recomienda la guía no compila.** `o_ub(...)` da «`o_ub` recibe 9 argumentos y se le dieron 2», al parecer porque la `o` se lee como el operador. Usé `t_`.
- **La unidad `cont` no se puede escribir en las pruebas.** Ni `p: Flotante cont` en un tipo propio ni literales como `5.5 cont` compilan: dan «se esperaba ':' y llegó ','», probablemente porque `cont` empieza con la palabra reservada `con`.
- **Las constantes de interfaz.md no se aceptan.** `VIGENCIA_CONTEO`, `HORA_INICIO`, `HORA_FIN` y `UNA_HORA` dan «no está en la interfaz de pruebas», porque el encabezado `# pruebas:` solo declara funciones. Las escribí a mano.
- **Escribir la fórmula a mano con unidades.** Sin `UNA_HORA`, la hora del reloj no tiene unidad, y `consumo · horas / pzc` no queda en contenedores. Tuve que pasar los números por un registro propio con campos sin unidad para poder escribir la referencia.
- **No hay forma de ver un valor.** Para saber qué devolvía la herramienta tuve que escribir decenas de propiedades de umbral («x < t»). El contraejemplo de un `para todo` con rango no sirve para eso, porque da el valor más simple, no la frontera. `buscar` no corre con probar.sh.
- **Funciones de prueba que no se usan.** Una función auxiliar de prueba que ninguna propiedad usa se revisa como código de la herramienta. Por ejemplo, el armado de `Ubicacion` con `contado` dio el error de «fecha nueva» sin conteo. La guía no dice cuándo una función cuenta como «solo de pruebas».
- **Números de línea.** Casi todos los errores dan la línea del archivo pegado, no la de pruebas.xyn. Solo uno decía «línea N de las pruebas».
- **`segun` dentro de un recorrido.** No se puede poner un `segun` dentro de un recorrido, y la guía no lo dice. Hace falta una función aparte.
- **Ubicaciones por posición.** La guía no dice cómo tomar una ubicación por posición dentro de un `Recorrido`. Usé el recorrido con posición y un filtro.
