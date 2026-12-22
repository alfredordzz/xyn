"""Clear to Build: qué órdenes se pueden armar hoy con lo que hay contado.

Las reglas R1 a R6 están en especificacion.md. Aquí no hay pantalla. Ante la duda, una
orden no sale LISTA.
"""

from __future__ import annotations

import csv
import io
import re
import unicodedata
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import product
from typing import Any

import openpyxl  # type: ignore[import-untyped]
from datosfirmes import (
    Cantidad, Fila, Tabla, Unidad, Vence, Vencido, Vigente, cantidad, fecha, numero, tasa, texto,
)

DIAS_CONTEO = 10
CUARENTENA = "cuarentena"


class Pieza(Unidad):
    nombre, nombres = "pieza", ("piezas", "pza", "pzas", "pz")
    entera = True


class Armado(Unidad):
    nombre, nombres = "unidad", ("unidades",)
    entera = True


class PorCiento(Unidad):
    nombre, nombres = "%", ("por ciento", "porciento")


class Nivel(Unidad):
    """La prioridad no tiene unidad, pero `numero` exige una."""

    nombre, nombres = "nivel", ("niveles",)
    entera = True


TABLAS = {
    "lista": Tabla("lista", [
        texto("Producto"),
        texto("Parte"),
        numero("Por unidad", Pieza, entre=(1, 1000)),
        numero("Merma", PorCiento, entre=(0, 50), vacia=True),
    ]),
    "inventario": Tabla("inventario", [
        texto("Parte"),
        texto("Ubicacion"),
        numero("Hay", Pieza, entre=(0, 1_000_000)),
        fecha("Contado", hasta_hoy=True),
    ]),
    "ordenes": Tabla("ordenes", [
        texto("Orden", unica=True),
        texto("Producto"),
        numero("Cantidad", Armado, entre=(1, 10_000)),
        fecha("Fecha"),
        numero("Prioridad", Nivel, entre=(1, 9)),
    ]),
    "llegadas": Tabla("llegadas", [
        texto("Pedido"),
        texto("Parte"),
        numero("Cantidad", Pieza, entre=(1, 1_000_000)),
        fecha("Promesa"),
    ]),
}

# Las columnas que juntas no se repiten, y todas las que son clave de algo.
UNICAS = {
    "lista": ("Producto", "Parte"),
    "inventario": ("Parte", "Ubicacion"),
    "ordenes": ("Orden",),
    "llegadas": ("Pedido", "Parte"),
}
CLAVES = {**UNICAS, "ordenes": ("Orden", "Producto")}


class _ConLlaves:
    """Deja leer cada campo como atributo o como llave: x.orden y x["orden"]."""

    def __getitem__(self, campo: str) -> Any:
        try:
            return getattr(self, campo)
        except AttributeError:
            raise KeyError(campo) from None


@dataclass(frozen=True)
class Resultado(_ConLlaves):
    orden: str
    estado: str
    faltan: dict[str, int]


@dataclass(frozen=True)
class Rechazo(_ConLlaves):
    archivo: str
    renglon: int
    motivo: str = field(default="", compare=False)


@dataclass(frozen=True)
class Informe(_ConLlaves):
    ordenes: list[Resultado]
    rechazos: list[Rechazo]
    detenido: str


# Claves de texto

_GUIONES = re.compile("[\u2010-\u2015\u2212]")
_OTRO_TOTAL = re.compile(r"(grand\s+total|sub[\s-]*total(es)?|total(es)?|sum)\b", re.IGNORECASE)
_FECHA_DE_EXCEL = re.compile(r"\d{4}-\d\d-\d\d \d\d:|\d\d:\d\d:\d\d")


def clave(escrito: str) -> str:
    """La misma clave aunque cambien mayúsculas, espacios de más o el tipo de guion."""
    limpio = _GUIONES.sub("-", unicodedata.normalize("NFC", escrito))
    return " ".join(limpio.split()).casefold()


def clave_floja(escrito: str) -> str:
    """Además junta 007 con 7, y no ve comillas sueltas. Solo sirve para dudar, nunca para sumar piezas."""
    visible = "".join(c for c in escrito if unicodedata.category(c) != "Cf" and c != '"')
    una = clave(visible)
    if re.fullmatch(r"[0-9]+(\.[0-9]+)?", una):
        return format(Decimal(una).normalize(), "f")
    return una


