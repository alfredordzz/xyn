module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Desde la edición 9.39, el compilador está partido en etapas, una por archivo. Pero el cargador las juntaba en un solo espacio de nombres: cada etapa veía todo lo que definían las demás, antes y después de ella. Así nadie podía saber, leyendo un archivo, de qué dependía. La fase 6 lo cambia. Cada etapa importa al principio solo lo que usa, declara en `__all__` lo que entrega, y una prueba revisa que nadie use un nombre fuera de esa interfaz. Ningún significado cambió: los árboles, los mensajes de error y el JavaScript salen idénticos.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Etapas', '11, cargadas en el orden en que se usan'],
  ['Nombres que cruzan entre etapas', '53 nombres importados de forma explícita, todos de etapas anteriores'],
  ['Ciclos', '1 (tipos e intérprete), roto al mover `texto_expr` a la sintaxis'],
  ['Árboles del corpus', '275 de 275 iguales'],
  ['Mensajes de error', '1,033 programas guardados, 0 con mensajes distintos'],
  ['Propiedades y JavaScript', '0 diferencias'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. Lo que había'));
c.push(p('Un mapa de dependencias, sacado leyendo cada archivo, mostró tres etapas que usaban nombres de etapas posteriores en el orden de carga. La sintaxis usaba `ORIGENES` del origen y `u_norm` de las unidades. Los tipos usaban las funciones de las unidades, el origen, las referencias y los diagnósticos. Y el intérprete y los tipos se usaban mutuamente: el intérprete tomaba `dividir` y `caso_suelto` de los tipos, y los tipos tomaban `texto_expr` del intérprete para escribir sus mensajes.'));
c.push(p('Nada de eso fallaba, porque el cargador le daba a cada etapa los nombres de todas las demás. Pero también significaba que mover una función, o renombrarla, podía romper otra etapa sin que nada lo dijera hasta que esa línea corriera.'));

c.push(h1('2. Lo que se hizo'));
c.push(...lista([
  '**Un orden que se puede seguir:** léxico, diagnósticos, unidades, origen, sintaxis, referencias, tipos, intérprete, propiedades, herramientas y etapas. Cada una solo importa de las anteriores.',
  '**El ciclo, roto:** `texto_expr` escribe una expresión como texto; es de la sintaxis, no del intérprete. Con eso, los tipos ya no dependen del intérprete.',
  '**Importaciones a la vista:** cada archivo empieza diciendo qué recibe, `from .lexico import ErrorCompilacion, Linea`.',
  '**Una interfaz por etapa:** `__all__` dice qué entrega a otras etapas y al paquete. `compilador/INTERFACES.md` lo junta en una página.',
  '**El cargador, simple:** cada etapa se importa como un módulo normal, y el paquete sigue dando los mismos nombres a quien hace `import compilador`.',
  '**Una prueba que lo cuida:** `test_etapas_con_interfaz` revisa cada nombre que usa cada etapa. Se comprobó que falla si una etapa usa un nombre sin importarlo.',
]));
c.push(...codigo(`"""Etapa 3, tipos y efectos: el verificador."""
from .diagnosticos import AVISOS, AVISOS_SUAVES, Diagnostico
from .lexico import ErrorCompilacion, Linea
from .origen import analizar_origenes, desarmar_vigencia, vigencias_de
from .referencias import analizar_referencias
from .sintaxis import texto_expr
from .unidades import MARCAS, MARCAS_COMO, analizar_unidades`, 'El principio de los tipos: todo lo que usa de las demás etapas'));

c.push(h1('3. Lo que apareció de paso'));
c.push(p('Al probar todos los comandos y scripts sobre el cargador nuevo apareció una falla que no era de esta fase. Desde la fase 2, las pruebas escritas aparte del kanban no compilaban: al pegarlas se quitan las propiedades de la herramienta, sus funciones de prueba quedaban sin que nadie las llamara, y la regla de los números sin marca las revisaba como código de la herramienta. Ahora esa regla no se aplica a una función que nadie llama, y una prueba nueva corre las pruebas aparte del kanban en cada revisión del compilador.'));
c.push(...caja('nota', ['La falla estuvo escondida tres fases porque la suite no corría las pruebas aparte. Es la misma lección del ensayo 61, aplicada al compilador: lo que no se prueba en cada vuelta se rompe sin que nadie lo note.'], 'Lo que costó'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**Los tipos siguen siendo la etapa más grande** y la que más recibe: orquesta las unidades, el origen y las referencias. Partirla sería el siguiente paso si alguna vez estorba.',
  '**La interfaz dice qué nombres cruzan, no qué forma tienen los datos.** El árbol sigue siendo tuplas; describirlas sería otra fase.',
]));
c.push(...caja('clave', ['Sigue la fase 7: compilar a WebAssembly, la meta original del prototipo.'], 'Lo que sigue'));
};
