# Cambio de reglas

Lo pide el andén después de unas semanas de uso. Todo lo demás de la especificación sigue igual.

**C1. Llegó otra báscula, y pesa en libras.** Su archivo trae las mismas columnas (`Tarima`, `Peso`, `Fecha`), con el peso en libras. Se lee con `leer_pesadas_lb`, que recibe lo mismo que `leer_pesadas`. Una libra son 0.45359237 kg. Los límites son los mismos de siempre: entre 1 y 2000 kg. En la herramienta todo se sigue viendo en kg. Las pesadas de las dos básculas compiten igual: manda la más nueva. En `rechazos`, la tabla es `"pesadas_lb"`. Un archivo de una báscula cuyo encabezado diga la unidad de la otra no entra.

**C2. Hay tarimas refrigeradas, y su peso cambia más rápido.** El archivo de tarimas trae ahora una columna `Tipo`, con `seca` o `refrigerada`. Una pesada de una tarima refrigerada vale 2 días en lugar de 7: pesada el día 1, sirve el día 3 y ya no el 4. Si al cargar otra vez una tarima cambia de tipo, su pesada vale lo que diga el tipo nuevo. `tarimas` en el resumen lleva un campo más, `tipo`. Un archivo sin la columna `Tipo` no entra.

**C3. Cobro mínimo.** El archivo de tarifas trae ahora una columna `Minimo`: lo menos que cobra el transportista por un viaje a ese destino, en pesos, entre 0 y 50000. Puede venir vacía, y entonces no hay mínimo. El costo de un camión con tarimas es el mayor entre el peso por el costo por kg y el mínimo. Un camión vacío cuesta 0. El mínimo vence junto con su tarifa. Un archivo sin la columna `Minimo` no entra.
