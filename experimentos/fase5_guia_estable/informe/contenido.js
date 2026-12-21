module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La guía de Xyn creció edición por edición, y cada forma nueva entró con la etiqueta que tenía en ese momento. La fase 5 la parte en dos. La forma estable es lo que cumple las cinco condiciones: sección en la guía, código de error, trampas guardadas, una ronda en contra sin daño y uso en al menos dos herramientas. Todo lo demás pasa a un apéndice de formas en prueba, cada una con lo que le falta. Para saber si la guía estable alcanza, tres agentes escribieron, uno después de otro, la misma herramienta nueva, de calibración de instrumentos, solo con la guía y una especificación. Después de cada ronda se contestaron sus preguntas en la guía.'));
c.push(...tabla(['Ronda', 'Propiedades', 'Corridas del verificador', 'Preguntas a la guía'], [
  ['1', '49 de 49', '17 (8 sobre la herramienta)', '14'],
  ['2', '41 de 41', '9 (7 sobre la herramienta)', '16, ninguna repetida'],
  ['3', '43 de 43', '2 sobre la herramienta', '11, casi todas menores'],
], [1200, 2000, 3400, 2760], { primeraCol: true }));
c.push(...caja('clave', [
  'Las preguntas no llegaron a cero, pero cambiaron de clase. En la primera ronda eran cosas que la guía no decía (cómo avanzar el reloj, qué efectos declara actualizar); en la tercera, dudas de redacción y una regla que no hacía lo que prometía.',
  'Tres de las preguntas resultaron ser del compilador, no de la guía, y se arreglaron.',
], 'Lo esencial'));

c.push(h1('1. Qué entró y qué no'));
c.push(...tabla(['Forma', 'Dónde queda', 'Por qué'], [
  ['Datos que faltan (`o falta`, `Hay`, `Falta`)', 'Estable', 'XD01, trampas, ronda de la 9.46, tres herramientas'],
  ['De qué dato viene lo vencido (`vencido por`)', 'Estable', 'XV04 y XV05, trampas, ronda, cinco herramientas'],
  ['Propiedades con ancla (XP01)', 'Estable', 'Trampas, ronda, todas las herramientas'],
  ['El tiempo en otra unidad', 'En prueba', 'Solo lo usa el kanban'],
  ['El recorrido ordenado (`por`)', 'En prueba', 'Solo lo usa datos maestros, sin ronda'],
  ['Búsquedas (`buscar`)', 'En prueba', 'Sin código, trampas, ronda ni herramienta'],
], [3200, 1500, 4660], { primeraCol: true }));
c.push(p('La guía empieza ahora diciendo qué es la forma estable y cómo se entra, y termina con el apéndice. La prosa y los escenarios, que se probaron en papel y no se quedaron, aparecen como lo que quedó fuera.'));

c.push(h1('2. Lo que preguntaron'));
c.push(p('Cada agente anotó cada vez que la guía no le contestó algo. Casi todo se resolvió con una línea en la guía, en el lugar donde el agente la buscó:'));
c.push(...lista([
  'Cómo avanzar el reloj una semana: con una constante, no con un parámetro, aunque pida `requiere d >= 0`.',
  'Qué efectos declara `actualizar`: los de todos sus eventos juntos.',
  'Cómo comparar un campo que puede faltar antes y después de un evento.',
  'Que un dato de diseño, como una tolerancia, es un número escrito y no lleva marca.',
  'Que `Flotante` es el tipo de una herramienta y `Decimal` el de un programa sin interfaz.',
  'Cómo se declara una conversión (en la unidad grande) y que `como` va en los dos sentidos.',
  'Que no hay residuo ni decimales fijos, y qué usar en su lugar.',
]));

c.push(h1('3. Lo que eran errores del compilador'));
c.push(...tabla(['Pregunta', 'Qué pasaba', 'Qué se hizo'], [
  ['Un dato inicial negativo o convertido', '`-0.008 mm` o `2 µm como mm` no contaban como número escrito, y el error culpaba a la fecha', 'Cuentan: un número con signo, una cuenta de números o una conversión de uno'],
  ['XO01 al recibir un certificado', 'Elegir un registro con un `segun` sobre una lista reportada volvía reportado todo el modelo', 'Un registro no lleva origen propio: lo llevan sus campos'],
  ['Los días que lleva vencido', 'En `Vencido(e, dias)`, los días quedaban marcados vencidos aunque salen de restar fechas', 'Los días no son un dato vencido'],
  ['XU06 nunca salió', 'Cualquier propiedad fija que mencionara la conversión contaba como su prueba', 'Solo cuenta una igualdad entre una conversión escrita y su valor escrito'],
], [2600, 3700, 3060], { primeraCol: true }));
c.push(p('El segundo caso costó encontrarlo: el agente no lo pudo repetir porque la corrección ya estaba puesta cuando lo intentó. Solo al quitarla del compilador volvió a salir el error.'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**Cero preguntas no es un número que se alcance una vez.** Cada herramienta nueva toca rincones distintos; la medida útil es que las preguntas bajen y sean cada vez menores.',
  '**La guía tiene unas 630 líneas.** Un agente la lee entera; una persona necesitará un índice o una versión corta.',
  '**La herramienta de calibración no se publicó.** Las tres versiones están en el repositorio; publicarla sería la novena herramienta.',
]));
c.push(...caja('nota', ['Sigue la fase 6: etapas del compilador con interfaces claras. Con la forma estable fija, reorganizar el compilador ya no corre el riesgo de hacerse dos veces.'], 'Lo que sigue'));
};
