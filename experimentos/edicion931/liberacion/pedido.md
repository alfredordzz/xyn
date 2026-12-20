# Lo que se pide

`entrada/herramienta.xyn` es el tablero de liberación a piso en Xyn 9.30. Ya tiene la regla de planta: liberar solo con lo contado (medido) y con conteo vigente (los conteos valen 10 días desde `contado`), un reloj `hoy`, «Avanzar día» y la recepción de lo que llega contado ese día. Todos los datos son inventados.

El problema: en los datos de ejemplo todo se contó el día 1, la semana va del lunes (día 1) al viernes (día 5) y el conteo vale 10 días, así que usando la herramienta nunca vence nada. La regla existe pero nadie la ve.

## Datos escalonados

Cambia el día de conteo de los datos de ejemplo para que, al avanzar la semana, venzan conteos (sigue la regla de vigencia de la guía para elegir los valores):

- ES-11: vence el miércoles de esta semana.
- RD-07: vence el viernes.
- ES-08, TR-90 y TP-03: vigentes toda la semana (elige días de conteo razonables, no todos el mismo).

Lo recibido en la semana sigue entrando como ya entra. El renglón de cada componente debe decir el día de conteo de forma legible y avisar cuando vence mañana.
## Recontar (igual en las dos herramientas)

- En el renglón de cada conteo vencido aparece un botón «Recontar». Al oprimirlo se abre un recuadro para esa parte con la cantidad contada, que **empieza en 0** (no en el valor viejo: quien recuenta debe formar el número, no confirmar el anterior), botones −10, −1, +1, +10 (sin bajar de 0), «Guardar conteo» y «Cancelar».
- «Guardar conteo» deja esa cantidad como el nuevo conteo de la parte, medido y con fecha de hoy, y lo anota en la bitácora de cambios. Debe ser el único lugar donde se renueva la fecha de un conteo, y debe escribirse con `como medido`.
- «Cancelar» cierra el recuadro sin cambiar nada. Mientras el recuadro está abierto, los demás botones siguen funcionando igual.
- Deshacer regresa el conteo y el día como estaban antes de guardar. Abrir, mover la cantidad o cancelar no necesitan foto.
- Se puede recontar también una parte vigente: el botón solo debe destacarse cuando el conteo está vencido.

## Lo que se pide entregar

- `salida/herramienta.xyn` que compile con `./verificar.sh salida/herramienta.xyn` y pase todas sus propiedades.
- Las propiedades que ya existen se quedan; si una cambia por los datos nuevos, explica en las notas por qué y cómo la ajustaste sin debilitarla.
- Al menos 8 propiedades nuevas. Al menos una debe usar `para todo r: Recorrido` y llegar a un conteo vencido **usando la herramienta** (Avanzar día), sin armar el mundo a mano; otra debe decir que tras guardar un recuento la parte queda vigente con la cantidad formada; otra, que Cancelar no cambia nada; otra, que el recuento empieza en 0.
- Al menos 12 trampas en `borrador/trampa_*.xyn`: formas en que un programador podría saltarse la regla con el botón nuevo (recontar con el valor viejo, renovar la fecha sin recontar, recontar sin `como medido`, que el recuento empiece con el valor anterior, que Deshacer no regrese el conteo, etc.). Para cada una anota si no compila, si la atrapa una propiedad o si pasa.
- `salida/notas.md`: qué cambiaste, qué decidiste, lo que la guía no alcanzó, y la tabla de trampas.

Reglas: lee solo `guia_xyn.md`, `pedido.md` y los archivos de tu carpeta; no abras /home/claude/repo_xyn. No uses el guion largo (—). Los datos son inventados. Si algo de la guía no alcanza, no lo rodees en silencio: anótalo.
