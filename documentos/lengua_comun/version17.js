// Cambios de la versión 17: ediciones 9.30 a 9.39. Quién cuenta, unidades, fechas, seis herramientas y un compilador por etapas.
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 17: medir lo que se cuenta, y un compilador que se puede cambiar'));
c.push(p('La versión 16 terminó con una regla de planta viva en dos herramientas y una pregunta abierta: con la semana de ejemplo, ningún conteo llegaba a vencer. La versión 17 reúne diez ediciones del prototipo, de la 9.30 a la 9.39, y diez ensayos. En ellas la regla se volvió visible, el lenguaje aprendió a decir quién cuenta y en qué se mide cada número, un agente escribió una herramienta nueva desde cero, y el prototipo de un solo archivo se volvió un compilador por etapas.'));
c.push(...tabla(['Ensayo', 'Edición', 'Pregunta', 'Resultado'], [
  ['41', '9.30', 'Qué encuentra un agente que solo leyó la guía', 'De 39 intentos pasaban 6; quedan 29 que no compilan, 9 propiedades y 1 sin efecto'],
  ['42', '9.31', 'Que la vigencia se vea al usar la herramienta, y un botón para recontar', 'Conteos que vencen a media semana; `al (m.hoy + 1)`; ninguna de 53 trampas pasa'],
  ['43', '9.32', 'Quién puede decir que contó', '`cuenta` y `regresa` son efectos, y el anfitrión dice qué eventos pueden usarlos'],
  ['44', '9.33', 'Piezas, días y tarimas', 'Unidades de medida; un error real en las pruebas del tablero'],
  ['45', '9.34', 'Cuándo y cuánto dura', 'Una fecha más días es una fecha; dos fechas no se suman'],
  ['46', '9.35', 'Las puertas traseras', 'Llamar a actualizar desde la herramienta saltaba los permisos; de 53 intentos pasan 2'],
  ['47', '9.36', 'Lo que se ve en la pantalla', 'Las unidades llegan a figuras y textos; el tablero mostraba motores como «pz»'],
  ['48', '9.37', 'Un MRP desde cero y las reglas en todas las herramientas', 'Seis herramientas; 75 trampas, 50 no compilan y 4 pasan'],
  ['49', '9.38', 'Números con unidad y conversiones', '`7 dias`, `unidad h = 60 min`, `UNA_HORA como s`; seis mensajes reescritos'],
  ['50', '9.39', 'Un compilador por etapas', 'Diez etapas, errores con código, `xync` y pruebas; nada cambió de significado'],
], [900, 900, 3600, 3960], { primeraCol: true }));

c.push(h3('Quien no escribió las reglas'));
c.push(p('Hasta la versión 16, las trampas contra cada regla las escribían quien hizo la regla o un agente que acababa de usarla. Desde el ensayo 41, en cada ronda entra un agente nuevo que solo leyó la guía, con el encargo de saltarse las reglas sin que se note. Fue la prueba más útil de esta versión. Encontró que un número podía cambiar de registro y perder su rastro, que una foto armada a mano servía para regresar el día y, la más grave, que una función de la herramienta podía llamar a `actualizar` con otro evento y saltarse todos los permisos. Cada hallazgo se volvió una regla de la edición siguiente.'));
c.push(...caja('nota', ['Lo que el autor de una regla no ve es justo lo que la regla deja pasar. Por eso cada regla nueva se prueba dos veces: una con las trampas de quien la escribió, y otra con las de alguien que solo leyó la guía.'], 'El método'));

c.push(h3('Quién cuenta y quién regresa el día'));
c.push(...codigo(`fn guardar_conteo(m: Mundo) -> Mundo
    efectos: cuenta

anfitrion
    ...
    cuenta: GuardarConteo, AvanzarDia
    regresa: Deshacer, Reiniciar`, 'Dos efectos y quién puede usarlos'));
c.push(p('Decir que algo se contó (`como medido`) y regresar el día (`como regreso`) no tocan el exterior, pero cambian lo que el resto del programa no puede revisar. Desde la 9.32 son efectos, y el anfitrión dice qué eventos pueden llegar a ellos; el compilador revisa cada rama. Las ediciones siguientes cerraron las puertas que encontraron los agentes: volver al inicio también regresa el día, poner fecha nueva a un dato que vence es contar, y la herramienta no puede llamar a `actualizar`. Lo peligroso sigue sin prohibirse cuando el programa lo necesita, pero ahora se escribe a la vista y en un solo lugar: el anfitrión.'));

