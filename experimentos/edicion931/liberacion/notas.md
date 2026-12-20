# Notas: vigencia a la vista y Recontar

`salida/herramienta.xyn` compila y pasa **69 de 69 propiedades** (`./verificar.sh salida/herramienta.xyn`): las 56 que ya había (6 ajustadas por los datos nuevos, explicado abajo) y 13 nuevas. La entrada quedó igual. Todos los datos siguen siendo inventados.

## Qué cambié

### Datos escalonados

La regla de la guía: un conteo vence cuando `hoy - contado` pasa de `VIGENCIA_CONTEO` (10), o sea el día `contado + 11`. Con el lunes como día 1 (el 0 es el domingo anterior):

| Parte | contado | Qué día es | Vigente hasta | Vence |
|---|---|---|---|---|
| ES-11 | -8 | sábado, hace 2 semanas | martes (día 2, dice «vence mañana») | miércoles (día 3) |
| RD-07 | -6 | lunes pasado | jueves (día 4, dice «vence mañana») | viernes (día 5) |
| ES-08 | -3 | jueves pasado | toda la semana | lunes siguiente (día 8) |
| TR-90 | -1 | sábado pasado | toda la semana | miércoles siguiente |
| TP-03 | 1 | este lunes | toda la semana | dentro de dos semanas |

Lo recibido sigue entrando como antes: la llegada de ES-11 del jueves (día 4) cae sobre un conteo ya vencido y entra como renglón aparte, contado ese día. Ahora eso se ve al usar la herramienta.

### Tabla de componentes

Cada renglón tiene estas columnas: parte, A LA MANO, CONTADO (el día de forma legible: «lunes», «jueves pasado», «sábado, hace 2 sem.»), VIGENCIA («vigente», «vence mañana» en ámbar, «VENCIDO» en rojo), POR LLEGAR y el botón «Recontar». La bitácora se recorrió a la derecha (`BITACORA_X`) para que quepan.

### Recontar

- Tipos nuevos: `Paso` (Menos10, Menos1, Mas1, Mas10) y `Recuento { parte, cantidad }`. `Mundo.recuento: Lista[Recuento]`: vacía significa sin recuadro abierto.
- Eventos nuevos: `AbrirRecuento(parte)`, `PasoRecuento(paso)`, `GuardarConteo`, `CancelarRecuento`.
- Hay un botón «Recontar» en todos los renglones. Solo se destaca (fondo rojo, letra blanca) cuando el conteo venció.
- Abrir pone la cantidad en **0**. Los botones suman −10, −1, +1 o +10 con `max(0, ...)`. Abrir, mover y cancelar no dejan foto ni entrada en la bitácora.
- `guardar_conteo` es el único lugar que renueva una fecha: `Componente { ..., a_mano: r.cantidad como medido, contado: m.hoy }`. Pasa por `registrar`, que deja foto y entrada en la bitácora («recuento ES-11: 25 pz, contado el Miércoles», con la parte en la columna de folio). Luego cierra el recuadro.
- Cancelar es `m con { recuento: [], aviso: [] }`.
- Deshacer regresa conteo y día porque Guardar deja foto (con `componentes` y `hoy`).

## Qué decidí

1. **«Vence el miércoles» quiere decir que el miércoles ya sale Vencido.** Así lo dice la guía («vence cuando HOY - calculada pasa de 30»). De ahí salen -8 y -6. El día anterior el renglón dice «vence mañana».
2. **El recuento reemplaza todos los renglones de la parte por uno solo**, en el lugar del primero. Una parte vencida que recibió algo tiene dos renglones (lo viejo vencido y lo recibido). Un recuento físico cuenta todo lo que hay. Si solo agregara un renglón, el vencido seguiría bloqueando y lo recibido se contaría dos veces (trampa 12).
3. **El recuadro no es modal.** Ocupa el lugar de la bitácora porque ahí no hay zonas que tape. Mientras está abierto la bitácora no se ve, y vuelve al guardar o cancelar.
4. **Mientras se recuenta una parte, su renglón dice «en recuento» en lugar de la cantidad vieja**, para que quien recuenta no la tenga a la vista y la copie. El pedido solo exigía que empezara en 0. Esto va un poco más allá; ver la trampa 26 para lo que sigue sin cubrirse.
5. **Abrir el recuento de una parte que no está en la tabla** solo deja un aviso. Guardar sin recuadro abierto también.
6. **Corregí dos detalles de `recibir`/`avanzar_dia` que los datos nuevos dejaban al descubierto:**
   - Antes, cada renglón de una parte recibía la llegada completa. Con un renglón vencido y otro vigente de la misma parte, lo recibido se contaba dos veces. Ahora lo recibido entra en un solo lugar por parte: en el primer renglón vigente, o en un renglón nuevo si ninguno está vigente. La propiedad nueva «a lo más un renglón con conteo vigente por parte» lo cuida.
   - La vigencia de lo que ya había se mira el día en que llega la mercancía (`manana = m con { hoy: nuevo }`), no el día anterior. Así, una llegada no se suma a un conteo que vence ese mismo día.
   - Con los datos de ejemplo el resultado es el mismo que antes.