def _encabezado(escrito: str) -> str:
    sin_unidad = re.sub(r"\(.*?\)", "", escrito)
    partes = unicodedata.normalize("NFD", clave(sin_unidad))
    return "".join(c for c in partes if not unicodedata.combining(c)).strip()


# Lectura


@dataclass
class _Archivo:
    filas: list[Fila] = field(default_factory=list)
    malos: dict[int, str] = field(default_factory=dict)
    detenido: str = ""
    # De la lista: productos que no se sabe bien qué llevan, en clave floja.
    dudosos: set[str] = field(default_factory=set)
    todo_dudoso: bool = False
    # Por cada renglón partido, los productos de que pudo hablar.
    partidos: list[set[str]] = field(default_factory=list)


@dataclass
class _Crudo:
    """El archivo sin interpretar: hace falta para saber de qué hablaba un renglón que no entró."""

    lugar: dict[str, int] = field(default_factory=dict)
    ancho: int = 0  # sin las celdas vacías del final
    ancho_total: int = 0
    encabezado: int = 0
    es_excel: bool = False
    renglones: dict[int, list[str]] = field(default_factory=dict)
    en_porcentaje: set[int] = field(default_factory=set)


def _a_texto(valor: Any) -> str:
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


_FIN_DE_LINEA = re.compile(r"\r\n|\r|\n")


def _sin_renglones(datos: str | bytes, cuales: set[int]) -> str:
    """El mismo texto con esos renglones en blanco, para que los demás no cambien de número."""
    lineas = _FIN_DE_LINEA.split(_decodificar(datos))
    return "\n".join("" if i in cuales else x for i, x in enumerate(lineas, start=1))


def _decodificar(datos: str | bytes) -> str:
    if isinstance(datos, str):
        return datos.removeprefix("\ufeff")
    if datos.startswith((b"\xff\xfe", b"\xfe\xff")):
        return datos.decode("utf-16", errors="replace")
    try:
        return datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        return datos.decode("cp1252", errors="replace")


def _crudo(datos: str | bytes, columnas: tuple[str, ...]) -> _Crudo:
    crudo = _Crudo()
    if isinstance(datos, bytes) and datos.startswith(b"PK"):
        crudo.es_excel = True
        hoja = openpyxl.load_workbook(io.BytesIO(datos), data_only=True).worksheets[0]
        for i, fila in enumerate(hoja.iter_rows(min_row=1), start=1):
            crudo.renglones[i] = [_a_texto(celda.value) for celda in fila]
            # Excel enseña 2% y guarda 0.02, y la biblioteca lee 0.02 por ciento.
            if any(isinstance(c.value, (int, float)) and c.value != 0 and "%" in str(c.number_format)
                   for c in fila):
                crudo.en_porcentaje.add(i)
    else:
        contenido = _decodificar(datos)
        lineas = _FIN_DE_LINEA.split(contenido)
        primera = next((x for x in lineas if x.strip() and not x.lower().startswith("sep=")), "")
        separador = max(",;\t", key=primera.count)
        crudo.renglones = {i: next(csv.reader([linea], delimiter=separador), [])
                           for i, linea in enumerate(lineas, start=1)}
    for renglon, celdas in crudo.renglones.items():
        titulos = [_encabezado(c) for c in celdas]
        if all(_encabezado(c) in titulos for c in columnas):
            crudo.lugar = {c: titulos.index(_encabezado(c)) for c in columnas}
            crudo.encabezado = renglon
            crudo.ancho_total = len(celdas)
            crudo.ancho = max(i for i, t in enumerate(titulos, start=1) if t)
            break
    return crudo


def _claves_raras(valores: Iterable[str]) -> dict[str, str]:
    """Los valores que son un total o que Excel cambió, con su motivo.

    La biblioteca solo lo revisa en una columna `unica=True`, y aquí casi ninguna lo es por
    sí sola: se le pasan los valores en una tabla de una columna.
    """
    distintos = sorted({" ".join(v.split()) for v in valores if v.strip()})
    hoja = io.StringIO()
    csv.writer(hoja, quoting=csv.QUOTE_ALL).writerows([["Clave"], *([v] for v in distintos)])
    raras = {v: "parece un renglón de total" for v in distintos if _OTRO_TOTAL.match(v)}
    raras |= {v: "es una fecha o una hora de Excel" for v in distintos if _FECHA_DE_EXCEL.match(v)}
    if distintos:
        lectura = Tabla("claves", [texto("Clave", unica=True)]).leer(hoja.getvalue())
        if lectura.detenida:
            raise ValueError(lectura.resumen())
        for r in lectura.rechazos:
            if not r.motivo.startswith("también viene"):
                raras[distintos[r.renglon - 2]] = r.motivo
    return raras


