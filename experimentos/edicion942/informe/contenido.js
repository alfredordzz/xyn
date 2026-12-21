module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Las últimas ediciones midieron las reglas con agentes que intentaban rodearlas. Esta mide otra cosa: si un error lleva al arreglo correcto. Un agente que solo leyó la guía recibió siete herramientas rotas, cada una con un cambio que alguien hizo sin saber lo que rompía, y las arregló con lo que dicen los mensajes. Las siete quedaron idénticas a las originales. Pero dos mensajes lo llevaban a otra parte, y uno de ellos sugería un arreglo que compila y deja un error de lógica. La edición 9.42 corrige esos mensajes y cambia cómo se presentan los errores.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Herramientas rotas', '7, en el MRP, la liberación, el plan de embarques y el gemelo'],
  ['Arregladas igual que el original', '7 de 7'],
  ['Mensajes que llevaron directo al arreglo', '5'],
  ['Mensajes que llevaron a medias o a otra parte', '2, los dos corregidos en esta edición'],
  ['Verificaciones por herramienta', '2, salvo una con 3'],
  ['Primer mensaje distinto en las trampas guardadas', '84 de 366, por el orden nuevo'],
], [4600, 4760], { primeraCol: true }));

c.push(h1('1. El experimento'));
c.push(p('Cada herramienta tenía un cambio que la rompía, tomado de los intentos de las ediciones anteriores: un uno con unidad en lugar de las piezas por motor, una vigencia contada desde un tiempo de entrega, una fecha donde iba el día de la semana, la unidad equivocada en un texto, una conversión para algo que depende del material, un factor de 3600 escrito a mano y un conteo que perdió su `como medido`. El agente no sabía qué había cambiado. Debía dejar cada herramienta haciendo lo que su código y sus comentarios dicen, no solo callar al compilador, y anotar si el mensaje lo llevó directo, a medias o a otra parte.'));
c.push(...caja('nota', ['En dos casos el agente comparó una herramienta rota con otra copia rota de la misma herramienta, y eso le mostró el renglón cambiado. Lo dijo en sus notas: la evaluación de esos dos mensajes está contaminada. Uno de ellos es justo el que lo llevaba a otra parte, así que el hallazgo se sostiene.'], 'Un problema de método'));

c.push(h1('2. Lo que llevó a otra parte'));
c.push(...codigo(`antes: «pronostico_m25» espera «k» sin unidad y recibe fecha: si «k» es una fecha,
       márcalo «Flotante fecha» en la función

ahora: «pronostico_m25» espera «k» sin unidad, un número puro, y recibe fecha. Revisa
       primero lo que le pasas: si espera un día de la semana o un número de día,
       calcúlalo de la fecha (por ejemplo, restándole la fecha de origen); solo si «k»
       de verdad es una fecha, márcalo «Flotante fecha» en la función`, 'XF01 en el MRP'));
c.push(p('El mensaje viejo proponía cambiar la firma de la función. Con ese cambio el programa compila, y el pronóstico de los motores M25 queda corrido un día: es el mismo error que la regla se hizo para atrapar. Un mensaje que sugiere un arreglo tiene que sugerir primero el que no esconde el problema.'));
c.push(...codigo(`antes: «rines_por_hora» promete un resultado en rin y da h·rin/s

ahora: ... y da h·rin/s: hay un número en h donde va uno en s; conviértelo con
       «como s» (un factor escrito a mano, como 3600, no cambia la unidad)`, 'XU01 en el gemelo'));
c.push(p('El mensaje viejo decía bien las unidades, pero el agente tuvo que deducir de ellas qué sobraba. Ahora, cuando la diferencia entre lo que se promete y lo que sale es una unidad por otra que se convierte, el mensaje lo dice. Y cuando una conversión no debió declararse, el mensaje dice también en qué líneas se usa.'));

c.push(h1('3. Cómo se presentan los errores'));
c.push(...lista([
  '**El verificador que usan los agentes muestra lo mismo que xync:** el código, el renglón marcado, cuántos errores más hay y cómo pedir la explicación. Antes daba solo el texto del primero.',
  '**Los errores salen en el orden del programa.** En un mismo renglón, primero la causa: tipos, luego unidades, luego origen. Un número con la unidad mal puesta también parece un dato que no se contó, y el error de fondo es el de la unidad.',
  '**Los errores de forma van al final:** un número escrito sin su unidad o una conversión sin propiedad no cambian ningún valor, y no deben tapar uno que sí.',
  '**Una cuenta se cita como se escribió** («recibe «0 + 120»») y la sugerencia da su valor con la unidad («120 pz»).',
]));
c.push(p('Ninguna regla cambió: los 273 programas del corpus dan el mismo árbol y las 225 con propiedades el mismo JavaScript. De 366 trampas guardadas que no compilan, 84 tienen ahora otro primer mensaje, por el orden nuevo.'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**La marca bajo el renglón sigue buscando el primer nombre citado,** no la expresión exacta: en el gemelo marca el nombre de la función y no el 3600. Para marcar la expresión hace falta que el árbol guarde columnas.',
  '**Siete herramientas son pocas** para decir que los mensajes son buenos. Sirven para encontrar los que no lo son.',
]));
};
