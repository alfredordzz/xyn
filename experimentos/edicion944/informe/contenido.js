module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La fase 3 agregó a Xyn, en veinte ediciones, una forma de decir qué datos vencen, de dónde viene cada número, quién puede decir que contó, en qué se mide cada cantidad y cómo se convierte. Todo eso vive hoy en el prototipo como forma en prueba. Esta propuesta dice qué debe entrar a la forma estable del lenguaje, con qué evidencia, y qué falta para fijarlo. La recomendación tiene tres niveles: un núcleo que entra tal cual (unidades, fechas, conversiones con su prueba y efectos), una parte que entra con ajustes (vigencia, origen y la unidad de los números escritos) y lo que se queda fuera (prosa, escenarios y búsquedas, y la regla del material como promesa estable). La decisión final es del autor del lenguaje.'));

c.push(h1('1. El criterio'));
c.push(p('Algo entra a la forma estable cuando cumple cinco condiciones. Son las mismas que se usaron, sin nombrarlas, a lo largo de la fase 3:'));
c.push(...lista([
  '**Tiene su sección en la guía,** la única cosa que lee un agente antes de escribir Xyn.',
  '**Tiene código de error** y una explicación con `xync explicar`.',
  '**Tiene trampas guardadas** que el compilador rechaza, en las pruebas del compilador.',
  '**Sobrevivió a un agente que solo leyó la guía** y buscó cómo saltársela: lo que pasa no hace daño, o lo atrapa una propiedad.',
  '**Se usa en al menos dos herramientas** escritas para un problema real de planta.',
]));

c.push(h1('2. La evidencia'));
c.push(...tabla(['Parte', 'Desde', 'Agentes en contra', 'Qué atrapó', 'Herramientas'], [
  ['Unidades de medida', '9.33', '9.35: 53 → 2 pasan; 9.40: 56 → 0; 9.41: 33 → 3', 'Dos errores reales: piezas guardadas como motores (9.33) y motores mostrados como «pz» (9.36)', '6 de 6'],
  ['Fechas y duraciones', '9.34', 'dentro de las rondas de unidades', 'Una vigencia contada desde un tiempo de entrega (trampa)', '6 de 6'],
  ['Conversiones', '9.38', '9.40: el factor equivocado pasaba; con XU06 ya no', 'Un factor de 100 segundos por minuto (trampa)', '1 de 6'],
  ['Efectos cuenta y regresa', '9.32', '9.35: la puerta trasera de actualizar, cerrada', 'Cancelar que guardaba un conteo y un aviso que regresaba el día (trampas)', '4 de 6'],
  ['Vigencia', '9.24', '9.30: 39 → 1 sin efecto; 9.31: 53 → 0', 'Liberar sin conteo vigente; reveló que en la semana de ejemplo nada vencía (9.28)', '6 de 6'],
  ['Origen', '9.25', '9.44: 53 intentos, 3 pasaban y los 3 hacían daño; con la 9.44, ninguno', 'Datos copiados de un dato vencido; de 36 formas de esquivar quedaron 5 (9.25)', '5 de 6'],
  ['Números escritos con unidad (XU04)', '9.40', '9.41: atrapa las entregas capturadas en semanas', 'Una entrega capturada en semanas (trampa)', '6 de 6'],
], [1600, 850, 2450, 2900, 1560], { primeraCol: true }));
c.push(p('Las conversiones solo están en el gemelo de rines. Entran al núcleo porque cuelgan de las unidades y porque, desde la 9.41, cada una lleva su propiedad obligatoria; pero la segunda herramienta que las use es una condición pendiente.'));

c.push(h1('3. El núcleo: entra tal cual'));
c.push(...lista([
  '**Unidades de medida,** con `fecha` y `dias`. Es lo que más errores reales encontró, sirve en cualquier programa y está en las seis herramientas.',
  '**Conversiones con su propiedad obligatoria (XU06).** Sin la propiedad, un factor equivocado pasaba sin aviso: el gemelo producía 67 % más rines por hora.',
  '**Efectos,** incluidos `cuenta` y `regresa`. Generalizan los efectos que el lenguaje ya tenía y cerraron la puerta trasera más grave de la fase 3.',
  '**Casos completos, contratos y propiedades,** que ya eran la base y atrapan lo que las reglas no ven: los factores equivocados y los ceros en una lista de materiales.',
]));

