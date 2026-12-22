# Mandar cuadrillas de mantenimiento a servicios

Cada cuadrilla puede atender a lo más un servicio y cada servicio recibe a lo más una cuadrilla. Se quiere recorrer lo menos posible atendiendo tantos servicios como se pueda.

## Reglas
1. Se conoce la distancia de ida entre cada cuadrilla y cada servicio. null quiere decir que esa cuadrilla no puede atender ese servicio.
2. Primero se atiende el **mayor número posible** de servicios. Entre las formas de lograrlo, se escoge la de menor distancia total.
3. La distancia total cuenta los viajes: distancia de ida × `viajes` por cada servicio atendido.
4. `sin_atender` es el número de servicios que se quedan sin cuadrilla.
5. `completo` es verdadero si no queda ningún servicio sin atender.

Puede haber varias asignaciones con la misma distancia; por eso no se piden los nombres.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `distancias` (lista de renglones, uno por cuadrilla; cada renglón tiene un número ≥ 0 (km de ida) o null por servicio), `servicios` (entero ≥ 0, número de servicios: el largo de cada renglón), `viajes` (entero ≥ 1, veces que se recorre la distancia; ida y vuelta es 2).

Salida: `atendidos` (entero), `sin_atender` (entero), `distancia_total` (número, km), `completo` (booleano).
