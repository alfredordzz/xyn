module.exports = function (H) {
const { c, p, h1, lista, caja, tabla } = H;
c.push(h1('Resumen'));
c.push(p('Después de sesenta ediciones, faltaba una pregunta: ¿una herramienta en Xyn deja pasar menos datos falsos que la misma en Python cuidado? El criterio para ganar se escribió antes de empezar. El resultado es un empate, y Xyn costó más.'));
c.push(...tabla(['Medida', 'Xyn', 'Python'], [
  ['Fallas graves, en 232 casos ocultos por herramienta', '0, 0 y 0', '0, 0 y 0'],
  ['Fallas no graves, en 130 casos', '1, 1 y 1', '0, 0 y 0'],
  ['Tokens por agente', '212 mil', '140 mil'],
  ['Llamadas a herramientas por agente', '31', '10'],
  ['Renglones de código', '762', '904'],
  ['Renglones de pruebas', '367', '715'],
], [4560, 2400, 2400], { primeraCol: true }));

c.push(h1('1. Cómo se hizo'));
c.push(...lista([
  '**Una herramienta nueva.** Decide qué tarimas van en qué camión, cuánto pesa y si ya puede salir. Hay pesadas y tarifas que vencen, pesos declarados que nadie midió, datos que faltan y archivos sucios.',
  '**Seis agentes.** Tres recibieron la guía de Xyn. Tres recibieron una página con prácticas de Python cuidado: tipos estrictos, un tipo por unidad, lo desconocido como «no se sabe» y una propiedad por regla.',
  '**Pruebas ocultas.** Un séptimo agente las escribió sin saber en qué lenguajes se programaba. Se quitó 1 de 363 casos, antes de correrlos, porque la especificación no lo decidía.',
  '**Un cambio de reglas.** Después llegaron una báscula en libras, tarimas refrigeradas que vencen antes y un cobro mínimo.',
]));
c.push(p('El tema favorecía a Xyn: pesos, vigencias, datos que faltan y archivos son justo lo que dice cuidar. A Python lo favorecía que los agentes ya lo conocen.'));

c.push(h1('2. Qué red detiene un error'));
c.push(p('Como nadie falló, se agregó otra medida, anotada como exploratoria antes de correrla. A cada herramienta se le hicieron 60 errores al azar y se vio cuáles detenía su propio verificador.'));
c.push(...tabla(['De 180 errores por lenguaje', 'Xyn', 'Python'], [
  ['Los detiene el compilador, o mypy', '8', '34'],
  ['Los detienen las propiedades o las pruebas', '122', '123'],
  ['No cambian nada que las pruebas ocultas vean', '47', '23'],
  ['Pasan', '3, uno grave', '0'],
], [4560, 2400, 2400], { primeraCol: true }));
c.push(p('Tampoco aquí hay ventaja para Xyn. Estos errores son cambios pequeños de signo, comparación o número, no los que comete una persona: no miden si alguien suma kilos con libras.'));

c.push(h1('3. Lo que Xyn sí ahorró, y lo que estorbó'));
c.push(...lista([
  '**Ahorró casi un tercio de los renglones,** sumando código y pruebas. Los agentes de Python escribieron a mano su lector de archivos, y anotaron trampas de float, de csv y de NaN que Xyn ya resuelve.',
  '**Una vigencia no puede depender del dato.** Los tres agentes de Xyn tuvieron que revisar aparte los 2 días de las refrigeradas. El compilador no cuida esa cuenta.',
  '**Un campo no puede vencer y faltar a la vez.** La tarifa hace las dos cosas. Dos pusieron la vigencia en el nombre del destino y uno la revisó a mano.',
  '**La unidad «pesos» choca con la columna «Peso».** Los tres tuvieron que cambiarle el nombre.',
  '**Xyn adivina una fecha.** Con puntos, 3.4.2026 entra como 3 de abril. Las tres herramientas de Python la rechazan, que es lo que pedía la especificación. Ningún caso oculto lo probó, así que no está en la tabla.',
]));

c.push(h1('4. Qué quiere decir'));
c.push(p('Un empate con todos en cero no prueba que los dos sean iguales. Prueba que esta tarea no los distingue: la especificación era muy clara y los agentes, muy capaces. Son seis herramientas y un solo tema.'));
c.push(p('Pero la carga de la prueba es de Xyn, y donde más debía ganar no ganó. Coincide con el ensayo 4: cuando las reglas se escriben como propiedades, la diferencia entre lenguajes desaparece. Lo que tuvieron en común las seis fue el método: una especificación que dice qué no se sabe, una propiedad por regla, errores a propósito y pruebas escritas por alguien más.'));
c.push(...lista([
  '**Lo que se sostiene:** el método, las reglas sobre los datos y el lector que no adivina números.',
  '**Lo que no se sostiene por ahora:** que haga falta un lenguaje nuevo para tenerlos.',
  '**Lo que falta medir:** personas en lugar de agentes, especificaciones incompletas y herramientas que se mantienen durante meses.',
]));
c.push(...caja('clave', ['Convenía preguntarlo antes. La pregunta que decide un proyecto se hace cuando todavía sería barato que la respuesta no guste.'], 'Lo que se aprende'));
};
