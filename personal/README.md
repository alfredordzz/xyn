# Xyn personal

Python completo, con unas pocas palabras de su dueño encima. No busca ganarle a Python ni ahorrarle trabajo a una IA (eso ya se midió y no pasó, ver `../README.md`). Busca servirle a una persona.

```
python3 xyn.py programa.xyn            corre un programa
python3 xyn.py                         abre una consola para probar
python3 xyn.py --python programa.xyn   enseña el Python que resulta
```

No instala nada. Se pueden usar pandas, Streamlit o cualquier biblioteca con `import`, como siempre.

## Las palabras

**`en`: números con unidad.**
```
precio = 40 en USD
total = precio * 3 + (1 en USD)      # $121.00 USD
total en MXN a 18.10                 # pesos por dólar
(30 en km) / (2 en h)                # 15 km/h
total + (5 en MXN)                   # error: no se puede sumar USD con MXN
```
`en` se pega al valor que tiene justo antes: en `a + b en USD` solo `b` lleva unidad.

**`intenta`: si no llega el dato, queda como faltante, con su motivo.**
```
precio = intenta precios["CCC"] en USD
ganancia = precio * 2 - costo        # también falta
if falta(precio): ...
si_falta(precio, 0)
```
Un dato que falta se propaga en las cuentas. Preguntarle algo (`precio > 3`) es un error: nadie sabe la respuesta. `None` y `NaN` también cuentan como faltantes. Un nombre mal escrito no se atrapa, porque es un error del programa.

**`muestra`: el nombre y el valor.**
```
muestra ganancia, ganancia / costo como %
```
```
ganancia: $15.00 USD
ganancia / costo: 14.96%
```

## Las reglas
1. **Todo Python corre igual.** Las palabras se reconocen solo donde Python daría error de sintaxis. Hay una excepción: `muestra (` e `intenta (`, con espacio antes del paréntesis, son las palabras, salvo que el programa use ese nombre para otra cosa. `pruebas.py` pasa por Xyn los archivos de la biblioteca de Python y revisa que ninguno cambie.
2. **Una palabra entra cuando su dueño ya la necesitó tres veces** en algo propio. Estas tres salieron de un tablero de inversiones suyo de unas mil líneas: 75 renglones cuidaban datos faltantes, 36 atrapaban errores, 26 daban formato y 26 convertían unidades a mano.
3. **Siempre hay salida.** `--python` da el programa traducido. Necesita `xyn.py` al lado y estos nombres: `from xyn import _en, _intenta, _muestra, Falta, falta, si_falta`.
4. **Se mide con el uso.** Si al 31 de enero de 2027 no se abrió al menos tres veces para resolver algo propio, se deja. Los usos se anotan aquí abajo.

## Usos
| Fecha | Para qué | Qué faltó |
|---|---|---|

## Lo que no hace
- Los números son los de Python, con sus decimales aproximados.
- `intenta` y `en` dentro de un texto `f"{...}"` necesitan Python 3.12 o más nuevo.
- No sabe tasas de cambio: la tasa se escribe.
- Una columna de pandas puede llevar unidad, pero un DataFrame guarda los números sin ella.
