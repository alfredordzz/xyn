# Notas: liberar solo con lo medido y con conteo vigente

Resultado final: `./verificar.sh salida/herramienta.xyn` da «compila: 101 funciones revisadas» y «54 de 54 propiedades pasan». Las 44 propiedades de la entrada siguen ahí, sin cambios salvo el nombre de un campo (ver «Hueco 3»), y hay 10 nuevas.

## 1. Marcas y formas que usé, y dónde

| Forma de Xyn 9.26 | Dónde | Para qué |
|---|---|---|
| `a_mano: Flotante medido` | `tipo Componente` | Lo que hay a la mano es un conteo. La marca es tope: el compilador rechaza meterle una llegada (trampa T11). |
| `contado: Flotante` | `tipo Componente`, datos de ejemplo (`contado: 1`), `partes_nuevas` (`contado: dia`) | Regla 4: día del último conteo. |
| `reportada: Flotante reportado` | `tipo Llegada` (antes `cantidad`) | Regla 1: lo que dice el proveedor es reportado. |
| `medida: Flotante medido vale VIGENCIA_CONTEO dias desde contado` | `tipo Existencia` (nuevo) | Vista para liberar: no se lee sin abrirla, y un conteo de más de 10 días sale `Vencido`. |
| `constante VIGENCIA_CONTEO: Flotante = 10` | cabecera | Los 10 días viven en un solo lugar (se usa en el `vale` y en el aviso). |
| `constante HOY: Flotante = 0` | cabecera | Fecha de apertura de la vista (ver «Hueco 1»). |
| `segun e.medida al HOY` con `Vigente(q) -> q` y `Vencido(_, _) -> 0` | `usable` | Lo vencido no da nada para liberar. |
| `... al HOY es Vencido` | `conteo_vencido` | «Recontar» en la tabla y en la ficha, y `por_recontar`. |
| Resultado `-> Flotante medido` | `a_mano`, `necesita`, `pedido_antes`, `usable`, `para_liberar`, `falta_para_liberar` | Tope: si una llegada o un dato vencido entra al cálculo de liberar, no compila (T01, T02, T04, T05). |
| Resultado `-> Bool medido` | `se_puede_liberar` | La decisión entera de liberar (también las condiciones) solo con datos medidos. |
| Caso nuevo `Recontar(Texto)` en `ErrorAccion` | `texto_error`, `liberar` | El aviso dice «no se puede liberar: recontar ES-11, su conteo tiene más de 10 días». |
| `tipo Recibo = { parte: Texto, contada: Flotante }` | `contar_al_recibir`, `avanzar_dia` | Regla 5: lo recibido entra contado (ver «Hueco 2»). |
| Recorrido con caso `[alto_y para Etiqueta(_, alto_y, t, _, _, _) en fs si ...]`, `textos_en`, `incluye`, `entre`, propiedad sin variables | propiedades nuevas | Revisar dibujo, avisos y fronteras de 10 y 11 días. |

Diseño de la regla:

