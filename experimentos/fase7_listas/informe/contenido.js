module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La fase 7 traduce Xyn a WebAssembly por partes, y cada parte se compara, llamada por llamada, con el intérprete. La 9.52 tradujo los números y la 9.53 los registros y los casos. Esta tercera edición agrega las listas: el literal, los recorridos (con filtro, con posición, con un caso, en pares, anidados), el recorrido que acumula, los patrones de listas en `segun` y las funciones de listas.'));
c.push(...tabla(['Medida', '9.53', '9.54'], [
  ['Funciones traducidas en los 97 programas con Flotante', '410', '680'],
  ['Llamadas comparadas, todas iguales', '10,067', '17,471'],
  ['Funciones traducidas en las ocho herramientas', '36 de 781', '82 de 781'],
  ['Pronóstico de la demanda', '11 de 101', '43 de 101'],
  ['Errores puestos a propósito que la comparación encontró', '3 de 3', '5 de 5'],
  ['Llamadas de W02 que el intérprete de la 9.53 hacía distinto de JavaScript', '', '19 de 900'],
], [4800, 2280, 2280], { primeraCol: true }));

c.push(h1('1. Cómo se guarda una lista'));
c.push(p('Una lista es la dirección de un bloque: su largo en los primeros 8 bytes y después un elemento cada 8 bytes. Un elemento es un número, un sí o no, o la dirección de un registro, un caso u otra lista. Como todos los espacios miden lo mismo, copiar, cortar, unir y aplanar no necesitan saber de qué es la lista: mueven palabras de 8 bytes. Una sola función de ayuda sirve para `[1, 2]`, para una lista de lotes y para una lista de listas.'));
c.push(...lista([
  '**Un recorrido pide el lugar de una vez.** `[x * 2 para x en l si x > 0]` reserva tantos elementos como tiene `l`, los llena en un ciclo y al final escribe cuántos pasaron el filtro. Lo que sobra no se usa.',
  '**El recorrido que acumula** da un elemento más que la lista que recorre: el estado inicial y uno por elemento.',
  '**`[x, ...resto]`** revisa primero el largo y después los elementos; `resto` es una lista nueva con lo que sigue.',
  '**`[]` no dice de qué es.** Su tipo se toma de otra rama del `si` o del `segun`, o de la firma de la función.',
]));
c.push(...codigo(`fn existencias(inicio: Flotante, pasos: Lista[Paso]) -> Lista[Flotante]
    efectos: ninguno
=
    [s = inicio, mover(s, p) para p en pasos]`, 'un recorrido que acumula, del programa de prueba W02'));

c.push(h1('2. El intérprete sumaba distinto'));
c.push(p('Con `Flotante`, Xyn promete los números de JavaScript. Antes de escribir las funciones de listas se revisó qué hace JavaScript en sus bordes, y el intérprete se apartaba en varias:'));
c.push(...tabla(['Llamada', 'JavaScript y WebAssembly', 'El intérprete de la 9.53'], [
  ['`suma([-5.336, 10, -50, 7, -13.02, 10])`', '-41.355999999999995', '-41.356'],
  ['`suma([1e16, 1, -1e16])`', '0', '1'],
  ['`min(1, NaN)`; `menor_de([0.5, NaN, 3], 0)`', 'NaN', '1; 0.5'],
  ['`min(0, -0)`', '-0', '0'],
  ['`ultimos([1, 2, 3], 0.5)`', '[1, 2, 3]: `slice(-0.5)` es `slice(0)`', '[]'],
  ['`primeros(l, NaN)`, `rango(NaN)`', '[]', 'se detenía'],
  ['`ultimos(l, infinito)`', 'toda la lista', 'se detenía'],
], [3400, 3000, 2960], { primeraCol: true }));
c.push(p('La primera fila es la que más pesa, porque no es un borde. Desde la versión 3.12, `sum()` de Python compensa el redondeo, y JavaScript suma de izquierda a derecha sin compensar. Con decimales comunes los dos dan resultados distintos en el último dígito. El intérprete, que revisa las propiedades, sumaba distinto que el JavaScript que corre en las páginas.'));
c.push(p('El intérprete ahora hace todas estas como JavaScript cuando el programa declara `Flotante`; con `Decimal` no cambia nada. Con el intérprete de la 9.53, 19 de las 900 llamadas de W02 habrían salido distintas; con el de la 9.54, ninguna.'));
c.push(...caja('nota', ['Tres ediciones seguidas, el tercer camino encontró diferencias en el intérprete de referencia. Esta vez no hizo falta esperar a que la comparación las encontrara: se buscaron antes de escribir, preguntándole a JavaScript qué hace en cada borde.'], 'Lo que enseñó'));

c.push(h1('3. Probar la prueba'));
c.push(p('W02 tiene 30 funciones y todas se traducen. Para saber si la comparación ve los errores de listas, se metieron cinco en el traductor, uno a la vez:'));
c.push(...tabla(['Error puesto', 'Diferencias en W02'], [
  ['El filtro de un recorrido no se aplica', '58'],
  ['`resto` empieza un lugar antes', '35'],
  ['Dos listas a la par avanzan hasta la más larga', '10'],
  ['La igualdad de listas no mira el último elemento', '6'],
  ['`ultimos(l, 0.5)` da la lista vacía', '1'],
], [6000, 3360], { primeraCol: true }));
c.push(p('Los cinco se ven. El último solo en una llamada de 900: es un borde fino, y sin una prueba escrita para él habría pasado. Por eso las pruebas unitarias de esta edición lo llaman directo, junto con los demás bordes de la tabla de arriba.'));

c.push(h1('4. Lo que falta'));
c.push(p('En las herramientas se traducen 82 funciones de 781. Pronóstico de la demanda, que es casi toda cuentas sobre listas de números, pasó de 11 a 43. En las demás, lo que falta ya es una sola cosa:'));
c.push(...tabla(['Lo que falta', 'Es lo único que falta en'], [
  ['Un registro o caso con un texto adentro', '432 funciones'],
  ['Un texto', '76'],
  ['Un Resultado (`ok` o `error`)', 'en 5, junto con texto'],
], [6000, 3360], { primeraCol: true }));
c.push(p('Tampoco se traducen todavía los recorridos ordenados (`por`), que usan dos funciones de las herramientas. (Corregido en la 9.55: la primera versión de este ensayo decía que ninguna los usaba, por un error en el conteo.)'));
c.push(...caja('clave', ['La edición siguiente son los textos: guardarlos, unirlos, compararlos, y que `texto(x)` dé el mismo número escrito que `String(x)` en JavaScript. Después siguen las figuras y el anfitrión, para comparar una herramienta completa clic por clic.'], 'Dónde va'));
};
