// Cambios de la versión 20: ediciones 9.49 a 9.58, las fases 3 a 8 del plan.
// la función «proyeccion» de herramientas/kanban.xyn y lo que entrega «xync traducir»
const TROZO = {
  "es": "fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n    efectos: ninguno\n=\n    segun ub.pzc\n        Hay(k) ->\n            segun ub.llenos al m.hora\n                Vigente(n) ->\n                    segun ub.consumo al m.hora\n                        Vigente(c) ->\n                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n                            luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino\n                            Proy(ahora, luego)\n                        Vencido(_, _) -> ConsumoVencido\n                Vencido(_, _) -> ConteoVencido\n        Falta -> SinPiezas",
  "de": "fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n    effekte: keine\n=\n    gemäß ub.pzc\n        Vorhanden(k) ->\n            gemäß ub.llenos am m.hora\n                Gueltig(n) ->\n                    gemäß ub.consumo am m.hora\n                        Gueltig(c) ->\n                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n                            luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino\n                            Proy(ahora, luego)\n                        Abgelaufen(_, _) -> ConsumoVencido\n                Abgelaufen(_, _) -> ConteoVencido\n        Fehlt -> SinPiezas",
  "en": "fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n    effects: none\n=\n    match ub.pzc\n        Known(k) ->\n            match ub.llenos at m.hora\n                Current(n) ->\n                    match ub.consumo at m.hora\n                        Current(c) ->\n                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n                            luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino\n                            Proy(ahora, luego)\n                        Expired(_, _) -> ConsumoVencido\n                Expired(_, _) -> ConteoVencido\n        Missing -> SinPiezas"
};
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 20: un árbol, tres lenguas y tres caminos'));
c.push(p('La versión 19 cerró con una lista de fases por hacer. La versión 20 las cuenta terminadas: diez ediciones, de la 9.49 a la 9.58, y diez ensayos, del 61 al 70. Dos de esas fases tocan la tesis de este documento más que cualquier otra cosa que se haya construido. La séptima llevó el mismo programa por un tercer camino hasta la máquina, WebAssembly. La octava le dio una tercera lengua. Lo que hasta aquí era un argumento, que muchas lenguas pueden compartir un solo significado y que eso se puede comprobar, ahora tiene números, y también tiene fallas que contar.'));
c.push(...tabla(['Ensayo', 'Edición', 'Pregunta', 'Resultado'], [
  ['61', '9.49', 'Cómo se nota una propiedad que se prueba a sí misma', 'El aviso XP01 y 13 anclas a mano; de 32 intentos de esconder un error, 25 avisan y pasan 4'],
  ['62', '9.50', 'Si la guía alcanza sola', 'Tres agentes, uno tras otro, la misma herramienta: 14, 16 y 11 preguntas, cada vez menores'],
  ['63', '9.51', 'Qué usa cada etapa del compilador', 'Interfaces declaradas y revisadas; ningún árbol, mensaje ni JavaScript cambia'],
  ['64', '9.52', 'Cómo llegar a WebAssembly', 'El núcleo numérico; 3,994 llamadas iguales bit a bit'],
  ['65', '9.53', 'Cómo vive un registro en la memoria', 'Registros y casos; 10,067 llamadas iguales'],
  ['66', '9.54', 'Cómo vive una lista', 'Listas y recorridos; 17,471 llamadas iguales; el intérprete sumaba distinto que JavaScript'],
  ['67', '9.55', 'Cómo se escribe un número', 'Textos y lo demás: las 781 funciones de las ocho herramientas; 290,177 llamadas iguales'],
  ['68', '9.56', 'Si una herramienta completa corre', '48,000 clics en las ocho herramientas sin una diferencia; la página del kanban ya usa WebAssembly'],
  ['69', '9.57', 'Si el árbol depende de la lengua', 'Las ocho herramientas, iguales en español, alemán e inglés; al alemán le faltaban palabras'],
  ['70', '9.58', 'Si se puede aprender en otra lengua', 'Errores y guía en inglés; un agente que solo leyó esa guía compiló en la segunda corrida'],
], [900, 900, 3200, 4360], { primeraCol: true }));

c.push(h3('El mismo programa, tres veces'));
c.push(p('Esta es una función del kanban, como está en la herramienta y como la entrega el traductor. Los nombres del programa no cambian; las palabras del lenguaje, sí.'));
c.push(...codigo(TROZO.es, 'Español, el original', 16));
c.push(...codigo(TROZO.de, 'Alemán', 16));
c.push(...codigo(TROZO.en, 'Inglés', 16));

c.push(h2('Lo que aprendimos de las últimas fases'));
c.push(p('La versión 19 reunió diez lecciones sobre el lenguaje. Estas siete siguen la cuenta. Casi todas tratan de lo mismo: cómo se sabe que algo está bien.'));

c.push(h3('11. Dos caminos que se vigilan a sí mismos no se vigilan entre sí'));
c.push(p('Xyn tenía un intérprete, que revisa las propiedades, y un traductor a JavaScript, que corre en las páginas. En cada edición, cada uno se comparaba con su versión anterior, y entre ellos solo con casos comunes. WebAssembly obligó a comparar los caminos entre ellos, y resultó que el de referencia se apartaba de lo que Xyn promete para los números `Flotante`, que es calcular como JavaScript: en el signo del cero, en la igualdad con NaN, en cómo escribe un número y hasta en una suma común. `suma([-5.336, 10, -50, 7, -13.02, 10])` daba −41.356 en uno y −41.355999999999995 en el otro. La razón para conservar WebAssembly no es la velocidad, porque gana en cuatro herramientas y pierde en cuatro. Es tener otro testigo.'));

