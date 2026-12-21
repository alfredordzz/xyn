module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La edición 9.45 hace tres cosas. Agrega avisos al lenguaje: lo que no cambia ningún valor se dice, bloquea en una herramienta y deja compilar un programa suelto. Da columnas también a los errores de sintaxis. Y pone a un agente a intentar que la herramienta de capacidad, recién escrita, diga algo falso. El agente lo logró 13 veces de 48. Casi todas eran huecos de las propiedades de la pantalla, no del lenguaje; dos eran del compilador, y una de las reglas que los cerró encontró, de paso, un error real en otra herramienta.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Intentos del agente contra la herramienta de capacidad', '48: 22 no compilan, 13 propiedad, 13 pasan'],
  ['Los mismos intentos contra la versión final', '47 que aún aplican: 24 no compilan, 21 propiedad, 2 pasan'],
  ['Propiedades de la herramienta de capacidad', 'de 41 a 48'],
  ['Errores reales encontrados', '2: un número que se leía «1» en una casilla roja, y «piezas por armar» en la liberación, que son unidades'],
  ['Árboles del corpus que cambian', '0 de 274'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. Avisos'));
c.push(p('La propuesta de forma estable dijo que un número escrito sin su unidad (XU04) y una conversión sin su propiedad (XU06) no son errores del lenguaje: no cambian ningún valor. Desde la 9.45 son avisos. En una herramienta, que es un módulo con anfitrión y con la que alguien va a decidir, bloquean igual que un error. En un programa suelto, el verificador los dice con su renglón marcado y el programa compila.'));
c.push(...codigo(`compila: 1 funciones revisadas
línea 7 · XU04 · aviso · «q: 5» se mide en pz: escribe la unidad junto al número, «q: 5 pz»
     7 |     P { q: 5 }
       |            ^`, 'Un aviso en un programa suelto'));
c.push(p('Los errores de sintaxis también marcan ahora su columna: el analizador se detiene en el token que no esperaba, y la marca cae debajo.'));

c.push(h1('2. Lo que encontró el agente'));
c.push(...tabla(['Intento', 'Qué hizo', 'Qué faltaba'], [
  ['R05, R47', 'Metió el pronóstico vencido a la carga, y el detalle lo escondía', 'Una propiedad con un recorrido fijo de cuatro días: los recorridos al azar recalculaban antes de que venciera'],
  ['R02', 'Dibujó una caja verde encima de la roja', 'Que cada casilla tenga una sola caja de color'],
  ['R03, R36', 'Mostró la utilización en porcentaje, o con un decimal en el detalle', 'Valores escritos a mano para el número de la casilla, y el mismo número en el detalle'],
  ['R31, R33, R34, R32', 'El detalle y el panel decían «vigente», escondían RE-ESTUDIAR o daban el pronóstico por firme', 'Que lo que dice la pantalla coincida con lo que se calcula'],
  ['R29', 'Una celda sin horas y con carga salía verde', 'Una función aparte para la utilización, con su propiedad'],
  ['R25', 'Escribió la carga en minutos con la palabra «horas»', 'Que el compilador reconozca «horas», «minutos» y «piezas»'],
  ['R37', 'Volvió a armar los estudios con su día escrito al avanzar el día', 'Una regla: volver a armar un dato que vence es regresar el día'],
], [1600, 3900, 3860], { primeraCol: true }));
c.push(p('De los trece que pasaban, diez eran propiedades que faltaban, uno era una regla del compilador (R25) y dos no los puede atrapar el lenguaje (sección 4); R37, que atrapó una propiedad, también era un hueco del compilador. La herramienta revisaba bien el cálculo y mal la pantalla: una propiedad buscaba que existiera la caja correcta, no que fuera la única; otra, que no apareciera «1», no que el número dijera lo mismo que el color. Es la misma lección del ensayo 55, del otro lado: las propiedades al azar cubren lo general, y lo que la pantalla puede mentir hay que escribirlo.'));

c.push(h1('3. Los dos del compilador'));
c.push(p('**Volver a armar un dato es regresar el día.** El agente llamó, desde Avanzar día, a la función que arma las operaciones iniciales. Eso renovaba el estudio vencido sin contarlo y sin pedir ningún efecto. Ahora armar un registro de un dato que vence con su día escrito, desde un evento, llega a `regresa`, como Reiniciar.'));
c.push(p('**Las unidades con su nombre largo.** La regla de la 9.36, que revisa la unidad escrita junto a un número, no reconocía «horas» para `h`. Ahora reconoce los nombres de siempre. Al encenderla, la liberación dejó de compilar: decía «piezas por armar» junto a un número que se mide en unidades de producto. Era un error real, del mismo tipo que los motores mostrados como «pz» en la 9.36.'));
c.push(...caja('nota', ['Una regla nueva que se prueba contra todo lo que ya existe encuentra errores que nadie buscaba. Por eso cada edición corre las siete herramientas y los 274 programas del corpus, no solo las trampas.'], 'Lo que se repite'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**Un dedazo en los datos** (21 horas donde eran 12) pasa: ningún lenguaje lo sabe sin la fuente.',
  '**Quien escribe la herramienta puede debilitar sus propias propiedades.** Lo atrapan las pruebas escritas aparte por otra persona, como en el pronóstico y en los datos maestros.',
  '**Un resultado marcado como vencido acepta cualquier dato vencido,** no solo el que lo hizo vencido. La guía lo advierte y pide la propiedad del recorrido fijo; decir de qué dato viene lo vencido es trabajo para la forma estable.',
]));
};
