# Notas: calibración de instrumentos en Xyn

Resultado: `calibracion/herramienta.xyn` compila sin errores ni avisos y pasa 43 de 43 propiedades.
Corridas de `./verificar.sh` sobre la herramienta: 2 (la primera sin propiedades, la segunda con las 43). Una corrida más del verificador sobre una copia mutada en /tmp (`cabe` con `<` en vez de `<=`) para ver que las propiedades atrapan el error de frontera: fallaron 7. Además usé `./xync revisar` 4 veces sobre copias en /tmp para contestar dudas (abajo) y `./xync explicar` 2 veces.

## Preguntas sobre la guía

1. **Cómo declarar mm y µm juntos.**
   Quería: guardar todo en mm y convertir los micrómetros.
   Busqué: «Unidades de medida» (`unidad mm, µm`, `unidad min = 60 s`).
   No quedó claro: si la conversión se declara sobre la unidad grande (`unidad mm = 1000 µm`) o sobre la chica, ni si después `como` sirve en los dos sentidos (de mm a µm y de µm a mm). El ejemplo de horas solo va de la grande a la chica; el de `2 µm como mm` (en «Datos que vencen») va al revés, pero sin decir que es la misma regla.
   Resolví: por analogía con `unidad h = 60 min`, declaré `unidad µm` y luego `unidad mm = 1000 µm`. Compiló y la propiedad fija comprueba los dos sentidos.

2. **XU06 nunca salió.**
   Quería: comprobar que la propiedad de la conversión era la que pedía el compilador.
   Busqué: «Unidades de medida» dice que sin la propiedad fija sale XU06 y que en una herramienta no deja compilar.
   No encontré: qué cuenta como esa propiedad. Probé con `xync revisar` una copia sin la propiedad «1 mm = 1000 µm» y otra sin esa ni las de tablas y tolerancias: las dos compilaron sin XU06. Tampoco salió en la primera corrida, cuando la herramienta no tenía ninguna propiedad (la guía dice «en un programa con propiedades», así que eso sí cuadra). Sospecho que el ancla del dictamen (`Apto(3 µm como mm, ...)`, que usa la misma conversión en la referencia) cuenta como prueba, aunque la guía dice que no debería.
   Resolví: lo rodeé; dejé la propiedad escrita a mano de todos modos. Queda sin contestar.

3. **¿Un número de una tabla necesita `como medido` al calibrar?**
   Quería: poner el error nuevo de la tabla del laboratorio con la fecha de hoy.
   Busqué: «Contar y regresar el día», punto «Fecha nueva necesita un dato nuevo».
   No quedó claro: la tabla da números escritos, que ya son `medido`; la guía dice que un número escrito vale como dato nuevo «en un registro nuevo», pero no dice qué pasa en un `con`.
   Resolví: escribí `e como medido`. Probé con `xync revisar` quitándolo: sale XV02 con un mensaje claro («una fecha nueva necesita un conteo nuevo, escrito ... como medido»). El mensaje sí ayudó.

4. **Qué origen lleva la tolerancia.**
   Quería: marcar la tolerancia, que es un dato de fábrica del instrumento, ni medido ni reportado por el laboratorio.
   Busqué: «De dónde viene un número»: solo hay `medido`, `reportado`, `supuesto` y `vencido`.
   No encontré: un origen para datos de especificación o de diseño.
   Resolví: la dejé sin marca (cuenta como `medido`) y en la pantalla dice «dato del instrumento». Adiviné.

5. **¿`casi_igual` dentro de un recorrido ancla?**
   Quería: anclar las tablas del laboratorio y de certificados, que tienen valores convertidos de µm (flotantes con redondeo).
   Busqué: «Propiedades» dice «`casi_igual`, que también ancla, uno por uno dentro de `todas([...])`».
   No quedó claro: si «uno por uno» quiere decir escrito a mano para cada elemento o si vale un recorrido `todas([casi_igual(a, b) para a, b en xs, [...]])`.
   Resolví: usé el recorrido y no salió XP01, pero ninguna referencia usa esas tablas como ingrediente, así que no sé si contaría como ancla.

6. **¿`es` se puede usar como nombre?**
   Quería: llamar `es` a una lista de estados en una propiedad.
   Busqué: «Palabras reservadas» (no está) y «Caso(..) y es».
   No quedó claro: `es` es operador pero no aparece entre las reservadas ni entre las contextuales.
   Resolví: escribí `es_` para no arriesgar. Luego probé con `xync revisar` y `es` sí compila como nombre. Dejé `es_`.

7. **¿`Tipo` (con mayúscula) choca con la palabra reservada `tipo`?**
   Quería: un tipo con casos `Tipo` (calibrador, micrómetro, indicador).
   Busqué: «Palabras reservadas».
   No encontré: si las reservadas distinguen mayúsculas.
   Resolví: probé con el compilador; compila.

8. **Nombre sin usar en un recorrido.**
   Quería: una lista de n eventos `AvanzarDia` para las propiedades.
   Busqué: «Listas».
   No encontré: si un recorrido puede no usar su nombre (`[AvanzarDia para k en rango(n)]`) o si hay que escribir `_`.
   Resolví: escribí `k`; compiló sin aviso.

