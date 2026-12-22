module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('En la liberación a piso, avanzar un día metía a la mano todo lo que debía llegar. Nadie lo contaba, pero quedaba como contado. Con llegadas de un archivo eso pesa más: 500,000 piezas en un renglón bastaban para liberar una orden. En esta edición cada llegada trae su pedido y entra solo cuando alguien cuenta lo que llegó.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Propiedades de liberación a piso', '104 (antes 90); todas pasan'],
  ['Errores sembrados en recibir y en cargar', '30; se detectan los 30, después de agregar lo que faltaba para 6'],
  ['Programas válidos del corpus que la regla nueva rechaza', '1 de 275: la propia herramienta de liberación'],
  ['Archivos sucios leídos por los dos lectores', '20,000; ninguna diferencia'],
  ['Ronda en contra, con un agente nuevo', '150 intentos; pasaron 52, por 18 causas'],
  ['De los 52 que pasaron', '43 resueltos (4 de ellos con un aviso en rojo) y 9 abiertos'],
], [5000, 4360], { primeraCol: true }));

c.push(h1('1. Decir no es contar'));
c.push(p('El lenguaje distingue lo medido de lo reportado desde hace muchas ediciones. Pero la frase que convierte uno en otro, «como medido», aceptaba cualquier dato reportado. La guía incluso la enseñaba así: «lo que llegó» era un ejemplo de contar. La herramienta la usaba para sumar lo que había dicho el proveedor.'));
c.push(...codigo(`recibido = suma([l.cantidad para l en llegan]) como medido     # antes compilaba; ahora es XO01

a_mano: r.cantidad como medido                                 # lo que la persona formó en pantalla`, 'de herramientas/liberacion.xyn'));
c.push(p('Es un cambio en la forma estable: un programa que compilaba deja de compilar. Entre los 275 programas válidos del corpus solo lo usaba uno, el que había que corregir. El número reportado no se pierde. Sirve para comparar, y la bitácora lo dice: «recibe 30 de RD-07; el proveedor dijo 40, faltan 10».'));

c.push(h1('2. Cómo se recibe'));
c.push(...lista([
  '**Avanzar el día solo cambia el día.** Lo que debía llegar y no se ha recibido queda como atrasado.',
  '**Recibir abre un conteo desde cero.** La pantalla esconde lo que dijo el proveedor mientras se cuenta, para que nadie lo copie.',
  '**Un pedido entra una vez.** Si un archivo lo trae de nuevo con otra fecha, no se suma. Es el mismo aunque cambien las mayúsculas, el guion o los ceros de la izquierda.',
  '**Una orden que espera piezas lo dice.** Si es de hoy y lo que falta está por recibirse, su tarjeta dice RECIBIR en lugar de LISTA.',
]));

c.push(h1('3. La ronda en contra'));
c.push(p('Un agente que no había visto los intentos anteriores leyó la guía e hizo 48 archivos, 35 sesiones y 67 programas. Encontró más que la ronda pasada, y dos cosas eran graves.'));
c.push(...tabla(['Lo que pasaba', 'Ahora'], [
  ['Alguien empieza a contar 18 estatores, mientras tanto se libera una orden que se lleva 10, y al final guarda 18. Se liberaban 22 donde había 18', 'Si cambia lo que se está contando, el conteo se cierra y la bitácora lo dice'],
  ['La regla nueva se saltaba con una lista: hacer tantos elementos como piezas dijo el proveedor y contarlos', 'No compila (XO01). Cuántos elementos tiene una lista lleva el origen del número que la hizo'],
  ['Un botón podía ofrecer «sumar lo que dijo el proveedor»', 'No compila (XO01)'],
  ['Los conteos inventados del ejemplo se quedaban junto a los del archivo', 'Hay que reiniciar antes de cargar'],
  ['Un conteo viejo volvía si otro archivo, en medio, no traía esa parte', 'La herramienta recuerda el último conteo de cada parte'],
  ['1,400 sin comillas, en un renglón al que le falta una celda, entraba como 400', 'Se rechaza y dice por qué'],
  ['Otra tabla pegada abajo, con existencias teóricas, entraba como conteo', 'Detiene la carga'],
], [5000, 4360], { primeraCol: true }));
c.push(p('El primero no lo podía ver una propiedad, porque una de las nuestras decía lo contrario: que con el recuadro abierto todo lo demás funciona igual. Estaba escrita para probar que el recuadro no estorba, y de paso exigía el error.'));

c.push(h1('4. Lo que el lenguaje ganó'));
c.push(...lista([
  '**XO01 sobre «como medido»**, y el origen de cuántos elementos hay en una lista. Ninguno de los otros 274 programas válidos dejó de compilar.',
  '**unica con parte**: una clave de dos columnas.',
  '**misma_clave(a, b)**: compara dos claves como lo hace el lector. Todavía no se traduce a WebAssembly, así que esta herramienta corre solo en JavaScript.',
]));

c.push(h1('5. Lo que queda abierto'));
c.push(...lista([
  '**Un archivo cortado a media cifra.** Si 300 quedó en 3, nada en el archivo lo delata.',
  '**Una fecha que Excel volteó** cuando todas las demás se ven igual. El lector no tiene con qué compararla.',
  '**Un texto no lleva origen.** Si el pedido dice «40» y el programa lo compara para poner 40 piezas, el compilador no lo ve. Tampoco si la fecha del conteo se lee de una columna que dice otra cosa.',
  '**Cuatro casos solo avisan.** Un conteo que quizá ya traía lo que llegó, dos conteos distintos del mismo día, piezas de una orden liberada que siguen en el anaquel y lo que ya se había recibido antes de Reiniciar. La herramienta pide revisar, porque solo alguien en piso sabe la respuesta.',
  '**Un conteo de 18.5 piezas** todavía entra.',
  '**Recibir una parte del pedido lo cierra.** Lo que falta tiene que venir con otro número.',
]));
c.push(...caja('clave', ['La marca «medido» decía de dónde venía un número, y una sola frase bastaba para cambiarla. Una firma sirve si obliga a hacer algo antes de firmar. Aquí, contar.'], 'Lo que se aprende'));
};
