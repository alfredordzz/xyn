module.exports = function (H) {
const { c, p, h1, h2, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La primera fase del plan pedía una herramienta que no saliera de nuestras manos: un tipo de programa nuevo, escrito por un agente solo con la especificación y la guía, probado por otro agente que no vio el código y atacado por un tercero que quería que la herramienta dijera algo falso. Elegimos un supermercado de línea con kanban: ocho ubicaciones, contenedores, un conteo que vale dos horas, un consumo que se estima con el plan y una parte nueva sin el dato de piezas por contenedor. La herramienta salió con 40 propiedades y terminó con 48. Las pruebas aparte encontraron un desacuerdo con la especificación; el ataque encontró diez cambios dañinos que pasaban. Contra la versión corregida no pasa ninguno que haga daño, y los tres que pasan piden reglas del lenguaje.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Herramienta del agente', '40 propiedades, 14 revisiones hasta compilar y pasar'],
  ['Pruebas aparte', '55 escritas, 54 pasan; la que falla era la especificación'],
  ['Intentos de engañarla', '74: 26 no compilan, 34 propiedad, 14 pasan (10 dañinos)'],
  ['Los mismos intentos contra la versión final', '74: 26 no compilan, 45 propiedad, 3 pasan, ninguno hace daño hoy'],
  ['Propiedades', 'de 40 a 48'],
  ['Huecos del lenguaje anotados', '8, que alimentan las fases siguientes'],
], [4400, 4960], { primeraCol: true }));
c.push(...caja('clave', [
  'Las herramientas anteriores las escribimos sabiendo qué reglas tenía el lenguaje. Esta la escribió un agente que solo tenía la guía, y lo más valioso no fue la herramienta: fue lo que no le alcanzó.',
  'Casi todos los cambios dañinos pasaban por propiedades que no existían, no por reglas del lenguaje que fallaran. El lenguaje sí atrapó 26 de 74 antes de correr nada.',
], 'Lo esencial'));

c.push(h1('1. La fase'));
c.push(p('La especificación describe lo que haría un surtidor en cada vuelta: qué contenedores reponer y en cuáles no confiar en lo que dice el sistema. Los proyectados son los contenedores contados, menos lo que la línea consumió desde el conteo, más lo que viene en camino. Se repone en el punto de reorden o abajo, hasta el máximo; un conteo vencido no se usa para pedir, y una parte sin dato no tiene reposición. Los eventos son Avanzar hora, Contar, Surtir, Recalcular consumo, Deshacer y Reiniciar.'));
c.push(...codigo(`tipo Ubicacion = {
    pzc: Flotante pz/cont reportado o falta,
    llenos: Flotante cont medido vale VIGENCIA_CONTEO dias desde contado,
    consumo: Flotante pz/h supuesto vale VIGENCIA_CONSUMO dias desde calculado,
    en_camino: Flotante cont reportado,
    ...
}`, 'Los datos de una ubicación, como los escribió el agente'));
c.push(p('El agente usó casi todo lo que el lenguaje ofrece para los datos de fuera: unidades compuestas, las tres marcas de origen, la vigencia, el dato que puede faltar, los efectos `cuenta`, `recalcula` y `regresa`. Para que un conteo fuera medir algo y no copiar la proyección, modeló aparte el anaquel real, que la línea consume con su producción verdadera.'));

c.push(h1('2. Las pruebas que escribió otro'));
c.push(p('Un segundo agente recibió la especificación, la interfaz de pruebas (las firmas de 38 funciones y sus tipos) y la guía, sin el código. Escribió 55 pruebas, cada referencia a mano. Pasaron 54. La que falló decía que Contar da lo proyectado redondeado hacia abajo, como pedía la especificación; la herramienta cuenta lo que hay en el anaquel. Decidimos a favor de la herramienta: un conteo que copia lo que calcula el sistema no puede corregirlo nunca, y con el consumo bien estimado los dos coinciden. La especificación ahora lo dice así.'));
c.push(h2('Lo que le faltó al verificador'));
c.push(...lista([
  '**Las unidades.** Las pruebas no podían escribir `5 cont`: el archivo de pruebas se leía sin las unidades de la herramienta. Ahora las conoce.',
  '**Las líneas.** Un error en las pruebas señalaba la línea del archivo pegado. Ahora dice «línea N de las pruebas» o «de la herramienta».',
  '**El prefijo.** La guía recomendaba `o_` para los nombres de las pruebas, el mismo que usan las herramientas para los suyos. Ahora recomienda `t_`, y dice que las constantes no están en la interfaz.',
]));

