# Respuestas

1. **Estado «Pedir ya», se piden 125.**
   Posición = 50 + 10 = 60; reorden = 4 × (10 + 5) = 60; 60 es a lo más 60, así que «Pedir ya». Máximo = 60 + 4 × 30 = 180; falta = 180 − 60 = 120; 120 / 25 = 4.8, hacia arriba 5, por 25 = 125 (no es menor que 120, se queda en 125).

2. **Estado «Vigilar», se piden 0.**
   Posición 80; reorden 60; 80 no es a lo más 60; reorden + 4 × 7 = 88 y 80 es a lo más 88, así que «Vigilar». Como no es «Pedir ya», la cantidad es 0.

3. **Estado «Bien».**
   Posición 89; reorden 60 y límite de vigilar 88; 89 pasa los dos, cae en «En otro caso».

4. **Estado «Bien», cobertura 999.**
   La demanda es 0, y tanto la regla de estado como la de cobertura empiezan con ese caso.

5. **Se piden 80.**
   Posición 0; reorden = 2 × (5 + 5) = 20; 0 es a lo más 20, «Pedir ya». Máximo = 20 + 2 × 30 = 80; falta = 80; 80 / 10 = 8 exacto, por 10 = 80.

6. **Se piden 0, el pedido vale 0.**
   Posición 10; reorden = 3 × (2 + 1) = 9; 10 no es a lo más 9; límite de vigilar = 9 + 3 × 7 = 30, 10 sí es a lo más 30, «Vigilar». Como no es «Pedir ya», la cantidad es 0, y el valor es 0 × 410 = 0.

7. **Primero «RF-150», luego «RF-205».**
   Con la misma cobertura se desempata por clave; comparando como texto, «RF-1…» va antes que «RF-2…». (Supuse orden de menor a mayor; la regla no lo dice.)

8. **Las reglas no dicen qué resultado da; solo dicen que no vale.**
   «Cantidad a pedir», «Fila», «Revision» y «Resumen» dicen «Solo vale si lote … es mayor que 0»; con lote 0 esas reglas no aplican, y en la revisión o el resumen una lista que incluya ese material tampoco vale. No dicen si sale un error, si se omite el material o si se pone 0. Estado, cobertura, reorden y máximo sí se pueden calcular porque no usan el lote.

## Lo que no entendí o me costó

- «Llamemos q a (falta entre lote) redondeado hacia arriba al entero por lote.» No es claro si el «por lote» se multiplica antes o después de redondear. Lo leí como «redondear falta/lote hacia arriba y luego multiplicar por lote».
- «Si q es menor que falta: q más lote.» Si q ya se redondeó hacia arriba, nunca puede ser menor que falta; no entendí para qué sirve este caso.
- «Promete que lo que da es al menos falta.» / «Promete que lo que da es al menos 0.» No sé quién promete ni qué pasa si la promesa no se cumple.
- «Solo vale si lote es mayor que 0.» (y sus variantes) No dice qué pasa cuando no se cumple: ¿error, se salta el material, da 0?
- «redondear a lote del mayor entre maximo de m menos posicion de m y 0, lote de m.» Me costó separar los argumentos: ¿es «el mayor entre (máximo − posición) y 0» y luego «lote de m»? Así lo leí, pero las comas son confusas.
- «Da demanda de m por (entrega de m más seguridad de m).» y «Da reorden de m más demanda de m por 30.» En la segunda no hay paréntesis; supuse que primero se multiplica (reorden + demanda × 30), pero no lo dice.
- «Si posicion de m es a lo más reorden de m más demanda de m por 7: «Vigilar».» Igual: supuse reorden + (demanda × 7). Tampoco dice que el 7 o el 30 sean días, aunque lo supuse.
- «Si demanda de m es 0: 999.» No dice en qué unidad es la cobertura (¿días?) ni por qué 999.
- «ordenados por cobertura de fila y luego por clave de fila» No dice si es de menor a mayor o al revés, ni cómo se comparan las claves (como texto o como número).
- «Da un fila con clave igual a clave de m…» La regla usa «clave de m» y «precio de m», pero en las preguntas la clave no viene en las primeras seis y el precio solo en la 6; no sé qué valor tendrían si faltan.
- «cuántos hay en [f, para cada f de filas que cumple que …]» La notación con corchetes y «para cada» se lee como fórmula, no como prosa; me costó.
- «Da un fila» El artículo no concuerda («una fila»); no es grave, pero me hizo dudar si «fila» era otra cosa.
