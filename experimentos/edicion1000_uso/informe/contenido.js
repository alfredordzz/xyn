module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;

c.push(new (require('docx').Paragraph)({ pageBreakBefore: true, spacing: { after: 0, line: 20, lineRule: 'exact' }, children: [] }));
c.push(h1('Resumen'));
c.push(p('La teoría era esta: un lenguaje sacado de su uso, con solo las palabras que los problemas de un dominio piden, le ahorraría trabajo a la IA que lo escribe. Se probó con planeación industrial. La meta era gastar la mitad que en Python sin fallar más. **No se cumplió, y Xyn 10 se cierra.**'));
c.push(...tabla(['', 'Xyn 10', 'Python'], [
  ['Último intento: casos correctos, de 48', '48 y 48', '48 y 48'],
  ['Último intento: tokens por agente, sin el arranque', '27,299', '23,398'],
  ['Último intento: Xyn contra Python', '117 %', ''],
  ['Primer ensayo: Xyn contra Python', '196 %', ''],
  ['Lo que pedía la regla para seguir', '65 % o menos', ''],
  ['Tamaño del programa, en bytes', '3,768', '5,904'],
], [5000, 2180, 2180], { primeraCol: true }));
c.push(p('Los programas salieron 36 % más cortos y siempre correctos. Eso no los hizo más baratos de escribir.'));

c.push(h1('1. De dónde venía la pregunta'));
c.push(p('En el ensayo 75, tres agentes escribieron una herramienta en Xyn y tres en Python cuidado. Nadie falló un caso grave, y Xyn gastó 212 mil tokens por agente contra 140 mil. Ese Xyn tenía una guía de 78.6 KB y muchas reglas de seguridad.'));
c.push(p('Quedaba otra posibilidad. Tal vez el lenguaje era demasiado grande, y sus palabras venían de lo que a su autor le parecía bueno y no de lo que los problemas pedían. Xyn 10 empezó de cero con esa idea: no está pensado para que lo lea una persona, sino para que una IA resuelva con él problemas de un dominio.'));

c.push(h1('2. Cómo se dejó que el uso decidiera'));
c.push(...lista([
  '**Primero, los problemas.** Un agente que no diseñaba juntó 30 de planeación e inventarios, de 13 fuentes públicas. Veinte quedaron a la vista y 10 se cifraron para la comparación final.',
  '**Después, la regla para las palabras.** Una entraba si la pedían 3 problemas de 2 fuentes, y si quitaba 30 % de los renglones o evitaba un resultado falso que de verdad ocurrió.',
  '**Al final, el lenguaje.** Se hizo con 15 problemas. Los otros 5 se resolvieron sin agregar palabras.',
]));
c.push(p('Entraron solo dos ideas. `recorre` lleva una cuenta de un periodo al siguiente. `decide`, con `sujeto` y `maximiza` o `minimiza`, busca el mejor plan. No entraron lista de materiales, balanceo de línea ni eficiencia, que suenan a planeación pero aparecen en un problema cada una, o en ninguno.'));
c.push(...codigo(`recorre d in demanda con inv=inicial:
    pide = arriba(max(0, d - inv), lote)
    inv = inv + pide - d
da pide, cierre=inv`, 'Un inventario por periodos, completo'));
c.push(p('Las dos ideas ya existían: Python tiene ciclos, y tiene bibliotecas que optimizan. Debajo de los nombres del dominio había muy pocas formas de calcular, y no eran propias de la planeación.'));

c.push(h1('3. Dos mediciones'));
c.push(p('En las dos se dio a agentes nuevos la misma especificación, sin los casos con que se les iba a calificar. Los tokens se cuentan sin los 56 mil, más o menos, que cuesta arrancar cualquier agente.'));
c.push(p('**El primer ensayo, 196 %.** Hubo un agente por lado. El de Xyn acertó todo, pero resolvió cada problema otra vez en Python para comprobarlo. Tenía motivos: el motor llegó a dar 293.749999 en lugar de 293.75.'));
c.push(p('**El último intento, 117 %.** Se corrigió el motor y se le enseñó a comprobar. El programa trae un ejemplo y las reglas que su resultado debe cumplir; el motor las prueba con cientos de entradas y revisa el optimizador contra todas las combinaciones cuando son pocas. La regla se guardó antes de hacer el cambio: 65 % o menos, o se cierra.'));
c.push(...tabla(['Tokens sin el arranque', 'Agente 1', 'Agente 2', 'Promedio'], [
  ['Xyn 10', '28,765', '25,833', '27,299'],
  ['Python', '26,175', '20,621', '23,398'],
], [3360, 2000, 2000, 2000], { primeraCol: true }));
c.push(p('Los agentes de un mismo lado varían tanto que uno de Xyn gastó un poco menos que uno de Python. Por eso no se puede afirmar que Xyn cueste más. Sí se puede afirmar que no llega: aun con la pareja más favorable para Xyn, la cuenta es 99 %.'));

