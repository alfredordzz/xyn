module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La edición 9.57 tradujo las palabras de Xyn al inglés. Pero un idioma en el que los errores y la guía están en otro no sirve para aprender. Esta edición traduce los mensajes del compilador y la guía, y los prueba como se debe: dándoselos a alguien que no conoce el lenguaje.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Plantillas de mensajes con su versión en inglés', 'todas: 288'],
  ['Programas con error, traducidos: mismo código en el mismo renglón', '624 de 624'],
  ['Mensajes en inglés de esos programas con español fuera de los nombres', '0 de 14,614'],
  ['Herramienta del agente, solo con la guía en inglés', 'compiló en la segunda corrida; 35 de 35 propiedades'],
  ['Notas del agente', '26'],
  ['Errores del compilador que salieron de ahí', '3'],
], [5400, 3960], { primeraCol: true }));
c.push(p('Con esto termina la fase 8, y con ella el plan de ocho fases. La fase 4 se saltó, porque la fase 1 no la pidió.'));

c.push(h1('1. Los mensajes'));
c.push(p('Cada mensaje lleva un código, como XU01, y el código se reconoce por el texto en español. Traducir los mensajes donde se escriben habría roto eso. Por eso el compilador sigue pensando en español: clasifica el error y lo traduce al mostrarlo, con un catálogo de plantillas y sus huecos.'));
c.push(...codigo(`line 15 · XV01 · «stock» of Part is valid 7 days since «counted»: open it with
«match x.stock at TODAY» (or with the clock, «at m.today»), with the cases Current(d)
and Expired(d, days), or read it openly with «x.stock though expired»`, 'un error de verdad, en un programa en inglés'));
c.push(...lista([
  '**Los nombres salen como en el programa.** En el árbol la palabra es `fecha`; en el mensaje de un programa en inglés es `date`.',
  '**Un mensaje nuevo sin inglés no pasa.** Una prueba recorre el código del compilador y busca cada plantilla en el catálogo.',
  '**Si algo no tuviera traducción,** saldría en español. Nunca se pierde un error.',
]));

c.push(h1('2. La guía, probada'));
c.push(p('Un agente recibió la guía en inglés y la especificación de una herramienta de calibración, la misma de la fase 5, y nada más: ni otros programas ni el código del compilador. La primera corrida dio un solo error; la segunda compiló, con 35 propiedades, todas aprobadas. Después rompió copias de su propia herramienta de unas 20 maneras, y dice que todas se atraparon.'));
c.push(p('Se comprobó aparte que la herramienta compila sin avisos, que sus propiedades pasan y que da el mismo árbol en español y en alemán.'));
c.push(...caja('nota', ['Su único error no era suyo. La guía decía que una función que solo usan las pruebas puede armar un dato con cualquier fecha, y el compilador lo rechazaba. La guía tenía razón.'], 'El primer error'));

c.push(h1('3. Lo que encontraron sus notas'));
c.push(...tabla(['Qué pasaba', 'Qué se hizo'], [
  ['Una función de prueba con unidades en su firma no se reconocía como de prueba: la propia firma contaba como un uso', 'Se corrigió; la herramienta sigue sin poder hacerlo'],
  ['Un contrato roto durante un recorrido salía en español, y en una propiedad sin variables no decía nada', 'Sale en inglés y con su motivo'],
  ['El contraejemplo de un rango de -40 a 40 era -40, como si el número importara', 'Ahora se acerca al cero'],
  ['La guía decía 1000 casos en un lugar y 300 en otro', 'Son 300'],
  ['La guía no decía el tamaño de la pantalla, ni qué zona recibe el clic si dos se enciman, ni dónde va `is` en el orden', 'Se agregó en las dos guías'],
  ['No había una herramienta completa de donde copiar', 'La guía en inglés trae una, y una prueba la compila'],
  ['Las órdenes seguían en español', '`xync check`, `explain`, `translate`, `words`'],
], [5400, 3960], { primeraCol: true }));
c.push(p('Al arreglar el segundo renglón apareció el error más serio, que el agente no había visto. Con `--interprete`, `xync revisar` daba por aprobada una propiedad sin variables que fallaba: «2 + 2 == 5» salía bien. El contraejemplo de una propiedad sin variables está vacío, y vacío se leía como que no había falla. La revisión normal, sobre JavaScript, no tenía el error. La regresión del compilador sí lo tenía, y por eso no podía verlo. Se corrigieron los dos.'));
c.push(...caja('nota', ['El primer arreglo del primer renglón estaba mal. En un archivo sin página, a las reglas solo las usan las propiedades, así que el compilador tomaba la regla por función de prueba y dejaba de revisar sus datos vencidos: aceptaba 27 programas de la fase 3 escritos para engañarlo. Las pruebas y la regresión pasaban; se notó porque un número de este ensayo cambió al medirlo otra vez. Ahora el permiso solo vale en archivos con página, y `regresion.py rechazos` compara también los programas que deben rechazarse.'], 'Un arreglo que abrió un hueco'));

c.push(h1('4. Lo que se queda como está'));
c.push(...lista([
  '**«error» es palabra reservada,** y para medir instrumentos es justo la palabra que se quiere usar. Un campo sí puede llamarse así.',
  '**«though expired» y «as rewind»** se entienden, pero no suenan naturales. Cambiarlas es fácil ahora y difícil después.',
  '**No hay sugerencias** para un nombre casi correcto (`almost_equals`), ni se muestran los dos lados de una igualdad que falla.',
  '**El alemán** tiene todas las palabras, pero sus errores salen en español y no tiene guía.',
  '**Los contratos que se rompen en una página** se muestran en español.',
]));

c.push(h1('5. Cierre del plan'));
c.push(...tabla(['Fase', 'Qué dejó'], [
  ['1. Una herramienta de alguien más', 'El kanban, y el tiempo en horas'],
  ['2. De qué dato viene lo vencido', '`vencido por`'],
  ['3. Propiedades que no se prueban a sí mismas', 'El aviso XP01 y las anclas'],
  ['4. «Puede faltar» en parámetros', 'Se saltó: no hizo falta'],
  ['5. La guía estable', 'La forma estable y su apéndice'],
  ['6. Etapas con interfaces', 'El compilador en etapas que dicen qué usan'],
  ['7. WebAssembly', 'Ocho herramientas iguales a su JavaScript; una página corriendo'],
  ['8. Un tercer idioma', 'Inglés completo: palabras, errores y guía'],
], [4400, 4960], { primeraCol: true }));
c.push(...caja('clave', ['En estas fases, los errores más serios los encontró alguien o algo que no compartía nuestras suposiciones. Un agente que no conocía el código, un tercer camino que calculaba lo mismo de otra manera, un idioma que obligó a mirar cada palabra. Nuestras propias pruebas pasaban con esos errores adentro.'], 'Lo que enseñó el plan'));
};
