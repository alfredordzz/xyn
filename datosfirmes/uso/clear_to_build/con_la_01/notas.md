# Notas de uso de `datosfirmes` 0.1

Fuente: solo el README, los mensajes de error y lo que imprime la biblioteca al usarla. No abrí su código, ni usé `help()`, `inspect` o `dir()`. Tampoco corrí `datosfirmes nuevo` ni abrí `ejemplos/camiones/`, porque eso ya es leer código que no está en el README. Varios nombres los adiviné probando; van marcados en la sección 2.

Resultado: 94 pruebas pasan, `mypy --strict reglas.py` pasa y `datosfirmes errores reglas.py --cuantos 200` detiene 84 de 95. Los 11 que pasan están al final.

`reglas.py` mide cerca de 490 líneas. Las reglas R1 a R5 son unas 100. Casi todo lo demás es para saber de qué producto hablaba un renglón que no entró.

## 1. Lo que tuve que rodear

### 1.1 Saber qué decía un renglón que no entró (lo más caro)

R4 pide `LISTA_DUDOSA` cuando no entró un renglón de ese producto. Un rechazo trae `renglon`, `columna`, `valor` y `motivo`: si falla `Por unidad`, el valor es `x` y no hay cómo saber el producto. Sin eso, la orden sale `LISTA` con una parte de menos.

Escribí un segundo lector (`_crudo`, `_decodificar`, `_candidatos`): decodifica, busca el separador, ubica el encabezado, y abre los `.xlsx` con openpyxl. Es justo lo que la biblioteca venía a ahorrar. Hubiera querido:

```python
for r in lectura.rechazos:
    r.fila.texto_o_falta("Producto")     # None si esa celda tampoco se entiende
```

Primero intenté releer el archivo con una tabla de una sola columna e `ignora=` para las otras. No sirve: con una sola columna conocida, la biblioteca no reconoce el separador y toma todo el encabezado por un nombre.

### 1.2 Claves de dos columnas

Tres de los cuatro archivos tienen clave doble (`Producto` y `Parte`, `Parte` y `Ubicacion`, `Pedido` y `Parte`). `unica=True` es por columna. Probé `Tabla(..., unica=(...))`, `unicas`, `clave` y `claves`: ninguno existe. Agrupo a mano por la clave normalizada, incluidos los renglones malos. Hubiera querido:

```python
Tabla("lista", [...], unicas=[("Producto", "Parte")])
```

### 1.3 Los totales y lo que Excel cambia solo se revisan en columnas `unica=True`

El README dice «El total no entra» y «`4.41E+12` o `2024-03-01` en una clave: no entra». Con `texto("Parte")` entran los dos. Un renglón `p,TOTAL,500,2026-12-20` del inventario duplicaba las existencias y daba una LISTA falsa. Paso los valores de cada clave por una tabla de una columna y me quedo con los motivos que no son de repetición:

```python
Tabla("claves", [texto("Clave", unica=True)]).leer(hoja)
```

Aun así entran `TOTALES`, `sub-total`, `Grand Total`, `Sum` y `2024-03-01 00:00:00` (una fecha de un `.xlsx`); agregué dos expresiones regulares. Hubiera querido `texto("Parte", clave=True)`.

### 1.4 Porcentajes en `.xlsx`

Una celda que Excel enseña como `2%` guarda 0.02, y entra como 0.02 por ciento, sin aviso. Se piden piezas de menos y sale una LISTA falsa. En `.csv`, `2%` no entra. Con openpyxl reviso si el formato de la celda tiene `%` y rechazo el renglón. Hubiera querido que `numero` lo rechazara.

### 1.5 Un dato con letras en el primer renglón detiene todo el archivo

`A,p,tres,` como primer dato, con `Merma` vacía, da «el segundo renglón parece decir las unidades» y no carga nada. R6 pide rechazar ese renglón y leer los demás. En `.csv` dejo ese renglón en blanco y vuelvo a leer, si trae sus claves y no nombra una unidad. En `.xlsx` lo dejé detenido, que es el lado seguro.

