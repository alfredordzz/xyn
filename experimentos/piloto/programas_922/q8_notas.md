# Notas: módulo de punto de reorden en Xyn

## Decisiones donde la especificación no era clara

1. **Demanda negativa.** La especificación no dice qué hacer con ella. Con `demanda: -1` e inventario 0, la posición (0) queda bajo el punto de reorden (0), el estado sale «Pedir ya», el máximo es -30 y la cantidad sale -30. Eso rompía mi `asegura: resultado >= 0`. Decidí que una demanda negativa no tiene sentido y la dejé fuera con un contrato: `requiere: m.lote > 0 y m.demanda >= 0` en `cantidad_a_pedir` y `fila_de`, y `requiere: todas([m.lote > 0 y m.demanda >= 0 para m en ms])` en `revision` y `resumen`. `posicion`, `reorden`, `cobertura` y `estado_de` no llevan contrato y aceptan cualquier material.
2. **Lote 0 o negativo.** No se puede redondear a un múltiplo de 0, así que exigí `lote > 0` en el mismo contrato. Por eso el contrato llega hasta `revision` y `resumen`, aunque un material sin demanda nunca pide nada.
3. **«Redondeado hacia arriba al siguiente múltiplo del lote».** Lo tomé como `techo(falta / lote) * lote`. Si lo que falta ya es múltiplo exacto, se queda igual y no sube otro lote. Ejemplo: a RF-101 le faltan 250 con lote 50, y pide 250, no 300.
4. **Valor del pedido.** Para los estados que no son «Pedir ya» queda en 0, porque la cantidad es 0.
5. **Orden de `revision`.** Usé `por cobertura(m), m.clave`, que compara las claves por código de carácter. Con los datos base hay tres empates de cobertura (10: RF-107/RF-112; 15: RF-101/RF-108; 16.67: RF-102/RF-105). En flotante 100/6 y 2500/150 dan el mismo número, así que el empate de RF-102 y RF-105 se resuelve por clave.
6. **Conteos de `Resumen`.** Son `Flotante` porque la especificación lo pide. `largo` devuelve un número y en un módulo flotante ya es `Flotante`, así que no hizo falta convertir nada.
7. **Funciones auxiliares** que no están en la especificación: `mat` (construye un `Material` por posición, para que la tabla se lea como en la especificación), `maximo`, `fila_de` y `contar`. También agregué tres constantes: `COBERTURA_SIN_DEMANDA = 999`, `DIAS_MAXIMO = 30` y `DIAS_VIGILAR = 7`.

Resultados con los datos base: 5 materiales en «Pedir ya» (RF-104 110 pzs, RF-107 108, RF-101 250, RF-102 200, RF-111 130), 2 en «Vigilar» (RF-110, RF-112) y 5 en «Bien». El valor total es 120,730 pesos.

## Lo que estorbó de Xyn

- **Un `si ... entonces ... sino` de una línea no se puede partir fuera de paréntesis.** Escribí:
  ```
  esperado = si p <= pr entonces "Pedir ya"
             sino si p <= pr + m.demanda * 7 entonces "Vigilar"
             sino "Bien"
  ```
  El verificador respondió «un «si» de una línea necesita «sino»». La guía solo dice que una línea sigue en la siguiente si termina en un operador o si hay un paréntesis abierto, y `"Pedir ya"` no es ninguna de las dos cosas. Lo dejé en una sola línea larga. Encerrarlo entre paréntesis también habría funcionado.
- **Los rangos (`entre`) solo sirven para números sueltos, no para los campos de un registro.** Para quedarme con materiales razonables tuve que usar `cuando` con condiciones largas (`cuando m.lote > 0 y m.demanda > 0 y estado_de(m) == "Pedir ya"`). En el primer borrador puse por error `Material entre 0 y 0`, y lo quité antes de verificar.
- **Flotantes en una propiedad de múltiplos.** Comprobar «la cantidad es múltiplo del lote» con `q / lote == piso(q / lote)` falla con lotes no enteros: lote 1.8 da 37.8 / 1.8 = 21.000000000000004. Con números grandes (demanda 4897.4, seguridad 34101, lote 0.01) también falla una tolerancia absoluta. Terminé con una tolerancia relativa (`0.000001 * max(1, ...)`). La especificación obliga a usar `Flotante`, así que no pude usar `Decimal`, que habría sido exacto.
- **No hay `reversa`.** Para probar el desempate con la lista al revés usé `[m para m, k en materiales_base() por -k]`. Funciona, pero se lee como un truco.
- **El verificador escoge valores al azar distintos en cada corrida.** La misma propiedad pasó en una corrida y falló en la siguiente (llamada 6) porque salió otro contraejemplo. Por eso corrí la versión final tres veces.
- **Los cambios en fronteras raras no los detectan las propiedades al azar.** Cambiar `DIAS_VIGILAR` de 7 a 8 lo detectaron solo los casos fijos, no la propiedad general de fronteras. Quitar el desempate por clave no lo detectó nada hasta que agregué un caso fijo con la lista al revés. Por eso agregué dos propiedades fijas: la frontera de «Vigilar» en RF-110 y el desempate con la lista al revés.

## Llamadas a verificar.sh

1. **`salida/modulo.xyn`: NO COMPILA**, línea 178: «un «si» de una línea necesita «sino»». Era el `si ... entonces` partido en tres líneas. Lo junté en una.
2. **`salida/modulo.xyn`: compila, 13 de 17.** Fallaron cuatro:
   - «la cantidad es múltiplo del lote…»: el contraejemplo tenía lote 1.8 y 37.8 / 1.8 no dio un entero exacto. Era un problema de flotantes en la propiedad, no de la regla.
   - «revisión: una fila por material…», «revisión: cada fila trae…» y «resumen: los conteos…»: el contraejemplo `demanda: -1` hacía que `cantidad_a_pedir` diera -30, lo que rompía su `asegura: resultado >= 0`. Agregué `m.demanda >= 0` a los `requiere` y a los `cuando`, y una tolerancia en la propiedad del lote.
3. **`salida/modulo.xyn`: 17 de 17.**
4. **Mutante (copia temporal, `DIAS_VIGILAR = 8`): 15 de 17.** Fallaron solo los casos fijos de estados y de resumen. Era lo esperado; sirvió para ver qué atrapa cada propiedad.
5. **Mutante (sin desempate por clave): 17 de 17.** Ninguna propiedad lo atrapó. Agregué la propiedad de la lista al revés y la de la frontera de «Vigilar».
6. **`salida/modulo.xyn`: 18 de 19.** Falló «la cantidad es múltiplo del lote…» con demanda 4897.4, seguridad 34101 y lote 0.01: la tolerancia absoluta no basta para números grandes. Cambié a una tolerancia relativa.
7. **Mutante (`DIAS_VIGILAR = 8`): 15 de 19.** Ahora también lo atrapa «frontera de Vigilar». La cuarta falla fue la misma de la tolerancia de la llamada 6, que todavía no corregía.
8. **Mutante (sin desempate): 17 de 19.** Ahora lo atrapa «empates de cobertura… al revés». La otra falla fue otra vez la de la tolerancia.
9, 10 y 11. **`salida/modulo.xyn`: 19 de 19 en las tres corridas.**
