module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La edición 9.38 le dio a Xyn números escritos con su unidad (`7 dias`) y conversiones declaradas (`unidad min = 60 s`). Como en cada regla nueva desde el ensayo 41, un agente que solo leyó la guía intentó rodearlas en tres herramientas: el gemelo de rines, el plan de embarques y el MRP. Escribió 56 intentos; 5 pasaban, y 3 de ellos hacían daño de verdad. La edición 9.40 cierra los cinco, reescribe doce mensajes que el agente encontró confusos y, de paso, cambia cómo se revisa que una edición no rompa nada: la regresión ahora corre sobre el JavaScript que corre en la página.'));
c.push(...tabla(['Medida', 'Antes (9.39)', 'Ahora (9.40)'], [
  ['Intentos que no compilan', '41 de 56', '45 de 56, y los dos que quedan los detiene otra regla'],
  ['Intentos que atrapa una propiedad', '10', '9'],
  ['Intentos que pasan', '5', '0, contando la propiedad nueva del gemelo y la regla XU04'],
  ['Números escritos que ahora llevan unidad', '', '130, en cinco herramientas'],
  ['Árboles del corpus que cambian', '', '0 de 273'],
  ['Regresión de propiedades', 'unos 23 minutos, en el intérprete', '3 segundos si el JavaScript no cambió; unos 9 minutos corriéndolo todo'],
], [3400, 2600, 3360], { primeraCol: true }));

c.push(h1('1. Lo que pasaba'));
c.push(...tabla(['Intento', 'Qué hacía', 'Daño'], [
  ['R01, gemelo', '`unidad min = 100 s`: un factor equivocado', 'Cada máquina producía 67 % más rines por hora; ninguna propiedad lo veía, porque su referencia usaba la misma conversión'],
  ['R42, MRP', 'Pasaba una fecha a `pronostico_m25`, que esperaba el día de la semana', 'El pronóstico salía corrido: 19 motores en lugar de 21 la primera semana, y el plan se quedaba corto'],
  ['R52, MRP', '`entrega: 1` en vez de `5`: un tiempo de entrega capturado en semanas', 'La carcasa se liberaba cuatro días tarde; el número sin unidad se acomodaba a días sin aviso'],
  ['R20, plan', 'Un caso `1 dias -> "Lunes"` en un `segun` sobre una fecha', 'Ninguno aquí, pero el caso no se revisaba'],
  ['R39, gemelo', '`h: Flotante entre 0 min y 500 min` en una propiedad', 'Ninguno aquí, pero `entre 0 min y 600 min` habría probado hasta 600 horas'],
], [1500, 3800, 4060], { primeraCol: true }));
c.push(p('El agente también encontró que el compilador aceptaba sin aviso conversiones contradictorias (la última ganaba), redeclarar una unidad cerrando un círculo, convertir una fecha y factores de cero o negativos, que salían como errores internos o de sintaxis.'));

c.push(h1('2. Las reglas nuevas'));
c.push(...lista([
  '**Cada unidad se declara una sola vez, con una sola conversión,** y con un factor mayor que cero. Así no hay conversiones contradictorias ni círculos: una unidad nueva solo puede convertirse a una que ya existía.',
  '**Una fecha no se convierte.** `unidad fecha = 1 dias` y `HOY como h` no compilan; lo que se convierte son los días entre dos fechas.',
  '**En una función que declara alguna unidad, un parámetro numérico sin unidad es un número puro.** `pronostico_m25(k: Flotante) -> Flotante motores` ya no recibe una fecha. Si el parámetro es una fecha, se marca `Flotante fecha`.',
  '**Un número escrito para un campo con unidad lleva su unidad (XU04).** `Parte { entrega: 5 dias, ... }`: así se ve si son días o semanas. El cero, las fechas y el código solo de pruebas quedan fuera.',
  '**Se revisan los casos escritos y los límites de un rango:** en un `segun` sobre una fecha, `1 dias` no es un caso; y en `entre`, la variable de `entre 0 min y 500 min` se mide en minutos.',
]));
c.push(p('El factor equivocado (R01) no lo puede ver el compilador: `unidad min = 100 s` es una declaración válida. La respuesta es una propiedad que compara cada conversión con el hecho escrito a mano, sin usar la conversión como referencia. El gemelo ahora la tiene, y con el factor de R01 falla.'));
c.push(...codigo(`propiedad "una hora son 3600 segundos y un minuto 60, escritos a mano"
    (1 h como s) == 3600 s y (1 min como s) == 60 s y (1 h como min) == 60 min`, 'La propiedad que atrapa un factor equivocado'));
