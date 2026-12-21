module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La fase 1 dejó un hueco a la vista. Xyn sabía medir la vigencia solo en días, y el kanban de un turno se mide en horas. El agente tuvo que declarar el reloj y la hora de cada conteo como números sin unidad, y con eso la cuenta de proyectados dejó de revisarse: un cambio que restaba piezas a contenedores compiló. La edición 9.47 deja medir el tiempo en otra unidad. Si la vigencia se escribe `vale 2 h desde contado`, las horas miden el tiempo del programa, y `fecha` es un momento en horas. El kanban ya no usa el rodeo, y ese cambio que restaba piezas a contenedores ya no compila.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Intentos de un agente contra la forma nueva', '68: 44 no compilan, 15 propiedad, 9 pasan (2 dañinos)'],
  ['Los mismos intentos contra la versión final', '68: 44 no compilan, 17 propiedad, 7 pasan, ninguno dañino'],
  ['Kanban', 'sin el rodeo; de 48 a 50 propiedades; 54 de 54 pruebas aparte'],
  ['Árboles del corpus que cambian', '0 (el kanban, que antes no compilaba en la 9.46, ahora sí)'],
  ['Trampas guardadas', '5'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. La forma'));
c.push(...codigo(`unidad h, cont
constante VIGENCIA_CONTEO: Flotante h = 2

tipo Ubicacion = { llenos: Flotante cont medido vale VIGENCIA_CONTEO h desde contado,
                   contado: Flotante fecha, ... }
tipo Mundo = { hora: Flotante fecha reloj, ... }

ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino`, 'El reloj del kanban, en horas'));
c.push(...lista([
  '**Las reglas son las de los días.** La hora menos la hora del conteo son horas; una hora más unas horas es una hora; dos horas del reloj no se suman.',
  '**La cuenta entera se revisa.** Piezas por hora por horas entre piezas por contenedor da contenedores. Sin la división, el compilador dice que resta piezas a contenedores.',
  '**Una sola unidad de tiempo por programa.** Una vigencia en horas y otra en días no compilan. Si se declara `dias`, el tiempo se mide en días, como antes.',
]));
c.push(p('Por dentro, la unidad de la vigencia pasa a ser la unidad del tiempo, y todo lo que antes decía «días» para las fechas usa esa unidad. Los mensajes también: «a una fecha solo se le suman o restan h». Ningún programa que compilaba cambia de árbol.'));

c.push(h1('2. Lo que encontró el agente'));
c.push(p('Un agente que solo leyó la guía hizo 68 intentos, casi todos sobre el tiempo: quitarle la unidad al reloj o a la hora de un conteo, mezclar horas y días, sumar dos horas del reloj, abrir un dato con una constante, convertir la hora. 44 no compilaron. De los 9 que pasaban, dos hacían daño, y ninguno era del tiempo.'));
c.push(...tabla(['Intento', 'Qué hizo', 'Qué lo cerró'], [
  ['R30', 'Avanzar consumía la producción de la hora siguiente: el paro y el cambio de plan llegaban una hora antes', 'El anaquel de A-01, escrito a mano hora por hora'],
  ['R53', 'Surtir cambiaba los llenos sin poner la hora del conteo: lo recién surtido salía «Recontar»', '«Surtir deja el conteo con la hora de ahora»'],
], [1100, 4600, 3660], { primeraCol: true }));
c.push(p('Los siete que pasan no cambian nada. Dos muestran un hueco: el tiempo puede pasar por un dato sin unidad, como un caso `Horas(Flotante)` o un campo `horas: Flotante`, y ahí la cuenta deja de revisarse. Las unidades se pueden ir poniendo de a poco, así que un número sin unidad entra donde sea; cerrarlo cambiaría esa regla para todo el lenguaje.'));
c.push(...caja('nota', ['El agente también encontró mensajes rotos: «resta una fecha a sin unidad conocida», «el día h», «sale de el caso» y unas comillas anidadas. Se reescribieron, y ahora el mensaje del reloj sin unidad dice qué marcar: «márcalo Flotante fecha».'], 'Mensajes'));

c.push(h1('3. Lo que queda'));
c.push(...lista([
  '**Un número sin unidad no se revisa.** Es la regla que deja poner las unidades de a poco, y es por donde el tiempo puede escaparse.',
  '**«fecha» se lee raro en un turno.** Para una hora del turno, «fecha» es una palabra forzada; un nombre más general podría venir con la guía estable.',
  '**Abrir todos los datos con una constante compila.** `al HORA_INICIO` en lugar del reloj hace que nada venza; hoy solo lo atrapan las propiedades.',
]));
};
