# Fase 3: diseño en papel

Las tres ideas de la fase 3 tocan los tipos o la superficie del lenguaje, y una cuarta (la vigencia de los datos) llegó de la fase 2. Antes de cambiar el prototipo, cada una pasa por una sonda: un experimento que dice si el lenguaje actual ya alcanza o qué falta exactamente.

## 1. Polifonía de registros (Pynchon): una superficie en prosa

**Pregunta.** ¿Puede el mismo árbol tener una superficie para quien firma las reglas sin leer código?

**Sonda.** `prosa/xyn_prosa.py` escribe cada función como frases a partir del árbol: una decisión de varias ramas se vuelve una lista de casos, un `requiere` se vuelve «solo vale si», un `asegura` se vuelve «promete que», y las constantes se escriben con su valor. Es de una sola vía. Dos lectoras sin experiencia en código contestan ocho preguntas con la misma regla: una lee la prosa y otra el código.

**Decisión pendiente.** Si la prosa ayuda, el siguiente paso es la vuelta: un subconjunto de frases que se pueda leer de regreso al árbol, como ya se hace con el alemán.

## 2. Todo está conectado: el origen de cada número

**Pregunta.** ¿Puede cada número saber si es medido, reportado o supuesto, como los evidenciales del quechua?

**Diseño.** Una marca en el campo de un registro:

    tipo Material = { demanda: Flotante supuesto, inventario: Flotante medido, ... }

- Un cálculo que mezcla orígenes toma el más débil: medido > reportado > supuesto.
- Una función puede pedir un origen en su firma: `fn comprometer(q: Flotante medido)`. El verificador rechaza llamarla con un valor supuesto.
- `como medido(x)` lo cambia a mano, y queda escrito en el código para quien audite.

**Sonda.** Antes de implementarlo, contar en las cinco herramientas cuántos números mezclan orígenes distintos. Se hace en la siguiente edición, junto con la vigencia, porque los dos son marcas en los tipos.

## 3. Funes: la vigencia de los datos

**Pregunta.** ¿Puede Xyn impedir que se use un dato vencido? En la fase 2, con lo que hay, un agente atrapó 7 de 9 descuidos; se escaparon el código nuevo que lee el campo directo y el que renueva la fecha con `con`.

**Diseño, del agente de la fase 2:**

    tipo Material = { demanda: Flotante vale 30 dias desde calculada, calculada: Flotante, ... }

- Leer `m.demanda` da un valor que hay que abrir: `segun m.demanda al HOY` con `vigente(d)` y `vencido(d, dias)`.
- `m.demanda aunque vencido` lo lee sin abrir, escrito a la vista.
- `m con { calculada: ... }` sin cambiar también `demanda` se rechaza.

**Medida.** Los mismos 9 descuidos de la fase 2: la meta es 9 de 9.

## 4. El jardín de senderos (Borges): escenarios

**Pregunta.** ¿Pueden varios futuros vivir juntos y compararse?

**Sonda.** Un agente escribe, con el lenguaje actual, una comparación de cinco escenarios del punto de reorden (base, proveedores lentos, demanda alta, lotes dobles, y dos combinados) y dice si hace falta una forma nueva.

## Orden

1. Sondas de prosa y escenarios (esta rama).
2. Origen y vigencia, juntos, como marcas en los campos de los registros (siguiente edición).
3. Lo que digan las sondas de prosa y escenarios.
