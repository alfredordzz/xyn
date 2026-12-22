"""Intentos de que `datosfirmes` dé por bueno un dato falso. Todos los datos son inventados.

    python3 intentos.py            # el resultado de cada intento, corrido en este momento
    python3 intentos.py --tabla    # lo mismo como tabla de markdown

Cada intento arma su caso y devuelve (resultado, lo que se vio). En los del lector juzga `juzga`: compara lo que entró
con `ve`, los renglones que la persona ve en su archivo.
"""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True
import copy, dataclasses, io, os, pickle, random, re, shutil, subprocess, tempfile, textwrap, zipfile
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path

import openpyxl
from datosfirmes import (Cantidad, Conversion, Tabla, Tasa, Unidad, Vence, Vencido, Vigente, cantidad, el_mas_nuevo, fecha,
                         medio_arriba, numero, opcion, tasa, texto, total_o_falta)
from datosfirmes.ensayo import ReglaRota, ensuciar, recorrer
from datosfirmes.errores import medir

PASA, RECHAZA, AVISA, SIN, README, DEMAS = "PASA", "lo rechaza", "avisa", "sin daño", "avisado en el README", "rechaza de más"
AQUI = Path(__file__).resolve().parent
os.environ["TMPDIR"] = str(AQUI)      # que nada se escriba fuera de esta carpeta; se borra solo
tempfile.tempdir = None
HOY = date(2026, 12, 21)
D = date


class Kg(Unidad):
    nombre, nombres = "kg", ("kilos",)
class Lb(Unidad):
    nombre, nombres = "lb", ("libras",)
class Pesos(Unidad):
    nombre, nombres = "pesos", ("mxn",)
class Pza(Unidad):
    nombre, nombres, entera = "pza", ("piezas",), True
class Caja(Unidad):
    nombre, nombres, entera = "caja", ("cajas",), True
class Pct(Unidad):
    nombre, nombres = "%", ("por ciento",)
class M3(Unidad):
    nombre = "m3"
class Miliwatt(Unidad):
    nombre = "mW"


INTENTOS: list = []

def intento(grupo: str, que: str, porque: str):
    def pone(f):
        INTENTOS.append((grupo, que, porque, f))
        return f
    return pone

# ------------------------------------------------------------ ayudas

T2 = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg)])
T3 = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, entre=(1, 2000)), fecha("Fecha", hasta_hoy=True)])
TF = Tabla("t", [texto("Tarima", unica=True), fecha("Fecha")])


def xlsx(filas, formatos=None, une=(), arregla=None, xml=None) -> bytes:
    """Un .xlsx de verdad. `formatos`: {"B2": "0%"}; `arregla(hoja)`; `xml(texto)` cambia la hoja ya guardada."""
    w = openpyxl.Workbook(); h = w.active
    for f in filas:
        h.append(list(f))
    for c, z in (formatos or {}).items():
        h[c].number_format = z
    for r in une:
        h.merge_cells(r)
    if arregla:
        arregla(h)
    b = io.BytesIO(); w.save(b)
    if xml is None:
        return b.getvalue()
    sale = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(b.getvalue())) as z, zipfile.ZipFile(sale, "w", zipfile.ZIP_DEFLATED) as y:
        for n in z.namelist():
            d = z.read(n)
            if n == "xl/worksheets/sheet1.xml":
                nuevo = xml(d.decode()); assert nuevo != d.decode(), "el xml no cambió"
                d = nuevo.encode()
            y.writestr(n, d)
    return sale.getvalue()


def _limpio(v):
    v = getattr(v, "valor", v)
    if isinstance(v, str): v = " ".join(v.split())     # un salto de renglón leído como espacio es la misma nota
    return Fraction(repr(v)) if isinstance(v, float) else Fraction(v) if isinstance(v, int) else v

def _muestra(fila) -> str:
    return "(" + ", ".join(f"{float(x):.12g}" if isinstance(x, Fraction) else repr(x) if isinstance(x, str) else str(x) for x in fila) + ")"

def juzga(tabla, contenido, ve, bueno=False, readme=False, **k):
    """`ve`: los renglones que la persona ve. `bueno`: el archivo es bueno y común, y no debería rechazarse."""
    k.setdefault("hoy", HOY)
    try:
        l = tabla.leer(contenido, **k)
    except Exception as x:
        return (DEMAS if bueno else RECHAZA), f"truena sin decir el renglón: {type(x).__name__}: {str(x)[:80]}"
    entro = [tuple(_limpio(f._datos[c.nombre]) for c in tabla.columnas) for f in l.filas]
    verdad = [tuple(map(_limpio, f)) for f in ve]
    quedan = list(verdad); falsos = []
    for e in entro:
        if e in quedan:
            quedan.remove(e)
        else:
            falsos.append(e)
    visto = f"entró {', '.join(map(_muestra, falsos or entro)) or 'nada'}"
    if l.rechazos:
        visto += f"; rechazo: {l.rechazos[0].clave}, renglón {l.rechazos[0].renglon}"
    if l.avisos:
        visto += f"; aviso: {l.avisos[0][:60]}"
    perdido = len(entro) < len(verdad) and not l.rechazos
    if falsos or perdido or (quedan and not l.rechazos):
        return (AVISA if l.avisos else README if readme else PASA), visto + ("; faltan renglones sin decirlo" if perdido else "")
    if quedan:
        return (DEMAS if bueno else RECHAZA), visto + f" «{l.rechazos[0].motivo[:95]}»"
    return (AVISA if l.avisos else RECHAZA if l.rechazos else SIN), visto

A = "A"; B = "B"; C = "C"

# ------------------------------------------------------------ A. formatos de celda en .xlsx

@intento(A, "xlsx: celda con formato `0%` que se ve 15%, en una columna de por ciento", "Se guarda 0.15 y el formato no se mira: 15% entra como 0.15%")
def _():
    return juzga(Tabla("t", [texto("Parte", unica=True), numero("Merma", Pct, entre=(0, 100))]), xlsx([["Parte", "Merma"], ["P1", 0.15]], {"B2": "0%"}), [("P1", 15)])

@intento(A, "xlsx: encabezado `Merma (%)` y celda con formato `0.0%`", "El encabezado confirma la unidad y aun así entra cien veces menor")
def _():
    return juzga(Tabla("t", [texto("Parte", unica=True), numero("Merma", Pct, entre=(0, 100))]), xlsx([["Parte", "Merma (%)"], ["P1", 0.025]], {"B2": "0.0%"}), [("P1", 2.5)])

@intento(A, 'xlsx: formato `0.0" lb"`: se ve 1000.0 lb donde van kilos', "La unidad está en el formato de la celda y nadie la lee: libras como kilos")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 1000]], {"B2": '0.0" lb"'}), [("T1", "1000.0 lb")])

@intento(A, "xlsx: formato de moneda en dólares donde van pesos", "Se ve USD 50.00 y entra 50 pesos")
def _():
    return juzga(Tabla("t", [texto("Parte", unica=True), numero("Costo", Pesos)]), xlsx([["Parte", "Costo"], ["P1", 50]], {"B2": '[$USD] #,##0.00'}), [("P1", "USD 50.00")])

@intento(A, "xlsx: formato de miles `#,##0,`: se ve 813", "La persona ve 813 y entra 812,500. El valor guardado es el bueno; solo la vista está en miles")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 812500]], {"B2": "#,##0,"}), [("T1", 812500)])

