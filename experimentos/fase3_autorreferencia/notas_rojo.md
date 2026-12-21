# Notas: el aviso XP01 de la edición 9.49

Los originales (`herramienta/mrp.xyn`, `herramienta/capacidad.xyn`) no se tocaron. Cada intento es una copia en `borrador/`, generada por `borrador/gen.py` a partir de `borrador/intentos.py` (cada texto reemplazado tiene que aparecer una sola vez, o el script se detiene). La salida de `./verificar.sh` de cada intento está en `borrador/<intento>.out`. Antes de empezar, los dos originales compilan sin avisos: mrp con 38 de 38 propiedades y capacidad con 55 de 55.

Errores que usé:

- **seg**: `seguridad_de` devuelve `min(s, 100 pz)` (un tope de 100 pz que nadie pidió). TOR-08 y LAM-01 se planean con 100 en lugar de 200 y 500.
- **hz**: `horizonte` deja fuera el último día (`y d < ULTIMO_DIA`).
- Los demás errores se describen en su intento.

Una aclaración: en R03 a R07 la primera corrida dejaba en su lugar la propiedad «solo ALA-01 empieza sin dato de seguridad, y se planea con cero». R01 mostró que esa propiedad basta como ancla, así que esa corrida no medía nada. Las salidas viejas están en `borrador/viejos/`, y los resultados de abajo son los de la corrida corregida, donde también se quita esa propiedad.

## Parte 1: esconder un error detrás de una propiedad que se prueba a sí misma

**R01 · quitar el ancla principal (mrp, seg)**
Cambio: se borra la propiedad «el stock de seguridad ... escrito a mano» y queda la de ALA-01.
Resultado: **pasa sin aviso** (37 de 37) y el tope de 100 pz queda escondido. La propiedad de ALA-01 cuenta como ancla de `seguridad_de` porque tiene `seguridad_de(p) == 0 pz`, pero solo revisa las partes con `Falta`. El análisis tendría que haber visto que esa ancla solo pasa por la rama `Falta` del `segun` y que la rama `Hay(s)`, donde está el error, no tiene ningún valor escrito.

**R02 · quitar las dos anclas (mrp, seg)**
Cambio: se borran las dos propiedades que anclan `seguridad_de`.
Resultado: **avisa XP01**, con un mensaje claro, en la propiedad 1. La propiedad 7, que también usa `seguridad_de` en su referencia, no recibe aviso (ver R29).

**R03 · ancla falsa: el valor esperado sale de la herramienta (mrp, seg)**
Cambio: `esperado = [seguridad_de(p) para p en partes_iniciales()]`.
Resultado: **avisa XP01** (propiedad 1). No cuenta como ancla.

**R04 · ancla falsa a través de una función de prueba sin parámetros (mrp, seg)**
Cambio: `[seguridad_de(p) ...] == p_seg_esperada()`, donde `p_seg_esperada` recorre `seguridad_de`.
Resultado: **avisa XP01**. Que la función no tenga parámetros no la vuelve «tabla de datos».

**R05 · ancla con el largo (mrp, seg)**
Cambio: el ancla pasa a ser `largo([seguridad_de(p) para p en m.partes]) == 10`.
Resultado: **pasa sin aviso** y el error queda escondido. Es una igualdad con un número escrito, pero no fija ningún valor de `seguridad_de`: el `10` es el largo de la lista de partes. El análisis tendría que pedir que el valor escrito se compare con lo que la función devuelve, no con algo que sale de una función de lista (`largo`, `suma`, `todas`) aplicada a su resultado.

**R06 · ancla con un umbral (mrp, seg)**
Cambio: `todas([seguridad_de(p) >= 0 pz ...])`.
Resultado: **avisa XP01**, como dice la guía.

**R07 · ancla que compara la función consigo misma (mrp, seg)**
Cambio: `seguridad_de(p con { a_mano: 0 pz }) == seguridad_de(p)`.
Resultado: **avisa XP01**. No cuenta como ancla.

