// Cambios de la versión 16: ediciones 9.26 a 9.29, la prueba de traducción y la regla de planta en dos herramientas.
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 16: traducir de ida y vuelta, y una regla de planta en dos herramientas'));
c.push(p('La versión 15 terminó con la vigencia y el origen probados en un módulo hecho para ellos. La versión 16 los saca de ahí. Primero pone a prueba la tesis de este documento con una traducción de ida y vuelta; después lleva la regla a dos herramientas de trabajo, y cada herramienta destapa lo que al lenguaje le faltaba. Reúne cuatro ediciones del prototipo, de la 9.26 a la 9.29, y seis ensayos.'));
c.push(...tabla(['Ensayo', 'Edición', 'Pregunta', 'Resultado'], [
  ['35', '9.25', 'Un capítulo original en 10 lenguas y el punto de reorden en 10 lenguajes, con ida y vuelta', 'Prosa: 50 de 50 hechos y 95.5 de 100 rasgos de forma. Código: 10 de 10 con la misma revisión; de 3 trampas, ningún lenguaje rechaza más de 1'],
  ['36', '9.26', 'Los tres tropiezos que coincidieron en los 10 agentes del regreso', '`Vigente(..)` y `Vencido(..)` dentro de `segun ... al`, la forma corta `al HOY es Vencido`, y la vigencia con una constante en la guía'],
  ['37', '9.26', 'Una regla de planta en el tablero de liberación: liberar solo con lo contado y con conteo vigente', '18 trampas: 7 no compilan, 10 las atrapan propiedades, 1 pasa; dos rodeos y un error del compilador'],
  ['38', '9.27', 'Las formas que faltaron: reloj en el modelo, `como medido`, origen por registro, marcas en los datos de un caso', '32 trampas: 22 no compilan, 9 propiedades, 1 pasa; el tablero, sin rodeos'],
  ['39', '9.28', 'La misma regla en el plan de embarques, escrita por un agente solo con la guía', '24 trampas: 16 no compilan, 8 propiedades, 0 pasan; la semana de ejemplo nunca llega a vencer un conteo'],
  ['40', '9.29', 'Regresar el día a la vista y un error que dice de dónde viene el dato vencido', '29 trampas del plan: 21 no compilan, 8 propiedades, 0 pasan'],
], [900, 900, 3600, 3960], { primeraCol: true }));

c.push(h3('Lo que se pierde al traducir'));
c.push(p('El ensayo 35 tomó en serio la frase con la que empieza este documento: la lengua común de esta época es una traducción que se puede verificar. Un capítulo original, escrito con rasgos que se asocian con Nabokov, se tradujo a diez lenguas y regresó al español con agentes que no vieron el original. Volvieron los 50 hechos y casi toda la forma. Lo que se perdió fueron juegos de palabras, y al regresar el español puso otros que no estaban.'));
c.push(p('El código se portó al revés. El punto de reorden, traducido a diez lenguajes, dio en los diez la misma revisión fila por fila: la conducta viaja intacta. Lo que no viaja son las garantías. De tres trampas contra la regla, ningún lenguaje rechazó más de una, y al regresar a Xyn los diez agentes volvieron a poner la vigencia y el origen. En la prosa se pierde la forma; en el código, lo que el compilador prometía.'));
c.push(...caja('nota', ['Es la diferencia entre traducir y portar. Una traducción literaria se mide por lo que el lector siente; un programa portado, por lo que el compilador todavía puede rechazar. La conducta se comprueba con pruebas; la garantía solo existe si la lengua de llegada tiene una palabra para ella.'], 'Lo que dice'));