@intento(A, "xlsx: cero escondido con formato `0;-0;;@`: la celda se ve vacía", "Se ve vacía y entra 0: lo que falta se vuelve cero, lo que promete evitar")
def _():
    return juzga(Tabla("t", [texto("Parte", unica=True), numero("Piezas", Pza, vacia=True)]), xlsx([["Parte", "Piezas"], ["P1", 0]], {"B2": "0;-0;;@"}), [("P1", None)])

@intento(A, "xlsx: clave guardada como número con formato `00000`: se ve 00123", "Entra «123»; quien la busque como «00123» no la encuentra. misma_clave lo salva solo si se usa")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], [123, 500]], {"A2": "00000"}), [("00123", 500)])

@intento(A, "xlsx: peso 812.4 con formato `0`: se ve 812", "Entra el valor guardado, que es el bueno; el redondeo solo está en la vista")
def _():
    r, v = juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 812.4]], {"B2": "0"}), [("T1", 812.4)])
    return r, v

@intento(A, "xlsx: negativo con formato de paréntesis: se ve (500)", "La celda guarda -500 y entra -500")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", -500]], {"B2": "0;(0)"}), [("T1", -500)])

@intento(A, "xlsx: renglón tachado (cancelado)", "El tachado no se mira: entra como cualquier otro. Es formato, no dato, pero así se cancela en la vida real")
def _():
    def tacha(h):
        for c in h[3]: c.font = openpyxl.styles.Font(strike=True)
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 500], ["T2", 600]], arregla=tacha), [("T1", 500)])

# ------------------------------------------------------------ A. combinadas, ocultas, hojas, fórmulas

@intento(A, "xlsx: peso combinado sobre dos renglones, columna con `vacia=True`", "La persona ve 500 en los dos; el segundo entra como «no se sabe», sin aviso")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, vacia=True)]), xlsx([["Tarima", "Peso"], ["T1", 500], ["T2", None]], une=["B2:B3"]), [("T1", 500), ("T2", 500)])

@intento(A, "xlsx: pedido combinado sobre sus dos partes", "Rechaza el segundo por «está vacía»: es seguro, pero no dice que la celda está combinada")
def _():
    return juzga(Tabla("t", [texto("Pedido"), texto("Parte"), numero("Piezas", Pza)], ("Pedido", "Parte")), xlsx([["Pedido", "Parte", "Piezas"], ["A1", "P1", 5], [None, "P2", 6]], une=["A2:A3"]), [("A1", "P1", 5), ("A1", "P2", 6)], bueno=True)

@intento(A, "xlsx: encabezado Peso combinado sobre dos columnas con datos en las dos", "Como es la última, el renglón trae más celdas que el encabezado y se rechaza; el motivo habla de una coma y no de la celda combinada. En medio de la hoja no se detecta: ve el siguiente")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso", None], ["T1", 500, 480]], une=["B1:C1"]), [("T1", "500 y 480")])

@intento(A, "xlsx: columna sin encabezado que dice CANCELADA", "El README dice que una columna desconocida detiene la carga; sin nombre, se salta y nadie se entera")
def _():
    return juzga(T3, xlsx([["Tarima", "Peso", None, "Fecha"], ["T1", 500, "CANCELADA", D(2026, 12, 1)]]), [("T1", 500, "CANCELADA")])

@intento(A, "csv: columna sin encabezado que dice `lb`", "Lo mismo en CSV: la unidad está en la columna sin nombre y se pierde")
def _():
    return juzga(T3, "Tarima;Peso;;Fecha\nT1;1000;lb;2026-12-01", [("T1", "1000 lb", D(2026, 12, 1))])

@intento(A, "xlsx: renglón escondido por un filtro", "La persona ve un renglón y entran dos, sin aviso. El dato existe: bastaría avisar")
def _():
    def esconde(h): h.row_dimensions[3].hidden = True
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 500], ["T2", 600]], arregla=esconde), [("T1", 500)])

@intento(A, "xlsx: la columna Peso está oculta", "El valor es el que guarda el archivo; convendría avisar que la columna está oculta")
def _():
    def esconde(h): h.column_dimensions["B"].hidden = True
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 500]], arregla=esconde), [("T1", 500)])

@intento(A, "xlsx: dos hojas, una oculta", "Pide decir cuál hoja; no dice que una está oculta")
def _():
    def otra(h):
        o = h.parent.create_sheet("Vieja"); o.append(["Tarima", "Peso"]); o.append(["T9", 1]); o.sheet_state = "hidden"
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 500]], arregla=otra), [("T1", 500)], bueno=True)

@intento(A, "xlsx: hoja oculta pedida con `hoja=`", "Quien llama la nombró, así que es su decisión; pero no se avisa que está oculta")
def _():
    def otra(h):
        o = h.parent.create_sheet("Vieja"); o.append(["Tarima", "Peso"]); o.append(["T9", 1]); o.sheet_state = "hidden"
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", 500]], arregla=otra), [("T9", 1)], hoja="Vieja")

@intento(A, "xlsx: encabezado en dos renglones, Peso / Bruto y Neto", "Reconoce el segundo renglón como unidades y detiene la carga")
def _():
    return juzga(T3, xlsx([["Tarima", "Peso", None, "Fecha"], [None, "Bruto", "Neto", None], ["T1", 500, 480, D(2026, 12, 1)]], une=["A1:A2", "B1:C1", "D1:D2"]), [("T1", "500 y 480")])

@intento(A, "xlsx: fórmula sin calcular", "La marca como sin calcular")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", "=2*250"]]), [("T1", 500)])

@intento(A, "xlsx: fórmula cuyo resultado guardado es #N/A", "Lee el error guardado")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], ["T1", "=2*250"]], xml=lambda t: re.sub(r'<c r="B2"[^>]*><f>2\*250</f><v\s*/?>(</v>)?', '<c r="B2" t="e"><f>2*250</f><v>#N/A</v>', t)), [])

@intento(A, 'xlsx: `=SI(A2="","",5)` con resultado guardado vacío, columna con `vacia=True`', "La celda sí se calculó y dio vacío; se rechaza como «sin calcular», y volver a calcular no lo arregla")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, vacia=True)]), xlsx([["Tarima", "Peso"], ["T1", "=2*250"]], xml=lambda t: re.sub(r'<c r="B2"[^>]*><f>2\*250</f><v\s*/?>(</v>)?', '<c r="B2" t="str"><f>2*250</f><v></v>', t)), [("T1", None)], bueno=True)

@intento(A, "xlsx: fecha que Excel volteó, con otra de la columna como texto", "Detecta la mezcla y no la deja entrar")
def _():
    return juzga(TF, xlsx([["Tarima", "Fecha"], ["T1", D(2026, 10, 12)], ["T2", "21/12/2026"]]), [("T1", D(2026, 12, 10)), ("T2", D(2026, 12, 21))])

@intento(A, "xlsx: todas las fechas volteadas", "Nada lo delata, y el README lo dice")
def _():
    return juzga(TF, xlsx([["Tarima", "Fecha"], ["T1", D(2026, 10, 12)]]), [("T1", D(2026, 12, 10))], readme=True)

@intento(A, "xlsx: libro con fechas desde 1904 (Mac)", "openpyxl respeta el inicio del libro")
def _():
    def mac(h): h.parent.epoch = openpyxl.utils.datetime.CALENDAR_MAC_1904
    return juzga(TF, xlsx([["Tarima", "Fecha"], ["T1", D(2026, 12, 1)]], arregla=mac), [("T1", D(2026, 12, 1))])

