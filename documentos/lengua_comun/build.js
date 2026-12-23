const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle, Footer, Header, PageNumber, LevelFormat, TabStopType, LeaderType, InternalHyperlink } = require('docx');
const H = require('./helpers.js');
const { c, p, h1, h2, tabla, caja, link, fuente, nums, NEG, GRIS, AMARILLO, BRONCE } = H;

// ---------- Portada ----------
c.push(new Paragraph({ spacing: { before: 2400, after: 200 }, border: { left: { style: BorderStyle.SINGLE, size: 48, color: AMARILLO, space: 12 } }, children: [new TextRun({ text: 'LENGUAS, LENGUAJES Y SISTEMAS', bold: true, size: 28, color: BRONCE, characterSpacing: 60 })] }));
c.push(new Paragraph({ spacing: { after: 300 }, border: { bottom: { style: BorderStyle.SINGLE, size: 36, color: AMARILLO, space: 10 } }, children: [new TextRun({ text: 'La lengua común', bold: true, size: 64, color: NEG })] }));
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'De Babel a Pentecostés: lo que catorce lenguajes de programación, diecinueve lenguas humanas, la lengua de las matemáticas y tres sistemas operativos enseñan sobre cómo se entienden muchas lenguas sin volverse una, y por qué la lengua común de esta época es una traducción que se puede verificar, hasta donde la verificación es posible.', size: 28, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 700, after: 80 }, children: [new TextRun({ text: 'Alfredo Rodríguez Villarreal', size: 24, color: GRIS })] }));
c.push(new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Monterrey, diciembre de 2026 · Versión 21', size: 22, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 500 }, children: [new TextRun({ text: 'Este texto se redactó con ayuda de Claude, un modelo de Anthropic. Varios de los casos citados involucran a esa empresa, y conviene leerlo con esa salvedad. Todos los datos de los ejemplos son inventados.', italics: true, size: 20, color: GRIS })] }));

c.push(new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: 'Contenido', bold: true, size: 36, color: NEG })] }));
// LibreOffice no llena el índice automático: se escribe aquí con las páginas que hacer.sh lee del PDF anterior
const LUGAR_CONTENIDO = c.length;

require('./argumento.js')(H);
c.push(new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: 'SEGUNDA PARTE', bold: true, size: 28, color: BRONCE, characterSpacing: 60 })] }));
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'El atlas', bold: true, size: 56, color: NEG })] }));
c.push(p('El material de consulta en que se apoya el argumento: los catorce lenguajes, las diecinueve lenguas, la lengua de las matemáticas, las tres casas y la especificación de Xyn. Cada ficha dice de dónde viene cada cosa, qué idea trajo, qué le costó y qué se conserva.'));
require('./atlas.js')(H);

// ---------- Anexo ----------
c.push(h1('Anexo A. Los catorce lenguajes en una tabla'));
c.push(...tabla(['Lenguaje', 'Año y origen', 'Tipos', 'Memoria', 'Concurrencia', 'Idea central'], [
  ['Lisp', '1958, McCarthy, MIT', 'Dinámicos', 'Recolector', 'Según dialecto', 'El código es un dato'],
  ['C', '1972, Ritchie, Bell Labs', 'Estáticos débiles', 'Manual', 'Hilos de bibliotecas', 'Nada entre tú y la máquina'],
  ['SQL', '1974, Chamberlin y Boyce, IBM', 'Estáticos en el esquema', 'Del motor', 'Transacciones', 'Decir qué, no cómo'],
  ['C++', '1983, Stroustrup, Bell Labs', 'Estáticos', 'Manual y RAII', 'Hilos', 'Abstracción sin costo'],
  ['Erlang', '1986, Armstrong y otros, Ericsson', 'Dinámicos', 'Recolector por proceso', 'Procesos y mensajes', 'Que falle y se recupere'],
  ['Haskell', '1990, comité académico', 'Estáticos fuertes', 'Recolector', 'Hilos ligeros y STM', 'Pureza y tipos'],
  ['Python', '1991, van Rossum', 'Dinámicos', 'Recolector y conteo', 'Hilos; sin GIL opcional', 'Una forma obvia'],
  ['VBA', '1993, Microsoft', 'Dinámicos con declaración opcional', 'Conteo de referencias', 'Ninguna', 'Programar dentro de la herramienta'],
  ['Java', '1995, Gosling, Sun', 'Estáticos', 'Recolector', 'Hilos', 'Correr en cualquier lado'],
  ['JavaScript', '1995, Eich, Netscape', 'Dinámicos débiles', 'Recolector', 'Ciclo de eventos', 'El lenguaje del navegador'],
  ['Ruby', '1995, Matsumoto', 'Dinámicos', 'Recolector', 'Hilos con candado global', 'La felicidad de quien programa'],
  ['Go', '2009, Griesemer, Pike y Thompson, Google', 'Estáticos', 'Recolector', 'Gorrutinas y canales', 'Sencillo a propósito'],
  ['TypeScript', '2012, Hejlsberg, Microsoft', 'Graduales y estructurales', 'Recolector (de JavaScript)', 'Ciclo de eventos', 'Tipos que se agregan después'],
  ['Rust', '2015, Hoare y Mozilla', 'Estáticos fuertes', 'Propiedad y préstamo', 'Hilos revisados por el compilador', 'Control sin errores de memoria'],
], [1250, 2050, 1450, 1450, 1500, 1660], { primeraCol: true }));
c.push(p('Las fechas son las de la primera versión pública o la primera descripción publicada, salvo C++, que se tomó en 1983, cuando recibió su nombre.', { size: 20, color: GRIS }));

