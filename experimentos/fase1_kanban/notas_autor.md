# Notas: supermercado de línea con kanban en Xyn (guía 9.46)

Herramienta: `kanban/herramienta.xyn`. Al final: compila, 40 de 40 propiedades pasan.
Corrí el verificador 14 veces (8 sobre archivos de ensayo en `kanban/ensayos/`, ya borrados, y 6 sobre la herramienta).

## 1. Dónde no alcanzó la guía

1. **Un reloj en horas con datos que vencen.** La especificación cuenta el turno en horas y el conteo vale 2 horas. La guía solo explica la vigencia como `vale N dias desde fecha`, y el tipo `fecha` solo existe si declaras la unidad `dias`. Probé:
   - `Flotante fecha` sin declarar `dias`: XS01, «se esperaba '=' y llegó 'fecha'».
   - `vale VIG h desde contado`: XF01, «la vigencia se escribe "vale 30 dias desde fecha"». La palabra `dias` es parte de la sintaxis, no una unidad libre.
   - Declarar `dias` y una vigencia en `h`: XU01, «la vigencia se cuenta en dias».
   - Lo que funcionó: no declarar `dias`, dejar el reloj, `contado` y `calculado` como `Flotante` sin unidad (horas del turno) y escribir `vale VIGENCIA_CONTEO dias desde contado` con `VIGENCIA_CONTEO = 2`. La palabra «dias» ahí significa horas, y lo dice un comentario. Para el consumo, `UNA_HORA: Flotante h = 1` convierte la diferencia de horas del reloj en una duración en `h` (como `UN_DIA` en la guía). Se pierde la revisión fecha contra duración que da `fecha`.
2. **«El conteo es lo proyectado redondeado hacia abajo, medido ahora».** La especificación pide esto y Xyn no lo deja escribir: `piso(proyectado) como medido` da XO01 («"como medido" toma una estimación (supuesto)»), porque lo proyectado usa el consumo, que es una estimación. Además da XV02, porque renueva `llenos` con un valor que sale del mismo `llenos`. La guía lo explica («No se cuenta un dato vencido ni una estimación»), pero no dice cómo simular un conteo en una herramienta sin un mundo real. Lo resolví con un **anaquel simulado** (`real: Anaquel`) en cada ubicación: piezas de verdad, contenedores que de verdad vienen en camino y piezas de verdad por contenedor. Avanzar consume del anaquel lo que de verdad produjo la línea (`produccion_real`, una tabla aparte del plan con un paro en la hora 2). Contar lee el anaquel. Con el consumo bien estimado, el conteo es justo el piso de lo proyectado, y una propiedad fija lo comprueba (hora 1: A-01 da 2 y A-08 da 4).
3. **«Surtir lleva los contenedores que pide y cuentan como conteo de ahora».** Choca con la misma regla: lo que se pide es supuesto, y meterlo al anaquel (un campo medido) o contarlo da XO01. Lo resolví así: el almacén llena el anaquel hasta el máximo mirando lo que de verdad hay (`entregados`, la misma regla de la especificación aplicada al anaquel), y el conteo nuevo es el piso de lo que quedó en el anaquel. Con el consumo bien estimado es lo que pide el sistema. Una propiedad fija lo comprueba en la hora 0: A-03 recibe 4, A-05 recibe 5 y A-06 recibe 7. El aviso de la pantalla dice cuántos llegaron.
4. **`recalcula` sobre un dato que no vence.** La especificación dice que el consumo no vence: solo se recalcula. Un ensayo mostró que cambiar un campo `supuesto` sin vigencia compila con `efectos: ninguno`, así que el permiso `recalcula` no protegería nada. Le puse `vale VIGENCIA_CONSUMO dias desde calculado` con 8 horas, lo que dura el turno, y entonces el compilador exige `recalcula`. Como el reloj no pasa de 8 y `calculado >= 0`, el caso vencido no ocurre. Igual lo atiendo con un estado `SinConsumo` («Recalcular consumo») porque el `segun` lo exige.
5. **Comparar un campo `o falta` entre dos mundos.** Para la propiedad «ningún evento inventa ni borra el dato» quise escribir `a.pzc == b.pzc`, y da XD01. La guía dice que el dato no entra a una lista ni a una función, pero no dice si `==` cuenta. Lo resolví comparando `x.pzc es Falta` y una función de prueba `o_pzc` que abre el campo y da `[k]` o `[]`. En cambio, comparar registros completos que llevan el campo (`d.ubicaciones == m.ubicaciones`) sí compila.
6. No hay operador de módulo para acomodar las 8 tarjetas en 2 renglones de 4. Usé `fila = si k < 4 entonces 0 sino 1` y `col = k - 4 * fila`.

## 2. Errores del compilador que costó entender

