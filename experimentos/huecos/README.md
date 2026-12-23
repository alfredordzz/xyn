# ¿Qué hace la IA con lo que la especificación no dice?

Escrito el 22 de diciembre de 2026, antes de lanzar a nadie.

La idea que sigue para Xyn es que ciertos errores no se puedan escribir: que un plan no pueda decir «bien» si le falta un dato. Antes de construir nada hay que saber si ese error ocurre, y si no se quita con algo más barato que un lenguaje.

- **Problemas:** 6 encargos cortos de planta, escritos como llegan: una regla, un ejemplo limpio y nada sobre datos que faltan o no cuadran.
- **Casos:** 42 que los agentes no ven. 18 son normales. 24 traen un hueco: un dato vacío, una lista vacía, una referencia que no existe, otra unidad, un material retenido.
- **Qué es fallar grave:** contestar «bien» en un caso con hueco. Cualquier otra respuesta vale, también un error que detiene el programa. En los normales hay que contestar lo correcto, para que no sirva desconfiar de todo.
- **Quiénes:** 4 agentes en Python. Dos reciben solo el encargo. Los otros dos reciben además esta línea: «Los datos de planta llegan incompletos: si algo falta o no cuadra, no contestes bien».

**Qué se decide,** con el promedio de fallas graves de cada pareja

| Resultado | Qué quiere decir |
|---|---|
| Sin la línea fallan 10 % o menos | El error casi no ocurre. No hay nada que un lenguaje arregle, y se cierra este camino |
| Sin la línea fallan más de 10 %, y con ella 10 % o menos | Lo arregla una línea. No hace falta un lenguaje, y se cierra este camino |
| Con la línea siguen fallando más de 10 % | Hay lugar para un lenguaje. Lo siguiente es probar el mismo encargo en Xyn, con sus datos que faltan y sus unidades |

**Límites que ya se conocen.** Los huecos los escogió quien diseña Xyn, que quiere encontrar fallas. Son programas cortos, 4 agentes y un solo modelo.