c.push(h1('Anexo B. De las tensiones a las fuerzas'));
c.push(p('Las versiones anteriores organizaban el análisis en siete tensiones de los lenguajes, ocho lecciones de las lenguas y lecciones de los sistemas operativos. Esta tabla muestra en qué fuerza quedó cada una.'));
c.push(...tabla(['Versiones anteriores', 'Origen', 'Fuerza en esta versión'], [
  ['Control contra seguridad', 'Lenguajes', 'Redundancia y economía; quien escribe y quien verifica'],
  ['Libertad contra garantía', 'Lenguajes', 'Redundancia y economía'],
  ['Sencillez contra expresividad', 'Lenguajes', 'Núcleo y periferia'],
  ['Pureza contra práctica', 'Lenguajes', 'Redundancia y economía'],
  ['Compartir contra aislar', 'Lenguajes', 'Núcleo y periferia'],
  ['Imperativo contra declarativo', 'Lenguajes', 'Quien escribe y quien verifica'],
  ['Escribir contra verificar', 'Lenguajes', 'Quien escribe y quien verifica'],
  ['La concordancia es redundancia útil', 'Lenguas', 'Redundancia y economía'],
  ['El sujeto implícito es inferencia', 'Lenguas', 'Redundancia y economía'],
  ['Lo arbitrario es complejidad accidental', 'Lenguas', 'Redundancia y economía'],
  ['El orden de lectura importa', 'Lenguas', 'Quien escribe y quien verifica'],
  ['Los registros ya existen', 'Lenguas', 'Núcleo y periferia'],
  ['Una norma, muchas variantes', 'Lenguas', 'Autoridad y uso'],
  ['Cerrado o abierto; quién decide', 'Sistemas', 'Autoridad y uso'],
  ['Conservar o renovar', 'Sistemas', 'Memoria y cambio'],
  ['Proteger o liberar', 'Sistemas', 'Redundancia y economía'],
], [3400, 1600, 4360], { primeraCol: true }));

