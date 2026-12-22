# Cómo se escribe en Xyn

La herramienta es `herramienta.xyn`, con sus propiedades en el mismo archivo. `guia.md` es la guía del lenguaje y lo único que necesitas leer de él.

- Es una herramienta en registro de producción, con números flotantes y bloque `anfitrion`.
- Una propiedad por cada regla del negocio, también recorriendo la herramienta con eventos al azar, y casos a mano con el número calculado aparte.

`./verificar.sh` compila y corre las propiedades. `python3 xyn/xync explicar CODIGO` explica un error.
