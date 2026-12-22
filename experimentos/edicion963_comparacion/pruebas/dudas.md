# Dudas: lo que la especificación deja abierto y no se probó

## Archivos

1. **Carga de la que no entra nada.** No dice si eso es una acción rechazada (deja aviso y no cuenta para Deshacer) o una carga hecha. No se prueba `aviso` ni un Deshacer justo después.
2. **Renglón malo de una tarima que ya estaba en la lista.** Si T-1 está en C1 y el archivo nuevo trae T-1 con error o repetida, no dice si T-1 sale (no entró) o se queda (sí viene).
3. **Archivo de tarimas donde solo vienen despachadas.** No dice si las ignoradas cuentan como "entró algún renglón". De eso depende que se vacíe o se conserve lo demás.
4. **Número con una sola lectura dentro de los límites.** `12.500` es 12.5 o 12500 (fuera de límites); un costo `1.500` es 1.5 o 1500. No dice si los límites sirven para decidir. Se probaron solo números con las dos lecturas dentro.
5. **Fecha con una lectura en el futuro.** `03/01/2027` el 5 de enero es 3 de enero o 1 de marzo. No dice si la futura se descarta. Se probaron solo fechas con las dos lecturas en el pasado.
6. **Pistas de otros renglones.** No dice si las demás fechas o decimales del archivo pueden resolver un dato ambiguo. En las pruebas de rechazo no hay otro renglón que dé esa pista. Sí se espera que `1,250` en un archivo con punto y coma sea ambiguo, porque la regla habla del número y no del separador.
7. **Otras formas de fecha.** `21/12/26`, `21-12-2026`, `21-dic-2026`, fecha con hora y número de serie de Excel.
8. **Otras formas de número.** `800 kg`, `$1.50`, `1E+03`, `1 234,5`, `+800`.
9. **Encabezados parecidos.** `PESO`, `peso`, ` Peso `, `Peso (kg)`, o una columna repetida.
10. **Claves y destinos parecidos.** `T-1`, `t-1` y `T-1` con espacios; `laredo` y `LAREDO`. No dice si son iguales.
11. **Destino que no es Laredo ni Saltillo,** en tarimas o en tarifas: no dice si entra.
12. **Renglones en blanco y primera línea `sep=;`.** No dice si el renglón en blanco se cuenta en `rechazos`. Solo se prueba que los demás entran.
13. **Celdas de menos o vacías de más.** `T-1,Laredo` puede ser un peso vacío o un renglón roto; `T-1,Laredo,800,` puede ser bueno.
14. **Renglón repetido de una tarima que además se ignoraría.** No dice si va en `rechazos`, en `ignoradas` o en las dos.
15. **Pesada o cotización más vieja que la que se tiene.** No cambia nada, pero no dice si se reporta. Solo se prueba el valor.

## Acciones

16. **Asignar al camión donde ya está.** No dice si se hace, se rechaza o cuenta para Deshacer, sobre todo con el camión lleno.
17. **Quitar una tarima que no tiene camión.** No dice si deja aviso.
18. **Deshacer después de Reiniciar.** No dice si Reiniciar se puede deshacer.
19. **`rechazos` e `ignoradas` después de Deshacer o Reiniciar.** No dice si regresan a los de antes.
20. **Pesadas de una tarima que salió de la lista y regresa.** No dice si se conservan. Solo se prueba que vuelve sin camión.
21. **Redondeo con medio centavo exacto.** No dice hacia dónde. No hay casos con empate.
22. **Pesar a mano una tarima ya despachada.** Se prueba que no cambia nada; no se prueba el aviso, porque la especificación solo dice que en archivos se ignora.
23. **Orden de `tarimas` en el resumen** cuando hay despachadas y una lista nueva. Se prueba una por una.

## Interpretaciones que sí se probaron, por si alguien las discute

- `12/12/2026` entra: las dos lecturas dan el mismo día. (caso "fecha 12/12 da el mismo dia")
- Una columna de más no impide leer el archivo. (caso "columna de mas no estorba")
- La marca invisible (BOM) del CSV UTF-8 de Excel no impide leer el encabezado. (caso "marca invisible al inicio")
- Un renglón con una celda de más y con contenido no entra: es una coma decimal sin comillas.
- Un destino sin costo y con cotización de más de 30 días da `SIN_TARIFA` y no `TARIFA_VENCIDA`.
- Deshacer en el inicio deja aviso.

Ninguna de estas seis se marca grave, salvo la celda de más: ahí entraría un peso o un costo cortado.

# Segunda ronda: dudas de cambio.md

24. **Camión vacío sin tarifa o con tarifa vencida.** R6 dice que sin tarifa el costo no se sabe; C3 dice que un camión vacío cuesta 0. Con tarifa vigente sí se prueba el 0.
25. **Encabezado que dice la unidad propia.** `Peso (lb)` en la báscula de libras o `Peso (kg)` en la de kilos. C1 solo rechaza la unidad de la otra, pero no dice que la propia se acepte.
26. **Tipo escrito parecido.** `Refrigerada`, `REFRIGERADA`, `refrigerado`, `seco` o con espacios.
27. **Encabezado `Mínimo` con acento.** La especificación lo escribe sin acento.
28. **Libras con una sola lectura dentro de los límites.** `1,500` lb es 1.5 lb (0.68 kg, fuera) o 1500 lb. Es la duda 4 aplicada a libras. Se usan `2,500` y `3.000`, que caben de las dos formas.
29. **Cambio de tipo con un renglón malo.** Si T-1 está en la lista y vuelve con un tipo ilegible, es la duda 2: no dice si sale o se queda.
30. **Mínimo con más de dos decimales.** No dice si el mínimo se redondea al cargarlo.

## Interpretaciones que sí se probaron en casos2.json

- Un `Tipo` vacío no entra (grave): la especificación dice qué celdas pueden venir vacías y esa no está.
- El peso en libras se guarda sin redondear (graves): solo se manda redondear el costo. Afecta "costo sin redondear el peso" y "sobrepeso por gramos en libras".
- Con `Minimo` pero sin `Costo`, el destino queda sin tarifa y el costo no se sabe (grave).
- Una tarifa nueva sin mínimo quita el mínimo anterior (grave).
- `12,500` y `50.000` en `Minimo` son ambiguos, porque las dos lecturas caben entre 0 y 50000 (grave).
- Un mínimo `1200,50` sin comillas deja una celda de más en ese renglón y no entra (grave). No es una columna desconocida: el encabezado está completo.
- Pasar de refrigerada a seca puede volver vigente una pesada vencida.
- Con sobrepeso, el costo se sigue calculando con el mínimo.