// ---------- Anexo D ----------
c.push(h1('Anexo D. Bitácora de Xyn'));
c.push(p('Todo lo que se ha hecho con Xyn, en orden. Las versiones son las de este documento; las ediciones, las del prototipo y su guía. Cada paso salió de lo que el anterior dejó abierto.'));
c.push(h2('Del diseño al prototipo'));
c.push(...tabla(['Versión', 'Qué se hizo', 'Qué dejó'], [
  ['1 a 5', 'Diseño: catorce lenguajes de programación, ocho lenguas humanas, tres sistemas operativos y las interlinguas', 'Diez principios, tres registros y la idea de Xyn como interlingua diseñada de una traducción en tres capas'],
  ['6', 'Primer prototipo: una calculadora y diez experimentos', 'Atrapó los cuatro errores prometidos y mostró seis huecos: inferencia entre funciones, tipos refinados, unidades, tolerancias, alias y revisión en los puntos dinámicos'],
  ['7', 'Un juego de Pong en el navegador', 'Números declarados por módulo y una frontera con el anfitrión: 0 diferencias en 20,000 cuadros, y el JavaScript a mano de 111 a 32 líneas'],
  ['8', 'Tres generaciones de agentes aprendiendo Xyn uno del otro, con 20 programas de cadena de suministro', 'Vocabulario del dominio, una cartilla que viaja con los programas y palabras clave contextuales, porque `o` chocaba con la inicial de una orden'],
  ['9', 'Primera herramienta real: el planeador de embarques', 'Figuras, `aplanar`, patrones de lista y eventos con tipo; los rodeos para sacar un elemento, de 13 a 0'],
], [1000, 3900, 4460], { primeraCol: true }));
c.push(h2('De mantener a medir'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Pregunta y resultado'], [
  ['10', '2', '9.5', 'Agentes que no conocen Xyn mantienen el planeador igual de bien que en Python'],
  ['10', '3', '9.5', 'Con 24 errores sembrados, Xyn atrapa 12 y el Python habitual 8; once de doce errores de lógica pasan en los dos'],
  ['10', '4', '9.5', 'Escribir las reglas del negocio como propiedades sube a 23 o 24 de 24, en los dos lenguajes, y encuentra un defecto real'],
  ['10', '5', '9.5', 'Valores al azar por tipo no llegan a los estados que importan: ninguno embarca una orden'],
  ['10', '6', '9.5', 'Recorrer la herramienta con clics atrapa 24 de 24, con contraejemplos de dos clics; tarda 25 minutos'],
  ['10', '7', '9.5', 'Recordar lo calculado por funciones sin efectos baja la revisión a menos de un minuto'],
  ['11', '8', '9.6', 'Cuatro formas pedidas por los agentes acortan las propiedades entre 16 % y 18 %'],
  ['11', '9', '9.7', 'Las propiedades se revisan sobre el JavaScript de la página: mismo veredicto, de 15 a 40 veces más rápido'],
  ['11', '10', '9.7', 'Una segunda herramienta, el tablero de liberación, repite los resultados: 17 y 16 de 18 errores y cinco defectos reales'],
  ['12', '11', '9.8', '`todas`, `alguna` y rangos; con una frase en la guía, los dos agentes atrapan los 18 errores, incluido un indicador'],
], [1000, 1000, 1000, 6360], { primeraCol: true }));
c.push(h2('El lenguaje entero'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Forma nueva y resultado'], [
  ['13', '12', '9.9', 'Ramas de varias líneas en un `segun`: planeador de 583 a 530 líneas y de 74 a 61 funciones'],
  ['13', '13', '9.10', 'Recorrido con posición: 7 usos; desaparecen las funciones que contaban renglones'],
  ['13', '14', '9.11', '`menor_de` y `mayor_de`, 4 usos; `por`, pedido dos veces, 0 usos'],
  ['13', '15', '9.12', '«si» de una línea: 19 usos en las dos herramientas'],
  ['14', '16', '9.13', '`segun` con valores literales, casos unidos y `_`; dos agentes encuentran el mismo error del traductor'],
  ['14', '17', '9.13', 'Tercera herramienta, un gemelo digital de rines, escrita por un agente solo con la guía; 0 diferencias con una referencia'],
  ['14', '18', '9.14', '`es` y `Caso(..)`: 3 usos en el código; su lugar natural está en las pruebas'],
  ['14', '19', '9.14', 'Cuarta herramienta, un pronóstico de demanda: 306 de 306 combinaciones iguales a la referencia'],
  ['14', '20', '9.15', 'Expresiones en varias líneas: 110 partidas en las cuatro herramientas'],
  ['14', '21', '9.16', 'Operador al final y coma final; el verificador rechaza ahora un valor suelto en medio de una función'],
  ['14', '22', '9.17', 'Dos listas a la par y recorrido que acumula: el pronóstico deja sus funciones recursivas'],
], [1000, 1000, 1000, 6360], { primeraCol: true }));
c.push(h2('Quien revisa y nueve ideas'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Pregunta y resultado'], [
  ['15', '23', '9.17', 'Quinta herramienta, datos maestros: 19 de 19 hallazgos, pero dos reglas solo sirven con los datos de ejemplo'],
  ['15', '24', '9.18', 'Funciones de texto y `<` sobre textos: 200 de 200 variaciones iguales a la referencia'],
  ['15', '25', '9.19', 'Recorrido con un caso: ningún agente lo usa; lo pedían las pruebas, no las herramientas'],
  ['15', '26', '9.19', 'Un revisor que no ve el código atrapa 19 de 19 errores sembrados; las propiedades propias, 18'],
  ['15', '27', '9.20', 'Propiedades fijas e interfaz de pruebas; pruebas ocultas del pronóstico: 12 de 12'],
  ['15', '28', '9.20', 'Nueve ideas de la literatura; pilotos de Queneau y Perec con nueve agentes'],
  ['15', '29', '9.21', '`buscar`, Funes, Rayuela y Hofstadter: preguntas al lenguaje actual'],
  ['15', '30', '9.22', '`y`, `o` y coma al final siguen la línea; `cuando`; el piloto nuevo ya no tropieza'],
  ['15', '31', '9.23', '`casi_igual` y números chicos: de 16 a 19 de 23 errores atrapados al azar'],
  ['15', '32', '9.23', 'Fase 3: la prosa no se lee mejor que el código; los escenarios no piden forma nueva'],
  ['15', '33', '9.24', 'Vigencia en el tipo: 9 de 9 descuidos, 7 al compilar'],
  ['15', '34', '9.25', 'El origen de cada número: de 36 trampas de un agente quedan 5'],
], [1000, 1000, 1000, 6360], { primeraCol: true }));
c.push(h2('Traducir de ida y vuelta, y una regla de planta'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Pregunta y resultado'], [
  ['16', '35', '9.25', 'Un capítulo en 10 lenguas y un programa en 10 lenguajes, de ida y vuelta: la prosa pierde forma, el código pierde garantías'],
  ['16', '36', '9.26', 'Los tres tropiezos que coincidieron en los 10 agentes del regreso'],
  ['16', '37', '9.26', 'Regla de planta en el tablero de liberación: 7 de 18 trampas no compilan; dos rodeos'],
  ['16', '38', '9.27', 'Reloj en el modelo, `como medido`, origen por registro: el tablero sin rodeos; 22 de 32 trampas no compilan'],
  ['16', '39', '9.28', 'La regla en el plan de embarques: ninguna de 24 trampas pasa, pero la semana de ejemplo nunca llega a vencer un conteo'],
  ['16', '40', '9.29', '`como regreso` y errores que señalan el dato vencido: 21 de 29 trampas no compilan, ninguna pasa'],
], [1000, 1000, 1000, 6360], { primeraCol: true }));
c.push(h2('Medir lo que se cuenta, y un compilador por etapas'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Pregunta y resultado'], [
  ['17', '41', '9.30', 'Un agente que solo leyó la guía: de 39 intentos pasaban 6; quedan 29 que no compilan y 1 sin efecto'],
  ['17', '42', '9.31', 'Conteos que vencen a media semana y un botón para recontar; ninguna de 53 trampas pasa'],
  ['17', '43', '9.32', '`cuenta` y `regresa` como efectos, permitidos por evento en el anfitrión'],
  ['17', '44', '9.33', 'Unidades de medida; un error real en las pruebas del tablero'],
  ['17', '45', '9.34', 'Fechas y duraciones: dos fechas no se suman'],
  ['17', '46', '9.35', 'La puerta trasera de actualizar; de 53 intentos pasan 2, en texto y dibujo'],
  ['17', '47', '9.36', 'Unidades en figuras y textos; el tablero mostraba motores como «pz»'],
  ['17', '48', '9.37', 'Un MRP desde cero y las reglas en las seis herramientas; 75 trampas, 4 pasan'],
  ['17', '49', '9.38', 'Números con unidad, conversiones declaradas y seis mensajes reescritos'],
  ['17', '50', '9.39', 'Un compilador por etapas: diez archivos, errores con código, xync; nada cambió de significado'],
], [1000, 1000, 1000, 6360], { primeraCol: true }));
c.push(h2('La forma estable'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Pregunta y resultado'], [
  ['18', '51', '9.40', 'Un agente contra los números con unidad y las conversiones: de 56 intentos pasaban 5; ahora ninguno'],
  ['18', '52', '9.41', 'Un número escrito es una cuenta: las reglas que miraban la forma se rodeaban, las que miran qué es el número no'],
  ['18', '53', '9.42', 'Siete herramientas arregladas solo con los mensajes; dos mensajes reescritos'],
  ['18', '54', '9.43', 'La marca bajo la expresión exacta en 347 de 366 trampas'],
  ['18', '55', '9.44', 'Una herramienta de capacidad desde cero con la guía 9.44; propuesta de forma estable; origen simplificado'],
  ['18', '56', '9.45', 'Avisos en el lenguaje; la pantalla revisada contra lo que se calcula; de 48 trampas pasan 2'],
  ['19', '57', '9.46', 'Un dato que falta no es un cero: «o falta», Hay y Falta; de 54 intentos, ningún dañino'],
  ['19', '58', 'Fase 1', 'Un kanban escrito por un agente solo con la guía: 54 de 55 pruebas aparte, 10 dañinos cerrados, 8 huecos del lenguaje'],
  ['19', '59', '9.47', 'El tiempo en horas: la cuenta de un turno vuelve a revisarse; de 68 intentos, ningún dañino'],
  ['19', '60', '9.48', '«vencido por»: el pronóstico vencido ya no entra a la carga; de 43 intentos no pasa ninguno'],
  ['20', '61', '9.49', 'El aviso XP01: una propiedad que se prueba a sí misma; 13 anclas a mano'],
  ['20', '62', '9.50', 'La guía estable y su apéndice; tres agentes con la misma herramienta: 14, 16 y 11 preguntas'],
  ['20', '63', '9.51', 'Cada etapa del compilador declara qué usa y qué entrega'],
  ['20', '64', '9.52', 'WebAssembly, los números: 3,994 llamadas iguales bit a bit'],
  ['20', '65', '9.53', 'WebAssembly, registros y casos: 10,067 llamadas iguales'],
  ['20', '66', '9.54', 'WebAssembly, listas y recorridos: 17,471 llamadas iguales'],
  ['20', '67', '9.55', 'WebAssembly, textos: las 781 funciones de las herramientas, 290,177 llamadas iguales'],
  ['20', '68', '9.56', 'El anfitrión: 48,000 clics iguales en las ocho herramientas; el kanban corre en WebAssembly'],
  ['20', '69', '9.57', 'Xyn en inglés y el alemán completo; un programa usa un solo idioma'],
  ['20', '70', '9.58', 'Errores y guía en inglés; un agente escribe con ella; 27 programas que debían rechazarse'],
], [1000, 1000, 1000, 6360], { primeraCol: true }));
require('./version21.js').bitacora(H);
c.push(h2('Lo que existe hoy'));
c.push(...tabla(['Pieza', 'Estado'], [
  ['Compilador', 'Trece etapas en Python, unas 7,000 líneas, con el lector de archivos, cada una con su interfaz declarada; errores con código, columnas exactas y avisos, en español y en inglés; la línea de comandos xync y sus propias pruebas'],
  ['Tres caminos', 'Un intérprete de referencia, un traductor a JavaScript de unas 300 líneas y otro a WebAssembly de unas 1,400; los tres se comparan entre sí'],
  ['Tres idiomas', 'Español, alemán e inglés, con el mismo árbol en la ida y la vuelta; el alemán todavía recibe los errores en español'],
  ['Programas escritos', '275 programas válidos en el corpus, que se comparan en cada edición'],
  ['Herramientas publicadas', 'Ocho: liberación a piso (120 propiedades), plan de embarques (92), revisión de datos maestros (59), carga contra capacidad (57), gemelo digital de rines (53), supermercado de línea con kanban (50), pronóstico de demanda (48) y MRP (39). Las de liberación y datos maestros leen archivos. El kanban corre en WebAssembly; las otras siete, en JavaScript'],
  ['Guía', 'Edición 9.62, unas 710 líneas en español y 910 en inglés, que trae además una herramienta completa: lo único que lee un agente antes de escribir Xyn'],
  ['Xyn 10', 'Un lenguaje aparte y pequeño, para planeación: un motor, una guía de una página y 20 programas. Cerrado como experimento'],
  ['En Python', '`datosfirmes` 0.2, una biblioteca con las reglas de Xyn que sirvieron: leer sin adivinar, datos que vencen, datos que faltan y unidades'],
  ['Repositorio', 'alfredordzz/xyn, con cada cambio en una rama propia y su revisión'],
  ['Siguiente paso', 'Ninguno pendiente para el lenguaje: la búsqueda de una ventaja sobre Python está cerrada. Quedarían los errores y la guía en alemán, y medir con personas'],
], [2600, 6760], { primeraCol: true }));