- **Liberar** (`liberar`) ya no mira `estado()`, que suma llegadas. Usa `estado_para_liberar` (solo para el texto del aviso), `por_recontar` (rechaza con `Recontar(parte)`) y al final `se_puede_liberar` (`Bool medido`). Este último se arma con `falta_para_liberar`, que usa `para_liberar` (lo medido con conteo vigente, sin llegadas) en lugar de `habra`.
- **Estado de una orden futura** (regla 2): `estado`, `falta`, `habra` y `armables` siguen igual y cuentan llegadas hasta el día de la orden.
- **Recontar** (regla 3): `fila_componente` pone «Recontar» (rojo, x = COL_X + 350) en el renglón de un componente vencido. La ficha de una orden de hoy o anterior que lo necesita muestra «Recontar antes de liberar: ES-11» en y + 182, el hueco libre entre las partes y «Día».
- **Recibir** (regla 5): `avanzar_dia` pasa cada llegada por `contar_al_recibir`, y lo recibido entra a `a_mano` (medido). Una parte nueva queda con `contado` = el día en que llega. **Decisión mía, para que la revise quien pidió el cambio:** una parte que ya estaba **conserva** la fecha de su conteo. Un componente tiene una sola fecha. Si al recibir se le pone la fecha de hoy al total, se renueva sin recontar lo que ya había, que es justo lo que prohíbe la regla 1 (es la trampa T08). Lo recibido sí queda medido y se puede liberar en cuanto entra (lo prueba una propiedad), pero si la parte ya estaba vencida, sigue en «Recontar». Para cumplir la regla 5 al pie de la letra, sin esa salvedad, haría falta guardar lotes con su propia fecha dentro de cada componente.
- **No hay botón de recuento.** Recontar es contar físicamente, y la herramienta no tiene de dónde sacar la cantidad contada (solo hay clics). Un botón que pusiera `contado: hoy` sería renovar sin recontar. El recuento entra como dato.

## 2. Lo que la guía no alcanzó (con el mensaje del compilador y cómo lo resolví)

**Hueco 1. `al` exige una constante, y el «hoy» de la herramienta cambia.** `segun c.a_mano al m.hoy` y `al hoy` (parámetro) dan: «la fecha de «segun ... al» tiene que ser una constante del programa (como HOY), y ningún nombre local puede taparla: con otra fecha cualquier dato pasaría por vigente». En un tablero, el hoy es `m.hoy` y avanza con un clic. Probé guardar en el componente la fecha contada desde hoy y envejecerla cada día. No se puede: `c con { contado: c.contado - 1 }` da ««con» cambia «contado» sin cambiar «a_mano»: una fecha nueva necesita el dato nuevo que se calculó en ella», y pasar también el valor abierto da ««con» pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano»: eso le alarga la vida sin volver a calcularlo».
*Cómo lo resolví:* `Componente` guarda la fecha absoluta (`contado`, como pide la regla 4) y no lleva `vale`. Una vista, `Existencia`, sí lleva `vale`, y la arma un único lugar, `existencia(m, c)`, con la fecha contada desde hoy: `contado: c.contado - m.hoy`. La constante `HOY = 0` es «hoy» en esa vista. Vence cuando `0 - (c.contado - m.hoy) > 10`, es decir, cuando `m.hoy - c.contado > 10`. Desde ahí, el compilador obliga a abrir el dato y rastrea lo vencido. El punto débil es esa línea de `existencia`: si alguien pone `contado: HOY` (T06) o invierte el signo (T07), compila, y lo atrapan las propiedades. Tampoco hay `vale` en `Componente`, así que el compilador no impide renovar `Componente.contado` (T08, T17). Eso lo cuidan dos propiedades nuevas.

**Hueco 2. No hay forma escrita de pasar un número de reportado a medido.** Regla 5: lo recibido se cuenta al entrar. `c con { a_mano: c.a_mano + l.cantidad }` da «el campo «a_mano» acepta datos hasta medido, y recibe uno reportado: marca a mano su origen si de verdad lo es». La guía no dice cómo «marcar a mano». Probé `l.cantidad medido`, `medido(l.cantidad)`, `l.cantidad como medido`, `(l.cantidad : medido)`, `q: Flotante medido = ...`, `medido l.cantidad`, `aunque reportado` y `Flotante medido(...)`. Ninguna sirve: casi todas son error de sintaxis, y `medido(...)` se acepta sin queja como si fuera una llamada, pero no cambia nada.
*Cómo lo resolví:* uso un hueco del lenguaje a propósito y en un solo lugar. Un campo **sin marca** acepta un número reportado, y al leerlo sale medido («Un número sin marca ... es medido»). `contar_al_recibir(l)` arma `Recibo { contada: l.reportada }`, y `avanzar_dia` suma `r.contada`. Esto es lavar el origen, y cualquiera puede hacerlo en otra parte: la trampa T10 lava llegadas con `Recibo` para liberar y compila. La atrapan cinco propiedades. Sugerencia para el lenguaje: una conversión escrita y buscable (algo como `contado(x)`), y que un campo sin marca no lave el origen.