c.push(h1('4. Por qué más corto no fue más barato'));
c.push(...lista([
  '**Comprobar ocupa tanto como resolver.** En Xyn, las reglas de prueba midieron casi lo mismo que el programa: 3,599 bytes contra 3,768. Una regla útil calcula el resultado por otro camino, y eso no se acorta con palabras del dominio.',
  '**La confianza no se declara.** La guía decía que no hacía falta volver a resolver lo que el motor ya verifica. Aun así, los dos agentes repitieron en Python parte del trabajo: uno, cuatro de los cinco problemas; el otro, uno.',
  '**La regla que mantuvo chico al lenguaje también le quitó algo útil.** La demanda al azar de Poisson quedó fuera porque solo la pedían 2 problemas. En el último intento salió uno de ellos, y los dos agentes tuvieron que escribirla a mano. En Python es una línea de SciPy.',
  '**Había poco que recortar.** Las 20 referencias en Python miden unos 31 renglones cada una. Entender la especificación cuesta lo mismo en los dos lenguajes.',
]));
c.push(p('Leer la guía no parece ser la causa. La de Xyn pesa 3.4 KB, y la hoja de una biblioteca que recibieron los agentes de Python, 8.6 KB. Tampoco se guardó en qué se fue cada token, así que cuánto pesa cada razón es una interpretación, no una medida.'));

c.push(h1('5. Lo que se hizo mal'));
c.push(...lista([
  '**La primera meta era imposible.** El criterio comparaba tokens totales. Como arrancar cuesta más de la mitad del total, Xyn no podía llegar a 50 % ni gastando cero. Se cambió la medida después del primer ensayo y antes del último intento. Con la medida vieja Xyn no podía ganar; con la nueva sí, y tampoco ganó.',
  '**El ensayo barato llegó tarde.** Un agente por lado y unos minutos bastaron para ver el problema. Se pudo hacer con dos programas a mano antes de construir el motor completo.',
  '**No se midió dónde se gasta.** Se supuso que escribir era lo caro. Había que comprobarlo antes de diseñar un lenguaje que solo acorta lo escrito.',
]));

c.push(h1('6. Qué contesta y qué no'));
c.push(p('Contesta la pregunta que se puso. En problemas cortos de planeación, y con los mismos problemas que sirvieron para diseñarlo, Xyn 10 acierta igual que Python y no ahorra. Esa ventaja de origen hace más claro el resultado.'));
c.push(p('No contesta otras cosas:'));
c.push(...lista([
  'Si un lenguaje así ahorra en programas largos, donde las mismas palabras se repiten cientos de veces.',
  'Qué pasaría con un modelo entrenado en Xyn. El que se usó aprendió Python de muchísimos ejemplos y Xyn de una página.',
  'Qué pasa en otros dominios, como finanzas, o con otros modelos. Aquí el mismo modelo diseñó, programó y calificó.',
]));
c.push(p('Son cuatro agentes y cinco problemas en el último intento. Es una señal suficiente para dejar de invertir, no una ley.'));

c.push(h1('7. Lo que queda'));
c.push(p('Queda el método. Sirve igual para probar una herramienta, un proveedor o un proceso de planta: escribir antes qué resultado haría abandonar la idea, medir el costo completo y no solo la parte que mejora, y guardar una prueba que nadie haya visto. Los 10 problemas ocultos siguen cifrados y pueden servir para otra pregunta.'));
c.push(p('Queda también una respuesta para la teoría. Definir el lenguaje por su uso funcionó para decidir qué no poner: de todo un dominio quedaron dos ideas y una guía de una página. Lo que no funcionó fue suponer que un lenguaje más chico haría más barato el trabajo.'));
c.push(...caja('concluye', ['Para la IA que se probó, escribir el programa no era lo único que costaba. Un lenguaje que solo acorta el programa deja casi intacto lo demás: entender el problema y convencerse de que la respuesta es cierta.'], 'Lo que se aprende'));
};