// ---------- Anexo E ----------
require('./diccionario.js')(H);

// ---------- Fuentes ----------
c.push(h1('Anexo C. Fuentes'));
const X = 'https://github.com/alfredordzz/xyn/tree/main/experimentos/';

const F = t => c.push(h2(t));
F('La lengua perfecta');
c.push(fuente(['Génesis 11:1 a 9; Eco, *La búsqueda de la lengua perfecta* (1993); Leibniz, *Dissertatio de arte combinatoria* (1666) y sus escritos sobre la *characteristica universalis*; Zamenhof, *Lingvo internacia* (1887); Wittgenstein, *Tractatus logico-philosophicus* (1921), 5.6.']));
c.push(fuente(['Dijkstra, ', link('The Humble Programmer', 'https://www.cs.utexas.edu/~EWD/transcriptions/EWD03xx/EWD340.html'), ' (1972); Hoare, ', link('The Emperor’s Old Clothes', 'https://dl.acm.org/doi/10.1145/358549.358561'), ' (1981); Perlis, ', link('Epigrams on Programming', 'https://www.cs.yale.edu/homes/perlis-alan/quotes.html'), ' (1982).']));
F('Los lenguajes');
c.push(fuente(['Ritchie, ', link('The Development of the C Language', 'https://dl.acm.org/doi/10.1145/155360.155580'), ' (1993); Kernighan y Ritchie, *The C Programming Language* (1978); Stroustrup, ', link('A History of C++: 1979 to 1991', 'https://www.stroustrup.com/hopl2.pdf'), '.']));
c.push(fuente(['McCarthy, ', link('Recursive Functions of Symbolic Expressions and Their Computation by Machine', 'http://www-formal.stanford.edu/jmc/recursive.html'), ' (1960); Graham, ', link('Beating the Averages', 'https://paulgraham.com/avg.html'), ' (2001).']));
c.push(fuente(['Codd, ', link('A Relational Model of Data for Large Shared Data Banks', 'https://dl.acm.org/doi/10.1145/362384.362685'), ' (1970); Chamberlin y Boyce, ', link('SEQUEL: A Structured English Query Language', 'https://dl.acm.org/doi/10.1145/800296.811515'), ' (1974).']));
c.push(fuente(['Armstrong, ', link('Making reliable distributed systems in the presence of software errors', 'https://erlang.org/download/armstrong_thesis_2003.pdf'), ', tesis doctoral (2003).']));
c.push(fuente(['Hudak, Hughes, Peyton Jones y Wadler, ', link('A History of Haskell: Being Lazy with Class', 'https://dl.acm.org/doi/10.1145/1238844.1238856'), ' (2007); Wadler, ', link('Propositions as Types', 'https://homepages.inf.ed.ac.uk/wadler/papers/propositions-as-types/propositions-as-types.pdf'), ' (2015); Claessen y Hughes, ', link('QuickCheck', 'https://dl.acm.org/doi/10.1145/351240.351266'), ' (2000).']));
c.push(fuente(['van Rossum, ', link('A Brief Timeline of Python', 'https://python-history.blogspot.com/2009/01/brief-timeline-of-python.html'), ' (2009); Peters, ', link('PEP 20, The Zen of Python', 'https://peps.python.org/pep-0020/'), '; ', link('PEP 779, Criteria for supported status for free-threaded Python', 'https://peps.python.org/pep-0779/'), ' (2025).']));
c.push(fuente(['Ruby, ', link('About Ruby', 'https://www.ruby-lang.org/en/about/'), '; Stripe, ', link('Sorbet', 'https://sorbet.org/'), '.']));
c.push(fuente(['Microsoft, ', link('Macros from the internet are blocked by default in Office', 'https://learn.microsoft.com/en-us/microsoft-365-apps/security/internet-macros-blocked'), '; Gordon y Peyton Jones, ', link('LAMBDA: The ultimate Excel worksheet function', 'https://www.microsoft.com/en-us/research/blog/lambda-the-ultimatae-excel-worksheet-function/'), ' (2021).']));
c.push(fuente(['Gosling y McGilton, *The Java Language Environment* (1996); Hoare, ', link('Null References: The Billion Dollar Mistake', 'https://www.infoq.com/presentations/Null-References-The-Billion-Dollar-Mistake-Tony-Hoare/'), ' (2009).']));
c.push(fuente(['Pike, ', link('Go at Google: Language Design in the Service of Software Engineering', 'https://go.dev/talks/2012/splash.article'), ' (2012); ', link('Go FAQ', 'https://go.dev/doc/faq'), '; ', link('Go Proverbs', 'https://go-proverbs.github.io/'), '; Hoare, ', link('Communicating Sequential Processes', 'https://dl.acm.org/doi/10.1145/359576.359585'), ' (1978).']));
c.push(fuente(['Wirfs-Brock y Eich, ', link('JavaScript: The First 20 Years', 'https://dl.acm.org/doi/10.1145/3386327'), ' (2020).']));
c.push(fuente(['Siek y Taha, ', link('Gradual Typing for Functional Languages', 'http://scheme2006.cs.uchicago.edu/13-siek.pdf'), ' (2006); Hejlsberg, ', link('A 10x Faster TypeScript', 'https://devblogs.microsoft.com/typescript/typescript-native-port/'), ' (11 de marzo de 2025); InfoWorld, ', link('Go-based TypeScript 7.0 arrives', 'https://www.infoworld.com/article/4196378/go-based-typescript-7-0-arrives.html'), ' (2026); The New Stack, ', link('Go Power: Microsoft’s Bold Bet on Faster TypeScript Tools', 'https://thenewstack.io/?p=22780147'), '.']));
c.push(fuente(['Rust, ', link('Announcing Rust 1.0', 'https://blog.rust-lang.org/2015/05/15/Rust-1.0.html'), ' (2015); Corbet, ', link('The state of the kernel Rust experiment', 'https://lwn.net/Articles/1050174/'), ', LWN (13 de diciembre de 2025).']));
c.push(fuente(['Koka, ', link('The Koka Programming Language', 'https://koka-lang.github.io/'), '; Lattner y Adve, ', link('LLVM: A Compilation Framework for Lifelong Program Analysis and Transformation', 'https://llvm.org/pubs/2004-01-30-CGO-LLVM.html'), ' (2004); W3C, ', link('WebAssembly Core Specification', 'https://www.w3.org/TR/wasm-core-1/'), ' (2019).']));
F('Seguridad de memoria');
c.push(fuente(['Microsoft Security Response Center, ', link('A proactive approach to more secure code', 'https://msrc.microsoft.com/blog/2019/07/a-proactive-approach-to-more-secure-code/'), ' (2019); The Chromium Projects, ', link('Memory safety', 'https://www.chromium.org/Home/chromium-security/memory-safety/'), '.']));
F('Diseño y complejidad');
c.push(fuente(['Brooks, «No Silver Bullet» (1986); Rice, «Classes of Recursively Enumerable Sets and Their Decision Problems» (1953); Gabriel, ', link('Worse Is Better', 'https://www.dreamsongs.com/WorseIsBetter.html'), ' (1989 a 1991); Hickey, ', link('Simple Made Easy', 'https://www.infoq.com/presentations/Simple-Made-Easy/'), ' (2011).']));
F('Lenguas humanas y lenguas controladas');
c.push(fuente(['Chomsky, «Three models for the description of language» (1956); Backus y otros, «Report on the Algorithmic Language ALGOL 60» (1960); Shannon, «A Mathematical Theory of Communication» (1948); Twain, «The Awful German Language» (1880); Zuse, *Plankalkül* (1945, publicado en 1972).']));
c.push(fuente(['Dijkstra, ', link('On the foolishness of «natural language programming»', 'https://www.cs.utexas.edu/~EWD/transcriptions/EWD06xx/EWD667.html'), ' (hacia 1978); Iverson, ', link('Notation as a Tool of Thought', 'https://dl.acm.org/doi/10.1145/358896.358899'), ' (1980).']));
c.push(fuente(['Kuhn, ', link('A Survey and Classification of Controlled Natural Languages', 'https://arxiv.org/abs/1507.01701'), ' (2014), sobre Caterpillar Fundamental English y Caterpillar Technical English; Hayes, Maxwell y Schmandt, ', link('Controlled English Advantages for Translated and Original English Documents', 'https://mt-archive.net/90/CLAW-1996-Hayes.pdf'), ' (1996); Mitamura y Nyberg, ', link('Controlled English for Knowledge-Based MT: Experience with the KANT System', 'https://aclanthology.org/www.mt-archive.info/TMI-1995-Mitamura.pdf'), ' (1995).']));
c.push(fuente(['ASD STEMG, ', link('About ASD-STE100 Simplified Technical English', 'https://asd-ste100.org/about_STE.html'), '; Boeing, ', link('Simplified English Checker', 'https://www.boeing.com/company/simplified-english-checker'), '.']));
c.push(fuente(['Hermans, ', link('Hedy: A Gradual Language for Programming Education', 'https://www.hedy.org/research/Hedy_A_Gradual_Language_for_Programming_Education_2020.pdf'), ' (2020); van der Storm y Hermans, ', link('Gradual grammars: Syntax in levels and locales', 'https://doi.org/10.1145/3567512.3567524'), ' (2022); ', link('discusión sobre palabras clave en otros idiomas', 'https://github.com/hedyorg/hedy/discussions/776'), ' en el repositorio de Hedy.']));
F('Sistemas operativos');
c.push(fuente(['Ritchie y Thompson, ', link('The UNIX Time-Sharing System', 'https://dl.acm.org/doi/10.1145/361011.361061'), ' (1974); IEEE, POSIX, norma 1003.1 (1988); The Open Group, registro de productos con certificación UNIX 03, que incluye macOS desde 2007.']));
c.push(fuente(['Raymond, ', link('The Cathedral and the Bazaar', 'http://www.catb.org/~esr/writings/cathedral-bazaar/'), ' (1997); Stallman, ', link('The GNU Manifesto', 'https://www.gnu.org/gnu/manifesto.html'), ' (1985); Torvalds, anuncio de Linux en comp.os.minix (25 de agosto de 1991); ', link('Linux.org, página de descargas', 'https://www.linux.org/pages/download/'), '.']));
c.push(fuente(['Spolsky, ', link('How Microsoft Lost the API War', 'https://www.joelonsoftware.com/2004/06/13/how-microsoft-lost-the-api-war/'), ' (2004); Microsoft, ', link('The Windows Subsystem for Linux is now open source', 'https://blogs.windows.com/windowsdeveloper/2025/05/19/the-windows-subsystem-for-linux/'), ' (19 de mayo de 2025).']));
c.push(fuente(['Ars Technica, ', link('macOS 27 requires Apple Silicon, as Apple draws down the Intel Mac era', 'https://arstechnica.com/gadgets/2026/06/macos-27-requires-apple-silicon-as-apple-draws-down-the-intel-mac-era/'), ' (8 de junio de 2026); MacRumors, ', link('macOS Golden Gate Marks the End of an Era', 'https://www.macrumors.com/2026/09/14/macos-golden-gate-marks-the-end-of-an-era-2/'), ' (2026).']));
c.push(fuente(['StatCounter, ', link('Desktop Operating System Market Share Worldwide', 'https://gs.statcounter.com/os-market-share/desktop/worldwide/'), ' (agosto de 2026); TOP500, ', link('listas de supercomputadoras', 'https://www.top500.org/lists/top500/'), '; LWN, ', link('The state of the kernel Rust experiment', 'https://lwn.net/Articles/1050174/'), ' (2025).']));
F('Interlinguas');
c.push(fuente(['Génesis 11:1 a 9; Hechos de los Apóstoles 2:1 a 11.']));
c.push(fuente(['Johnson y otros, ', link('Google’s Multilingual Neural Machine Translation System: Enabling Zero-Shot Translation', 'https://arxiv.org/abs/1611.04558'), ', *Transactions of the ACL* 5 (2017).']));
c.push(fuente(['Anthropic, ', link('Tracing the thoughts of a large language model', 'https://www.anthropic.com/research/tracing-thoughts-language-model'), ' (27 de marzo de 2025); ', link('Tracing Multilingual Representations in LLMs with Cross-Layer Transcoders', 'https://arxiv.org/abs/2511.10840'), ' (2025).']));
c.push(fuente(['Mitamura, Nyberg y Carbonell, ', link('KANT: Knowledge-Based, Accurate Natural Language Translation', 'https://aclanthology.org/www.mt-archive.info/AMTA-1994-Mitamura.pdf'), ' (1994).']));
F('Traducción y límites de la verificación');
c.push(fuente(['Quine, *Word and Object* (1960), capítulo 2; Eco, *Dire quasi la stessa cosa* (2003), en español *Decir casi lo mismo*; Benjamin, «Die Aufgabe des Übersetzers» (1923).']));
c.push(fuente(['Gödel, «Über formal unentscheidbare Sätze…» (1931); Turing, ', link('On Computable Numbers, with an Application to the Entscheidungsproblem', 'https://www.cs.virginia.edu/~robins/Turing_Paper_1936.pdf'), ' (1936); Rice (1953).']));
c.push(fuente(['Klein y otros, ', link('seL4: Formal Verification of an OS Kernel', 'https://trustworthy.systems/publications/papers/Klein_EHACDEEKNSTW_09.pdf'), ' (2009) y ', link('estadísticas de la demostración', 'https://trustworthy.systems/projects/OLD/l4.verified/numbers'), '.']));
F('Lenguas fuera de la familia indoeuropea');
c.push(fuente(['INEGI, Censo de Población y Vivienda 2020, citado en ', link('Milenio, «¿Cuánta población indígena y afrodescendiente hay en México?»', 'https://amp.milenio.com/politica/comunidad/cuantos-indigenas-y-afrodescendientes-hay-en-mexico-inegi-2021'), '; León-Portilla, *La filosofía náhuatl* (1956); Ferguson, «Diglossia», *Word* 15 (1959).']));
F('La lengua de las matemáticas');
c.push(fuente(['Nesselmann, *Versuch einer kritischen Geschichte der Algebra* (1842); Heath, *A History of Greek Mathematics*, vol. 2 (1921); Høyrup, ', link('Embedding: Another case of stumbling progress', 'https://rucforsk.ruc.dk/ws/portalfiles/portal/56748960/Hoyrup_2015_Embedding_Another_case_of_stumbling_progress_Preprint_S.pdf'), ' (2015).']));
c.push(fuente(['MacTutor, ', link('Brahmagupta', 'https://mathshistory.st-andrews.ac.uk/Biographies/Brahmagupta/'), ', ', link('Al-Khwarizmi', 'https://mathshistory.st-andrews.ac.uk/Biographies/Al-Khwarizmi/'), ', ', link('Fibonacci', 'https://mathshistory.st-andrews.ac.uk/Biographies/Fibonacci/'), ' y ', link('Earliest Uses of Symbols for Variables', 'https://mathshistory.st-andrews.ac.uk/Miller/mathsym/variables/'), '; Nature, ', link('Fibonacci’s real mathematical legacy', 'https://blogs.nature.com/aviewfromthebridge/2017/04/20/fibonaccis-mathematical-legacy/'), ' (2017).']));
c.push(fuente(['Sobre el cero maya: ', link('arXiv 2005.10207', 'https://arxiv.org/abs/2005.10207'), ' (2020); MAA Convergence, ', link('Maya Cycles of Time', 'https://old.maa.org/press/periodicals/convergence/maya-cycles-of-time-maya-number-system'), '.']));
c.push(fuente(['Recorde, *The Whetstone of Witte* (1557); Swetz y Katz, ', link('Mathematical Treasures: Robert Recorde’s Whetstone of Witte', 'https://old.maa.org/press/periodicals/convergence/mathematical-treasures-robert-recordes-whetstone-of-witte'), ', MAA Convergence (2011); Strick, ', link('Robert Recorde', 'https://mathshistory.st-andrews.ac.uk/Strick/recorde.pdf'), '.']));
c.push(fuente(['Babbage, *Passages from the Life of a Philosopher* (1864), cap. 4.']));
c.push(fuente(['Encyclopaedia Britannica, ', link('Leonhard Euler', 'https://www.britannica.com/biography/Leonhard-Euler'), '; MacTutor, ', link('Nicolas Bourbaki', 'https://mathshistory.st-andrews.ac.uk/DSB/Bourbaki.pdf'), '; CNRS, ', link('Bourbaki and the Foundations of Modern Mathematics', 'https://news.cnrs.fr/node/1166'), ' (2017).']));
c.push(fuente(['Anthropic, ', link('Formalizing Fermat’s Last Theorem', 'https://www.anthropic.com/research/formalizing-fermats-last-theorem'), ' (4 de septiembre de 2026); ', link('Formalizing Fermat’s Last Theorem in Lean: a timeline', 'https://www-cdn.anthropic.com/9e431dff043da6538d99d6c2d231b670aa3da263.pdf'), '.']));
F('Lenguas del mundo');
c.push(fuente(['Haviland, ', link('Guugu Yimithirr Cardinal Directions', 'https://pages.ucsd.edu/~jhaviland/Publications/ETHOSw.Diags.pdf'), ', Ethos (1998); Levinson, ', link('Language and cognition: The cognitive consequences of spatial description in Guugu Yimithirr', 'https://forms.mpi.nl/node/45266'), ' (1997).']));
c.push(fuente(['UNESCO, ', link('El silbo gomero, lenguaje silbado de la isla de La Gomera', 'https://ich.unesco.org/es/RL/el-silbo-gomero-lenguaje-silbado-de-la-isla-de-la-gomera-canarias-00172'), ' (2009).']));
c.push(fuente(['The Canadian Encyclopedia, ', link('Inuktitut', 'https://thecanadianencyclopedia.ca/en/article/inuktitut'), ' e ', link('Inuktitut Words for Snow and Ice', 'https://thecanadianencyclopedia.ca/en/article/inuktitut-words-for-snow-and-ice'), '; Kaplan, ', link('Inuit Snow Terms', 'https://www.uaf.edu/anlc/research-and-resources/resources/archives/inuit_snow_terms.php'), '; CBC, ', link('A question of legacy: Cree writing and the origin of the syllabics', 'https://newsinteractives.cbc.ca/longform/a-question-of-legacy-cree-writing-and-the-origin-of-the-syllabics'), ' (2020).']));
c.push(fuente(['Library of Congress, ', link('How Hawaiians Saved Their Language', 'https://blogs.loc.gov/folklife/2017/05/how-hawaiians-saved-their-language/'), ' (2017); Everett, ', link('Evidence for Direct Geographic Influences on Linguistic Sounds: The Case of Ejectives', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3680446'), ', PLOS ONE (2013); Liberman, ', link('High-altitude ejectives', 'https://languagelog.ldc.upenn.edu/nll/?p=4685'), ', Language Log (2013).']));
c.push(fuente(['Yoneda, ', link('Traces of Indian Ocean Trade in the Swahili Language', 'https://doi.org/10.18910/101089'), ' (2025); Contini-Morava, ', link('Noun Classification in Swahili', 'https://www2.iath.virginia.edu/swahili/oldversion/swahili.html'), '.']));
c.push(fuente(['Ethnologue, ', link('Papua New Guinea', 'https://www.ethnologue.com/country/PG'), '; Ministry for Pacific Peoples, ', link('Papua New Guinea Tok Pisin Language Guide', 'https://www.mpp.govt.nz/assets/2026-pacific-language-week-assets/Papua-New-Guinea-Pidgin-Language-Week/2026-MPP-Pacific-Language-Guide-PNG-Tok-Pisin.pdf'), ' (2026).']));
c.push(fuente(['Heggarty, ', link('An Overview of Quechua', 'https://lingweb.eva.mpg.de/quechua/Eng/Main/i_ABOUT.HTM'), '; Faller, ', link('Semantics and Pragmatics of Evidentials in Cuzco Quechua', 'https://personalpages.manchester.ac.uk/staff/Martina.T.Faller/documents/Thesis-A4.pdf'), ', tesis doctoral (2002).']));
c.push(fuente(['Kiparsky, ', link('Pāṇini', 'https://web.stanford.edu/~kiparsky/Papers/panini_hist_of_phon_handbook.pdf'), '; Ingerman, «Panini-Backus form suggested», Communications of the ACM (1967); Kiparsky y Penn, ', link('On the Formal Properties of the Aṣṭādhyāyī', 'https://preview.aclanthology.org/retraction/C12-2092.pdf'), ' (2012).']));
c.push(fuente(['Google Arts & Culture, ', link('Hangeul: Voices of Diversity', 'https://artsandculture.google.com/story/2wWhA_i3nE_2Jw'), '; National Geographic, ', link('Hebrew wasn’t spoken for 2,000 years. Here’s how it was revived', 'https://www.nationalgeographic.com/history/article/hebrew-wasnt-spoken-for-2000-years-heres-how-it-was-revived'), ' (2023).']));
c.push(fuente(['Senghas y Coppola, «Children creating language», Psychological Science (2001); Coppola, ', link('Sociolinguistic sketch: Nicaraguan Sign Language and homesign systems in Nicaragua', 'https://languagecreationlab.uconn.edu/wp-content/uploads/sites/644/2021/02/Coppola_2020_Sociolinguistic_Sketch_NSL_Nicaraguan_Homesign.pdf'), ' (2020).']));
F('La simulación');
c.push(fuente(['Rodríguez Villarreal, *Simulación: una calculadora en Xyn*, complemento de este documento (diciembre de 2026), y la página «Pong en Xyn», con la primera y la segunda versión del juego (diciembre de 2026).']));
c.push(fuente(['Czaplicki, ', link('Elm: Concurrent FRP for Functional GUIs', 'https://elm-lang.org/assets/papers/concurrent-frp.pdf'), ', tesis de licenciatura, Universidad de Harvard (2012).']));
c.push(fuente(['Rodríguez Villarreal, *Cómo nacen las lenguas: paralelos para Xyn* y *Tres generaciones de Xyn: experimento 1*, complementos de este documento (diciembre de 2026).']));
c.push(fuente(['Rodríguez Villarreal, ', link('Plan de embarques en Xyn', 'https://claude.ai/artifact/Diy8CqewWcZrLWSRzsPj7B'), ', la herramienta de las versiones 9 a 13, con su código (diciembre de 2026).']));
c.push(fuente(['Rodríguez Villarreal, ', link('Liberación a piso en Xyn', 'https://claude.ai/artifact/G5DAR9wPVzFqQ71F9yXcmE'), ', la segunda herramienta, de las versiones 11 a 13, con su código (diciembre de 2026).']));
c.push(fuente(['Rodríguez Villarreal, *Mantener una herramienta en Xyn: ensayo 2*, *Errores sembrados en Xyn y en Python: ensayo 3*, *Reglas del negocio como propiedades: ensayo 4*, *Propiedades con tipos propios: ensayo 5*, *Recorrer la herramienta como un usuario: ensayo 6*, *Recorridos rápidos: ensayo 7*, *Lo que pedían los agentes: ensayo 8*, *Revisar el código que corre: ensayo 9*, *Una segunda herramienta: ensayo 10*, *Para toda orden: ensayo 11*, *Ramas de varias líneas: ensayo 12*, *Saber en qué renglón va: ensayo 13*, *Lo que se pidió y no se usó: ensayo 14* y *Lo que cabe en una línea: ensayo 15*, complementos de este documento (diciembre de 2026).']));
c.push(fuente(['Claessen y Hughes, ', link('QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs', 'https://dl.acm.org/doi/10.1145/351240.351266'), ', ICFP (2000), el origen de las propiedades probadas con casos al azar y de la simplificación de contraejemplos.']));
c.push(fuente(['The Rust Reference, ', link('Slice patterns', 'https://doc.rust-lang.org/reference/patterns.html#slice-patterns'), ', el modelo de los patrones de lista.']));
c.push(fuente(['Kirby, Cornish y Smith, ', link('Cumulative cultural evolution in the laboratory', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC2504810'), ', *PNAS* 105 (2008); Lieberman y otros, ', link('Quantifying the evolutionary dynamics of language', 'https://www.nature.com/articles/nature06137'), ', *Nature* 449 (2007); Ren y otros, ', link('Bias Amplification in Language Model Evolution', 'https://arxiv.org/abs/2404.04286'), ', NeurIPS (2024).']));
F('Las nueve ideas');
c.push(fuente(['Queneau, *Exercices de style* (1947); Perec, *La Disparition* (1969); Borges, «Funes el memorioso» (1942) y «El jardín de senderos que se bifurcan» (1941); Cortázar, *Rayuela* (1963); Pynchon, *Gravity’s Rainbow* (1973); Hofstadter, *Gödel, Escher, Bach* (1979).']));
c.push(fuente(['Rodríguez Villarreal, ensayos 23 a 34, de *Una regla que solo sirve con estos datos* a *De dónde viene un número*, complementos de este documento (diciembre de 2026), en el repositorio alfredordzz/xyn.']));
c.push(fuente(['Rodríguez Villarreal, ensayos 35 a 70, de *Lo que se pierde al traducir* a *Aprender Xyn en inglés*, complementos de este documento (diciembre de 2026), en el repositorio alfredordzz/xyn.']));
c.push(fuente(['Rodríguez Villarreal, ensayos 71 a 76, de *Datos que llegan en un archivo* a *Más corto no es más barato* (diciembre de 2026), y los registros de ', link('Xyn contra Python', X + 'edicion963_comparacion'), ', ', link('Xyn 10', X + 'edicion1000_uso'), ', ', link('el programa largo', X + 'programa_largo'), ' y ', link('los huecos', X + 'huecos'), ', cada uno con la regla escrita antes de medir.']));
c.push(fuente(['Okrent, ', link('The Guy Who Tried to Edit English', 'https://mentalfloss.com/article/63973/guy-who-tried-edit-english'), ', *Mental Floss*, sobre el Basic English de Charles Ogden y sus 850 palabras; ', link('Basic English', 'https://en.wikipedia.org/wiki/Basic_English'), ', Wikipedia.']));
F('La era de los agentes');
c.push(fuente(['Lesse y Orosz, ', link('How Anthropic builds software in 2026 with Katelyn Lesse', 'https://www.youtube.com/watch?v=9oNvKMd7xJo'), ', *The Pragmatic Engineer* (25 de noviembre de 2026), citado de la transcripción del video.']));
c.push(fuente(['Anthropic, ', link('Introducing Claude Fable 5.2 and Claude Mythos 5.2', 'https://www.anthropic.com/claude-fable-and-mythos-5-2'), ' (9 de noviembre de 2026).']));
c.push(fuente(['Karpathy, publicación en X sobre el inglés como lenguaje de programación (enero de 2023).']));

const paginas = fs.existsSync('paginas.json') ? JSON.parse(fs.readFileSync('paginas.json')) : [];
const fuentes = H.titulos.findIndex(t => t[1].startsWith('Anexo C'));  // de las fuentes, solo el título
c.splice(LUGAR_CONTENIDO, 0, ...H.titulos.slice(0, fuentes + 1).map(([nivel, texto, id], i) => new Paragraph({
  spacing: { before: nivel === 1 ? 100 : 0, after: 20 }, indent: { left: nivel === 1 ? 0 : 280, right: 500 },
  tabStops: [{ type: TabStopType.RIGHT, position: 9360, leader: LeaderType.DOT }],
  children: [new InternalHyperlink({ anchor: id, children: [new TextRun({ text: texto, bold: nivel === 1, size: 20, color: GRIS }), new TextRun({ text: '\t' + (paginas[i] || ''), size: 20, color: GRIS })] })],
})));

const doc = new Document({
  creator: 'Alfredo Rodríguez Villarreal',
  title: 'La lengua común. Catorce lenguajes de programación y el diseño de un lenguaje universal',
  styles: {
    default: { document: { run: { font: 'Calibri', size: 23, color: '1F2937' } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 36, bold: true, color: NEG }, paragraph: { spacing: { before: 0, after: 240 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 26, bold: true, color: GRIS }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 24, bold: true, color: GRIS }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    ...nums.map(r => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] })),
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'La lengua común. Lenguajes, lenguas y sistemas', size: 16, color: '9CA3AF', italics: true })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '6B7280' })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync('La lengua comun - lenguajes de programacion (v21).docx', buf); console.log('ok'); });