def _candidatos(celdas: list[str], lugar: int, ancho: int) -> set[str]:
    """Qué pudo decir una columna si al renglón le sobran o le faltan celdas."""
    de_mas = max(len(celdas) - ancho, 0)
    posibles = {",".join(celdas[lugar:lugar + 1 + de_mas])}
    for i in (lugar, len(celdas) - ancho + lugar):
        if 0 <= i < len(celdas):
            posibles.add(celdas[i])
    return {p for p in posibles if p.strip()}


_LAS_NUESTRAS = re.compile(r"[%#]|por ?ciento|percent|(piezas?|pzas?|pz|unidad(es)?|units?|pieces?|pcs?|each|ea)\.?")
_OTRAS_UNIDADES = re.compile(
    r"(docenas?|dozens?|pares|pairs?|cajas?|box(es)?|millar(es)?|miles|cientos?|kits?|juegos?|rollos?|paquetes?"
    r"|metros?|kilos?|litros?|gramos?|libras?|kgs?|gr?|mg|lbs?|oz|lts?|l|ml|m|mm|cm|km|m2|m3|ft|in)\.?")


def _unidad_en(celdas: list[str], llaves: list[int], cual: re.Pattern[str]) -> bool:
    return any(cual.fullmatch(_encabezado(c)) for i, c in enumerate(celdas) if i not in llaves)