Al revés también falla: `texto,texto,docenas,%` solo pierde ese renglón, y la lista en docenas se lee como piezas. Ahí detengo el archivo.

### 1.6 Comparar claves entre archivos

`fila.texto` da el texto como viene (`PC–9`), que me sirvió para `faltan`, pero no hay cómo pedir la clave con la que la biblioteca compara. Escribí `clave()`: NFC, guiones, espacios y mayúsculas. Hubiera querido `fila.clave("Parte")`.

### 1.7 Otros

- **Número sin unidad.** `Prioridad` no tiene, y `numero` la exige. Inventé `class Nivel(Unidad)`. `numero("Prioridad", None)` funciona al correr, pero `mypy` lo marca.
- **Aumentar una tasa.** `tasa(3, Pieza, Armado) * Fraction(102, 100)` da `UnidadDistinta`. Escribí:

```python
con_merma = self.por_unidad.valor * (100 + self.merma.valor) / 100
return tasa(con_merma, Pieza, Armado).techo(unidades)
```

- **Un `.xlsx` roto** lanza `zipfile.BadZipFile` en vez de una lectura detenida. Puse `except Exception` y lo digo en `detenido`.
- **Celda vacía de más al final.** `A,B,q,1,` con cuatro columnas se lee como cuatro celdas, y un producto `A,B` sin comillas pasa por producto `A`. Lo cuido en el lector propio.
- **`recorrer` y `ensuciar`.** No encontré cómo importarlos. Escribí mis pruebas al azar: una compara con otra cuenta hecha aparte y otra ensucia una celda.

## 2. Lo que busqué en el README y no estaba, o no coincidió

No estaba:

- Cómo saber que no se cargó nada. Es `lectura.detenida`; lo vi al imprimir una lectura.
- Cómo sacar el número de una `Cantidad`. Es `.valor`. El README solo dice que no existe `pesada.valor`, que es de `Vence`, y eso hace dudar.
- El renglón de una fila: `fila.renglon`, adivinado.
- Dónde va `ignora=`: en `leer`, no en `Tabla`. Además pide el nombre como viene escrito: `Merma (%)`, no `Merma`.
- De dónde se importan `recorrer` y `ensuciar`, y qué reciben. `from datosfirmes import recorrer` falla.
- De dónde se importan `cantidad`, `tasa`, `Vence`, `Vigente`, `Vencido`, `Cantidad` y `Fila`. Supuse que de `datosfirmes`, y sí.
- Si `dias=10` incluye el décimo día. Sí: el 11 más 10 sirve el 21, con `quedan=0`.
- Si `leer` acepta texto además de bytes. Sí.
- Qué pasa con un libro de varias hojas: se detiene, y pide «di cuál» sin que el README diga cómo.
- Las opciones de `errores`: hay `--cuantos`, `--pruebas` y `--salta`. Sin `--cuantos` prueba 40 y no todos.
- `Lectura.avisos` existe, lo vi impreso. No sé qué trae y no lo uso.

Decía otra cosa:

- Totales y claves cambiadas por Excel: ver 1.3.
- «`PC-9` y `pc–9` son la misma» se queda corto: también son la misma `007` y `7`. Importa mucho en claves de partes.
- «Fechas que Excel volteó: no entran, si otras de la columna quedaron como texto»: también pasa si el texto es `2026-12-11`, que no es ambiguo. Una sola celda así tira todas las fechas reales de la columna.

## 3. Mensajes confusos

