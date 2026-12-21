# Xyn

## In English

Xyn is an experimental programming language for a world where AI agents write most of the code and people sign it. Its question: **what can the person who signs actually verify?** The language and its experiments are written in Spanish; this section is a short guide for English-speaking readers. All data in the tools is invented.

**What exists**
- A prototype of about 3,100 lines in `prototipo/`: parser, type and effect checker, contracts, exhaustive case analysis, interpreter, property-based testing with counterexample shrinking, and a translator to JavaScript. Programs read the same in Spanish and German (identical syntax trees both ways).
- Five complete tools in `herramientas/` (shipment planning, production release, a digital twin, demand forecasting, master data review), each with 43 to 64 properties, all with invented data.
- `prototipo/guia_xyn.md`: the only thing an agent reads before writing Xyn.

**What the type system adds**
- *Provenance:* every number can carry its origin (`medido` measured, `reportado` reported, `supuesto` assumed, `vencido` expired). A computation inherits the weakest origin of what it uses, marks on fields and parameters are upper bounds, and changing an origin must be written explicitly (`como medido`).
- *Expiry:* a field can expire (`vale 30 dias desde calculada`), can only be read by handling both the valid and expired cases, and is opened against a model clock that only moves forward.

**How it is tested**
Every edition is checked against a 272-program corpus (identical syntax trees) and over 2,000 properties (identical results). Each experiment uses LLM agents that learn Xyn only from its guide, and ends in a short report in `documentos/ensayos/`. Selected results:

| Experiment | Result | Where |
|---|---|---|
| Seeded bugs, Xyn vs Python, with and without business properties | 12 vs 8 of 24 caught by the language alone; 23 to 24 of 24 with properties, in both languages | essays 3 and 4 |
| A reviewer that never sees the code writes hidden tests from an interface sheet | 19 of 19 seeded bugs caught, versus 18 for the author's own properties | essay 26 |
| Agents try to bypass expiry and provenance on a real tool (production release board) | 23 of 32 attempts rejected at compile time, 8 by properties, 1 passes (typing a reported number by hand) | essays 38 and 40 |
| An agent adds the same rule to a second tool (shipment planner) using only the guide | 21 of 29 bypass attempts rejected at compile time, 8 by properties, none pass; but the sample week never lets a count expire | essays 39 and 40 |
| The same program translated to 10 languages (Python, JavaScript, TypeScript, Java, C, C++, Go, Rust, Ruby, PHP) | Identical output in all 10; the expiry guarantee survives at compile time in at most 6, its derivation-based bypasses in none; Xyn rejects all three | essay 35, `experimentos/traduccion/` |
| Blind back-translation of a short story through 10 human languages | Content 50 of 50; form 95.5 of 100 | essay 35 |

**Honest limits:** the prototype and the experiments were designed and directed by Alfredo Rodríguez Villarreal and implemented with Claude Code; most attacks were written by agents that knew the protections; results come from small programs and a handful of tools.

---

Xyn es un lenguaje de programación experimental, diseñado como una interlingua entre lenguajes de programación y probado con agentes que lo aprenden solo con su guía. Este repositorio tiene el prototipo, sus cinco herramientas de ejemplo, las pruebas y los documentos que cuentan su desarrollo.

## Carpeta de trabajo

Estado al 20 de diciembre de 2026: edición 9.45 del compilador, siete herramientas, ensayos 2 a 56, la propuesta de forma estable y «La lengua común» v18, con el diccionario de Xyn en su anexo E. Todos los datos de las herramientas son inventados.

## Qué hay

| Carpeta | Contenido |
|---|---|
| `compilador/` | El compilador por etapas, un archivo por etapa: `lexico`, `sintaxis`, `tipos`, `unidades`, `origen`, `interprete`, `propiedades`, `herramientas`, `etapas` y `diagnosticos` (errores con código, renglón y explicación) |
| `xync` | La línea de comandos: `xync revisar archivo.xyn`, `xync js`, `xync traducir`, `xync explicar XU01`, `xync codigos`, `xync etapas` |
| `prototipo/` | `xyn.py` (da los nombres de `compilador/` para el código que hace `import xyn`), `xyn_js.py` (traductor a JavaScript), `verificar_js.py` (propiedades sobre el JavaScript, repartidas entre los núcleos) y `guia_xyn.md` (guía 9.45, lo único que lee un agente) |
| `herramientas/` | Las siete herramientas vigentes: `planeador.xyn` (91 propiedades), `liberacion.xyn` (72), `mrp.xyn` (33), `gemelo_rines.xyn` (53), `pronostico_demanda.xyn` (47), `datos_maestros.xyn` (45) y `capacidad.xyn` (41) |
| `herramientas/especificaciones/` | Las especificaciones con que dos agentes nuevos escribieron el gemelo y el pronóstico |
| `herramientas/referencias/` | Simulaciones de referencia en Python, escritas aparte, para comparar el gemelo y el pronóstico |
| `paginas/` | Las seis páginas, una por herramienta, como artefactos, con su código en español, alemán y JavaScript |
| `corpus/` | 300 programas distintos escritos desde la edición 2 (los duplicados se quitaron); son la base de la regresión |
| `pruebas/` | `regresion.py`, `test_compilador.py` (`python3 -m unittest pruebas/test_compilador.py`) y la versión anterior del compilador y del traductor en `anterior/` |
| `scripts/` | `actualizar_pagina.py`, `verificar_cli.py`, `comparar.py`, `toc.py` y la plantilla de los ensayos en `ensayo/` |
| `documentos/` | «La lengua común» en PDF y sus fuentes en `lengua_comun/`; los ensayos 2 a 50 en `ensayos/` |

