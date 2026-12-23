// Cambios de la versión 21: ediciones 9.59 a 9.62, la comparación con Python y Xyn 10.
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 21: datos de fuera, y la comparación que faltaba'));
c.push(p('La versión 21 cuenta dos cosas distintas. En la primera, el lenguaje siguió creciendo: cuatro ediciones, de la 9.59 a la 9.62, le enseñaron a leer archivos. En la segunda se le hizo la pregunta que este documento venía aplazando: si sirve más que Python. Se contestó con cinco mediciones, cada una con su regla escrita antes de empezar. Ninguna salió a favor de Xyn.'));
c.push(...tabla(['Dónde', 'Edición', 'Pregunta', 'Resultado'], [
  ['Ensayo 71', '9.59', 'Cómo entra una tabla pegada o un CSV', 'La palabra `entrada`; lo que tiene dos lecturas se rechaza con su motivo; pasaban 64 de 167 intentos'],
  ['Ensayo 72', '9.60', 'Cómo entra una fecha', 'Un calendario y conteos que vencen desde el día en que se contó; pasaron 30 de 156, 19 cerrados'],
  ['Ensayo 73', '9.61', 'Si lo que dice el proveedor es un conteo', 'No lo es: una llegada entra cuando alguien la cuenta; pasaron 52 de 150, 43 resueltos'],
  ['Ensayo 74', '9.62', 'Qué se cuenta de uno en uno', '`unidad pz entera`: no hay media pieza; pasaron 34 de 195, 2 siguen abiertos'],
  ['Ensayo 75', '9.62', 'Si una herramienta en Xyn deja pasar menos datos falsos que en Python', 'Empate: ninguna de seis falla un caso grave de 232; Xyn gasta cerca de 50 % más tokens'],
  ['Ensayo 76', 'Xyn 10', 'Si un lenguaje hecho solo de lo que se usa le ahorra trabajo a la IA', 'Los programas son 36 % más cortos y gastan 117 % de los tokens de Python; la regla pedía 65 %'],
  ['Repositorio, `programa_largo`', 'Xyn 10', 'Si ahorra cuando el programa es largo', 'Mide 81 % de lo que mide Python; la regla pedía 50 %'],
  ['Repositorio, `huecos`', 'Python', 'Si la IA dice «bien» cuando le falta un dato', 'Una vez de 48; no hay un error que el lenguaje venga a quitar'],
], [1750, 950, 3000, 3660], { primeraCol: true }));

c.push(h3('Leer sin adivinar'));
c.push(p('Hasta la 9.58, los datos de las herramientas vivían en el código. El lenguaje cuidaba la frontera con la planta y por esa frontera no pasaba nada. Una `entrada` dice de qué columna sale cada campo, en qué unidad viene y qué se acepta.'));
c.push(...codigo(`fecha 1 es "2026-12-21"

entrada leer_conteos: CargarConteos
    parte: "Parte", "Material", "Componente" unica
    a_mano: "A la mano", "Conteo" en pz entre 0 y 1000000 pz como medido
    contado: "Contado", "Fecha de conteo" en fecha`, 'De la herramienta de liberación a piso'));
c.push(p('El lector no escoge entre dos lecturas. «1,250» puede ser mil doscientos cincuenta o uno y cuarto; «12/11/2026» puede ser noviembre o diciembre. En los dos casos el renglón se queda fuera, con las dos lecturas a la vista, hasta que una persona diga cuál es.'));

c.push(h2('Lo que aprendimos al comparar'));
c.push(p('La versión 20 terminó en la lección 17. Estas seis siguen la cuenta. Las dos primeras son del lenguaje; las otras cuatro, de haberlo medido contra otro.'));

c.push(h3('18. Una firma sirve si obliga a hacer algo antes de firmar'));
c.push(p('La frase `como medido` convertía un dato reportado en uno contado, y la guía la enseñaba con un mal ejemplo: lo que llegó según el proveedor. Una sola frase bastaba para que nadie contara. Desde la 9.61 esa conversión no compila. La herramienta abre un conteo desde cero y esconde la cantidad que dijo el proveedor mientras la persona cuenta. El número reportado se conserva, pero solo para comparar.'));

c.push(h3('19. Lo que no se reconoce debe contestar «no sé»'));
c.push(p('La regla de las piezas enteras empezó dejando pasar lo que no entendía, y por ahí entraron fracciones en 16 de 128 programas. Un análisis que se topa con algo desconocido puede molestar o puede mentir. Si calla, el que lee entiende que todo está bien. Es la misma regla que el lenguaje pide para los datos, aplicada a su propio compilador.'));