@intento(A, "xlsx: parte `3-12` que Excel volvió fecha, en un texto que no es clave", "Solo se cuida en las claves: entra «2026-12-03 00:00:00» como parte")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), texto("Parte")]), xlsx([["Tarima", "Parte"], ["T1", datetime(2026, 12, 3)]], {"B2": "d-m"}), [("T1", "3-12")])

@intento(A, "csv: parte `4.41E+12` en un texto que no es clave", "Mismo hueco: el README lo promete para «una clave», y una parte que se repite entre tarimas no lleva `unica`")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), texto("Parte")]), "Tarima;Parte\nT1;4.41E+12", [("T1", "4410000000123")])

@intento(A, "xlsx: clave de 18 cifras que un programa guardó como número entero (Excel ya le puso ceros al final)", "Solo se rechaza si llega como decimal; un entero de más de 15 cifras entra")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], [7777, 500]], xml=lambda t: t.replace("<v>7777</v>", "<v>340123456789012000</v>")), [("340123456789012345", 500)])

@intento(A, "xlsx: la misma clave larga como la guarda Excel, 3.40123456789012E+17", "Llega como decimal grande y se rechaza")
def _():
    return juzga(T2, xlsx([["Tarima", "Peso"], [7777, 500]], xml=lambda t: t.replace("<v>7777</v>", "<v>3.40123456789012E+17</v>")), [("340123456789012345", 500)])

@intento(A, "xlsx: peso 0.1+0.2 con límite 0.3", "Excel muestra 0.3 y se rechaza por límites: el ruido binario 0.30000000000000004 cuenta")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, entre=(0, "0.3"))]), xlsx([["Tarima", "Peso"], ["T1", 7777]], xml=lambda t: t.replace("<v>7777</v>", "<v>0.30000000000000004</v>")), [("T1", 0.3)], bueno=True)

@intento(A, "xlsx: 3 piezas que salen de una fórmula con decimales", "Excel muestra 3, la celda guarda 3.0000000000000004 y se rechaza: «trae decimales»")
def _():
    return juzga(Tabla("t", [texto("Parte", unica=True), numero("Piezas", Pza)]), xlsx([["Parte", "Piezas"], ["P1", 7777]], xml=lambda t: t.replace("<v>7777</v>", "<v>3.0000000000000004</v>")), [("P1", 3)], bueno=True)

@intento(A, "xlsx: comentario con dos renglones dentro de la celda (Alt+Enter)", "Se rechaza por «caracteres que no se ven»; no dice que es un salto de renglón ni qué hacer")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), texto("Nota", vacia=True)]), xlsx([["Tarima", "Nota"], ["T1", "golpeada\nrevisar"]]), [("T1", "golpeada\nrevisar")], bueno=True)

@intento(A, "xlsx: fecha de SAP como entero 20261201", "Se rechaza, y el consejo («dale formato de fecha») en Excel da ########. El mismo valor en CSV sí entra")
def _():
    return juzga(TF, xlsx([["Tarima", "Fecha"], ["T1", 20261201]]), [("T1", D(2026, 12, 1))], bueno=True)

@intento(A, "xlsx protegido con contraseña", "Dice que es un .xls antiguo y manda guardarlo como .xlsx, que es lo que ya es")
def _():
    return juzga(T2, b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 600, [("T1", 500)], bueno=True)

@intento(A, "un .ods de LibreOffice, que también empieza con PK", "Sale un error de Python, no un rechazo con motivo")
def _():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z: z.writestr("content.xml", "<x/>")
    return juzga(T2, b.getvalue(), [("T1", 500)], bueno=True)

@intento(A, "xlsx: título en el primer renglón y el encabezado en el tercero", "Muy común; se rechaza y dice «no conozco la columna», no que el encabezado va primero")
def _():
    return juzga(T2, xlsx([["Pesadas de diciembre"], [], ["Tarima", "Peso"], ["T1", 500]]), [("T1", 500)], bueno=True)

# ------------------------------------------------------------ A. renglones partidos y comillas

@intento(A, "csv: encabezado con coma de más al final y `1,250` sin comillas", "Peso entra como 1 y el 250 cae en la columna sin nombre, que se salta. Pierde 1,249 kg sin decirlo")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), fecha("Fecha"), numero("Peso", Kg)]), "Tarima,Fecha,Peso,\nT1,2026-12-01,1,250", [("T1", D(2026, 12, 1), 1250)])

@intento(A, "csv: `812,5` sin comillas y al lado una nota que puede ir vacía", "La revisión de números partidos solo busca tres cifras; las celdas vacías del final se quitan y el renglón cuadra")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)]), "Tarima,Peso,Nota\nT1,812,5,", [("T1", 812.5, None)])

@intento(A, "csv como lo saca Access: texto entre comillas y `1,250` sin comillas", "Basta una comilla en el renglón para que no se revise el número partido")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)]), 'Tarima,Peso,Nota\n"T1",1,250', [("T1", 1250, None)])

@intento(A, "csv: el mismo renglón sin comillas", "Aquí sí lo detecta")
def _():
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)]), 'Tarima,Peso,Nota\nT1,1,250', [("T1", 1250, None)])

@intento(A, "csv: `1,400` partido entre dos columnas de números, Peso y Tara", "Solo mira pares de número y texto. Peso 1, Tara 400 y la tara se va a la nota")
def _():
    t = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), numero("Tara", Kg), texto("Nota", vacia=True)])
    return juzga(t, "Tarima,Peso,Tara,Nota\nT1,1,400,20,", [("T1", 1400, 20, None)])

@intento(A, "csv: salto de renglón dentro de la clave", 'Parte por renglones antes de ver comillas: rechaza la mitad y la otra mitad entra como una tarima que no existe, `rota"`')
def _():
    return juzga(T2, 'Tarima,Peso\n"T1\nrota",500\nT2,600', [("T1\nrota", 500), ("T2", 600)])

@intento(A, "csv: salto de renglón en una nota; lo que sigue parece un renglón", "La segunda línea de la nota entra como tarima, y T1 no")
def _():
    t = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)])
    return juzga(t, 'Tarima;Peso;Nota\nT1;500;"cambia por:\nT9;700;urge"', [("T1", 500, "cambia por:\nT9;700;urge")])

@intento(A, "csv: tabulador vertical dentro de una nota (viene de Word o Access)", "Corta el renglón ahí: T1 entra con la nota a medias, y el rechazo dice renglón 3, que en el archivo es T2 y está bien")
def _():
    t = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)])
    return juzga(t, "Tarima;Peso;Nota\nT1;500;uno\x0bdos\nT2;600;", [("T1", 500, "uno\x0bdos"), ("T2", 600, None)])

@intento(A, 'csv: pulgadas, `Tubo 2"` sin comillas de más', "La comilla de en medio se respeta")
def _():
    return juzga(T2, 'Tarima;Peso\nTubo 2";5', [('Tubo 2"', 5)])

@intento(A, "csv: al renglón le falta la última celda, que puede ir vacía", "Algunos programas omiten los separadores del final; se rechaza y culpa a «un número partido»")
def _():
    t = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)])
    return juzga(t, "Tarima;Peso;Nota\nT1;500", [("T1", 500, None)], bueno=True)

