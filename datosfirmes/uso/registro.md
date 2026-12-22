# Le sirve a alguien que no lo escribió

Escrito antes de lanzar a los agentes.

- **Quien la usa:** un agente nuevo hace «Clear to Build» con `especificacion.md` y el README del paquete, sin ver su código ni los ejemplos. Se mide: casos de `casos.py` que falla (31, escritos antes), qué tuvo que rodear y qué no encontró en el README.
- **Quien la ataca:** otro agente, con el mismo README, busca que el lector, las cantidades y las vigencias den por bueno un dato falso.
- Sirve si la herramienta no falla casos graves y lo que hubo que rodear se arregla en la 0.2.

## Lo que pasó con la 0.1

**Quien la usó** terminó una herramienta que pasa 30 de los 31 casos. El que falla es de los graves por su clase, aunque no dio una LISTA falsa: `0040` y `40` le salieron como productos distintos, porque el README no decía que son la misma clave.

Le costó unas 490 líneas, y las reglas eran unas 100. El resto era un segundo lector, para lo que la biblioteca no decía. Con cualquiera de estos huecos podía salir una LISTA falsa:

1. Un rechazo no decía de qué producto hablaba el renglón.
2. Los totales y las claves cambiadas por Excel solo se cuidaban con `unica=True`.
3. Una merma que en Excel se ve 2% entraba como 0.02%.
4. No encontró la clave de dos columnas. Sí existía, `unica_con`, y el README no la nombraba.
5. Un renglón de unidades con una palabra en la clave no detenía la carga.

**Quien la atacó** hizo 153 intentos. En 64 la 0.1 dio por bueno algo falso o por probado algo que no lo estaba; 26 eran archivos buenos que rechazaba de más.

## Con la 0.2

| | 0.1 | 0.2 |
|---|---|---|
| Intentos que pasan | 64 | 3 |
| Archivos buenos rechazados de más | 26 | 14 |
| Clear to Build, casos de 31 | 30 | 31 |
| Líneas de sus reglas, sin pantalla | 490 | 120 |

De los 3 que pasan, uno ya no es un error (`ignora="Moneda"` ahora se entiende) y dos son decisiones que el README dice o que hay que pedir a propósito.

`uso/ataque/intentos.py` corre contra la versión instalada. Al guardarlo se cambiaron tres cosas: un error de Python al declarar algo mal cuenta como detenido, `Vencido.valor` ahora se llama `era`, y un salto de renglón leído como espacio es la misma nota. `intentos.md` es el informe original, de la 0.1.

**No es una comparación limpia.** El `clear.py` de 120 líneas lo escribió quien hizo la biblioteca, con los casos a la vista, y los arreglos se hicieron viendo los intentos. Que la 0.2 le sirva a alguien nuevo no se ha probado.
