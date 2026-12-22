module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Las herramientas de Xyn llevaban sus datos escritos en el código. El lenguaje cuidaba la frontera con la planta, y por esa frontera no pasaba nada. Esta edición agrega la entrada: una declaración que dice cómo se lee una tabla pegada o un archivo CSV, y qué se rechaza. La primera en usarla es la revisión de datos maestros.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Archivos sucios al azar leídos por los dos lectores', '20,000; ninguna diferencia'],
  ['Motivos distintos para rechazar', '27'],
  ['Propiedades de la herramienta', '59 (antes 47); todas pasan'],
  ['Cargar 2,000 renglones en la página', '0.2 segundos; después, cada clic tarda alrededor de un milisegundo'],
  ['Ronda en contra', '167 intentos; pasaban 64, que son 46 huecos distintos'],
  ['De los 25 huecos con archivos', '11 cerrados, 5 a medias, 9 abiertos'],
], [5000, 4360], { primeraCol: true }));

c.push(h1('1. La forma'));
c.push(...codigo(`entrada leer_materiales: CargarMateriales
    clave: "Material", "Clave" unica
    precio: "Precio", "Precio (pesos)" en pesos/ud entre 0 y 1000000 pesos/ud
    entrega: "Entrega", "Tiempo de entrega" en dias entre 0 y 730 dias
    dueno: "Dueño", "Dueno" es "Compras" | "Planeación" | "Almacén" | "Calidad" o ""`, 'de herramientas/datos_maestros.xyn'));
c.push(p('Declara una función pura, de los renglones del archivo a un evento. El evento lleva dos listas: los registros que se pudieron leer y los rechazos, cada uno con su renglón, su columna, lo que decía y el motivo. El compilador exige cuatro cosas:'));
c.push(...lista([
  '**Todo campo dice de qué columna sale** y en qué unidad viene (XN01).',
  '**Un archivo reporta, no cuenta** (XN02). Un campo medido no se llena de un archivo: alguien escribió ese número, y la herramienta no lo vio contar.',
  '**Los rechazos se reciben con nombre y se usan** (XN03). Un archivo que entró a medias no debe verse como uno completo.',
  '**La herramienta no puede armar una carga** (XN04). Solo la entrada la entrega.',
]));

c.push(h1('2. No adivinar'));
c.push(p('El valor «1,250» puede ser mil doscientos cincuenta o uno y cuarto, y la diferencia es de mil veces. La primera idea fue deducir el formato de las demás celdas. Se descartó: un solo error de dedo habría cambiado todos los precios. El lector lo rechaza y da las dos lecturas, hasta que la persona diga cuál es el decimal.'));
c.push(...tabla(['Lo que dice', 'Lo que pasa'], [
  ['1,250', 'Se rechaza: puede ser 1250 o 1.250'],
  ['Entrega (semanas)', 'No se lee nada: esta columna va en días'],
  ['4.41E+12 en una clave', 'Se rechaza: Excel la guardó como número y perdió dígitos'],
  ['01-mar en una clave', 'Se rechaza: parece una fecha que puso Excel'],
  ['La misma clave dos veces', 'Se rechazan las dos: no se sabe cuál es la buena'],
  ['Una celda vacía', 'Es un dato que falta, no un cero'],
], [3400, 5960], { primeraCol: true }));

c.push(h1('3. La ronda en contra'));
c.push(p('Un agente que solo leyó la guía y la herramienta intentó meter datos falsos: 109 archivos y 58 programas. Encontró lo que nosotros no pensamos:'));
c.push(...tabla(['Lo que pasaba', 'Ahora'], [
  ['Una columna «Moneda» con USD se ignoraba, y 12.5 dólares entraban como 12.5 pesos', 'Una columna que nadie lee detiene la carga hasta que la persona la confirma'],
  ['Un botón volvía a cargar lo mismo con cero rechazos: de 501 renglones entró 1 y la pantalla lo daba por completo', 'No compila (XN04)'],
  ['«TG-1240» con un espacio al final escondía un duplicado seguro', 'Se quitan los espacios de la orilla; los caracteres que no se ven se rechazan'],
  ['Una segunda tabla pegada abajo, con otro orden, cambiaba precio por entrega', 'Otro encabezado a media tabla detiene la carga'],
  ['La columna «Semanas de entrega» leída en días compilaba', 'No compila (XN01)'],
  ['Guardar solo 11 de 500 rechazos pasaba las propiedades', 'El generador arma listas largas, y la propiedad lo ve'],
], [5000, 4360], { primeraCol: true }));
c.push(p('Los arreglos se comprobaron con los mismos archivos del agente. Los cambios que pasaban en la herramienta se repitieron sobre la versión nueva: 8 los atrapa una propiedad y 1 ya no compila.'));

c.push(h1('4. Dos lectores'));
c.push(p('El lector está escrito dos veces, en Python para revisar propiedades y en JavaScript para la página, y los dos se comparan con archivos sucios al azar. La primera corrida dio cero diferencias, así que se metieron errores a propósito. Uno no se vio, porque ningún archivo traía un número negativo con dos lecturas. Después, con las reglas nuevas, otro tampoco, porque ninguna clave cambiaba solo de guion. Se agregaron los dos casos.'));
c.push(p('También hubo que cambiar la velocidad. Con 2,000 renglones, cada clic tardaba unos 5 segundos, porque la lista de hallazgos se calculaba varias veces por dibujo y una regla normalizaba cada pareja. El traductor ahora recuerda el último resultado de cada función que recibe listas, solo en programas con entrada: como en Xyn nada cambia después de creado, los mismos datos dan lo mismo.'));

c.push(h1('5. Lo que queda abierto'));
c.push(...lista([
  '**Fechas.** Una entrada no las lee, así que tampoco puede traer datos que vencen. Es lo que falta para llevarla a las demás herramientas.',
  '**Un archivo cortado.** Si la descarga se corta a mitad de 1250.5, entra 12. Nada en el archivo dice que falta algo.',
  '**Una celda partida y otra que falta** corren los textos un lugar. Las reglas de la herramienta lo delatan, pero como si el dato estuviera mal.',
  '**Letras de otro alfabeto** que se ven iguales, y claves como 1001 y 1001.0, siguen siendo distintas.',
  '**XN03 mira que los rechazos se usen, no que se usen bien.** Una herramienta con pocas propiedades todavía puede esconderlos.',
  '**Un número leído como texto** pierde su origen, y de ahí se puede volver medido.',
  '**Los motivos salen en español** en los tres idiomas, y en WebAssembly la carga no se ha probado: la página que la usa corre en JavaScript.',
]));
c.push(...caja('clave', ['Hasta ahora, Xyn revisaba lo que un programa hace con sus datos. La entrada es el primer lugar donde revisa los datos mismos, y donde a veces la respuesta correcta es preguntarle a la persona.'], 'Lo que cambia'));
};