c.push(h3('En qué se mide cada número'));
c.push(...codigo(`unidad pz, dias, tarimas
unidad semanas = 5 dias

constante PZ_POR_TARIMA: Flotante pz/tarimas = 50 pz/tarimas
tipo Existencia = { a_mano: Flotante pz medido vale 7 dias desde contado, contado: Flotante fecha }

o.cantidad - e.contado        # no compila: resta pz con fecha
m.hoy - e.contado > 7 dias    # compila: días contra días
PLAZO como dias               # 2 semanas son 10 días`, 'Unidades, fechas y conversiones'));
c.push(...lista([
  '**Unidades (9.33).** Sumar, restar, comparar, guardar y pasar a una función piden la misma unidad; multiplicar y dividir las combinan. Un número sin unidad no se revisa, para poder ponerlas de a poco.',
  '**Fechas y duraciones (9.34).** Con `dias` existe `fecha`: una fecha más días es una fecha, una fecha menos otra son días, y dos fechas no se suman.',
  '**Hasta la pantalla (9.36).** Una figura no recibe números con unidad, y la unidad escrita junto a un número tiene que ser la suya. Así apareció un error real: el tablero de liberación mostraba la cantidad de motores como «pz».',
  '**Números con unidad y conversiones (9.38).** `7 dias` se revisa como cualquier valor, y `unidad h = 60 min` declara una vez lo que antes era un 3600 escrito a mano.',
]));
c.push(p('Las unidades encontraron más errores reales que cualquier otra regla de esta versión: piezas guardadas como motores en dos propiedades, motores mostrados como piezas, un precio sin la unidad del material. Ninguno cambiaba un resultado con los datos de ejemplo; todos lo habrían cambiado con otros.'));

c.push(h3('Seis herramientas'));
c.push(p('En la 9.37, un agente escribió desde cero un MRP solo con la guía: dos motores, una lista de materiales de dos niveles, órdenes planeadas con lote mínimo, múltiplo y stock de seguridad, y todas las reglas de esta versión. Sus 33 propiedades encontraron un error en su propio cálculo. Al mismo tiempo, otros tres agentes llevaron las reglas al gemelo de rines, al pronóstico y a los datos maestros, y cada uno eligió la que su planta necesitaba: una lectura de horas que vence, la línea entre historia y suposición, la unidad del precio.'));

c.push(h3('Un compilador que se puede cambiar'));
c.push(p('El prototipo creció durante 39 ediciones en un solo archivo de 3,600 renglones. La 9.39 lo reorganizó en diez etapas (léxico, sintaxis, tipos, unidades, origen, intérprete, propiedades, herramientas, etapas y diagnósticos), sin cambiar el significado de un solo programa: los 273 del corpus dan el mismo árbol y 254 trampas guardadas dan el mismo mensaje, letra por letra. Los errores ahora llevan código, renglón y explicación, hay una línea de comandos (`xync`), las propiedades se reparten entre los núcleos y el compilador tiene pruebas propias.'));
c.push(...caja('nota', ['La versión 16 terminó con una regla que nadie veía. La 17 termina con reglas que se ven, se miden y se escriben en un solo lugar, y con un compilador al que se le puede agregar la siguiente sin miedo a romper las anteriores.'], 'Lo que cambió de fondo'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 17 hizo visible la regla de planta y le dio palabras al lenguaje para lo que antes quedaba en la cabeza de quien programa: quién puede decir que contó, quién puede regresar el día, en qué se mide cada número y cuánto dura cada cosa. Las palabras nuevas no prohíben lo peligroso cuando el programa lo necesita; lo dejan escrito a la vista y en un solo lugar. La mayoría de los hallazgos vino de agentes que solo leyeron la guía y buscaron cómo saltarse las reglas: la prueba más honesta de un lenguaje es la de quien no lo diseñó. Al final, el prototipo se volvió un compilador por etapas, sin cambiar el significado de un solo programa. Es otra vez la quinta fuerza: lo que se aprende usando el lenguaje regresa al lenguaje, y para que pueda regresar, el compilador tiene que poder cambiarse.'));
};