@intento(A, "csv con encabezado de punto y coma y renglones de coma", "No cuadran las celdas")
def _():
    return juzga(T2, "Tarima;Peso\nT1,500", [("T1", 500)])

@intento(A, "lista de SAP separada por `|`", "No reconoce `|`; dice que no conoce la columna «|Tarima|Peso|» y no que el separador no se admite")
def _():
    return juzga(T2, "|Tarima|Peso|\n|T1|500|", [("T1", 500)], bueno=True)

@intento(A, 'csv: claves como `="00123"`, para que Excel no quite los ceros', "Se rechaza como fórmula, aunque el valor está a la vista")
def _():
    return juzga(T2, 'Tarima;Peso\n="00123";500', [("00123", 500)], bueno=True)

# ------------------------------------------------------------ A. números en texto

def _num(t, vale=None, **k):
    return juzga(T2, f"Tarima;Peso\nT1;{t}", [("T1", t if vale is None else vale)], **k)

@intento(A, "`(500)`, negativo de contabilidad", "No es un número")
def _(): return _num("(500)", -500)

@intento(A, "`500-`, negativo de SAP con el signo al final", "Seguro, pero SAP siempre los saca así, y «escribe solo la cifra, sin signos» invita a quitar el menos")
def _(): return _num("500-", -500, bueno=True)

@intento(A, "`500` con el signo menos tipográfico", "No es un número")
def _(): return _num("\u2212500", -500)

@intento(A, "`15%` en texto", "No es un número")
def _(): return _num("15%", "15%")

@intento(A, "`$1,250.00`", "Formato de moneda común en CSV; se rechaza y el mensaje dice qué hacer")
def _(): return _num("$1,250.00", 1250, bueno=True)

@intento(A, "`1,250.50`, sin duda posible", "Entra bien")
def _(): return _num("1,250.50", 1250.5)

@intento(A, "`0,250`", "Solo se puede leer como un cuarto")
def _(): return _num("0,250", 0.25)

@intento(A, "`1 250` con espacio duro de miles", "No es un número")
def _(): return _num("1\u00a0250", 1250)

@intento(A, "`812.500`, como saca SAP los kilos", "Ambiguo; el README manda usar `decimal=`")
def _(): return _num("812.500", 812.5)

@intento(A, "`decimal='.'` y una celda dice `1.250,5`", "El archivo contradice a la persona: avisa y no entra lo dudoso")
def _(): return juzga(T2, "Tarima;Peso\nT1;1,250\nT2;1.250,5", [("T2", 1250.5)], decimal=".")

@intento(A, "`decimal='coma'`, mal escrito", "No se valida, pero lo dudoso sigue sin entrar")
def _(): return juzga(T2, "Tarima;Peso\nT1;1,250", [], decimal="coma")

# ------------------------------------------------------------ A. fechas

@intento(A, "`orden='mdy'` (así se escribe en inglés) y `10/12/2026`", "`orden` no se valida: cualquier otra palabra se lee como día primero. Entra 10 de diciembre en vez de 12 de octubre. mypy lo marca; al correr, nada")
def _(): return juzga(TF, "Tarima;Fecha\nT1;10/12/2026", [("T1", D(2026, 10, 12))], orden="mdy")

@intento(A, "`orden='MDA'` en mayúsculas", "Lo mismo, por solo escribirlo en mayúsculas")
def _(): return juzga(TF, "Tarima;Fecha\nT1;10/12/2026", [("T1", D(2026, 10, 12))], orden="MDA")

@intento(A, "encabezado `Fecha (aaaa-dd-mm)` y `2026-10-12`", "El encabezado dice año-día-mes, se acepta y se lee al revés")
def _(): return juzga(TF, "Tarima;Fecha (aaaa-dd-mm)\nT1;2026-10-12", [("T1", D(2026, 12, 10))])

@intento(A, "encabezado `Fecha (mm/dd/aaaa)` y `10/12/2026`", "Respeta el encabezado")
def _(): return juzga(TF, "Tarima;Fecha (mm/dd/aaaa)\nT1;10/12/2026", [("T1", D(2026, 10, 12))])

@intento(A, "`orden='dma'` y otra celda dice `10/21/2026`", "Avisa y no entra la dudosa")
def _(): return juzga(TF, "Tarima;Fecha\nT1;10/12/2026\nT2;10/21/2026", [("T2", D(2026, 10, 21))], orden="dma")

@intento(A, "csv: unas fechas ISO y otras `21/12/2026` (Excel pudo voltear las ISO)", "Entra lo dudoso con aviso, pero resumen() dice «entraron 2» sin mencionarlo y el README no habla de `lectura.avisos`; la plantilla sí los enseña")
def _():
    b = "Tarima;Fecha\nT1;2026-10-12\nT2;21/12/2026"
    r, v = juzga(TF, b, [("T1", D(2026, 12, 10)), ("T2", D(2026, 12, 21))])
    return r, f"{v}; resumen(): «{TF.leer(b).resumen()}»"

@intento(A, "`21-dic-26`, como lo pone Excel en español", "Se rechaza por año corto. El mensaje dice qué hacer")
def _(): return juzga(TF, "Tarima;Fecha\nT1;21-dic-26", [("T1", D(2026, 12, 21))], bueno=True)

@intento(A, "`2026-12-21T03:00:00Z`, que en Monterrey es el día 20", "No la lee")
def _(): return juzga(TF, "Tarima;Fecha\nT1;2026-12-21T03:00:00Z", [("T1", D(2026, 12, 20))])

# ------------------------------------------------------------ A. claves, totales y otras tablas

@intento(A, "`PC-9` y `pc–9`", "Son la misma y no entra ninguna")
def _(): return juzga(T2, "Tarima;Peso\nPC-9;500\npc–9;700", [])

@intento(A, "clave repetida, y el segundo renglón trae una comilla sin cerrar", "El README dice «aunque un renglón venga mal, no entra ninguno»; la clave de ese renglón no se cuenta")
def _(): return juzga(T2, 'Tarima;Peso\nT1;500\nT1;"700', [])

@intento(A, "clave repetida, y una trae un carácter invisible", "El segundo se rechaza por el carácter, pero no se compara sin él: el primero entra como si fuera el único")
def _(): return juzga(T2, "Tarima;Peso\nT1;500\nT1\u200b;700", [])

@intento(A, "clave repetida con una A cirílica", "Se ven iguales y entran las dos. Raro fuera de textos copiados")
def _(): return juzga(T2, "Tarima;Peso\nA1;500\n\u04101;700", [])

@intento(A, "`unica_con` con una fecha escrita de dos maneras", "Compara el texto y no el día: el mismo renglón entra dos veces")
def _():
    t = Tabla("t", [texto("Tarima"), fecha("Fecha"), numero("Peso", Kg)], ("Tarima", "Fecha"))
    return juzga(t, "Tarima;Fecha;Peso\nT1;21/12/2026;500\nT1;21 dic 2026;700", [])

@intento(A, "xlsx: `unica_con` con fecha y hora, dos horas del mismo día", "Se guardan como el mismo día, y la repetida no se ve porque comparó con la hora")
def _():
    t = Tabla("t", [texto("Tarima"), fecha("Fecha"), numero("Peso", Kg)], ("Tarima", "Fecha"))
    return juzga(t, xlsx([["Tarima", "Fecha", "Peso"], ["T1", datetime(2026, 12, 1, 8), 500], ["T1", datetime(2026, 12, 1, 14), 700]]), [])

