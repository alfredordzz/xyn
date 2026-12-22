# datosfirmes

Datos de planta que no se adivinan. Es una biblioteca de Python para herramientas que leen archivos de Excel y deciden algo con ellos: qué falta, qué se puede liberar, si un camión puede salir.

Cuida cuatro cosas:

1. **Un archivo sucio no entra en silencio.** Lo que se puede leer de dos maneras no se adivina, y cada renglón que no entra dice por qué.
2. **Un dato viejo no se lee sin decir qué día es hoy.**
3. **Lo que falta no se vuelve cero.**
4. **Los kilos no se suman con pesos.** Lo marca `mypy` antes de correr, y da error al correr.

Sale del proyecto Xyn: son las reglas que sirvieron allá, sin tener que aprender otro lenguaje. Es la versión 0.1; nadie la ha usado todavía en trabajo real.

## Instalar y empezar

    pip install -e ".[ejemplo]"          # desde esta carpeta; con [pruebas] también pytest y mypy
    datosfirmes nuevo mi_herramienta     # especificación, reglas, pruebas y pantalla que ya funcionan

## Leer un archivo

```python
from datetime import date
from datosfirmes import Tabla, Unidad, texto, numero, fecha

class Kg(Unidad):
    nombre, nombres = "kg", ("kilos",)

PESADAS = Tabla("pesadas", [
    texto("Tarima", unica=True),
    numero("Peso", Kg, entre=(1, 2000)),
    fecha("Fecha", hasta_hoy=True),
])

lectura = PESADAS.leer(open("pesadas.xlsx", "rb").read(), hoy=date.today())
for fila in lectura.filas:
    fila.texto("Tarima"), fila.cantidad("Peso", Kg), fila.fecha("Fecha")

print(lectura.resumen())        # pesadas: entraron 40; no entraron 2, renglones 7, 19
for r in lectura.rechazos:
    print(r.renglon, r.columna, r.valor, r.motivo)
```

Lee `.csv` y `.xlsx`: separados por coma, punto y coma o tabulador, en UTF-8 o como los guarda Excel en Windows.

| En el archivo | Qué pasa |
|---|---|
| `1,250` o `1.250` | No entra: puede ser mil doscientos cincuenta o uno y cuarto. Con `decimal="."` o `","`, sí |
| `10/12/2026` o `3.4.2026` | No entra: puede ser dos días. Con `orden="dma"` o `"mda"`, o si el encabezado dice `Fecha (dd/mm/aaaa)`, sí |
| `#N/A`, `=B2`, una fórmula sin calcular, `N/A` | No entra |
| Encabezado `Peso (lb)` donde van kilos | No se carga nada |
| Una columna que no conoces | No se carga nada: «Moneda» cambia lo que dicen las otras. Si alguien confirma que no importa, `ignora=["Comentarios"]` |
| La misma clave dos veces, aunque un renglón venga mal | No entra ninguno. `PC-9` y `pc–9` son la misma |
| Un total abajo, u otra tabla pegada | El total no entra; la otra tabla detiene la carga |
| `4.41E+12` o `2024-03-01` en una clave | No entra: Excel la cambió |
| Fechas que Excel volteó en un `.xlsx` | No entran, si otras de la columna quedaron como texto |

`numero` acepta también tasas (`por=Kg`), columnas que pueden venir vacías (`vacia=True`) y archivos en otra unidad: `numero("Peso", Kg, entre=(1, 2000), viene_en=Conversion(Lb, Kg, "0.45359237"))`. Los límites van siempre en la unidad en que se guarda.

Una columna que puede venir vacía se pide con `cantidad_o_falta`. Si la pides con `cantidad`, falla siempre, también el día en que sí venía.

## Cantidades

```python
cantidad(812.5, Kg) + cantidad(3, Kg)                      # 815.5 kg
tasa(1.5, Pesos, Kg) * cantidad(812.5, Kg)                 # 1,218.75 pesos
total_o_falta([cantidad(1, Kg), None], Kg)                 # None: de una no se sabe
```

Las cuentas son exactas: `10 * 1.1` es 11, no 11.000000000000002. Con `entera = True` en la unidad no hay media pieza, y `tasa.techo(...)` o `tasa.piso(...)` dicen hacia dónde se redondea.

## Datos que vencen

```python
pesada = Vence(cantidad(812.5, Kg), desde=date(2026, 12, 21), dias=7)
match pesada.al(hoy):
    case Vigente(kg, quedan): ...
    case Vencido(kg, hace): ...
```

No existe `pesada.valor`. `pesada.vigente(hoy)` da el valor o `None`; `aunque_vencido()` da el viejo, a la vista de quien lee. Si lo refrigerado vence antes, `pesada.con_vigencia(2).al(hoy)`. `el_mas_nuevo(tengo, llega)` dice cuál manda.

## Probar

- **`recorrer`** usa tu herramienta al azar y, si algo falla, enseña la serie de acciones más corta. Con `exige` cuenta lo que de verdad pasó: un recorrido que nunca despacha un camión no prueba nada sobre despachar.
- **`ensuciar`** echa a perder un archivo bueno como lo hacen los de verdad.
- **`datosfirmes errores reglas.py`** mete errores a propósito, uno a la vez, y dice cuáles no detienen tus pruebas.

## El método

1. Escribe la especificación antes que el código: de dónde viene cada dato, en qué unidad, si puede faltar y cuánto vale. Anota lo que no está decidido.
2. Pon las reglas en un archivo sin pantalla, y en cada prueba un número calculado a mano.
3. Usa la herramienta al azar y mete errores a propósito.
4. Pide que alguien más escriba casos solo con la especificación.

## El ejemplo

`ejemplos/camiones/` decide qué tarimas van en qué camión y si ya puede salir. Todos los datos son inventados. `streamlit run ejemplos/camiones/app.py`, y prueba con `archivos/tarimas_sucias.csv`.

Pasa los 163 casos ocultos de la segunda ronda de la comparación entre Xyn y Python, con 247 renglones de reglas. Las tres herramientas en Python de esa comparación usaron entre 884 y 926, porque cada una escribió su propio lector y además incluyen su pantalla de texto. No es una medida limpia: quien escribió este ejemplo ya había leído los casos.

## Lo que no hace

- Si un archivo viene cortado a media cifra, o todas sus fechas están volteadas igual, nada lo delata.
- Si el encabezado dice solo `Peso` y el archivo viene en libras, tampoco. Pide que diga la unidad.
- `max(kilos, pesos)` no lo marca `mypy`; da error al correr.
- No sabe si un dato se midió o alguien lo reportó: eso se guarda en campos distintos, como `declarado` y `pesada` en el ejemplo.
- No lee `.xls` antiguo ni se conecta a bases de datos.
