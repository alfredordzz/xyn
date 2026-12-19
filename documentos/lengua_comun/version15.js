// Cambios de la versión 15: ediciones 9.18 a 9.25, pruebas de otros y las nueve ideas.
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 15: quien revisa, y nueve ideas para empujar el lenguaje'));
c.push(p('La versión 14 terminó preguntando por una quinta herramienta. La versión 15 la escribe, y lo que encontró cambió la dirección del trabajo: el problema ya no era solo qué formas le faltan a Xyn, sino quién escribe las pruebas y qué tan lejos se puede llevar un lenguaje. Reúne ocho ediciones del prototipo, de la 9.18 a la 9.25, y doce ensayos.'));
c.push(h3('Una quinta herramienta y un revisor que no ve el código'));
c.push(...tabla(['Ensayo', 'Edición', 'Pregunta', 'Resultado'], [
  ['23', '9.17', 'Quinta herramienta: la revisión de datos maestros, escrita por un agente solo con la guía', '19 de 19 hallazgos iguales a la referencia; pero con 200 variaciones de los textos, solo 109 iguales'],
  ['24', '9.18', '`mayusculas`, `palabras`, `juntar` y `<` sobre textos', '200 de 200 variaciones iguales; el verificador ahora prueba textos con otras mayúsculas y espacios'],
  ['25', '9.19', 'Recorrido con un caso: `[ev para Zona(_, _, _, _, ev) en fs]`', 'Ninguno de cinco agentes la usó: los seis lugares donde servía eran ayudas de las pruebas'],
  ['26', '9.19', 'Un revisor que no ve el código escribe 88 propiedades desde una hoja de interfaz', 'Atrapa 19 de 19 errores sembrados, contra 18 de las propiedades propias; con la versión vieja, 21 de sus propiedades fallan y ninguna de las propias'],
  ['27', '9.20', 'Propiedades fijas e interfaz de pruebas declarada en el código', '89 de 329 propiedades pierden su variable de relleno; las pruebas ocultas del pronóstico atrapan 12 de 12 errores'],
], [1000, 1000, 3500, 3860], { primeraCol: true }));
c.push(p('El ensayo 23 dio el hallazgo más importante de esta versión. La herramienta pasaba todas sus propiedades y daba lo mismo que la referencia, pero dos de sus reglas solo servían con los datos de su especificación. Las propiedades no lo veían porque las había escrito el mismo agente, con la misma tabla a mano en los dos lados. Es lo que «La inteligencia alien» llama el examinado que conoce el examen. La salida fue la de cualquier auditoría: que revise alguien que no escribió el código. Un revisor que solo vio la especificación y una hoja con cinco firmas atrapó lo que las propiedades propias dejaban pasar.'));
c.push(...codigo(`# pruebas: materiales_base, proveedores_base, normalizar, hallazgos_de, indice_de`, 'La herramienta declara qué puede usar quien la revisa'));
c.push(p('La edición 9.20 llevó esa hoja al lenguaje. La herramienta declara en su cabecera las funciones que las pruebas pueden usar, y el verificador rechaza unas pruebas que usen otra cosa. Una promesa a quien revisa es parte del código, y cambiarla rompe las pruebas de otros, igual que cambiar una firma pública.'));
c.push(h3('Nueve ideas de la literatura'));
c.push(p('Con las herramientas funcionando, la pregunta cambió: qué pasa si se empuja el lenguaje como Pynchon empujó la novela en *El arcoíris de la gravedad*. Salieron nueve ideas, cada una de un libro o de una lengua, y un plan en tres fases, de la más barata a la más cara.'));
c.push(...tabla(['Idea', 'De dónde viene', 'Ensayo', 'Lo que se midió'], [
  ['Ejercicios de estilo', 'Queneau, 1947', '28', 'Nueve agentes, la misma herramienta: de 1 a 5 formas por función; todos iguales a la referencia'],
  ['La desaparición', 'Perec, 1969', '28', 'Sin `segun`, 155 líneas; sin `si`, 161; sin recorridos, 289 líneas y 29 funciones'],
  ['El cohete antes de su sonido', 'Pynchon, 1973', '29', '`buscar` (9.21): las respuestas iguales a una búsqueda exhaustiva'],
  ['Funes el memorioso', 'Borges, 1942', '29 y 33', 'Datos que caducan: 7 de 9 descuidos con lo que había; 9 de 9 con la vigencia en el tipo (9.24)'],
  ['Rayuela', 'Cortázar, 1963', '29', 'Un archivo en dos órdenes: 276 programas iguales con cinco órdenes al azar'],
  ['Gödel, Escher, Bach', 'Hofstadter, 1979', '29', 'Una regla del propio lenguaje, cuándo sigue una línea, escrita en Xyn: igual a la de Python en 305 programas y 95,575 líneas'],
  ['Polifonía de registros', 'Pynchon, 1973', '32', 'Las reglas en prosa: los dos lectores aciertan 8 de 8; la prosa costó 12 dudas y el código 5'],
  ['El jardín de senderos', 'Borges, 1941', '32', 'Escenarios lado a lado: no necesitaron una forma nueva'],
  ['Todo está conectado', 'Pynchon; evidenciales del quechua', '34', 'El origen de cada número (9.25): 26 de 27 trampas no compilan'],
], [2100, 2000, 1000, 4260], { primeraCol: true }));
c.push(p('Dos ideas fueron negativas, y valen tanto como las otras. La prosa audita, pero no se lee mejor que el código: quien leyó las reglas en español tuvo más del doble de dudas que quien las leyó en Xyn. Y los escenarios no pidieron nada nuevo: una lista de variantes y un recorrido bastaron. Las dos dicen lo mismo que el ensayo 14 dijo de `por`: una forma no se gana su lugar por ser buena idea, sino por hacer falta en el código.'));
c.push(p('Las ediciones intermedias salieron de los tropiezos de los pilotos. La 9.22 deja que `y`, `o` y una coma al final sigan la línea, porque cinco de nueve agentes tropezaron ahí, y agrega `cuando` para descartar casos sin sentido; un piloto nuevo ya no tropezó. La 9.23 agrega `casi_igual` y casos con números chicos, que hacen coincidir dos cálculos en sus fronteras: las propiedades al azar pasaron de atrapar 16 a 19 de 23 errores sembrados.'));
c.push(h3('Un dato que vence y un número que dice de dónde viene'));
c.push(...codigo(`tipo Material = { inventario: Flotante medido, transito: Flotante reportado,
                  demanda: Flotante supuesto vale 30 dias desde calculada, ... }

segun m.demanda al HOY
    Vigente(d) -> cantidad_con(m, d)
    Vencido(d, dias) -> 0`, 'Vigencia (9.24) y origen (9.25)'));