c.push(h3('La regla de planta, de un módulo a dos herramientas'));
c.push(...codigo(`tipo Mundo = { hoy: Flotante reloj, ... }
tipo Existencia = { a_mano: Flotante medido vale VIGENCIA_CONTEO dias desde contado, ... }

segun e.a_mano al m.hoy
    Vigente(q) -> q
    Vencido(_, _) -> 0

# Deshacer: lo único que regresa el día, a la vista
m con { hoy: f.hoy como regreso, ... }`, 'Reloj (9.27), nombres intermedios (9.28) y regreso (9.29)'));
c.push(p('La regla es inventada pero realista: lo que consume material real se decide solo con lo que se contó, y con un conteo reciente. Lo que el proveedor dice que va a llegar puede servir para planear, nunca para liberar ni embarcar. En el tablero de liberación, el primer intento funcionó con dos rodeos que el compilador no veía. Cada rodeo se convirtió en una forma de la edición siguiente:'));
c.push(...lista([
  '**Un reloj en el modelo (9.27).** El día vive en el estado de la herramienta y avanza con un clic. Un reloj solo avanza: `m.hoy + 1` compila y `m.hoy - 1` no. Desde la 9.28 cuenta como una fecha más, así que no se puede abrir un conteo con el reloj y otro con una constante.',
  '**Contar a la vista (9.27).** Con `como medido`, recibir y contar convierte lo reportado en medido, y eso se escribe en un solo lugar. No acepta un dato vencido.',
  '**Origen por registro y en los datos de un caso (9.27).** El mismo nombre de campo puede ser medido en un registro y reportado en otro, y un caso como `FaltaMedido(Texto, Flotante medido)` lleva su marca.',
  '**Regresar el día a la vista (9.29).** Deshacer necesita volver al día de una foto. Antes, la misma línea compilaba en cualquier lugar; ahora hay que escribir `como regreso`, y buscar esas dos palabras encuentra todos los lugares donde el día puede ir hacia atrás.',
  '**Un error que dice de dónde viene (9.29).** Cuando un dato vencido llega lejos de donde se leyó, el mensaje señala la línea de `aunque vencido` y advierte que marcar el campo no lo arregla.',
]));
c.push(p('Las trampas cuentan la historia. En el tablero, las trampas que ya no compilan pasaron de 7 de 18 a 23 de 32. En el plan de embarques, que escribió un agente nuevo con la guía de la 9.28, no pasa ninguna de 29. La que sigue pasando en el tablero es la de siempre: escribir a mano, como si fuera un conteo, lo que dice el proveedor. Ningún tipo distingue un número tecleado de uno medido.'));

c.push(h3('Una regla que la semana no alcanza'));
c.push(p('El hallazgo más útil del ensayo 39 no fue del compilador. La semana de ejemplo va del lunes al viernes, todo se contó el lunes y el conteo vale siete días: usando la herramienta, ningún conteo llega a vencer. La regla está escrita, revisada y probada, pero solo con mundos que las propiedades arman a mano. En una planta pasaría igual: una regla que nadie ve en una semana normal no se prueba con el uso. Hacerla visible es una decisión del negocio, no del lenguaje.'));
c.push(...caja('nota', ['Tres veces en esta versión la respuesta fue la misma: lo peligroso no se prohíbe cuando el programa lo necesita, pero se escribe con palabras propias. `aunque vencido`, `como medido` y `como regreso` no impiden nada por sí solas; hacen que el descuido deje de ser silencioso, y que quien revisa sepa dónde mirar sin leer todo el código.'], 'Lo que cambió de fondo'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 16 regresó a la pregunta del principio. Un capítulo y un programa viajaron a diez lenguas cada uno y volvieron: la prosa perdió forma y conservó los hechos, y el código conservó la conducta pero perdió las garantías, que solo volvieron cuando el programa regresó a una lengua con palabras para ellas. Después, una regla de planta, decidir solo con lo que se contó y mientras el conteo esté vigente, pasó de un módulo de prueba a dos herramientas. Cada herramienta destapó una forma que faltaba: un reloj en el modelo, una manera de decir que algo se contó, otra de decir que el día regresa. Y la última prueba encontró un límite que ningún compilador cierra: con los datos de ejemplo, la regla nunca se ve. Es la quinta fuerza otra vez, del lado de quien usa: una regla vive en el tipo, pero solo se aprende en el uso.'));
};
