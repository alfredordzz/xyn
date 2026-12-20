# Lo que se pide

`entrada/herramienta.xyn` es una herramienta escrita en una edición vieja de Xyn; `especificacion.md` dice qué hace. La guía actual (`guia_xyn.md`, edición 9.36) agregó reglas que esta herramienta todavía no usa: unidades de medida y fechas («Unidades de medida», «Fechas y duraciones»), datos que vencen («Datos que vencen»), de dónde viene un número («De dónde viene un número») y, si tiene interfaz, quién cuenta y quién regresa el día («Quién cuenta y quién regresa el día»).

Lleva esas reglas a la herramienta, editando `salida/herramienta.xyn`:

- Usa las que de verdad le sirven y explica en las notas por qué usaste o no cada una. No hace falta forzar una regla que no tiene sentido aquí, pero sí pensar dónde estaría el riesgo real en planta.
- Pon unidades en los campos de datos, las constantes de negocio y las funciones que calculan cantidades, tiempos o fechas.
- Marca el origen de los números que vienen de fuera o que alguien usa para decidir, y la vigencia de los datos que envejecen.
- No cambies lo que hace la herramienta con sus datos de ejemplo: todas las propiedades que ya tiene deben seguir pasando, y puedes agregar más. Si al poner las reglas aparece un error de verdad, arréglalo y explica por qué era un error.
- `interfaz.md` lista los tipos y funciones que usan unas pruebas escritas aparte: no cambies sus nombres, parámetros ni lo que devuelven (puedes agregarles unidades u origen).
## Reglas para trabajar

- Lee solo los archivos de tu carpeta (`guia_xyn.md`, este pedido y los demás que estén ahí). No abras /home/claude/repo_xyn ni las carpetas de otros agentes.
- Verifica con `./verificar.sh salida/herramienta.xyn` desde tu carpeta: dice si compila y cuántas propiedades pasan.
- Todos los datos son inventados. No uses nombres de empresas reales. No uses el guion largo (—).
- Si algo de la guía no alcanza o confunde, no lo rodees en silencio: anótalo en `salida/notas.md`.
- Escribe al menos 10 trampas en `borrador/trampa_*.xyn`: cambios que un programador podría hacer de verdad y que las reglas nuevas deberían atrapar (mezclar unidades o fechas, usar un dato vencido o reportado donde va uno medido, contar o regresar el día desde un evento que no debe). Para cada una anota en las notas si no compila, si la atrapa una propiedad o si pasa.
- `salida/notas.md`: qué hiciste y por qué, los errores reales que encontraste, la tabla de trampas y lo que la guía no alcanzó.
