module.exports = function (H) {
const { c, p, h1, h2, lista, caja, tabla, codigo } = H;

c.push(h1('Resumen'));
c.push(p('Los cuatro agentes del ensayo 20 pidieron lo mismo: seguir una línea después de un operador, como `++`, sin encerrar la expresión en paréntesis. Dos pidieron también una coma después del último elemento de una lista partida. La edición 9.16 agrega las dos, y cuatro agentes nuevos las aplicaron sobre las cuatro herramientas.'));
c.push(...tabla(['Herramienta', 'Líneas que terminan en «++»', 'Comas finales', 'Paréntesis quitados', 'Líneas', 'Mismo comportamiento'], [
  ['Liberación a piso', '22', '26', '5', '639 a 653', '0 diferencias en 300 recorridos'],
  ['Plan de embarques', '3', '22', '0', '655 a 665', '0 diferencias en 300 recorridos'],
  ['Gemelo digital de rines', '17', '22', '4', '559 a 574', '0 diferencias en 300 recorridos'],
  ['Pronóstico de demanda', '17', '7', '5', '548 a 557', '0 diferencias en 300 recorridos'],
], [2000, 1500, 1100, 1200, 1200, 2360], { primeraCol: true }));
c.push(...caja('clave', [
  'Las dos formas se usaron en las cuatro herramientas: 59 líneas que siguen después de `++`, 77 comas finales y 14 pares de paréntesis que ya no hacían falta. Las líneas de más de 120 caracteres bajaron de 34 a 24.',
  'Lo más valioso lo encontró el agente del planeador, y por eso usó la forma solo 3 veces. Si se olvida el `++` al final de una línea, la línea de abajo queda como un valor suelto. Xyn lo aceptaba en silencio: el programa compilaba, las 64 propiedades pasaban, y el dibujo perdía el fondo, el encabezado y los avisos. Ahora el verificador lo rechaza.',
], 'Lo esencial'));

c.push(h1('1. Lo que cambió en la 9.16'));
c.push(...codigo(`rotulo = m.clave ++ " · ciclo " ++
         texto(m.ciclo) ++ " s"

[
    Maquina { clave: "A-OP10", ciclo: 72, limite: 300 },
    Maquina { clave: "A-OP20", ciclo: 80, limite: 250 },
]`, 'Operador al final y coma final'));
c.push(p('Una línea que termina en `++`, `+`, `-`, `*`, `/` o una comparación sigue en la de abajo. Antes eso era un error, así que ningún programa cambió de significado. `y` y `o` no cuentan, porque Xyn los acepta también como nombres, y `->`, `=` y `|` tampoco, porque ya tienen un significado al final de una línea. La coma final se quita en el léxico, antes de un paréntesis, corchete o llave que cierra. Las dos formas no cambian el árbol: la traducción a JavaScript es la misma.'));

c.push(h1('2. Un operador olvidado'));
c.push(p('Un cuerpo de función en Xyn es una lista de líneas, y su valor es la última. Las líneas de en medio eran nombres (`t = ...`) o acciones con efectos, como `mostrar`. Pero el verificador no prohibía una tercera clase: un valor sin nombre en medio del cuerpo, que se calcula y se tira. Antes de la 9.16 casi nunca pasaba, porque para eso había que escribir una expresión suelta a propósito.'));
c.push(p('Con la 9.16, basta con olvidar un `++`. El agente del planeador lo probó en una copia de `dibujar`: la línea con el fondo, el encabezado y los avisos quedó suelta, el programa compiló, las 64 propiedades pasaron y el dibujo salió incompleto. Las propiedades no lo vieron porque ninguna revisa que el fondo exista. El agente prefirió dejar los paréntesis, que sí fallan si falta un `++`, y lo reportó como un posible error del lenguaje.'));
c.push(p('Lo era. El verificador ahora rechaza un valor sin nombre que no es la última línea de un cuerpo y no tiene efectos, con un mensaje que dice qué falta: «esta línea calcula un valor que nadie usa; si debía seguir a la de arriba, falta un operador al final de esa línea». Ninguno de los 458 programas escritos hasta ahora usaba esa forma, así que la regla no rompió nada.'));
c.push(...tabla(['Prueba', 'Resultado'], [
  ['Quitar uno por uno cada «++» al final de línea de las cuatro herramientas', '61 casos'],
  ['Rechazados por un error de tipos o de forma, como antes', '36'],
  ['Que habrían compilado en silencio, y ahora rechaza la regla nueva', '25'],
], [6460, 2900], { primeraCol: true }));
c.push(...caja('nota', ['Una forma nueva cambia qué errores son fáciles de cometer. Aquí la forma era buena y el riesgo venía de una regla vieja, demasiado permisiva, que nunca había importado. Lo encontró un agente que, en vez de usar la forma donde podía, se preguntó qué pasaba si la usaba mal. Es el tipo de revisión que vale la pena pedir en cada edición.'], 'Lo que enseña'));

c.push(h1('3. Lo que piden ahora'));
c.push(...tabla(['Lo que falta', 'Quién', 'Ejemplo'], [
  ['Seguir una línea después de `y` y `o`', 'r1, r2 y r4', 'las condiciones largas de `requiere` y de los filtros'],
  ['El operador al principio de la línea de abajo', 'r1', 'la costumbre de varios lenguajes, que la 9.16 no acepta'],
  ['Seguir después de `entonces`, `sino` y `->`', 'r2', 'ramas cortas de un `segun` con un valor largo'],
  ['Textos con valores adentro', 'r4', '`"MAPE " ++ texto(m) ++ " %"` en una sola plantilla'],
], [3600, 1500, 4260], { primeraCol: true }));
c.push(p('Ninguno tiene la fuerza de los pedidos anteriores, y los dos primeros chocan con decisiones ya tomadas: `y` y `o` son también nombres, y una línea que empieza con `-` es otra sentencia. Lo que queda pendiente desde el ensayo 19 es lo que le falta a Xyn para series de tiempo: acumular y emparejar listas. Es el siguiente paso con más valor.'));

c.push(h1('4. Límites'));
c.push(...lista([
  '**El riesgo se midió a mano.** Los 61 casos son un solo tipo de descuido; puede haber otros que la regla no vea.',
  '**La lectura sigue sin medirse.** Las cifras de líneas largas son una aproximación.',
]));
c.push(h2('Conclusión'));
c.push(p('La 9.16 terminó lo que empezó la 9.15: las expresiones largas ya se pueden escribir como se leen. Se usó en las cuatro herramientas, con 0 diferencias en 1,200 recorridos y las mismas 3,162 propiedades con el mismo resultado. Y dejó una regla nueva en el verificador, que atrapa 25 de 61 descuidos que antes pasaban en silencio. Las cuatro páginas ya tienen el código nuevo.'));
};
