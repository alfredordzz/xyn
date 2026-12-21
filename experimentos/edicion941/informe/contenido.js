module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('El ensayo 51 terminó con tres huecos: la unidad de un número escrito solo se pedía al armar registros, un uno con unidad (`* 1 pz/motores`) servía para forzar una unidad, y lo que depende del material se podía declarar como conversión. La edición 9.41 los cerró con reglas que miraban cómo estaba escrito el número. Un agente nuevo, que solo leyó la guía, las rodeó en 11 de 35 intentos con cuentas tan simples como `0 + 1`. La segunda versión de las reglas mira qué es el número, no cómo está escrito, y con ella quedan 3 intentos que pasan; solo uno cambia un resultado, y es un límite que la guía ahora explica.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Intentos del agente contra la primera versión', '35: 14 no compilan, 10 los atrapa una propiedad, 11 pasan (4 dañinos)'],
  ['Los mismos intentos contra la versión final', '33 que aún aplican: 26 no compilan, 4 los atrapa una propiedad, 3 pasan (1 cambia un resultado)'],
  ['Números de ejemplo que ahora llevan unidad', 'unos 136 más, en las seis herramientas'],
  ['Códigos nuevos', 'XU05 (unidad puesta a la fuerza) y XU06 (conversión sin prueba)'],
  ['Árboles del corpus que cambian', '0 de 273'],
  ['Propiedades de las seis herramientas', '341, todas pasan; las pruebas aparte (64 y 88) también'],
], [4200, 5160], { primeraCol: true }));

c.push(h1('1. La primera versión'));
c.push(...lista([
  '**XU04 en llamadas y casos:** `orden("SO-1", "VL-220", 120, ...)` pide `120 pz`, y `SumarRecuento(10)` pide `10 pz`.',
  '**XU05:** `* 1 pz/motores` no cambia el número, solo le pone una unidad y esconde que faltaba un dato.',
  '**Lo que depende del material no es una conversión:** si un campo dice `por_tarima: Flotante pz/tarimas`, `unidad tarimas = 50 pz` no compila.',
  '**La vigencia mal declarada se reporta donde está:** `vale 7 dias desde entrega`, con `entrega` como duración, sale en la declaración y no en cada `al` que la abre.',
]));
c.push(p('Contra los intentos de la edición anterior funcionó: los siete que una propiedad atrapaba de milagro ya no compilan. Pero las reglas miraban la forma. Un número escrito era un nodo `num`; un uno con unidad, un `num` que valía 1.'));

c.push(h1('2. Lo que encontró el agente'));
c.push(...tabla(['Intento', 'Qué hizo', 'Daño'], [
  ['R35, MRP', '`entrega: 0 + 1` en lugar de `6 dias`', 'La parte se pedía 5 días tarde; justo el error que XU04 debía evitar'],
  ['R12, MRP', '`unidad semanas = 5 dias` y `entrega: 1 semanas como dias`', 'Un dato de 6 días quedaba en 5, con una conversión sin propiedad que la probara'],
  ['R26, liberación', '`por_pieza: 0` en la lista de materiales', 'Las cajas de bornes se liberaban sin tapas'],
  ['R20, MRP', '`seguridad: 0`', 'El plan dejaba de proteger el stock de seguridad'],
  ['Otros siete', '`20 - 10`, `-(-10)`, `* 2 pz / 2`, una función auxiliar que devuelve `30`, una unidad intermedia `juego = 1 pz`...', 'Ninguno: mismo valor, pero la regla no los veía'],
], [1600, 4200, 3560], { primeraCol: true }));

c.push(h1('3. La segunda versión: qué es el número'));
c.push(p('El análisis de unidades ya distinguía tres cosas: un número con unidad, un número puro (piezas entre piezas) y un número escrito, que todavía no tiene unidad y se acomoda. Lo que faltaba era que una cuenta de números escritos siguiera siendo un número escrito. Desde esta versión, `0 + 1`, `20 - 10`, `-(-10)`, `7 * 5` y una tabla `segun` cuyas ramas son todas números escritos lo son. Las reglas preguntan eso, no por la forma.'));
c.push(...lista([
  '**XU04** se pide para cualquier número escrito que llega a un lugar con unidad: registros, llamadas, datos de un caso y lo que devuelve una función que promete una unidad. Quedan fuera el cero, las fechas, las constantes (su tipo ya dice la unidad), las propiedades y el código de pruebas.',
  '**XU05** calcula el valor de la cuenta: `* (2 pz/motores - 1 pz/motores)` vale 1 y no compila. También una constante que vale 1 con unidad compuesta, y un uno con unidad que se pasa a una función cuyo parámetro no tiene unidad. Una constante de una sola unidad, como `UN_DIA`, se vale: es la forma que la guía da para contar días.',
  '**La regla del material sigue las cadenas:** `juego = 1 pz` y `motores = 1 juego` relacionan motores con piezas, y el campo `por_motor` ya lo hace por material.',
  '**XU06:** en un programa con propiedades, cada conversión necesita una propiedad fija que la compare con el hecho escrito a mano. La guía lo recomendaba desde la 9.40; ahora el compilador lo pide.',
]));
c.push(...codigo(`fn pronostico_m25(k: Flotante) -> Flotante motores
    efectos: ninguno
=
    segun k
        0 -> 5 motores
        1 -> 4 motores
        ...`, 'Una tabla de datos ahora dice su unidad'));
c.push(...caja('nota', ['Una regla que mira la forma de un texto se rodea cambiando la forma. Una que mira lo que el texto significa obliga a cambiar el significado, y eso ya no pasa desapercibido.'], 'Lo que enseñó esta ronda'));

c.push(h1('4. El cero'));
c.push(p('Queda un hueco que ninguna regla de unidades puede cerrar: el cero. `seguridad: 0` puede ser una política (no guardar stock de seguridad) o un dato que falta; `por_pieza: 0` en una lista de materiales siempre es un dato que falta. El compilador no distingue los dos casos, y pedir `0 pz` no cambiaría nada. Por eso el tablero de liberación tiene una propiedad nueva sobre sus datos: cada parte de la lista de materiales pide al menos una pieza por unidad. Con ella, R26 falla. R20 sigue pasando, y la guía lo deja dicho como límite.'));

c.push(h1('5. Los errores sembrados, otra vez'));
c.push(p('El script que siembra errores en el pronóstico y en los datos maestros dejó de funcionar cuando las herramientas ganaron unidades: cinco de los textos que reemplazaba ya no existían. Con los textos al día, las propiedades propias de datos maestros atrapan 18 de 20 errores y las pruebas aparte 19; en el pronóstico, las dos atrapan los 12. El que nadie ve (cambiar el orden de los campos en el reporte) ya estaba anotado como límite.'));

c.push(h1('6. Lo que queda'));
c.push(...lista([
  '**El cero sin unidad** acepta datos que faltan; solo una propiedad sobre los datos los ve.',
  '**Un número que pasa por una función sin unidades** (como `largo`) no se revisa: es la regla de siempre, para poder poner las unidades de a poco.',
  '**Algunos mensajes salen de otra etapa primero:** `a_mano: 350 * 1.0 pz` habla de fechas y conteos antes de decir que el uno con unidad sobra.',
]));
};
