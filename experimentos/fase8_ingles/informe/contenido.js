module.exports = function (H) {
const { c, p, h1, lista, caja, tabla, codigo } = H;
c.push(h1('Resumen'));
c.push(p('Xyn se escribe ahora en tres idiomas. Las palabras cambian y el árbol es el mismo: las ocho herramientas se traducen al alemán y al inglés, compilan con el mismo árbol, y al volver al español sale el texto original, letra por letra.'));
c.push(...tabla(['Medida', 'Resultado'], [
  ['Herramientas con el mismo árbol en los tres idiomas', '8 de 8'],
  ['Programas del corpus que pasan al inglés con el mismo árbol', '267 de 267 que compilan'],
  ['Palabras que el alemán nunca tuvo', '8'],
  ['Traducciones con nombres que chocan, puestas a propósito', '7,488: ninguna cambió el árbol sin decirlo'],
  ['Lo mismo con el traductor de la 9.56, entre español y alemán', '450 de 2,046 daban otro árbol sin decirlo'],
], [5200, 4160], { primeraCol: true }));

c.push(h1('1. Cómo se ve'));
c.push(...codigo(`match ub.pzc
    Known(k) ->
        match ub.llenos at m.hora
            Current(n) -> ...
            Expired(_, _) -> ConteoVencido
    Missing -> SinPiezas

llenos: Float cont measured valid VIGENCIA_CONTEO h since contado`, 'del kanban, traducido por xync'));
c.push(p('Los nombres, los textos y los comentarios se quedan como los escribió el autor. La traducción es del lenguaje, no del programa.'));

c.push(h1('2. El segundo idioma estaba a medias'));
c.push(p('Al llenar la tabla del inglés aparecieron ocho palabras que el alemán no tenía: `unidad`, `fecha`, `falta`, `Falta`, `Hay`, `cuenta`, `recalcula` y `regresa`. Se agregaron al lenguaje después de la tabla, y nadie las tradujo. Los programas en alemán las llevaban en español.'));
c.push(p('Nada falló porque cada idioma aceptaba en silencio las palabras en español. El árbol salía igual, la prueba pasaba, y las páginas decían «Xyn auf Deutsch» sobre un texto con palabras en español. La prueba comparaba árboles; no preguntaba si el texto estaba en alemán.'));
c.push(...lista([
  '**La tabla se completó** en alemán, y las ocho páginas ya lo muestran.',
  '**Una prueba revisa la tabla:** toda palabra que el analizador compara tiene que estar en los tres idiomas. Una palabra nueva sin traducir ya no pasa.',
  '**Un programa usa un solo idioma.** Una palabra en español dentro de un programa en inglés es un error que dice qué escribir.',
]));

c.push(h1('3. Un nombre que se vuelve palabra'));
c.push(p('El riesgo contrario es más serio. En un programa en español, `date` es un nombre cualquiera; en inglés es la palabra para `fecha`. Traducir sin mirar cambia lo que el programa dice.'));
c.push(p('Se probó con cada palabra de los tres idiomas usada como variable, función, campo, tipo, caso y unidad, en las seis direcciones. El traductor de la 9.56 daba otro árbol en 450 casos sin avisar. El nuevo hace dos cosas:'));
c.push(...lista([
  '**Se niega** si un nombre del programa es una palabra del idioma de destino, y dice cuál y en qué línea. No la renombra por su cuenta.',
  '**Se revisa a sí mismo:** lee lo que acaba de escribir y compara los dos árboles antes de entregarlo.',
]));
c.push(p('`y`, `o`, `si` y `no` son la excepción. En inglés `y` es una coordenada y no una palabra del lenguaje, así que sigue siendo un nombre.'));
c.push(...caja('nota', ['Un programa viejo en alemán del corpus dejó de compilar, porque tenía una función llamada `falta`, que ahora es una palabra en español fuera de lugar. Se le cambió el nombre en el corpus. Es el único de 275.'], 'Lo que cambió de significado'));

c.push(h1('4. Lo que falta de la fase 8'));
c.push(...lista([
  '**Los mensajes de error en inglés.** Hoy un programa en inglés recibe los errores en español. El alemán nunca los tuvo.',
  '**La guía en inglés,** que es lo que alguien necesita para aprenderlo.',
  '**Un agente que escriba una herramienta en inglés** solo con esa guía.',
]));
c.push(...caja('clave', ['El criterio de la fase ya se cumple: las herramientas dan el mismo árbol en los tres idiomas. Pero un idioma en el que los errores no se entienden está a medias, y esta edición mostró lo que pasa cuando algo se deja a medias.'], 'Dónde va'));
};