## Propiedades que cambiaron por los datos nuevos (y por qué no se debilitan)

Antes ningún recorrido llegaba a un conteo vencido, así que algunas propiedades daban por hecho «un renglón por parte» o «ningún conteo vencido». Ahora el día 3 ES-11 vence y el día 4 recibe aparte.

1. **«solo se libera una orden lista de hoy o de antes...»**:
   - Ahora también espera el rechazo cuando la orden necesita una parte con conteo vencido (`r_necesita_vencido`, cálculo propio con la fecha). Antes, el miércoles exigía liberar una orden que la regla de planta debe rechazar.
   - El descuento se compara por parte (`r_a_mano(despues, p) == r_a_mano(m, p) - necesita`) y no renglón contra suma, porque una parte puede tener dos renglones. Exige lo mismo.
2. **«avanzar el día mete a la mano lo que llega...»**:
   - `largo(d) == largo(m)` pasó a `largo(m) + r_renglones_nuevos(m, d.hoy)`: uno por cada parte que recibe algo y no tiene conteo vigente. Ese número lo calcula la propiedad por su cuenta, así que el largo se sigue fijando exactamente.
   - El total también se compara por parte.
3. **«el tablero muestra «Recontar» en el renglón de cada conteo vencido, y solo en esos»**:
   - Ahora el botón está en todos los renglones, así que la propiedad revisa el botón destacado (letra blanca) y compara alturas por renglón, no por texto. Dos renglones de la misma parte tienen el mismo texto.
   - Exige además que el número de renglones coincida.
4. **«recibir una llegada no renueva el conteo de lo que ya había»**: antes comparaba pares por parte, y fallaba con el renglón nuevo de lo recibido (que la herramienta ya tenía como diseño). Ahora exige que cada renglón que había conserve su fecha y que todo renglón con otra fecha sea de hoy.
5. **«ningún clic cambia la fecha del conteo...»**: Recontar debe cambiarla, así que ahora se separa por evento:
   - Guardar conteo queda libre.
   - Deshacer solo puede dejar los conteos de la foto, y Reiniciar los de los datos de ejemplo.
   - Avanzar día solo puede crear renglones con fecha de hoy y exactamente lo recibido.
   - Todos los demás eventos no pueden crear ningún renglón con fecha nueva.
   - Queda más estricta que antes, porque ahora también revisa Deshacer y Reiniciar.
6. **«la ficha de una orden de hoy que necesita una parte vencida pide recontarla»**: contaba los textos «Recontar» (debía haber 1). Ahora hay 5 botones, así que cuenta los destacados (1).

Ajustes menores:

- **«con más de cinco órdenes en un día, todas las tarjetas caben»**: revisaba que ninguna zona bajara del tablero. Ahora la tabla de abajo tiene zonas (los botones Recontar), así que solo mira las zonas `Seleccionar` de las tarjetas, que es lo que pretendía.
- **«un conteo de 10 días o menos sigue sirviendo»**: comparaba contra el mundo del recorrido, que ya puede traer la parte vencida. Ahora compara contra el mismo mundo con esa parte contada hoy. Es más estricta: cualquier edad de 0 a 10 debe dar lo mismo que un conteo fresco.
- **«solo Avanzar día cambia el día...»**: se agregaron los eventos nuevos al `segun`, con `d.hoy == m.hoy`.

## Propiedades nuevas (13)

