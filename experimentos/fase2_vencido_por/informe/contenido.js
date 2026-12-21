module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('En la edición 9.45, un agente metió un pronóstico vencido a la carga de la herramienta de capacidad, y el compilador lo dejó pasar. La carga ya estaba marcada `vencido`, porque usa a la vista el estudio de tiempos aunque esté vencido, y una marca `vencido` aceptaba cualquier dato vencido. La fase 2 hace que la marca diga de qué dato: `-> Flotante h vencido por estandar`. Ese intento, R05, ya no compila. En una herramienta tampoco se puede marcar `vencido` a secas, ni dejar sin marca un número al que le llegan datos vencidos.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['R05 de la 9.45 (pronóstico vencido en la carga)', 'no compila (XV04)'],
  ['Intentos de un agente contra la forma nueva', '43: 31 no compilan, 11 propiedad, 1 pasa (sin daño, pero abría la puerta)'],
  ['Los mismos intentos contra la versión final', '43: 35 no compilan, 8 propiedad, ninguno pasa'],
  ['Funciones con la marca cambiada en las herramientas', '29, en cinco herramientas; ningún valor cambia'],
  ['Regresión', '0 árboles cambian; 0 diferencias en propiedades y JavaScript'],
  ['Códigos nuevos', 'XV04 (un vencido de otro dato) y XV05 (un vencido sin decir de qué, aviso)'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. La forma'));
c.push(...codigo(`fn carga(m: Modelo, c: Celda, d: Flotante fecha) -> Flotante h vencido por estandar
fn uso_con(q: Flotante h vencido por estandar, caps: Lista[Flotante h reportado]) -> Uso
fn o_carga(...) -> Flotante h vencido por estandar o piezas`, 'La carga dice de qué dato viene lo vencido'));
c.push(p('El análisis de origen ya seguía cada valor hasta los campos de donde sale. Ahora distingue además de qué campo sale algo vencido: de una lectura `aunque vencido`, de la rama `Vencido` de un `segun ... al`, o de un campo que el tipo marca `vencido`. Un resultado o un parámetro `vencido por estandar` solo acepta lo vencido que sale de `estandar`. Si llega un pronóstico vencido, el error dice cuál y dónde:'));
c.push(...codigo(`el resultado de «carga_producto» solo puede venir vencido por estandar, y le llega un dato
vencido de «piezas» (sale del caso Vencido de «segun ... .piezas al», línea 288)`, 'El mensaje para el R05'));
c.push(...lista([
  '**En una herramienta, `vencido` a secas da un aviso que bloquea (XV05).** El mensaje sugiere la marca a partir de lo que de verdad llega, y si no llega nada vencido, sugiere la marca verdadera. Dos funciones del MRP estaban marcadas `vencido` sin recibir nada vencido.',
  '**Tampoco basta con no marcar.** Una función que devuelve números y recibe datos vencidos tiene que decirlo. Sin esta regla, quitar todas las marcas de la cadena dejaba compilar el R05 de nuevo.',
  '**Un parámetro `vencido` a secas cuenta como «de cualquier campo»:** no entra en un `vencido por` sin que lo digas.',
]));

c.push(h1('2. Lo que encontró el agente'));
c.push(p('Un agente que solo leyó la guía y la herramienta hizo 43 intentos de meter un pronóstico vencido a la carga: ampliar la marca, pasarlo por un campo, una lista, un caso o una función auxiliar, lavarlo con `como`, devolverlo en la rama Vigente. Ninguno lo logró sin que algo lo atrapara. Pasó uno, R27: quitar las marcas `vencido por` de toda la cadena. No cambiaba ningún valor, pero quitaba el candado, y con eso el R05 volvía a compilar.'));
c.push(...tabla(['Hallazgo', 'Qué se hizo'], [
  ['R27: quitar todas las marcas compila', 'Un número sin marca que recibe datos vencidos da XV05. Se marcaron 10 funciones más que ya lo hacían sin decirlo, en cuatro herramientas'],
  ['R17: el dato del caso `Util(Flotante vencido)` aceptaba cualquier vencido', 'Ahora no compila: lo que sale de un caso o un campo marcado `vencido` dice de qué campo viene'],
  ['R02: seguir la sugerencia del mensaje («agrégalo») dejaba entrar el pronóstico', 'El mensaje ahora dice primero que se abra con `segun ... al`, y que ampliar la marca es solo si el cálculo de verdad debe usar ese dato viejo'],
  ['XV01 decía que marcar `vencido` «lo deja compilar»', 'Ya no es cierto en una herramienta; el mensaje dice que hay que decir de qué dato'],
], [3900, 5460], { primeraCol: true }));

c.push(h1('3. Lo que queda'));
c.push(...lista([
  '**Se compara por el nombre del campo.** Un tipo nuevo con un campo `estandar: Flotante pz vencido` pasa por el estudio de tiempos (R14). Hoy lo atrapa una propiedad.',
  '**Recalcular a escondidas.** Llamar a la función que arma el pronóstico dentro de un cálculo es recalcular sin el permiso `recalcula` (R12, R34). Lo atrapan las propiedades; el lenguaje no lo ve.',
  '**`vencido por` solo va en funciones.** En un campo o en el dato de un caso se escribe `vencido`, y lo que sale de ahí dice de qué campo viene.',
]));
c.push(...caja('nota', ['La fase 4 del plan («puede faltar» en parámetros y resultados) se salta: el agente de la fase 1 nunca necesitó llevar un dato que falta fuera de un campo. Sigue la fase 3: propiedades que no se prueban a sí mismas.'], 'Lo que sigue'));
};