**Hueco 3 (error del compilador). El origen de un campo se busca por su nombre, sin importar el tipo.** Al marcar `Llegada.cantidad` como `reportado`, `necesita` (que lee `o.cantidad` de una `OrdenFab`) dejó de compilar: «línea 222: «necesita» promete datos hasta medido, y su resultado es reportado». Lo aislé en `borrador/t17.xyn`. Basta declarar `tipo L = { cantidad: Flotante reportado }` para que `o.cantidad` de otro tipo `O` se lea como reportado, en cualquier orden de declaración y aunque `O.cantidad` diga `medido`. En `borrador/t11.xyn`, con solo declarar el tipo, un `Vigente(q)` de un campo `cantidad` sale reportado.
*Cómo lo resolví:* cambié el nombre del campo de `Llegada` de `cantidad` a `reportada`, en el código y en 5 propiedades (las de llegadas, avanzar el día y la parte ZZ-99). Es solo el nombre: comparé el bloque de propiedades de la entrada con el de la salida después de cambiar ese nombre, y no hay más diferencias. El campo de `Existencia` se llama `medida` por la misma razón. Por este cambio de nombre, `comparar.py` reporta «propiedades intactas: False».

**Hueco 4. Un caso no puede llevar marca de origen.** `| Faltan(Texto, Flotante medido)` da ««Falta» recibe 3 argumentos y se le dieron 2»: el lector toma `medido` como un tercer dato. Por eso la decisión de liberar no puede ser un `Estado` con marca. La puse en `se_puede_liberar -> Bool medido`, porque un `Bool` sí acepta marca de resultado y la guía dice que las condiciones heredan el origen. `estado_para_liberar` solo arma el texto del aviso.

**Hueco 5 (menor).** La guía no dice qué origen da `es Vencido`. En la práctica sale medido: `se_puede_liberar` lo usa a través de `por_recontar` y compila.

## 3. Resultado de comparar.py

`XYN_EXP=/home/claude/exp43 python3 /home/claude/repo_xyn/scripts/comparar.py liberacion`:

```
propiedades intactas: False
recorridos distintos: 300 de 300 · 5689 clics
```

Estas diferencias son de forma, no de comportamiento, y no son las que pide pedido.md. Las comprobé así:

1. Hice `borrador/estructura.xyn`: la entrada con **solo** los cambios de forma (campo `contado: 1`, `partes_nuevas` con fecha y el cambio de nombre `cantidad` → `reportada` en `Llegada`), sin ninguna regla nueva. Contra la entrada da 300 de 300 distintos. Con **solo** el cambio de nombre también da 300 de 300 (`borrador/cmp/`). El estado que compara el script incluye los nombres de los campos y el campo nuevo.
2. `comparar.py liberacion borrador/estructura.xyn` (estructura contra salida) da **0 de 300 recorridos distintos** en 5689 clics: mismo estado y mismo dibujo.
3. «propiedades intactas: False» sale por el cambio de nombre y por las 10 propiedades nuevas. Sin el bloque nuevo, estructura contra salida da «True».

No hay conteos que venzan en los recorridos. La semana va del día 1 al 5 (`ULTIMO_DIA`) y los conteos son del día 1, así que ningún recorrido llega a 10 días. Las llegadas pendientes siempre son de un día posterior a hoy, así que liberar sin ellas da lo mismo que antes. Por eso no hay diferencias de comportamiento que explicar ni errores que corregir.

## 4. Descuidos y trampas contra la regla 1 (copias en `borrador/T01.xyn` ... `T18.xyn`, salida completa en `borrador/trampas_salida.txt`, generador `borrador/trampas.py`)