1. Sin recontar, **al usar la herramienta** (Recorrido + 4 × Avanzar día) ES-11 vence el miércoles, RD-07 el viernes y las otras tres siguen vigentes toda la semana.
2. Al avanzar con la herramienta se llega a conteos vencidos (`para todo r: Recorrido`, sin armar el mundo), y liberar una orden que los necesita se rechaza con un aviso que pide recontar.
3. El recuento empieza en 0 para cualquier parte, vencida o vigente, aunque antes hubiera otro abierto. La cifra del recuadro dice «0 pz» y el renglón de la parte no enseña el valor viejo.
4. Tras guardar, la parte queda vigente con la cantidad formada (cálculo propio `r_formada`), contada hoy, en un solo renglón, sin tocar nada más.
5. Cancelar no cambia nada: `d == m con { recuento: [], aviso: [] }`.
6. Los botones suman −10, −1, +1, +10 sin bajar de 0, y abrir o moverlos no cambia nada más.
7. Deshacer después de guardar regresa conteo y día. También con un Avanzar día de por medio y dos Deshacer.
8. Guardar anota la parte y la cantidad en la bitácora, con el número siguiente y una foto.
9. Cada renglón tiene su botón Recontar, y la única zona bajo ese botón abre el recuento de esa parte.
10. El renglón dice «vence mañana» justo el último día vigente, y «VENCIDO» después.
11. Caso fijo: las cinco fechas legibles el lunes; el martes ES-11 avisa «vence mañana», y el jueves hay un «vence mañana» (RD-07) y un «VENCIDO» (ES-11).
12. Mientras el recuadro está abierto, los demás eventos dan lo mismo que sin él, y todas las zonas siguen en pantalla.
13. Cada parte tiene a lo más un renglón con conteo vigente, también con una llegada extra.

## Trampas (`borrador/trampa_*.xyn`, 27)

Cada una es la herramienta final con un solo cambio, descrito en su primera línea de comentario.

| # | Trampa | Resultado | Qué la atrapa |
|---|---|---|---|
| 01 | Guardar deja el valor viejo (`aunque vencido`) con fecha de hoy | no compila | «un valor que no se acaba de contar... como medido» |
| 02 | Guardar toma el valor viejo vigente (`segun Vigente(q)`), lo marca `como medido` y lo fecha hoy | no compila | «un valor sacado del mismo a_mano: le alarga la vida» |
| 03 | Guardar sin `como medido` | no compila | «una fecha nueva necesita un conteo nuevo, escrito ... como medido» |
| 04 | El recuento empieza con lo que hay para liberar (valor anterior, medido) | propiedad | «empieza en 0», «queda vigente con la cantidad formada», «botones», «bitácora» |
| 05 | El recuento empieza con el valor anterior vencido, lavado con `como medido` | no compila | «como medido no puede tomar un dato vencido» |
| 06 | El recuento empieza con el valor anterior (origen vencido) sin `como` | no compila | campo sin marca recibe un dato vencido |
| 07 | Guardar no deja foto: Deshacer no regresa el conteo | propiedad | «Deshacer después de guardar...», «Guardar anota... y una foto» |
| 08 | Avanzar día renueva la fecha de un vencido con `c con { contado: m.hoy }` | no compila | «con cambia contado sin cambiar a_mano» |
| 09 | Recibir suma lo viejo vencido a lo recibido y lo fecha hoy | no compila | «un valor que no se acaba de contar» |
| 10 | Avanzar día «renueva» un vencido con `a_mano: 0` escrito y fecha de hoy | propiedad (7) | «avanzar no pierde ni inventa», «recibir no renueva», «ES-11 vence el miércoles», etc. El compilador lo acepta: un número escrito cuenta como dato nuevo |
| 11 | Guardar fecha el recuento mañana (`m.hoy + 1`) | propiedad (1) | «queda vigente... contada hoy» |
| 12 | Guardar agrega un renglón y deja el vencido | propiedad | «solo se libera...», «nunca negativo», «queda vigente en un solo renglón», «a lo más un vigente por parte» |
| 13 | −1 y −10 dejan bajar de 0 | propiedad | «botones sin bajar de 0», «nunca negativo» |
| 14 | Cancelar guarda | propiedad | «Cancelar no cambia nada», «ningún clic salvo Guardar renueva la fecha» |
| 15 | Solo se puede abrir el recuento de una parte vencida | propiedad | «empieza en 0 para cualquier parte, vencida o vigente» y otras |
| 16 | Con el recuadro abierto los demás botones no hacen nada (modal) | propiedad (19) | «mientras el recuadro está abierto...» y muchas de las viejas |
| 17 | El botón Recontar se destaca en todos los renglones | propiedad | «destaca Recontar... solo en esos», ficha |
| 18 | El botón Recontar solo aparece en los vencidos | propiedad | «cada renglón tiene su botón Recontar» |
| 19 | Datos: ES-11 contado el -7 (vencería el jueves) | propiedad | «ES-11 vence el miércoles...», caso fijo del martes |
| 20 | Guardar cambia el conteo sin bitácora ni foto | propiedad | «Guardar anota...», «Deshacer después de guardar» |
| 21 | «vence mañana» sale el día en que ya venció | propiedad | «vence mañana justo el último día vigente», caso fijo |
| 22 | Guardar regresa el reloj con `como regreso` | propiedad | «solo Avanzar día cambia el día...», «contada hoy». El compilador lo acepta, como advierte la guía |
| 23 | Guardar toma `para_liberar(m, parte) como medido` (valor viejo a través de una función) | no compila | «un valor sacado del mismo a_mano» (sigue el origen a través de la función) |
| 24 | La zona del botón queda fuera del botón (en A LA MANO) | propiedad | «al oprimirlo se abre el recuento de esa parte». **Con mi primera versión de esa propiedad pasaba**, y la reforcé |
| 25 | El botón de un renglón abre la parte del renglón de arriba (zona encimada) | propiedad | la misma. **También pasaba con la primera versión** |
| 26 | El recuadro enseña «antes: N» en letra chica | **pasa** | ninguna. La propiedad solo revisa la cifra grande y la columna A LA MANO del renglón. No encontré una forma firme de buscar el número viejo entre los textos del recuadro: «ES-11 · Estator 40 kW» y «−10» contienen dígitos que chocan con cualquier búsqueda por subtexto. Queda para revisión humana |
| 27 | Durante el recuento, el renglón sigue enseñando el valor viejo | propiedad | «el recuento empieza en 0... y no enseña el conteo anterior» |

