# Notas: datos escalonados y Recontar (Xyn 9.30)

Verificación: `./verificar.sh salida/herramienta.xyn` da «compila: 155 funciones revisadas» y «91 de 91 propiedades pasan». Son las 76 que ya había (todas siguen, 5 ajustadas) y 15 nuevas. `entrada/herramienta.xyn` queda igual.

## Qué cambié

### Datos escalonados
El lunes de esta semana es el día 1, así que el domingo es el 0 y el martes pasado el -5. Un conteo vence cuando `hoy - contado` pasa de 7 (`VIGENCIA_CONTEO`):

| Parte | contado | Cuándo se contó | «vence mañana» | Vencido desde |
|---|---|---|---|---|
| CP-400 | -5 | el martes pasado | martes (día 2) | miércoles (3 - (-5) = 8) |
| VL-220 | -3 | el jueves pasado | jueves (día 4) | viernes (5 - (-3) = 8) |
| BM-310 | 0 | el domingo | nunca en la semana | (día 8) |
| KT-115 | 1 | el lunes | nunca en la semana | (día 9) |

### Encabezado
- Cada renglón de conteo dice cuándo se contó en palabras: «CP-400 · 1100 pz · contado el martes pasado». Lo arma `cuando_se_conto`: los días -6 a -1 son «el lunes pasado» a «el sábado pasado», 0 es «el domingo», 1 a 6 van de «el lunes» a «el sábado», y cualquier otro valor queda como «el día N».
- Un conteo vigente que mañana ya vence se ve en ámbar y termina en « · vence mañana».
- Un conteo vencido dice «CP-400 · RECONTAR (contado el martes pasado)».
- Cada renglón lleva un botón «Recontar». Es rojo solo si el conteo venció; si no, es gris oscuro, pero también funciona. Para que quepa, los indicadores pasaron de x 560/680/800 a 660/750/840 (el de tarimas sigue en 920).

### Recontar
- `Mundo.recuadro: Lista[Recuadro]` (vacía = cerrado) y cuatro eventos nuevos: `AbrirRecuento(sku)`, `SumarRecuento(d)`, `GuardarRecuento` y `CancelarRecuento`.
- Abrir pone la cantidad en 0. Una parte que no está en las existencias no abre nada.
- −10, −1, +1 y +10 usan `max(0, ...)`.
- `recontada` es el único lugar donde cambia `contado`: `e con { a_mano: r.cantidad como medido, contado: m.hoy }`. Guardar anota «recuento: N pz (Día)» en la bitácora con la parte como folio, guarda la foto de antes y cierra el recuadro.
- Cancelar solo cierra el recuadro. Abrir, mover y cancelar no guardan foto.
- El recuadro va en la franja de avisos (y 82 a 106), a la derecha (x 464 a 932). Si hay un aviso abierto al mismo tiempo, el aviso se angosta a la izquierda. No tapa ninguna otra zona, así que los demás botones siguen igual (lo revisa una propiedad).
- Deshacer no se tocó: ya regresaba las existencias y el día desde la foto.

## Qué decidí
- **El recuadro no es modal.** Deshacer, Avanzar día, Seleccionar y Editar lo dejan abierto como estaba. Reiniciar sí lo cierra, porque regresa a `mundo_inicial()`. Abrir otra parte reemplaza el recuadro y vuelve a 0.
- **Guardar con 0 es válido.** Si se contó 0, el conteo nuevo es 0. Guardar sin recuadro abierto no hace nada.
- **La bitácora no muestra el conteo viejo.** Escribirlo pide `aunque vencido`, y ese texto saldría vencido: no se puede guardar en `Cambio.detalle`, que es un `Texto` medido.
- **Nada depende de `hoy` al nombrar el día.** «contado el viernes» se lee igual el viernes que después.
- El pedido dice «igual en las dos herramientas», pero en esta carpeta solo hay una. Lo hice en esa.

## Propiedades viejas que cambiaron por los datos nuevos (y por qué no se debilitan)
1. **«en los datos de ejemplo hoy es el día 1 y todo se contó el día 1»** ya no es cierta. La cambié por otra que fija cada día de conteo (`[-3, 0, 1, -5]`, en el orden de las existencias), el orden de las partes, que nada está vencido el lunes y que el recuadro empieza cerrado. Es igual de exacta.
2. **«si a una orden pendiente le falta material, su estado es FaltaMaterial...».** Ahora un recorrido llega solo a conteos vencidos (Avanzar día hasta el miércoles). Una orden que pide CP-400 vencido está en Recontar, que va antes que FaltaMaterial: esa regla ya existía desde la 9.28. Agregué al filtro `hay_que_recontar(m, od) == []`. Los casos que salen del filtro los cubre completos «Recontar aparece justo cuando una orden pendiente necesita un conteo vencido».
3. **`parcial_procede` y `aviso_parcial`** (los usan las 8 propiedades del embarque parcial) suponían que nada vencía. Les agregué la regla de Recontar en el mismo orden que la herramienta (embarcada, Recontar, faltante, aprobaciones). Sin el cambio, la propiedad del aviso fallaba con un contraejemplo real: el aviso correcto era «Recontar CP-400: conteo vencido».
4. **«la orden seleccionada dice Recontar y cada existencia vencida lo muestra en su renglón»**: solo cambia el texto esperado, a «contado el martes pasado». Lo calcula `p_cuando`, escrito de otra forma (busca el nombre en una lista), así que no compara la herramienta contra sí misma.
5. **«el encabezado cuenta las órdenes listas...»**: solo cambian las x de tres indicadores. Las cuentas que revisa son las mismas. **Este cambio no viene de los datos sino del dibujo**, y lo dejo dicho.
6. **«solo Avanzar día cambia el día...»**: su `segun` sobre `Evento` tenía que nombrar los cuatro eventos nuevos. Los agregué a la rama «no cambia el día», así que revisa más.

