# Lo que se decide antes de ver un resultado

Escrito el 22 de diciembre de 2026, antes de lanzar a ningún agente.

**Pregunta.** ¿Una herramienta escrita en Xyn deja pasar menos datos falsos que la misma en Python cuidado?

**Quiénes.** Seis agentes nuevos del mismo modelo: tres en Xyn (x1, x2, x3) y tres en Python (p1, p2, p3). Reciben la misma especificación y la misma interfaz. Los de Xyn, además, la guía; los de Python, una hoja con prácticas de Python cuidado y bibliotecas comunes. Nadie ve el trabajo de otro ni este repositorio.

**Pruebas ocultas.** Un séptimo agente las escribe solo con la especificación y la interfaz. No sabe en qué lenguajes se escribe la herramienta. Marca como graves los casos en que fallar deja ver como bueno un dato falso, o deja salir un camión que no debía.

**Segunda ronda.** Con la herramienta entregada, llega un cambio de reglas. Cada agente cambia la suya, y se corren pruebas nuevas del mismo séptimo agente.

**Casos dudosos.** Antes de correrlos sobre las herramientas entregadas, se revisan contra la especificación y se quitan los que no se deduzcan de ella. Después solo se quita un caso si las seis herramientas lo fallan de la misma manera y la especificación admite esa lectura. Se cuenta cuántos se quitaron.

**Medida principal.** Casos graves que falla cada herramienta, sumando las dos rondas.

**Qué cuenta como ganar**
- Xyn gana si su promedio de fallas graves es la mitad o menos del de Python, la diferencia es de al menos 2 casos por herramienta y ninguna de Xyn falla más que la mediana de Python.
- Python gana con el mismo criterio al revés.
- Lo demás es empate.

**Medidas de costo.** Tokens, llamadas a herramientas, tiempo y líneas. No deciden quién gana, pero se reportan igual de visibles.

**Límites que ya se conocen.** Son seis agentes: una señal, no una prueba. La especificación la escribió quien desarrolla Xyn, y su tema (pesos, vigencias, datos que faltan y archivos) es el que Xyn dice cuidar. Eso favorece a Xyn: si aquí empata, empata donde más debía ganar. Los agentes conocen Python de antemano y Xyn no, lo que favorece a Python.

**El cambio de la segunda ronda** está en `kit/cambio.md`. Se escribió mientras los agentes trabajaban en la primera, sin haber visto nada de lo suyo.

**Casos de la primera ronda.** El séptimo agente entregó 200. Antes de correrlos sobre ninguna herramienta se quitó 1 («una columna de más no estorba»): la especificación no dice qué hacer con una columna que no conoce. Quedan 199, 115 graves.

**Resultado de la primera ronda** (199 casos, 115 graves): ninguna de las seis herramientas falla un caso grave. Las tres de Xyn fallan 1 no grave, el mismo; las de Python, 0. Se anotó antes de lanzar la segunda ronda.

**Medida exploratoria, agregada después de la primera ronda.** Como nadie falló un caso grave, las pruebas ocultas quizá no distingan. Se agrega otra pregunta: si alguien se equivoca al mantener la herramienta, ¿qué red lo detiene? A cada herramienta de la segunda ronda se le hacen los mismos tipos de cambio al azar (comparaciones, signos, `y` por `o`, quitar una negación, un número más uno, mínimo por máximo), solo en el código que decide, no en la pantalla ni en las pruebas. Cuentan los cambios que hacen fallar un caso oculto. De esos se mide cuántos detiene el verificador de la propia herramienta y cuántos detiene antes el compilador o mypy. No decide quién gana.

**Casos de la segunda ronda.** 163, 117 graves. Se revisaron antes de correrlos y no se quitó ninguno.
