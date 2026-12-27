# Simulación 2: sacar una refaccionaria de BASIC

Refacciones El Pino no existe. Su programa, `basic/CORTE.BAS`, es como los que hacía un sobrino en los ochenta: cada semana aplica entradas y ventas, calcula el costo promedio, dice qué pedir y avisa qué producto está parado. `corte.ts` hace lo mismo en TypeScript.

## Correrla
```
node prueba.ts --rapida
```
Compara TypeScript contra lo que dejó BASIC. Necesita Node 22.18 o más nuevo. Para correr también el BASIC original: `pip install pcbasic` y `node prueba.ts` en Linux, Mac o WSL. Tarda un minuto o dos.

## Lo que se encontró
| Regla heredada | Qué pasa | Quién decide |
|---|---|---|
| Descuento pegado | Todas las variables son globales y nadie borra el descuento. Después de una venta grande, los clientes que siguen también lo reciben | Dirección y Ventas |
| Existencia que no cabe | Un entero llega a 32,767. Al pasarse, BASIC marca error, pero `ON ERROR ... RESUME NEXT` lo tapa: la mercancía entra al almacén y no al sistema | Almacén |
| Fechas como texto | `01-02-27` es menor que `10-04-26` si se compara letra por letra. En enero, lo vendido ayer sale como parado | Almacén |
| Cajas redondeadas | Si faltan 1.4 cajas, pide una | Compras |
| Siete dígitos | El total de ventas pierde centavos. El del IVA también | Contabilidad |

## Lo que enseñó, aparte de los errores
Copiar un programa es copiar también su lenguaje. Dos cosas no estaban escritas en ninguna línea:
- `INPUT` lee `1234.57` con siete dígitos aunque la variable guarde dieciséis.
- `PRINT USING` redondea dos veces, así que 589,311.125 sale como 589,311.20.

## Lo que esta simulación no tiene
Es un solo programa. Corre en PC-BASIC, un emulador, y no en una computadora de 1985: en los centavos de los totales, la máquina real podría diferir. En un caso real se compara contra los reportes impresos que guarde la empresa.
