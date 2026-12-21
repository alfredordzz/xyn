module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La propuesta de forma estable puso una condición pendiente: que el origen se use bien en una herramienta escrita desde cero por alguien que solo leyó el capítulo nuevo. Un agente recibió la guía 9.44 y una especificación de una página, y escribió una herramienta de carga contra capacidad por celda: cuatro celdas, tres productos y diez días, con estudios de tiempos que vencen, un pronóstico que se recalcula y el origen de cada número. Compiló y pasó sus 41 propiedades sin ver ninguna otra herramienta. La guía no le alcanzó diez veces; nueve se corrigieron en la guía.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Propiedades', '41, todas pasan'],
  ['Veces que corrió el verificador', '16: 4 sobre la herramienta, 2 para probar los permisos y 10 sobre errores sembrados'],
  ['Errores sembrados que atraparon las propiedades', '9 de 10; el décimo no compiló'],
  ['Veces que la guía no alcanzó', '10; 9 corregidas en la guía'],
  ['Partes de la forma estable que usa', 'unidades, conversión con su propiedad, origen, vigencia, reloj y los efectos cuenta, recalcula y regresa'],
], [4200, 5160], { primeraCol: true }));

c.push(h1('1. La herramienta'));
c.push(p('La pregunta es diaria: ¿alcanzan las horas de cada celda para lo que hay que hacer, y qué tan confiable es la respuesta? La carga de una celda en un día es la suma de piezas firmes y pronosticadas por su tiempo estándar, convertida a horas y dividida entre la eficiencia. La utilización es carga entre capacidad, en verde, amarillo o rojo. Un clic en una casilla muestra de dónde viene cada número.'));
c.push(...tabla(['Dato', 'Marca que eligió el agente', 'Vence'], [
  ['Tiempo estándar (min/pz)', 'medido: se midió en un estudio de tiempos', '180 días; renovarlo es «Registrar estudio», con el efecto cuenta'],
  ['Horas disponibles (h)', 'reportado: las dice el supervisor', 'no'],
  ['Eficiencia', 'supuesto: se estimó con el historial', 'no'],
  ['Pronóstico (pz)', 'supuesto', '7 días; renovarlo es «Recalcular pronóstico», con el efecto recalcula'],
  ['Carga y utilización', 'vencido: usan el tiempo viejo a la vista', ''],
], [2600, 3600, 3160], { primeraCol: true }));
c.push(p('Ninguna de esas decisiones se la dio la especificación: la tabla de la especificación decía de dónde viene cada dato, y el agente lo tradujo a marcas. La única que sorprende es la última, y es correcta: si la carga usa un tiempo vencido «aunque vencido», el compilador exige que lo que sale de ahí lo diga.'));

c.push(h1('2. Lo que no alcanzó'));
c.push(...tabla(['Qué faltaba', 'Ahora en la guía'], [
  ['Si la función de inicio declara regresa', 'no: lo que regresa es llamarla desde actualizar'],
  ['Cómo declarar varios efectos', '«efectos: cuenta, recalcula»'],
  ['De qué tipo son los colores', 'textos con su código, como «#2f5d8a»'],
  ['Si el día c + N todavía está vigente', 'sí; el c + N + 1 ya no'],
  ['Dónde va «como» al evaluar', 'es un sufijo: toma solo lo que tiene antes'],
  ['Si Avanzar día es un efecto', 'no; el ejemplo del anfitrión ya no lo pone en cuenta'],
  ['Por qué una fecha inicial de otra lista da XV02', 'el día escrito tiene que estar en el mismo registro'],
  ['Si cabe un si de bloque en un recorrido', 'no: si de una línea o una función'],
  ['Qué origen tiene el resultado sin marca', 'el de lo que calcula, sin tope'],
  ['Abrir con «al (m.hoy + k)» y k variable', 'ya estaba: solo un número o una constante; no se cambió'],
], [4200, 5160], { primeraCol: true }));
c.push(p('Ninguno de los diez es una regla nueva del compilador: todos son cosas que el compilador ya hacía y la guía no decía, o decía con un ejemplo engañoso. Es lo que se espera de una guía que se acerca a estable: las reglas aguantan, y lo que falta es cómo se cuentan.'));

c.push(h1('3. Las propiedades y los errores sembrados'));
c.push(p('La primera corrida completa pasó las 41 propiedades, así que no atraparon ningún error real del agente. Para saber si eran propiedades débiles, el propio agente sembró diez errores: una conversión de 100 minutos por hora, la carga sin dividir entre la eficiencia, el verde con «menor que» en lugar de «menor o igual», la vigencia del pronóstico y la de los estudios con un día de menos, Deshacer sin regresar el día, Registrar estudio renovando todo el producto, Avanzar día sin guardar foto y el día de hoy pintado gris. Las propiedades atraparon nueve. El décimo, meter el pronóstico vencido en la carga, ni siquiera compiló.'));
c.push(...caja('nota', ['La propiedad del color con valores al azar no atrapó la frontera de 0.85: los casos al azar casi nunca caen justo ahí. La atrapó un caso fijo escrito a mano. Las propiedades al azar cubren lo general; las fronteras se escriben.'], 'Lo que aprendió el agente'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**Un detalle de la pantalla:** una utilización apenas arriba de 1 se muestra «1» en rojo. Es correcto (pasa de 1), pero confunde; la herramienta debería mostrar dos decimales.',
  '**Una sola herramienta nueva** dice que el núcleo se puede usar sin ayuda; no dice que se use bien en cualquier problema.',
  '**La herramienta no tuvo todavía un agente en contra,** como las demás.',
]));
};