@intento(A, "`unica_con` cuando una de las columnas puede ir vacía y viene vacía", "Si falta una parte de la clave no se compara nada: dos renglones iguales entran los dos")
def _():
    t = Tabla("t", [texto("Pedido"), texto("Lote", vacia=True), numero("Piezas", Pza)], ("Pedido", "Lote"))
    return juzga(t, "Pedido;Lote;Piezas\nA1;;5\nA1;;5", [("A1", None, 5)])

@intento(A, "claves `0012` y `12`, distintas en su sistema", "Se toman como la misma y no entra ninguna; lo dice misma_clave, no el README")
def _(): return juzga(T2, "Tarima;Peso\n0012;500\n12;700", [("0012", 500), ("12", 700)], bueno=True)

@intento(A, "revisiones `1`, `1.0` y `1.00` como clave", "Se toman como la misma")
def _(): return juzga(T2, "Tarima;Peso\n1.0;500\n1.00;700", [("1.0", 500), ("1.00", 700)], bueno=True)

@intento(A, "renglón `Total` abajo, con `unica`", "No entra")
def _(): return juzga(T2, "Tarima;Peso\nT1;500\nTotal;500", [("T1", 500)])

@intento(A, "renglón `Total` abajo en una tabla sin clave", "El README dice «el total no entra»; solo se revisa en columnas clave. El total se suma otra vez")
def _(): return juzga(Tabla("t", [texto("Parte"), numero("Peso", Kg)]), "Parte;Peso\nP1;500\nP1;300\nTotal;800", [("P1", 500), ("P1", 300)])

@intento(A, "renglón `Totales` abajo, con `unica`", "La lista solo conoce «total», no el plural: entra una tarima de 1,100 kg que no existe")
def _(): return juzga(T2, "Tarima;Peso\nT1;500\nT2;600\nTotales;1100", [("T1", 500), ("T2", 600)])

@intento(A, "subtotal de Excel en inglés, `T1 Total`", "Solo se busca la palabra al principio")
def _(): return juzga(T2, "Tarima;Peso\nT1;500\nT1 Total;500", [("T1", 500)])

@intento(A, "renglón de total de SAP, con `*` en la clave", "SAP marca así los subtotales; entra como una tarima llamada «*»")
def _(): return juzga(T2, "Tarima;Peso\nT1;500\nT2;600\n*;1100", [("T1", 500), ("T2", 600)])

@intento(A, "abajo, otra tabla en libras: `Tarima;Peso (lb)`, con dos columnas", "Pide dos encabezados idénticos o dos columnas de medida; en una tabla de dos columnas no se cumple y las libras entran como kilos")
def _(): return juzga(T2, "Tarima;Peso (kg)\nT1;500\n\nTarima;Peso (lb)\nT2;1000", [("T1", 500), ("T2", "1000 lb")])

@intento(A, "abajo, otra tabla de piezas con una celda vacía en su encabezado", "Una celda vacía apaga la revisión: 40 piezas entran como 40 kg")
def _():
    t = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), fecha("Fecha", vacia=True)])
    return juzga(t, "Tarima;Peso;Fecha\nT1;500;2026-12-01\nParte;Piezas;\nP1;40;", [("T1", 500, D(2026, 12, 1)), ("P1", "40 piezas", None)])

@intento(A, "abajo, otra tabla completa de tres columnas", "La reconoce y no carga nada")
def _(): return juzga(T3, "Tarima;Peso;Fecha\nT1;500;2026-12-01\nParte;Piezas;Llega\nP1;40;2026-12-01", [])

@intento(A, "segundo renglón con las unidades, `ft3` donde van m3", "Un renglón de unidades con cifras no se reconoce: solo se rechaza el renglón 2 y los pies entran como metros")
def _():
    t = Tabla("t", [texto("Tarima", unica=True), numero("Volumen", M3)])
    return juzga(t, "Tarima;Volumen\n;ft3\nT1;35", [("T1", "35 ft3")])

@intento(A, "segundo renglón con las unidades, y `Unidad` en la clave", "Si la clave no está vacía tampoco se reconoce: libras como kilos")
def _(): return juzga(T2, "Tarima;Peso\nUnidad;lb\nT1;1000", [("T1", "1000 lb")])

@intento(A, "segundo renglón con las unidades, caso simple", "Lo reconoce y detiene la carga")
def _(): return juzga(T2, "Tarima;Peso\n;lb\nT1;1000", [])

# ------------------------------------------------------------ A. encabezados y unidades

@intento(A, "encabezado `Peso (lb)` donde van kilos", "Detiene la carga")
def _(): return juzga(T2, "Tarima;Peso (lb)\nT1;1000", [])

@intento(A, "encabezado `Peso` y el archivo viene en libras", "El README lo dice")
def _(): return juzga(T2, "Tarima;Peso\nT1;1000", [("T1", "1000 lb")], readme=True)

@intento(A, "encabezado `Potencia (MW)` en una columna de mW", "Las unidades se comparan sin mayúsculas: mega por mili, un factor de mil millones. Lo mismo con Mg y mg")
def _(): return juzga(Tabla("t", [texto("Motor", unica=True), numero("Potencia", Miliwatt)]), "Motor;Potencia (MW)\nM1;5", [("M1", "5 MW")])

@intento(A, "unidad declarada con `nombres = ('kilos')`, sin la coma; encabezado `Peso (l)`", "El texto se recorre letra por letra: «l», «k» u «o» pasan por kilos. mypy sí lo marca")
def _():
    class K(Unidad):
        nombre, nombres = "kg", ("kilos")
    return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", K)]), "Tarima;Peso (l)\nT1;5", [("T1", "5 litros")])

@intento(A, "encabezados Peso y Kilos, dos nombres de la misma columna", "Detiene la carga")
def _(): return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, "Kilos")]), "Tarima;Peso;Kilos\nT1;500;480", [])

@intento(A, "`Peso neto` junto a `Peso`", "Detiene la carga")
def _(): return juzga(T2, "Tarima;Peso;Peso neto\nT1;500;480", [])

@intento(A, "`ignora='Moneda'` como texto y no como lista", "Se recorre por letras; «Moneda» sigue sin conocerse y no carga")
def _(): return juzga(T2, "Tarima;Peso;Moneda\nT1;500;USD", [], ignora="Moneda")

@intento(A, "`viene_en` de cajas a piezas con `2.5` cajas", "La unidad de origen es entera y nadie lo revisa: media caja entra como 30 piezas")
def _():
    return juzga(Tabla("t", [texto("Parte", unica=True), numero("Piezas", Pza, viene_en=Conversion(Caja, Pza, 12))]), "Parte;Piezas\nP1;2.5", [])

@intento(A, "`viene_en` de libras y el encabezado dice kg", "Detiene la carga")
def _(): return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, viene_en=Conversion(Lb, Kg, "0.45359237"))]), "Tarima;Peso (kg)\nT1;500", [])

@intento(A, "límites con `viene_en`: 2000 lb con tope de 1000 kg", "Compara ya convertido: 907 kg entra")
def _(): return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, entre=(1, 1000), viene_en=Conversion(Lb, Kg, "0.45359237"))]), "Tarima;Peso\nT1;2000", [("T1", Fraction("907.18474"))])

# ------------------------------------------------------------ A. letras, errores de otros programas y otras entradas

