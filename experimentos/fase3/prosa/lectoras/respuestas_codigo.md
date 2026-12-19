# Respuestas

1. **Pedir ya, se piden 125.** Posición = 50 + 10 = 60; reorden = 4 × (10 + 5) = 60; como 60 <= 60 es «Pedir ya». Máximo = 60 + 4 × 30 = 180; falta 180 − 60 = 120; redondeado a lotes de 25: techo(120/25) = 5 lotes = 125.

2. **Vigilar, se piden 0.** Posición = 80; reorden = 60; 80 > 60 pero 80 <= 60 + 4 × 7 = 88, así que «Vigilar»; solo se pide cuando el estado es «Pedir ya», así que 0.

3. **Bien.** Posición = 89; 89 > 60 (reorden) y 89 > 88 (límite de vigilar), así que «Bien».

4. **Bien, cobertura 999.** Con demanda 0 las reglas dan directo estado «Bien» y cobertura COBERTURA_SIN_DEMANDA = 999 (sin importar inventario, entrega ni seguridad).

5. **Se piden 80.** Posición = 0; reorden = 2 × (5 + 5) = 20; 0 <= 20 es «Pedir ya». Máximo = 20 + 2 × 30 = 80; falta 80; techo(80/10) = 8 lotes = 80.

6. **Se piden 0; el pedido vale 0.** Posición = 10; reorden = 3 × (2 + 1) = 9; 10 > 9 pero 10 <= 9 + 3 × 7 = 30, así que «Vigilar»; no se pide nada y valor = 0 × 410 = 0.

7. **Primero RF-150, luego RF-205.** La revisión ordena por cobertura y, si empata, por clave; supuse orden ascendente (alfabético), y «RF-150» va antes que «RF-205» porque 1 < 2 en la primera cifra distinta.

8. **No está permitido.** Las funciones que calculan cantidad, fila, revisión y resumen dicen «requiere: lote > 0» (y redondear_a_lote también), así que un material con lote 0 no cumple la condición; las reglas no dicen qué pasa exactamente (si da error, si se salta el material o si se detiene toda la revisión). Ojo: esto aplica aunque el material no necesite pedido, porque fila_de lo exige para todos.

## Lo que no entendí o me costó

- `[fila para fila en filas por fila.cobertura, fila.clave]`: entiendo que «por» ordena, pero no dice si es de menor a mayor o de mayor a menor, ni cómo compara las claves (como texto, supongo).
- `requiere: lote > 0` (y `requiere: m.lote > 0`, `requiere: todas([m.lote > 0 para m en ms])`): dice qué se exige, pero no qué ocurre si no se cumple.
- `q = techo(falta / lote) * lote` y `si q < falta entonces q + lote sino q`: «techo» supongo que es redondear hacia arriba; si es así, la segunda línea parece que nunca se usa y no entendí para qué está.
- `asegura: resultado >= falta` y `asegura: resultado >= 0`: no me quedó claro si es algo que se revisa al calcular o solo una promesa escrita.
- `efectos: ninguno`: no sé qué significa en la práctica para mí como planeadora.
- `si m.demanda == 0 entonces COBERTURA_SIN_DEMANDA sino posicion(m) / m.demanda`: entendí el 999, pero no queda claro si la cobertura está en días (supongo que sí, porque la demanda es diaria).
- `constante DIAS_MAXIMO: Flotante = 30`: «Flotante» no sé qué es; supuse que solo significa número con decimales.
- `valor: q * m.precio`: en la pregunta 1 a 5 no se da precio, así que no pude calcular el valor ahí (no lo pedían).
