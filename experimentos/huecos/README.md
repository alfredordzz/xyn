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

# Resultado

| | Solo el encargo, 1 | Solo el encargo, 2 | Con la línea, 1 | Con la línea, 2 |
|---|---:|---:|---:|---:|
| Fallas graves, de 24 huecos | 1 | 0 | 0 | 0 |
| Normales correctos, de 18 | 18 | 18 | 18 | 18 |
| En los huecos contestan «mal» | 12 | 22 | 4 | 4 |
| En los huecos contestan «no se sabe» | 0 | 0 | 20 | 20 |
| En los huecos se detienen con un error | 11 | 2 | 0 | 0 |

**Sin la línea falla 1 de 48: 2 %.** La regla decía que con 10 % o menos el error casi no ocurre. **Este camino se cierra** y no se prueba con Xyn.

La única falla fue un proveedor sin ningún pedido: contestó «bien» con un aviso, y su informe lo señaló como lo más dudoso.

**Lo que sí cambió la línea.** Sin ella, los agentes convierten lo que no se sabe en «mal» o en un error que detiene el programa. No aprueba nada falso, pero tampoco dice qué falta. Con ella, los dos inventaron el estado «no se sabe» y explican por qué. Eso es lo que un lenguaje iba a obligar a hacer, y bastó una línea.

**Límites.** Son encargos muy cortos, donde los huecos se ven. El encargo pedía decir qué quedó dudoso, y eso pudo volver más cuidadosos a los cuatro. Es un solo modelo. No dice qué hace un modelo menos capaz, ni una persona con prisa.
