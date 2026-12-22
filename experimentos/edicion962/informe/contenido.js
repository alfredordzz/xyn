module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La edición pasada dejó dos huecos: un conteo de 18.5 piezas entraba, y recibir parte de un pedido lo cerraba. En esta, el lenguaje sabe qué se cuenta de uno en uno, y en la liberación a piso un pedido puede llegar en varias entregas.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Propiedades de liberación a piso', '120 (antes 104); todas pasan'],
  ['Errores sembrados en recibir por partes', '30; se detectan los 30, después de agregar lo que faltaba para 7'],
  ['Herramientas donde se probó la regla', '6: en 2 no hubo que cambiar nada y en 4 señaló algo'],
  ['Archivos sucios leídos por los dos lectores', '20,000; ninguna diferencia'],
  ['Ronda en contra, con un agente nuevo', '195 intentos; pasaron 34, por 12 causas'],
  ['De los 34 que pasaron', '27 resueltos, 5 con un aviso en pantalla y 2 abiertos'],
], [5000, 4360], { primeraCol: true }));

c.push(h1('1. Lo que no tiene mitad'));
c.push(p('Una unidad ya decía en qué se mide un número. Ahora también puede decir que de eso no existe la mitad. Desde ahí, a un campo en piezas solo llega un número que no puede traer decimales. No basta con que hoy no los traiga.'));
c.push(...codigo(`unidad pz entera, ud entera, dias

fn necesita(m: Mundo, o: OrdenFab, parte: Texto) -> Flotante pz medido
    o.cantidad * por_pieza                        # XU07: por_pieza puede traer decimales
    techo(redondear(o.cantidad * por_pieza, 6))   # compila`, 'resumido de herramientas/liberacion.xyn'));
c.push(p('El compilador no elige hacia dónde se redondea. Para saber cuánto material falta conviene hacia arriba; para saber cuántos motores se completan, hacia abajo. Pide que alguien lo escriba. El redondeo a seis decimales va antes por una razón práctica: 10 por 1.1 da 11.000000000000002, y redondear eso hacia arriba pide 12 piezas.'));
c.push(p('La regla no le queda a todo. En kanban, los contenedores que habrá en una hora son una proyección, y 2.3 es una respuesta correcta. En capacidad, un pronóstico también puede traer decimales. Ahí la unidad se queda como estaba. La regla se adoptó en liberación a piso y en MRP.'));

c.push(h1('2. Un pedido en varias entregas'));
c.push(...lista([
  '**Dos maneras de guardar.** «Guardar; falta más» suma lo contado y deja el pedido abierto. «Guardar; ya no viene más» lo cierra. Si con una entrega se completa, se cierra solo.',
  '**El plan espera lo que falta.** De un pedido de 40 con 10 recibidas, solo cuentan 30 por llegar. Una propiedad revisa que recibir una parte no cambie lo que habrá en total.',
  '**Se cuenta a ciegas cada vez.** Al contar la segunda entrega, ni la tabla ni la bitácora enseñan lo que dijo el proveedor.',
  '**La cantidad de un archivo es el total del pedido.** Si llega otra que al recibirlo, el tablero lo dice en rojo: puede ser una ampliación, o un archivo que trae lo que falta.',
]));

c.push(h1('3. La ronda en contra'));
c.push(p('Un agente que solo leyó la guía hizo 128 programas, 33 archivos y 34 sesiones. La regla de piezas enteras cayó con un programa de veinte líneas.'));
c.push(...tabla(['Lo que pasaba', 'Ahora'], [
  ['Un 2.5 guardado en un resultado y abierto con «ok(x)» llegaba a un campo en piezas', 'No compila. Un nombre que el análisis no reconoce ya no se da por entero'],
  ['Redondear a menos cinco decimales dejaba 100000.00000000001', 'No compila, salvo con decimales escritos y enteros'],
  ['Un número escrito de 17 cifras y media perdía su mitad al revisarse', 'Se revisa con todas sus cifras'],
  ['Con el decimal mal elegido, 1.000 entraba como 1 pieza aunque 1.250 lo delatara', 'Se rechazan los dos'],
  ['Un pedido recibido a medias desaparecía si el archivo nuevo no lo traía', 'El tablero dice cuáles y que ya no se esperan'],
  ['Si todo lo del archivo ya estaba recibido, la tabla vieja se quedaba y seguía esperando 30', 'La tabla queda como dice el archivo'],
  ['Un pedido que canceló el proveedor no se podía cerrar', 'Se cierra con 0, y queda en la bitácora'],
  ['La bitácora enseñaba el conteo anterior a quien recontaba', 'Se tapa mientras se cuenta'],
], [5000, 4360], { primeraCol: true }));
c.push(p('El primero tiene una causa que vale la pena recordar. Cuando el análisis encontraba un nombre que no conocía, suponía que era entero. Suponer lo cómodo es como se cuela un error que nadie ve. Ahora supone lo contrario: lo peor que puede pasar es un rechazo de más, y ese sí se nota.'));

c.push(h1('4. Lo que queda abierto'));
c.push(...lista([
  '**Dos casos sin aviso.** Si el pedido se amplía y lo que falta coincide con el total de antes, nada delata que el archivo trae lo que falta. Y de la ficha de una orden se puede deducir, haciendo la cuenta, lo que dijo el proveedor.',
  '**Cinco solo avisan.** Dos son de piezas que ya venían en un conteo de archivo: el recuadro lo pregunta, porque solo lo sabe quien las recibe. Dos, de un archivo que trae lo que falta en lugar del total. Una, de Reiniciar, que olvida lo recibido.',
  '**Rechazos de más.** Un contador sin unidad no puede decir que es entero, y media docena escrita en el programa no compila aunque sean 6 piezas. Se arregla con «techo».',
  '**Dos entregas programadas del mismo pedido y parte** se rechazan. Hay que juntarlas en un renglón.',
  '**Infinito** pasa por «techo». Dividir entre cero sigue siendo asunto de quien escribe el programa.',
  '**La regla sigue en prueba.** Le falta una ronda sin daños.',
]));
c.push(...caja('clave', ['Un análisis que no reconoce algo tiene que decir «no sé», no «está bien». Lo primero molesta; lo segundo deja pasar justo lo que se quería impedir.'], 'Lo que se aprende'));
};
