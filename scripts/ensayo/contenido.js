module.exports = function (H) {
const { c, p, h1, h2, lista, caja, tabla, codigo } = H;

c.push(h1('Resumen'));
c.push(p('El ensayo 19 mostró dónde el diseño sin índices de Xyn se vuelve un costo: en las series de tiempo, donde cada mes depende del anterior. El agente que escribió el pronóstico de demanda tuvo que resolver el suavizamiento y Holt con funciones recursivas a mano, y emparejar la demanda real con el pronóstico con recorridos dobles, que hacían tardar su revisión más de un minuto. La edición 9.17 agrega las dos formas que pidió, sin abrir la puerta a los índices.'));
c.push(...tabla(['Herramienta', 'Dos listas a la par', 'Recorrido que acumula', 'Cambio', 'Mismo comportamiento'], [
  ['Liberación a piso', '0', '0', 'ninguno: no tiene series', 'archivo idéntico'],
  ['Plan de embarques', '1', '0', 'una función más clara', '0 diferencias en 300 recorridos'],
  ['Gemelo digital de rines', '1', '0', 'una falla ya no se calcula dos veces', '0 diferencias en 300 recorridos'],
  ['Pronóstico de demanda', '3', '4', '2 funciones recursivas menos; revisión de 91 a 70 s', '0 diferencias en 300 recorridos y 306 de 306 contra la referencia'],
], [1900, 1300, 1400, 2400, 2360], { primeraCol: true }));
c.push(...caja('clave', [
  'Las dos formas hicieron lo que debían donde había series: en el pronóstico, el suavizamiento y Holt dejaron de ser funciones recursivas, y la demanda se empareja con el pronóstico sin recorridos dobles. La herramienta sigue dando exactamente lo mismo que la referencia en Python.',
  'En los tableros casi no había dónde: el de liberación no cambió, y los otros dos las usaron una vez cada uno. Es el resultado esperado: son formas para un tipo de programa, no para todos, y los agentes no las forzaron.',
], 'Lo esencial'));

c.push(h1('1. Lo que cambió en la 9.17'));
c.push(...codigo(`# dos listas a la par: el primero con el primero, y así
errores = [abs(r - f) / r para r, f en reales, pronosticos si r > 0]

# un estado que pasa de un elemento al siguiente
pronostico = [f = d1, a * d + (1 - a) * f para d en demanda]`, 'Las dos formas nuevas'));
c.push(p('El recorrido a la par reutiliza la forma del recorrido con posición: con una lista, el segundo nombre es la posición; con dos, es el elemento de la segunda. Avanza hasta la lista más corta. El recorrido que acumula empieza en un estado inicial y da la lista de todos los estados, el inicial incluido. El estado puede ser un registro, para llevar nivel y tendencia juntos. Ninguna de las dos usa índices: no hay forma de pedir un elemento que no existe.'));
c.push(p('Las dos se escriben entre corchetes, como los demás recorridos, y no traen palabras nuevas, así que el alemán no cambió. Antes eran errores de sintaxis: ningún programa cambió de significado. Los 271 programas válidos dan el mismo árbol.'));

c.push(h1('2. Lo que mostró'));
c.push(h2('Donde había series'));
c.push(p('El agente del pronóstico usó el recorrido que acumula cuatro veces, dos en la herramienta (el suavizamiento simple y Holt) y dos en las funciones de apoyo de las propiedades, que esta vez sí podía tocar. Usó las dos listas a la par tres veces: para unir los puntos de la gráfica en segmentos, para medir el error y para comparar dos series en las pruebas. Quitó `ses_desde` y `holt_desde`, las dos funciones recursivas.'));
c.push(p('Las funciones de apoyo de las propiedades cambiaron por primera vez. Para que eso no debilitara las reglas, el agente escribió once propiedades de comparación que confirman que las funciones nuevas dan exactamente lo mismo que las viejas, y yo volví a comparar las 306 combinaciones contra la referencia. La revisión de las 45 propiedades bajó de 91 a 70 segundos: el recorrido que acumula no rearma la serie en cada mes.'));
c.push(h2('Lo que no resolvió'));
c.push(p('En Holt, la tendencia de un mes usa el nivel nuevo de ese mismo mes. Como el paso de un recorrido que acumula es una sola expresión, no puede nombrar ese nivel, y el agente tuvo que sacarlo a una función, `paso_holt`. Por eso la herramienta perdió dos funciones recursivas y ganó una nueva, sin recursión: de 60 funciones a 59.'));
c.push(h2('Un error del verificador'));
c.push(p('El agente encontró que, con una lista al azar que traía un mes en 0, el MAPE dividía entre cero. En JavaScript eso da NaN y la propiedad falla, como debe. Pero al repetir el caso en el intérprete para mostrar el contraejemplo, el verificador se caía con un error de Python. Ahora, con números flotantes, dividir entre cero da infinito o NaN en el intérprete igual que en el navegador, y el verificador muestra el contraejemplo. La guía lo explica.'));
c.push(...caja('nota', ['Es la tercera vez que una diferencia entre el intérprete y JavaScript sale de una herramienta nueva: el redondeo de la mitad en el gemelo, la variable repetida en el ensayo 16 y ahora la división entre cero. Cada herramienta distinta lleva al lenguaje a un rincón que las anteriores no visitaban.'], 'Lo que enseña'));

c.push(h1('3. Lo que piden ahora'));
c.push(...tabla(['Lo que falta', 'Quién', 'Ejemplo'], [
  ['Nombrar valores intermedios en el paso de un acumulado', 'q4', '`paso_holt` existe solo para nombrar el nivel nuevo'],
  ['Recorrer pares consecutivos', 'q4 y q3', 'los segmentos de la gráfica y las flechas entre máquinas'],
  ['Posición junto con dos listas a la par', 'q2 y q3', 'dibujar dos series con su renglón'],
  ['El último estado de un acumulado', 'q1', 'hoy se toma con `ultimos(..., 1)` y un `segun`'],
], [3600, 1300, 4460], { primeraCol: true }));
c.push(p('Ninguno tiene la fuerza de los pedidos anteriores. Lo más útil ya no parece una forma más, sino otra herramienta distinta: cada una nueva encontró defectos del intérprete que las otras no tocaban.'));

c.push(h1('4. Límites'));
c.push(...lista([
  '**Una sola herramienta con series.** El valor de las dos formas se midió sobre un programa.',
  '**El tiempo de revisión, en una corrida.** 91 y 70 segundos son una medición de cada versión, no un promedio.',
]));
c.push(h2('Conclusión'));
c.push(p('La 9.17 dio a Xyn lo que le faltaba para series de tiempo sin abrir la puerta a los índices: el pronóstico dejó sus funciones recursivas, empareja sus series sin recorridos dobles y se revisa más rápido, con 0 diferencias en 1,200 recorridos y 306 de 306 combinaciones iguales a la referencia. Además dejó corregida la división entre cero del intérprete. Las cuatro páginas y el repositorio ya tienen la edición nueva.'));
};