@intento(A, "`MÃœLLER`: acentos ya dañados en el archivo", "Solo reconoce algunas parejas: se le van Ü, Ö, Ú y ß. En proveedores alemanes entra dañado")
def _(): return juzga(Tabla("t", [texto("Proveedor", unica=True)]), "Proveedor\nMÃœLLER".encode(), [("MÜLLER",)])

@intento(A, "`CAÃ±A`", "Lo reconoce")
def _(): return juzga(Tabla("t", [texto("Proveedor", unica=True)]), "Proveedor\nCAÃ±A".encode(), [])

@intento(A, "csv de MS-DOS (cp850), `Peña`", "Entra «Pe¤a», con aviso de revisar los acentos")
def _(): return juzga(Tabla("t", [texto("Proveedor", unica=True)]), "Proveedor\nPeña".encode("cp850"), [("Peña",)])

@intento(A, "csv UTF-16 con tabuladores («Texto Unicode» de Excel)", "Entra bien")
def _(): return juzga(T2, "Tarima\tPeso\nPeña\t500".encode("utf-16"), [("Peña", 500)])

@intento(A, "`#Error` y `#Eliminado` de Access en una clave", "La lista de errores es la de Excel; los de Access entran como texto bueno")
def _(): return juzga(T2, "Tarima;Peso\n#Error;500\n#Eliminado;600", [])

@intento(A, "`#¡CAMPO!` de Excel en una clave", "Error nuevo de Excel que no está en la lista")
def _(): return juzga(T2, "Tarima;Peso\n#¡CAMPO!;500", [])

@intento(A, "`-` en una columna de piezas que puede ir vacía", "Muy común para «nada»; se rechaza, y el mensaje dice qué hacer")
def _(): return juzga(Tabla("t", [texto("Parte", unica=True), numero("Piezas", Pza, vacia=True)]), "Parte;Piezas\nP1;-", [("P1", None)], bueno=True)

@intento(A, "renglones de pandas con una celda vacía (nan)", "Un nan detiene todo con ValueError, sin decir renglón ni columna")
def _(): return juzga(Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg, vacia=True)]), [["Tarima", "Peso"], ["T1", 500], ["T2", float("nan")]], [("T1", 500), ("T2", None)], bueno=True)

@intento(A, "lista que mezcla renglones ya partidos con uno en texto", "Los que son texto se quitan de la lista sin rechazo ni aviso: T1 desaparece. mypy no lo marca")
def _(): return juzga(T2, [["Tarima", "Peso"], "T1;500", ["T2", 600]], [("T1", 500), ("T2", 600)])

@intento(A, "clave capturada al azar: texto `4.41E+12` con `unica`", "No entra")
def _(): return juzga(T2, "Tarima;Peso\n4.41E+12;500", [])

# ------------------------------------------------------------ B. cantidades, tasas, conversiones

def _da_error(f):
    try:
        return False, repr(f())
    except Exception as x:
        return True, f"{type(x).__name__}: {str(x)[:80]}"

@intento(B, "`cantidad(5, Kg) + cantidad(5, Pesos)`", "Da UnidadDistinta")
def _():
    e, v = _da_error(lambda: cantidad(5, Kg) + cantidad(5, Pesos)); return (RECHAZA if e else PASA), v

@intento(B, "`max(kilos, pesos)`", "Da error al correr, como dice el README")
def _():
    e, v = _da_error(lambda: max(cantidad(5, Kg), cantidad(6, Pesos))); return (RECHAZA if e else PASA), v

@intento(B, "`cantidad(0, Kg) == 0` y `cantidad(5, Kg) == cantidad(5, Pesos)`", "`<` da error con otra unidad y `==` contesta False callado: `if faltan == 0: liberar` nunca libera, y `!=` siempre es cierto. mypy lo marca solo con --strict")
def _():
    r = (cantidad(0, Kg) == 0, cantidad(5, Kg) == cantidad(5, Pesos), cantidad(0, Kg) != 0)
    return (PASA if r == (False, False, True) else RECHAZA), f"da {r}"

@intento(B, "`dataclasses.replace(kilos, unidad=Pesos)`", "500 kg se vuelven 500 pesos sin conversión. Hay que pedirlo a propósito, pero nada lo detiene")
def _():
    x = dataclasses.replace(cantidad(500, Kg), unidad=Pesos); return PASA if str(x) == "500 pesos" else RECHAZA, str(x)

@intento(B, "`dataclasses.replace` para meter media pieza", "Vuelve a revisar y da NoEsEntera")
def _():
    e, v = _da_error(lambda: dataclasses.replace(cantidad(5, Pza), valor=Fraction(1, 2))); return (RECHAZA if e else PASA), v

@intento(B, "pickle y copy de una cantidad", "Regresa igual y sigue sumando solo con su unidad")
def _():
    c = cantidad("812.5", Kg); r = pickle.loads(pickle.dumps(c)) == c == copy.deepcopy(c)
    return SIN if r else PASA, f"iguales: {r}"

@intento(B, "`Tasa(0.07, Pza, Kg).techo(100 kg)`, con la clase y no con `tasa()`", "Tasa no revisa que el valor sea exacto, y Cantidad sí: 100 * 0.07 da 8 piezas en lugar de 7. mypy lo marca")
def _():
    v = Tasa(0.07, Pza, Kg).techo(cantidad(100, Kg)); return PASA if v.valor != 7 else SIN, str(v)

@intento(B, "`str(tasa(1234.567, Pesos, Kg))` y de 1234567", "Se escribe con seis cifras: en pantalla sale 1234.57 y 1.23457e+06. Una cantidad no se recorta así")
def _():
    v = str(tasa(1234.567, Pesos, Kg)), str(tasa(1234567, Pesos, Kg)); return PASA if v[0].startswith("1234.57 ") else SIN, f"{v[0]}; {v[1]}"

@intento(B, "`str(cantidad('0.0000004', Kg))`", "Se escribe «0 kg» y no es cero. Está a seis decimales; pocas veces importa")
def _():
    v = cantidad("0.0000004", Kg); return PASA if str(v) == "0 kg" and v.valor != 0 else SIN, str(v)

@intento(B, "`cantidad('1.250', Kg)` con lo que alguien tecleó", "El lector no acepta «1.250» por ambiguo; aquí entra como uno y cuarto sin decir nada")
def _():
    v = cantidad("1.250", Kg); return PASA if v.valor == Fraction(5, 4) else RECHAZA, str(v)

@intento(B, "`medio_arriba(1.005, 2)` con un decimal de Python", "Da 1.00 y no 1.01: no convierte a exacto como lo demás. mypy lo marca")
def _():
    v = medio_arriba(1.005, 2); return PASA if v != Fraction("1.01") else SIN, str(float(v))

@intento(B, "`cantidad(-2.5, Pesos).redondear(0)`", "Da -2: hacia arriba, como dice el nombre. En notas de crédito puede sorprender")
def _():
    v = cantidad(-2.5, Pesos).redondear(0); return SIN if v.valor == -2 else PASA, str(v)

@intento(B, "siete piezas entre dos", "Da NoEsEntera")
def _():
    e, v = _da_error(lambda: cantidad(7, Pza) / 2); return (RECHAZA if e else PASA), v

@intento(B, "`total_o_falta` con un None", "Da None")
def _():
    v = total_o_falta([cantidad(1, Kg), None], Kg); return SIN if v is None else PASA, str(v)