c.push(h3('20. Cuando las reglas se escriben, la diferencia entre lenguajes desaparece'));
c.push(p('Tres agentes escribieron una herramienta de embarques en Xyn y tres en Python con prácticas estrictas. El tema favorecía a Xyn: pesos en dos unidades, tarifas que vencen, datos que faltan y archivos sucios. Las seis pasaron todos los casos graves. Las de Xyn usaron menos renglones y más tokens. El ensayo 4 ya lo había mostrado con errores sembrados, y entonces lo leímos como un detalle. Lo que protegió a las seis fue lo que compartían: una especificación que decía qué no se sabe, una propiedad por regla y pruebas escritas por alguien más.'));

c.push(h3('21. El uso decide qué quitar; no decide si vale la pena'));
c.push(p('Quedaba una objeción razonable: Xyn perdía por grande, porque su guía pesa 78 KB. Así nació Xyn 10, un lenguaje aparte que empezó de cero. Antes de inventar una palabra se juntaron 30 problemas públicos de planeación, y una palabra entraba solo si la pedían tres problemas de dos fuentes y ahorraba 30 % de los renglones o evitaba un error que ya hubiera ocurrido. Entraron dos ideas.'));
c.push(...codigo(`# recorre: lleva una cuenta de un periodo al siguiente
recorre d in demanda con inv=inicial:
    pide = arriba(max(0, d - inv), lote)
    inv = inv + pide - d
da pide, cierre=inv`, 'Xyn 10: un inventario por periodos'));
c.push(...codigo(`# decide: busca el mejor plan
decide x[j] de 0 a p.maximo for j, p in enumerate(productos)
sujeto sum(p.horas * x[j] for j, p in enumerate(productos)) <= horas
margen = maximiza sum(p.margen * x[j] for j, p in enumerate(productos))
da margen`, 'Xyn 10: cuánto producir con las horas que hay'));
c.push(p('Lista de materiales, balanceo de línea y eficiencia suenan a planeación, y ninguna juntó tres problemas. La segunda fuerza hizo bien su trabajo: el uso dejó una guía de una página. Pero las dos ideas que sobrevivieron, llevar una cuenta y optimizar, no eran del dominio. Python ya las tenía.'));

c.push(h3('22. Más corto no es más barato'));
c.push(p('Los programas en Xyn 10 salieron 36 % más cortos y sin errores. Aun así, los agentes gastaron más: 196 % de los tokens de Python en el primer ensayo y 117 % en el último, cuando el motor ya comprobaba el programa solo. Con cuatro agentes y tanta diferencia entre ellos no se puede afirmar que Xyn cueste más. Sí se puede afirmar que no ahorra lo que tenía que ahorrar.'));
c.push(p('El inglés ya había pasado por ahí. En 1930, Charles Ogden propuso el Basic English, con 850 palabras y muy pocos verbos. El vocabulario es fácil de aprender, y a cambio «comer» se dice *have a meal* y «querer», *have a desire*. Lo que se quita del diccionario regresa en la oración. En Xyn 10 regresó en la comprobación: las reglas de prueba ocuparon casi tanto como el programa, y no hay palabra del dominio que las acorte, porque una buena prueba calcula lo mismo por otro camino.'));

c.push(h3('23. Primero se mide si el error ocurre'));
c.push(p('La última idea era cambiar la meta: un lenguaje donde no se pueda decir «bien» si falta un dato. Esta vez no se construyó nada. Se dieron a cuatro agentes seis encargos de planta con 24 huecos escondidos, en Python. Dos agentes, sin ninguna advertencia, contestaron «bien» por error una vez de 48. A los otros dos se les agregó una línea: «si algo falta o no cuadra, no contestes bien». No fallaron ninguna, y agregaron por su cuenta el estado «no se sabe», que era lo que el lenguaje iba a obligar a escribir. Costó unos minutos. Buena parte de lo anterior se pudo empezar así.'));

