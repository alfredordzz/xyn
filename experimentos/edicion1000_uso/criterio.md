# Un lenguaje definido por su uso: lo que se decide antes de empezar

Escrito el 22 de diciembre de 2026, antes de juntar ningún problema.

**Teoría.** Un lenguaje de dominio debe salir de su uso: una palabra entra porque los problemas del dominio la piden, no porque a quien lo diseña le parezca buena.

**Pregunta.** Con un vocabulario sacado de 20 problemas de planeación industrial, ¿un agente resuelve otros 10, que nadie usó para diseñarlo, con la mitad del costo que en Python y sin fallar más?

## 1. Los problemas

Treinta, de planeación y control de la producción y de inventarios. Los junta un agente que no participa en el diseño.

- Salen de fuentes públicas que no son de este proyecto: libros abiertos, notas de cursos, bibliotecas de casos, documentación y artículos. Al menos 10 fuentes, y no más de 4 problemas de una misma.
- Cubren al menos 10 familias, y ninguna pasa de 4 problemas. Una familia es un tipo de decisión: explosión de materiales, tamaño de lote, inventario de seguridad, capacidad, secuencia, balanceo de línea...
- Se escriben de nuevo con palabras propias y se cita la fuente. No se copia texto.
- Cada uno trae una especificación, una referencia que da la respuesta publicada, y al menos 8 casos con su respuesta. Un caso es grave si fallarlo hace ver como bueno un plan que no lo es.
- Un problema no se escoge ni se descarta por lo fácil que sería en Xyn. El agente no recibe la guía de Xyn.

**El reparto.** Se ordenan por familia y nombre, se parten en 10 grupos de 3, y de cada grupo se saca uno al azar para los ocultos. La semilla es el identificador del commit que guarda este archivo.

**Los ocultos.** Se cifran sin que quien diseña los vea. En el repositorio quedan el archivo cifrado y su huella SHA-256. La llave la guarda Alfredo y se usa hasta que el vocabulario esté congelado.

## 2. Cómo entra una palabra

Una palabra entra al vocabulario si cumple las dos:

1. La piden al menos 3 de los 20 problemas, de al menos 2 fuentes.
2. En esos problemas quita al menos 30 % de los renglones de reglas, o evita un resultado falso que de verdad ocurrió al resolverlos sin ella.

Sale si, al terminar, ninguno de los 20 la usa. Si dos palabras hacen lo mismo, queda la que usen más problemas. Cada palabra se anota con los problemas que la pidieron. El motor detrás de una palabra puede usar cualquier biblioteca, igual que Python.

**Revisión a la mitad.** Se diseña primero con 15 problemas y se mide cuántos de los otros 5 se resuelven sin palabras nuevas. Si son menos de 3, el vocabulario no generaliza: se para y se escribe por qué, sin abrir los ocultos.

## 3. La comparación final

El vocabulario, el motor y la guía se congelan en un commit. Después se abren los 10 ocultos, y ya no se cambia nada.

- **Con qué:** Xyn con su vocabulario y su guía, contra Python con `datosfirmes` y cualquier biblioteca pública, incluidas las de planeación y optimización.
- **Quiénes:** 8 agentes nuevos del mismo modelo, 4 por lado. Los 10 problemas se parten en dos tandas de 5 y cada tanda la hacen 2 agentes de cada lado.
- **Qué reciben:** la especificación y la interfaz de cada problema, sin los casos. Los de Python no reciben guía de Python, pero sí la hoja del paquete.

**Medidas principales**
1. Tokens totales de cada lado, contando la lectura de la guía. Leerla es parte del costo de usar un lenguaje nuevo.
2. Casos graves que fallan.

**Qué cuenta como ganar**

| Resultado | Condición |
|---|---|
| **Gana Xyn** | Usa 50 % o menos de los tokens de Python, en total y no más de 65 % en ninguna de las dos tandas, y no falla más casos graves |
| **Sirve, pero no gana** | Usa entre 50 % y 80 %, y no falla más casos graves |
| **No se sostiene** | Lo demás. A los agentes les basta una buena biblioteca |

**También se reporta, sin decidir:** tokens sin contar la guía, casos no graves, renglones, tiempo, y cuántos de los 10 se resolvieron solo con palabras del vocabulario, cuáles necesitaron el núcleo general y cuáles no se pudieron.

## 4. Límites que ya se conocen

- Quien diseña el vocabulario es el mismo modelo que lo va a usar. Un resultado bueno no dice que le sirva a una persona ni a otro modelo.
- Los agentes ya conocen Python y sus bibliotecas; Xyn lo aprenden en el momento. Eso favorece a Python, y así es en la vida real.
- Los problemas de libro son más limpios que los de una planta: traen los datos completos. No miden archivos sucios.
- Quien diseña conoce la planeación en general, y puede adivinar familias que estén entre los ocultos. Por eso cada palabra debe citar los problemas que la pidieron.
- Diez problemas y ocho agentes dan una señal, no una prueba.
- Si gana, falta repetirlo en otro dominio, finanzas, para decir que el método sirve y no solo este vocabulario.
