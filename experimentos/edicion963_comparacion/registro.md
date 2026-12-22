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

# Resultado

| | Xyn (x1, x2, x3) | Python (p1, p2, p3) |
|---|---|---|
| Casos graves que fallan, dos rondas (232) | 0, 0, 0 | 0, 0, 0 |
| Casos no graves que fallan (130) | 1, 1, 1 | 0, 0, 0 |
| Tokens al terminar | 198 k, 204 k, 233 k | 139 k, 141 k, 140 k |
| Llamadas a herramientas | 28, 33, 31 | 10, 10, 11 |
| Minutos | 16, 18, 24 | 11, 23, 16 |
| Renglones de código, sin comentarios | 758, 677, 850 | 884, 901, 926 |
| Renglones de pruebas | 219, 428, 453 | 590, 1041, 515 |

**Con el criterio escrito antes de empezar: empate.** Ningún caso se quitó después de correrlos.

**Exploratorio 1, errores al azar** (60 por herramienta, `errores_al_azar.jsonl`). De los que no detuvo el compilador y cambian algo que se ve: en Xyn, las propiedades detienen 122 de 125; en Python, las pruebas detienen 123 de 123. El compilador de Xyn detuvo 8; mypy, 34 (28 hacían fallar un caso oculto). Uno de los tres que pasan en Xyn es grave.

**Exploratorio 2, lo que la especificación deja abierto** (`sondas.md`). Una fecha con puntos, `3.4.2026`, entra en las tres de Xyn como 3 de abril y se rechaza en las tres de Python. La regla 2 pide no adivinar. Ningún caso oculto lo probó, así que no cuenta arriba.
