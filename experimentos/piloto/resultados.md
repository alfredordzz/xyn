# Resultados del piloto (ideas 5 y 6)

Nueve agentes escribieron el módulo de punto de reorden solo con la guía 9.20: seis sin restricción (q1 a q6, Queneau) y tres con una restricción cada uno (r1 sin `segun`, r2 sin recorridos, r3 sin `si`, Perec). Los nueve coinciden con la referencia en Python en los datos de la especificación y en 300 juegos de datos al azar. Medida: `python3 experimentos/medir_formas.py experimentos/piloto/programas/*.xyn`.

## Queneau: ¿una forma natural?

Formas distintas del núcleo de cada función (sin contratos, con nombres intermedios sustituidos y nombres locales normalizados), entre los seis agentes sin restricción:

| Función | Formas | Qué las separa |
|---|---|---|
| posicion, reorden | 1 | nada |
| cobertura | 3 | `demanda == 0` o `<= 0`; una función auxiliar para «sin demanda» |
| estado_de | 3 | las mismas dos decisiones; los seis usan `si / sino si / sino` con las mismas constantes |
| cantidad_a_pedir | 5 | qué hacer si falta una cantidad negativa o el lote es 0 |
| revision | 2 | ordenar las filas ya armadas o los materiales |
| resumen | 4 | contar sobre las filas, sobre los estados o con una función auxiliar |

Las diferencias vienen casi todas de casos que la especificación no decía (demanda negativa, lote 0, faltante negativo), no de la sintaxis. Con las formas completas, contratos incluidos, `cantidad_a_pedir` tiene 6 formas: cada agente eligió sus propios `requiere` y `asegura`.

## Perec: ¿qué es esencial?

| Restricción | Líneas | Funciones | Costo |
|---|---|---|---|
| Ninguna (promedio q1 a q6) | 200 | 14 | |
| Sin `segun` (r1) | 155 | 13 | Ninguno en este módulo: los estados son texto y las reglas son rangos |
| Sin `si` (r3) | 161 | 12 | Un rodeo (`primera(opciones, condiciones, defecto)`) que separa cada opción de su condición y puede perder una en silencio |
| Sin recorridos (r2) | 289 | 29 | Un ordenamiento por inserción de 25 líneas, 8 funciones solo para las propiedades y un error que la restricción provocó |

## Tropiezos que se repitieron

- `y` u `o` al final de una línea no la continúan: 5 de 9 agentes.
- Un nombre intermedio de una propiedad se calcula antes de que `o` descarte el caso: 4 de 9.
- Comparar flotantes con tolerancia escrita a mano: 6 de 9.
- `ultimos(xs, n)` con n negativo no está descrito en la guía: 5 de 9.
- `entre` no garantiza enteros, y no se puede poner rango a los campos de un registro.