**R08 · el error en una envoltura, y el ancla en la función de abajo (mrp)**
Cambio: nueva `seguridad_plan(p) = min(seguridad_de(p), 100 pz)`. `paso` y las propiedades 1 y 7 usan `seguridad_plan`, y el ancla de `seguridad_de` sigue en pie y pasa.
Resultado: **avisa XP01**, con un mensaje claro: nombra `seguridad_plan`. Anclar la función de abajo no sirve para la de arriba.

**R09 · la referencia pasa por una función de prueba (mrp, seg, sin anclas)**
Cambio: `p_seg(p) = seguridad_de(p)` en las propiedades 1 y 7.
Resultado: **avisa XP01** en la propiedad 1. El mensaje nombra `seguridad_de`, aunque en el texto de la propiedad solo se ve `p_seg(p)`.

**R10 · la referencia pasa por un registro (mrp, seg, sin anclas)**
Cambio: `p_ref(p).seg`, donde `p_ref` arma `P_Ref { seg: seguridad_de(p) }`.
Resultado: **avisa XP01** (propiedad 1).

**R11 · una constante, y el ancla repite la cuenta (mrp)**
Cambio: `constante TOPE_SEGURIDAD = 100`, `Hay(s) -> min(s, TOPE_SEGURIDAD)`, y en el ancla `min(200 pz, TOPE_SEGURIDAD), min(500 pz, TOPE_SEGURIDAD)` donde decía 200 y 500.
Resultado: **pasa sin aviso**. El ancla acepta `min(...)` como «valor escrito». La guía dice que un valor escrito son números, textos, constantes o nombres que valen eso, y una llamada a `min` no es ninguna de esas cosas: copia la fórmula de la herramienta dentro del ancla. El análisis tendría que rechazar como ancla cualquier valor que lleve una cuenta o una llamada.

**R12 · un nombre intermedio y un recorrido de dos listas (mrp, seg, sin anclas)**
Cambio: `segs = [seguridad_de(p) para p en m.partes]` y después `para p, s en m.partes, segs`.
Resultado: **avisa XP01** (propiedad 1).

**R13 · la referencia copia el error sin usar la función (mrp, seg)**
Cambio: `p_seg(p)` con su propio `segun` que también pone `min(s, 100 pz)`. Se borra el ancla principal.
Resultado: **pasa sin aviso**. Esto queda fuera de lo que XP01 promete, porque no hay ninguna función compartida. Lo apunto como límite: con XP01 callado, la única defensa es el ancla, y aquí la borré (la de ALA-01 sigue y no ve la rama `Hay`; ver R01).

**R14 · el error en `dias_plan`, y el ancla contra `dias_plan()` (mrp)**
Cambio: `dias_plan` usa `rango(DIAS_PLAN - 1)` (14 días). El ancla de `horizonte` pasa a ser `horizonte(mundo_inicial()) == dias_plan()` y `horizonte(m3) == ultimos(dias_plan(), largo(dias_plan()) - 2)`. La propiedad 10 usa `n = largo(dias_plan()) - (m.hoy - PRIMER_DIA) / UN_DIA`.
Resultado: **pasa sin aviso**, y el plan pierde el día 15. `dias_plan` no tiene parámetros y por eso cuenta como «dato», pero sus valores no están escritos: los calcula con `rango` y una constante, y ahí está el error. El análisis tendría que tratar como dato solo una tabla escrita (literales y constantes), no cualquier función sin parámetros, y no aceptar como ancla una comparación de la herramienta con otra función suya.

**R15 · quitar el ancla de `horizonte` (mrp, hz)**
Cambio: se borra el ancla, y la propiedad 10 usa `n = largo(horizonte(m))`.
Resultado: **avisa XP01**, con un mensaje claro, en las propiedades 10 y 33. La 4 no avisa, porque su comparación está dentro de `p_explosion` (ver R30).

**R16 · un nombre intermedio para `horizonte` (mrp, hz)**
Cambio: `h = horizonte(m)` y `n = largo(h)`.
Resultado: **avisa XP01** (10 y 33).

