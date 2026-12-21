module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La edición 9.52 tradujo a WebAssembly lo que solo usa números. Esta segunda edición de la fase 7 agrega los registros y los casos: un valor deja de caber en un número y pasa a vivir en la memoria del módulo. Como en la edición anterior, cada función traducida se llama en el intérprete y en WebAssembly con argumentos al azar, y los resultados deben ser iguales bit a bit, ahora campo por campo.'));
c.push(...tabla(['Medida', '9.52', '9.53'], [
  ['Funciones traducidas en los 97 programas con Flotante', '137', '410'],
  ['Llamadas comparadas, todas iguales', '3,994', '10,067'],
  ['Funciones traducidas en las ocho herramientas', '17 de 781', '36 de 781'],
  ['Errores puestos a propósito que la comparación encontró', 'no se probó', '3 de 3'],
  ['Diferencias del intérprete con JavaScript que aparecieron', '2', '2 más'],
], [4800, 2280, 2280], { primeraCol: true }));

c.push(h1('1. Cómo se guarda un registro'));
c.push(p('Un registro o un caso es una dirección en la memoria lineal (un número de 32 bits) que apunta a un bloque. Cada campo ocupa 8 bytes, sea un número, un sí o no, u otra dirección. Un caso guarda primero cuál de sus formas es (su número en la declaración) y después sus datos.'));
c.push(...tabla(['Valor', 'En memoria'], [
  ['`Punto { x: 3, y: 4 }`', '`[3.0][4.0]`'],
  ['`Rect(p, 2, 5)`, tercera forma de `Forma`', '`[2][dirección de p][2.0][5.0]`'],
  ['`Nada`, primera forma', '`[0]`'],
], [4200, 5160], { primeraCol: true }));
c.push(...lista([
  '**La memoria solo avanza.** Un valor de Xyn no cambia después de creado, así que nada se libera ni se mueve dentro de una llamada. Pedir memoria es sumar a un contador; la memoria crece de 64 KB en 64 KB si hace falta.',
  '**`con` copia y cambia.** `c con { llena: no c.llena }` pide un bloque nuevo, copia los campos y escribe los que cambian; el original queda igual, como en el intérprete.',
  '**Las constantes se construyen al cargar.** `ORIGEN` y `UNIDAD` las calcula el intérprete y el módulo las arma en su función de inicio. Quien llama puede volver la memoria a como quedó después de ellas, y así cada llamada empieza igual.',
]));

c.push(h1('2. Igualdad y formas'));
c.push(p('`a == b` entre registros o casos hace lo mismo que `__igual` en el JavaScript generado. Si es el mismo valor (la misma dirección), es igual. Si no, se comparan campo por campo, y un NaN nunca es igual a otro. Cada registro o caso que se compara recibe su propia función de igualdad, que se llama a sí misma para los campos que son otros registros o casos.'));
c.push(p('`segun` y `es` casan formas anidadas, nombres, `_`, números o sí o no escritos, y alternativas (`Quieto | Escalar(0)`). La prueba va en corto: no se lee el dato de una forma antes de saber que el valor tiene esa forma. Si se leyera antes, un caso con menos datos haría leer memoria ajena, o salir de la memoria y detener el módulo.'));
c.push(...codigo(`segun p
    Quieto | Escalar(0) -> verdadero
    Mover(0, 0) -> verdadero
    Mover(_, _) -> falso
    Escalar(_) -> falso`, 'cero_o_nada, del programa de prueba W01'));

c.push(h1('3. Probar la prueba'));
c.push(p('La primera corrida dio 410 funciones y ninguna diferencia. Ese resultado solo vale si la comparación sabe encontrar un error, así que se metieron tres a propósito en el traductor, uno a la vez.'));
c.push(...tabla(['Error puesto', 'Corpus, antes', 'Corpus, después', 'W01'], [
  ['Leer el campo equivocado', '64', '70', '102'],
  ['La igualdad de registros y casos ignora los datos', '0', '2', '2'],
  ['Las formas anidadas no se revisan', 'no se probó', 'no se probó', '6'],
], [4000, 1800, 1800, 1760], { primeraCol: true }));
c.push(p('El primero se vio enseguida. El segundo no: con argumentos al azar dos registros casi nunca coinciden, y en el corpus `==` solo compara casos sin datos (`accion == OkCliente`). Hubo dos cambios.'));
c.push(...lista([
  '**El generador aprendió a repetir.** Cuando dos argumentos son del mismo registro o caso, a veces el segundo es el mismo valor, una copia, o una copia con un solo dato cambiado.',
  '**Un programa de prueba propio, W01.** Tiene 15 funciones que comparan registros y casos anidados, casan formas dentro de formas, usan `con`, constantes de registro y un contrato. Hace lo que el corpus no hace.',
]));
c.push(...caja('nota', ['Repetir argumentos encontró también un error del banco de pruebas: el mismo valor pasado dos veces llegaba al WebAssembly como dos copias, en dos direcciones distintas. Ahora viaja como la misma dirección.'], 'El banco de pruebas también falla'));

c.push(h1('4. El intérprete, otra vez'));
c.push(p('Como en la 9.52, las diferencias de verdad eran del intérprete. Con `Flotante`, Xyn promete lo que hace JavaScript, y se comprobó con el JavaScript generado:'));
c.push(...tabla(['Caso', 'JavaScript y WebAssembly', 'El intérprete'], [
  ['Una copia de un punto con NaN, comparada con el original', 'falso', 'verdadero: Python da por igual, dentro de un diccionario, un número que es el mismo objeto, aunque sea NaN'],
  ['`inverso(-0)` justo después de `inverso(0)`', 'menos infinito', 'infinito: la memoria de llamadas trataba 0 y -0 como el mismo argumento'],
], [3000, 2400, 3960], { primeraCol: true }));
c.push(p('Las dos se corrigieron: `==` en el intérprete hace ahora lo mismo que `__igual`, y la memoria de llamadas distingue el signo del cero. Ningún árbol, propiedad ni JavaScript de las herramientas cambió.'));
c.push(...caja('nota', ['Dos ediciones seguidas, el tercer camino encontró errores en el intérprete de referencia. Los dos caminos que ya existían se comparaban cada uno con su versión anterior, nunca entre sí en los bordes.'], 'Lo que enseñó'));

c.push(h1('5. Lo que falta'));
c.push(p('En las herramientas solo 36 funciones de 781 se traducen. Casi todas las demás tocan una lista o un texto, porque el mundo de cada herramienta es un registro con listas adentro:'));
c.push(...tabla(['Lo que falta', 'Aparece en', 'Es lo único que falta en'], [
  ['Un registro o caso con una lista o un texto adentro', '610 funciones', '238'],
  ['Una lista', '336', '49'],
  ['Un texto', '250', '63'],
], [4400, 2480, 2480], { primeraCol: true }));
c.push(...caja('clave', ['La edición siguiente agrega las listas y sus recorridos (`suma`, filtros, recorridos con posición, orden). Después siguen los textos, y al final las figuras y el anfitrión, para comparar una herramienta completa clic por clic.'], 'Dónde va'));
};
