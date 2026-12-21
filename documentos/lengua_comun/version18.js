// Cambios de la versión 18: ediciones 9.40 a 9.45 y la forma estable del lenguaje.
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 18: la forma estable'));
c.push(p('La versión 17 terminó con un compilador por etapas y una pregunta: qué de la fase 3 se queda en el lenguaje. La versión 18 la contesta. Reúne seis ediciones, de la 9.40 a la 9.45, y seis ensayos, del 51 al 56. Cuatro de ellas pusieron a prueba las reglas con agentes que solo leyeron la guía; dos cambiaron cómo habla el compilador; y la 9.44 escribió la propuesta de forma estable y simplificó el origen, la parte menos asentada. Una herramienta nueva, escrita desde cero con la guía 9.44, comprobó que el núcleo se puede usar sin ayuda.'));
c.push(...tabla(['Ensayo', 'Edición', 'Pregunta', 'Resultado'], [
  ['51', '9.40', 'Qué encuentra un agente contra los números con unidad y las conversiones', 'De 56 intentos pasaban 5; con XU04 y la propiedad de cada conversión, ninguno'],
  ['52', '9.41', 'Si un número escrito es una forma o un significado', 'Las reglas que miraban la forma se rodeaban con «0 + 1»; las que miran qué es el número, no'],
  ['53', '9.42', 'Si un mensaje lleva al arreglo correcto', '7 de 7 herramientas arregladas igual que las originales; 2 mensajes reescritos'],
  ['54', '9.43', 'Dónde marcar el error', 'La marca cae bajo la expresión exacta en 347 de 366 trampas'],
  ['55', '9.44', 'Si el núcleo se puede usar sin ayuda', 'Una herramienta de capacidad, desde cero, con 41 propiedades; 9 aclaraciones en la guía'],
  ['56', '9.45', 'Qué ve un agente que quiere que la pantalla mienta', 'Avisos en el lenguaje; la pantalla revisada contra lo que se calcula'],
], [900, 900, 3600, 3960], { primeraCol: true }));

c.push(h3('Una regla mira lo que significa, no cómo se escribe'));
c.push(p('La 9.40 pidió la unidad junto a cada número escrito para un campo con unidad: `entrega: 5 dias`, no `entrega: 5`. La 9.41 la llevó a llamadas, casos y resultados, y un agente la rodeó en minutos con `entrega: 0 + 1`. La regla buscaba un número suelto. La segunda versión pregunta otra cosa: si lo que llega es una cuenta hecha solo con números escritos. `0 + 1`, `20 - 10` y una tabla de valores lo son. Es la lección más general de esta versión: una regla que mira la forma de un texto se rodea cambiando la forma; una que mira lo que significa obliga a cambiar el significado, y eso ya no pasa desapercibido.'));

c.push(h3('El compilador que habla'));
c.push(...codigo(`línea 385 · XU05 · «* 1 pz/motores» no cambia el número, solo le cambia la unidad: si es una conversión,
usa «como»; si depende del material, multiplica por el dato que lo dice (por ejemplo, las piezas por motor)
   385 |     directo = suma([demanda_dia(m, l.motor, d) * 1 pz/motores para l en bom_motor() ...
       |                                                  ^^^^^^^^^^^^`, 'Un error de la 9.43'));
c.push(p('Un agente arregló siete herramientas rotas solo con los mensajes, y las siete quedaron como las originales; pero un mensaje le sugería un arreglo que compilaba y dejaba el pronóstico corrido un día. Desde la 9.42, los errores salen en el orden del programa y en un mismo renglón primero la causa; desde la 9.43, el compilador sabe qué columnas ocupa cada parte y marca la expresión exacta, sin cambiar un solo árbol; y desde la 9.45 hay avisos: lo que no cambia ningún valor se dice, y en una herramienta bloquea, pero en un programa suelto no impide compilar.'));

c.push(h3('El origen, simplificado'));
c.push(...lista([
  '**Una sola forma de cambiar el origen a la vista: contar.** `como reportado` y `como supuesto` no se usaban en ninguna parte.',
  '**Recalcular es un efecto propio** (`recalcula`). Renovar una estimación ya no obliga a firmarla como contada, y el evento que guarda un conteo no renueva, de paso, los pronósticos.',
  '**Una estimación no se cuenta,** y el resultado marcado de una función dice qué devuelve.',
  '**Ningún dato se fecha en el futuro** (XV03), y volver a armar un dato con su día escrito es regresar el día.',
  '**Un capítulo, «Datos de fuera»,** en lugar de tres secciones: empieza con tres ideas y todas las reglas salen de ellas.',
]));
c.push(...caja('nota', ['La versión 17 terminó con reglas que se ven y se miden. La 18 termina con una promesa más chica y más firme: lo que entra a la forma estable es lo que ya aguantó a quien no lo diseñó.'], 'Lo que cambió de fondo'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 18 fija la forma estable de Xyn con un criterio simple: entra lo que tiene su sección en la guía, su código de error, sus trampas guardadas, lo que sobrevivió a un agente que solo leyó la guía y lo que se usa en al menos dos herramientas. Con ese criterio, las unidades, las fechas, las conversiones con su prueba y los efectos entran tal cual; la vigencia y el origen entran después de simplificarse; y la prosa, los escenarios y las búsquedas se quedan fuera. Es otra vez la quinta fuerza, ahora vuelta método: el lenguaje promete solo lo que ya probó quien no lo escribió.'));
};