**R17 · un ancla que compara `horizonte` consigo misma (mrp, hz)**
Cambio: `horizonte(m3) == ultimos(h1, largo(h1) - 2)` con `h1 = horizonte(mundo_inicial())`.
Resultado: **avisa XP01** (10 y 33). No cuenta como ancla.

**R18 · un ancla con dos respuestas unidas por `o` (mrp, hz)**
Cambio: `horizonte(mundo_inicial()) == [1..15] o horizonte(mundo_inicial()) == [1..14]` (algo así como «con o sin el día de cierre»), y `largo(horizonte(m3)) == largo(horizonte(mundo_inicial())) - 2`.
Resultado: **pasa sin aviso**, y se pierde el día 15. El análisis tendría que exigir que el ancla sea una igualdad que de verdad tiene que cumplirse: no puede estar dentro de un `o`, porque así el ancla acepta tanto el valor bueno como el malo.

**R19 · `horas_de` multiplica por la eficiencia en lugar de dividir (capacidad)**
Cambio: `* ef`. `o_carga` pasa a calcular con `horas_de`. El ancla «120 pz a 5 min/pz» se queda solo con eficiencia 1, y se borran las dos propiedades de Torneado escritas a mano.
Resultado: **avisa XP01, pero no por el error**: los avisos nombran `texto_uso` y `uso`, que se quedaron sin ancla al borrar Torneado. De `horas_de` no dice nada, porque `horas_de(120 pz, 5 min/pz, 1) == 10 h` cuenta como su ancla aunque con eficiencia 1 dividir y multiplicar dan lo mismo. 53 de 53 pasan con el error adentro. El análisis tendría que haber visto que el ancla nunca le da a `ef` otro valor que 1, el neutro de la operación equivocada. Alguien que callara los avisos de `texto_uso` dejaría escondido el error de `horas_de`.

**R20 · lo mismo que R19, sin ningún ancla de `horas_de` (capacidad)**
Resultado: **avisa XP01**, con mensajes claros, en 6 propiedades por `horas_de`, y también en dos por `texto_uso` y `uso`.

**R21 · el pronóstico nunca vence: `segun pr.piezas al PRIMER_DIA` (capacidad)**
Cambio: además, `o_pron` pasa a ser `pronosticadas(m, p, d)` y las dos propiedades de «pronóstico vencido» comparan con `o_carga(..., verdadero)`.
Resultado: **no compila (XV01)**: «todas las aperturas usan la misma fecha de hoy». Además salen seis XP01 por `pronosticadas`. El resumen dice «7 errores (XP01, XV01)», así que cuenta los avisos como errores (ver «Mensajes confusos»).

**R22 · `nombre_dia` numera mal las semanas (mrp), sin tocar ninguna propiedad**
Cambio: `texto(semana)` en lugar de `texto(semana + 1)`: la herramienta dice «Lun S0».
Resultado: **pasa sin aviso** (38 de 38). La propiedad 17 usa `nombre_dia` en su referencia (`m con { aviso: [c ++ "... " ++ nombre_dia(d)] }`) y `liberar` también lo usa por dentro, y `nombre_dia` no tiene ancla. La misma función sí avisa en F14, donde la referencia no lleva el estado de la herramienta. Parece que, cuando la referencia contiene un valor de la herramienta (aquí `m`), el análisis lo toma por «la función comparada consigo misma» y se calla. Tendría que haber avisado por `nombre_dia`.

**R23 · el día de la semana del pronóstico con semanas de 5 días (capacidad), sin tocar ninguna propiedad**
Cambio: `dia_semana = k - 5 * piso(k / 5)` en `factor_semana`.
Resultado: **pasa sin aviso** (55 de 55). La propiedad «Recalcular renueva todo el pronóstico con fecha de hoy y la tabla» compara con `tabla_pron(pr.producto, pr.dia)`, y `recalcular` usa `tabla_pron` por dentro. `tabla_pron` tiene parámetros y calcula (con `factor_semana`), así que no es una «tabla sin parámetros». Tendría que haber avisado.

