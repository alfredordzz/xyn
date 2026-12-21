module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Los textos eran lo único que faltaba en la mayoría de las funciones de las herramientas. Esta cuarta edición de la fase 7 los agrega, junto con tres cosas chicas que viven a su lado: el dato que falta, la vigencia y `Resultado`. También agrega los recorridos ordenados. Con eso, todas las funciones se traducen: las 781 de las ocho herramientas y las 9,892 del corpus con `Flotante`.'));
c.push(...tabla(['Medida', '9.54', '9.55'], [
  ['Funciones traducidas en los 97 programas con Flotante', '680 de 9,892', '9,892 de 9,892'],
  ['Funciones traducidas en las ocho herramientas', '82 de 781', '781 de 781'],
  ['Llamadas comparadas, todas iguales', '17,471', '290,177'],
  ['Números escritos por `texto`, iguales a `String` de Node', '', '103,377 de 103,377'],
  ['Errores puestos a propósito que la comparación encontró', '5 de 5', '7 de 7'],
  ['Llamadas de W03 que el intérprete de la 9.54 hacía distinto', '', '49 de 870'],
], [4800, 2280, 2280], { primeraCol: true }));
c.push(p('Que cada función dé lo mismo no es todavía que la herramienta corra. Falta conectar el módulo con la página: los clics, el estado y el dibujo.'));

c.push(h1('1. Un texto en la memoria'));
c.push(p('Un texto es un bloque con su largo y después 2 bytes por unidad UTF-16, que es como JavaScript guarda los suyos. Los textos escritos en el programa van en un segmento de datos, una sola vez cada uno.'));
c.push(...tabla(['Valor', 'En memoria'], [
  ['Un texto', 'su largo y sus unidades de 2 bytes'],
  ['`ok(v)` y `error(e)`', 'dos espacios: 1 o 0, y el valor'],
  ['`Falta` en un campo Flotante', 'un NaN con una marca propia en sus bits, que ninguna cuenta produce'],
  ['`Falta` en los demás campos', '-1, que no es dirección de nada'],
], [3600, 5760], { primeraCol: true }));
c.push(...lista([
  '**El signo «?»** sale de la función con el mismo error que recibió, y ese error no pasa por `asegura`, igual que en el intérprete.',
  '**La vigencia no pide nada nuevo:** `segun x.dato al m.hoy` llega ya convertido en un `si` sobre los días.',
  '**El recorrido ordenado** guarda cada elemento con sus claves y los ordena por inserción. Con claves iguales se queda el orden de la lista. Un NaN en una clave no tiene orden definido, y la comparación no lo prueba.',
]));

c.push(h1('2. Escribir un número'));
c.push(p('La parte delicada era `texto(x)`. JavaScript escribe los dígitos más cortos que, al leerse, vuelven a dar el mismo número: 0.1 y no 0.1000000000000000055. El módulo podría pedirle ese texto a la página, pero entonces dependería de quien lo llama. En vez de eso lo calcula adentro, con el método de Burger y Dybvig: enteros de hasta 1,280 bits, sin ningún redondeo en el camino.'));
c.push(p('Se probó contra `String` de Node con 103,377 números: bits al azar, decimales comunes, todas las potencias de 2 y de 10 que caben, el más chico, el más grande, NaN e infinitos. No hubo diferencias.'));
c.push(p('`mayusculas` usa una tabla de las letras que cambian. Contra Node difieren 8 letras de 63,488. Son letras que Unicode agregó hace poco y que Python 3.13, de donde sale la tabla, todavía no conoce. Tampoco cambia las letras fuera del plano básico de Unicode.'));

c.push(h1('3. El intérprete, por cuarta vez'));
c.push(...tabla(['Llamada', 'JavaScript y WebAssembly', 'El intérprete de la 9.54'], [
  ['`texto(0.000001)`', '0.000001', '1e-06'],
  ['`texto(0.0000001)`', '1e-7', '1e-07'],
  ['`texto(NaN)`; `texto(infinito)`', 'NaN; Infinity', 'nan; inf'],
  ['`raiz(-4)`', 'NaN', 'un número complejo'],
  ['`raiz` de un número cualquiera', 'bien redondeada', 'el último dígito distinto en 172 de 200,000'],
  ['Orden entre un emoji y ciertos signos', 'por unidades UTF-16', 'por letra completa'],
], [3400, 2800, 3160], { primeraCol: true }));
c.push(p('Todas se corrigieron para `Flotante`. La de `raiz` no la encontró la comparación, porque ninguna función del corpus llega a sacar la raíz de un negativo con los argumentos que le tocaron. Apareció al preguntar por ese borde a mano. W03 ya la prueba.'));

c.push(h1('4. Probar la prueba'));
c.push(...tabla(['Error puesto en el traductor', 'Diferencias en W03'], [
  ['`asegura` revisa también los errores', '0 al principio; 13 con una función nueva'],
  ['`texto` pasa a exponente antes de tiempo', '11'],
  ['El orden no es estable', '10'],
  ['`palabras` deja las vacías', '8'],
  ['`?` no sale de la función', '8'],
  ['`mayusculas` olvida la segunda letra (ß es SS)', '6'],
  ['`Falta` se compara como un NaN cualquiera', '3'],
], [5800, 3560], { primeraCol: true }));
c.push(p('El banco de pruebas también cambió en dos cosas:'));
c.push(...lista([
  '**Recursión honda.** Dieciocho llamadas salieron distintas porque Python se quedaba sin pila a los mil niveles y WebAssembly no. No era el lenguaje, era el banco: ahora corre con una pila grande, y no quedó ninguna sin comparar.',
  '**Un error del intérprete ya no cuenta como «se detuvo».** Antes cualquier excepción de Python valía como un contrato roto. Un error de programación en el intérprete podía pasar por acuerdo si el módulo también se detenía. Ahora siempre es una diferencia.',
]));
c.push(...caja('nota', ['El ensayo 66 decía que ninguna función usaba los recorridos ordenados. Era falso: dos funciones los usan, y otras 24 dependen de ellas. El conteo recorría una lista donde esperaba una tupla y siempre daba cero. Un cero que nadie probó no es un dato. El ensayo 66 ya está corregido.'], 'Una corrección'));

c.push(h1('5. Lo que falta'));
c.push(p('En las ocho herramientas ya se traducen las tres funciones que la página llama: la que da el estado inicial, `actualizar` y `dibujar`. La fase 7 termina cuando una herramienta completa corre en WebAssembly sin diferencias con la de JavaScript. Para eso falta:'));
c.push(...lista([
  '**El anfitrión:** cargar el módulo en la página, llevarle los eventos y pintar las figuras que devuelve.',
  '**La memoria entre clics.** Hoy se vuelve a cero en cada llamada. Con un estado que vive de un clic al siguiente hay que conservarlo y soltar lo demás.',
  '**La comparación clic por clic:** la misma sesión en las dos versiones, con el mismo dibujo después de cada evento.',
]));
c.push(...caja('clave', ['Ya no falta lenguaje por traducir en las herramientas. La edición siguiente conecta el módulo con la página, y es la que puede cerrar la fase 7.'], 'Dónde va'));
};
