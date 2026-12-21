module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Hasta la edición 9.42, un error de Xyn decía el renglón y ponía una marca debajo del primer nombre que citaba el mensaje. Era una aproximación: en el gemelo de rines, el error de un 3600 escrito a mano marcaba el nombre de la función, tres renglones arriba. La edición 9.43 hace que el compilador sepa qué columnas ocupa cada parte del programa, y los errores marcan la expresión exacta. Ningún árbol cambia y ningún mensaje cambia de texto, salvo uno que ahora sale donde se calcula el resultado.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Trampas guardadas que no compilan', '366'],
  ['Con la marca en las columnas exactas', '347; las otras 19 (14 de unidades, 3 de sintaxis y 2 de fechas) siguen buscando el nombre citado'],
  ['Árboles del corpus que cambian', '0 de 273'],
  ['JavaScript de los programas con propiedades', 'igual en los 225'],
], [4600, 4760], { primeraCol: true }));

c.push(h1('1. Antes y ahora'));
c.push(...codigo(`antes:
   199 | fn rines_por_hora(x: Maquina) -> Flotante rin
       |    ^^^^^^^^^^^^^^

ahora:
   203 |     piso(UNA_HORA * 3600 / x.ciclo_real)
       |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

   385 |     directo = suma([demanda_dia(m, l.motor, d) * 1 pz/motores para l en ...
       |                                                  ^^^^^^^^^^^^

   183 |         orden("SO-4101", "Minera del Desierto", "VL-220", 0 + 120, 1, ...
       |                                                           ^^^^^^^`, 'Tres errores de unidades, con la marca nueva'));
c.push(p('El error de un resultado con la unidad equivocada ya no sale en la firma de la función, sino en la expresión que lo calcula: ahí está lo que hay que cambiar. El de un número escrito sin su unidad marca ese número, no toda la llamada. El de un uno con unidad marca el uno.'));

c.push(h1('2. Cómo se hizo sin tocar los árboles'));
c.push(p('Cambiar la forma del árbol para guardar columnas habría tocado cada etapa y habría roto la regresión, que compara árboles. En lugar de eso, el número de renglón que ya llevaba cada nodo ahora es un número que además recuerda sus columnas: se compara y se imprime igual que antes, así que los árboles son idénticos, pero los diagnósticos pueden preguntarle dónde empieza y dónde termina. Los números escritos, los textos y los nombres de campo, que no llevaban renglón, ahora llevan el suyo de la misma forma.'));
c.push(p('Con eso, para marcar una expresión basta recorrerla y tomar desde lo primero hasta lo último que se escribió en ese renglón. Las etapas de tipos, efectos, vigencia y origen marcan el token que ya señalaban; la de unidades marca la expresión completa.'));
c.push(...caja('nota', ['Un buen error no solo dice qué está mal: dice dónde, con la precisión con que se va a editar. Un programador corrige una expresión, no un renglón.'], 'Por qué importa'));

c.push(h1('3. Lo que queda'));
c.push(...lista([
  '**Los paréntesis que cierran** no son parte de ningún nodo, así que la marca a veces se queda un carácter antes.',
  '**Una expresión que ocupa varios renglones** solo se marca en el renglón del error.',
  '**Los errores de sintaxis** todavía no traen columnas: los lanza el analizador antes de que exista el árbol.',
]));
};