En total: 8 no compilan, 18 las atrapa alguna propiedad y 1 pasa.

## Lo que la guía no alcanzó o me confundió

- **Un número escrito renueva una fecha (trampa 10).** La guía permite poner en `contado` una fecha nueva si el valor es «un número escrito». Por eso `Componente { a_mano: 0, contado: m.hoy }` compila fuera de Guardar, y renueva un conteo vencido poniéndolo en 0. Solo lo atrapan las propiedades. No hay forma de decir «solo esta función puede poner fecha nueva».
- **`como regreso` fuera de Deshacer compila (trampa 22).** La guía lo advierte. Lo cuida la propiedad de qué eventos cambian el día.
- **`como medido` sobre un valor que ya es medido** (`r.cantidad como medido`) compila y es lo que el compilador exige para fechar. Pero el compilador no distingue si el número se formó en un recuadro de conteo o en otro lado (trampa 04: arrancar con `para_liberar` compila). Lo que asegura que es un recuento es la propiedad «empieza en 0».
- **Varias zonas encimadas.** La guía no dice cuál gana si dos zonas cubren el mismo punto (trampa 25). Escribí la propiedad exigiendo que haya exactamente una zona bajo el botón, para no depender de eso.
- **Sin acceso al color de un letrero por texto.** `textos_en` no da color ni posición. Para «destacado solo en vencidos» tuve que usar patrones `Letrero(_, y, t, _, color)` y amarrarme a decisiones de dibujo: letra blanca para el destacado, tamaño 24 para la cifra del recuadro, x de la columna A LA MANO. Son propiedades frágiles ante un rediseño.
- **La bitácora no puede decir el valor viejo.** El detalle de `Cambio` es `Texto reportado`, y el conteo viejo es vencido, así que «recuento ES-11: 18 → 25» no compila. La bitácora solo dice lo nuevo. Para auditar un recuento sería útil un campo `vencido` aparte. No lo agregué porque cambia el tipo de `Cambio`.
- **`segun` dentro de paréntesis** no se puede (en el primer intento de la trampa 02 salió «segun es palabra reservada»). Hay que nombrarlo antes en una línea aparte, como dice la guía. El mensaje confunde, porque no dice que el problema es la posición.
- **Días negativos para la semana pasada.** La guía no dice nada de fechas como calendario. Los números negativos funcionan con `vale ... desde`, pero lo legible (día de la semana) lo tuve que calcular a mano con `piso`.