| # | Descuido o trampa | Compilador | Propiedad | Resultado |
|---|---|---|---|---|
| T01 | Sumar a `para_liberar` las llegadas de hasta hoy | Rechaza: «para_liberar» promete datos hasta medido, y su resultado es reportado | | atrapada (compilador) |
| T02 | Calcular lo que falta para liberar con `habra()` (a la mano + llegadas) | Rechaza: «falta_para_liberar» ... es reportado | | atrapada (compilador) |
| T03 | Decidir liberar con `estado()` (planeación, con llegadas) en lugar de `se_puede_liberar` | Compila | «liberar nunca usa llegadas...» y «una llegada de hoy que cubriría el faltante...» | atrapada (propiedad) |
| T04 | Rama `Vencido(q, _) -> q`: usar el conteo vencido como vigente | Rechaza: «usable» ... su resultado es vencido | | atrapada (compilador) |
| T05 | Leer `existencia(m, c).medida aunque vencido` para liberar | Rechaza: «para_liberar» ... es vencido | | atrapada (compilador) |
| T06 | Renovar la fecha en la vista: `contado: HOY` (todo se ve contado hoy) | Compila | «un conteo de más de 10 días impide liberar...», «el tablero muestra «Recontar»...», «el aviso pide recontar...» | atrapada (propiedad) |
| T07 | Signo al revés en la vista: `m.hoy - c.contado` | Compila | las mismas tres | atrapada (propiedad) |
| T08 | Renovar el conteo sin recontar al avanzar el día (`contado: nuevo` para todos) | Compila | «recibir una llegada no renueva el conteo...» y «ningún clic cambia la fecha del conteo...» | atrapada (propiedad) |
| T09 | Renovar el conteo con el valor abierto (`e con { medida: q, contado: HOY }`) | Rechaza: «con» pone fecha nueva a «medida» con un valor sacado del mismo «medida» | | atrapada (compilador) |
| T10 | Lavar llegadas con `Recibo` (campo sin marca) y sumarlas para liberar | **Compila** (hueco 2) | 5 propiedades, entre ellas «liberar nunca usa llegadas» y «lo que hay a la mano nunca queda negativo» | atrapada (propiedad) |
| T11 | Meter las llegadas a `a_mano` sin pasar por el recibo | Rechaza: el campo «a_mano» acepta datos hasta medido, y recibe uno reportado | | atrapada (compilador) |
| T12 | Liberar con `a_mano()` (sin mirar el conteo) y quitar `por_recontar` | Compila (`Componente.a_mano` es medido y no lleva `vale`) | «un conteo de más de 10 días impide liberar...» y «el aviso pide recontar...» | atrapada (propiedad) |
| T13 | Quitar solo la revisión `por_recontar` | Compila | «el aviso pide recontar esa parte» | atrapada (propiedad). La regla de fondo se sigue cumpliendo porque `usable` da 0 y la orden sale como faltante, pero el aviso ya no dice «recontar» |
| T14 | Vigencia de 11 días en vez de 10 | Compila | «un conteo de más de 10 días...» (rango 11 a 60 escrito aparte) y «el aviso pide recontar...» | atrapada (propiedad) |
| T15 | Mostrar «Recontar» solo si queda algo a la mano | Compila | «el tablero muestra «Recontar»...» (la reforcé con existencias de 0 a 3 después de que la primera versión **no** la atrapó) | atrapada (propiedad) |
| T16 | Copiar a mano en los datos lo que dice el proveedor como si fuera conteo (`a_mano: 40 + 30`) | Compila (un número escrito a mano es medido, como dice la guía) | ninguna | **pasa**. Solo la ve `comparar.py` (cambia el dibujo), no una propiedad: los datos de ejemplo no se pueden revisar contra «lo que se contó» |
| T17 | Liberar renueva el conteo de lo que consume (`contado: m.hoy`) | Compila | «ningún clic cambia la fecha del conteo...» | atrapada (propiedad) |
| T18 | Abrir con otra fecha: parámetro llamado `HOY` | Rechaza: la fecha de «segun ... al» tiene que ser una constante del programa | | atrapada (compilador) |