def _leer(nombre: str, datos: str | bytes, hoy: date) -> _Archivo:
    lectura = TABLAS[nombre].leer(datos, hoy=hoy)
    detenido = "; ".join(r.motivo for r in lectura.rechazos) or "no se pudo leer"
    if lectura.detenida and "parece decir las unidades" not in detenido:
        return _Archivo(detenido=detenido)

    crudo = _crudo(datos, CLAVES[nombre])
    llaves = list(crudo.lugar.values())
    primero = next((celdas for renglon, celdas in crudo.renglones.items()
                    if renglon > crudo.encabezado and any(c.strip() for c in celdas)), [])
    if _unidad_en(primero, llaves, _OTRAS_UNIDADES):
        return _Archivo(detenido="el primer renglón bajo el encabezado dice otra unidad")

    # Un «tres» en el primer dato detiene todo el archivo, porque la biblioteca lo toma por
    # un renglón de unidades. Si no lo parece, se aparta ese renglón y se leen los demás.
    apartados: dict[int, str] = {}
    while lectura.detenida and "parece decir las unidades" in lectura.rechazos[0].motivo:
        renglon = lectura.rechazos[0].renglon
        celdas = crudo.renglones.get(renglon, [])
        sin_clave = any(i >= len(celdas) or not celdas[i].strip() for i in llaves)
        if crudo.es_excel or renglon in apartados or sin_clave or _unidad_en(celdas, llaves, _LAS_NUESTRAS):
            break
        apartados[renglon] = "trae letras donde va un número"
        lectura = TABLAS[nombre].leer(_sin_renglones(datos, set(apartados)), hoy=hoy)
    if lectura.detenida:
        return _Archivo(detenido="; ".join(r.motivo for r in lectura.rechazos))

    malos = dict(apartados)
    partidos: dict[int, str] = {}
    for r in lectura.rechazos:
        malos.setdefault(r.renglon, f"{r.columna}: {r.motivo}" if r.columna else r.motivo)
        if not r.columna:
            partidos[r.renglon] = r.motivo
    for renglon in crudo.en_porcentaje:
        malos.setdefault(renglon, "trae un porcentaje de Excel, que guarda 2% como 0.02: escribe solo la cifra")

    filas = {f.renglon: f for f in lectura.filas}

    def posibles(renglon: int, columna: str) -> set[str]:
        """Lo que dice una clave; varias opciones si el renglón viene partido, ninguna si no se sabe."""
        if renglon in filas:
            return {filas[renglon].texto(columna)}
        celdas = crudo.renglones.get(renglon, [])
        if columna not in crudo.lugar:
            return set()
        lugar = crudo.lugar[columna]
        if renglon in partidos:
            dicho = re.search(r"trae (\d+) celda", partidos[renglon])
            cuantas = int(dicho[1]) if dicho else 0
            if cuantas > len(celdas) or any(c.strip() for c in celdas[cuantas:]):
                return set()
            return _candidatos(celdas[:cuantas], lugar, crudo.ancho)
        if lugar >= len(celdas) or not celdas[lugar].strip():
            return set()
        if len(celdas) > crudo.ancho_total:  # la biblioteca no cuenta una celda vacía de más al final
            return _candidatos(celdas, lugar, crudo.ancho_total)
        return {celdas[lugar]}

    todos = set(filas) | set(malos)
    raras = _claves_raras(v for x in todos for c in CLAVES[nombre] for v in posibles(x, c))

    def rara(renglon: int, columna: str) -> str:
        if renglon in partidos:
            return ""
        return next((raras[v] for p in posibles(renglon, columna)
                     if (v := " ".join(p.split())) in raras), "")

    for renglon in todos:
        for columna in CLAVES[nombre]:
            if motivo := rara(renglon, columna):
                malos.setdefault(renglon, f"{columna}: {motivo}")

    # La misma clave dos veces: no entra ninguna, aunque una venga mal por otra cosa.
    donde: dict[tuple[str, ...], set[int]] = defaultdict(set)
    for renglon in todos:
        for juntas in product(*(posibles(renglon, c) for c in UNICAS[nombre])):
            donde[tuple(clave_floja(v) for v in juntas)].add(renglon)
    for renglones in donde.values():
        if len(renglones) > 1:
            for renglon in renglones:
                otros = ", ".join(str(x) for x in sorted(renglones - {renglon}))
                malos.setdefault(renglon, f"la misma clave viene también en el renglón {otros}")

    archivo = _Archivo([f for f in lectura.filas if f.renglon not in malos], malos)
    if nombre == "lista":
        for renglon in malos:
            if renglon in partidos:
                archivo.partidos.append({clave_floja(p) for p in posibles(renglon, "Producto")})
                continue
            _dudar(archivo, posibles(renglon, "Producto"), rara(renglon, "Producto"),
                   rara(renglon, "Parte"))
        # 007 y 7 pueden ser un solo producto con la lista partida en dos.
        escritos: dict[str, set[str]] = defaultdict(set)
        for fila in archivo.filas:
            escritos[clave_floja(fila.texto("Producto"))].add(clave(fila.texto("Producto")))
        archivo.dudosos |= {floja for floja, claves in escritos.items() if len(claves) > 1}
    return archivo


def _dudar(archivo: _Archivo, productos: set[str], raro: str, parte_rara: str) -> None:
    """Anota de qué productos ya no se sabe qué llevan. Si no se sabe de cuál era, de todos."""
    archivo.dudosos |= {clave_floja(p) for p in productos}
    if not productos:
        archivo.todo_dudoso |= "total" not in parte_rara
    elif raro and "total" not in raro and "no se ven" not in raro:
        archivo.todo_dudoso = True


# Reglas


@dataclass(frozen=True)
class _Renglon:
    parte: str
    por_unidad: Cantidad[Pieza]
    merma: Cantidad[PorCiento]

    def necesita(self, unidades: Cantidad[Armado]) -> Cantidad[Pieza]:
        """R1. Se redondea una vez, al final, con cuentas exactas."""
        con_merma = self.por_unidad.valor * (100 + self.merma.valor) / 100
        return tasa(con_merma, Pieza, Armado).techo(unidades)


def _suma(cantidades: Iterable[Cantidad[Pieza]]) -> Cantidad[Pieza]:
    return sum(cantidades, start=cantidad(0, Pieza))