c.push(p('Las dos ediciones finales vienen de las lenguas, no de los libros. La 9.24 pone la vigencia en el campo: una demanda que vale 30 días no se puede leer suelta, y abrirla obliga a decir qué hacer si venció. Un agente que buscó cómo saltarla encontró tres caminos; uno, tapar `HOY` con un nombre local, se cerró ahí mismo. Los otros dos tenían la misma raíz: el verificador sabía qué campo se leía, pero no de dónde salía un número.'));
c.push(p('La 9.25 es el evidencial del quechua hecho tipo. En quechua de Cusco, una oración dice si quien habla lo vio, lo oyó decir o lo supone; en Xyn, un número dice si se midió, se reportó, se supuso o venció. Una cuenta toma el origen menos firme de lo que usa, y una marca en un campo o un parámetro es un tope. Un agente nuevo, solo con la guía, inventó 36 formas de saltar sus propias protecciones: con la primera versión pasaron 15, que señalaban cuatro huecos del compilador, y con ellos cerrados quedan 5. Cuatro de esas cinco copian un número a mano.'));
c.push(...caja('nota', ['El origen sigue a los datos, no a la intención. Ningún compilador distingue un número copiado de uno recalculado, igual que ninguna gramática impide mentir con un evidencial. Lo que sí logra la marca es que el descuido deje de ser silencioso: para usar un dato vencido hay que escribirlo, y lo escrito se puede revisar.'], 'Lo que cambió de fondo'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 15 cambió quién revisa. Una quinta herramienta, escrita por otro agente, pasaba todas sus propiedades y aun así dos de sus reglas solo servían con los datos de ejemplo, porque quien escribió las reglas escribió también las pruebas. Un revisor que no vio el código, solo una hoja con lo que la herramienta promete, lo encontró. Después, nueve ideas tomadas de la literatura empujaron el lenguaje a rincones nuevos, y las dos que quedaron vienen de las lenguas: un dato que sabe cuándo vence, como Funes no sabía olvidar, y un número que dice de dónde viene, como un verbo en quechua dice si lo que cuenta se vio o se oyó decir. Es la tercera fuerza vista desde dentro: la redundancia que una lengua obliga a escribir es la que después se puede comprobar.'));
};