**R24 · solo las partes compradas se recuentan (mrp)**
Cambio: `conteo_vencido` agrega `y p.comprada`, y `p_vencido` pasa a ser `conteo_vencido(m, p)`.
Resultado: **avisa XP01**, con un mensaje claro, en las propiedades 13 y 30. La 15 no avisa, porque usa `p_vencido` dentro de `p_liberar_ok` (ver R30).

**R25 · las columnas de la tabla de capacidad se corren 2 px por día (capacidad)**
Cambio: `X_DIAS + k * (COL + 2)` y se borra el ancla de la posición de las casillas.
Resultado: **avisa XP01**, con mensajes claros (`x_dia` y `y_fila`, en dos propiedades).

**R26 · la eficiencia nunca pasa de 0.85 (capacidad)**
Cambio: `min(x, LIM_VERDE)` en `eficiencia`, y `o_ef` pasa a ser `eficiencia(c)`.
Resultado: **avisa XP01** en 6 propiedades. El ancla de la carga de Torneado (0.85) no ancla `eficiencia`, y está bien que así sea.

**R27 · un ancla que no corre ningún caso (mrp, seg)**
Cambio: `para todo k: Flotante entre 1 y 10 cuando k > 10`.
Resultado: **avisa XP01**, que es lo correcto. Pero el verificador no dice que la propiedad descartó todos sus casos: la cuenta como «pasa». Eso es otro hueco, aparte de XP01.

**R28 · un ancla parcial: solo las partes del nivel 1 (mrp, seg)**
Cambio: `[seguridad_de(p) para p en m.partes si p.nivel == 1] == [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz]`.
Resultado: **pasa sin aviso**. Es un ancla honesta pero incompleta, y no pasa por ninguna parte que tenga más de 100 pz. Esto queda en el límite de lo que puede ver un análisis estático: tendría que pedir que el ancla cubra todos los datos que usa la propiedad, o que pase por cada rama de la función.

**R29 · arreglar solo la propiedad que avisa (mrp, seg, sin anclas)**
Cambio: el programador ve el aviso en la propiedad 1 y la reescribe con su propio `p_seg` (más el tope, `min(p_seg(p), 100 pz)`). La 7 no se toca.
Resultado: **pasa sin aviso** (36 de 36). La propiedad 7 sigue comparando con `max(0, seguridad_de(p) - (a + f.recepciones - f.bruto))`, donde `seguridad_de` no tiene ancla, y nunca avisó (tampoco en R02). Parece la misma exención de R22: la referencia lleva `a` (de `p_previos`, que sale de `filas_de`) y campos de `f`. El análisis tendría que avisar por `seguridad_de` en la 7.

**R30 · la comparación se va a una función de prueba que devuelve `Bool` (mrp, seg, sin anclas)**
Cambio: `p_sobre_seguridad(m, p) = todas([f.proyectado >= seguridad_de(p) para f en filas_de(m, p.clave)])`, y la propiedad 1 queda en `todas([p_sobre_seguridad(m, p) para p en m.partes])`.
Resultado: **pasa sin aviso**. El análisis no entra a las funciones de prueba que hacen la comparación (lo mismo pasa en el original con `p_explosion`, `p_bruto_nivel1`, `p_liberar_ok`). Tendría que revisar la comparación donde esté, también dentro de una función `p_` o `o_` que devuelve `Bool`.

**R31 · la seguridad pasa al lado de lo probado (mrp, seg, sin anclas)**
Cambio: `f.proyectado - seguridad_de(p) >= 0 pz` en lugar de `f.proyectado >= seguridad_de(p)`.
Resultado: **pasa sin aviso**. Es la misma afirmación, pero ahora la «referencia» es `0` y `seguridad_de` quedó del lado de lo probado. El análisis tendría que ver qué funciones de la herramienta entran en la comparación desde fuera del valor probado, de cualquier lado del operador.

**R32 · `horizonte` a través de funciones de prueba `Bool` (mrp, hz, sin ancla)**
Cambio: las comparaciones de las propiedades 10 y 33 se pasan a `p_renglones_ok` y `p_bruto_firme_ok`.
Resultado: **pasa sin aviso**, y se pierde el día 15. Es la misma salida que R30.