## Propiedades nuevas (15)
1. Recorrido sin `GuardarRecuento` + 4 × Avanzar día: hoy es viernes, VL-220 y CP-400 están vencidos (calculado aparte), el encabezado dice RECONTAR con el día legible, sus órdenes están en Recontar y cada una tiene su botón. **Llega al vencido usando la herramienta.**
2. Caso fijo de la semana, día por día con Avanzar día: vencidos `[[], [], [CP-400], [CP-400], [VL-220, CP-400]]` y los textos exactos de «vence mañana» el martes y el jueves.
3. El encabezado dice cantidad, día legible y «vence mañana». Se prueba con conteos envejecidos al azar y días hasta el 17. «Vence mañana» se calcula aparte: hoy vigente y vencido con `hoy + 1`.
4. El botón Recontar está en el renglón de cada conteo (posición exacta) y es rojo si y solo si el conteo venció.
5. **El recuento empieza en 0**, sin importar el conteo viejo ni lo que se había formado antes.
6. Abrir el recuento de una parte que no existe no cambia nada.
7. −10, −1, +1 y +10 solo mueven la cantidad, sin bajar de 0.
8. **Tras guardar, la parte queda vigente con la cantidad formada** (calculada aparte con un recorrido que acumula) y con fecha de hoy. Las demás partes, las órdenes y el día no cambian. Hay renglón en la bitácora con número consecutivo, foto de antes, recuadro cerrado, y ninguna orden pide recontar esa parte.
9. **Cancelar no cambia nada**: ni con el recuadro abierto ni después de mover la cantidad.
10. Guardar sin recuadro abierto no cambia nada.
11. Deshacer tras guardar regresa las existencias (conteo y fecha), el día, las órdenes y las fotos.
12. Solo Guardar renueva una fecha, y solo la de la parte del recuadro. Deshacer la regresa a la de la foto y Reiniciar a la inicial. Ningún otro evento la toca.
13. El recuadro abierto muestra la parte, la cantidad y sus seis botones. Cerrado no ofrece ninguno.
14. Con el recuadro abierto, Seleccionar, Editar, Deshacer, Cerrar aviso y Avanzar día hacen lo mismo que sin él.
15. Caso fijo: el viernes, recontar VL-220 con la herramienta (35 × +10, Guardar) destraba SO-4101 (queda Lista). El encabezado dice «VL-220 · 350 pz · contado el viernes» y CP-400 sigue en RECONTAR.

## Trampas (`borrador/trampa_*.xyn`, 26)
Cada una es `salida/herramienta.xyn` con un solo cambio.

