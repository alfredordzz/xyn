# Nueve ideas para empujar los límites de Xyn

Cada idea viene de un gesto literario y se convierte en una pregunta que se puede medir con el método del repositorio: rama y pull request, agentes que solo leen la guía, una referencia escrita aparte, regresión sin cambios y un ensayo corto en PDF.

| # | Idea | Pregunta | Experimento | Medida | Costo | Fase |
|---|---|---|---|---|---|---|
| 1 | Polifonía de registros (Pynchon) | ¿Puede un mismo árbol tener superficies para públicos distintos? | Una tercera superficie «en prosa» de las reglas de datos maestros, que un planeador lea y firme | Mismo árbol en ida y vuelta; un lector sin experiencia en código explica cada regla | Alto | 3 |
| 2 | Todo está conectado (paranoia, evidenciales) | ¿Puede cada número saber de dónde viene? | Marca de origen en los tipos (medido, reportado, supuesto) probada en el pronóstico | Mezclas que el verificador atrapa; líneas que cuesta | Alto | 3 |
| 3 | El cohete antes de su sonido | ¿Puede Xyn buscar las entradas que dan un resultado? | `buscar` en las propiedades: el verificador devuelve un ejemplo en vez de un contraejemplo | Preguntas del pronóstico resueltas («¿qué α da MAPE < 5 %?») contra búsqueda exhaustiva | Medio | 2 |
| 4 | El jardín de senderos (Borges) | ¿Pueden varios futuros vivir juntos? | Escenarios como valores: el mismo cálculo sobre variantes de los datos, comparados lado a lado | Líneas contra hacerlo a mano; un agente lo usa sin ayuda | Alto | 3 |
| 5 | Exercices de style (Queneau) | ¿Deja Xyn una forma natural de decir cada cosa? | Varios agentes escriben la misma herramienta pequeña | Formas distintas por función, con los nombres normalizados | Bajo | 1 (piloto) |
| 6 | La disparition (Perec) | ¿Qué partes del lenguaje son esenciales? | La misma herramienta con una restricción por agente (sin `segun`, sin recorridos, sin nombres intermedios) | Si se puede, cuántas líneas más, qué se vuelve rodeo | Bajo | 1 (piloto) |
| 7 | Funes el memorioso (Borges) | ¿Debe un dato poder caducar? | Vigencia en los datos del pronóstico: un pronóstico viejo se marca, un precio vencido se rechaza | Errores de vigencia atrapados en recorridos | Medio | 2 |
| 8 | Rayuela (Cortázar) | ¿Puede un archivo leerse en dos órdenes? | Un archivo de herramienta con dos índices: el de quien usa y el de quien audita | Un revisor ciego escribe sus pruebas solo desde el índice de auditoría | Medio | 2 |
| 9 | Gödel, Escher, Bach (Hofstadter) | ¿Puede Xyn describir sus propias reglas? | Escribir en Xyn una regla del verificador (la de casos completos) y comprobarla contra la de Python | Mismos rechazos en el corpus | Medio | 2 |

## Fases

1. **Pilotos baratos (5 y 6).** Hechos: `piloto/resultados.md`. Usan el método tal como está y una herramienta pequeña nueva, sin interfaz. Dicen si el lenguaje converge y qué es esencial antes de agregar nada.
2. **Preguntas al lenguaje actual (3, 7, 8, 9).** Hechas: `fase2/resultados.md`. Una forma o una herramienta nueva cada una, medidas sobre las cinco herramientas.
3. **Cambios grandes (1, 2, 4).** Empezada: `fase3/diseno.md` y `fase3/resultados.md`. Tocan los tipos o la superficie del lenguaje. Se diseñan en papel primero, con lo aprendido en las fases 1 y 2.

## El piloto

`experimentos/piloto/` tiene una herramienta pequeña de punto de reorden, con datos inventados, su especificación y una referencia en Python. Los agentes del piloto la escriben solo con la guía. `experimentos/medir_formas.py` compara sus programas: normaliza los nombres de cada función y cuenta cuántas formas distintas quedan.