c.push(...caja('nota', ['La versión 20 decía que una prueba protege solo si se sabe qué error habría visto. La 21 lo aplica al proyecto entero: una idea se está probando solo si se escribió antes qué resultado haría abandonarla. Son agentes de un solo modelo y programas pequeños, así que esto alcanza para dejar de buscar esa ventaja, no para decir que ningún lenguaje pueda tenerla.'], 'Lo que cambió de fondo'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 21 le hizo a Xyn la pregunta más incómoda, y la respuesta obliga a corregir este capítulo. En una herramienta completa empató con Python. En una versión reducida a lo que veinte problemas pedían, los programas salieron más cortos sin que a los agentes les costaran menos. Y el error que faltaba por impedir, dar por bueno lo que no se sabe, casi no ocurrió en Python. **La capa de en medio sí hace falta; que sea un lenguaje nuevo, no se pudo mostrar.** Lo que protegió a las herramientas fue tener las reglas escritas de una forma que una máquina revisa, y esa forma puede ser un contrato en Xyn o una propiedad en Python. Xyn queda como el lugar donde esas reglas se vieron con claridad: el dato que vence, el que falta, el que alguien contó y el que alguien dijo.'));
};

module.exports.limites = function (H) {
const { c, p } = H;
c.push(p('**La ventaja sobre Python no apareció.** Es el límite más serio, y lleva el número de cada medición en el Atlas V. Se buscó en los errores graves, en el costo, en el tamaño y en la seguridad ante datos que faltan. Las reglas se escribieron antes, los temas favorecían a Xyn, y aun así no pasó ninguna. Queda sin medir lo que una persona gana o pierde al leerlo, lo que haría un modelo menos capaz y lo que ocurre cuando una herramienta se mantiene durante años. Hasta que alguien lo mida, decir que Xyn sirve más que un lenguaje conocido con buenas prácticas sería una opinión.'));
};

module.exports.trabajo = function (H) {
const { c, p, lista } = H;
c.push(p('Las mediciones de la versión 21 dejan consejos más concretos, y ninguno pide aprender Xyn:'));
c.push(...lista([
  '**Escribir qué no se sabe.** Una especificación que dice qué hacer con el dato vacío, la unidad rara y el conteo viejo protege más que el lenguaje en que se programe. Con un agente, a veces basta una línea.',
  '**Una regla, una propiedad.** Cada regla del negocio se escribe también como algo que se pueda probar con miles de casos, y las pruebas las escribe alguien que no hizo la herramienta.',
  '**No adivinar al leer.** Lo que tiene dos lecturas se devuelve con su motivo. Esas reglas ya viven en Python, en una biblioteca del mismo repositorio, `datosfirmes`.',
  '**Decir antes qué haría cambiar de opinión.** Vale para un lenguaje, un proveedor o un sistema nuevo: se escribe el resultado que haría abandonar la idea, se empieza por la prueba más barata y se cuenta el costo completo, no solo la parte que mejora.',
]));
};

module.exports.conclusion = function (H) {
const { c, p } = H;
c.push(p('Este documento empezó buscando un lenguaje y termina con algo más modesto. Se construyó uno, se tradujo a tres lenguas y a tres caminos de ejecución, y al compararlo no ganó. La tesis lo resiste, porque nunca dependió de Xyn: lo común no era la lengua, era lo que se podía comprobar. Es también lo que decía el relato del principio. Nadie en Pentecostés tuvo que aprender una lengua nueva para entenderse.'));
};

module.exports.bitacora = function (H) {
const { c, h2, tabla } = H;
c.push(h2('Datos de fuera, y la comparación con Python'));
c.push(...tabla(['Versión', 'Ensayo', 'Edición', 'Pregunta y resultado'], [
  ['21', '71', '9.59', '`entrada`: una tabla pegada o un CSV; 27 motivos para rechazar y dos lectores iguales en 20,000 archivos sucios'],
  ['21', '72', '9.60', 'Fechas y conteos en un archivo; un hueco viejo en los datos que vencen, cerrado'],
  ['21', '73', '9.61', 'Lo que dice el proveedor no es un conteo (XO01); cada pedido entra una sola vez'],
  ['21', '74', '9.62', '`entera`: lo que no tiene mitad (XU07); pedidos que llegan en varias entregas'],
  ['21', '75', '9.62', 'Xyn contra Python: empate en 232 casos graves, 212 mil tokens por agente contra 140 mil'],
  ['21', '76', 'Xyn 10', 'Un lenguaje definido por su uso: 36 % más corto, 117 % de los tokens; se cierra'],
  ['21', 'sin ensayo', 'Xyn 10', 'Un plan completo de planta: 81 % del tamaño de Python; se descarta'],
  ['21', 'sin ensayo', 'Python', 'Seis encargos con huecos: 1 falla de 48 sin advertencia y 0 de 48 con una línea'],
], [1000, 1100, 1000, 6260], { primeraCol: true }));
};
