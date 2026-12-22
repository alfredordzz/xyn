# Cómo se escribe en Python

El módulo es `herramienta.py`, y sus pruebas, `test_herramienta.py`. Python 3.13. Puedes usar la biblioteca estándar y lo que está instalado: `pandas`, `pydantic`, `pint`, `hypothesis`, `pytest`.

Es Python cuidado, no un borrador:

- `mypy --strict herramienta.py` sin errores. Clases de datos congeladas, `match` con `assert_never`, enumeraciones o uniones en lugar de textos sueltos.
- Lo que puede no saberse es `None` o un tipo propio, nunca un cero.
- Un tipo distinto (`NewType` o clase) para cada unidad y para lo que no se debe mezclar: kg y pesos, declarado y pesado.
- Un dato que vence se lee por una función que recibe el día de hoy.
- El lector de archivos valida cada celda y dice qué rechazó.
- Una propiedad con `hypothesis` por cada regla del negocio, también recorriendo la herramienta con eventos al azar, y casos a mano con el número calculado aparte.

`./verificar.sh` corre mypy y las pruebas.