9. **Unidad µm en un texto.**
   Quería: mostrar «3 µm» con `texto(redondear(v como µm, 3)) ++ " µm"`.
   Busqué: «Unidades de medida», punto sobre la unidad escrita en un texto.
   No quedó claro: la lista de nombres largos reconocidos no incluye µm ni mm; no sabía si el símbolo se reconoce tal cual ni si `redondear` después de `como` conserva la unidad para esa revisión.
   Resolví: probé; compiló. Con mm también.

10. **Días que quedan de un dato vencido.**
    Quería: mostrar en la tarjeta los días de vigencia que quedan, también para el vencido.
    Busqué: «Datos que vencen» (`Vencido(d, dias)` da los días que tiene).
    No quedó claro: si leer la fecha `calibrado` de un dato vencido, fuera del `segun ... al`, lleva alguna marca o pide `aunque vencido`.
    Resolví: calculé `VIGENCIA - (m.hoy - i.calibrado)` directo de la fecha; compiló sin aviso. No usé los `dias` de la rama `Vencido`.

11. **Formato de decimales.**
    Quería: «tolerancia 0.020 mm», como en el ejemplo de la especificación.
    Busqué: «Lo que no hay»: no hay formato con decimales fijos; `texto(0.020)` da «0.02».
    La guía sí lo contesta, pero choca con la especificación (ver abajo). Resolví: acepté «0.02 mm» y uso `redondear(x, 6)` para limpiar el ruido de los flotantes (por ejemplo, 0.003 + 0.002).

Mensajes de error que no ayudaron: ninguno. El único error que vi (XV02, en la prueba de la pregunta 3) decía qué escribir. El problema fue al revés: un aviso que esperaba (XU06) no salió.

## Preguntas sobre la especificación

1. **¿Deshacer deshace también Seleccionar?** «Deshacer el último cambio» no dice si elegir un instrumento es un cambio. Decidí que no: Deshacer regresa los datos y el día (Calibrar, Llegó certificado, Avanzar día, Avanzar semana); seleccionar no guarda foto. Calibrar o certificar sin efecto (sin selección o con clave sin tabla) tampoco guarda foto.
2. **¿Reiniciar se puede deshacer?** No lo dice. Reiniciar regresa a los datos iniciales con el historial vacío.
3. **«No pasa de la tolerancia»**: lo leí como `<=`. MIC-03 está justo en la frontera (3 + 2 = 5 µm, tolerancia 5 µm) y es APTO.
4. **Día 90 exacto**: «no han pasado más de 90 días» quiere decir que el día calibrado + 90 todavía está vigente (coincide con `vale 90 dias` de la guía). CAL-02, calibrado el día -80, es apto el día 10 y vencido el 11.
5. **Ejemplo «0.020 mm»**: Xyn no tiene decimales fijos, así que la pantalla dice «tolerancia 0.02 mm».
6. **Signo del error**: el error medido puede ser negativo (-0.008 mm). La regla usa su valor absoluto; la cuenta del detalle muestra el valor absoluto («error 0.008 mm + ...»), sin el signo.
7. **Llegó certificado cuando ya había incertidumbre**: reemplaza con el valor de la tabla. En mis tablas los instrumentos con certificado repiten su valor, salvo IND-02 (que no tenía).
8. **Días de vigencia de un vencido**: no dice qué mostrar. Muestro «vencida hace N días».
9. **Calibrar un instrumento sin certificado**: lo calibra y sigue SIN CERTIFICADO, porque calibrar no cambia la incertidumbre.
10. **Celdas**: la especificación no dice cuántos instrumentos hay en cada celda. Puse 3 en Torneado, 2 en Rectificado y 3 en Inspección final.

## Datos inventados (día 1)

| Clave | Tipo | Celda | Tolerancia | Error | Calibrado | Incertidumbre | Estado | Quedan |
|---|---|---|---|---|---|---|---|---|
| CAL-01 | calibrador | Torneado | 0.020 mm | 0.012 mm | -10 | 0.005 mm | APTO (0.017) | 79 |
| CAL-02 | calibrador | Torneado | 0.020 mm | -0.008 mm | -80 | 0.004 mm | APTO (0.012) | 9 |
| MIC-03 | micrómetro | Torneado | 5 µm | 3 µm | -60 | 2 µm | APTO (5, frontera) | 29 |
| MIC-01 | micrómetro | Rectificado | 4 µm | 2 µm | -30 | 1 µm | APTO (3) | 59 |
| MIC-02 | micrómetro | Rectificado | 3 µm | -1 µm | -5 | 1 µm | APTO (2) | 84 |
| IND-01 | indicador | Inspección final | 0.010 mm | 0.004 mm | -95 | 0.002 mm | VENCIDO | -6 |
| IND-02 | indicador | Inspección final | 0.010 mm | 0.003 mm | -20 | falta | SIN CERTIFICADO | 69 |
| CAL-03 | calibrador | Inspección final | 0.020 mm | 0.018 mm | -40 | 0.006 mm | RETIRAR (0.024) | 49 |