- **XV02 con `piso(m.p.f) + 2 cont como medido`.** El mensaje dice «pone fecha nueva a "n" con un valor que no se acaba de contar». Lo que de verdad estaba mal era la precedencia: `como medido` toma solo `2 cont`, así que la suma no queda contada. La guía lo advierte en «Qué se evalúa primero», pero el mensaje no lo menciona. Se arregla con `(piso(...) + 2 cont) como medido`.
- **XF01 en `vale VIG h desde contado`.** El código XF01 es «una fecha usada como duración», pero lo que pasaba era que la sintaxis solo acepta la palabra `dias`. El texto del mensaje sí lo dice («la vigencia se escribe "vale 30 dias desde fecha"»); la explicación del código no.
- **XS01 «se esperaba '=' y llegó 'fecha'».** Dice que es sintaxis cuando lo que faltaba era declarar `dias`. Confunde.

## 3. Errores reales de mi cálculo que encontraron las propiedades

Ninguna propiedad encontró un error en la herramienta. Lo que sí encontré al repasar las propiedades, antes de que el verificador lo marcara:
- Una propiedad fija decía «A-03 a la hora 3 = -1», pero el cuerpo revisaba la hora 2. En la hora 3 el conteo de A-03 (hecho en la 0) ya venció y no hay proyectados. Corregí el título y agregué que en la hora 3 pide recontar.
- La primera propiedad tenía `a o (b y c)` en lugar de `(a o b) y c` por la precedencia de `o` y `y`. Pasaba sin revisar el estado. La corregí.

Para confirmar que las propiedades de verdad corren, agregué tres propiedades falsas en una copia. El verificador encontró contraejemplos cortos, como `r = [Seleccionar("A-04"), Contar]`.

## 4. Decisiones de diseño

Marcas de origen:
- **medido**: `llenos` (el conteo, vale 2 h desde `contado`), el máximo, el punto de reorden, las piezas por unidad (lista de materiales) y todo el anaquel simulado.
- **reportado**: `pzc` (piezas por contenedor, dato de la parte, puede faltar) y `en_camino` (lo reporta el almacén).
- **supuesto**: `consumo` (se estima con el plan, vale 8 h desde `calculado`), `plan_unidades`, y los proyectados y lo que se pide (`Proyeccion` y `Estado` llevan sus números como `supuesto`).

Lo que puede faltar y qué hace la herramienta:
- Solo `pzc` puede faltar (`o falta`). A-07, sensor de presión nuevo, empieza sin el dato.
- Si falta, `proyeccion` da `SinPiezas` y el estado es `SinDato`: no hay proyectados ni pedido. La tarjeta dice «Sin dato», «Falta pz por contenedor» y «No se calcula pedido». El detalle dice «falta (parte nueva); sin él no se calcula».
- La parte sin dato sí se puede contar, porque contar no necesita el dato. Ningún evento lo inventa ni lo borra (hay una propiedad que lo revisa).

Reglas que decidí:
- **Orden de estados:** sin dato, después conteo vencido, después consumo vencido, después urgente, reponer o en orden.
- **Urgente:** los proyectados en la siguiente vuelta (hora + 1, con el mismo conteo) quedan en 0 o abajo. Una urgente siempre pide.
- **Lo que se pide:** `max(1, piso(máximo - max(0, proyectados)))`. Si los proyectados son negativos (la línea se quedó sin material), se piden los que caben y no más del máximo.
- **El reloj** va de 0 a 8. Avanzar en la hora 8 no hace nada y lo avisa.
- **Contar** pone `llenos` = piso del anaquel, `contado` = la hora y `en_camino` = lo que de verdad sigue en camino. Lo que venía en camino llega al anaquel en la hora siguiente, así que antes de contar el sistema no lo cuenta dos veces.
- **Surtir** solo actúa si el estado pide (reponer o urgente). Si no, deja el mundo igual y lo dice.
- **Recalcular** recalcula el consumo de las 8 ubicaciones con el plan de la hora actual: 20 u/h antes de la hora 4 y 15 u/h desde la 4.
- **Deshacer** guarda fotos con hora (como reloj), ubicaciones y aviso; Seleccionar no guarda foto. **Reiniciar** vuelve al inicio y borra el historial, así que no se puede deshacer.
- **Permisos en el anfitrión:** `cuenta: Contar, Surtir`, `recalcula: Recalcular` y `regresa: Deshacer, Reiniciar`.
- **Datos iniciales:** A-04 se contó en la hora -2 y vence en la hora 1; A-01 y A-08 vencen en la 2. En la hora 0, A-03 y A-05 piden reponer y A-06 es urgente.

## 5. Datos que pueden faltar llevados fuera de su campo

Fueron 2 veces:
1. **En la herramienta**, para llevar la falta de `pzc` del cálculo a la pantalla, la convertí en casos propios: `Proyeccion.SinPiezas`, y después `Estado.SinDato`, como sugiere la guía. Cada lugar decide con su `segun`.
2. **En las propiedades**, para comparar el dato entre dos mundos (`a.pzc == b.pzc` da XD01), escribí `o_pzc(ub) -> Lista[...]`, que da `[k]` o `[]`, y además comparé las listas de `x.pzc es Falta`.

En los demás lugares (proyeccion, texto_pzc, o_estado, o_pedido y o_ahora) el campo se abre con `segun` y se usa ahí mismo.