## Páginas (artefactos)

| Herramienta | Identificador |
|---|---|
| Plan de embarques en Xyn | 6709bf0b-0ff1-4865-9559-4ff67aafa1fe |
| Liberación a piso en Xyn | 7a0f8ce0-31b7-4c9d-b8a6-4b530a2302a1 |
| Gemelo digital de rines en Xyn | 9c26f9da-3572-4fea-bdc8-8df8992b5607 |
| Pronóstico de demanda en Xyn | a77e9edc-05e3-42af-b28d-3e49c94ebce9 |
| Revisión de datos maestros en Xyn | f715ffad-a91f-497a-bd6e-63ccbfb33fb3 |
| MRP en Xyn | 7cd0adcb-941a-42f3-81a2-f30f38c22d6d |
| Carga contra capacidad en Xyn | 3c901423-1c6f-417d-9228-392671824ed1 |

## Requisitos

Python 3.11 o más nuevo y Node.js 18 o más nuevo. Las páginas y los ensayos usan el paquete `docx` de npm y LibreOffice para pasar a PDF.

## El método de cada edición

1. Copiar `compilador/` a `pruebas/anterior/compilador/`.
2. Cambiar el lenguaje en `compilador/` (la etapa que toque) y documentar la forma en `prototipo/guia_xyn.md`; `python3 -m unittest pruebas/test_compilador.py`.
3. `python3 pruebas/regresion.py arboles` y `python3 pruebas/regresion.py js` (segundos si el JavaScript no cambió; `--todo` lo corre todo en unos 9 minutos), o `propiedades` en el intérprete si cambió el intérprete: 0 cambios.
4. Una carpeta de prueba (por ejemplo `../exp27`) con una subcarpeta por herramienta (`entrada/`, `salida/`, `verificar.sh`), y un agente por herramienta que la simplifique sin tocar sus propiedades. `verificar.sh` llama a `XYN_EXP=<carpeta> python3 scripts/verificar_cli.py <agente> <archivo>`.
5. `XYN_EXP=<carpeta> python3 scripts/comparar.py <agente>`: 0 diferencias en 300 recorridos.
6. `python3 scripts/actualizar_pagina.py paginas/<página>.html herramientas/<herramienta>.xyn`: 0 diferencias entre el intérprete y el navegador; luego actualizar el artefacto.
7. Un ensayo corto en PDF con `scripts/ensayo/` (`node build.js`, luego `python3 scripts/toc.py <docx> <pdf>`).

## Siguiente paso

