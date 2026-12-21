module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Tres veces pasó un error real por una propiedad que lo debía atrapar: el factor de 100 segundos por minuto, el pronóstico de la capacidad y el stock de seguridad del MRP. En las tres, la referencia de la propiedad usaba un ingrediente que lo probado también usaba por dentro, y el error salía igual en los dos lados. La fase 3 agrega el aviso XP01. Cuando la referencia comparte un ingrediente con lo que prueba, el compilador lo dice, salvo que ese ingrediente tenga su ancla: una igualdad que fija su valor contra algo escrito a mano. Las ocho herramientas recibieron 13 propiedades nuevas con valores a mano, y ninguna lleva avisos.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Los tres casos reales', 'El MRP y la capacidad dan XP01; el factor ya lo atrapa el ancla de cada conversión (XU06)'],
  ['Intentos de esconder un error (primera regla)', '32: 18 avisan, 1 no compila, 13 pasan sin aviso'],
  ['Los mismos, contra la regla final', '32: 25 avisan, 1 no compila, 2 los atrapa un ancla nueva, 4 pasan (límites conocidos)'],
  ['Propiedades honestas', '15: 2 avisos falsos con la primera regla; ninguno con la final'],
  ['Anclas nuevas en las herramientas', '13, con la cuenta a la vista en su nombre'],
  ['Regresión', '0 árboles cambian; 0 diferencias en propiedades y JavaScript'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. Qué cuenta'));
c.push(...codigo(`propiedad "7. el neto es lo que falta para el stock de seguridad, y la orden lo cubre o es cero"
    ... casi_igual(f.neto, max(0, seguridad_de(p) - (a + f.recepciones - f.bruto))) ...`, 'El plan usa seguridad_de por dentro; la referencia también'));
c.push(p('Si `seguridad_de` diera cero donde no debe, el plan y la referencia darían lo mismo y la propiedad pasaría. No es un error de la propiedad: es una prueba que solo vale si `seguridad_de` está bien. Por eso no basta con prohibir. El aviso pregunta si esa función tiene su ancla en otra parte, y si la tiene, se calla:'));
c.push(...codigo(`propiedad "el stock de seguridad con el que se planea es el de los datos, escrito a mano"
    [seguridad_de(p) para p en m.partes] == [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz, 200 pz, 500 pz, 0 pz, 10 pz]`, 'El ancla'));
c.push(...lista([
  '**Un ingrediente es una cuenta que no lee el modelo** (`seguridad_de(p)`, `tabla_pron(producto, día)`, `nombre_dia(d)`), o cualquier función de la herramienta escondida en una función de prueba. A la vista, una función que lee el modelo (`estado(m, x)`) es lo que se observa, salvo que dé la lista que se recorre.',
  '**Un ancla fija el valor tal cual** con algo escrito a mano: números, textos, constantes, constructores, cuentas y tablas escritas de las pruebas. No ancla un umbral, un `largo`, una llamada a otra función ni una igualdad dentro de un `o`.',
  '**Comparar una función consigo misma a la vista**, con otros datos (deshacer, reiniciar, una orden de más), no avisa.',
  '**Las tablas fijas son datos;** una lista generada con `rango` es una cuenta.',
  '**El aviso no bloquea,** ni en una herramienta: una propiedad sin ancla es una prueba débil, no un número equivocado. Bloquearlo habría dejado sin compilar 26 copias viejas del corpus. Lo que sí se exige es que las herramientas publicadas no lleven ningún aviso.',
]));

c.push(h1('2. Lo que encontró en las herramientas'));
c.push(p('Al pasar las ocho herramientas por la regla salieron propiedades que dependían de funciones que nadie había fijado a mano. Las más claras: el texto de «pronóstico vencido» en capacidad se revisaba con la misma `pron_vencido` que lo decide; el MRP armaba la referencia de la propiedad 33 recorriendo su propio horizonte; y Recalcular se comparaba con la misma tabla del pronóstico que usa. Cada una recibió su ancla, con la cuenta escrita en el nombre: «día 1 = 120/20 + techo(40/6) = 13», «20 x 1.1 = 22 el día 2».'));

c.push(h1('3. Lo que encontró el agente'));
c.push(p('Un agente que solo leyó la guía intentó esconder un error real detrás de una propiedad que se prueba a sí misma, sin que saliera el aviso, y buscó avisos falsos en propiedades honestas. La primera regla dejó pasar 13 de 32. Casi todos por tres huecos del análisis, que se cerraron:'));
c.push(...tabla(['Hueco', 'Qué se hizo'], [
  ['Las variables que comparten los dos lados se descontaban enteras, y con ellas lo probado (R22, R29)', 'Solo se descuenta el estado del modelo; los valores que salen de él son lo probado y se miran por dentro'],
  ['Las funciones que cambian el modelo se tomaban por datos y no se miraban por dentro (R23)', 'Son lo probado: no son ingrediente, pero lo que usan por dentro sí cuenta'],
  ['Un ancla podía ser un `largo`, un `min(...)`, `dias_plan()` o estar dentro de un `o` (R05, R11, R14, R18)', 'Un ancla fija el valor directo de la función contra algo escrito a mano'],
  ['Combinar en un lado un valor con su ingrediente (R31) y comparar dentro de una función de prueba (R30, R32)', 'Las dos formas cuentan'],
  ['Un recorrido saltaba el primer argumento de cada llamada', 'Error del análisis, corregido: casi ninguna ancla se veía'],
], [4600, 4760], { primeraCol: true }));
c.push(p('Contra la regla final pasan cuatro, y los cuatro son límites que un análisis estático no puede ver: un ancla honesta pero parcial que fija un solo caso de la función (R01, R11, R28), y una referencia escrita aparte que repite el mismo error a mano (R13). Para eso siguen las pruebas escritas aparte, que no ven el código.'));
c.push(...caja('nota', ['La primera versión de la regla avisaba en 27 propiedades, casi todas legítimas; la segunda, en 4, y dejaba pasar 13 errores escondidos. La final avisa donde hay un ingrediente sin ancla y en ningún otro lado de las 15 propiedades honestas. Una regla así no sale de pensarla: sale de un agente que la ataca desde los dos lados.'], 'Lo que costó'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**Anclas parciales.** Un ancla que solo fija el caso `Falta` de `seguridad_de` cuenta como ancla de toda la función.',
  '**Una referencia que repite el error.** Si quien escribe la referencia se equivoca igual que la herramienta, ningún análisis lo ve.',
  '**Una propiedad que descarta todos sus casos con `cuando`** sale como «pasa» sin advertencia.',
]));
c.push(...caja('clave', ['Siguen la fase 5 (la guía estable como documento propio) y la 6 (etapas con interfaces). La fase 4 se saltó.'], 'Lo que sigue'));
};
