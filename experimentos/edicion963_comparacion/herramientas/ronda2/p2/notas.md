# Notas

## Decisiones donde la especificación deja algo abierto

**Lectura de archivos**

- `1,234` y `1.234` se rechazan siempre, aunque una de las dos lecturas quede fuera de los límites o el separador del archivo sugiera el idioma. `850,5`, `1,234.5` y `0.500` tienen una sola lectura y entran.
- Una celda de número solo trae el número: `850 kg`, `$12.50`, `+5`, `.5` y `1.00E+03` se rechazan.
- `03/01/2027` se rechaza (día y mes se confunden), aunque una de las lecturas sea futura. `12/12/2026` y `21/12/2026` entran. El año con dos cifras se rechaza: `21/12/26` también puede ser 2021. Los números de serie de Excel se rechazan. Entran meses con letra y una hora de 24 horas después de la fecha.
- Un destino al que no va ningún camión (`Monterrey`, `Laredoo`) se rechaza y se dice. Mayúsculas, acentos y espacios de los lados no importan.
- La clave de la tarima se compara exacta: `t1` y `T1` son distintas. Una clave en notación científica se rechaza: Excel ya le borró cifras.
- Un renglón con más o menos celdas que el encabezado se rechaza: suele ser una coma decimal sin comillas. Los renglones en blanco se saltan sin reportarse.
- Un renglón malo también cuenta para saber si su clave viene repetida.
- Un error de Excel rechaza el renglón aunque esté en una columna que no se usa.
- Una columna repetida, o dos de peso (`Peso` y `Peso (lb)`), rechaza el archivo. Las demás columnas de más se ignoran, salvo `Unidad` o `Moneda`: si dicen otra unidad, el renglón no entra. `$` se toma como pesos en el encabezado.

**Reglas**

- Una tarima cuyo renglón fue rechazado no viene en la lista nueva: sale de la lista y de su camión (R10 al pie de la letra). **Conviene confirmarlo**: si físicamente sigue arriba, su peso deja de contar. El renglón aparece en los rechazos.
- Una tarima que sale de la lista y luego regresa empieza sin pesada.
- Si un archivo de tarimas trae solo tarimas ya despachadas, sus renglones sí se leyeron: la lista de pendientes queda vacía.
- Una carga donde no entra nada deja aviso, actualiza los rechazos y no cuenta como cambio. Una de pesadas donde todas se ignoran sí cuenta como hecha.
- Una pesada o cotización más vieja que la que ya se tiene se lee bien y no cambia nada; no aparece en rechazos ni en ignoradas.
- Las fechas se revisan otra vez al cargar, por si el archivo se leyó con otro «hoy».
- Reiniciar también se puede deshacer, para que un clic por error no borre el día.
- Asignar una tarima al camión donde ya está se acepta, aunque esté lleno.
- El medio centavo sube. Las sumas son exactas (`Fraction`), así que 3500.001 kg ya es sobrepeso.

## Lo que costó trabajo

- `float` y `round` de Python fallan justo aquí: `round(1.1 * 0.95, 2)` da 1.04 y no 1.05. Por eso las fracciones.
- `int()` y `\d` aceptan dígitos de otros alfabetos, `float()` acepta `nan` e `inf`, e `int()` truena con más de 4300 cifras. Hubo que escribir la gramática del número a mano.
- El módulo `csv` perdona comillas mal cerradas si no se pide `strict=True`.
- Nada obliga a que un `NewType` no se sume con otro del mismo fondo; kg y pesos quedaron como clases.
- `mypy` no protege los datos que llegan de fuera: `Pesar("A", True)` pasa el tipo y se revisa al ejecutar.
- Las fechas que vencen dependen de disciplina: el lenguaje deja leer `pesada.kg` sin preguntar el día.
- La primera versión de las pruebas al azar casi nunca despachaba un camión (2 pasos de 2633): pasaban sin probar R8. Se notó al contar los casos y se corrigió empezando con camiones casi listos.

## Cambio de reglas (C1 a C3)

- **Camión vacío sin tarifa vigente:** su costo sigue sin saberse, como decía R6. Con tarifa vigente cuesta 0, aunque haya mínimo. El cambio dice «un camión vacío cuesta 0» y se puede leer de las dos maneras.
- Si una cotización viene sin costo por kg, su mínimo no se usa: ese destino queda sin tarifa.
- La cotización nueva reemplaza todo: si viene sin mínimo, el anterior ya no cuenta.
- Un `Tipo` vacío o distinto de `seca` y `refrigerada` rechaza el renglón. No se supone que es seca.
- En la báscula de libras, un encabezado `Peso` a secas se toma en libras. **Si alguien carga ese archivo con el lector de kg, nada lo delata** salvo los límites: conviene que el encabezado diga `Peso (lb)`.
- Las libras se convierten sin redondear; los límites se revisan ya en kg. `2,500` libras se rechaza por ambiguo.
- El mínimo se lee con las mismas reglas de números: `1,500` se rechaza y `1500` entra. Su encabezado puede decir pesos o MXN, no otra moneda.
- Una tarima despachada conserva el tipo con que salió.
- Lo que costó: casi todo el trabajo fue en las pruebas, porque los archivos de ejemplo escritos a mano dejaron de ser válidos al pedir columnas nuevas. El riesgo ahí es que un renglón se rechace por la columna que falta y no por lo que se quería probar.
