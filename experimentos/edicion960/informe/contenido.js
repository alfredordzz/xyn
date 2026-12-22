module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('En la edición anterior un archivo podía traer números, pero no fechas. Por eso tampoco podía traer un conteo: un conteo sin su fecha no dice si todavía sirve. Esta edición agrega las fechas, y la herramienta de liberación a piso ya recibe conteos y llegadas de una tabla.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Archivos sucios al azar leídos por los dos lectores', '20,000; ninguna diferencia'],
  ['Propiedades de liberación a piso', '90 (antes 74); todas pasan'],
  ['Errores sembrados en la carga y en la tabla', '20; las propiedades atrapan los 20, después de agregar las que faltaban para 6'],
  ['Ronda en contra', '156 intentos; pasaron 30, por 16 causas'],
  ['De los 30 que pasaron', '19 cerrados, 11 abiertos'],
], [5000, 4360], { primeraCol: true }));

c.push(h1('1. Un cambio de opinión'));
c.push(p('La edición 9.59 decía que un archivo reporta y nunca cuenta. La liberación a piso solo acepta conteos medidos, así que esa regla la dejaba sin entrada. Pero el conteo de almacén sí ocurre: alguien va al anaquel, cuenta y lo escribe en una hoja. Lo que faltaba era exigir lo que hace creíble a ese número. Ahora un conteo entra como medido si se dice en tres lugares:'));
c.push(...codigo(`tipo Componente = { ..., a_mano: Flotante pz medido vale VIGENCIA_CONTEO dias desde contado,
                    contado: Flotante fecha }

anfitrion
    cuenta: GuardarConteo, AvanzarDia, CargarConteos

entrada leer_conteos: CargarConteos
    parte: "Parte", "Material", "Componente" unica
    a_mano: "A la mano", "Conteo" en pz entre 0 y 1000000 pz como medido
    contado: "Contado", "Fecha de conteo" en fecha`, 'de herramientas/liberacion.xyn'));
c.push(...lista([
  '**El dato vence, y su fecha llega en el mismo renglón.** Los diez días corren desde que se contó, no desde que se cargó.',
  '**La columna dice que es un conteo.** Quien firma el programa lo ve escrito.',
  '**El anfitrión le da el permiso a ese evento.** Sin las tres cosas, no compila (XN02).',
]));

c.push(h1('2. Qué día es el 12/11/2026'));
c.push(p('Puede ser el 12 de noviembre o el 11 de diciembre. El lunes 21 de diciembre, el primero es un conteo vencido y el segundo todavía permite liberar una orden. El lector no escoge: rechaza el renglón y da las dos lecturas, hasta que la persona diga si en su archivo va primero el día o el mes.'));
c.push(...tabla(['Lo que dice', 'Lo que pasa'], [
  ['2026-12-18, 18/12/2026, 18 de diciembre de 2026', 'Se leen: solo pueden ser un día'],
  ['03/04/2026', 'Se rechaza con sus dos lecturas'],
  ['18/12/26', 'Se rechaza: el año va con cuatro cifras'],
  ['46374', 'Se rechaza: es el número con que Excel guarda una fecha'],
  ['30/02/2026', 'Se rechaza: ese día no existe'],
  ['Un conteo de mañana', 'Se rechaza: nadie lo ha contado todavía'],
  ['2026-12-11 junto a 18/12/2026', 'Se rechaza la primera: Excel pudo voltear el día y el mes'],
], [5000, 4360], { primeraCol: true }));
c.push(p('Xyn cuenta los días con números. Para leer una fecha del calendario hacía falta decir cuál es el día 1, y basta un renglón: fecha 1 es "2026-12-21".'));

c.push(h1('3. Lo que un archivo no sabe'));
c.push(p('El lunes se libera una orden que se lleva 10 de 18 estatores. Si después se carga el conteo de esa mañana, los 18 regresan. El archivo está bien leído, es vigente y la fecha es correcta, pero ya no es cierto. El compilador no puede ver esto. Lo resuelve la herramienta: de cada parte guarda el último día en que contó, recibió o descontó, y un conteo de ese día o de antes no la cambia. El tablero dice qué partes se quedaron como estaban.'));
c.push(p('Con las llegadas pasa algo parecido. Una con fecha de hoy o de antes pudo entrar ya en el conteo, así que no se suma y se enseña aparte.'));

c.push(h1('4. La ronda en contra'));
c.push(p('Un agente que solo leyó la guía hizo 81 archivos y sesiones y 75 programas. Lo más grave que encontró no era de esta edición:'));
c.push(...tabla(['Lo que pasaba', 'Ahora'], [
  ['Un conteo viejo tomaba fecha nueva si pasaba antes por el parámetro de una función o por otro registro. Ningún conteo vencía nunca', 'No compila (XV02). El compilador sigue el valor por las dos vueltas'],
  ['Un archivo de conteos de la semana pasada pisaba al de hoy, y se liberaba una orden con 18 estatores cuando había 5', 'Se queda el más nuevo, y el tablero lo dice en rojo'],
  ['11.12.2026 se leía con el día primero aunque el encabezado o la persona dijeran lo contrario', 'Manda lo que se dijo'],
  ['Si la persona y el encabezado se contradecían, ganaba el encabezado sin avisar', 'No se lee nada, y se dice la contradicción'],
  ['Un archivo que empezaba con fechas=mda decidía por la persona', 'La página no lo acepta'],
  ['Cargar un archivo podía adelantar el reloj un mes', 'No compila (XN02)'],
], [5000, 4360], { primeraCol: true }));
c.push(p('El primer hueco existía desde que hay datos que vencen. La guía decía que eso no compilaba, y era falso. Al cerrarlo, los 274 programas válidos del corpus y las herramientas siguen compilando, y de los intentos de rondas anteriores uno que antes solo atrapaba una propiedad ahora lo rechaza el compilador.'));
c.push(p('Los arreglos se comprobaron con los mismos archivos y programas del agente. Falta repetir la ronda con alguien que no los haya visto: por eso la entrada sigue como forma en prueba, aunque ya se usa en dos herramientas.'));

c.push(h1('5. Lo que queda abierto'));
c.push(...lista([
  '**Una llegada no tiene número de pedido.** Si ya entró y vuelve a venir con otra fecha, se suma dos veces.',
  '**Recibir todavía cuenta como medir.** Al avanzar el día, lo que un archivo dijo que llegaría queda como contado, sin que nadie lo cuente. Ya era así con los datos de ejemplo; con archivos pesa más.',
  '**El calendario lo escribe una persona.** Si el día 1 no es el que toca, o el reloj que se ve no es el que usa la vigencia, el programa compila.',
  '**Una columna «Pronóstico» puede leerse como conteo**, si quien escribe el programa la firma así.',
  '**Un conteo de 18.5 piezas entra.** El lenguaje no tiene cómo decir que algo se cuenta de uno en uno.',
  '**Los datos de ejemplo ceden ante cualquier archivo**, también uno más viejo, porque son inventados. Es una decisión.',
  '**El reloj no es la fecha de hoy.** Avanza con un botón y la semana termina el viernes.',
]));
c.push(...caja('clave', ['Un número contado vale por la persona que lo contó y por el día en que lo hizo. Un archivo puede traer las dos cosas, pero el lenguaje solo puede exigir la segunda. La primera sigue siendo una firma.'], 'Lo que se aprende'));
};