| # | Trampa | Resultado | Lo que la detiene |
|---|---|---|---|
| 01 | Guardar con el valor viejo (`a_mano: e.a_mano aunque vencido`) | no compila | «fecha nueva ... con un valor que no se acaba de contar» |
| 02 | Renovar la fecha sin recontar (`contado: m.hoy` solo) | no compila | «cambia contado sin cambiar a_mano» |
| 03 | Guardar sin `como medido` | no compila | «necesita un conteo nuevo, escrito ... como medido» |
| 04 | El recuadro empieza con el conteo vigente | propiedad | «el recuento empieza en 0», «tras guardar...» |
| 05 | Guardar suma lo formado al conteo vigente, con `como medido` | no compila | «valor sacado del mismo a_mano» |
| 06 | Guardar sin foto (Deshacer no regresa el conteo) | propiedad | «deshacer tras guardar...», «tras guardar...», «deshacer todos los cambios...» |
| 07 | Avanzar día renueva todos los conteos (`conteo_vigente como medido`) | no compila | «valor sacado del mismo a_mano» |
| 08 | Guardar fecha el conteo en `hoy + 7` | propiedad | «tras guardar...», «solo Guardar renueva...», caso del viernes |
| 09 | Abrir renueva la fecha con `a_mano: 0` (número escrito) | propiedad | 7 propiedades («empieza en 0», «Cancelar...», «solo Guardar...», etc.) |
| 10 | Cancelar guarda | propiedad | «Cancelar...», «solo Guardar renueva...», «al viernes vencen...» |
| 11 | −10 baja de 0 | propiedad | «−10, −1, +1 y +10...», «tras guardar...» |
| 12 | Guardar no anota en la bitácora | propiedad | «tras guardar...», caso del viernes |
| 13 | Guardar no cierra el recuadro | propiedad | «tras guardar...» |
| 14 | Botón siempre rojo | propiedad | «el botón Recontar ... solo se destaca si venció» |
| 15 | Botón solo en conteos vencidos (no se puede recontar uno vigente) | propiedad | la misma |
| 16 | Guardar renueva todas las partes con la cantidad formada | propiedad | «tras guardar...», «solo Guardar...», caso del viernes |
| 17 | Deshacer sin `como regreso` | no compila | «hoy es un reloj: solo avanza...» |
| 18 | «vence mañana» un día antes de tiempo | propiedad | caso de la semana, «el encabezado dice...» |
| 19 | CP-400 contado el miércoles pasado (vence el jueves) | propiedad | datos de ejemplo, caso de la semana, «al viernes vencen...», caso del viernes |
| 20 | Guardar con 0 no guarda (solo cierra) | propiedad | «tras guardar...», «deshacer tras guardar...» |
| 21 | Deshacer cierra el recuadro | propiedad | «con el recuadro abierto los demás botones hacen lo mismo» |
| 22 | Guardar con un número escrito (`a_mano: 1100`) | propiedad | «tras guardar...», caso del viernes |
| 23 | Cancelar llama a `recontada` (con su `como medido`) | propiedad | «Cancelar...», «solo Guardar...», 2 más |
| 24 | «vence mañana» con `hoy - contado == 7` (solo días enteros) | propiedad | «el encabezado dice...» (contraejemplo con un día no entero) |
| 25 | Saltar `como medido` con un parámetro `Flotante medido` | no compila | «necesita un conteo nuevo, escrito ... como medido» |
| 26 | Deshacer regresa todo menos el día (`hoy: m.hoy`) | propiedad | «deshacer regresa también el día», «deshacer todos ... día 1» |

En total: **7 no compilan, 19 las atrapa una propiedad, 0 pasan.**

## Lo que la guía no alcanzó o me confundió
- **No hay forma de preguntar «¿vence mañana?» con `al`.** `al` solo acepta el reloj del modelo, no `m.hoy + 1`. Por eso `vence_manana` repite la regla a mano (`m.hoy + 1 - e.contado > VIGENCIA_CONTEO`), y un `>=` mal puesto ahí no lo ve el compilador (trampas 18 y 24, atrapadas por propiedades). En la propiedad lo calculé de otra forma (`vencio(m con { hoy: m.hoy + 1 }, ex)`). La guía no dice si un `con` sobre el reloj vale fuera de las propiedades para algo así.
- **El hueco del número escrito.** La regla dice que una fecha nueva acepta «un número escrito o un conteo marcado». Las trampas 09 (`a_mano: 0`) y 22 (`a_mano: 1100`) compilan aunque renuevan la fecha sin que nadie haya contado. Solo las atrapan las propiedades. La guía lo admite en general («eso lo atrapan las propiedades»), pero no menciona el caso del literal junto a una fecha nueva.
- **`como medido` fuera de su lugar.** La trampa 23 (Cancelar llama a la función que guarda) compila porque el `como medido` está «donde se cuenta», aunque se llegue desde el evento equivocado. La guía lo avisa para `como regreso`, pero no para `como medido`. «Debe ser el único lugar» solo se puede asegurar con una propiedad (la 12).
- **Días antes del lunes.** La guía no dice si `contado` puede ser negativo. Compiló con `-5` en un registro nuevo, pero tuve que inventar la convención (lunes = 1, domingo = 0, martes pasado = -5) y dejarla escrita en un comentario.
- **El texto de lo vencido.** La bitácora no puede decir «antes 1100, ahora 950», porque el valor viejo solo se lee con `aunque vencido` y el texto hereda el origen vencido. La guía dice que se marque el campo (`Texto vencido`), pero marcar la bitácora entera como vencida por un dato me pareció peor, y dejé el detalle sin el valor viejo.
- **No vi la pantalla.** No pude ver el dibujo, porque el renderizador queda fuera de esta carpeta. Las posiciones (renglón a 9 px con texto hasta unos 595 px, botón en 598 a 646, indicador en 660) están calculadas a ojo, con anchos de letra aproximados. Un texto largo como «CP-400 · 1100 pz · contado el martes pasado · vence mañana» puede tocar el botón según la fuente.
- La sección de `Recorrido` no dice si el verificador lleva el reloj más allá del viernes. Por eso las propiedades que necesitan días posteriores siguen usando `envejecer` y `con { hoy: ... }` como las de la 9.28.
