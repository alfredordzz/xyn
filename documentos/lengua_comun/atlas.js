module.exports = function (H) {
const { c, p, h1, h2, h3, lista, caja, tabla, codigo } = H;
c.push(h1('Atlas I. Catorce lenguajes'));
c.push(p('Los lenguajes no aparecieron en el vacío: cada uno respondió a un problema de su época y a las máquinas que había. Conviene agruparlos por la pregunta que intentaban contestar, no solo por fecha.'));
c.push(...tabla(['Familia', 'Pregunta', 'Lenguajes'], [
  ['La máquina', '¿Cómo hablarle al hardware sin perder el control?', 'C (1972), C++ (1983)'],
  ['Las ideas', '¿Cómo pensar la computación con rigor?', 'Lisp (1958), SQL (1974), Erlang (1986), Haskell (1990)'],
  ['Las personas', '¿Cómo hacer que programar sea legible y agradable?', 'Python (1991), Ruby (1995)'],
  ['Las empresas', '¿Cómo construir software grande con equipos grandes?', 'VBA (1993), Java (1995), Go (2009)'],
  ['La web', '¿Cómo programar el navegador, y después todo lo demás?', 'JavaScript (1995), TypeScript (2012)'],
  ['La seguridad', '¿Cómo tener el control de C sin sus errores?', 'Rust (2015)'],
], [1700, 4200, 3460], { primeraCol: true }));

// --- La máquina
c.push(h2('La máquina'));
c.push(h3('C: el lenguaje que no esconde nada'));
c.push(p('**Origen.** Dennis Ritchie lo creó en los Laboratorios Bell entre 1969 y 1973 para reescribir Unix, que hasta entonces estaba en ensamblador. El libro de Kernighan y Ritchie, de 1978, lo volvió el idioma común de la programación de sistemas.'));
c.push(p('**La idea.** Un lenguaje apenas por encima de la máquina: memoria que se pide y se libera a mano, apuntadores que señalan direcciones exactas, y casi nada entre lo que escribes y lo que ejecuta el procesador. Es portable, pequeño y rápido, y por eso medio siglo después sigue debajo de casi todo: sistemas operativos, bases de datos, intérpretes de otros lenguajes, incluido el de Python.'));
c.push(...codigo(`int total = 0;
for (int i = 0; i < n; i++)
    if (demanda[i] > 100) total += demanda[i];`, 'C'));
c.push(p('**El precio.** C confía por completo en quien programa, y quien programa se equivoca. Leer fuera de un arreglo, usar memoria ya liberada o liberarla dos veces son errores que el compilador no atrapa y que se vuelven fallas de seguridad. Microsoft ha reportado que cerca de 70% de las vulnerabilidades que corrige cada año vienen de errores de memoria, y el proyecto Chromium reporta una proporción parecida.'));
c.push(p('**Lo que conserva Xyn.** La posibilidad de bajar hasta la máquina cuando haga falta, y la interoperabilidad con C, porque medio siglo de código escrito en C no va a desaparecer.'));

c.push(h3('C++: abstracción sin costo'));
c.push(p('**Origen.** Bjarne Stroustrup empezó en 1979 «C con clases» en los mismos Laboratorios Bell; en 1983 se llamó C++. Quería la organización de Simula, el primer lenguaje orientado a objetos, con la velocidad de C.'));
c.push(p('**La idea.** El principio de costo cero: lo que no usas no lo pagas, y lo que usas no podrías escribirlo mejor a mano. De C++ viene una idea que Rust heredaría después: **RAII**, que un recurso se libera solo cuando el objeto que lo posee deja de existir. Plantillas, clases y una biblioteca estándar enorme permiten escribir abstracciones de alto nivel que compilan a código tan rápido como C.'));
c.push(...codigo(`auto total = std::accumulate(d.begin(), d.end(), 0,
    [](int s, int x) { return x > 100 ? s + x : s; });`, 'C++'));
c.push(p('**El precio.** C++ es quizá el lenguaje más grande que se usa en serio: tiene varias maneras de hacer casi todo, conserva los peligros de memoria de C y sus mensajes de error pueden ocupar páginas. Muchos equipos usan un subconjunto pactado del lenguaje, lo que es una forma de admitir que nadie lo domina completo.'));
c.push(p('**Lo que conserva Xyn.** El principio de costo cero y RAII. Lo que rechaza: el tamaño. Si un lenguaje necesita que cada empresa elija un subconjunto, el lenguaje es el problema.'));

// --- Las ideas
c.push(h2('Las ideas'));
c.push(h3('Lisp: el código es un dato'));
c.push(p('**Origen.** John McCarthy lo describió en 1958 y lo publicó en 1960 en un artículo sobre funciones recursivas de expresiones simbólicas. Es el segundo lenguaje de alto nivel más antiguo que sigue en uso, después de FORTRAN, y fue el lenguaje de la inteligencia artificial durante décadas.'));
c.push(p('**La idea.** En Lisp, el programa y los datos tienen la misma forma: listas entre paréntesis. Eso permite que un programa escriba y transforme otros programas, lo que se llama **macros**. De Lisp vienen además la recolección automática de basura, que McCarthy inventó para él, la evaluación interactiva en una consola, conocida como REPL, y las funciones como valores que se pasan de un lado a otro.'));
c.push(...codigo(`(reduce #'+ (remove-if-not (lambda (x) (> x 100)) demanda))`, 'Common Lisp'));
c.push(p('**El precio.** Los paréntesis espantan a muchos, y la libertad de las macros permite que cada equipo invente su propio dialecto, que nadie más entiende. Paul Graham escribió que Lisp fue su arma secreta en una empresa de los noventa, pero también que la mayoría de los programadores no ve lo que le falta a su lenguaje hasta que conoce uno más poderoso: la llamó **la paradoja de Blub**.'));
c.push(p('**Lo que conserva Xyn.** El REPL, las funciones como valores y unas macros limitadas e higiénicas, que no pueden capturar por accidente los nombres del código que las rodea.'));

c.push(h3('SQL: decir qué, no cómo'));
c.push(p('**Origen.** Edgar Codd, en IBM, publicó en 1970 el modelo relacional: los datos viven en tablas y se consultan con álgebra. En 1974 Donald Chamberlin y Raymond Boyce crearon SEQUEL, que por un problema de marca se volvió SQL.'));
c.push(p('**La idea.** Es un lenguaje **declarativo**: describes el resultado que quieres, no los pasos para obtenerlo, y el motor de la base de datos decide el mejor camino. Es la idea más exitosa de este documento: medio siglo después, casi todos los sistemas de datos del mundo hablan algún dialecto de SQL, y es el lenguaje que más se usa en cadena de suministro aunque mucha gente no lo llame programar.'));
c.push(...codigo(`SELECT SUM(cantidad) FROM demanda WHERE cantidad > 100;`, 'SQL'));
c.push(p('**El precio.** SQL vive separado del resto del programa: casi siempre se escribe como texto dentro de otro lenguaje, sin que ese lenguaje pueda revisar si la consulta está bien. De ahí vienen errores de tipos que solo aparecen al ejecutar, y la inyección de SQL, uno de los ataques más viejos y comunes. Además, cada base de datos tiene su propio dialecto.'));
c.push(p('**Lo que conserva Xyn.** Las consultas declarativas como parte del lenguaje, revisadas por el compilador igual que el resto del código, y no como texto pegado.'));

c.push(h3('Erlang: que falle'));
c.push(p('**Origen.** Joe Armstrong, Robert Virding y Mike Williams lo crearon en Ericsson a partir de 1986 para programar centrales telefónicas, que no pueden apagarse nunca. Se liberó como código abierto en 1998.'));
c.push(p('**La idea.** En lugar de intentar que nada falle, Erlang acepta que todo falla y organiza el sistema para recuperarse. Los programas son miles de **procesos** ligeros y aislados que no comparten memoria y se comunican con mensajes. Si uno falla, no arrastra a los demás: un **supervisor** lo detecta y lo reinicia. A esta filosofía se le llama «que falle» (*let it crash*). Ericsson llegó a citar, para uno de sus conmutadores, una disponibilidad de nueve nueves, 99.9999999%.'));
c.push(...codigo(`Total = lists:sum([X || X <- Demanda, X > 100]).`, 'Erlang'));
c.push(p('**El precio.** Erlang es lento para cálculos numéricos, su sintaxis viene de Prolog y resulta extraña, y su tipado dinámico deja pasar errores que otros lenguajes atrapan. Elixir, construido sobre la misma máquina virtual, suavizó la sintaxis sin perder la idea.'));
c.push(p('**Lo que conserva Xyn.** Los procesos aislados, los mensajes y los supervisores. Es la mejor respuesta que existe a la concurrencia, y la que mejor se parece a una planta: cada estación hace lo suyo y, si una se detiene, la línea sabe qué hacer.'));

c.push(h3('Haskell: pureza y tipos'));
c.push(p('**Origen.** En 1987 un comité de investigadores acordó unificar los muchos lenguajes funcionales que había; en 1990 publicaron Haskell, nombrado por el lógico Haskell Curry.'));
c.push(p('**La idea.** Las funciones son **puras**: con la misma entrada dan siempre la misma salida y no tocan nada fuera de ellas. Leer un archivo, escribir en pantalla o consultar una base de datos son **efectos**, y el sistema de tipos obliga a declararlos. Su sistema de tipos es tan fuerte que, como dice el chiste, si compila probablemente funciona. Detrás está la correspondencia de Curry y Howard: un tipo es una proposición y un programa que lo cumple es su demostración, la misma idea que permite a Lean comprobar teoremas.'));
c.push(...codigo(`total = sum (filter (> 100) demanda)`, 'Haskell'));
c.push(p('**El precio.** Haskell exige aprender conceptos abstractos, como las mónadas, antes de poder escribir un programa común, y su evaluación perezosa, que calcula las cosas solo cuando hacen falta, hace difícil predecir cuánta memoria usará un programa. Es más influyente que usado: sus ideas viven en Rust, en Swift, en TypeScript y en Scala.'));
c.push(p('**Lo que conserva Xyn.** Los tipos algebraicos, las funciones puras por omisión y la declaración de efectos. Lo que rechaza: la pereza por omisión y la exigencia de teoría antes de escribir la primera línea.'));

// --- Las personas
c.push(h2('Las personas'));
c.push(h3('Python: una forma obvia de hacerlo'));
c.push(p('**Origen.** Guido van Rossum empezó a escribirlo en la Navidad de 1989 como pasatiempo, y lo publicó en 1991. Lo nombró por el grupo de comedia Monty Python.'));
c.push(p('**La idea.** La legibilidad primero. La sangría es parte de la sintaxis, así que el código se ve como se ejecuta. El *Zen de Python*, escrito por Tim Peters, resume su ética: debería haber una forma obvia de hacerlo, y de preferencia solo una. Con su biblioteca estándar, que «viene con las pilas incluidas», y después NumPy, pandas y PyTorch, se volvió el lenguaje de los datos, de la ciencia y de la inteligencia artificial.'));
c.push(...codigo(`total = sum(x for x in demanda if x > 100)`, 'Python'));
c.push(p('**El precio.** Python es lento: un ciclo en Python puede ser decenas de veces más lento que en C, y por eso sus bibliotecas rápidas están escritas en C. Durante décadas tuvo un candado global, el GIL, que impedía usar varios núcleos a la vez; Python 3.14, de octubre de 2025, hizo oficial una versión sin ese candado, aunque todavía como opción. Su tipado dinámico deja los errores para el momento de ejecutar. Y por la escasez de cómputo, Anthropic dejó Python en su API y se pasó a Rust.'));
c.push(p('**Lo que conserva Xyn.** La legibilidad, la sangría significativa, la forma obvia de hacerlo y el registro de exploración, que se escribe con la misma ligereza que Python.'));

c.push(h3('Ruby: la felicidad de quien programa'));
c.push(p('**Origen.** Yukihiro Matsumoto, conocido como Matz, lo publicó en Japón en 1995. En 2004 David Heinemeier Hansson construyó sobre él Ruby on Rails, que cambió la forma de hacer aplicaciones web.'));
c.push(p('**La idea.** Matz dijo que diseñó Ruby para que programar fuera agradable: todo es un objeto, los bloques permiten pasar trozos de código con naturalidad y el lenguaje se puede extender casi sin límite. Rails añadió la convención sobre la configuración: si sigues las convenciones, el marco adivina el resto.'));
c.push(...codigo(`total = demanda.select { |x| x > 100 }.sum`, 'Ruby'));
c.push(p('**El precio.** La misma flexibilidad que lo hace agradable lo vuelve impredecible: se puede cambiar el comportamiento de clases ajenas en cualquier momento, y el código que lee bien a quien lo escribió confunde a quien llega después. Es lento, y su popularidad bajó cuando otros lenguajes copiaron lo mejor de Rails. Stripe, que está escrito mayormente en Ruby, construyó su propio verificador de tipos, Sorbet, para poder crecer.'));
c.push(p('**Lo que conserva Xyn.** Los bloques y la idea de que la experiencia de quien programa es un objetivo de diseño. Lo que rechaza: modificar en caliente lo que es de otros.'));

// --- Las empresas
c.push(h2('Las empresas'));
c.push(h3('VBA: programar sin saber que programas'));
c.push(p('**Origen.** Microsoft integró Visual Basic para Aplicaciones en Excel 5.0 en 1993, sobre el Visual Basic de 1991. Después llegó a Word, Access y Outlook.'));
c.push(p('**La idea.** Poner la programación dentro de la herramienta donde la gente ya trabaja. Millones de analistas, contadores y planeadores que nunca se llamaron programadores automatizaron reportes, macros y formularios. Es, junto con la hoja de cálculo misma, la forma de programación más extendida del mundo. Las fórmulas de Excel son un lenguaje funcional y reactivo que casi nadie reconoce como tal: cuando una celda cambia, todo lo que depende de ella se recalcula solo. En diciembre de 2020 Microsoft anunció LAMBDA, que permite definir funciones propias con fórmulas; entre sus diseñadores estuvo Simon Peyton Jones, uno de los creadores de Haskell.'));
c.push(...codigo(`For Each celda In Range("B2:B100")
    If celda.Value > 100 Then total = total + celda.Value
Next celda`, 'VBA'));
c.push(p('**El precio.** El código vive escondido dentro de archivos, sin control de versiones, sin pruebas y muchas veces sin que nadie más sepa que existe. Las macros fueron durante años una puerta para virus, y Microsoft empezó en 2022 a bloquear por omisión las que vienen de archivos descargados de internet. Cuando su autor se va, el reporte que dependía de esa macro se vuelve una caja negra.'));
c.push(p('**Lo que conserva Xyn.** La celda reactiva: que el lenguaje sirva también para quien no se considera programador, y que el cálculo se actualice solo cuando cambian sus datos. Lo que rechaza: el código escondido y sin historia.'));

c.push(h3('Java: escríbelo una vez, córrelo donde sea'));
c.push(p('**Origen.** James Gosling y su equipo lo crearon en Sun Microsystems; se publicó en 1995. Hoy pertenece a Oracle.'));
c.push(p('**La idea.** El código se compila a un formato intermedio que ejecuta una máquina virtual, la JVM, en cualquier sistema operativo. La memoria la administra un recolector de basura, lo que elimina los errores de memoria de C. Tipos estáticos, clases y una biblioteca estándar enorme lo volvieron el lenguaje de los sistemas empresariales, de los bancos y de Android.'));
c.push(...codigo(`int total = demanda.stream().filter(x -> x > 100)
                   .mapToInt(Integer::intValue).sum();`, 'Java'));
c.push(p('**El precio.** Verbosidad y ceremonia: durante años, cualquier cosa necesitaba una clase, una interfaz y una fábrica de objetos. El recolector de basura introduce pausas impredecibles. Y Java heredó el valor nulo, que Tony Hoare, quien lo inventó en 1965 para ALGOL W, llamó en 2009 su error de mil millones de dólares, por todos los fallos que ha causado. Java moderno ha mejorado mucho, con registros, expresiones lambda y tipos sellados, pero carga con su historia.'));
c.push(p('**Lo que conserva Xyn.** La máquina virtual como opción, la seguridad de memoria y la estabilidad de un lenguaje que no rompe el código viejo. Lo que rechaza: el valor nulo y la ceremonia.'));

c.push(h3('Go: sencillo a propósito'));
c.push(p('**Origen.** Robert Griesemer, Rob Pike y Ken Thompson lo diseñaron en Google en 2007, frustrados con los tiempos de compilación de C++; se publicó en 2009 y su versión 1.0 salió en 2012. Thompson había creado Unix con Ritchie.'));
c.push(p('**La idea.** Un lenguaje pequeño que un ingeniero nuevo aprenda en una semana y que compile en segundos. Tiene recolector de basura, tipos estáticos y la concurrencia más accesible que existe: las **gorrutinas**, hilos ligeros que se comunican por canales, una idea que viene del modelo de procesos secuenciales comunicantes de Hoare, de 1978. Su lema: no compartas memoria para comunicarte; comunícate para compartir memoria. Su herramienta de formato es única y obligatoria, así que todo el código Go se ve igual.'));
c.push(...codigo(`total := 0
for _, x := range demanda {
    if x > 100 {
        total += x
    }
}`, 'Go'));
c.push(p('**El precio.** La sencillez a veces se siente como pobreza: los genéricos tardaron hasta 2022 en llegar, y el manejo de errores obliga a repetir la misma comprobación después de cada llamada. Aun así, Microsoft eligió Go para reescribir el compilador de TypeScript, y TypeScript 7, de julio de 2026, compila entre 8 y 12 veces más rápido. Anthropic también eligió Go para sus agentes administrados.'));
c.push(p('**Lo que conserva Xyn.** La herramienta única de formato, la compilación rápida, los canales y la idea de que un lenguaje pequeño es una virtud para los equipos.'));

// --- La web
c.push(h2('La web'));
c.push(h3('JavaScript: el accidente que conquistó el mundo'));
c.push(p('**Origen.** Brendan Eich escribió el primer prototipo en Netscape en diez días de mayo de 1995. Se llamó Mocha, luego LiveScript, y al final JavaScript, por razones de mercadotecnia, aunque no tiene nada que ver con Java. En 1997 se estandarizó como ECMAScript.'));
c.push(p('**La idea.** Un lenguaje dentro del navegador, sin compilar, que cualquiera pudiera usar para dar vida a una página. Tomó funciones de primera clase de Scheme, un dialecto de Lisp, y prototipos de Self. En 2009 Ryan Dahl creó Node.js para correrlo en servidores, y su ciclo de eventos permitió atender miles de conexiones sin hilos. Hoy es el único lenguaje que corre en todos los navegadores del mundo.'));
c.push(...codigo(`const total = demanda.filter(x => x > 100).reduce((s, x) => s + x, 0);`, 'JavaScript'));
c.push(p('**El precio.** Las decisiones de esos diez días siguen ahí. Las conversiones implícitas producen resultados absurdos: `"1" + 1` da `"11"`, pero `"1" - 1` da `0`. Tiene dos valores vacíos, `null` y `undefined`. Y el ecosistema cambia tan rápido que cada año hay un marco nuevo que aprender.'));
c.push(p('**Lo que conserva Xyn.** Las funciones como valores, el ciclo de eventos para tareas de espera y la ambición de correr en todas partes, hoy posible con WebAssembly. Lo que rechaza: toda conversión implícita.'));

c.push(h3('TypeScript: tipos que se pueden agregar después'));
c.push(p('**Origen.** Microsoft lo publicó en octubre de 2012, diseñado por Anders Hejlsberg, que antes había creado Turbo Pascal y C#.'));
c.push(p('**La idea.** No reemplazar a JavaScript, sino envolverlo: todo programa en JavaScript es un programa válido en TypeScript, y los tipos se agregan poco a poco. Los tipos son **estructurales**: dos cosas con la misma forma son compatibles aunque se llamen distinto. Y se borran al compilar, así que no cuestan nada al ejecutar. Es la aplicación más exitosa del **tipado gradual**, que Jeremy Siek y Walid Taha formalizaron en 2006.'));
c.push(...codigo(`const total: number = demanda.filter((x: number) => x > 100)
                             .reduce((s, x) => s + x, 0);`, 'TypeScript'));
c.push(p('**El precio.** Su sistema de tipos es incompleto a propósito: hay programas que pasan la revisión y fallan al ejecutar, porque priorizó la compatibilidad con JavaScript sobre las garantías. El tipo `any` es una puerta trasera que desactiva la revisión. Y su propio compilador, escrito en TypeScript, se volvió tan lento en proyectos grandes que tuvieron que portarlo a Go.'));
c.push(p('**Lo que conserva Xyn.** El tipado gradual y estructural, la inferencia y la idea de que un lenguaje puede crecer encima de lo que ya existe. Lo que rechaza: que la puerta trasera se use sin dejar rastro.'));

// --- La seguridad
c.push(h2('La seguridad'));
c.push(h3('Rust: el control de C con la seguridad de Java'));
c.push(p('**Origen.** Graydon Hoare lo empezó como proyecto personal en 2006; Mozilla lo patrocinó desde 2009 y la versión 1.0 salió en mayo de 2015. En diciembre de 2025, los mantenedores del kernel de Linux declararon terminado el experimento de usar Rust en el kernel: Rust llegó para quedarse.'));
c.push(p('**La idea.** La **propiedad** (*ownership*): cada valor tiene un solo dueño, y cuando el dueño deja de existir, el valor se libera. Otros pueden **tomarlo prestado**, pero el compilador revisa que nadie lo use después de liberado y que nadie lo modifique mientras otro lo lee. El resultado parecía imposible: seguridad de memoria sin recolector de basura y sin pausas, con la velocidad de C y C++. Las mismas reglas impiden las carreras de datos entre hilos.'));
c.push(...codigo(`let total: i32 = demanda.iter().filter(|&&x| x > 100).sum();`, 'Rust'));
c.push(p('**El precio.** El verificador de préstamos (*borrow checker*) es famoso por frustrar a quien aprende: rechaza programas que parecen correctos hasta que uno entiende por qué no lo son. La compilación es lenta y el lenguaje es grande. Pero aquí aparece el cambio de esta época: Lesse contó que esa frustración importa mucho menos cuando el que pelea con el compilador es un agente, y que cada error atrapado al compilar es confianza que no hay que ganar leyendo el código.'));
c.push(p('**Lo que conserva Xyn.** La propiedad y el préstamo en el registro de sistema, los tipos sin nulo, los errores como valores y la idea central de Rust: que el compilador sea un colaborador exigente, no un portero indiferente.'));

c.push(h2('Lo que se lleva Xyn de cada uno'));
c.push(...tabla(['Lenguaje', 'Se conserva', 'Se rechaza'], [
  ['C', 'Bajar a la máquina; hablar con C', 'Memoria a mano sin revisión'],
  ['C++', 'Costo cero; RAII', 'El tamaño y los subconjuntos'],
  ['Lisp', 'REPL; funciones como valores; macros higiénicas', 'Macros sin límites'],
  ['SQL', 'Consultas declarativas revisadas por el compilador', 'Consultas como texto pegado'],
  ['Erlang', 'Procesos aislados; mensajes; supervisores', 'Tipado dinámico en sistemas críticos'],
  ['Haskell', 'Tipos algebraicos; pureza por omisión; efectos declarados', 'Pereza por omisión; teoría antes de empezar'],
  ['Python', 'Legibilidad; sangría; una forma obvia', 'Lentitud; errores solo al ejecutar'],
  ['Ruby', 'Bloques; la experiencia de quien programa', 'Modificar en caliente lo ajeno'],
  ['VBA y Excel', 'La celda reactiva; programar sin ser programador', 'Código escondido y sin historia'],
  ['Java', 'Seguridad de memoria; estabilidad', 'El nulo; la ceremonia'],
  ['Go', 'Formato único; canales; lenguaje pequeño', 'Repetición en los errores'],
  ['JavaScript', 'Correr en todas partes; ciclo de eventos', 'Conversiones implícitas'],
  ['TypeScript', 'Tipado gradual y estructural; inferencia', 'Puertas traseras sin rastro'],
  ['Rust', 'Propiedad y préstamo; errores como valores', 'La complejidad expuesta a todos'],
], [1600, 4100, 3660], { primeraCol: true }));
c.push(h1('Atlas II. Diecinueve lenguas humanas'));
c.push(p('Diecinueve lenguas humanas. Las primeras ocho se leen como si fueran diseños: cuatro de la misma familia, la indoeuropea, y cuatro que rompen su molde. Las otras once, de cinco continentes, muestran lo que el diseño no explica: cómo el entorno y la historia de quienes hablan moldean una lengua. Una lengua humana no se diseñó: evolucionó, y hablar de sus «decisiones» es una metáfora para comparar, no una afirmación histórica.'));
c.push(h2('Cuatro lenguas, cuatro diseños'));
c.push(...tabla(['', 'Español', 'Inglés', 'Alemán', 'Francés'], [
  ['Orden', 'Flexible; la conjugación dice quién hace qué', 'Fijo: sujeto, verbo, objeto', 'Verbo en segundo lugar; al final en subordinadas', 'Bastante fijo'],
  ['Flexión', 'Rica en verbos', 'Mínima', 'Rica: cuatro casos', 'Rica en verbos, menos en habla'],
  ['Sujeto', 'Se puede omitir', 'Obligatorio', 'Obligatorio', 'Obligatorio'],
  ['Género', 'Dos, con concordancia', 'Casi ninguno', 'Tres, con concordancia', 'Dos, con concordancia'],
  ['Ortografía', 'Casi fonética', 'Muy irregular', 'Regular', 'Histórica, con letras mudas'],
  ['Registro', 'Tú, usted y vos', 'Uno solo', 'Du y Sie', 'Tu y vous'],
  ['Autoridad', 'RAE y academias de cada país', 'Ninguna', 'Duden y reformas acordadas', 'Académie française'],
  ['Rasgo distintivo', 'Concordancia', 'Apertura a préstamos', 'Palabras compuestas', 'Norma y tradición escrita'],
], [1500, 2000, 1900, 2000, 1960], { primeraCol: true }));

c.push(h3('Español: la concordancia y el sujeto implícito'));
c.push(p('En «las piezas rojas llegaron», el artículo, el sustantivo, el adjetivo y el verbo están de acuerdo en número, y los tres primeros en género. Si alguien escribe «las pieza rojo llegó», cualquier hablante nota el error aunque entienda la frase. Esa **concordancia** es redundante: dice varias veces lo mismo. Y gracias a su conjugación, el español puede omitir el sujeto: «llegamos tarde» no necesita «nosotros», porque el verbo ya lo dice. A cambio, la ortografía es casi fonética: lo que se escribe es lo que se pronuncia, con pocas excepciones. Y el español es **pluricéntrico**: la Real Academia Española, fundada en 1713, comparte la norma con las academias de los demás países de habla hispana, y la norma acepta que «computadora» y «ordenador» son igual de correctas.'));
c.push(h3('Inglés: el orden y la apertura'));
c.push(p('El inglés perdió casi toda su flexión en la Edad Media, y desde entonces depende del **orden**: en «the dog bites the man» y «the man bites the dog» las palabras son las mismas, pero cambia quién muerde. No tiene academia que la regule; se describe a sí misma por el uso, y absorbe palabras de cualquier lengua sin pedir permiso. Su ortografía es famosa por irregular, porque la pronunciación cambió y la escritura no. Perdió también el registro: el antiguo *thou* desapareció y quedó un solo *you* para todos. Y es la lengua franca de la ciencia, de los negocios y de la programación, no por su diseño, sino por la historia, la misma lección del esperanto.'));
c.push(h3('Alemán: la precisión y el verbo al final'));
c.push(p('El alemán marca la función de cada sustantivo con **cuatro casos** y tres géneros, así que el orden puede moverse sin perder el sentido. Escribe con mayúscula todos los sustantivos, de modo que se ve de un vistazo qué es una cosa, como los nombres de tipos en muchos lenguajes de programación. En las oraciones subordinadas manda el verbo al final, y algunos verbos se separan: en «ich rufe dich morgen an», el *an* del verbo *anrufen* llega al cierre, como una llave que se abre al principio y se cierra al final. Y **compone** palabras sin límite: *Lieferkette* es cadena de suministro y *Lieferkettensorgfaltspflichtengesetz* es la ley alemana de debida diligencia en la cadena de suministro, de 2021. Mark Twain se quejó en 1880 de todo esto en un ensayo famoso, «The Awful German Language». Fue también en alemán donde nació el primer lenguaje de programación de alto nivel: Konrad Zuse diseñó el *Plankalkül* entre 1942 y 1945, aunque no se publicó hasta 1972.'));
c.push(h3('Francés: la norma y la historia'));
c.push(p('Richelieu fundó la Académie française en 1635 para fijar la lengua, y el francés es desde entonces el ejemplo de una lengua con un comité de estándares. Su ortografía conserva la historia: letras que ya no se pronuncian pero que recuerdan el latín o distinguen palabras que suenan igual, como *vert*, *verre*, *vers* y *ver*. Sus números guardan una forma antigua de contar: 90 se dice *quatre-vingt-dix*, cuatro veces veinte más diez. En Bélgica y Suiza se dice *nonante*, y nadie deja de entenderse. El francés fue durante siglos la lengua de la diplomacia por su reputación de precisión, y su Código Civil de 1804 se volvió modelo de leyes escritas como especificación.'));

c.push(h2('Cuatro lenguas fuera de la familia'));
c.push(p('El español, el inglés, el alemán y el francés son primos: todas descienden del indoeuropeo y comparten más de lo que parece. Para poner a prueba lo aprendido de ellas hacen falta lenguas que resolvieron los mismos problemas de otra manera.'));
c.push(...tabla(['', 'Chino', 'Japonés', 'Árabe', 'Náhuatl'], [
  ['Tipo', 'Aislante: sin flexión', 'Aglutinante: sufijos en cadena', 'Raíces y plantillas', 'Polisintético: una palabra puede ser una oración'],
  ['Orden', 'Sujeto, verbo, objeto', 'Verbo al final', 'Verbo al inicio en la forma clásica', 'Flexible; el verbo lleva sujeto y objeto'],
  ['Escritura', 'Caracteres que representan significados', 'Tres sistemas combinados', 'Alfabeto sin vocales breves', 'Códices pictográficos; alfabeto latino desde la Colonia'],
  ['Rasgo distintivo', 'Una escritura para hablas distintas', 'Registros según la relación', 'Norma escrita común, dialectos hablados', 'Composición dentro de la palabra'],
  ['Lección', 'Una interlingua escrita sí funciona', 'Los registros dependen de quién lee', 'La precisión puede ser opcional', 'Componer es expresar'],
], [1500, 1950, 1950, 1950, 2010], { primeraCol: true }));
c.push(h3('Chino: una escritura para muchas hablas'));
c.push(p('El chino no conjuga ni declina: el orden de las palabras y unas pocas partículas hacen todo el trabajo, y cada sílaba lleva un tono que cambia su significado. Su rasgo más importante para este documento está en la escritura. Los caracteres representan significados, no sonidos, y por eso un hablante de mandarín y uno de cantonés, que no se entienden al hablar, pueden leer el mismo texto. Durante siglos, el chino clásico escrito fue además la lengua culta de Corea, Japón y Vietnam: personas que no compartían una sola palabra hablada se escribían en la misma lengua. Es la interlingua escrita que más tiempo ha funcionado en la historia.'));
c.push(p('Tiene también dos lecciones de advertencia. En los años cincuenta, la República Popular China simplificó miles de caracteres, mientras Taiwán y Hong Kong conservaron los tradicionales: la norma se bifurcó, como un proyecto de software que se divide en dos. Y el chino usa **clasificadores** obligatorios entre el número y el sustantivo según la forma de la cosa: un libro es 一本书 (*yī běn shū*), con el clasificador de lo encuadernado, y una hoja es 一张纸 (*yī zhāng zhǐ*), con el de lo plano. Es una anotación de tipo dentro de la gramática.'));
c.push(h3('Japonés: tres escrituras y registros que dependen de la relación'));
c.push(p('El japonés pone el verbo al final, como el alemán en sus subordinadas, y agrega sufijos en cadena para el tiempo, la negación o la cortesía. Escribe con tres sistemas a la vez: los kanji, tomados del chino, para las raíces; el hiragana para la gramática; y el katakana para las palabras extranjeras. Quien lee sabe de un vistazo qué es propio y qué es prestado, igual que un buen lenguaje de programación marca qué código viene de fuera.'));
c.push(p('Su sistema de cortesía, el *keigo*, es mucho más rico que el tú y usted del español. Tiene una forma de respeto que eleva a la otra persona, una de humildad que rebaja la propia acción y una de cortesía general, y la elección depende de la relación entre quien habla, quien escucha y la persona de quien se habla. El registro no es una propiedad del texto, sino de la relación.'));
c.push(h3('Árabe: raíces, plantillas y una norma escrita común'));
c.push(p('El árabe construye sus palabras a partir de raíces de tres consonantes y plantillas de vocales. De la raíz *k-t-b*, que tiene que ver con escribir, salen *kataba*, escribió; *kitāb*, libro; *kātib*, escritor; *maktab*, oficina; y *maktaba*, biblioteca. Es lo que en programación se llama un tipo genérico: una plantilla que se aplica a muchas raíces y produce palabras con un significado predecible.'));
c.push(p('Su escritura normalmente omite las vocales breves, y el lector las deduce del contexto, como un compilador infiere un tipo. Cuando la precisión importa, en el Corán o en los libros para niños, se agregan signos que marcan cada vocal. Es tipado gradual en una escritura: la precisión es opcional y se agrega donde equivocarse cuesta. Y el árabe vive en **diglosia**: el árabe estándar moderno es la norma escrita común de más de veinte países, mientras cada región habla su propio dialecto, a veces difícil de entender para otra. Un núcleo escrito compartido y una periferia hablada libre.'));
c.push(h3('Náhuatl: componer dentro de la palabra'));
c.push(p('El náhuatl es polisintético: une en una sola palabra lo que el español dice en una oración. *Nimitztlazohtla* significa «te amo»: *ni-* es yo, *-mitz-* es a ti y *tlazohtla* es amar. También puede incorporar el objeto dentro del verbo, como si «comer tortilla» fuera una sola palabra. Es composición de funciones hecha gramática.'));
c.push(p('Fue la lengua franca de buena parte de Mesoamérica antes de la llegada de los españoles, y durante la Colonia los frailes la usaron para comunicarse en regiones donde se hablaban otras lenguas. Le prestó al español palabras como chocolate, tomate, aguacate y chile, que hoy se dicen en medio mundo. Y sigue viva: según el censo de 2020 del INEGI, es la lengua indígena más hablada de México, con 1,651,958 hablantes. Su historia recuerda que las lenguas francas cambian con el poder, y su presente plantea una pregunta para la interlingua aprendida: los modelos entienden mejor las lenguas que más aparecen en sus datos, y el náhuatl aparece poco.'));
require('./lenguas_mundo.js')(H);
c.push(h2('La pregunta de las palabras clave'));
c.push(p('Casi todos los lenguajes de programación usan palabras en inglés: `if`, `while`, `return`. No fue inevitable: el primer lenguaje de alto nivel se diseñó en alemán, y Excel, donde más gente programa sin llamarlo así, traduce sus funciones a cada idioma: la misma fórmula se escribe `SUMA` en español, `SUMME` en alemán y `SOMME` en francés. Hedy, un lenguaje gradual creado por Felienne Hermans para enseñar a programar, va más lejos: sus palabras clave están disponibles en decenas de idiomas, y sus niveles agregan sintaxis poco a poco hasta llegar a Python. Sus autores mostraron en 2022 que los niveles y los idiomas pueden representarse juntos sin duplicar la gramática.'));
c.push(p('Xyn toma esa idea con una regla, la que en el argumento lo vuelve una interlingua: **el programa se guarda en una forma canónica y se muestra en la lengua de quien lo lee**. El árbol del programa es uno solo; las palabras clave son una capa de presentación, como el idioma de los menús de Excel. Un ingeniero en Monterrey lo lee en español, uno en Stuttgart en alemán y uno en Lyon en francés, y los tres revisan el mismo programa.'));
c.push(...tabla(['Concepto', 'Español', 'English', 'Deutsch', 'Français'], [
  ['Condición', 'si / sino', 'if / else', 'wenn / sonst', 'si / sinon'],
  ['Recorrer', 'para cada', 'for each', 'für jedes', 'pour chaque'],
  ['Mientras', 'mientras', 'while', 'solange', 'tant que'],
  ['Casos', 'segun', 'match', 'je nach', 'selon'],
  ['Requiere', 'requiere', 'requires', 'erfordert', 'exige'],
  ['Asegura', 'asegura', 'ensures', 'sichert zu', 'garantit'],
  ['Ninguno', 'ninguno', 'none', 'keins', 'aucun'],
], [1700, 1900, 1900, 1900, 1960], { primeraCol: true }));
c.push(...codigo(`fn sobre_limite(demanda: Lista[Piezas], limite: Piezas) -> Piezas
    requiere: limite >= 0
=
    para cada d en demanda
        si d > limite
            acumular d`, 'Xyn · en español'));
c.push(...codigo(`fn über_grenze(nachfrage: Liste[Stück], grenze: Stück) -> Stück
    erfordert: grenze >= 0
=
    für jedes n in nachfrage
        wenn n > grenze
            sammeln n`, 'El mismo programa · auf Deutsch'));
c.push(p('Esa tabla y estos dos programas son del diseño original. El prototipo tiene hoy tres idiomas, español, alemán e inglés, y no francés; las palabras que de verdad usa están en el anexo E.'));
c.push(p('Los nombres que elige quien programa, como `demanda` o `nachfrage`, pueden traducirse con ayuda de un agente y guardarse como alias, pero el programa sigue siendo uno solo.'));
c.push(...caja('cuidado', [
  'Los riesgos son reales. Los falsos amigos confunden: en la discusión pública de Hedy alguien notó que *gift* significa regalo en inglés y veneno en alemán. Buscar ayuda en internet se vuelve más difícil si cada quien ve palabras distintas. Y la comunidad se puede partir por idiomas. Por eso la forma canónica, la que se guarda, se busca y se comparte, es una sola, y la traducción es solo una vista.',
]));

require('./matematicas.js')(H);
c.push(h1('Atlas IV. Tres casas: Apple, Microsoft y Linux'));
c.push(p('Un lenguaje de programación vive dentro de un sistema operativo, y el sistema operativo es la otra lengua común de la computación: la que hablan los programas con la máquina. Su vocabulario son las **llamadas al sistema**, y en 1988 el IEEE publicó POSIX para que los sistemas tipo Unix compartieran ese vocabulario, igual que una academia fija una norma.'));
c.push(h2('Dos familias'));
c.push(p('Casi todos los sistemas operativos que se usan hoy descienden de dos linajes. El primero empieza en 1969, cuando Ken Thompson y Dennis Ritchie crearon Unix en los Laboratorios Bell; en 1973 lo reescribieron en C, y por eso C y Unix crecieron juntos. De Unix vienen BSD, de la Universidad de California en Berkeley; NeXTSTEP, que Steve Jobs construyó sobre Mach y BSD después de salir de Apple; macOS e iOS, que nacieron cuando Apple compró NeXT; y Linux, que no desciende del código de Unix, pero reimplementa sus ideas. Android usa el kernel de Linux. El segundo linaje es Windows NT, que Dave Cutler diseñó para Microsoft a partir de 1988 con la experiencia de VMS, el sistema que había creado en Digital Equipment. Todas las versiones de Windows desde XP, de 2001, son NT por dentro.'));
c.push(...tabla(['', 'Apple', 'Microsoft', 'Linux'], [
  ['Linaje', 'Unix, por BSD y NeXTSTEP', 'Windows NT, con ideas de VMS', 'Reimplementación libre de Unix'],
  ['Nace', 'Macintosh 1984; Mac OS X 2001', 'MS-DOS 1981; Windows 1985; NT 1993', 'Anuncio de Torvalds 1991'],
  ['Modelo', 'Hardware y software juntos', 'Software para el hardware de otros', 'Código libre; muchas distribuciones'],
  ['Quién decide', 'Una empresa', 'Una empresa, con sus clientes corporativos', 'Mantenedores y una comunidad, con Torvalds al final'],
  ['Lenguajes propios', 'Objective-C, Swift', 'C#, .NET, TypeScript, VBA', 'C y, desde hace poco, Rust'],
  ['Donde domina', 'Teléfonos y computadoras de gama alta', 'Escritorios y empresas', 'Servidores, nube, supercómputo y, por Android, teléfonos'],
  ['Su promesa', 'Que todo funcione junto', 'Que lo viejo siga funcionando', 'Que todo se pueda ver y cambiar'],
], [1500, 2600, 2600, 2660], { primeraCol: true }));

c.push(h2('Apple: el jardín integrado'));
c.push(p('**Origen.** El Macintosh de 1984 llevó al público la interfaz gráfica con ventanas, íconos y ratón que Apple había visto en el Xerox PARC. Su sistema envejeció mal en los noventa, y Apple compró NeXT para tener uno nuevo: Mac OS X salió en 2001 sobre Darwin, un núcleo de código abierto derivado de Mach y BSD. Desde 2007 macOS tiene la certificación oficial de Unix. El iPhone, de ese mismo año, llevó el mismo sistema a un teléfono.'));
c.push(p('**La idea.** Controlar todo: el procesador, la computadora, el sistema y la tienda de aplicaciones. Esa integración permite cosas que nadie más puede hacer igual: Apple cambió de procesador tres veces, de Motorola a PowerPC en 1994, de PowerPC a Intel en 2006 y de Intel a sus propios chips en 2020, y en las dos últimas usó **Rosetta**, una capa que traduce los programas viejos al procesador nuevo mientras los desarrolladores se ponen al día. Su lenguaje propio, Swift, de 2014, sustituyó a Objective-C con tipos seguros y sin valores nulos implícitos.'));
c.push(p('**El precio.** El jardín tiene muros. En iOS, durante años, la única forma de instalar una aplicación fue la tienda de Apple, que cobra comisión y decide qué entra; solo la Ley de Mercados Digitales de la Unión Europea, de 2024, obligó a abrir otras vías en Europa. Y Apple rompe la compatibilidad cuando le conviene: en 2019 dejó de ejecutar programas de 32 bits, y macOS 27, de 2026, ya no funciona en computadoras con procesador Intel y es la última versión con Rosetta completo.'));
c.push(p('**Lo que conserva Xyn.** La integración de una sola herramienta que lo hace todo, y la lección de Rosetta: si vas a romper algo, construye primero el puente para cruzarlo. Lo que rechaza: que una sola empresa decida qué puede existir.'));

c.push(h2('Microsoft: la plataforma que no rompe'));
c.push(p('**Origen.** Microsoft le vendió MS-DOS a IBM en 1981 sin ceder la licencia, y pudo venderlo también a cualquier fabricante que copiara la PC. Windows 1.0 salió en 1985; Windows NT, el sistema moderno, en 1993; y Windows 95 llevó la computadora personal a millones de hogares.'));
c.push(p('**La idea.** Ser la plataforma de todos los fabricantes y, sobre todo, **no romper lo que ya funciona**. Microsoft es famosa por mantener corriendo programas de hace décadas: Joel Spolsky contó cómo Windows 95 incluía código especial para que SimCity, que tenía un error de memoria, siguiera funcionando. Para una empresa con sistemas que nadie se atreve a tocar, esa promesa vale más que cualquier novedad. Por eso Windows domina las oficinas, y por eso VBA, Access y Excel siguen ahí.'));
c.push(p('**El precio.** La compatibilidad acumula capas, y cada capa vieja es una superficie de ataque. Windows cargó durante décadas con la fama de inseguro, y las versiones viejas se vuelven un riesgo cuando dejan de recibir parches: el soporte de Windows 10 terminó en octubre de 2025. El otro precio fue cultural: en 2001 Steve Ballmer llamó a Linux un cáncer.'));
c.push(p('**El cambio de rumbo.** En 2014 Satya Nadella dijo que Microsoft ama a Linux, y no era retórica. Según la propia Microsoft, más de la mitad de las máquinas virtuales de Azure usan Linux, y Windows incluye un subsistema para ejecutar Linux, WSL, cuya segunda versión, de 2019, usa un kernel de Linux real. En 2025 Microsoft liberó el código de WSL y cerró así la primera solicitud que se abrió en su repositorio, en 2016: si algún día sería de código abierto. Y desde 2023 Windows empezó a incluir Rust dentro de su propio kernel.'));
c.push(p('**Lo que conserva Xyn.** La promesa de no romper el código de los demás. Lo que rechaza: acumular capas sin plan para retirarlas.'));

c.push(h2('Linux: el bazar con un núcleo común'));
c.push(p('**Origen.** Richard Stallman lanzó en 1983 el proyecto GNU para crear un sistema tipo Unix completamente libre, y escribió en 1989 la licencia GPL: cualquiera puede usar, estudiar, cambiar y redistribuir el código, siempre que las versiones modificadas sigan siendo libres. A GNU le faltaba el núcleo. En agosto de 1991, Linus Torvalds, un estudiante de Helsinki, anunció en un foro que estaba escribiendo uno como pasatiempo. Ese pasatiempo es Linux.'));
c.push(p('**La idea.** Eric Raymond la describió en 1997 con una imagen: el software se puede construir como una **catedral**, por un grupo cerrado de arquitectos, o como un **bazar**, abierto a todos y sin plan central. Linux es el bazar que funcionó. El núcleo es uno solo y lo mantiene una comunidad con Torvalds al final de la cadena; encima, cada quien arma su **distribución**: Debian y Slackware desde 1993, Red Hat, Ubuntu desde 2004, Arch, Fedora, Mint y muchas más. La página de descargas de linux.org lista 24. Y Torvalds impone una regla inquebrantable: el núcleo no rompe los programas que corren encima.'));
c.push(p('**Dónde domina.** En casi todo lo que no es un escritorio. Desde noviembre de 2017, las 500 supercomputadoras más poderosas del mundo usan Linux. La nube corre sobre Linux, los contenedores son una tecnología de Linux, y Android lleva su núcleo a miles de millones de teléfonos. En diciembre de 2025 los mantenedores declararon que Rust ya no es un experimento en el kernel, y Ubuntu 26.10 reemplazó sus utilidades básicas por versiones escritas en Rust.'));
c.push(p('**El precio.** La libertad de elegir es también la carga de elegir. Hay decenas de distribuciones, varios formatos de paquetes y varios entornos de escritorio, y un programa que funciona en una puede no funcionar en otra. En el escritorio Linux sigue siendo minoría, en parte por eso y en parte porque los programas de oficina y de diseño más usados no existen para él.'));
c.push(p('**Lo que conserva Xyn.** El núcleo común con variantes encima, que es el modelo del español del Atlas II llevado al software, y la regla de Torvalds: no romper a quien depende de ti.'));

c.push(h2('Las cifras, con cuidado'));
c.push(p('StatCounter, que mide visitas a sitios web y no computadoras instaladas, reportó para agosto de 2026 que en las computadoras de escritorio Windows tenía cerca de 63%, Apple cerca de 27% sumando sus dos nombres, macOS y OS X, y Linux cerca de 9%. Contando todos los dispositivos, Android, que corre sobre el kernel de Linux, es el sistema más usado del mundo, seguido de Windows y de iOS. Las cifras de un mes a otro varían mucho, y en algunos meses StatCounter reporta una proporción grande de sistemas «desconocidos», así que sirven para ver el orden de magnitud, no para afirmar decimales.'));

c.push(h1('Atlas V. Especificación de Xyn'));
c.push(p('Los rasgos de la capa de en medio, la interlingua diseñada que se describe en el capítulo 4. Las palabras clave aparecen en español, pero son una capa de presentación: la forma canónica es una sola.'));
c.push(h2('Diez principios'));
c.push(...lista([
  '**Se escribe para ser leído.** Quien revisa vale más que quien teclea, sea persona o agente. Ante la duda, Xyn elige lo explícito sobre lo breve.',
  '**Una forma obvia de hacerlo.** Un formato único y obligatorio, como en Go, y una sola manera idiomática de cada cosa, como pide el *Zen de Python*.',
  '**Nada es nulo.** Lo que puede faltar se declara como `Quizas[T]`: el error de mil millones de dólares no entra.',
  '**Los errores son valores.** Una función que puede fallar lo dice en su tipo, `Resultado[T, E]`, como en Rust y Haskell. No hay excepciones invisibles.',
  '**Puro por omisión, efectos declarados.** Si una función lee un archivo, consulta una base de datos o manda un mensaje, su firma lo dice.',
  '**Tipos graduales, obligatorios en las fronteras.** Dentro de un módulo se puede explorar sin tipos; lo que un módulo entrega a otro siempre lleva tipo.',
  '**Aislar por omisión.** La concurrencia es de procesos ligeros con mensajes y supervisores, como en Erlang. Compartir memoria requiere permiso del compilador.',
  '**Los datos se consultan, no se recorren.** Las consultas son parte del lenguaje y se revisan al compilar, como SQL dentro del código.',
  '**Las promesas se escriben y se prueban.** Contratos y propiedades viven junto al código, no en un documento aparte.',
  '**Lo inseguro existe, pero se ve.** Bajar a la máquina es posible, siempre dentro de un bloque marcado que cualquier herramienta puede listar.',
]));

c.push(h2('Tres registros, un solo lenguaje'));
c.push(p('El español tiene registros: no se escribe igual un mensaje a un amigo que un contrato, pero es el mismo idioma. Xyn hace lo mismo. Un archivo declara su registro en la primera línea, y el compilador exige más conforme el registro sube. El código no se reescribe al cambiar de registro: se **endurece**, agregando lo que el compilador pide.'));
c.push(...tabla(['', 'Exploración', 'Producción', 'Sistema'], [
  ['Se parece a', 'Python, Excel, el REPL de Lisp', 'TypeScript estricto, Haskell, Go', 'Rust, C'],
  ['Tipos', 'Opcionales e inferidos', 'Obligatorios en fronteras', 'Obligatorios en todo'],
  ['Memoria', 'Recolector de basura', 'Recolector o propiedad', 'Propiedad y préstamo, sin recolector'],
  ['Efectos', 'Libres, pero registrados', 'Declarados en la firma', 'Declarados y acotados'],
  ['Contratos', 'Opcionales', 'Obligatorios en lo público', 'Obligatorios y comprobados'],
  ['Para qué', 'Analizar datos, probar ideas', 'Servicios, reportes, herramientas', 'Motores, controladores, lo crítico'],
], [1500, 2600, 2600, 2660], { primeraCol: true }));
c.push(p('La idea viene del tipado gradual de TypeScript, pero va más lejos: no solo los tipos son graduales, también la memoria, los efectos y los contratos. Un análisis que empezó como exploración en un cuaderno puede volverse un servicio sin cambiar de lenguaje, y la herramienta `xyn endurecer` le dice a quien programa, o a su agente, qué le falta para subir de registro.'));
c.push(...caja('cuidado', ['Tres registros son el punto más arriesgado de Xyn: si se separan demasiado, son tres lenguajes con el mismo nombre, que es justo el error de PL/I. Por eso comparten una sola sintaxis, una sola biblioteca estándar y un solo formato, y un registro alto siempre puede llamar a uno bajo sin traducción.']));

c.push(h2('Los rasgos'));
c.push(h3('Tipos'));
c.push(p('Inferencia en todas partes, como en Haskell y Rust: rara vez hay que escribir un tipo dentro de una función. Tipos estructurales, como en TypeScript, para los datos que van y vienen; tipos nominales para lo que no debe confundirse, como `Dias` y `Piezas`, que son números pero no se pueden sumar entre sí. Y **tipos suma**, que dicen que un valor es una cosa u otra, con la obligación de atender todos los casos.'));
c.push(...codigo(`tipo Dias = nuevo Entero
tipo Piezas = nuevo Entero

tipo Estado =
    | Disponible(Piezas)
    | EnTransito(Piezas, llega: Fecha)
    | Bloqueado(motivo: Texto)

fn describir(e: Estado) -> Texto =
    segun e
        Disponible(n)        -> "hay {n}"
        EnTransito(n, llega) -> "llegan {n} el {llega}"
        Bloqueado(m)         -> "bloqueado: {m}"
    # si falta un caso, no compila`, 'Xyn · producción'));

c.push(h3('Memoria'));
c.push(p('En exploración, un recolector de basura, porque nadie debe pensar en memoria para analizar una tabla. En sistema, propiedad y préstamo como en Rust. En producción, el compilador elige, y quien quiere garantías de tiempo real lo pide de forma explícita. El préstamo se escribe con `&` para leer y `&mut` para modificar, y el compilador revisa que nunca haya un modificador y un lector a la vez.'));
c.push(...codigo(`# registro: sistema
fn sumar(lote: &Lote) -> Piezas =          # presta: solo lee
    lote.cajas |> suma(.cantidad)

fn cerrar(lote: Lote) =                     # se adueña: el lote deja de existir
    archivo.guardar(lote)                   # para quien llamó a cerrar`, 'Xyn · sistema'));

c.push(h3('Errores'));
c.push(p('Dos niveles, uno de Rust y otro de Erlang. Dentro de una función, los errores son valores: `Resultado[T, E]`, y el operador `?` los devuelve hacia arriba sin repetir la misma comprobación diez veces, que es la queja más común contra Go. Entre procesos, la filosofía de Erlang: si un proceso entra en un estado que no entiende, que falle, y que su supervisor lo reinicie limpio.'));

c.push(h3('Efectos'));
c.push(p('Cada función pública dice qué toca. Los efectos básicos son pocos: `lee`, `escribe`, `red`, `bd`, `tiempo`, `azar` y `falla`. Una función sin efectos declarados es pura y el compilador lo garantiza. Así, quien revisa sabe de un vistazo si un cambio puede tocar la base de datos, que es lo primero que pregunta un revisor y lo que un clasificador de riesgo, como el que describió Lesse, más necesita saber.'));
c.push(...codigo(`fn pronostico(historia: Lista[Piezas]) -> Lista[Piezas]
    efectos: ninguno                        # puro: misma entrada, misma salida

fn cargar_historia(parte: Texto) -> Resultado[Lista[Piezas], ErrorBD]
    efectos: bd                             # toca la base de datos, solo lectura`, 'Xyn · producción'));

c.push(h3('Concurrencia'));
c.push(p('Procesos ligeros que no comparten memoria, buzones de mensajes con capacidad definida y supervisores con estrategias de reinicio, como en Erlang. Concurrencia estructurada: un proceso no termina mientras sus hijos sigan vivos, así que ninguna tarea queda huérfana. Compartir memoria es posible solo con tipos que el compilador sabe que son seguros de compartir, como en Rust.'));
c.push(...codigo(`proceso planeador(buzon: Buzon[Mensaje])
    recibe
        Pedido(p) -> responder(planear(p))
        Alto      -> terminar

supervisor planta
    estrategia: reiniciar_uno, maximo: 3 por minuto
    hijos: planeador, cotizador, notificador`, 'Xyn · producción'));

c.push(h3('Datos y consultas'));
c.push(p('Las tablas son un tipo del lenguaje y las consultas se escriben con una sintaxis declarativa que el compilador revisa: si una columna no existe o su tipo no cuadra, no compila. La misma consulta puede ejecutarse sobre una tabla en memoria, un archivo o una base de datos, y en ese caso se traduce a SQL de forma segura, sin inyección posible. El operador `|>` encadena pasos de izquierda a derecha, como en Elixir y F#.'));
c.push(...codigo(`# registro: exploración
demanda = tabla.leer("demanda_sintetica.csv")

resumen = demanda
    |> donde(.cantidad > 100)
    |> agrupar(.parte)
    |> calcular(total = suma(.cantidad), semanas = contar())
    |> ordenar(-.total)`, 'Xyn · exploración'));

c.push(h3('Contratos y propiedades'));
c.push(p('Cada función pública puede decir qué **requiere** y qué **asegura**. En producción se comprueban al ejecutar las pruebas; en sistema, el compilador intenta demostrarlos y avisa cuando no puede. Las **propiedades** son pruebas que en lugar de un ejemplo describen una regla para todos los casos, y el lenguaje genera cientos de entradas aleatorias para intentar romperla, como QuickCheck en Haskell. Para un agente, un contrato es la especificación; para quien revisa, es la promesa que hay que leer en lugar del código entero.'));
c.push(...codigo(`fn inventario_seguridad(demanda: Lista[Piezas], z: Decimal, entrega: Dias)
        -> Resultado[Piezas, ErrorDatos]
    efectos: ninguno
    requiere: largo(demanda) >= 12, z >= 0
    asegura: resultado >= 0
=
    sigma = desviacion(demanda)?
    ok(redondear_arriba(z * sigma * raiz(entrega)))

propiedad "más servicio nunca pide menos inventario"
    para todo d: Lista[Piezas], e: Dias, z1 <= z2
        inventario_seguridad(d, z1, e) <= inventario_seguridad(d, z2, e)`, 'Xyn · producción'));

c.push(h3('Celdas reactivas'));
c.push(p('La herencia de Excel. En exploración, un valor puede declararse como **celda**: cuando cambian los datos de los que depende, se recalcula solo, y cualquier vista que lo muestre se actualiza. Es lo que hace una hoja de cálculo, pero con tipos, con historia en el control de versiones y sin código escondido.'));
c.push(...codigo(`celda z = 1.65                               # nivel de servicio de 95%
celda ss = inventario_seguridad(historia, z, Dias(14))
mostrar(ss)                                   # si cambias z, ss se recalcula`, 'Xyn · exploración'));

c.push(h3('Macros, interoperabilidad y herramientas'));
c.push(p('Macros higiénicas al estilo de Lisp, pero solo en bibliotecas marcadas como tales y siempre visibles expandidas en el editor, para que nadie tenga que adivinar qué hace un código que se escribe a sí mismo. Interoperabilidad directa con C, para heredar medio siglo de bibliotecas, y con Python, para heredar su ecosistema de datos y de IA. Compilación a código nativo y a WebAssembly, para correr en servidores, en computadoras y en el navegador. Y una sola herramienta, como `cargo` en Rust o `go` en Go: compila, da formato, prueba, documenta, administra paquetes y endurece registros.'));


c.push(h2('Cambios de la versión 6: lo que enseñó la simulación'));
c.push(p('Un prototipo de Xyn ejecutó una calculadora y diez experimentos, descritos en el complemento «Simulación: una calculadora en Xyn». Atrapó todo lo que el diseño prometía, pero reveló seis huecos. Esta versión de la especificación los corrige.'));
c.push(...tabla(['Cambio', 'Hueco que corrige', 'Grado de certeza que gana'], [
  ['1. Inferencia de tipos y efectos entre funciones', 'En exploración, una función sin anotar rompía el uso de ? y dejaba escapar efectos', 'Revisado, también en exploración'],
  ['2. Comprobación al ejecutar en los puntos dinámicos', 'Lo que no se puede inferir quedaba sin revisar', 'Muestreado, en lugar de nada'],
  ['3. Tipos refinados', 'El contrato de un total distinto de cero solo se rompía al ejecutar', 'De muestreado a revisado'],
  ['4. Tipos con unidad y precisión', 'Un solo decimal sin regla de redondeo', 'Revisado: no se suman piezas con dinero'],
  ['5. Tolerancias escritas en las propiedades', 'La precisión aceptada quedaba implícita', 'Visible y discutible'],
  ['6. Alias para los nombres del programa', 'Al traducir, los nombres propios seguían en el idioma original', 'Traducción completa de la vista'],
], [3200, 3700, 2460], { primeraCol: true }));
c.push(h3('Inferencia entre funciones y puntos dinámicos'));
c.push(p('En el registro de exploración, el compilador deduce el tipo de retorno y los efectos de cada función sin anotar a partir de su cuerpo, y los propaga a quienes la llaman. Si una función sin anotar escribe en pantalla, toda función que la llame hereda el efecto, y una que se declare pura no compila. Lo que el compilador no logra deducir se marca como **dinámico** y se comprueba al ejecutar; la herramienta cuenta cuántos puntos dinámicos tiene cada archivo, y subir de registro exige llevarlos a cero.'));
c.push(h3('Tipos refinados'));
c.push(p('Un tipo refinado es un tipo con una condición. El compilador exige que quien construye un valor de ese tipo demuestre la condición, o que la compruebe con un `si` antes. Así, un contrato que antes solo se rompía al ejecutar se vuelve un error de compilación.'));
c.push(...codigo(`tipo DistintoDeCero = Decimal donde valor != 0
tipo Porcentaje = Decimal donde valor >= 0 y valor <= 100

fn porcentaje(parte: Decimal, total: DistintoDeCero) -> Porcentaje
    efectos: ninguno
=
    acotar(parte / total * 100, 0, 100)

# Quien llama debe probar que el total no es cero:
si total != 0
    mostrar(texto(porcentaje(45, total)))    # aquí total ya es DistintoDeCero`, 'Xyn · producción'));
c.push(h3('Unidad y precisión'));
c.push(p('Los números de una cadena de suministro no son todos iguales. Las piezas son enteras y se redondean hacia arriba; el dinero lleva dos decimales y se redondea al par más cercano; los días no se suman con las piezas. Cada tipo numérico declara su unidad, su precisión y su regla de redondeo, y el compilador rechaza las operaciones que mezclan unidades sin una conversión explícita.'));
c.push(...codigo(`tipo Piezas = Entero unidad "pz" redondeo arriba
tipo Dinero = Decimal unidad "MXN" precision 2 redondeo par
tipo Dias = Entero unidad "d"

fn costo_total(cantidad: Piezas, precio: Dinero) -> Dinero
    efectos: ninguno
=
    precio * cantidad           # Dinero por Piezas da Dinero: permitido

fn error_comun(cantidad: Piezas, entrega: Dias) -> Piezas
=
    cantidad + entrega          # no compila: no se suman piezas con días`, 'Xyn · producción'));
c.push(h3('Tolerancias en las propiedades'));
c.push(p('Una propiedad que compara números no exactos declara su tolerancia, en lugar de esconderla en una función auxiliar. La tolerancia queda a la vista de quien revisa, porque decidir cuánto error se acepta es una decisión del negocio, no del programa.'));
c.push(...codigo(`propiedad "dividir y luego multiplicar regresa al original"
    para todo a: Decimal, b: DistintoDeCero
    tolerancia: 0.000000000001
        (a / b) * b == a`, 'Xyn · producción'));
c.push(h3('Alias para los nombres del programa'));
c.push(p('La forma canónica ya permitía leer las palabras clave en cualquier idioma. Ahora cada módulo puede declarar alias para sus propios nombres, de modo que la vista en otro idioma traduzca también lo que nombró quien programa. Los alias son parte del módulo, se guardan con él y no cambian el árbol canónico.'));
c.push(...codigo(`alias de:
    calcular = berechnen
    Suma = Addition
    ErrorCalc = Rechenfehler
    DivisionEntreCero = DivisionDurchNull`, 'Xyn · alias'));

c.push(h2('Cambios de la versión 7: lo que enseñó Pong'));
c.push(p('Después de la calculadora, el prototipo se usó para escribir un juego de Pong que corre en el navegador. Un juego tiene lo que una calculadora no tiene: tiempo, estado, punto flotante y un mundo exterior que manda teclas y espera dibujos. La primera versión del juego mostró dos huecos graves y varios menores; la segunda versión los corrigió. Estos son los cambios que la especificación adopta.'));
c.push(...tabla(['Cambio', 'Qué mostró la primera versión', 'Resultado en la segunda'], [
  ['1. Números declarados por módulo', 'El verificador usaba decimales exactos y el navegador punto flotante: el mismo programa daba otro marcador a los 53 segundos', 'Cero diferencias en 20,000 cuadros entre el verificador y el navegador'],
  ['2. Frontera con el anfitrión', 'Teclas, modos, pausa, rastro, mensajes y dibujo vivían en 111 líneas de JavaScript sin revisar', 'Toda la lógica en Xyn; el anfitrión quedó en 32 líneas que no conocen el juego'],
  ['3. Casos con datos', 'Un evento no podía llevar información, como qué tecla se pulsó', 'Tecla(Texto, Bool) y Toque(Flotante, Flotante)'],
  ['4. Listas y recorridos', 'El rastro de la pelota y la red de la mesa no se podían escribir en Xyn', 'Listas, ++ para unirlas y [f(x) para x en lista]'],
  ['5. «sino si»', 'Las decisiones encadenadas obligaban a anidar y se volvían ilegibles', 'Cadenas planas de condiciones'],
  ['6. Palabras clave contextuales', 'La palabra clave y chocó con la coordenada y de la pelota', 'Una palabra clave puede ser nombre de campo, como en pelota.y'],
], [2600, 3600, 3160], { primeraCol: true }));
c.push(h3('Números declarados'));
c.push(p('Cada módulo dice al inicio qué números usa, y esa declaración fija el tipo de cada literal. Los dos tipos no se mezclan sin una conversión explícita. Y el traductor a un destino que no puede representar ese tipo se niega a traducir: prefiere no compilar a cambiar el significado del programa. Es la regla del capítulo 4 llevada a los números: lo que se firma es que el programa se comporta igual, y una traducción que cambia el comportamiento no se firma.'));
c.push(...codigo(`# registro: produccion
# numeros: flotante      # física y juegos
                         # numeros: decimal, para dinero y piezas

constante VEL_MAXIMA: Flotante = 13

fn costo(precio: Decimal, factor: Flotante) -> Decimal
    efectos: ninguno
=
    precio * factor          # no compila: mezcla Decimal con Flotante
    precio * decimal(factor) # compila: la conversión queda escrita`, 'Xyn · números'));
c.push(h3('La frontera con el anfitrión'));
c.push(p('Un programa que vive en el mundo, como un juego, una interfaz o un tablero, se escribe con una declaración «anfitrion» que nombra tres funciones puras. Inicio da el estado inicial; actualizar recibe el estado y un evento y devuelve el estado siguiente; dibujar recibe el estado y devuelve una lista de figuras. El verificador exige que las tres tengan esa forma y ningún efecto. Todo lo que entra al programa es un evento, y todo lo que sale es una descripción de lo que hay que mostrar; los efectos viven solo en el anfitrión, que es pequeño, genérico y el mismo para todos los programas. La idea viene del lenguaje Elm, que Evan Czaplicki presentó en 2012.'));
c.push(...codigo(`tipo Evento =
    | Tic
    | Tecla(Texto, Bool)
    | Toque(Flotante, Flotante)
    | FinToque

anfitrion
    modelo: Mundo
    evento: Evento
    inicio: mundo_inicial
    actualizar: actualizar          # (Mundo, Evento) -> Mundo, sin efectos
    dibujar: dibujar                # (Mundo) -> Lista[Figura], sin efectos

fn actualizar(m: Mundo, e: Evento) -> Mundo
    efectos: ninguno
=
    segun e
        Tic -> tic(m)
        Tecla(k, pulsada) -> tecla(m, k, pulsada)
        Toque(tx, ty) -> toque(m, tx, ty)
        FinToque -> m con { hay_toque_izq: falso, hay_toque_der: falso }`, 'Xyn · frontera'));
c.push(p('La frontera tiene una ventaja que no se buscaba: como todo lo que ocurre es un evento, el comportamiento completo de la interfaz se puede probar con propiedades. La segunda versión de Pong agregó dos que antes nadie habría podido escribir: «en pausa, el tiempo no mueve nada» y «una tecla desconocida no cambia el mundo». Y tiene un costo: el módulo de Xyn pasó de 140 a 309 líneas, porque absorbió lo que antes hacía la página.'));
c.push(h3('Listas, casos con datos y «sino si»'));
c.push(...codigo(`fn nuevo_rastro(r: Lista[Pelota], j: Juego) -> Lista[Pelota]
    efectos: ninguno
    asegura: largo(resultado) <= LARGO_RASTRO
=
    si j.saque > 0
        []
    sino
        ultimos(r ++ [j.pelota], LARGO_RASTRO)

fn seguir_a(centro: Flotante, objetivo: Flotante, zona: Flotante) -> Mando
    efectos: ninguno
=
    si objetivo < centro - zona
        Arriba
    sino si objetivo > centro + zona
        Abajo
    sino
        Quieto

red = [Rect(ANCHO / 2 - 1.5, 14 + i * 26, 3, 13, GIS) para i en rango(19)]`, 'Xyn · listas y decisiones'));
c.push(h3('Palabras clave contextuales'));
c.push(p('Las palabras clave cortas en español, y, o, si y no, chocan con nombres comunes; en Pong, la palabra y chocó con la coordenada de la pelota. La especificación las vuelve contextuales donde no hay ambigüedad: después de un punto o como nombre de campo, una palabra clave es un nombre. Como variables siguieron prohibidas en la versión 7, y ese era un costo real de usar palabras clave cortas en español; la versión 8 lo resolvió, como se explica abajo.'));
c.push(h2('Cambios de la versión 8: lo que enseñaron las generaciones'));
c.push(p('Después de Pong, Xyn se puso a prueba de otra forma: no como programa, sino como lengua que se aprende. Se escribieron 20 programas de cadena de suministro con datos inventados, y agentes nuevos aprendieron Xyn uno del otro durante tres generaciones, sin poder ejecutarlo; después se corrió un ensayo controlado con nueve escritores y dos lectores. El experimento completo está en el complemento «Tres generaciones de Xyn». Estos son los cambios que la especificación adopta.'));
c.push(...tabla(['Cambio', 'Lo que mostró el experimento', 'Evidencia'], [
  ['Vocabulario del dominio: filtro en los recorridos, `suma`, `techo`, `piso`, `redondear`', 'Sin sumar ni filtrar listas no se podía escribir casi ninguna tarea de cadena de suministro', 'Los 20 programas del corpus los usan'],
  ['`o`, `y`, `si` y `no` como palabras contextuales', 'Usar `o` para una orden hizo fallar cuatro programas; una advertencia escrita no lo evitó', '54 de 54 programas del ensayo pasan con el cambio y 52 sin él; ninguna regresión'],
  ['Precedencia documentada', 'Lectores y escritores dudaron qué se evalúa primero entre `no`, `y` y `o`', 'La pidieron los dos lectores y varios escritores'],
  ['Recomendación de estilo', 'Con `o` y `y` como nombres, tres construcciones obligaron a leer dos veces', 'Seguridad de lectura de 4.5 contra 4.75'],
  ['Mensajes que sugieren la corrección', 'Un agente inventó `historia[i]` y el error solo decía que se esperaba un corchete', 'Implementado para palabras reservadas, índices y `rango`'],
  ['Una cartilla que viaja con cada corpus', 'Sin ella se perdieron seis construcciones en una generación', 'Con ella se conservaron en dos corridas'],
  ['Traductor que trabaja sobre el árbol', 'Una variable `o` salía en alemán como `oder`', 'Ida y vuelta exacta en 324 programas'],
], [2800, 3600, 2960], { primeraCol: true }));
c.push(h3('Vocabulario del dominio'));
c.push(p('Es el paso de elaboración del modelo de Haugen: una lengua estandarizada que llega a un dominio nuevo necesita sus palabras. Para la cadena de suministro, las que faltaban eran filtrar, sumar y redondear.'));
c.push(...codigo(`fn total_pendiente(ordenes: Lista[Orden]) -> Decimal
    efectos: ninguno
=
    suma([pendiente(orden) para orden en ordenes si orden.abierta])

fn tarimas_necesarias(piezas: Decimal, por_tarima: Decimal) -> Decimal
    efectos: ninguno
    requiere: piezas >= 0 y por_tarima > 0
=
    techo(piezas / por_tarima)`, 'Filtro, suma y redondeo hacia arriba'));
c.push(h3('Palabras clave contextuales'));
c.push(p('La versión 7 dejaba usar `y`, `o`, `si` y `no` como nombres de campo, pero no como variables. El experimento mostró que eso no basta: `o` es la inicial natural de una orden, como `y` la de una yarda, y en cuatro programas distintos esa costumbre chocó con la palabra clave. Escribir la advertencia en la cartilla no lo evitó. En la versión 8, las cuatro palabras son clave donde el lenguaje las espera y nombres en cualquier otro lugar.'));
c.push(...tabla(['Palabra', 'Es palabra clave cuando', 'Es nombre cuando'], [
  ['`o`, `y`', 'Aparece entre dos operandos', 'Empieza una expresión: un operador nunca empieza un operando'],
  ['`no`', 'Lo sigue algo que empieza un operando: un nombre, un número, un paréntesis', 'Lo sigue un punto, un operador o el fin de línea'],
  ['`si`', 'Abre una línea, o va después de la lista en un recorrido', 'Lo sigue `=` o un operador, o aparece dentro de una expresión'],
], [1400, 3980, 3980], { primeraCol: true }));
c.push(...codigo(`[y.nombre para y en yardas si y.cajones > 0 y disponibles(y) == 0]`, 'Escrito por dos agentes en el ensayo: válido en la versión 8'));
c.push(p('El ensayo controlado no encontró ninguna regresión: de 317 programas válidos en la versión anterior, ninguno cambia de árbol, y 10 que antes se rechazaban ahora compilan. En la lectura, los dos lectores acertaron 8 de 8, con y sin esos nombres.'));
c.push(h3('Qué se evalúa primero'));
c.push(...tabla(['Orden', 'Operación'], [
  ['1', 'Llamadas, campos y sufijos: `f(x)`, `e.kilos`, `r?`, `e con { ... }`'],
  ['2', 'El menos de un solo término: `-x`'],
  ['3', '`*` y `/`'],
  ['4', '`+` y `-`'],
  ['5', '`++`'],
  ['6', 'Comparaciones: `==`, `!=`, `<`, `<=`, `>`, `>=`'],
  ['7', '`no`'],
  ['8', '`y`'],
  ['9', '`o`'],
], [1200, 8160], { primeraCol: true }));
c.push(p('Así, `no a > b` es `no (a > b)`. Es la precedencia de la mayoría de los lenguajes; no cambió nada en el analizador, solo quedó escrita.'));
c.push(h3('Estilo: aceptar en la gramática, desaconsejar en el estilo'));
c.push(p('Las academias resuelven así las formas que la gente usa y que confunden: la gramática las acepta y la guía de estilo las desaconseja donde se prestan a error. Xyn hace lo mismo. El compilador acepta `o` y `y` como nombres; la guía recomienda nombres completos, como `orden` o `yarda`, cuando la variable aparece en la misma condición que un operador lógico.'));
c.push(h3('La cartilla'));
c.push(p('Con la versión 8, Xyn se distribuye con una cartilla: un programa de 60 líneas que usa todo el vocabulario básico y viaja con cualquier corpus de ejemplos. En el experimento, las construcciones que no aparecían en las tareas de una generación desaparecían en la siguiente, porque cada aprendiz hereda solo lo que su antecesor necesitó. La cartilla hace el trabajo de la escuela: mantiene viva la parte de la lengua que el uso diario no repite.'));
c.push(h3('El traductor sobre el árbol'));
c.push(p('El traductor entre idiomas ya no cambia palabras en el texto, sino las que el analizador leyó como palabras clave. Una variable `o` sigue siendo `o` en alemán: `[o.folio für o in xs wenn dias_atraso(o) > 0]`. En los 324 programas del experimento que compilan, el árbol en alemán es idéntico, y traducir de vuelta devuelve el texto original carácter por carácter. El traductor a JavaScript también aprendió el vocabulario nuevo, y da los mismos resultados que el intérprete.'));

c.push(h2('Cambios de la versión 9: lo que enseñó una aplicación real'));
c.push(p('La calculadora y Pong probaron que Xyn podía escribir programas pequeños. La versión 9 viene de algo más cercano al trabajo: un planeador de embarques semanal, con datos inventados, escrito por completo en Xyn y traducido a JavaScript. Ordena las órdenes de la semana por día, descuenta el material a la mano en el orden en que salen, pide las aprobaciones del cliente y comercial y las tres firmas del PFA en los embarques aéreos, vigila la capacidad del andén y lleva una bitácora con deshacer. Está publicado como página, con su código en español y en alemán.'));
c.push(...tabla(['Medida', 'Valor'], [
  ['Líneas de Xyn sin comentarios', '480'],
  ['Funciones revisadas en el registro de producción', '55'],
  ['Propiedades probadas con casos al azar', '6, todas pasan'],
  ['JavaScript escrito a mano', '47 líneas: el anfitrión, que no sabe qué es un embarque'],
  ['Intérprete contra navegador', 'Las mismas 174 figuras en cada uno de 19 pasos de un escenario'],
], [4200, 5160], { primeraCol: true }));
c.push(p('La primera versión de la herramienta funcionó, pero dejó cuatro huecos en el lenguaje. Los cuatro se resolvieron en tres versiones de la misma herramienta, y cada solución se midió contra la versión anterior.'));
c.push(...tabla(['Cambio', 'Lo que mostró la herramienta', 'Evidencia'], [
  ['Figuras de interfaz: `Etiqueta`, `Caja` y `Zona`', 'Pong solo necesitaba rectángulos y letreros centrados; una herramienta necesita texto a la izquierda, cajas y lugares donde hacer clic', 'Sin ellas no hay herramienta'],
  ['`aplanar`', 'Cada orden produce varias figuras, y el tablero era una lista de listas que no había forma de juntar', 'Se usa en cada pantalla'],
  ['Patrones de lista en `segun`', 'Para sacar «la orden seleccionada» o la última foto del historial había que usar listas de cero o un elemento', '13 rodeos pasaron a 0; el código bajó de 508 a 495 líneas, con el mismo dibujo en 22 pasos'],
  ['Eventos con tipo en las zonas', 'Los clics llegaban como texto; borrar una respuesta compilaba y el botón dejaba de hacer algo', '36 comparaciones de texto pasaron a 0; 27 casos que el verificador revisa'],
], [2600, 3900, 2860], { primeraCol: true }));
c.push(h3('Patrones de lista'));
c.push(p('Un `segun` sobre una lista acepta tres formas: `[]` para la vacía, `[x]` o `[x, y]` para un largo exacto, y `[x, ...resto]` para el primero y lo demás. Es lo que hacen Erlang, Haskell y Rust. El verificador razona sobre los largos: un `segun` está completo si un patrón con `...resto` cubre «k o más» y los patrones exactos cubren cada largo menor que k, o si un nombre toma la lista completa.'));
c.push(...codigo(`segun [o para o en m.ordenes si o.folio == m.seleccion]
    [o] -> fondo ++ ficha(m, o)
    otro -> fondo ++ [Etiqueta(...)]

segun m.fotos
    [] -> m con { aviso: ["no hay cambios que deshacer"] }
    [f, ...anteriores] -> m con { ordenes: f.ordenes, fotos: anteriores }`, 'La orden seleccionada y deshacer, en la versión 2 de la herramienta'));
c.push(p('Si falta un largo, el mensaje dice cuál: «segun sobre una lista no cubre todos los largos; faltan: listas de 1 elemento». No hay índices: lo que en otros lenguajes es `xs[0]` y puede fallar en ejecución, aquí es un caso que el verificador obliga a pensar.'));
c.push(h3('Eventos con tipo en la frontera'));
c.push(p('En la versión 7, la frontera recibía teclas y toques. Una herramienta necesita botones, y la primera solución fue que cada zona llevara dos textos, la acción y el dato. Funcionaba, pero la respuesta era una cadena de comparaciones de texto que el verificador no podía revisar. En la versión 9, `Zona` lleva un valor del tipo de evento que el módulo declara en su frontera. El anfitrión no lo interpreta: cuando hay un clic, lo devuelve tal cual.'));
c.push(...codigo(`tipo Evento =
    | Seleccionar(Texto)
    | Editar(Texto, Accion)
    | Deshacer
    | Reiniciar
    | CerrarAviso

Zona(x, y, 114, 26, Editar(o.folio, PfaJefe))

fn actualizar(m: Mundo, e: Evento) -> Mundo
    efectos: ninguno
=
    segun e
        Seleccionar(folio) -> m con { seleccion: folio, aviso: [] }
        Editar(folio, accion) -> editar(m, folio, accion)
        Deshacer -> deshacer(m)
        Reiniciar -> mundo_inicial()
        CerrarAviso -> m con { aviso: [] }`, 'La frontera de la herramienta en la versión 3'));
c.push(p('La prueba que justifica el cambio fue de dos lados. En la versión 2, borrar la respuesta a «reiniciar» compilaba sin aviso. En la versión 3, agregar una acción `Cancelar` sin atenderla produce dos errores, en las dos funciones donde falta: «segun no cubre todos los casos de Accion; faltan: Cancelar». Es el principio de la frontera de la versión 7 llevado un paso más lejos: no solo la lógica queda del lado verificable, también la lista completa de lo que el usuario puede hacer.'));
c.push(h3('Compatibilidad'));
c.push(p('Los cuatro cambios se probaron contra los 318 programas escritos hasta ahora: ninguno cambia de árbol, es decir, ninguno cambia de significado. El único programa que usaba la forma anterior de `Zona` era la propia herramienta, que se reescribió. La guía del lenguaje se actualizó con las figuras, `aplanar`, los patrones de lista y los eventos con tipo.'));

c.push(h2('Cambios de la versión 10: lo que enseñó mantener una herramienta'));
c.push(p('Una herramienta se escribe una vez y se cambia muchas. La versión 10 viene de seis ensayos de mantenimiento sobre el planeador de embarques, con 20 agentes, y de 24 errores sembrados a propósito, los mismos en cada ensayo. El orden de los resultados importa, porque cada ensayo corrigió la conclusión del anterior.'));
c.push(...tabla(['Ensayo', 'Pregunta', 'Resultado'], [
  ['2', '¿Pueden agentes que no conocen Xyn hacer cambios difíciles?', 'Sí, 8 de 8, y en Python igual de bien: con agentes capaces, el lenguaje no decide si una herramienta se puede mantener'],
  ['3', '¿Qué errores atrapa cada lenguaje?', 'Xyn atrapa 12 de 23 antes de usar la herramienta y el Python habitual 8; la ventaja viene de los casos completos y los contratos. Once de doce errores de lógica pasan en los dos'],
  ['4', '¿Y si las reglas del negocio se escriben como propiedades?', 'De 12 a 23 o 24 de 24, en los dos lenguajes; y aparece un defecto real del planeador'],
  ['5', '¿Ayuda generar valores de cualquier tipo?', 'No: el azar por tipo nunca llega a una orden embarcada, y los agentes arman estados a mano'],
  ['6', '¿Y recorrer la herramienta con clics?', '24 de 24, sin armar estados a mano, con contraejemplos de dos clics o menos; pero la revisión tarda 25 minutos'],
  ['7', '¿Se puede hacer rápido?', 'De 25 minutos a entre 34 y 61 segundos, sin cambiar el lenguaje'],
], [900, 3300, 5160], { primeraCol: true }));
c.push(h3('Propiedades de cualquier tipo'));
c.push(p('Hasta la versión 9, las variables de `para todo` eran números, y quien escribía una propiedad tenía que convertir números en órdenes o acciones. Ahora pueden ser de cualquier tipo del programa: textos, listas, registros y tipos con casos. El verificador arma los valores solo, y los textos salen sobre todo del estado inicial de la herramienta, como folios y claves de material, porque son los valores del dominio. Cuando una propiedad falla, el verificador simplifica el caso y lo muestra escrito en Xyn. El cuerpo de una propiedad puede nombrar valores intermedios, como una función.'));
c.push(h3('Recorridos'));
c.push(p('Un módulo con anfitrión tiene además el tipo `Recorrido`: una lista de eventos que el verificador arma haciendo clic, en cada paso, en una de las zonas que la herramienta dibuja, como alguien que la explora sin saber usarla. Prefiere los clics que llevan a un estado nuevo, y así un recorrido firma, aprueba, embarca y mueve órdenes. En 200 recorridos, el 27 % terminó con una orden embarcada; con valores armados por tipo, ninguno. Si un clic rompe un contrato mientras se recorre, también cuenta como falla.'));
c.push(...codigo(`propiedad "a una orden nunca le falta más de lo que pide"
    para todo r: Recorrido
        m = correr(mundo_inicial(), r)
        todos([faltante(m, od) <= piezas(od) para od en m.ordenes])

# con la versión anterior del planeador, el verificador responde:
# r = [Editar("SO-4106", CantidadMas), Editar("SO-4106", CantidadMas)]`, 'Una regla del negocio y el contraejemplo, repetible a mano'));
c.push(h3('Revisar rápido'));
c.push(p('La primera versión de los recorridos tardaba 25 minutos por revisión, y un agente tuvo que partir su archivo en seis pedazos. Dos rasgos que Xyn ya tenía lo resolvieron. Una función declara sus efectos, y los valores no cambian después de creados; así que el verificador puede recordar lo que calculó cada función sin efectos y devolverlo la próxima vez. Y todas las propiedades comparten los mismos recorridos, así que repiten estados que el verificador ya conoce. La revisión bajó a entre 34 y 61 segundos, y a 4 segundos en un modo rápido de 50 casos. Las reglas que existían para revisar el código también sirven para revisarlo rápido.'));
c.push(h3('Compatibilidad y lo que se corrigió'));
c.push(p('Los cambios se probaron contra 375 programas: ninguno cambia de árbol, y las 1,313 propiedades de los 355 que las tienen dan el mismo resultado. El planeador publicado pasó a su cuarta versión, con 64 propiedades y tres defectos corregidos que salieron de escribir las reglas: el mismo material en dos renglones, un faltante mayor que lo pedido y dos órdenes que podían empatar en secuencia. La guía del lenguaje va en la edición 9.5.'));
c.push(...caja('nota', ['La lección de la versión 10 no es una construcción nueva sino un orden de prioridades. El compilador revisa la forma; los contratos, los rangos; y solo las propiedades revisan las reglas del negocio, que es donde estuvo casi todo error que llegaba al usuario. Por eso el esfuerzo del lenguaje se movió hacia hacer las propiedades fáciles de escribir, de llevar a los estados donde importan y de correr.'], 'Lo que cambió de fondo'));

c.push(h2('Cambios de la versión 11: lo que pedían los agentes y una segunda herramienta'));
c.push(p('La versión 10 terminó con una lista de pendientes: las propiedades costaban muchas líneas, la revisión dependía de un intérprete lento que no es lo que corre en la página, y todo se había medido con un solo programa. La versión 11 atiende los tres, en tres ensayos más.'));
c.push(...tabla(['Ensayo', 'Pregunta', 'Resultado'], [
  ['8', '¿Sirven las formas que los agentes pedían?', 'Con cuatro formas nuevas, las propiedades del planeador bajaron entre 16 % y 18 % y siguen atrapando 24 de 24'],
  ['9', '¿Se puede revisar sobre el JavaScript de la página?', 'El mismo veredicto que el intérprete en 50 de 50 versiones, de 15 a 40 veces más rápido'],
  ['10', '¿Se repite todo en otra herramienta?', 'Sí: 17 y 16 de 18 errores, cinco defectos reales encontrados y corregidos, y el mismo hueco en los indicadores'],
], [900, 3300, 5160], { primeraCol: true }));
c.push(h3('Cuatro formas nuevas'));
c.push(p('Las cuatro salieron de lo que varios agentes pidieron por separado en sus reportes. Una decisión completa, `si` con su `sino` o `segun`, puede dar el valor de un nombre. Un recorrido puede tener dos `para`, y el filtro ve los dos nombres. Un `no` justo después de una comparación niega solo lo que sigue. Y `textos_en` y `zonas_en` dan lo que un dibujo muestra y dónde se puede hacer clic, sin escribir los siete casos de `Figura`. Las dos formas más pedidas fueron las que más líneas quitaron; la que pidió un solo agente no se usó.'));
c.push(...codigo(`color = si carga > CAPACIDAD
    ROJO
sino
    VERDE

[a.folio para a en pend para b en pend si a.dia == b.dia y a.folio != b.folio]`, 'Una decisión a la derecha de «=» y dos recorridos'));
c.push(p('El ensayo también encontró un error en la guía, no en el lenguaje: decía que un `segun` podía terminar con un caso general, y eso solo vale para listas. Sobre un tipo con casos hay que nombrar cada uno, para que un caso nuevo obligue a revisar cada `segun`. Esa frase explicaba una queja que se repitió en tres ensayos. En un lenguaje que se aprende leyendo una guía, la guía también es parte del lenguaje.'));
c.push(h3('Revisar el código que corre'));
c.push(p('El traductor a JavaScript ahora traduce también las propiedades, y el verificador las corre sobre el mismo código que corre en la página, con los recorridos armados en JavaScript. Las 64 propiedades del planeador se revisan en 2 segundos, contra 36 en el intérprete. Cada falla se repite en el intérprete: si también falla, el verificador simplifica el contraejemplo; si no, avisa que el intérprete y el JavaScript no coinciden, porque es un error del traductor. Un error sembrado en el traductor se atribuyó bien, pero solo lo vio la propiedad que comparaba contra un número escrito a mano: las que comparan contra un cálculo propio también pasan por el traductor. Contra el traductor sirven los números escritos a mano y la comparación de dibujos.'));
c.push(h3('Una segunda herramienta'));
c.push(p('Para saber si lo aprendido era de Xyn o del planeador, se escribió otra herramienta: un tablero de liberación a piso que reparte componentes según una lista de materiales y las llegadas de compra. Se sembraron 18 errores antes de que dos agentes escribieran sus propiedades. Sin propiedades de negocio se atrapan 6; con ellas, 17 y 16. El hueco también se repitió: los dos dejaron sin revisar un indicador del encabezado, como cuatro de los seis agentes del planeador. La guía ahora pide una propiedad por cada número que la herramienta muestra, porque ese número también decide lo que hace quien la usa. Escribir las reglas encontró cinco defectos reales, como una orden atrasada que ya no se podía mover, y la herramienta publicada los corrige, con 44 propiedades que atrapan los 18 errores en unos 4 segundos.'));

c.push(h2('Cambios de la versión 12: para toda orden'));
c.push(p('La versión 11 dejó un hueco abierto: en las dos herramientas, los agentes dejaban sin revisar los indicadores del encabezado, porque los veían como presentación. Y dejó una costumbre a la vista: nueve de diez archivos de propiedades decían «para toda orden» a mano, con una función propia o comparando una lista filtrada con `[]`, y casi todos descartaban a mano los números al azar sin sentido. La edición 9.8 atiende las dos cosas.'));
c.push(...lista([
  '**Todas y alguna.** Reciben una lista de afirmaciones: `todas([o.cantidad > 0 para o en m.ordenes])`.',
  '**Rangos en las variables de una propiedad.** Con `para todo d: Flotante entre 1 y 5`, el verificador solo arma valores dentro del rango, sobre todo los extremos y los enteros, y no se sale de él al simplificar un contraejemplo.',
  '**Una regla en la guía.** Cada número que la herramienta muestra, como «órdenes con faltante», necesita su propiedad, porque decide lo que hace quien la usa.',
]));
c.push(...codigo(`propiedad "a ninguna orden de un día le falta más de lo que necesita"
    para todo r: Recorrido, d: Flotante entre 1 y 5
        m = correr(mundo_inicial(), r)
        todas([falta(m, o, p) <= necesita(m, o, p) para o en m.ordenes para p en partes_de(m, o) si o.dia == d])`, 'Las dos formas nuevas en una propiedad'));
c.push(p('Dos agentes nuevos repitieron la tarea del ensayo 10 sobre el tablero de liberación, con los mismos 18 errores sembrados. Los dos atraparon los 18, incluido el indicador que se había escapado a seis agentes antes, y los dos leyeron el número desde la pantalla. Usaron `todas` y `alguna` más de 30 veces cada uno y nadie volvió al rodeo de antes. Pero las pruebas no se acortaron: las líneas por propiedad quedaron casi iguales, porque lo que ocupa espacio es el cálculo propio de cada regla. Lo que cambió fue el trabajo: terminaron en 7 y 8 minutos, con 27 y 37 revisiones, contra 9 a 15 minutos y 73 a 151 revisiones antes.'));
c.push(p('Los 407 programas escritos hasta ahora dan el mismo árbol en la 9.8, y las 1,539 propiedades de los 362 que las tienen dan el mismo resultado. Las formas nuevas se traducen al alemán (`jede`, `irgendeine`, `zwischen`) y a JavaScript.'));
c.push(...caja('nota', ['El hueco que más se repitió en once ensayos no se cerró con una construcción del lenguaje sino con una frase en la guía. Un ensayo antes, una frase equivocada en la guía había producido la misma queja en tres ensayos. En un lenguaje que se aprende leyendo, lo que la guía nombra es lo que se revisa. Con esta versión, la parte de las propiedades parece completa: lo que los agentes piden ahora, como buscar dentro de un texto o ramas de varias líneas en un `segun`, ya es del lenguaje entero.'], 'Lo que cambió de fondo'));

c.push(h2('Cambios de la versión 13: el lenguaje entero'));
c.push(p('La versión 12 cerró la parte de las propiedades. Lo que los agentes pedían después ya era del lenguaje entero: ramas de varias líneas, saber en qué renglón va cada elemento, ordenar, el menor y el mayor de una lista, y un «si» que quepa en una expresión. La versión 13 reúne cuatro ediciones del prototipo, de la 9.9 a la 9.12, y cuatro ensayos más. Cada uno siguió el mismo método: se agrega una forma, se comprueba que ningún programa anterior cambie de significado, y dos agentes nuevos simplifican las dos herramientas publicadas con ella, sin cambiar un solo dibujo.'));
c.push(...tabla(['Ensayo', 'Edición', 'Lo que se agregó', 'Lo que pasó'], [
  ['12', '9.9', 'Ramas de varias líneas en un `segun`; `incluye`, `empieza_con`, `termina_con`; `primeros`', 'Se usaron las ramas largas; las funciones de texto y `primeros`, no. Planeador de 583 a 530 líneas'],
  ['13', '9.10', 'Recorrido con posición: `[e para x, k en xs]`', 'Usado en 7 lugares; desaparecen las funciones recursivas que contaban renglones'],
  ['14', '9.11', 'Recorrido ordenado con `por`; `menor_de` y `mayor_de`', '`menor_de` y `mayor_de` se usaron 4 veces; `por`, pedido por dos agentes, ninguna'],
  ['15', '9.12', '«si» de una línea: `si c entonces a sino b`', 'Usado 19 veces en las dos herramientas; desaparece `si_marca`'],
], [900, 900, 3600, 3960], { primeraCol: true }));
c.push(h3('Ramas de varias líneas'));
c.push(p('Una rama de un `segun` puede tener varias líneas, como una rama de `si`; la última es su valor. Antes, una rama larga obligaba a sacar una función solo para alojarla. En el tablero de liberación desaparecieron cuatro funciones así, y en el planeador trece.'));
c.push(h3('Saber en qué renglón va'));
c.push(p('Xyn no tiene índices, porque un índice fuera de la lista falla. Pero dibujar una lista de textos uno debajo del otro necesitaba saber la posición de cada uno, y las dos herramientas lo resolvían con funciones recursivas. El recorrido con posición da el lugar de cada elemento en la lista original, contando desde 0, sin abrir la puerta a los índices.'));
c.push(...codigo(`[Etiqueta(x, y + k * 18, t, 11, 400, GRIS) para t, k en textos]`, 'Cada texto en su renglón, sin recursión'));
c.push(h3('Ordenar, el menor y el mayor'));
c.push(p('`menor_de(xs, si_vacia)` y `mayor_de(xs, si_vacia)` piden lo que dan si la lista está vacía, porque Xyn no inventa un valor. Quitaron las dos últimas funciones recursivas del tablero de liberación. El recorrido ordenado, `[o para o en xs si c por clave]`, se pidió en el ensayo 13 para calcular la fila de cada tarjeta, pero esa fila ya se calculaba en una línea, y ordenar habría cambiado el orden de las figuras y el trato de los empates. Es la primera forma pedida por dos agentes que no sobrevivió a la medición. Queda en el prototipo marcada como forma en prueba, y se quita si la siguiente herramienta tampoco la usa.'));
c.push(h3('El «si» de una línea'));
c.push(p('Lo pidieron tres agentes en tres ensayos, y el planeador tenía una función, `si_marca`, que solo existía para alojar una decisión dentro de una expresión. `si c entonces a sino b` da un valor y cabe en cualquier expresión. El `sino` es obligatorio y las dos ramas dan el mismo tipo. `entonces` no es palabra reservada: solo cuenta en la misma línea que un `si`, así que ningún programa que la use como nombre se rompe. En alemán es `wenn c dann a sonst b`.'));
c.push(...codigo(`color = si carga > CAPACIDAD_TARIMAS entonces ROJO sino VERDE
marco = si m.seleccion == o.folio entonces [Caja(x, y, 180, 64, 6, BRONCE)] sino []`, 'Dos usos tomados de las herramientas'));
c.push(h3('Compatibilidad y lo que costó'));
c.push(p('Cada edición se probó contra todos los programas escritos hasta ese momento. En la 9.12 son 425 programas que dan el mismo árbol y 1,755 propiedades de 366 programas con el mismo resultado. Las formas nuevas se traducen al alemán y a JavaScript, y en cada ensayo el intérprete y el navegador dieron el mismo dibujo en miles de clics. Desde antes de la edición 9.9, el tablero de liberación pasó de 512 líneas y 64 funciones a 452 y 55, y el planeador de 583 líneas y 74 funciones a 489 y 60, con las mismas propiedades y 0 diferencias en cada comparación de 300 recorridos.'));
c.push(...caja('nota', ['La lección de la versión 13 es sobre el método. Un pedido repetido es una buena señal, pero sigue siendo una hipótesis: el ensayo 14 lo mostró al descartar `por`. Lo que predijo bien cuándo una forma se iba a usar fue otra cosa: que el código ya existente tuviera el hueco a la vista, como `si_marca` o las funciones que contaban renglones. Cada forma que entra cuesta una página más en la guía, y en un lenguaje que se aprende leyendo una guía, esa página la paga cada nuevo hablante.'], 'Lo que cambió de fondo'));
c.push(p('Lo que los agentes piden ahora: un `segun` sobre números y textos, que pidieron los dos agentes del ensayo 15 y que reemplazaría la cadena de `nombre_dia` en las dos herramientas; un elemento opcional en una lista sin escribir `sino []`; unir casos en un `segun`; partir expresiones largas en varias líneas; y funciones locales.'));

c.push(h2('Cambios de la versión 14: cuatro herramientas y lo que falta para series'));
c.push(p('La versión 13 terminó con dos herramientas parecidas, las dos escritas por quien diseñó el lenguaje. La versión 14 agrega dos herramientas muy distintas, escritas por agentes que nunca habían visto Xyn, y cuatro ediciones más del prototipo, de la 9.14 a la 9.17. Todo el código está ahora en un repositorio, y cada cambio entra por una rama propia con su revisión.'));
c.push(...tabla(['Ensayo', 'Edición', 'Lo que se hizo', 'Lo que pasó'], [
  ['16', '9.13', '`segun` sobre números y textos, casos unidos con `|` y `_`', 'Usado en las dos herramientas; dos agentes encontraron el mismo error del traductor a JavaScript'],
  ['17', '9.13', 'Tercera herramienta: un gemelo digital de una planta de rines, escrito por un agente solo con la guía', '0 diferencias con una simulación de referencia; tres defectos que ninguna propiedad veía'],
  ['18', '9.14', '`x es Caso` y `Caso(..)`', '3 usos en el código; su lugar natural está en las pruebas'],
  ['19', '9.14', 'Cuarta herramienta: un pronóstico de demanda con gráfica, escrito por otro agente nuevo', '306 de 306 combinaciones iguales a una referencia en Python; faltan formas para series de tiempo'],
  ['20', '9.15', 'Expresiones en varias líneas dentro de paréntesis, corchetes y llaves', '110 expresiones partidas en las cuatro herramientas'],
  ['21', '9.16', 'Línea que termina en un operador y coma final', 'Un `++` olvidado borraba parte del dibujo sin error; ahora el verificador lo rechaza'],
  ['22', '9.17', 'Dos listas a la par y un recorrido que acumula un estado', 'El pronóstico deja sus funciones recursivas y su revisión baja de 91 a 70 segundos'],
], [900, 900, 3800, 3760], { primeraCol: true }));
c.push(p('Las dos herramientas nuevas respondieron la pregunta que «Lo que todavía no cierra» dejaba abierta: la guía sí alcanza para que alguien que no diseñó el lenguaje escriba un programa real. Y mostraron que cada tipo de programa lleva al lenguaje a un rincón distinto. El gemelo encontró que el intérprete redondeaba la mitad distinto que el navegador; el pronóstico, que dividir entre cero tiraba el verificador y que sin índices una serie de tiempo es cara de escribir. Para eso son las dos formas de la 9.17, que llevan un valor de un mes al siguiente sin abrir la puerta a los índices:'));
c.push(...codigo(`errores = [abs(r - f) / r para r, f en reales, pronosticos si r > 0]
pronostico = [f = d1, a * d + (1 - a) * f para d en demanda]`, 'Dos listas a la par y un recorrido que acumula'));
c.push(...caja('nota', ['La edición 9.16 dejó una regla que vale más que la forma que la provocó. Un cuerpo de función en Xyn aceptaba en silencio un valor sin nombre en medio, que se calculaba y se tiraba. Antes casi nunca pasaba; con una línea que sigue después de un operador, bastaba con olvidar el operador. Ahora el verificador rechaza esa línea y dice qué falta. Cada forma nueva cambia qué errores son fáciles de cometer, y esa es una pregunta que hay que hacerse en cada edición.'], 'Lo que cambió de fondo'));

require('./version15.js').atlas(H);
require('./version16.js').atlas(H);
require('./version17.js').atlas(H);
require('./version18.js').atlas(H);
require('./version19.js').atlas(H);
require('./version20.js').atlas(H);
require('./version21.js').atlas(H);

c.push(h2('Lo que Xyn rechaza'));
c.push(...tabla(['Rechaza', 'Por qué', 'En su lugar'], [
  ['El valor nulo', 'Hoare lo llamó su error de mil millones de dólares', '`Quizas[T]` y atender ambos casos'],
  ['Conversiones implícitas', '`"1" + 1` no debe significar nada', 'Conversión explícita siempre'],
  ['Excepciones invisibles', 'La firma debe decir si algo puede fallar', '`Resultado[T, E]` y supervisores'],
  ['Herencia de clases', 'Acopla lo que no debería estar unido', 'Composición y rasgos, como en Rust y Go'],
  ['Modificar lo ajeno en caliente', 'Lo que lees debe ser lo que se ejecuta', 'Extensiones locales y explícitas'],
  ['Dos formatos', 'Las discusiones de estilo no aportan nada', 'Un formateador único'],
  ['Inseguridad silenciosa', 'Lo peligroso debe poder encontrarse', 'Bloques `inseguro` marcados y listables'],
  ['Puertas traseras en los tipos', 'Un `any` sin rastro desactiva la revisión', '`Dinamico` explícito y contado por la herramienta'],
  ['Números sin declarar', 'El mismo programa daba otro juego en otra máquina', '`# numeros:` al inicio de cada módulo'],
  ['Efectos fuera de la frontera', 'La lógica de un programa vivía en código sin revisar', 'Una declaración `anfitrion` con funciones puras'],
  ['Índices de lista', '`xs[i]` falla fuera de rango y fue lo primero que un aprendiz inventó', '`ultimos`, `suma`, `largo` y recorridos con filtro'],
  ['Palabras clave que prohíben nombres', 'La inicial de una orden chocaba con la disyunción', 'Palabras clave contextuales'],
  ['Sacar un elemento con rodeos', 'Una herramienta de 500 líneas tenía 13 listas de cero o un elemento haciendo de «el que elegí»', 'Patrones de lista, con cobertura revisada por largo'],
  ['Acciones como texto', 'Un botón podía quedarse sin respuesta y el programa compilaba igual', 'Eventos con tipo en las zonas, con `segun` completo'],
  ['Reglas que solo viven en la cabeza', 'Once de doce errores de lógica pasaban sin aviso en cualquier lenguaje', 'Propiedades de negocio, probadas con recorridos sobre la herramienta'],
  ['Revisar una copia', 'El intérprete no es lo que corre en la página', 'Propiedades revisadas sobre el JavaScript, y cada falla repetida en el intérprete'],
  ['Números que se tratan como adorno', 'Seis agentes dejaron sin revisar un indicador que cuenta mal', 'Una propiedad por cada número que la herramienta muestra'],
  ['Recursión para contar o buscar', 'Las dos herramientas tenían funciones recursivas solo para saber un renglón, un mínimo o un máximo', 'Recorridos con posición, `menor_de` y `mayor_de`'],
  ['Formas que nadie usa', 'Cada forma cuesta una página de guía, y `por` se pidió dos veces sin que el código lo necesitara', 'Medir cada forma sobre código real antes de darla por buena; la que no se use, se quita'],
  ['Pruebas que escribe quien escribe el código', 'Las 39 propiedades de una herramienta pasaban con dos reglas que solo servían con los datos de ejemplo', 'Pruebas de otro, limitadas a lo que la herramienta declara en `# pruebas:`'],
  ['Datos vencidos usados en silencio', 'Una demanda de hace dos meses pedía material como si fuera de hoy', '`vale N dias desde`, `segun ... al HOY` y `aunque vencido` a la vista'],
  ['Números sin procedencia', 'Una cuenta con un dato vencido no dejaba rastro, y renovar su fecha lo lavaba', 'Orígenes `medido`, `reportado`, `supuesto` y `vencido` que se heredan y se topan'],
], [2200, 3700, 3460], { primeraCol: true }));

};