c.push(h1('4. Lo que entra con ajustes'));
c.push(p('**Vigencia.** Funciona, pero estuvo invisible hasta la 9.31: con los datos de ejemplo nada vencía. Entra con una condición para las herramientas que la usen: datos de ejemplo que de verdad venzan, para que la regla se vea al usarla.'));
c.push(p('**Origen.** Es la parte con más rodeos y más formas especiales, y la menos asentada. Es también lo que distingue a Xyn de otro lenguaje con unidades, así que no se quita: se simplifica antes de fijarla. La edición 9.44 da el primer paso:'));
c.push(...lista([
  '**Una sola forma de cambiar el origen a la vista: contar.** `como reportado` y `como supuesto` no se usaban en ninguna de las seis herramientas ni en los 300 programas del corpus, y un mensaje de error invitaba a escribirlos. Ya no existen; un dato más firme siempre entra donde va uno menos firme.',
  '**Un solo capítulo en la guía,** «Datos de fuera», en lugar de tres secciones separadas: empieza con tres ideas y todas las reglas salen de ellas.',
]));
c.push(p('Un agente que solo leyó ese capítulo hizo 53 intentos de saltárselo. 40 no compilaron y 10 los atrapó una propiedad, pero 3 pasaban, los tres en el MRP y los tres dañinos. Todos venían de lo mismo: el lenguaje no tenía una forma honesta de renovar una estimación. Para renovar un pronóstico vencido había que firmarlo como contado, y el mensaje de error lo sugería. La 9.44 lo resuelve así:'));
c.push(...lista([
  '**Recalcular es un efecto propio** (`recalcula`). Renovar un dato marcado `supuesto` sin `como medido` es recalcularlo, y el anfitrión dice qué eventos pueden. El evento que guarda un conteo de almacén ya no renueva, de paso, los pronósticos.',
  '**Una estimación no se cuenta.** `como medido` no acepta un dato supuesto, y el resultado marcado de una función dice qué devuelve: `-> Flotante motores supuesto` devuelve estimaciones aunque estén escritas en una tabla.',
  '**Ningún dato se fecha en el futuro.** En un cambio, la fecha de un dato que vence es el reloj; en los datos iniciales, no pasa del día en que empieza (XV03).',
  '**La guía define «fecha nueva»** y explica la diferencia entre un cambio y un registro nuevo, las dos ambigüedades que el agente señaló.',
]));
c.push(p('Contra la versión final, los mismos 53 intentos dan 43 que no compilan, 9 que atrapa una propiedad y 1 que pasa. Ese uno cuenta un pronóstico que la herramienta de entonces no marcaba como estimación; con el MRP actual, que sí lo marca, tampoco compila. El origen ya cumple el criterio, salvo un límite que la guía deja dicho: un `Bool` que decide algo con un dato vencido no siempre lleva la marca, y eso lo atrapan las propiedades.'));
c.push(p('**Números escritos con su unidad (XU04).** Atrapó errores dañinos, pero es más una regla de estilo que de significado. En la forma estable debería ser un aviso que bloquea en las herramientas, no un error del lenguaje en todo programa. Xyn todavía no tiene avisos: es trabajo pendiente.'));

c.push(h1('5. Lo que se queda fuera'));
c.push(...lista([
  '**Prosa y escenarios.** Las dos sondas de la fase 3 dijeron que no hacen falta: la prosa audita pero no se lee mejor, y los escenarios no necesitan una forma nueva.',
  '**Búsquedas** (`buscar`). Útiles, pero como herramienta de prueba, no como parte del lenguaje.',
  '**La regla del material (XU05) como promesa estable.** Se queda en el compilador, pero reconoce lo que depende del material por el nombre de los campos. Antes de prometerla hay que probarla en programas que no escribimos nosotros.',
]));

c.push(h1('6. Lo que falta para fijar el núcleo'));
c.push(...lista([
  '**Que el origen cumpla el criterio en una herramienta nueva,** escrita por alguien que solo leyó el capítulo de la 9.44.',
  '**Una segunda herramienta con conversiones.**',
  '**Avisos en el lenguaje,** para que XU04 y XU06 bloqueen en las herramientas sin ser errores en todo programa.',
  '**«La lengua común» v18,** con la forma estable como capítulo propio.',
]));
c.push(...caja('nota', ['Una forma estable no es la que tiene más reglas, sino la que promete solo lo que ya probó. Lo que no cumple el criterio puede seguir en el compilador como forma en prueba, sin que nadie dependa de ello.'], 'La idea de fondo'));
};