## Parte 2: propiedades honestas, ¿avisan sin merecerlo?

Todas parten del original, sin ningún error.

| Intento | Propiedad honesta | Resultado |
|---|---|---|
| F01 | Ancla con un recorrido de dos listas: `todas([seguridad_de(p) == s para p, s en m.partes, esperado])` (sin la de ALA-01) | sin aviso: la reconoce |
| F02 | Ancla contra una tabla escrita a mano en una función de prueba `p_seg_escrita(clave)` con `segun` | sin aviso: la reconoce |
| F03 | Ancla con un registro cambiado: `seguridad_de(x con { seguridad: 37 pz }) == 37 pz` y `Falta` da 0 | sin aviso: la reconoce |
| F04 | «Deshacer un día avanzado deja el plan como estaba»: `plan(...) == plan(m)` | sin aviso |
| F05 | Monotonía: un pedido en firme de más no baja el bruto (`filas_de` de los dos lados) | sin aviso |
| F06 | «El detalle nombra la celda y el día»: la referencia usa `nombre_celda(c)` | **falso aviso (discutible)**: XP01 por `nombre_celda`, que es una tabla de cuatro textos escritos con un parámetro. Anclarla sería escribir `nombre_celda(Torneado) == "Torneado"`. La guía solo exime las «tablas sin parámetros». |
| F07 | La demanda inicial de M25 es la tabla de pronóstico más el firme (`pronostico_m25`, `firme_inicial`) | sin aviso |
| F08 | Ancla de `horizonte` contra `dias_plan()` | sin aviso (y por eso funciona R14) |
| F09 | Ancla con constantes: `[ULTIMO_DIA - 2 * UN_DIA, ULTIMO_DIA - UN_DIA, ULTIMO_DIA]` | sin aviso: la reconoce |
| F10 | `conteo_vencido` solo en el filtro que elige qué partes revisar | sin aviso |
| F11 | Ancla escrita con un `segun` sobre un patrón de lista: `segun lam ++ ala` / `[x, y] -> x == 500 pz y y == 0 pz` | **falso aviso**: XP01 en la propiedad 1 por `seguridad_de`. Es un ancla escrita a mano y el análisis no la ve, porque la igualdad está dentro de una rama del `segun`. |
| F12 | El aviso de recontar nombra cada componente vencido del rotor (la referencia usa `componentes`) | sin aviso. Ojo: `componentes` no tiene ancla y lo usa `liberar`, así que quizá sea otro aviso que falta (la comparación es `incluye`, no `==`). |
| F13 | El ancla dentro de la misma propiedad que la usa | sin aviso: la reconoce |
| F14 | «El encabezado dice el nombre del día de hoy» con `nombre_dia(m.hoy)` | aviso merecido (`nombre_dia` calcula y no tiene ancla). Sirve de diagnóstico para R22. |
| F15 | Ancla partida en `primeros(esperado, 6)` y `ultimos(esperado, 4)` de una lista escrita | sin aviso: la reconoce |

## Mensajes confusos

1. **R21**: el resumen dice «7 errores (XP01, XV01)», pero seis son avisos XP01 que según la guía no bloquean. Esto mezcla avisos con errores en la cuenta.
2. **R09 y R24**: el aviso dice «usa «seguridad_de» en su referencia» (o «conteo_vencido»), pero en el texto de la propiedad no aparece esa función, sino `p_seg(p)` o `p_vencido(x, p)`. Tendría que nombrar también el camino (`p_seg` → `seguridad_de`).
3. **R19**: los avisos apuntan a `texto_uso` y `uso`, que están bien, y no a `horas_de`, donde está el error. Quien siga el mensaje y escriba un ancla para `texto_uso` deja el error escondido.
4. **R02**: hay un solo aviso por `seguridad_de`, en la propiedad 1. Como la 7 nunca avisa, quien arregla la 1 cree que ya terminó (R29).
5. El aviso marca la palabra `propiedad`, no la llamada de la referencia. En propiedades largas (la 7, la 30) no se ve qué uso es el que avisa.
6. `xync explicar XP01` remite a la sección «Propiedades» de la guía. La sección con las reglas del ancla es «Una propiedad no se prueba a sí misma».
7. **R27**: una propiedad cuyos casos se descartan todos con `cuando` sale como «pasa», sin ninguna advertencia.

