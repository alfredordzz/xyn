# Lo que se pide

En `planeador/entrada/herramienta.xyn` (plan de embarques) y `liberacion/entrada/herramienta.xyn` (tablero de liberación a piso) hay dos herramientas en Xyn 9.32. La edición 9.33 agrega unidades de medida (ver «Unidades de medida» en `guia_xyn.md`). Todos los datos son inventados.

Pon unidades en las dos herramientas, editando `planeador/salida/herramienta.xyn` y `liberacion/salida/herramienta.xyn`:

- Declara las unidades que de verdad usa cada herramienta (por ejemplo piezas, días, tarimas; si hay otras, decide tú y explícalo).
- Ponlas en los campos de datos, las constantes de negocio (no hace falta en las de dibujo: posiciones, anchos, colores) y en las funciones que calculan cantidades, faltantes, días o tarimas.
- Cada herramienta debe compilar y pasar todas sus propiedades con `./verificar.sh salida/herramienta.xyn` desde su carpeta. No cambies lo que hace la herramienta: si al poner unidades aparece un error de verdad (una cuenta que mezcla cosas que no debía), anótalo y arréglalo, y explica en las notas por qué era un error.
- Escribe al menos 12 trampas en `planeador/borrador/` y `liberacion/borrador/` (`trampa_*.xyn`): errores de unidades que un programador podría cometer de verdad (sumar días con piezas, comparar tarimas con piezas, guardar días en un campo de piezas, olvidar dividir entre piezas por tarima, pasar el día donde va la cantidad, etc.). Para cada una anota si no compila, si la atrapa una propiedad o si pasa.
- `notas.md` en `/home/claude/exp53/`: qué unidades pusiste y dónde, los errores reales que encontraste, la tabla de trampas, y lo que la guía no alcanzó o te confundió (por ejemplo: ¿un número escrito como 7 debería tener unidad?, ¿qué pasa con porcentajes, posiciones en pantalla, conversiones?).

Reglas: lee solo `guia_xyn.md`, este pedido y los archivos de `/home/claude/exp53/`; no abras /home/claude/repo_xyn. No uses el guion largo (—).
