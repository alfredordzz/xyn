const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle, Footer, Header, PageNumber, LevelFormat, TableOfContents } = require('docx');
const H = require('./helpers.js');
const { c, p, h1, h2, tabla, caja, link, fuente, nums, NEG, GRIS, AMARILLO, BRONCE } = H;

// ---------- Portada ----------
c.push(new Paragraph({ spacing: { before: 2400, after: 200 }, border: { left: { style: BorderStyle.SINGLE, size: 48, color: AMARILLO, space: 12 } }, children: [new TextRun({ text: 'LENGUAS, LENGUAJES Y SISTEMAS', bold: true, size: 28, color: BRONCE, characterSpacing: 60 })] }));
c.push(new Paragraph({ spacing: { after: 300 }, border: { bottom: { style: BorderStyle.SINGLE, size: 36, color: AMARILLO, space: 10 } }, children: [new TextRun({ text: 'La lengua común', bold: true, size: 64, color: NEG })] }));
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'De Babel a Pentecostés: lo que catorce lenguajes de programación, ocho lenguas humanas y tres sistemas operativos enseñan sobre cómo se entienden muchas lenguas sin volverse una, y por qué la lengua común de esta época es una traducción que se puede verificar, hasta donde la verificación es posible.', size: 28, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 700, after: 80 }, children: [new TextRun({ text: 'Alfredo Rodríguez Villarreal', size: 24, color: GRIS })] }));
c.push(new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Monterrey, diciembre de 2026 · Versión 13', size: 22, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 500 }, children: [new TextRun({ text: 'Este texto se redactó con ayuda de Claude, un modelo de Anthropic. Varios de los casos citados involucran a esa empresa, y conviene leerlo con esa salvedad. Todos los datos de los ejemplos son inventados.', italics: true, size: 20, color: GRIS })] }));

c.push(new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: 'Contenido', bold: true, size: 36, color: NEG })] }));
c.push(new TableOfContents('Contenido', { hyperlink: true, headingStyleRange: '1-2' }));

require('./argumento.js')(H);
c.push(new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: 'SEGUNDA PARTE', bold: true, size: 28, color: BRONCE, characterSpacing: 60 })] }));
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'El atlas', bold: true, size: 56, color: NEG })] }));
c.push(p('El material de consulta en que se apoya el argumento: los catorce lenguajes, las ocho lenguas, las tres casas y la especificación de Xyn. Cada ficha dice de dónde viene cada cosa, qué idea trajo, qué le costó y qué se conserva.'));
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
], [1000, 1000, 1000, 6360], { primeraCol: true }));
c.push(h2('Lo que existe hoy'));
c.push(...tabla(['Pieza', 'Estado'], [
  ['Intérprete y verificador', 'Unas 1,860 líneas de Python: léxico, árbol, verificador de tipos, efectos, contratos y casos completos, intérprete y generador de casos para las propiedades'],
  ['Traductor a JavaScript', 'Unas 260 líneas; traduce también las propiedades, que se revisan en segundos sobre el código de la página'],
  ['Dos idiomas', 'Español y alemán, con el mismo árbol en la ida y la vuelta'],
  ['Programas escritos', '425, con 1,755 propiedades en 366 de ellos; ninguno ha cambiado de significado en las ediciones 9.6 a 9.12'],
  ['Herramientas publicadas', 'Plan de embarques: 489 líneas, 60 funciones y 64 propiedades. Liberación a piso: 452 líneas, 55 funciones y 44 propiedades'],
  ['Guía', 'Edición 9.12, unas 245 líneas: lo único que lee un agente antes de escribir Xyn'],
  ['Siguiente paso', 'Un `segun` sobre números y textos, pedido por los dos agentes del ensayo 15'],
], [2600, 6760], { primeraCol: true }));

// ---------- Fuentes ----------
c.push(h1('Anexo C. Fuentes'));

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
F('La era de los agentes');
c.push(fuente(['Lesse y Orosz, ', link('How Anthropic builds software in 2026 with Katelyn Lesse', 'https://www.youtube.com/watch?v=9oNvKMd7xJo'), ', *The Pragmatic Engineer* (25 de noviembre de 2026), citado de la transcripción del video.']));
c.push(fuente(['Anthropic, ', link('Introducing Claude Fable 5.2 and Claude Mythos 5.2', 'https://www.anthropic.com/claude-fable-and-mythos-5-2'), ' (9 de noviembre de 2026).']));
c.push(fuente(['Karpathy, publicación en X sobre el inglés como lenguaje de programación (enero de 2023).']));

const doc = new Document({
  creator: 'Alfredo Rodríguez Villarreal',
  title: 'La lengua común. Catorce lenguajes de programación y el diseño de un lenguaje universal',
  features: { updateFields: true },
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
Packer.toBuffer(doc).then(buf => { fs.writeFileSync('La lengua comun - lenguajes de programacion (v13).docx', buf); console.log('ok'); });
