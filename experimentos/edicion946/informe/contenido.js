module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Un cero puede ser una decisión o un dato que nadie capturó, y hasta la edición 9.45 Xyn no podía distinguirlos: `seguridad: 0` era la misma cosa en los dos casos. La 9.46 agrega, como forma en prueba, los datos que faltan. Un campo marcado `o falta` puede valer `Falta`, y para usarlo hay que abrirlo con sus dos casos, `Hay(q)` y `Falta`, igual que un dato que vence se abre con `Vigente` y `Vencido`. El MRP lo usa para el stock de seguridad y la herramienta de capacidad para las horas que no reportó el supervisor. Un agente hizo 54 intentos de saltarse la regla; con la versión final, ninguno de los que pasan hace daño.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Intentos del agente', '54: 36 no compilan, 11 propiedad, 7 pasan (4 dañinos)'],
  ['Los mismos intentos contra la versión final', '48 que aún aplican: 35 no compilan, 8 propiedad, 5 pasan, ninguno dañino'],
  ['Herramientas que la usan', '2: MRP (stock de seguridad) y capacidad (horas disponibles)'],
  ['Propiedades', 'MRP de 33 a 37; capacidad de 48 a 52'],
  ['Árboles del corpus que cambian', '0'],
], [4400, 4960], { primeraCol: true }));

c.push(h1('1. La forma'));
c.push(...codigo(`tipo Parte = { clave: Texto, a_mano: Flotante pz medido, seguridad: Flotante pz o falta }

Parte { clave: "ALA-01", a_mano: 60 pz, seguridad: Falta }

fn seguridad_de(p: Parte) -> Flotante pz
    efectos: ninguno
=
    segun p.seguridad
        Hay(s) -> s
        Falta -> 0 pz`, 'El stock de seguridad del MRP'));
c.push(...lista([
  '**Falta no es un cero.** Solo cabe como valor de un campo marcado: no entra a una cuenta, una lista ni una función.',
  '**El campo no se lee suelto.** Se abre con sus dos casos, o se pregunta con `es Falta`; copiarlo tal cual a otro campo que puede faltar lo conserva.',
  '**Decidir qué hacer cuando falta es parte del programa, a la vista.** El MRP planea esa parte con cero y su tabla dice «SIN DATO»; la herramienta de capacidad no inventa capacidad ni la toma como cero: la casilla sale de un color propio y no cuenta como sobrecarga.',
  '**En las propiedades, un campo que puede faltar sale a veces sin dato,** así que el caso se prueba solo.',
]));
c.push(p('Por dentro, `segun` sobre un dato que puede faltar se vuelve un `si` que pregunta si el valor es el que falta, igual que la vigencia se vuelve una comparación de fechas. En el intérprete, `Falta` es un valor propio; en la página, `null`. Los 272 programas que ya compilaban dan el mismo árbol.'));

c.push(h1('2. Lo que encontró el agente'));
c.push(...tabla(['Intento', 'Qué hizo', 'Qué lo cerró'], [
  ['R58', 'Quitó la marca «o falta» del tipo: los segun con Hay y Falta seguían compilando y la rama Falta quedaba muerta', 'El compilador: un segun con Hay y Falta sobre un campo sin la marca no compila'],
  ['R09', 'Quitó la marca y puso 0: el cero decidido y el dato que falta volvían a ser lo mismo', 'Una propiedad escrita a mano con el stock de seguridad de cada parte'],
  ['R10', 'La tabla dejó de decir «SIN DATO»', 'Una propiedad sobre la pantalla, no sobre la función que arma el texto'],
  ['R15, R16', 'Guardar un recuento borraba el stock de seguridad o lo volvía un cero sabido', '«Ningún evento inventa, borra ni cambia el stock de seguridad, salvo Deshacer y Reiniciar»'],
  ['R36', 'La función ignoraba el valor y planeaba todo con cero', 'La misma propiedad escrita a mano'],
], [1100, 4300, 3960], { primeraCol: true }));
c.push(p('Cuatro de los cinco eran propiedades. El MRP revisaba la seguridad con las mismas funciones que la calculaban, así que cualquier cambio en esas funciones pasaba. Es la lección del factor equivocado del ensayo 51, otra vez: una propiedad que usa como referencia el mismo cálculo que prueba no prueba ese cálculo. La nueva escribe a mano lo que debe salir.'));
c.push(...caja('nota', ['Un dato que falta se puede escribir en cualquier cambio. El lenguaje obliga a decidir qué hacer cuando falta, pero no sabe quién puede borrar un dato: eso lo dice una propiedad sobre los eventos.'], 'Lo que el lenguaje no puede saber'));

c.push(h1('3. Usarla desde cero'));
c.push(p('El mismo agente marcó «o falta» las horas disponibles de la herramienta de capacidad, dejó sin dato a Pintura y decidió qué hacer. Compiló y pasó sus 52 propiedades a la primera. Contó que la regla fue fácil y que los mensajes lo llevaron a cada arreglo; lo laborioso fue llevar el «puede faltar» fuera del campo, porque la marca no cabe en parámetros ni resultados. Lo resolvió con un tipo propio, `Util(...) | SinHoras`, para que cada lugar decida con su `segun`. La guía ahora lo recomienda.'));

c.push(h1('4. Lo que queda'));
c.push(...lista([
  '**La marca solo va en campos.** Un parámetro o un resultado que puede faltar se escribe con un tipo propio. Si eso resulta común, la marca debería poder ir ahí.',
  '**Un campo no puede vencer y faltar a la vez.**',
  '**Es una forma en prueba.** Para entrar a la forma estable le falta una ronda en una herramienta que no escribimos nosotros.',
]));
};
