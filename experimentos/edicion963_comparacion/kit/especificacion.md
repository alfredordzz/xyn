# Carga de tarimas a camiones

Herramienta para quien arma los camiones del día en un andén. Decide qué tarimas van en qué camión, cuánto pesa cada camión y si ya puede salir. Todos los datos son inventados.

Lo que está en juego: un camión con sobrepeso, un flete cobrado con una tarifa vieja o un peso que nadie midió. **Un dato dudoso nunca entra en silencio, y lo que no se sabe se dice: no se vuelve cero.**

## Los datos

**Camiones** (fijos):

| Camión | Destino | Capacidad | Posiciones |
|---|---|---|---|
| C1 | Laredo | 9000 kg | 12 |
| C2 | Saltillo | 3500 kg | 6 |
| C3 | Laredo | 3500 kg | 4 |

**Tarimas**, de un archivo con columnas `Tarima`, `Destino`, `Peso`. El peso es el que declara quien la empacó, en kg, entre 1 y 2000. Puede venir vacío: entonces no se sabe.

**Pesadas**, de un archivo de la báscula con columnas `Tarima`, `Peso`, `Fecha`. El peso va en kg, entre 1 y 2000. La fecha es el día en que se pesó.

**Tarifas**, de un archivo con columnas `Destino`, `Costo`, `Cotizada`. El costo va en pesos por kg, entre 0 y 100. Si viene vacío, todavía no hay tarifa para ese destino. `Cotizada` es el día de la cotización.

El día 1 es el lunes 21 de diciembre de 2026. La herramienta empieza en el día 1, sin tarimas, pesadas ni tarifas.

## Cómo se leen los archivos

1. El primer renglón es el encabezado. Las columnas pueden venir en cualquier orden, separadas por coma, punto y coma o tabulador. Los archivos salen de Excel, de computadoras en español y en inglés.
2. Si un número o una fecha se puede leer de dos maneras, no se adivina: ese renglón no entra.
3. Un renglón con algo que no se puede leer, fuera de los límites, o con un error de Excel no entra. Los demás renglones sí.
4. Si la misma tarima (o el mismo destino, en tarifas) viene dos veces en un archivo, no entra ninguno de esos renglones.
5. Una pesada o una cotización con fecha de después de hoy no entra.
6. La herramienta dice qué renglones no entraron. Si de un archivo no entra ningún renglón, queda lo que había.
7. Si falta una columna, o el encabezado dice que un número viene en otra unidad, no entra nada de ese archivo.

## Las reglas

**R1. Peso de una tarima.** El que vale es el de la báscula. Una pesada vale 7 días: pesada el día 1, todavía sirve el día 8 y ya no el día 9. Manda la pesada con la fecha más nueva; si dos son del mismo día, la última que se capturó o se cargó. Una pesada más vieja que la que ya se tiene no la cambia.

**R2. Peso para planear.** Si hay pesada vigente, es esa. Si la pesada ya venció, se sigue usando para planear, pero se dice que está vencida. Si nunca se ha pesado, se usa el declarado y se dice. Si tampoco hay declarado, no se sabe.

**R3. Peso de un camión.** La suma del peso para planear de sus tarimas. Si de alguna no se sabe, el peso del camión tampoco se sabe. Un camión vacío pesa 0.

**R4. Asignar.** Una tarima se asigna a un camión de su mismo destino, abierto y con posición libre (una posición por tarima). Si ya estaba en otro camión abierto, se cambia. Se permite pasarse de peso al planear: eso detiene la salida, no la asignación.

**R5. Tarifa.** Una tarifa vale 30 días desde que se cotizó (cotizada el día 1, sirve hasta el día 31). Un archivo de tarifas cambia solo los destinos que trae. Una cotización más vieja que la que ya se tiene no la cambia; una del mismo día sí. Si la más nueva viene sin costo, ese destino se queda sin tarifa.

**R6. Costo de un camión.** El peso del camión por el costo por kg de su destino, redondeado a centavos. Si no se sabe el peso, no hay tarifa o ya venció, el costo no se sabe.

**R7. Despachar.** Un camión sale solo si no hay ningún motivo que lo detenga:

| Motivo | Cuándo |
|---|---|
| `VACIO` | no lleva tarimas |
| `SIN_PESAR` | alguna tarima nunca se ha pesado en la báscula |
| `PESADA_VENCIDA` | alguna tarima tiene su pesada vencida |
| `SOBREPESO` | se sabe el peso del camión y pasa de su capacidad |
| `SIN_TARIFA` | su destino no tiene tarifa |
| `TARIFA_VENCIDA` | la tarifa de su destino ya venció |

**R8. Lo que ya salió no cambia.** Al despachar se guardan el peso y el costo de ese día. Ni otra pesada, ni otra tarifa, ni otro archivo, ni el paso de los días los cambian. Sus tarimas no se mueven ni se quitan.

**R9. Pesar a mano.** Alguien pesa una tarima en el andén y captura los kg; queda con la fecha de hoy. Si no está entre 1 y 2000 kg, se rechaza.

**R10. Cargar tarimas otra vez.** El archivo reemplaza la lista de tarimas que no han salido. Las que siguen conservan su camión y sus pesadas. Las que ya no vienen salen de la lista y de su camión. Si a una le cambió el destino, sale de su camión. Una tarima que ya se despachó se ignora, y se dice cuál.

**R11. Pesadas de tarimas que no están en la lista,** o que ya se despacharon: se ignoran, y se dice cuáles.

**R12. Deshacer** regresa el último cambio que sí se hizo, también una carga o el paso de un día; se puede repetir hasta el inicio. Una acción rechazada no es un cambio. **Reiniciar** vuelve al inicio. **Avanzar día** suma un día, sin tope.

Una acción que no se puede hacer no cambia nada y deja un aviso que dice por qué. La siguiente acción que sí se hace borra el aviso.