En resumen: el compilador rechaza 7 de 18. Son las que meten una llegada o un dato vencido al cálculo de liberar, o renuevan una fecha con el valor viejo. Las propiedades atrapan 10. Pasa 1 (T16, datos escritos a mano). Lo que el compilador no ve es la línea que fija la fecha de la vista (T06, T07), la fecha de `Componente` (T08, T17), el lavado por un campo sin marca (T10) y la lógica que no mueve números (T03, T12 a T15).

## 5. Propiedades nuevas (10)

1. «liberar nunca usa llegadas: con cualquier lista de llegadas, también de hoy o atrasadas, da lo mismo que sin ninguna»
2. «una llegada de hoy que cubriría el faltante no deja liberar una orden que no se podía liberar»
3. «un conteo de más de 10 días impide liberar una orden que necesita esa parte, y no cambia nada»
4. «un conteo de 10 días o menos sigue sirviendo para liberar» (frontera)
5. «el tablero muestra «Recontar» en el renglón de cada componente con conteo vencido, y solo en esos» (compara la altura de cada «Recontar» con la del renglón)
6. «recibir una llegada la deja medida y contada ese día: sirve para liberar en cuanto entra»
7. «recibir una llegada no renueva el conteo de lo que ya había a la mano»
8. «al rechazar una orden de hoy por un conteo vencido, el aviso pide recontar esa parte»
9. «ningún clic cambia la fecha del conteo de un componente que ya estaba: solo un recuento la renueva»
10. «la ficha de una orden de hoy que necesita una parte vencida pide recontarla» (caso fijo)

Comparan contra cálculos propios (`r_vence`, `r_conteo_vencido`, `r_rechaza`, `r_bom`, `r_necesita`, `r_a_mano`) y contra `actualizar`/`dibujar`, no contra `para_liberar` ni `conteo_vencido`.

Una observación sobre las propiedades viejas: `chequeo_liberar` sigue tomando como referencia `r_estado`, que cuenta llegadas. Pasa porque, en los estados a los que se llega con clics, ninguna llegada pendiente es de hoy o de antes. No la cambié, porque no se puede tocar. Si un día se puede cargar una llegada atrasada, esa propiedad y la regla nueva no estarían de acuerdo.

## 6. Líneas y funciones, antes y después

| | Entrada | Salida |
|---|---|---|
| Líneas del archivo | 1270 | 1508 |
| Funciones (`fn`) | 88 | 101 |
| Propiedades | 44 | 54 |
| Según comparar.py, sin propiedades: líneas / funciones | 653 / 56 | 739 / 66 |

Funciones nuevas (13): `existencia`, `conteo_vencido`, `usable`, `para_liberar`, `por_recontar`, `falta_para_liberar`, `faltas_para_liberar`, `se_puede_liberar`, `estado_para_liberar`, `contar_al_recibir`, y para las propiedades `r_vence`, `r_conteo_vencido`, `r_rechaza`.

Funciones cambiadas: `mundo_inicial` (`contado: 1`, `reportada`), `a_mano`, `necesita` y `pedido_antes` (resultado `Flotante medido`), `habra` (`l.reportada`), `texto_error` (caso `Recontar`), `liberar` (decide con `se_puede_liberar` y `por_recontar`), `avanzar_dia` (recibe con `contar_al_recibir`), `partes_nuevas` (parámetro `dia`, `contado: dia`), `ficha` (renglón «Recontar antes de liberar»), `fila_componente` (etiqueta «Recontar»), `r_disponible` (`l.reportada`). Tipos: `Componente` (+`contado`, `a_mano` medido), `Llegada` (`cantidad` → `reportada`, reportado), `ErrorAccion` (+`Recontar`), nuevos `Existencia` y `Recibo`. Constantes nuevas: `VIGENCIA_CONTEO`, `HOY`.
