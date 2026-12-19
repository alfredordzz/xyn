# Edición 9.26: los tres huecos que encontraron los retrotraductores

Los diez agentes que regresaron el punto de reorden a Xyn (ensayo 35) tropezaron en tres lugares:

1. `Vencido(..)` no compilaba dentro de `segun ... al`, aunque la guía dice que `Caso(..)` sirve en un `segun`. Ahora `Vigente(..)` y `Vencido(..)` valen ahí.
2. `es` no sabía abrir un dato con vigencia. Ahora `m.demanda al HOY es Vencido` da un `Bool`; se desarma en el mismo `si` sobre la edad que un `segun ... al` de dos ramas. No puede nombrar los datos: `es Vencido(d, x)` se rechaza y dice que para usarlos hay que abrir el dato.
3. `vale 30 dias` sí aceptaba una constante (`vale VIGENCIA dias`), pero la guía solo mostraba un número escrito, y los diez agentes escribieron el 30 a mano (cinco lo anotaron como un límite del lenguaje). Era un hueco de la guía, no del lenguaje.

Además, la guía aclara que un número escrito en la rama `Vencido`, como el `0`, no hereda el origen vencido: un agente tuvo que probarlo.

## Medida

Los diez `retro.xyn`, reescritos con `al ... es` en su función `vencida` y `Vencido(..)` donde no usan los datos (`aN_retro.xyn`): misma revisión fila por fila en los diez, 2 líneas menos en cada uno (20 en total), las propiedades de cada uno pasan.

Regresión: 272 programas con el mismo árbol. Alemán: `m.demanda am HOY ist Abgelaufen`, mismo árbol en la ida y la vuelta.
Propiedades: 2,113 de 224 programas, 0 diferencias.