def _inventario(
    filas: list[Fila], hoy: date,
) -> tuple[dict[str, Cantidad[Pieza]], dict[str, Cantidad[Pieza]]]:
    """R2. Lo contado que sirve y lo vencido, por parte, sin lo que está en cuarentena."""
    sirve: dict[str, Cantidad[Pieza]] = defaultdict(lambda: cantidad(0, Pieza))
    vencido: dict[str, Cantidad[Pieza]] = defaultdict(lambda: cantidad(0, Pieza))
    for fila in filas:
        if CUARENTENA in clave_floja(fila.texto("Ubicacion")):
            continue
        parte = clave(fila.texto("Parte"))
        conteo = Vence(fila.cantidad("Hay", Pieza), desde=fila.fecha("Contado"), dias=DIAS_CONTEO)
        match conteo.al(hoy):
            case Vigente(hay, _):
                sirve[parte] += hay
            case Vencido(hay, _):
                vencido[parte] += hay
    return sirve, vencido


def evaluar(hoy: date, archivos: Mapping[str, str | bytes]) -> Informe:
    leidos: dict[str, _Archivo] = {}
    for nombre in TABLAS:
        if nombre not in archivos:
            leidos[nombre] = _Archivo(detenido="falta el archivo")
            continue
        try:
            leidos[nombre] = _leer(nombre, archivos[nombre], hoy)
        except Exception as error:  # un .xlsx roto sale como BadZipFile, KeyError y otros
            leidos[nombre] = _Archivo(detenido=f"no se pudo abrir ({type(error).__name__}: {error})")

    rechazos = [Rechazo(nombre, renglon, motivo)
                for nombre, archivo in leidos.items()
                for renglon, motivo in sorted(archivo.malos.items())]
    detenido = ". ".join(f"{n}: {a.detenido}" for n, a in leidos.items() if a.detenido)
    if detenido:
        return Informe([], rechazos, detenido)

    lista = leidos["lista"]
    lleva: dict[str, list[_Renglon]] = defaultdict(list)
    for fila in lista.filas:
        merma = fila.cantidad_o_falta("Merma", PorCiento)
        lleva[clave(fila.texto("Producto"))].append(_Renglon(
            fila.texto("Parte"), fila.cantidad("Por unidad", Pieza),
            cantidad(0, PorCiento) if merma is None else merma))

    # Un renglón partido que no habla de ningún producto conocido puede ser de cualquiera.
    conocidos = {clave_floja(f.texto("Producto")) for f in [*lista.filas, *leidos["ordenes"].filas]}
    for pudo in lista.partidos:
        lista.dudosos |= pudo
        lista.todo_dudoso |= not pudo & conocidos

    disponible, vencido = _inventario(leidos["inventario"].filas, hoy)
    llegadas: dict[str, list[tuple[date, Cantidad[Pieza]]]] = defaultdict(list)
    for fila in leidos["llegadas"].filas:
        llegadas[clave(fila.texto("Parte"))].append(
            (fila.fecha("Promesa"), fila.cantidad("Cantidad", Pieza)))

    def turno(fila: Fila) -> tuple[date, Fraction, str]:
        return fila.fecha("Fecha"), fila.cantidad("Prioridad", Nivel).valor, clave(fila.texto("Orden"))

    resultados: list[Resultado] = []
    for fila in sorted(leidos["ordenes"].filas, key=turno):
        orden, escrito = fila.texto("Orden"), fila.texto("Producto")
        producto = clave(escrito)
        if clave_floja(escrito) in lista.dudosos or (producto in lleva and lista.todo_dudoso):
            resultados.append(Resultado(orden, "LISTA_DUDOSA", {}))
            continue
        if producto not in lleva:
            resultados.append(Resultado(orden, "SIN_LISTA", {}))
            continue

        unidades = fila.cantidad("Cantidad", Armado)
        necesita = {r.parte: r.necesita(unidades) for r in lleva[producto]}
        faltan = {p: n - disponible[clave(p)] for p, n in necesita.items() if n > disponible[clave(p)]}
        sin_recontar = {p: f - vencido[clave(p)] for p, f in faltan.items() if f > vencido[clave(p)]}
        if not faltan:
            estado = "LISTA"
            for parte, piezas in necesita.items():
                disponible[clave(parte)] -= piezas
        elif not sin_recontar:
            estado = "RECONTAR"
        elif all(f <= _suma(c for dia, c in llegadas[clave(p)] if dia <= fila.fecha("Fecha"))
                 for p, f in sin_recontar.items()):
            estado = "ESPERA"
        else:
            estado = "FALTA"
        resultados.append(Resultado(orden, estado, {p: int(f.valor) for p, f in faltan.items()}))
    return Informe(resultados, rechazos, "")
