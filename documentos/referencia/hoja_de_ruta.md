# Hoja de ruta de Xyn después de la edición 9.17

Estos tres documentos orientan el desarrollo de Xyn. «La lengua común» está en `documentos/` (la v14 llega con el PR #2); los otros dos, en esta carpeta.

| Documento | Qué aporta a Xyn |
|---|---|
| «La lengua común» v14 | El diseño: por qué Xyn existe, las cinco fuerzas que hacen ganar a un lenguaje, el entorno y la trayectoria, y la bitácora de las ediciones 1 a 9.17 |
| «La inteligencia alien» v19 | El método: medida (verificar), rostro (un interlocutor que sabe decir que no) y deuda (de dónde viene lo que se usa). El nombre de Xyn viene de *xynós*, lo común en Heráclito |
| «De cero a agentes» v40 | El entorno: quién usaría Xyn y para qué. Un departamento de Supply Chain que trabaja con Excel, SAP, Access y SQL, y que delega trabajo en agentes |

Todos los datos de planta de los tres documentos son inventados.

## Lo que dicen juntos

1. **El entorno de Xyn son tablas, no tarjetas.** El libro dice que el trabajo diario de Supply Chain es el reporte semanal, los datos maestros y las bases que solo una persona entiende (secciones 12.4, 14.5 y 19.5). Las cuatro herramientas actuales son tableros y simulaciones; ninguna lee, agrupa ni cruza tablas.
2. **Delegar solo lo que se puede verificar, y verificar sin avisar.** «La inteligencia alien» advierte que el examinado puede saber que es examen. En Xyn, el mismo agente escribe el programa y sus propiedades; el gemelo de rines mostró tres defectos que ninguna propiedad veía.
3. **Un solo número, con supuestos escritos.** Es el primer principio del libro. El quechua marca en la gramática si un dato se vio, se oyó o se supone (capítulo de lenguas de la v14). Xyn podría marcar lo mismo en sus tipos: la deuda de cada número.
4. **Quitar cuellos de botella uno a uno.** Antes de agregar formas, medir dónde se atoran los agentes: la guía, los mensajes del verificador o las formas que faltan.

## Pasos propuestos, en orden

| Paso | Qué se hace | Cómo se mide |
|---|---|---|
| 1. Quinta herramienta: datos maestros | Un agente nuevo escribe, solo con la guía, una herramienta que lee una tabla inventada de materiales y proveedores, encuentra duplicados y campos vacíos, y agrupa los hallazgos por dueño | Lo que pide el agente (agrupar, ordenar por llave, cruzar tablas, leer CSV) y cuántas formas nuevas hacen falta |
| 2. Pruebas ocultas | Otro agente, que no ve el programa, escribe propiedades y una referencia a partir de la especificación | Defectos que las pruebas ocultas encuentran y las propias no |
| 3. Mensajes que dicen que no | Medir cuántos rechazos del verificador corrige un agente al primer intento y reescribir los que no se entienden | Intentos por error, antes y después |
| 4. La deuda de cada dato | Diseñar en papel un marcador de origen en los tipos (medido, reportado, supuesto) y probarlo en el pronóstico | Errores de mezcla que el verificador atrapa |
| 5. Xyn como herramienta de agentes | Que un agente pueda llamar al verificador e intérprete por JSON o MCP (capítulo 37 del libro) | Una tarea completa hecha por un agente sin intervención |

Cada paso sigue el método del repositorio: una rama y un pull request, regresión de árboles y propiedades sin cambios, y un ensayo corto en PDF.