- «no conozco la columna «Producto,Parte,Por unidad (piezas),Merma (%)»»: el problema es el separador, no una columna.
- «falta la columna «Producto» en el encabezado, que tiene que ser el primer renglón», con el archivo bien y `Producto` a la vista. Salió al dar ese nombre en `ignora`, o con un renglón vacío después de `sep=;`.
- «el segundo renglón parece decir las unidades: quítalo», cuando es un dato mal escrito.
- «trae decimales, y esto se cuenta de uno en uno, en pieza»: usa el singular, igual que «fuera de 1 a 1000 pieza» y «3 pieza».
- «queda fuera de 0 a 1e+06 pieza»: a planeación no se le puede enseñar `1e+06`.
- «quizá un número partido por su coma» sale también cuando faltan celdas, o en un `.xlsx`, donde no hay comas.
- «no conozco la columna « »» ante un archivo que no es una tabla.
- `leer(None)`: «'NoneType' object is not iterable».
- `3 * cantidad(...)`: «unsupported operand type(s)», sin decir que al revés sí se puede.

Buenos: el de `cantidad` en una columna que puede venir vacía, el de `10/12/2026` y el de `UnidadDistinta`.

## 4. Lo que me ahorró trabajo

- Separadores, codificaciones y encabezados con acento o unidad, al primer intento.
- `1,250`, `10/12/2026`, `#N/A` y las fórmulas sin calcular no entran, y el motivo se le puede enseñar tal cual a planeación.
- Cuentas exactas: 10 × 1.10 es 11, y `techo` redondea una sola vez.
- `Vence` y `match`: el conteo vencido no se puede usar sin querer, y es lo que RECONTAR necesita aparte.
- `hasta_hoy=True` y `entre=` cubren los límites en una línea.
- `datosfirmes errores` me hizo escribir la prueba de un producto con coma, que falló y enseñó el hueco de la celda vacía al final.

## 5. Decisiones donde la especificación queda abierta

1. **Renglón de la lista sin producto legible.** Todas las órdenes con lista quedan `LISTA_DUDOSA`. Es severo y es lo seguro. No aplica si el renglón es un total. Un producto que no viene en ningún renglón sigue siendo `SIN_LISTA`.
2. **Renglón partido** (sobran o faltan celdas). Se marcan los productos de que pudo hablar; si ninguno es conocido, todos.
3. **`007` y `7`.** No se juntan para sumar piezas, así que puede salir `FALTA` de más. Sí se juntan para dudar: repetidas no entran, y dos productos así quedan dudosos.
4. **Cuarentena.** No cuenta ninguna ubicación cuyo nombre contenga `CUARENTENA`, como `Cuarentena 2`. La especificación solo nombra `CUARENTENA`.
5. **ESPERA** suma lo disponible, lo vencido y las llegadas. Una llegada con promesa ya pasada también cuenta.
6. **Orden de las claves.** Es de texto: `O10` va antes que `O2`.
7. **Merma `0.02` sin formato de porcentaje** se lee como 0.02 por ciento. Puede ser un 2% mal exportado y nada lo delata. Si en la práctica no hay mermas menores a 1, conviene `entre=(1, 50)` y tratar el 0 aparte.
8. **Con un archivo detenido**, `ordenes` va vacía, `detenido` nombra todos los que fallaron, y `rechazos` trae los renglones malos de los que sí se leyeron.
9. **Forma del informe.** Son dataclasses que también se leen con llave: `r.renglon` y `r["renglon"]`. Cada rechazo trae además `motivo`, para la pantalla.

## Lo que queda sin cuidar

- Un renglón de la lista que se borró entero no deja rastro, y la orden puede salir LISTA. Es lo único que dio LISTA falsas en la última corrida de 6000 archivos rotos al azar.
- La pantalla la probé con la herramienta de pruebas de Streamlit, no en un navegador.
- Errores a propósito que mis pruebas no detienen: 11. Tres cambian valores iniciales de `_Crudo` que luego se reemplazan. Los demás están en los límites del lector propio (`_crudo`, `_candidatos`, `_leer`), sobre renglones más cortos que el encabezado. Los que se salen de una lista dan un error que detiene el archivo. No comprobé uno por uno que sean inofensivos.