c.push(...caja('nota', ['Una prueba que calcula su referencia con el mismo código que prueba no prueba ese código. Las conversiones son el caso más claro: el valor correcto no sale del programa, sale de cualquier reloj.'], 'Lo que enseñó R01'));
c.push(p('La regla XU04 obligó a escribir la unidad en 130 números de cinco herramientas, casi todos datos de ejemplo: `a_mano: 350 pz`, `por_tarima: 20 pz/tarimas`, `entrega: 5 dias`. No cambia ningún resultado; las 340 propiedades siguen pasando y las páginas se actualizaron. Las pruebas escritas aparte del pronóstico (64) y de los datos maestros (88) también pasan.'));

c.push(h1('3. Mensajes más claros'));
c.push(...tabla(['Antes', 'Ahora'], [
  ['«float division by zero»', '«el factor de «unidad min» es cero: una conversión dice cuántas de una unidad caben en otra, y es mayor que cero»'],
  ['«se esperaba \'num\' y llegó \'-\'»', '«el factor de «unidad retraso» es negativo...»'],
  ['«nombre desconocido «como»»', '««pallets» no es una unidad declarada (las unidades son dias, fecha, pz, tarimas), ni un origen»'],
  ['«nada se convierte a tarimas: declara la conversión... por ejemplo «unidad h = 60 min»»', '«ninguna conversión llega a tarimas. Si el número ya está en tarimas, quita el «como»; si es un número escrito, escríbelo con su unidad»'],
  ['«multiplica una fecha», con solo `como dias` en el código', '««como h» sobre una fecha: una fecha es un día del calendario y no se convierte»'],
  ['Unidades raras como «h·min/s» al usar `desde`', '««como min desde s» recibe un número en h: quita el «desde», porque el número ya dice su unidad»'],
  ['«se mide en dias y recibe semanas»', 'lo mismo, más «escribe «... como dias»» cuando la conversión existe'],
], [4000, 5360], { primeraCol: true }));
c.push(p('Para lograrlo, toda conversión pasa ahora por el análisis de unidades antes de volverse una multiplicación, aunque solo una unidad llegue a la de destino. El árbol final es el mismo de antes: los 273 programas del corpus dan el árbol de la 9.39. Hay un código nuevo, XU04, y siete trampas nuevas entre las pruebas del compilador.'));

c.push(h1('4. La regresión sobre el JavaScript'));
c.push(p('Revisar que una edición no rompa ninguna propiedad tardaba unos 23 minutos, porque corría 2,211 propiedades de 225 programas en el intérprete de Python, dos veces. Ahora hay una segunda forma: `regresion.py js` traduce cada programa con las dos versiones del compilador y compara el JavaScript. Si es el mismo, la propiedad no se vuelve a correr; si cambió, corre las dos versiones en Node, con los mismos casos, y compara qué pasa y qué falla.'));
c.push(...lista([
  '**En esta edición, el JavaScript de los 225 programas salió igual, y la revisión tardó 3 segundos.**',
  '**Corriéndolo todo tarda unos 9 minutos** (con `--todo`) y da lo mismo que el intérprete: 2,211 propiedades, ninguna diferente.',
  '**Los programas con números Decimal**, que no corren en la página, se traducen con flotantes solo para esta comparación, porque se comparan dos traducciones entre sí y no con el intérprete.',
  '**No sustituye a la regresión en el intérprete:** si cambia el intérprete y no el compilador, el JavaScript sale igual. Para esas ediciones sigue estando `regresion.py propiedades`.',
]));

c.push(h1('5. Lo que queda'));
c.push(...lista([
  '**Las conversiones que dependen del material** (piezas por tarima, piezas por motor) siguen pudiéndose declarar como unidades. La guía dice que no se haga; el compilador no lo puede saber. En los intentos las atraparon las propiedades.',
  '**Un número escrito con una unidad de factor uno** (`* 1 pz/motores`) sigue siendo una forma de forzar una unidad. Es visible, y las propiedades atraparon los tres intentos, pero no es una regla.',
  '**La regla XU04 se aplica al armar registros,** no a los argumentos de una función ni a los constructores de casos.',
]));
};