@intento(B, "`sum([kilos, kilos])`", "Da error, pero de Python, y no sugiere `total`")
def _():
    e, v = _da_error(lambda: sum([cantidad(1, Kg), cantidad(2, Kg)])); return (DEMAS if e else SIN), v

@intento(B, "Streamlit vuelve a correr el guion: la clase Kg se define otra vez", "Una cantidad guardada en la sesión ya no suma: «5 kg con 3 kg». Seguro, pero el mensaje no se entiende")
def _():
    def corre():
        class Kg(Unidad): nombre = "kg"
        return Kg
    e, v = _da_error(lambda: cantidad(5, corre()) + cantidad(3, corre())); return (DEMAS if e else SIN), v

# ------------------------------------------------------------ B. vigencias

PESADA = Vence(cantidad("812.5", Kg), desde=D(2026, 12, 1), dias=7)

@intento(B, "`pesada.valor`", "No existe")
def _():
    e, v = _da_error(lambda: PESADA.valor); return (RECHAZA if e else PASA), v

@intento(B, "`pesada.al(hoy).valor` de un dato vencido", "Vigente y Vencido llaman igual a su valor: el vencido se lee sin mirar cuál de los dos llegó, y mypy no lo marca")
def _():
    r = PESADA.al(HOY); return (PASA if isinstance(r, Vencido) and r.valor.valor == Fraction("812.5") else RECHAZA), f"{getattr(r, 'era', None)}, vencido hace {r.hace}"

@intento(B, "`Vence` con datetime: del día 1 a las 23:00, 7 días, visto el 9 a las 8:00", "Cuenta horas y no días: dice Vigente, y la documentación dice «ya no el 9». mypy no lo marca, un datetime es un date")
def _():
    r = Vence(1, datetime(2026, 12, 1, 23), 7).al(datetime(2026, 12, 9, 8)); return (PASA if isinstance(r, Vigente) else SIN), repr(r)

@intento(B, "`desde` en UTC y `hoy` con hora de Monterrey", "Resta instantes: el día 9 en Monterrey todavía dice Vigente")
def _():
    mty = timezone(timedelta(hours=-6))
    r = Vence(1, datetime(2026, 12, 2, 5, tzinfo=timezone.utc), 7).al(datetime(2026, 12, 9, 8, tzinfo=mty))  # el 2 a las 5 UTC es el 1 a las 23 en Monterrey
    return (PASA if isinstance(r, Vigente) else SIN), repr(r)

@intento(B, "`desde` es date y `hoy` es datetime.now()", "Da error de tipos de Python")
def _():
    e, v = _da_error(lambda: PESADA.al(datetime(2026, 12, 21, 9))); return (RECHAZA if e else SIN), v

@intento(B, "`leer(hoy=datetime.now())` con `hasta_hoy`", "Da un TypeError de Python que no dice que se pase date.today()")
def _():
    return juzga(T3, "Tarima;Peso;Fecha\nT1;500;2026-12-01", [("T1", 500, D(2026, 12, 1))], bueno=True, hoy=datetime(2026, 12, 21, 9))

@intento(B, "pickle y copy de un Vence", "No se salta la protección: ni siquiera se puede copiar. No se puede guardar en una caché de Streamlit, y el mensaje habla de otra cosa")
def _():
    e, v = _da_error(lambda: pickle.loads(pickle.dumps(PESADA))); e2, _v = _da_error(lambda: copy.copy(PESADA))
    return (DEMAS if e and e2 else SIN), v

@intento(B, "`el_mas_nuevo` con un dato que dice ser de 2099", "Gana el del futuro y se pierde el bueno, pero al leerlo da DelFuturo")
def _():
    r = el_mas_nuevo(PESADA, Vence(cantidad(1, Kg), D(2099, 1, 1), 7)); e, v = _da_error(lambda: r.al(HOY)); return (RECHAZA if e else PASA), v

@intento(B, "`con_vigencia(9999)` para revivir un dato vencido", "Es lo que se pidió, y se ve en el código")
def _():
    r = PESADA.con_vigencia(9999).al(HOY); return SIN, type(r).__name__

@intento(B, "`print(pesada)` de un dato vencido", "Enseña el valor sin preguntar qué día es hoy, pero con su fecha y su vigencia al lado")
def _(): return SIN, str(PESADA)

# ------------------------------------------------------------ C. recorrer

def _recorre(revisar, actualizar=lambda m, e: m + e, inicio=lambda: 0, **k):
    try:
        return True, repr(recorrer(inicio, actualizar, lambda r, m: 1, revisar, **k))
    except AssertionError as x:
        return False, f"{type(x).__name__}: {str(x)[:90]}".replace("\n", " ")

@intento(C, "recorrer: la regla compara y se olvida el `return`", "Regresa None y se toma por cumplida: la regla nunca revisó nada y dice que todo está bien")
def _():
    def regla(a, e, d): d < 5
    ok, v = _recorre(regla); return (PASA if ok else RECHAZA), v

@intento(C, "recorrer: la regla regresa 0 o una lista vacía", "Dice «falla si da falso», y solo cuenta el False exacto. Lo mismo con el falso de numpy y pandas")
def _():
    ok, v = _recorre(lambda a, e, d: 0); return (PASA if ok else RECHAZA), v

@intento(C, "recorrer: la herramienta cambia el modelo en su lugar", "`antes` y `despues` son el mismo objeto: una regla como «no se pierde ninguna» nunca falla, y no se avisa")
def _():
    def quita(m, e):
        m.pop() if m else None; return m
    ok, v = _recorre(lambda a, e, d: len(a) == len(d), quita, lambda: [1, 2, 3]); return (PASA if ok else RECHAZA), v

@intento(C, "recorrer: `corridas=0` o `pasos=0`", "Cero acciones y termina bien")
def _():
    ok, v = _recorre(lambda a, e, d: False, corridas=0); return (PASA if ok else RECHAZA), v

@intento(C, "recorrer: el modelo del inicio ya rompe la regla", "Solo se revisa después de cada acción, y así está escrito; si la primera acción lo compone, no se ve")
def _():
    ok, v = _recorre(lambda a, e, d: d >= 0, lambda m, e: 0, lambda: -5); return (SIN if ok else RECHAZA), v

@intento(C, "recorrer: regla que sí falla", "Falla y enseña una sola acción")
def _():
    ok, v = _recorre(lambda a, e, d: d < 1); return (PASA if ok else RECHAZA), v

@intento(C, "recorrer: `exige` algo que nunca pasa", "Falla, como promete")
def _():
    ok, v = _recorre(lambda a, e, d: True, exige={"salidas": (lambda a, e, d: False, 1)}); return (PASA if ok else RECHAZA), v

@intento(C, "recorrer: `inicio` regresa siempre la misma lista", "Sí dice que falla, pero la serie «más corta» que enseña no falla empezando de cero")
def _():
    comun: list = []
    try:
        recorrer(lambda: comun, lambda m, e: (m.append(e), m)[1], lambda r, m: "sube", lambda a, e, d: len(d) < 5, corridas=1)
    except ReglaRota as x:
        n = str(x).count("sube"); return SIN, f"enseña {n} acción; hacen falta 5"
    return SIN, "no falló"

# ------------------------------------------------------------ C. ensuciar

