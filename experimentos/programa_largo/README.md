# ¿Ahorra Xyn en un programa largo?

Escrito el 22 de diciembre de 2026, antes de escribir ninguno de los dos programas.

Xyn 10 está cerrado para problemas cortos (`../edicion1000_uso/ultimo_intento.md`). Aquí se hace otra pregunta: si las mismas palabras se repiten muchas veces, ¿el programa completo, con sus pruebas, mide mucho menos que en Python? Se contesta sin agentes y sin tocar el lenguaje.

- **Qué se escribe:** el plan completo de `especificacion.md`, en Xyn 10 y en Python con cualquier biblioteca pública, y en los dos las mismas reglas de prueba sobre entradas al azar.
- **Quién:** la misma IA que diseñó Xyn escribe los dos. Eso puede favorecer a Xyn. Para compensar, el de Python se escribe primero y lo más apretado que se pueda sin volverlo ilegible.
- **Que sean iguales:** se comparan con entradas al azar. Un programa que no da lo mismo no se mide.
- **Medida:** bytes y piezas de código (nombres, signos y números), sin comentarios ni renglones vacíos, sumando programa y pruebas.
- **Regla:** si Xyn mide 50 % o menos que Python en las dos medidas, lo siguiente es probar con agentes. Si no, **este camino se descarta**.