c.push(h3('12. Una lengua a medias no avisa'));
c.push(p('El alemán llevaba muchas ediciones en las páginas, con el título «Xyn auf Deutsch». Al llenar la tabla del inglés aparecieron ocho palabras que nunca se tradujeron, entre ellas `unidad`, `fecha` y `falta`, y después una novena, `Recorrido`. Nada había fallado, porque cada idioma aceptaba en silencio las palabras en español y el árbol salía igual. La prueba preguntaba si el significado se conservaba; nadie preguntaba si el texto estaba en alemán. Desde la 9.57 un programa usa un solo idioma, y una palabra nueva sin traducir hace fallar las pruebas.'));

c.push(h3('13. Los falsos amigos existen también entre un programa y su lengua'));
c.push(p('En un programa en español, `date` es un nombre cualquiera; en inglés es la palabra para `fecha`. El traductor anterior no lo miraba: en 450 de 2,046 casos puestos a propósito entregaba un programa con otro significado, sin decirlo. El nuevo se niega cuando un nombre choca con una palabra del idioma de destino, dice cuál y en qué línea, y antes de entregar vuelve a leer lo que escribió y compara los árboles. Eco decía que traducir es decir casi lo mismo. Una interlingua diseñada puede ser más estricta: si no puede decir lo mismo, se calla y explica por qué.'));

c.push(h3('14. Una lengua no está completa hasta que puede corregir a quien la aprende'));
c.push(p('Con las palabras traducidas, un programa en inglés recibía sus errores en español. El criterio de la fase ya se cumplía y la lengua no servía para aprender. La 9.58 llevó los errores y la guía al inglés, y se probó con un agente que no vio nada más. Su primera corrida dio un solo error, y ese error no era suyo: la guía prometía algo que el compilador no cumplía. El alemán sigue en ese estado intermedio, con todas las palabras y los errores en español.'));

c.push(h3('15. Una prueba en verde dice poco si no se sabe qué la pondría en rojo'));
c.push(p('Es la lección que más se repitió, y casi siempre contra nosotros:'));
c.push(...lista([
  'Tres propiedades comparaban una cuenta consigo misma y pasaban con el error dentro. Ahora el compilador lo avisa.',
  'La página del kanban llevó durante varias ediciones el título y las reglas de otra herramienta. Las pruebas miraban el dibujo; nadie miraba lo de alrededor.',
  'El ensayo 66 afirmaba que ninguna función usaba los recorridos ordenados. El conteo daba cero porque estaba mal hecho. Dos los usaban.',
  'Una de las dos formas de revisar propiedades daba por buena «2 + 2 == 5», porque un contraejemplo sin variables está vacío y se leía como que no había falla.',
]));
c.push(p('Por eso, desde la fase 7, cada comparación nueva se prueba metiendo errores a propósito. Varias no los vieron a la primera, y hubo que agregar el programa que faltaba.'));

c.push(h3('16. También hay que vigilar lo que debe rechazarse'));
c.push(p('Al arreglar el error que encontró el agente, el compilador empezó a aceptar 27 programas escritos en la fase 3 para engañarlo. Todas las pruebas seguían pasando, porque la regresión revisaba que lo válido siguiera siendo válido y ninguna de las trampas guardadas era de esa clase. Lo mostró un número del ensayo que cambió al medirlo por segunda vez. Un verificador se define por las dos listas, lo que acepta y lo que niega, y hasta la 9.58 la regresión solo cuidaba una.'));

c.push(h3('17. Las preguntas no llegan a cero, cambian de clase'));
c.push(p('Tres agentes escribieron la misma herramienta con la guía en español, cada uno después de contestar las dudas del anterior. Hicieron 14, 16 y 11 preguntas. No bajaron a cero, pero pasaron de cosas que la guía no decía a dudas de redacción, y varias resultaron ser errores del compilador. Una guía no se termina: se mide por la clase de preguntas que deja.'));

c.push(...caja('nota', ['La versión 19 decía que una marca protege solo si dice de qué. La 20 dice lo mismo de las pruebas: una prueba protege solo si se sabe qué error habría visto. Lo que dio esa seguridad fue siempre algo que no compartía nuestras suposiciones: otro camino, otra lengua, otro lector.'], 'Lo que cambió de fondo'));
};

module.exports.quine = function (H) {
const { c, p } = H;
c.push(p('Las últimas ediciones de Xyn permiten ver ese criterio en pequeño. Un mismo programa se ejecuta por tres caminos, un intérprete, JavaScript y WebAssembly, y se comparan 290,177 llamadas y 48,000 clics. Cuando los tres coinciden, nadie demostró que signifiquen lo mismo; se mostró que ninguna de esas observaciones los distingue. Y mientras no coincidieron, el que estaba mal fue casi siempre el que se usaba como referencia. Es una advertencia para quien firma: la equivalencia de conducta necesita testigos independientes, y el original también puede equivocarse.'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 20 pone a prueba la tesis de todo el documento. El programa que se guarda en una forma y se lee en la lengua de cada quien ya existe en tres lenguas: las ocho herramientas dan el mismo árbol en español, en alemán y en inglés, y al volver al español regresa el texto original, letra por letra. La capa de abajo también existe: las ocho corren en WebAssembly con el mismo dibujo que en JavaScript. Lo que costó no fue el árbol, sino lo de alrededor. Una lengua necesita todas sus palabras, un traductor que se niegue cuando un nombre cambia de sentido, errores que se entiendan y una guía que alcance. En Pentecostés cada quien escucha en su propia lengua; el relato no cuenta cuánto trabajo hay detrás de que nadie escuche a medias.'));
};
