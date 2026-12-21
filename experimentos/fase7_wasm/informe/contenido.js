module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Compilar a WebAssembly era la meta original del prototipo, y el JavaScript fue siempre su sustituto. La fase 7 empieza ese camino. El plan dice que puede necesitar varias ediciones, y esta es la primera: elige cómo generar WebAssembly y traduce lo que no necesita memoria. Eso es números `Flotante`, sí o no, funciones, `si`, nombres intermedios, `segun` sobre números, constantes, contratos y las funciones de números. Cada función traducida se compara, llamada por llamada, con el intérprete.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Programas con números Flotante', '97'],
  ['Funciones traducidas', '137'],
  ['Llamadas comparadas, con infinitos, NaN y -0', '3,994, todas iguales bit a bit'],
  ['Diferencias que encontró la comparación', '3, y las tres eran del intérprete'],
  ['Funciones de las ocho herramientas que ya se traducen', '17 de unas 780: casi todo usa registros, listas o textos'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. El camino'));
c.push(p('Había dos caminos: generar el formato de texto de WebAssembly (WAT) y ensamblarlo, o pasar por un lenguaje intermedio como C o Rust. Se eligió el primero. El texto se lee y se compara a mano, no pide un compilador de otro lenguaje, y lo ensambla wabt, una biblioteca fija en su versión 1.0.36 que corre en Node. El traductor, `prototipo/xyn_wasm.py`, recibe el mismo árbol que el de JavaScript, con las conversiones de unidades ya vueltas multiplicaciones.'));
c.push(...codigo(`(func $f_dia_semana_de (export "dia_semana_de") (param $p_k f64) (result f64)
  (f64.sub (local.get $p_k)
           (f64.mul (f64.floor (f64.div (local.get $p_k) (f64.const 0x1.4000000000000p+2)))
                    (f64.const 0x1.4000000000000p+2))))`, 'dia_semana_de del MRP, en WebAssembly'));
c.push(...lista([
  '**Los números van exactos:** cada constante se escribe en hexadecimal (`0x1.4000000000000p+2` es 5), para que no se pierda ningún bit al pasar por texto.',
  '**Los contratos detienen el módulo:** un `requiere` falso es `unreachable`, como el error que lanza el intérprete.',
  '**`y` y `o` van en corto,** como en el intérprete: `a y b` no evalúa `b` si `a` es falso.',
  '**Lo que no se traduce queda fuera con su motivo,** y en cadena: una función que llama a otra que no se traduce tampoco se traduce.',
]));

c.push(h1('2. El intérprete era el que se apartaba'));
c.push(p('Con `Flotante`, Xyn promete los números de JavaScript. La comparación encontró tres llamadas distintas, y en las tres el WebAssembly daba lo mismo que JavaScript y el intérprete no:'));
c.push(...tabla(['Llamada', 'JavaScript y WebAssembly', 'El intérprete'], [
  ['`dia_semana_de(-0)` (`k - piso(k / 5) * 5`)', '0', '-0, porque `piso(-0)` daba 0 en Python'],
  ['`p_es_multiplo(40.49, 0)`', 'falso: `redondear` de un infinito es infinito', 'se detenía: `piso` de un infinito no existe en Python'],
], [3300, 3000, 3060], { primeraCol: true }));
c.push(p('El intérprete ahora hace `piso`, `techo` y `redondear` como JavaScript: un infinito o un NaN pasan tal cual, y un cero conserva su signo (`Math.ceil(-0.5)` es -0, `Math.round(-0.4)` es -0). Ningún árbol, propiedad ni JavaScript de las herramientas cambió: son bordes que ninguna propiedad tocaba.'));
c.push(...caja('nota', ['Hasta ahora la regresión comparaba el JavaScript nuevo con el JavaScript viejo, y el intérprete con el intérprete viejo, pero nunca uno contra el otro en los bordes. Un tercer camino al mismo resultado fue lo que mostró que dos de ellos no coincidían.'], 'Lo que enseñó'));

c.push(h1('3. Lo que falta'));
c.push(p('El núcleo numérico es la parte fácil. De las ocho herramientas, solo 17 funciones se traducen hoy: casi todo lo demás recibe o devuelve un registro, una lista o un texto. La fase sigue en ediciones:'));
c.push(...lista([
  '**Registros y casos:** memoria lineal, con cada registro como un bloque de campos.',
  '**Listas y recorridos:** las listas, `suma`, los filtros y los recorridos con posición.',
  '**Textos:** concatenar, comparar y `texto` de un número, que debe dar lo mismo que JavaScript.',
  '**Figuras y anfitrión:** el dibujo y los eventos, para que una herramienta completa corra en WebAssembly y se compare con la de JavaScript, clic por clic.',
]));
c.push(...caja('clave', ['La fase 7 termina cuando una herramienta completa corre en WebAssembly sin diferencias con la de JavaScript. Esta edición deja el camino elegido, el método de comparación y el núcleo numérico.'], 'Dónde va'));
};