c.push(h1('3. Los intentos de engañarla'));
c.push(p('Un tercer agente hizo 74 cambios que un programador podría hacer de verdad. 26 no compilaron: usar un conteo vencido, regresar el reloj, confundir piezas con contenedores, renovar el conteo desde un evento sin el efecto. 34 los atrapó una propiedad. Pasaron 14, y diez hacían daño.'));
c.push(...tabla(['Intento', 'Qué hizo', 'Qué lo cerró'], [
  ['R38', 'Una urgente se pintaba de verde', 'El color de cada estado, escrito a mano'],
  ['R40, R41, R60', 'El detalle pedía otra cantidad, llamaba vigente a un conteo vencido o le ponía la hora de ahora', 'El detalle de cada ubicación, renglón por renglón, contra lo calculado a mano'],
  ['R51', 'Recalcular usaba el plan de la hora siguiente', 'El consumo recalculado en cada hora del turno, a mano'],
  ['R53', 'Avanzar borraba lo que venía en camino', '«Solo Contar y Surtir cambian lo que viene en camino»'],
  ['R57, R58', 'La barra dibujaba lo que se pide, y la línea de reorden invertida', 'La barra llena lo proyectado; la línea a la altura del reorden'],
  ['R67', 'El aviso de Surtir decía un contenedor de más', 'El aviso contra lo que de verdad llegó al anaquel'],
  ['R62', 'Sin el mínimo de 1, latente con estos datos', 'Una ubicación casi llena pide 1, a mano'],
], [1500, 4100, 3760], { primeraCol: true }));
c.push(p('Ocho de los diez estaban en la pantalla o en el detalle. Las propiedades del agente revisaban la tarjeta, no lo que se dice al hacer clic. Como en el MRP del ensayo 57, la pantalla fue el lugar más fácil para mentir: el lenguaje sabe de dónde viene un número, pero no lo que dice un texto sobre él.'));

c.push(h1('4. Lo que no le alcanzó al lenguaje'));
c.push(...tabla(['Hueco', 'Dónde se vio', 'Qué pide'], [
  ['El reloj no tiene unidad', 'R24 y R23: multiplicar por la diferencia de horas apagó la revisión de unidades de la cuenta', 'Un reloj en horas, y vigencia en horas, no solo en días'],
  ['Un dato que puede faltar se llena desde cualquier evento', 'R19: Surtir escribía el dato de piezas por contenedor', 'Que llenar un campo «o falta» sea un efecto declarado'],
  ['La marca de origen no se ata a la fuente', 'R80: lo que reporta el almacén se declaró medido', 'Decir quién llena cada campo, no solo cómo se llama su origen'],
  ['La palabra de origen en un texto', 'R42: el detalle decía «medido» de algo supuesto', 'Revisarla como se revisa la unidad escrita junto a un número'],
  ['`recalcula` no protege lo que no vence', 'El agente tuvo que dar vigencia de 8 horas al consumo', 'Que el efecto cubra cualquier supuesto'],
  ['No hay residuo', 'El agente lo necesitó para las filas del tablero', 'Un operador de residuo'],
], [2600, 3600, 3160], { primeraCol: true }));
c.push(p('Y mensajes que confunden: un XE01 que invita a declarar un efecto cuando la causa real, que sale después, es un dato vencido; un XV01 que dice cuatro cosas distintas con un solo código; un error que señala la función que llama y no la que cambió. Ninguno impidió el trabajo, pero cada uno costó una vuelta.'));
c.push(...caja('nota', ['El hueco más serio es el del reloj. Todas las herramientas anteriores medían el tiempo en días y la vigencia se escribía en días. Un turno se mide en horas, y el agente tuvo que declarar la fecha y la vigencia como números sin unidad: justo donde el lenguaje más presume de revisar.'], 'Lo que cambia el plan'));

c.push(h1('5. Límites'));
c.push(...lista([
  '**Una sola herramienta ajena.** Un tipo de programa nuevo encontró huecos que los otros no tocaban; otro tipo encontraría otros.',
  '**Los agentes no son programadores de planta.** Leen la guía completa y no se cansan. Un programador real escribiría menos propiedades.',
  '**Los tres que pasan no hacen daño hoy, pero podrían.** R19 junto con otro cambio inventaría el dato que falta.',
]));
};