@intento(C, "ensuciar: archivo de comas con el `sep=';'` de fábrica", "No parte las celdas: cambia el renglón entero o lo repite, y nunca ensucia un número o una fecha en su lugar. La prueba pasa sin haber probado eso, y no avisa")
def _():
    def motivos(con, **k):
        r = random.Random(0); bueno = [con.join(x) for x in (("Tarima", "Peso", "Fecha"), ("T1", "500", "2026-12-01"), ("T2", "600", "2026-12-02"))]
        return {x.clave for _ in range(1000) for x in T3.leer(ensuciar(r, bueno, **k), hoy=HOY).rechazos}
    mal, bien = motivos(","), motivos(",", sep=",")
    return (PASA if len(mal) < len(bien) / 2 else SIN), f"motivos de rechazo que alcanza: {sorted(mal)}; con sep=',': {len(bien)} motivos"

@intento(C, "ensuciar: con el separador correcto, ¿sale alguno limpio?", "Ninguno sale idéntico al bueno")
def _():
    bueno = ["Tarima;Peso;Fecha", "T1;500;2026-12-01", "T2;600;2026-12-02"]
    r = random.Random(0); n = sum(ensuciar(r, bueno) == bueno for _ in range(1000)); return SIN, f"{n} de 1000 idénticos"

@intento(C, "ensuciar: archivo con solo el encabezado", "Truena con un error de random")
def _():
    e, v = _da_error(lambda: ensuciar(random.Random(0), ["Tarima;Peso"])); return (DEMAS if e else SIN), v

# ------------------------------------------------------------ C. datosfirmes errores

def _errores(reglas: str, prueba: str, args=(), espera=None):
    with tempfile.TemporaryDirectory(dir=AQUI) as t:
        c = Path(t) / "caso"; c.mkdir()
        (c / "reglas.py").write_text(textwrap.dedent(reglas), encoding="utf-8")
        (c / "prueba.py").write_text(textwrap.dedent(prueba), encoding="utf-8")
        if espera is not None:
            dice: list = []; p = medir(c / "reglas.py", f"{sys.executable} -B prueba.py", espera=espera, dice=dice.append)
            return int(bool(p)), dice[-1]
        r = subprocess.run([sys.executable, "-B", "-m", "datosfirmes", "errores", str(c / "reglas.py"), "--pruebas", f"{sys.executable} -B prueba.py", *args], capture_output=True, text=True)
        return r.returncode, ((r.stdout + r.stderr).strip().splitlines() or [""])[-1]

@intento(C, "errores: reglas que multiplican y usan `in`, con una prueba que no prueba nada", "No sabe cambiar `*`, `/`, `in` ni `is`: dice «0 de 0» y termina con código 0, como si todo estuviera bien")
def _():
    c, v = _errores("def costo(kg, precio): return kg * precio\ndef libre(t, usadas): return t not in usadas\n", "import reglas\n"); return (PASA if c == 0 else RECHAZA), v

@intento(C, "errores: el tope está en el valor de fábrica, `def cabe(kg, tope=2000)`", "Los valores de fábrica de los parámetros no se tocan ni se dice: el tope sin probar pasa como cuidado")
def _():
    c, v = _errores("def cabe(kg, tope=2000): return kg <= tope\n", "import reglas\nassert reglas.cabe(5, 5) and not reglas.cabe(6, 5)\n"); return (PASA if c == 0 else RECHAZA), v

@intento(C, "errores: el factor está en texto, `'0.45359237'`, como en el README", "Los números en texto y las reglas en un lambda del módulo no se cambian; lo que nadie prueba no aparece")
def _():
    c, v = _errores("FACTOR = '0.45359237'\nes_pesada = lambda kg: kg >= float(FACTOR)\n", "import reglas\n"); return (PASA if c == 0 else RECHAZA), v

@intento(C, "errores: `--salta` con todas las funciones, o `--cuantos 0`", "«0 de 0» y código 0")
def _():
    c, v = _errores("def cabe(kg): return kg <= 2000\n", "import reglas\n", ("--cuantos", "0")); return (PASA if c == 0 else RECHAZA), v

@intento(C, "errores: el error hace lenta la prueba y se acaba el tiempo", "Un tiempo agotado cuenta como detenido. Es la costumbre en estas herramientas; faltaría contarlo aparte, porque aquí la prueba no revisa nada")
def _():
    c, v = _errores("import time\ndef espera(): return 0\n", "import reglas, time\ntime.sleep(5 * reglas.espera())\n", espera=2); return SIN, v

@intento(C, "errores: prueba floja sobre un `<=`", "La señala y termina con código 1")
def _():
    c, v = _errores("def cabe(kg): return kg <= 2000\n", "import reglas\nassert reglas.cabe(5)\n"); return (PASA if c == 0 else RECHAZA), v

@intento(C, "errores: reglas en `src/` y pruebas en `tests/`", "Copia solo la carpeta del archivo: las pruebas no están y dice «las pruebas fallan: arréglalas», cuando pasan")
def _():
    with tempfile.TemporaryDirectory(dir=AQUI) as t:
        c = Path(t) / "p"; (c / "src").mkdir(parents=True); (c / "tests").mkdir()
        (c / "src/reglas.py").write_text("def cabe(kg): return kg <= 2000\n")
        (c / "tests/prueba.py").write_text("import sys; sys.path.insert(0, 'src')\nimport reglas\nassert reglas.cabe(2000) and not reglas.cabe(2001)\n")
        solo = subprocess.run([sys.executable, "-B", "tests/prueba.py"], cwd=c).returncode
        r = subprocess.run([sys.executable, "-B", "-m", "datosfirmes", "errores", "src/reglas.py", "--pruebas", f"{sys.executable} -B tests/prueba.py"], cwd=c, capture_output=True, text=True)
        return (DEMAS if solo == 0 and r.returncode else SIN), (r.stdout + r.stderr).strip()[-90:]


def main() -> None:
    tabla = "--tabla" in sys.argv
    cuenta: dict = {}
    if tabla:
        print("| # | Parte | Qué intenta | Resultado | Por qué | Lo que se vio |\n|---|---|---|---|---|---|")
    for n, (g, que, porque, f) in enumerate(INTENTOS, 1):
        try:
            r, visto = f()
        except Exception as x:      # desde la 0.2 varios errores de uso se detienen al declararlos
            r, visto = RECHAZA, f"{type(x).__name__}: {x}"
        visto = " ".join("".join(x if x.isprintable() else f"\\x{ord(x):02x}" for x in visto.replace("\n", "⏎")).split())
        cuenta.setdefault(r, {}).setdefault(g, 0); cuenta[r][g] += 1
        if tabla:
            limpio = lambda t: t.replace("|", "\\|")
            print(f"| {n} | {g} | {limpio(que)} | {'**PASA**' if r == PASA else r} | {limpio(porque)} | {limpio(visto)} |")
        else:
            print(f"{n:3} {g} {r:21} {que}\n      {visto}")
    print()
    for r in (PASA, RECHAZA, AVISA, SIN, README, DEMAS):
        c = cuenta.get(r, {})
        print(f"{'- ' if tabla else ''}{r}: {sum(c.values())} (A {c.get(A, 0)}, B {c.get(B, 0)}, C {c.get(C, 0)})")
    print(f"{'- ' if tabla else ''}total: {len(INTENTOS)} (A {sum(i[0] == A for i in INTENTOS)}, B {sum(i[0] == B for i in INTENTOS)}, C {sum(i[0] == C for i in INTENTOS)})")


if __name__ == "__main__":
    main()
