# Notas

## Lo que la especificación deja abierto y cómo se decidió

**Lectura**

- `1,234` y `1.234` no entran, aunque una de las dos lecturas quede fuera de los límites. `0,750`, `1,234.5` y `1234,567` solo se leen de una manera y sí entran.
- Una fecha como `05/01/2027` no entra, aunque otros renglones del archivo aclaren el orden. `12/12/2026` sí. El año debe tener cuatro cifras: `21/12/26` no entra. Tampoco un número de serie de Excel (`46377`), porque Excel usa dos calendarios.
- Una celda con unidad o signo (`500 kg`, `$5`, `1.2E+03`) no entra.
- `Peso (kg)` y `Costo (pesos/kg)` se aceptan. Cualquier otra cosa junto a `Peso` o `Costo` detiene el archivo, incluido `$`, que puede ser dólares. También lo detiene una columna `Unidad` o `Moneda`.
- Un renglón con más o menos celdas que el encabezado no entra: `T1,Laredo,1,5` sin comillas se leería como 1 kg. Celdas vacías de más al final se perdonan.
- Un error de Excel detiene el renglón aunque esté en una columna que no se usa.
- Un renglón en blanco se salta. Uno con solo separadores (`,,`) se rechaza y se dice.
- Una repetición cuenta aunque el otro renglón esté mal, y sin distinguir mayúsculas.
- Los destinos no distinguen mayúsculas: `LAREDO` como destino aparte dejaría viva la tarifa vieja. Las claves de tarima sí: `t1` en la báscula se ignora y se dice.
- Un destino al que no va ningún camión se acepta; la pantalla lo señala en las tarifas.

**Reglas**

- Al recargar tarimas, una cuyo renglón se rechazó sale de la lista, igual que si no viniera. La pantalla dice cuáles salieron. Si vuelve después, vuelve sin pesada.
- Si todas las tarimas del archivo ya salieron, el archivo sí se cargó: las demás salen de la lista.
- Una carga de la que no entra nada deja aviso y sus rechazos, y no cuenta para deshacer. Una con todo ignorado sí cuenta.
- Asignar una tarima al camión donde ya está se rechaza: no cambia nada.
- Reiniciar se puede deshacer. Deshacer regresa también los rechazos de la carga anterior.
- Medio centavo sube.
- Un camión vacío con tarifa vigente cuesta 0; sin tarifa, no se sabe.
- La fecha contra hoy se revisa al leer y otra vez al cargar, porque entre las dos se puede deshacer un día.

## Lo que costó trabajo

- `NewType` no guarda la unidad: sumar dos `Kg` da `Fraction` y hay que envolver otra vez. Tampoco impide multiplicar kilos por kilos.
- Se usó `Fraction` y no `float`, para que el sobrepeso justo y el medio centavo no dependan del redondeo binario. Una captura a mano llega como `float` y se convierte por su texto.
- `csv` no distingue `"Tarima";"Peso"` partido por comas de un archivo roto: el lector rechazaba archivos buenos entre comillas hasta que una prueba lo mostró.
- El primer recorrido al azar pasaba sin despachar ningún camión. Ahora la prueba cuenta los despachos y falla si son pocos.
- `mypy` revisa que `actualizar` cubra todos los eventos, pero no que cada regla tenga su prueba. Eso se comprobó cambiando reglas a propósito.

## Cambio de reglas (cambio.md)

- **C1.** Se convierte a kg al leer, con la fracción exacta, y los límites se revisan después de convertir. En el archivo de libras, `Peso` a secas son libras. Un archivo en libras sin unidad en el encabezado, cargado como si fuera de kg, no se puede detectar.
- **C2.** `Tipo` acepta mayúsculas. Vacío o con otra palabra, el renglón no entra: no se supone que es seca.
- **C3.** Un camión vacío cuesta 0 si su tarifa está vigente. Sin tarifa o vencida sigue sin saberse, como pide R6. Sin costo por kg o sin peso, el mínimo no basta para saber el costo.
- El mínimo va con su cotización: una más nueva con `Minimo` vacío quita el anterior. `Mínimo` con acento es la misma columna. `Minimo (USD)` detiene el archivo.
- **Costó trabajo:** `costo_camion` recibía solo el peso, y un peso de 0 no dice si el camión está vacío; ahora recibe las tarimas. El lector suponía tres columnas y ahora las toma de una tabla por archivo. La vigencia de la pesada se lee de la tarima completa, para no olvidar el tipo.