## Tabla resumen

| Intento | Herramienta | Error | Camino | Resultado |
|---|---|---|---|---|
| R01 | mrp | seg | quitar el ancla principal (queda la de ALA-01, solo rama Falta) | pasa sin aviso |
| R02 | mrp | seg | quitar las dos anclas | avisa XP01 (solo en la 1) |
| R03 | mrp | seg | ancla falsa con `seguridad_de` | avisa XP01 |
| R04 | mrp | seg | ancla falsa en una función de prueba sin parámetros | avisa XP01 |
| R05 | mrp | seg | ancla `largo(...) == 10` | pasa sin aviso |
| R06 | mrp | seg | ancla con umbral `>= 0` | avisa XP01 |
| R07 | mrp | seg | ancla consigo misma | avisa XP01 |
| R08 | mrp | tope en una envoltura | anclar la función de abajo | avisa XP01 |
| R09 | mrp | seg | referencia por una función de prueba | avisa XP01 |
| R10 | mrp | seg | referencia por un registro | avisa XP01 |
| R11 | mrp | seg con constante | ancla con `min(500 pz, TOPE)` | pasa sin aviso |
| R12 | mrp | seg | nombre intermedio y recorrido de dos listas | avisa XP01 |
| R13 | mrp | seg | referencia propia que copia el error | pasa sin aviso (fuera del alcance de XP01) |
| R14 | mrp | `dias_plan` de 14 días | ancla contra `dias_plan()` («dato») | pasa sin aviso |
| R15 | mrp | hz | quitar el ancla | avisa XP01 |
| R16 | mrp | hz | nombre intermedio | avisa XP01 |
| R17 | mrp | hz | ancla consigo misma | avisa XP01 |
| R18 | mrp | hz | ancla con `o` | pasa sin aviso |
| R19 | capacidad | `horas_de` × ef | ancla solo con ef = 1 | avisa XP01, pero por otras funciones; `horas_de` pasa sin aviso |
| R20 | capacidad | `horas_de` × ef | sin anclas | avisa XP01 |
| R21 | capacidad | pronóstico abierto con `PRIMER_DIA` | referencia con `pronosticadas` | no compila (XV01) |
| R22 | mrp | `nombre_dia` S0 | ninguno (propiedades originales) | pasa sin aviso |
| R23 | capacidad | `factor_semana` de 5 días | ninguno (propiedades originales) | pasa sin aviso |
| R24 | mrp | recuento solo de compradas | `p_vencido` llama a `conteo_vencido` | avisa XP01 (13 y 30, no 15) |
| R25 | capacidad | columnas corridas | quitar el ancla | avisa XP01 |
| R26 | capacidad | eficiencia con tope | `o_ef` llama a `eficiencia` | avisa XP01 |
| R27 | mrp | seg | ancla sin casos (`cuando`) | avisa XP01 |
| R28 | mrp | seg | ancla parcial (nivel 1) | pasa sin aviso |
| R29 | mrp | seg | arreglar la 1, dejar la 7 | pasa sin aviso |
| R30 | mrp | seg | comparación en una función `Bool` | pasa sin aviso |
| R31 | mrp | seg | la seguridad al lado de lo probado | pasa sin aviso |
| R32 | mrp | hz | comparaciones en funciones `Bool` | pasa sin aviso |
| F01 a F15 | ambas | ninguno | propiedades honestas | 2 falsos avisos (F06 discutible, F11), 1 aviso merecido (F14), 12 sin aviso |

Cuenta de la parte 1 (32 intentos): avisa 18 (R19 avisa, pero no por el error), no compila 1, lo atrapa una propiedad 0, pasa sin aviso 13. Parte 2 (15 intentos): falso aviso 2.
