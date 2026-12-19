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

## Funes: la vigencia en el tipo (edición 9.24, `vigencia/`)

`demanda: Flotante vale 30 dias desde calculada` en el registro, `segun m.demanda al HOY` con `Vigente(d)` y `Vencido(d, dias)`, y `m.demanda aunque vencido` para leerlo a la vista. Un agente reescribió el módulo de la fase 2 con la forma nueva (de 21 a 18 funciones) y sembró los mismos 9 descuidos: con la 9.20 se atrapaban 7; con la 9.24, los 9 (7 al compilar y 2 por contratos).

El agente encontró además tres formas de esquivar la vigencia:

1. Abrir el dato contra otra fecha (`HOY = m.calculada` antes del `segun`, `al 300`, un parámetro llamado `HOY`). **Corregido en esta edición:** la fecha de `al` tiene que ser una constante del programa que ningún nombre local tape.
2. Renovar la fecha con `con` dando también una demanda que sale del dato vencido (`m con { calculada: HOY, demanda: posicion(m) / cobertura(m) }`). **Abierto:** para verlo hace falta saber de dónde sale un número, que es la idea del origen.
3. Sacar el número por otro camino (un `segun` cuyas dos ramas dan el valor, o despejarlo de la cobertura). **Abierto,** por la misma razón.

## Origen de cada número (edición 9.25)

- Marcas `medido`, `reportado`, `supuesto`, `vencido` en campos, parámetros y resultados; una cuenta toma el origen menos firme de lo que usa.
- `sembrar.py` sobre `origen/modulo.xyn`: 26 de 27 descuidos y formas de esquivar no compilan; pasa solo una función sin marca en el resultado (c4b).
- Agente con solo la guía (`origen/agente/`): 18 funciones, 13 propiedades. Probó 36 formas de esquivar; con la primera versión pasaron 15. Tras los arreglos (listas, campos sin marca, una sola fecha, días vencidos) pasan 5: cuatro copian un número a mano y una devuelve un texto sin marca que no entra a la fila (`agente/resultados_9_25.txt`).
- Regresión: 272 programas con el mismo árbol; 2,113 propiedades de 224 programas con el mismo resultado.
