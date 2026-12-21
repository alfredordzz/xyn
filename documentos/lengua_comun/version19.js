// Cambios de la versión 19: ediciones 9.46 a 9.48, la fase 1 del plan y lo que enseñó el lenguaje.
module.exports.atlas = function (H) {
const { c, p, h2, h3, tabla, caja, codigo, lista } = H;
c.push(h2('Cambios de la versión 19: lo que enseñó el lenguaje'));
c.push(p('La versión 18 fijó la forma estable con un criterio: entra lo que aguantó a quien no lo diseñó. La versión 19 aplica ese criterio a fondo y se detiene a mirar qué dejó. Reúne tres ediciones, de la 9.46 a la 9.48, y cuatro ensayos, del 57 al 60. Entre ellas está la primera fase de un plan de ocho: una herramienta escrita por alguien que no somos nosotros. La 9.46 separó el dato que falta del cero; la herramienta ajena mostró que el tiempo no siempre se mide en días; la 9.47 dejó medirlo en horas; y la 9.48 obligó a una marca de dato viejo a decir de qué dato viene.'));
c.push(...tabla(['Ensayo', 'Edición', 'Pregunta', 'Resultado'], [
  ['57', '9.46', 'Cómo se escribe un dato que nadie sabe', '«o falta» y el caso Falta; de 54 intentos pasaban 4 dañinos, ahora ninguno'],
  ['58', 'Fase 1', 'Si el lenguaje aguanta una herramienta que no escribimos', 'Un kanban escrito por un agente: 54 de 55 pruebas aparte; de 74 intentos pasaban 10 dañinos, ahora ninguno; 8 huecos del lenguaje'],
  ['59', '9.47', 'Cómo se mide un turno', 'La vigencia y el reloj en horas; la cuenta de proyectados vuelve a revisarse; de 68 intentos, ninguno dañino'],
  ['60', '9.48', 'De qué dato viene lo vencido', '«vencido por estandar»; el pronóstico vencido ya no entra a la carga; de 43 intentos no pasa ninguno'],
], [900, 900, 3600, 3960], { primeraCol: true }));

c.push(h3('Las formas nuevas'));
c.push(...codigo(`tipo CeldaDato = { celda: Celda, horas: Flotante h reportado o falta, ... }
tipo Ubicacion = { llenos: Flotante cont medido vale VIGENCIA_CONTEO h desde contado,
                   contado: Flotante fecha, ... }
fn carga(m: Modelo, c: Celda, d: Flotante fecha) -> Flotante h vencido por estandar`, 'Un dato que falta, un tiempo en horas y un vencido que dice de dónde viene'));
c.push(...lista([
  '**Un dato que falta no es un cero.** Un campo `o falta` puede valer `Falta`, y se lee con `segun` y sus casos `Hay(x)` y `Falta`. Un cero es una decisión; `Falta` es que nadie lo sabe.',
  '**El tiempo puede medirse en horas.** Si la vigencia se escribe `vale 2 h desde contado`, las horas miden el tiempo del programa y `fecha` es un momento en horas. Un programa usa una sola unidad de tiempo.',
  '**Lo vencido dice de dónde viene.** `vencido por estandar` solo acepta lo vencido que sale del estudio de tiempos. En una herramienta, `vencido` a secas, o un número sin marca al que le llegan datos viejos, da un aviso que bloquea.',
]));

c.push(h2('Lo que aprendimos del lenguaje'));
c.push(p('Con el compilador en la edición 9.48, ocho herramientas y casi sesenta ensayos, vale la pena separar lo que el lenguaje hace de lo que creímos que haría. Estas son las lecciones que se repitieron lo bastante para tomarlas en serio.'));

c.push(h3('1. El lenguaje existe para la frontera con la planta'));
c.push(p('Los errores que de verdad hacen daño en estas herramientas no son de programación. Son datos que llegan de fuera y se usan mal: un factor de conversión equivocado, un conteo de ayer usado como si fuera de hoy, un dato que nadie sabe convertido en cero, piezas restadas a contenedores. Las unidades, el origen, la vigencia y el dato que falta son lo que hace a Xyn distinto. Todo lo demás es un lenguaje funcional pequeño, y está bien que lo sea.'));

c.push(h3('2. Una marca que acepta «cualquier cosa de un tipo» termina siendo una puerta'));
c.push(p('Es el patrón que más se repitió. La marca `vencido` aceptaba cualquier dato vencido, y por ahí entró un pronóstico viejo a la carga. Un reloj sin unidad apagó la revisión de unidades de toda una cuenta. Un número sin unidad entra donde sea, y por ahí todavía puede escaparse el tiempo. La lección es que una marca tiene que decir de qué, no solo qué: «vencido por estandar», «fecha en horas». Y la marca más peligrosa es la que no se pone: quitar todas las marcas de una cadena abría la misma puerta que ampliarlas.'));

c.push(h3('3. El compilador y las propiedades se reparten el trabajo, y la frontera se movió'));
c.push(p('Al principio, los cambios dañinos que pasaban eran huecos del lenguaje: conversiones sin prueba, números sin unidad, datos vencidos sin abrir. En las últimas rondas, los que pasan son de lógica: un evento que consume la hora equivocada, otro que no pone la hora del conteo. El lenguaje no puede saber eso; una propiedad escrita a mano sí. Que la frontera se haya movido es la mejor señal de que el núcleo ya cubre lo que le toca.'));

c.push(h3('4. La pantalla es el lugar más fácil para mentir'));
c.push(p('El lenguaje sabe de dónde viene cada número, pero no lo que un texto dice de él. En la herramienta ajena, ocho de los diez cambios dañinos estaban en la pantalla: una parte urgente pintada de verde, un conteo vencido llamado «vigente», un aviso con un contenedor de más. Es el hueco más grande que sigue abierto, y no se cierra con una regla de tipos.'));

c.push(h3('5. Una prueba que usa la función que prueba no prueba nada'));
c.push(p('Pasó tres veces con errores reales: el factor de 100 segundos por minuto, el pronóstico de la capacidad y el stock de seguridad del MRP. En los tres, la propiedad comparaba la función con una referencia que llamaba a la misma función, y pasaba con el error dentro. Por eso cada propiedad nueva lleva su referencia escrita a mano, y por eso la siguiente fase busca que el compilador lo note.'));

c.push(h3('6. Los mensajes de error son parte del lenguaje, y pueden empujar hacia el error'));
c.push(p('Un agente arregló siete herramientas rotas solo con los mensajes del compilador, y las siete quedaron idénticas a las originales. Pero también vimos lo contrario: un mensaje que invitaba a declarar un efecto cuando la causa real era un dato vencido, y otro que sugería ampliar una marca y llevaba directo a dejar entrar el pronóstico viejo. Quien está atorado sigue la sugerencia. Por eso una sugerencia tiene que proponer primero el camino seguro, y el otro solo con su condición.'));

c.push(h3('7. Quien no diseñó el lenguaje encuentra lo que nosotros no vemos'));
c.push(p('La herramienta que escribió un agente solo con la guía encontró en una tarde el hueco del reloj en horas, que nunca vimos porque todas nuestras herramientas medían en días y diseñamos alrededor de eso. Las pruebas escritas sin ver el código y las rondas de intentos de engañar a la herramienta han sido la mejor medida del avance: de «pasan cinco» a «pasan dos, de lógica» a «no pasa ninguno».'));

c.push(h3('8. Las reglas decididas en teoría fallaron con herramientas reales'));
c.push(p('Una regla decía que una estimación no podía marcarse como contada, y era falsa: el reinicio de un husillo en el gemelo es un conteo real. Otra marcaba como error el reloj de horas del mismo gemelo. Desde entonces, ninguna regla entra sin correr contra todo lo que existe: los árboles del corpus, las propiedades de cada programa y el JavaScript que generan. Que esa regresión dé cero diferencias es lo que permite hacer cambios grandes sin miedo.'));

c.push(h3('9. Lo que se sabe, lo que se supone y lo que no se sabe son tres cosas distintas'));
c.push(p('Medido, reportado, supuesto, vencido y falta no son detalles técnicos: son la forma en que la planta habla de sus datos. La distinción entre un cero y un dato que falta resultó más útil de lo esperado, porque separa una decisión de una ignorancia. Un programa que no la hace termina diciendo con seguridad lo que nadie sabe.'));

c.push(h3('10. La libertad de empezar sin marcas tiene un precio'));
c.push(p('Xyn deja poner las unidades y las marcas de a poco: un número sin unidad no se revisa, y eso hace fácil empezar. Esa comodidad es exactamente por donde se escapan los errores que quedan. La forma estable tendrá que decidir cuánta libertad cuesta demasiado, y es la pregunta abierta que esta versión deja para la guía estable.'));

c.push(...caja('nota', ['La versión 18 prometió solo lo que ya aguantó a quien no lo escribió. La 19 agrega lo que eso enseñó: que el valor de Xyn está en lo que se niega a creer, y que cada vez que acepta algo sin preguntar de dónde viene, ahí es donde alguien lo va a rodear.'], 'Lo que cambió de fondo'));
};

module.exports.argumento = function (H) {
const { c, p } = H;
c.push(p('La versión 19 pone a prueba la forma estable con una herramienta que no escribimos y sale con una lección más general que cualquiera de sus reglas: una marca protege solo si dice de qué. Una vigencia que solo conoce días, un dato viejo que no dice de dónde viene y un número sin unidad son el mismo error, aceptar sin preguntar. Es la quinta fuerza vista desde el otro lado: no basta con que el lenguaje pruebe lo que promete, también tiene que negarse a creer lo que nadie le dijo.'));
};
