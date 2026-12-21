module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('La fase 7 terminaba cuando una herramienta completa corriera en WebAssembly sin diferencias con la de JavaScript. Ya corre: la página del supermercado con kanban usa el módulo de WebAssembly. Las otras siete herramientas también pasan la misma comparación, aunque sus páginas siguen en JavaScript.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Clics comparados en las ocho herramientas', '48,000, sin diferencias'],
  ['Figuras dibujadas y comparadas', '11,601,816'],
  ['Eventos que se tocaron', 'todos los de las ocho'],
  ['Clics de ratón en Chrome, pixel por pixel (kanban)', '150, sin diferencias'],
  ['Contratos rotos a propósito', 'mismo mensaje en las dos versiones'],
  ['Errores puestos a propósito que la comparación encontró', '6 de 6'],
  ['Tamaño del módulo del kanban', '22 KB; el JavaScript, 33 KB'],
], [4800, 4560], { primeraCol: true }));

c.push(h1('1. El anfitrión no cambió'));
c.push(p('Las páginas tienen un anfitrión genérico que no sabe nada de cada herramienta. Pide el modelo inicial, pinta las figuras, y por cada clic llama a `actualizar` y a `dibujar`. El módulo de WebAssembly se presenta con la misma forma que el de JavaScript, así que el anfitrión no cambió ni una línea.'));
c.push(...lista([
  '**El modelo se queda en la memoria del módulo.** La página recibe un asa con su dirección. Se vuelve JSON solo cuando el anfitrión lo guarda en el navegador.',
  '**Lo guardado sirve en las dos versiones.** El JSON tiene la misma forma, y una sesión guardada con una sigue en la otra.',
  '**Las figuras sí se leen completas,** porque la página las pinta.',
  '**Cada contrato tiene su número.** Cuando uno se rompe, el módulo dice cuál, y la página muestra el mismo mensaje que con JavaScript.',
  '**JavaScript queda de respaldo.** Si un navegador no deja correr WebAssembly, la página usa la versión de siempre y lo dice.',
]));

c.push(h1('2. La memoria entre clics'));
c.push(p('Dentro de una llamada la memoria solo avanza. Entre clics hay que soltar lo que ya nadie usa, sin perder el modelo. Cuando se juntan más de 8 MB, el modelo se copia al principio de la memoria y lo demás se suelta. Lo que estaba compartido sigue compartido: el historial de Deshacer apunta a muchas partes repetidas, y copiarlas una por una lo haría crecer.'));
c.push(p('Para probarlo se corrieron sesiones que compactan en cada clic, en las ocho herramientas y en un programa de prueba. Dieron lo mismo. En las sesiones normales la memoria llegó a lo más a 14 MB.'));

c.push(h1('3. Probar la prueba'));
c.push(p('La primera corrida salió sin diferencias, así que se metieron seis errores a propósito. Cinco se vieron enseguida: un campo leído por otro, un evento sin sus datos, los mensajes de contrato corridos, `Falta` leída como cero al recargar y una lista copiada a medias. El sexto no: compactar perdía un `Falta` en un campo de texto, y ningún programa tenía uno. Se agregó a W04 y ahora se ve.'));
c.push(p('W04 es un anfitrión chico que toca lo que las herramientas no tocan: un contrato que sí se rompe, un caso con datos, listas dentro de listas, un `Resultado` y textos que faltan.'));

c.push(h1('4. ¿Es más rápido?'));
c.push(p('No siempre. Este es el tiempo por clic en Node, en milisegundos, contando lo que cuesta leer las figuras desde la memoria:'));
c.push(...tabla(['Herramienta', 'JavaScript', 'WebAssembly'], [
  ['Capacidad', '1.83', '1.27'],
  ['Liberación a piso', '0.41', '0.33'],
  ['Pronóstico', '0.55', '0.46'],
  ['MRP', '1.98', '1.73'],
  ['Datos maestros', '1.70', '3.39'],
  ['Planeador', '0.14', '0.24'],
  ['Gemelo de rines', '0.06', '0.19'],
  ['Kanban', '0.03', '0.13'],
], [4360, 2500, 2500], { primeraCol: true }));
c.push(p('WebAssembly gana en cuatro y pierde en cuatro. En las tres más rápidas pierde, quizá porque leer las figuras pesa más que calcularlas. En datos maestros tarda el doble. No se midió qué parte causa ninguna de las dos cosas. En todas, un clic tarda menos de 4 milisegundos en promedio y no se nota. Hoy la razón para usar WebAssembly no es la velocidad: es tener un segundo camino, independiente, que da lo mismo.'));

c.push(h1('5. Un error que llevaba tres versiones'));
c.push(...caja('nota', ['La página del kanban se armó en la fase 1 sobre la de capacidad y se quedó con su título, sus reglas, sus cifras y su clave de guardado. El lienzo era el correcto; lo de alrededor describía otra herramienta. Ninguna prueba lo revisa, porque todas miran el lienzo. Ya está corregida, y esta edición no agregó una prueba para eso: lo encontró leer la página completa.'], 'Lo que no se probaba'));

c.push(h1('6. Cierre de la fase 7'));
c.push(...tabla(['Edición', 'Qué agregó', 'Funciones de las herramientas'], [
  ['9.52', 'Números', '17 de 781'],
  ['9.53', 'Registros y casos', '36'],
  ['9.54', 'Listas y recorridos', '82'],
  ['9.55', 'Textos, datos que faltan, Resultado y orden', '781'],
  ['9.56', 'El anfitrión', 'las ocho herramientas completas'],
], [1600, 4560, 3200], { primeraCol: true }));
c.push(p('Lo que más dejó no fue el módulo sino la comparación. En cada edición, el tercer camino mostró que el intérprete de referencia se apartaba de JavaScript: en los ceros con signo, en la igualdad con NaN, en las sumas, en los números escritos y en las raíces.'));
c.push(...caja('clave', ['Sigue la fase 8 del plan, el tercer idioma. Queda abierto, si hace falta, pasar las otras siete páginas a WebAssembly y buscar por qué datos maestros tarda más.'], 'Dónde va'));
};
