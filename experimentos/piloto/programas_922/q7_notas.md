# Notas: módulo de punto de reorden en Xyn

## Decisiones donde la especificación no era clara

1. **Lote de 0 o negativo.** La regla «redondeado hacia arriba al siguiente múltiplo del lote» divide entre el lote. La especificación no dice qué hacer con lote 0. Decidí que es un dato sin sentido y lo puse como contrato: `cantidad_a_pedir` lleva `requiere: m.lote > 0`, y `revision` y `resumen` llevan `requiere: todas([m.lote > 0 para m en ms])`. Las propiedades con materiales al azar descartan esos casos con `cuando`. Otra opción era pedir el faltante sin redondear, pero eso inventa una regla que la especificación no da.

2. **Demanda negativa.** No le puse contrato. Con demanda negativa, el punto de reorden es negativo y el estado casi siempre queda en «Bien», que no hace daño. Las propiedades de estado solo afirman algo para `demanda > 0`, y para `demanda == 0` la regla está en la especificación.

3. **El faltante.** En «Pedir ya» la posición es menor o igual al punto de reorden, así que «máximo − posición» es al menos demanda × 30, que es positivo. Aun así escribí `max(maximo(m) - posicion(m), 0)` para que la cantidad nunca sea negativa con datos raros. Agregué la función `maximo` (no está en la lista de la especificación, pero la regla tiene nombre propio).

4. **Redondeo al lote con flotantes.** `techo(falta / lote) * lote` puede quedar un poco abajo de `falta` por el redondeo de los flotantes. En `redondear_a_lote` revisé eso y subí un lote más si pasa, con `asegura: resultado >= falta`. No llegué a ver un caso que lo necesitara, pero la regla «cubrir el faltante» tenía que valer.

5. **Empate en la cobertura.** RF-102 (100 ÷ 6) y RF-105 (2500 ÷ 150) dan la misma cobertura, 16.67. Con flotantes las dos divisiones dan exactamente el mismo número (la división se redondea al flotante más cercano del mismo valor real), así que el desempate por clave funciona: RF-102 antes de RF-105. Lo dejé como propiedad fija. RF-107 y RF-112 empatan en 10 y RF-101 y RF-108 en 15.

6. **La cobertura no se redondea.** La fila guarda el número completo; redondear es cosa de quien lo muestre.

7. **Los conteos del resumen** son `Flotante` porque así lo pide el tipo `Resumen`; `largo` da un número y no hubo que convertir nada.

8. **Valores de la especificación calculados a mano** (los usé en las propiedades fijas): Pedir ya = RF-101 (250 pzas, 23 000), RF-102 (200, 12 200), RF-104 (110, 34 100), RF-107 (108, 44 280), RF-111 (130, 7 150); Vigilar = RF-110 y RF-112; Bien = los otros cinco. Valor total 120 730.

## Lo que me estorbó de Xyn

- **`para todo` en varias líneas.** Con seis variables con rango, la línea queda muy larga. La partí después de una coma:

      para todo i: Flotante entre 0 y 300, t: Flotante entre 0 y 300, d: Flotante entre 1 y 40,
                e: Flotante entre 1 y 20, s: Flotante entre 0 y 10, l: Flotante entre 1 y 60

  El verificador la rechazó («sangría inconsistente»). Tiene sentido según la guía: solo un paréntesis, corchete o llave abiertos o un operador al final continúan la línea, y una coma no es ninguna de ellas. Quedó en una línea de 160 caracteres. Hubiera sido útil poder partirla.

- **Igualdad de flotantes en las propiedades.** Varias reglas («la cantidad es múltiplo del lote», «la cobertura por la demanda da la posición», «el total es la suma») son exactas en los reales pero no con flotantes. Tuve que escribir una tolerancia propia, `p_cerca`, porque la guía no ofrece una comparación aproximada.

- **Pares consecutivos sin índices.** Para probar el orden usé `ultimos(filas, largo(filas) - 1)` y el recorrido a la par `para a, b en filas, siguientes`. Funciona, pero no es obvio a primera vista.

- **Un constructor posicional.** El registro `Material` tiene nueve campos, y escribir doce veces `Material { clave: ..., descripcion: ..., ... }` es largo. Hice una función auxiliar `mat(...)` para escribir los datos en una línea, igual que en la especificación.

## Llamadas a verificar.sh

1. **Llamada 1:** NO COMPILA, «línea 212: sangría inconsistente». Era el `para todo` partido después de una coma (ver arriba). Lo junté en una sola línea.
2. **Llamada 2:** compila, 17 de 18 propiedades. Falló «la cantidad es un múltiplo entero del lote», que estaba escrita como `piso(q / l) * l == q`. Contraejemplo: `i = 0, t = 213, d = 27, e = 18, s = 10, l = 57.01333401753628`. Con un lote no entero, `q / l` da un entero salvo un error de redondeo de los flotantes, y `piso` lo baja al entero anterior. El error estaba en la propiedad, no en el módulo. La cambié a `p_cerca(q / l, redondear(q / l, 0))`.
3. **Llamada 3:** compila (14 funciones), 18 de 18 propiedades pasan.
