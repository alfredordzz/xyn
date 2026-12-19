# Resultados de las primeras sondas de la fase 3

## Pynchon: una superficie en prosa (`prosa/`)

`xyn_prosa.py` escribe las funciones del módulo de punto de reorden como frases, a partir del árbol. Dos lectoras sin experiencia en código contestaron las mismas ocho preguntas (`lectoras/preguntas.md`): una con la prosa y otra con el código en Xyn, sin la guía.

| | Prosa | Código |
|---|---|---|
| Respuestas correctas | 8 de 8 | 8 de 8 |
| Frases o líneas que les costaron | 12 | 5 |

Las dos acertaron todo, así que la prosa no mejoró la exactitud con estas preguntas. La prosa trajo ambigüedades propias que el código no tiene: «reorden más demanda por 7» sin paréntesis, «(falta entre lote) redondeado hacia arriba al entero por lote» sin saber dónde va «por lote», argumentos difíciles de separar y un «un fila». Las dos primeras ya están corregidas en el traductor. Lo que les costó a las dos por igual fue lo que ni el código ni la prosa dicen: qué pasa si un `requiere` no se cumple, si el orden es ascendente y la unidad de la cobertura. Las dos encontraron también una rama que nunca ocurre (`si q < falta` después de redondear hacia arriba).

**Conclusión de la sonda:** una superficie en prosa sirve para encontrar lo que la regla no dice, más que para leerla mejor. No vale la pena la vuelta (prosa a árbol) por ahora.

## Borges: escenarios (`escenarios/`)

Un agente escribió con el lenguaje actual la comparación de cinco escenarios del punto de reorden. Cada escenario es un valor con una lista de ajustes (un tipo con casos); combinar escenarios es unir sus listas.

| Escenario | Pedir ya | Vigilar | Bien | Valor total | Contra la base |
|---|---|---|---|---|---|
| Base | 5 | 2 | 5 | 120,730 | 0 |
| Proveedores lentos | 7 | 2 | 3 | 155,756 | +35,026 |
| Demanda alta en rodamientos y sellos | 5 | 2 | 5 | 133,590 | +12,860 |
| Lotes dobles | 5 | 2 | 5 | 120,730 | 0 |
| Lentos y demanda alta | 7 | 2 | 3 | 169,836 | +49,106 |

Las cinco filas coinciden con la referencia en Python. **No hace falta una forma nueva para escenarios:** en Xyn nada cambia de valor, así que varios futuros conviven en una lista. Lo que sí faltó: emparejar dos listas por clave en lugar de por posición. El agente propone `para a, d en antes, despues junto por clave`, con un `segun` obligatorio para las claves que están solo en una lista.
