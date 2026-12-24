# Xyn personal

Python completo, con unas pocas palabras de su dueño encima. No busca ganarle a Python ni ahorrarle trabajo a una IA (eso ya se midió y no pasó, ver `../README.md`). Busca servirle a una persona.

```
xyn programa.xyn            corre un programa
xyn                         abre una consola para probar
xyn --python programa.xyn   enseña el Python que resulta
```

## Instalarlo
Con Python 3.12 o más nuevo:
```
python -m pip install "https://github.com/alfredordzz/xyn/archive/refs/heads/main.zip#subdirectory=personal"
```
Se instala en el mismo Python donde están tus bibliotecas, así que pandas y las demás se usan con `import`, como siempre. Si la terminal no encuentra `xyn`, `python -m xyn programa.xyn` hace lo mismo. Para actualizarlo, se repite el renglón con `--force-reinstall`. Sin instalar nada también corre, con `python3 xyn.py` desde esta carpeta.

**Colores en VS Code.** Dentro de `vscode/`, `npx @vscode/vsce package` crea un archivo `.vsix`. En VS Code: Extensiones, menú de tres puntos, «Instalar desde VSIX».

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
3. **Siempre hay salida.** `--python` da el programa traducido. Necesita tener Xyn instalado y estos nombres: `from xyn import _en, _intenta, _muestra, Falta, falta, si_falta`.
4. **Se mide con el uso.** Si al 31 de enero de 2027 no se abrió al menos tres veces para resolver algo propio, se deja. Los usos se anotan aquí abajo.

## Usos
| Fecha | Para qué | Qué faltó |
|---|---|---|

## Para empezar
`ejemplos/portafolio.xyn` saca la ganancia de varias compras en pesos, con y sin inflación, con datos inventados. Para usarlo, cópialo como `mis_inversiones.xyn` y cambia la parte 1. Git ignora los archivos que empiezan con `mis_`, para que los datos reales no lleguen al repositorio.

`ejemplos/portafolio_yahoo.xyn` hace lo mismo con una lista de compras por fecha: baja de Yahoo Finance el dólar de cada día y los precios de hoy (`python -m pip install yfinance`). El INPC se escribe a mano. Lo que no llega sale como N/A, con el motivo.

`tablero/` es un tablero de Streamlit con esas mismas compras: cuánto ganaste en pesos y qué parte viene de la acción y qué parte del dólar.

`erp/` es un ERP chico: inventario, compras, producción, ventas y contabilidad en una sola tabla de hechos. Trae pantallas en Streamlit y un mes inventado de una planta.

## Lo que no hace
- `streamlit run` no abre archivos `.xyn`. Las cuentas pueden ir en Xyn, y el tablero en Python.
- Los números son los de Python, con sus decimales aproximados.
- `intenta` y `en` dentro de un texto `f"{...}"` necesitan Python 3.12 o más nuevo.
- No sabe tasas de cambio: la tasa se escribe.
- Una columna de pandas puede llevar unidad, pero un DataFrame guarda los números sin ella.