`experimentos/plan.md` ordena nueve ideas para empujar los límites del lenguaje, en tres fases. La fase 1 tiene resultados en `experimentos/piloto/` (Queneau y Perec) y la fase 2 en `experimentos/fase2/` (buscar, Funes, Rayuela y Hofstadter); la edición 9.21 agrega `buscar` y `scripts/buscar.py`. La 9.22 deja que `y`, `o` y la coma continúen la línea y agrega `cuando` a las propiedades; un piloto nuevo (`experimentos/piloto/programas_922/`) ya no tropieza con eso. La 9.23 agrega `casi_igual` y casos con números chicos para llegar a las fronteras (`experimentos/fronteras/`: 16 → 19 de 23 errores sembrados atrapados por propiedades al azar). La fase 3 empezó en `experimentos/fase3/` con un diseño en papel y dos sondas: la prosa audita pero no lee mejor, y los escenarios no necesitan una forma nueva. La 9.24 pone la vigencia en el campo (`vale 30 dias desde calculada`, `segun x al HOY`, `aunque vencido`): 9 de 9 descuidos atrapados (`experimentos/fase3/vigencia/`). La 9.25 agrega el origen de cada número (`medido`, `reportado`, `supuesto`, `vencido`) y cierra esas dos formas; de 36 formas de esquivar que inventó un agente quedan 5, cuatro de ellas números copiados a mano (`experimentos/fase3/origen/`). Lo siguiente: decidir qué de la fase 3 se queda en la forma estable y actualizar «La lengua común». La vigencia y el origen ya se probaron en el tablero de liberación (`experimentos/liberacion_vigencia/`): liberar solo con lo contado y con conteo vigente; 7 de 18 trampas no compilan y 10 las atrapan propiedades. No se publicó: usa dos rodeos. La 9.27 agrega origen por registro y campo, `como medido`, campos `reloj` para `al m.hoy` y marcas en los datos de un caso, y cierra el hueco de los campos sin marca (`experimentos/edicion927/`). El tablero de liberación ya usa todo eso sin rodeos: liberar solo con lo contado y con conteo vigente; de 32 trampas, 22 no compilan, 9 las atrapan propiedades y pasa 1. La 9.28 deja dar un nombre al día siguiente del reloj y lleva lo mismo al plan de embarques: embarcar solo con un conteo medido y vigente, Deshacer regresa el día y un botón «Avanzar día» (`experimentos/edicion928/`); de 24 trampas, 16 no compilan y 8 las atrapan propiedades. La semana de ejemplo no llega a vencer ningún conteo: la regla solo se ve en las propiedades. La 9.29 pide escribir a la vista lo único que regresa el día, `hoy: f.hoy como regreso` en Deshacer, y el error con un dato vencido señala la línea donde se leyó vencido (`experimentos/edicion929/`); de 29 trampas del plan, 21 no compilan, 8 las atrapan propiedades y no pasa ninguna. En la 9.30, un agente que solo leyó la guía buscó 39 formas de saltarse la regla y pasaron 6; la edición pide un conteo nuevo para una fecha nueva y una foto de verdad para `como regreso`, y quedan 29 que no compilan, 9 que atrapan propiedades y 1 que pasa sin lograr nada (`experimentos/edicion930/`). En la 9.31 los conteos de ejemplo vencen a media semana y las dos herramientas tienen un botón Recontar que empieza en 0; `al (m.hoy + 1)` pregunta si un conteo vence mañana, y un número escrito ya no renueva un conteo viejo. De 53 trampas de dos agentes, 18 no compilan, 35 las atrapan propiedades y no pasa ninguna (`experimentos/edicion931/`). En el tablero de liberación, una orden de hoy que pide recontar ya no dice LISTA en su tarjeta ni cuenta entre las listas: dice RECONTAR, igual que el botón Liberar, y una propiedad lo amarra. La 9.32 hace de `como medido` y `como regreso` efectos declarados (`cuenta`, `regresa`), y el anfitrión dice qué eventos pueden llegar a ellos: Cancelar que guarda o cerrar un aviso que regresa el día ya no compilan (`experimentos/edicion932/`). La 9.33 agrega unidades de medida (`unidad pz, dias, tarimas`; `Flotante pz/tarimas`): sumar, comparar o guardar unidades distintas no compila. Un agente las puso en las dos herramientas, encontró un error real en las pruebas del tablero (piezas guardadas como motores) y de 22 trampas quedan 14 que no compilan, 6 que atrapan propiedades y 2 que pasan (`experimentos/edicion933/`). La 9.34 separa fechas de duraciones: con `dias` existe `fecha`; una fecha más días es una fecha, una fecha menos otra son días, y dos fechas no se suman ni se comparan con días (`experimentos/edicion934/`). En la 9.35 un agente que solo leyó la guía hizo 53 intentos contra efectos, unidades y fechas; la edición cierra la llamada a `actualizar` desde la herramienta (una puerta trasera a todos los permisos), cuenta volver al inicio como `regresa` y revisa las funciones sin unidades con las que reciben: quedan 40 que no compilan, 11 que atrapan propiedades y 2 que pasan, los dos en texto o dibujo (`experimentos/edicion935/`). La 9.36 sigue las unidades hasta la pantalla: una figura no recibe números con unidad, una constante sin unidad es un número puro, y la unidad escrita junto a un número tiene que ser la suya; así apareció un error real del tablero, que mostraba motores como «pz» (`experimentos/edicion936/`). En la 9.37 un agente escribió un MRP desde cero solo con la guía (`herramientas/mrp.xyn`, 33 propiedades) y otros tres llevaron unidades, vigencia y origen al gemelo, al pronóstico y a datos maestros; de 75 trampas, 50 no compilan, 21 las atrapan propiedades y 4 pasan (`experimentos/edicion937/`). La 9.38 deja escribir números con unidad (`7 dias`, `20 tarimas`), declara conversiones (`unidad min = 60 s`, `unidad h = 60 min`; `UNA_HORA como s`) y reescribe seis mensajes de error (`experimentos/edicion938/`). La 9.39 reorganiza el prototipo en un compilador por etapas (`compilador/`), con errores que llevan código, renglón y explicación, la línea de comandos `xync`, propiedades repartidas entre los núcleos y pruebas propias; los árboles y los mensajes son los mismos que en la 9.38. En la 9.40 un agente que solo leyó la guía hizo 56 intentos contra los números con unidad y las conversiones y pasaban 5; la edición declara cada unidad una sola vez y con factor positivo, no deja convertir fechas, hace números puros los parámetros sin unidad de una función con unidades, pide la unidad en los números escritos para campos con unidad (XU04, 130 números en cinco herramientas), revisa los casos de `segun` y los límites de `entre`, reescribe doce mensajes y agrega al gemelo una propiedad que compara las conversiones con el reloj: no pasa ninguno (`experimentos/edicion940/`). La 9.41 extiende esa regla a llamadas, datos de un caso y resultados de función, prohíbe los unos con unidad que fuerzan una unidad (XU05), no deja declarar como conversión lo que un campo ya dice por material y pide una propiedad para cada conversión (XU06); un agente nuevo la rodeó con cuentas como `0 + 1`, y la regla pasó a preguntar si el número es una cuenta de números escritos y no cómo está escrito. De 33 intentos, 26 no compilan, 4 los atrapa una propiedad y 3 pasan; solo `seguridad: 0` cambia un resultado (`experimentos/edicion941/`). En la 9.42 un agente arregló siete herramientas rotas solo con los mensajes de error y las siete quedaron como las originales; dos mensajes lo llevaban a otra parte (uno sugería un arreglo que compila y deja el pronóstico corrido un día) y se reescribieron. Los errores salen en el orden del programa, la causa primero, y el verificador de los agentes muestra el código y el renglón marcado (`experimentos/edicion942/`). En la 9.43 el compilador sabe qué columnas ocupa cada parte del programa, sin cambiar los árboles, y los errores marcan la expresión exacta: 347 de 366 trampas guardadas (`experimentos/edicion943/`). La 9.44 empieza la forma estable (`documentos/La forma estable de Xyn - propuesta.pdf`): un solo capítulo «Datos de fuera» en la guía, sin `como reportado` ni `como supuesto`; recalcular una estimación es un efecto propio (`recalcula`), una estimación no se cuenta y ningún dato se fecha en el futuro (XV03). De 53 intentos de un agente contra el capítulo nuevo pasaban 3, todos dañinos; ahora ninguno con las herramientas actuales (`experimentos/edicion944/`). Con la guía 9.44 sola, un agente escribió desde cero una herramienta de carga contra capacidad por celda (`herramientas/capacidad.xyn`, 41 propiedades) que usa todo el núcleo de la forma estable; la guía no le alcanzó diez veces y nueve se corrigieron (`experimentos/capacidad/`, ensayo 55). La 9.45 agrega avisos (XU04 y XU06 bloquean en una herramienta y no en un programa suelto) y columnas en los errores de sintaxis; un agente intentó que la herramienta de capacidad dijera algo falso y lo logró 13 de 48 veces, casi todas por propiedades de pantalla que faltaban. Ahora pasan 2 (un dedazo en los datos y debilitar las propias propiedades). Volver a armar un dato que vence es regresar el día, y las unidades se reconocen por su nombre largo en los textos, con lo que apareció un error real en la liberación (`experimentos/edicion945/`).

La edición 9.20 agregó propiedades fijas (sin «para todo») y la interfaz de pruebas: una herramienta declara `# pruebas: f, g` en su cabecera, `scripts/interfaz_pruebas.py` escribe la hoja para quien revisa y `scripts/verificar_pruebas.py` revisa pruebas escritas aparte sin dejarlas usar nada más. Datos maestros y pronóstico tienen pruebas ocultas en `herramientas/pruebas_ocultas/`; `scripts/medir_pruebas.py <herramienta>` mide qué errores sembrados atrapan. Lo que piden ahora los revisores: ver un valor mientras escriben pruebas, rangos para los elementos de una lista en `para todo` y enteros en `entre`. Pendiente de antes: varios casos en un mismo recorrido.

## Historial

Las copias de cada edición, las carpetas de cada prueba con agentes y las versiones anteriores de «La lengua común» no están en este repositorio: quedaron en un archivo .zip aparte (`xyn_historial_2026-12-18.zip`, 16.6 MB).
