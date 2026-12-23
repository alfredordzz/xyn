# ¿Ahorra Xyn en un programa largo?

Escrito el 22 de diciembre de 2026, antes de escribir ninguno de los dos programas.

Xyn 10 está cerrado para problemas cortos (`../edicion1000_uso/ultimo_intento.md`). Aquí se hace otra pregunta: si las mismas palabras se repiten muchas veces, ¿el programa completo, con sus pruebas, mide mucho menos que en Python? Se contesta sin agentes y sin tocar el lenguaje.

- **Qué se escribe:** el plan completo de `especificacion.md`, en Xyn 10 y en Python con cualquier biblioteca pública, y en los dos las mismas reglas de prueba sobre entradas al azar.
- **Quién:** la misma IA que diseñó Xyn escribe los dos. Eso puede favorecer a Xyn. Para compensar, el de Python se escribe primero y lo más apretado que se pueda sin volverlo ilegible.
- **Que sean iguales:** se comparan con entradas al azar. Un programa que no da lo mismo no se mide.
- **Medida:** bytes y piezas de código (nombres, signos y números), sin comentarios ni renglones vacíos, sumando programa y pruebas.
- **Regla:** si Xyn mide 50 % o menos que Python en las dos medidas, lo siguiente es probar con agentes. Si no, **este camino se descarta**.

# Resultado

Los dos programas dan lo mismo en 1,500 entradas al azar. En 52 de ellas había dos planes con el mismo costo; ahí se compara lo demás partiendo del mismo plan.

| Xyn / Python | Renglones | Piezas | Bytes |
|---|---:|---:|---:|
| Programa | 40 / 78 (51 %) | 1,159 / 1,513 (77 %) | 3,383 / 4,419 (77 %) |
| Pruebas | 14 / 47 (30 %) | 1,202 / 1,406 (85 %) | 3,750 / 4,098 (92 %) |
| **Todo** | 54 / 125 (43 %) | **2,361 / 2,919 (81 %)** | **7,133 / 8,517 (84 %)** |

**La regla pedía 50 % o menos en piezas y en bytes. No se cumple, y este camino se descarta.** No se lanzan agentes.

**Qué se ve**
1. **Repetir no ayudó.** En los problemas cortos las piezas fueron 72 % de las referencias; aquí, 77 %. Las palabras propias (`recorre`, `decide`, `sujeto`, `minimiza`) aparecen en 12 de los 40 renglones. El resto son expresiones que en Python se escriben casi igual.
2. **Los renglones engañan.** Xyn usa 43 % de los renglones porque son más largos.
3. **Las reglas de prueba casi no se acortan.** Dicen lo mismo en los dos lenguajes.
4. **Las pruebas de Xyn aprovechan mal las entradas.** Cuando unos datos se refieren a otros por su nombre, cambiar la lista rompe la referencia: 380 de 400 entradas se descartaron. En una prueba con 8 errores sembrados, los dos lados atraparon los mismos 6, así que aquí no hizo diferencia.
5. **Una llave no puede llamarse igual en la entrada y en el resultado** si se quiere usar en `cumple`. Hubo que cambiar dos nombres.

**Límites.** Es un solo programa, y el mismo autor escribió los dos. Los bytes no cuentan la sangría, que en Python es más. Medir tamaño no es medir trabajo, pero en `../edicion1000_uso/` ni siquiera un programa 36 % más corto salió más barato.

`compara.py` repite la comparación y las medidas; `errores.py`, los errores sembrados. Necesitan `pulp<3` e `hypothesis`.
