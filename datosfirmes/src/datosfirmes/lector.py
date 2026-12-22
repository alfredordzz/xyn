"""Lee una tabla de Excel o un CSV sin adivinar.

    PESADAS = Tabla("pesadas", [
        texto("Tarima", unica=True),
        numero("Peso", Kg, entre=(1, 2000)),
        fecha("Fecha", hasta_hoy=True),
    ])
    lectura = PESADAS.leer(archivo, hoy=date(2026, 12, 21))
    for fila in lectura.filas:
        fila.texto("Tarima"), fila.cantidad("Peso", Kg), fila.fecha("Fecha")
    lectura.rechazos      # qué renglones no entraron, y por qué

Lo que se puede leer de dos maneras no entra: `1,250` puede ser mil doscientos cincuenta o uno y cuarto, y `10/12/2026`,
diciembre u octubre. Si alguien sabe cómo viene el archivo, lo dice con `decimal=` o `orden=`.
"""
from __future__ import annotations

import io
import re
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from fractions import Fraction
from typing import Any, Literal, TypeVar

from .unidades import Cantidad, Conversion, Numero, Tasa, Unidad, UnidadDistinta, exacto

U = TypeVar("U", bound=Unidad)
A = TypeVar("A", bound=Unidad)
B = TypeVar("B", bound=Unidad)
Celda = str | int | float | date | None
Contenido = str | bytes | Sequence[str] | Sequence[Sequence[Celda]]
Decimal_ = Literal[".", ","]
Orden = Literal["dma", "mda"]

_MESES = {n: i for i, ns in enumerate((
    "enero january januar ene jan", "febrero february februar feb", "marzo march märz mar mär", "abril april abr apr", "mayo may mai",
    "junio june juni jun", "julio july juli jul", "agosto august ago aug", "septiembre september setiembre sep sept", "octubre october oktober oct okt",
    "noviembre november nov", "diciembre december dezember dic dec dez"), 1) for n in ns.split()}
_ERROR = re.compile(r"#(?:N/A|N/D|¡?VALOR!|VALUE!|¡?REF!|¡?DIV/0!|DIV/0!|¿?NOMBRE\?|NAME\?|NUM!|¡NUM!|NULL!|¡NULO!|SPILL!|¡DESBORDAMIENTO!|CALC!|SIN_CALCULAR|NV|WERT!|BEZUG!|ZAHL!|#+|\s*)$", re.I)
_CLAVE_PERDIDA = re.compile(r"[0-9](?:[.,][0-9]+)?E\+?[0-9]+$", re.I)
_TOTAL = re.compile(r"(?:gran |sub ?)?total\b|promedio\b|suma\b", re.I)
_SIN_DATO = {"n/a", "na", "n/d", "nd", "s/d", "sin dato", "-", "--", "?", "null", "none", "pendiente", "tbd"}
_CLAVE_FECHA = re.compile(r"(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}|[0-9]{1,2}-(?:%s)|(?:%s)-[0-9]{2})$" % (("|".join(sorted(k for k in _MESES if len(k) == 3)),) * 2), re.I)
_MILES = re.compile(r"-?[0-9]{1,3}[.,][0-9]{3}$")


class NoSeLee(Exception):
    """Una celda que no se puede leer de una sola manera."""

    def __init__(self, clave: str, motivo: str) -> None:
        super().__init__(motivo)
        self.clave, self.motivo = clave, motivo


@dataclass(frozen=True, slots=True)
class Columna:
    nombre: str
    tipo: Literal["texto", "opcion", "numero", "fecha"]
    otros: tuple[str, ...] = ()
    vacia: bool = False
    unica: bool = False
    opciones: tuple[str, ...] = ()
    unidad: type[Unidad] | None = None
    por: type[Unidad] | None = None
    viene_en: Conversion[Any, Any] | None = None
    entre: tuple[Fraction, Fraction] | None = None
    hasta_hoy: bool = False


def texto(nombre: str, *otros: str, unica: bool = False, vacia: bool = False) -> Columna:
    """Un texto o una clave. `otros` son más nombres para la misma columna."""
    return Columna(nombre, "texto", otros, vacia, unica)


def opcion(nombre: str, opciones: Sequence[str], *otros: str, vacia: bool = False) -> Columna:
    """Uno de una lista corta. «SECA» se lee como «seca»; otra palabra no entra."""
    return Columna(nombre, "opcion", otros, vacia, opciones=tuple(opciones))


def numero(nombre: str, unidad: type[Unidad], *otros: str, por: type[Unidad] | None = None, entre: tuple[Numero, Numero] | None = None,
           vacia: bool = False, viene_en: Conversion[Any, Any] | None = None) -> Columna:
    """Un número con su unidad; con `por`, una tasa (pesos por kilo).

    `viene_en` es para un archivo que trae otra unidad: `numero("Peso", Kg, viene_en=Conversion(Lb, Kg, "0.45359237"))`.
    Los límites de `entre` van siempre en la unidad en que se guarda, incluidos los dos extremos."""
    if viene_en is not None and (viene_en.a is not unidad or por is not None):
        raise UnidadDistinta(f"la conversión de «{nombre}» da {viene_en.a.nombre} y la columna guarda {unidad.nombre}")
    return Columna(nombre, "numero", otros, vacia, unidad=unidad, por=por, viene_en=viene_en, entre=None if entre is None else (exacto(entre[0]), exacto(entre[1])))


def fecha(nombre: str, *otros: str, hasta_hoy: bool = False, vacia: bool = False) -> Columna:
    """Un día. Con `hasta_hoy`, una fecha de después de hoy no entra: nadie ha contado ni cotizado eso todavía."""
    return Columna(nombre, "fecha", otros, vacia, hasta_hoy=hasta_hoy)


@dataclass(frozen=True, slots=True)
class Rechazo:
    renglon: int
    """El número de renglón en el archivo; el encabezado es el 1."""
    columna: str
    valor: str
    motivo: str
    clave: str
    """Una palabra fija para el motivo, para contarlos o probarlos: «ambiguo», «limites», «repetida»..."""


@dataclass(frozen=True, slots=True)
class Fila:
    renglon: int
    _datos: dict[str, object]
    _columnas: dict[str, Columna]

    def _de(self, nombre: str, tipos: tuple[str, ...], falta: bool) -> Any:
        c = self._columnas.get(nombre)
        if c is None or c.tipo not in tipos:
            raise KeyError(f"la tabla no tiene una columna de {' o '.join(tipos)} llamada «{nombre}»; tiene {', '.join(self._columnas)}")
        if c.vacia and not falta:
            raise TypeError(f"«{nombre}» puede venir vacía: pídela con _o_falta y decide qué pasa si no se sabe")
        return self._datos[nombre]

    def texto(self, nombre: str) -> str:
        r: str = self._de(nombre, ("texto", "opcion"), False)
        return r

    def texto_o_falta(self, nombre: str) -> str | None:
        r: str | None = self._de(nombre, ("texto", "opcion"), True)
        return r

    def fecha(self, nombre: str) -> date:
        r: date = self._de(nombre, ("fecha",), False)
        return r

    def fecha_o_falta(self, nombre: str) -> date | None:
        r: date | None = self._de(nombre, ("fecha",), True)
        return r

    def cantidad(self, nombre: str, unidad: type[U]) -> Cantidad[U]:
        self._unidad(nombre, unidad, None)
        r: Cantidad[U] = self._de(nombre, ("numero",), False)
        return r

    def cantidad_o_falta(self, nombre: str, unidad: type[U]) -> Cantidad[U] | None:
        self._unidad(nombre, unidad, None)
        r: Cantidad[U] | None = self._de(nombre, ("numero",), True)
        return r

    def tasa(self, nombre: str, de: type[A], por: type[B]) -> Tasa[A, B]:
        self._unidad(nombre, de, por)
        r: Tasa[A, B] = self._de(nombre, ("numero",), False)
        return r

    def tasa_o_falta(self, nombre: str, de: type[A], por: type[B]) -> Tasa[A, B] | None:
        self._unidad(nombre, de, por)
        r: Tasa[A, B] | None = self._de(nombre, ("numero",), True)
        return r

    def _unidad(self, nombre: str, unidad: type[Unidad], por: type[Unidad] | None) -> None:
        c = self._columnas.get(nombre)
        if c is not None and c.tipo == "numero" and (c.unidad is not unidad or c.por is not por):
            assert c.unidad is not None
            raise UnidadDistinta(f"«{nombre}» se guarda en {c.unidad.nombre}{'/' + c.por.nombre if c.por else ''}")


@dataclass(frozen=True, slots=True)
class Lectura:
    tabla: str
    filas: tuple[Fila, ...]
    rechazos: tuple[Rechazo, ...]
    avisos: tuple[str, ...] = ()
    detenida: bool = False
    """El archivo no se pudo leer por su encabezado: no entró nada."""

    @property
    def renglones_fuera(self) -> tuple[int, ...]:
        return tuple(sorted({r.renglon for r in self.rechazos}))

    def resumen(self) -> str:
        """Para la pantalla: cuántos entraron y cuáles no. Un archivo que entró a medias no debe verse completo."""
        if self.detenida:
            return f"No se cargó nada de {self.tabla}: {self.rechazos[0].motivo}"
        t = f"{self.tabla}: entraron {len(self.filas)}"
        fuera = self.renglones_fuera
        if fuera:
            t += f"; {'no entró el renglón' if len(fuera) == 1 else f'no entraron {len(fuera)}, renglones'} {', '.join(map(str, fuera[:10]))}{'…' if len(fuera) > 10 else ''}"
        return t


@dataclass(frozen=True)
class Tabla:
    nombre: str
    columnas: Sequence[Columna]
    unica_con: tuple[str, ...] = ()
    """La clave son varias columnas juntas: un pedido puede traer varias partes, no dos veces la misma."""
    _por_nombre: dict[str, Columna] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_por_nombre", {c.nombre: c for c in self.columnas})
        vistos: dict[str, str] = {}
        for c in self.columnas:
            for n in (c.nombre, *c.otros):
                if _norma(n) in vistos:
                    raise ValueError(f"«{n}» nombra dos columnas: {vistos[_norma(n)]} y {c.nombre}")
                vistos[_norma(n)] = c.nombre
        for n in self.unica_con:
            if n not in self._por_nombre:
                raise ValueError(f"unica_con nombra «{n}», que no es una columna")

    def leer(self, contenido: Contenido, *, hoy: date | None = None, decimal: Decimal_ | None = None, orden: Orden | None = None,
             ignora: Iterable[str] = (), hoja: str | None = None) -> Lectura:
        """`contenido`: el texto, los bytes de un .csv o .xlsx, o los renglones. `ignora`: columnas que alguien confirmó que no importan."""
        if hoy is None and any(c.hasta_hoy for c in self.columnas):
            raise TypeError(f"«{self.nombre}» compara fechas con hoy: pasa hoy=")
        avisos: list[str] = []
        try:
            renglones = _renglones(contenido, {_norma(n) for c in self.columnas for n in (c.nombre, *c.otros)}, hoja, avisos)
            lugar, ordenes = self._encabezado(renglones, {_norma(x) for x in ignora}, orden)
            return self._cuerpo(renglones, lugar, hoy, decimal, orden, ordenes, avisos)
        except _Detiene as x:
            return Lectura(self.nombre, (), (Rechazo(x.renglon, x.columna, x.valor, x.motivo, x.clave),), tuple(avisos), True)

    # ---- por dentro

    def _encabezado(self, renglones: list[_Renglon], ignora: set[str], orden: Orden | None) -> tuple[dict[str, int], dict[str, Orden]]:
        if not renglones:
            raise _Detiene(1, "", "", "vacio", "no hay nada que leer")
        n, celdas = renglones[0].numero, renglones[0].celdas
        if celdas is None:
            raise _Detiene(n, "", "", "comillas", "el encabezado tiene comillas que no cierran")
        lugar: dict[str, int] = {}
        ordenes: dict[str, Orden] = {}
        for i, celda in enumerate(celdas):
            t = "" if celda is None else str(celda)
            k = _norma(t)
            if k == "" or k in ignora:
                continue
            c = self._reconoce(n, t)
            if c.nombre in lugar:
                raise _Detiene(n, c.nombre, t, "columna_doble", f"«{c.nombre}» aparece dos veces en el encabezado")
            lugar[c.nombre] = i
            # «Llega (dd/mm/aaaa)» dice en qué orden vienen sus fechas
            m = re.search(r"[(\[]\s*(dd?|tt?|mm?)[-/.]", k) if c.tipo == "fecha" else None
            if m:
                ordenes[c.nombre] = "mda" if m[1].startswith("m") else "dma"
                if orden is not None and orden != ordenes[c.nombre]:
                    raise _Detiene(n, c.nombre, t, "otro_orden", f"el encabezado dice «{t.strip()}», y se eligió el otro orden")
        for c in self.columnas:
            if c.nombre not in lugar:
                raise _Detiene(n, c.nombre, "", "falta_columna", f"falta la columna «{c.nombre}» en el encabezado, que tiene que ser el primer renglón")
        return lugar, ordenes

    def _reconoce(self, renglon: int, t: str) -> Columna:
        k = _norma(t)
        for c in self.columnas:
            if k in map(_norma, (c.nombre, *c.otros)):
                return c
        for c in self.columnas:
            for n in (c.nombre, *c.otros):
                nn = _norma(n)
                m = re.match(re.escape(nn) + r"\s*(?:[(\[]\s*(.*?)\s*[)\]]|(?:en )?(\S.*))$", k)
                if m and c.tipo == "numero" and (m[1] is not None or k[len(nn)] == " "):
                    dice = m[1] if m[1] is not None else m[2]
                    if dice in _nombres_unidad(c):
                        return c
                    raise _Detiene(renglon, c.nombre, t, "otra_unidad", f"el encabezado dice «{t.strip()}» y esta columna se lee en {_unidad_de_lectura(c)}")
                if m and c.tipo == "fecha" and m[1] is not None and re.fullmatch(r"[adymtj/.\- ]+", m[1]):
                    return c
        raise _Detiene(renglon, t.strip(), t, "columna_desconocida", f"no conozco la columna «{t.strip()}»: puede cambiar lo que dicen las otras. Quítala, o confirma que se ignora")

    def _cuerpo(self, renglones: list[_Renglon], lugar: dict[str, int], hoy: date | None, decimal: Decimal_ | None, orden: Orden | None, ordenes: dict[str, Orden], avisos: list[str]) -> Lectura:
        ancho = len(renglones[0].celdas or ())
        rechazos: list[Rechazo] = []
        buenos: list[tuple[int, list[Celda]]] = []
        for r in renglones[1:]:
            if r.celdas is None:
                rechazos.append(Rechazo(r.numero, "", r.crudo, "tiene comillas que abren una celda y no la cierran bien", "comillas"))
                continue
            cs = list(r.celdas)
            while len(cs) > ancho and _vacia(cs[-1]):
                cs.pop()
            if all(map(_vacia, cs)):
                continue
            if len(cs) != ancho:
                rechazos.append(Rechazo(r.numero, "", r.crudo, f"trae {len(cs)} celdas y el encabezado {ancho}: quizá un número partido por su coma", "celdas"))
                # una clave repetida cuenta aunque este renglón no sirva
                cs = (cs + [None] * ancho)[:ancho]
                buenos.append((-r.numero, cs))
                continue
            self._otra_tabla(r, cs, lugar, primero=r is renglones[1])
            junto = self._partido(r, cs, lugar)
            if junto:
                rechazos.append(Rechazo(r.numero, "", r.crudo, f"puede ser {junto} partido en dos celdas por su coma: escribe el número sin separador de miles, o entre comillas", "partida"))
                buenos.append((-r.numero, cs))
                continue
            buenos.append((r.numero, cs))
        como = _Como(self.columnas, lugar, [cs for n, cs in buenos if n > 0], decimal, orden, ordenes, avisos, {*self.unica_con, *(c.nombre for c in self.columnas if c.unica)})
        filas: list[Fila] = []
        repetidas = self._repetidas(buenos, lugar)
        for n, cs in buenos:
            datos: dict[str, object] = {}
            bien = n > 0
            for c in self.columnas if n > 0 else ():
                celda = cs[lugar[c.nombre]]
                try:
                    datos[c.nombre] = como.valor(c, celda, hoy)
                except NoSeLee as x:
                    bien = False
                    rechazos.append(Rechazo(n, c.nombre, _crudo(celda), x.motivo, x.clave))
            if abs(n) in repetidas:
                bien = False
                if n > 0:
                    rechazos.append(Rechazo(n, *repetidas[n], "repetida"))
            if bien:
                filas.append(Fila(n, datos, self._por_nombre))
        rechazos.sort(key=lambda r: r.renglon)
        return Lectura(self.nombre, tuple(filas), tuple(rechazos), tuple(dict.fromkeys(avisos)))

    def _otra_tabla(self, r: _Renglon, cs: list[Celda], lugar: dict[str, int], primero: bool) -> None:
        """A media hoja puede empezar otra tabla, con otras unidades o con existencias teóricas: ahí se detiene la carga."""
        nombres = {_norma(n) for c in self.columnas for n in (c.nombre, *c.otros)}
        if sum(isinstance(x, str) and _norma(x) in nombres for x in cs) >= 2:
            raise _Detiene(r.numero, "", r.crudo, "otra_tabla", f"en el renglón {r.numero} empieza otra tabla: carga una a la vez")
        medidas = [_crudo(cs[lugar[c.nombre]]) for c in self.columnas if c.tipo in ("numero", "fecha")]
        letras = [bool(re.fullmatch(r"[^\W\d_][^0-9]*", t)) and _norma(t) not in _SIN_DATO for t in medidas]
        if primero and any(letras) and all(x or t == "" for x, t in zip(letras, medidas)) and all(_vacia(cs[lugar[c.nombre]]) for c in self.columnas if c.unica or c.nombre in self.unica_con):
            raise _Detiene(r.numero, "", r.crudo, "renglon_unidades", "el segundo renglón parece decir las unidades: quítalo, y revisa que sean las de esta tabla")
        if not primero and len(medidas) >= 2 and all(letras) and not any(map(_vacia, cs)):
            raise _Detiene(r.numero, "", r.crudo, "otra_tabla", f"el renglón {r.numero} parece el encabezado de otra tabla: carga una a la vez")

    def _partido(self, r: _Renglon, cs: list[Celda], lugar: dict[str, int]) -> str | None:
        """1,400 sin comillas son dos celdas; si la columna de junto podía ir vacía, el renglón cuadra y nadie lo nota."""
        if '"' in r.crudo or "," not in r.crudo or not all(isinstance(x, str) for x in cs):
            return None
        en = {i: self._por_nombre[n] for n, i in lugar.items()}
        for i in range(len(cs) - 1):
            a, b = en.get(i), en.get(i + 1)
            x, y = _crudo(cs[i]), _crudo(cs[i + 1])
            if a and b and re.fullmatch("[0-9]{1,3}", x) and re.fullmatch("[0-9]{3}", y) and {a.tipo, b.tipo} == {"numero", "texto"} and (a if a.tipo == "texto" else b).vacia:
                return f"{x},{y}"
        return None

    def _repetidas(self, buenos: list[tuple[int, list[Celda]]], lugar: dict[str, int]) -> dict[int, tuple[str, str, str]]:
        out: dict[int, tuple[str, str, str]] = {}
        claves = [(c.nombre,) for c in self.columnas if c.unica] + ([self.unica_con] if self.unica_con else [])
        for ns in claves:
            donde: dict[tuple[str, ...], list[int]] = {}
            for n, cs in buenos:
                k = tuple(misma_clave(_crudo(cs[lugar[x]])) for x in ns)
                if all(k):
                    donde.setdefault(k, []).append(abs(n))
            for rs in donde.values():
                if len(rs) > 1:
                    for n in rs:
                        otros = ", ".join(str(x) for x in rs if x != n)
                        cs = next(cs for m, cs in buenos if abs(m) == n)
                        out[n] = (" y ".join(ns), " · ".join(_crudo(cs[lugar[x]]) for x in ns), f"también viene en el renglón {otros}: no se sabe cuál es el bueno")
        return out


# ---------------------------------------------------------------- celdas

class _Como:
    """Cómo se lee este archivo: lo que dijo la persona, y lo que el propio archivo delata."""

    def __init__(self, columnas: Sequence[Columna], lugar: dict[str, int], renglones: list[list[Celda]], decimal: Decimal_ | None, orden: Orden | None, ordenes: dict[str, Orden], avisos: list[str], claves: set[str]) -> None:
        self.claves = claves
        def celdas(c: Columna) -> list[Celda]:
            return [cs[lugar[c.nombre]] for cs in renglones]
        def textos(c: Columna) -> list[str]:
            return [x.strip() for x in celdas(c) if isinstance(x, str) and x.strip()]
        numeros = [c for c in columnas if c.tipo == "numero"]
        fechas = [c for c in columnas if c.tipo == "fecha"]
        self.decimal, self.orden, self.ordenes = decimal, orden, dict(ordenes)
        if decimal is not None:
            otra: Decimal_ = "," if decimal == "." else "."
            for c in numeros:
                for t in textos(c):
                    p, k = _lee_con(t, decimal), _lee_con(t, otra)
                    # el archivo dice lo contrario que la persona; o «1.250» en piezas, que delata que «1.000» eran mil
                    if (p is None and k is not None) or (p is not None and k is not None and c.unidad is not None and c.unidad.entera and _MILES.match(t) and p.denominator != 1):
                        self.decimal = None
        for c in fechas:
            va = ordenes.get(c.nombre, orden)
            for t in textos(c) if va else ():
                m = _DIAGONAL.match(_HORA.sub("", t))
                if m and _dia(int(m[3]), int(m[2] if va == "dma" else m[1]), int(m[1] if va == "dma" else m[2])) is None and _dia(int(m[3]), int(m[1] if va == "dma" else m[2]), int(m[2] if va == "dma" else m[1])):
                    if c.nombre in self.ordenes:
                        del self.ordenes[c.nombre]
                        avisos.append(f"el encabezado de «{c.nombre}» dice en qué orden van las fechas, y una celda dice lo contrario: no entra lo dudoso")
                    self.orden = None
        if decimal != self.decimal:
            avisos.append(f"dijiste que el decimal es «{decimal}», y otras celdas dicen lo contrario: no entra lo dudoso")
        if orden != self.orden:
            avisos.append("dijiste en qué orden van las fechas, y otras celdas dicen lo contrario: no entra lo dudoso")
        # Excel voltea en silencio las fechas que puede leer al revés y deja las demás como texto: en una columna así, una
        # celda de fecha con día 12 o menos es dudosa
        self.volteadas = {c.nombre for c in fechas if textos(c) and any(isinstance(x, date) for x in celdas(c))}
        for c in fechas:
            ts = textos(c)
            iso = [t for t in ts if _ISO.match(t)]
            if iso and (len(iso) < len(ts) or c.nombre in ordenes):
                avisos.append(f"las fechas de «{c.nombre}» vienen escritas de varias formas: revisa que Excel no haya volteado ninguna")

    def valor(self, c: Columna, celda: Celda, hoy: date | None) -> object:
        if isinstance(celda, str):
            celda = unicodedata.normalize("NFC", celda).replace("\u00a0", " ").replace("\t", " ").strip()
            if celda.startswith("="):
                raise NoSeLee("excel", "es una fórmula de Excel, no su resultado")
            if celda.casefold() in _SIN_DATO:
                raise NoSeLee("sin_dato", "dice que no hay dato" + (": déjala vacía" if c.vacia else ""))
            if celda and _ERROR.match(celda):
                raise NoSeLee("excel", f"es un error de Excel: {celda}")
            if "\ufffd" in celda or re.search("Ã[\u0080-\u00bf\u2018-\u203a]", celda):
                raise NoSeLee("letras", "trae letras perdidas: guarda el archivo como CSV UTF-8")
            if any(unicodedata.category(x) in ("Cc", "Cf") for x in celda):
                raise NoSeLee("invisibles", "trae caracteres que no se ven")
        if isinstance(celda, bool):
            raise NoSeLee("tipo", "es un sí o no")
        if _vacia(celda):
            if c.vacia:
                return None
            raise NoSeLee("vacia", "está vacía")
        assert celda is not None
        return self._numero(c, celda) if c.tipo == "numero" else self._fecha(c, celda, hoy) if c.tipo == "fecha" else self._texto(c, celda)

    def _texto(self, c: Columna, celda: str | int | float | date) -> str:
        t = _crudo(celda)
        if c.tipo == "opcion":
            for o in c.opciones:
                if o.casefold() == t.casefold():
                    return o
            raise NoSeLee("opcion", f"no es {' ni '.join(f'«{o}»' for o in c.opciones)}")
        if (c.nombre in self.claves or not isinstance(celda, str)) and (_CLAVE_PERDIDA.match(t) or isinstance(celda, float) and abs(celda) >= 1e15):
            raise NoSeLee("clave_perdida", "Excel la volvió un número y perdió cifras: pásala como texto")
        if c.nombre in self.claves and (_CLAVE_FECHA.match(t) or isinstance(celda, date)):
            raise NoSeLee("clave_fecha", "parece una fecha que Excel puso en lugar de la clave")
        if c.nombre in self.claves and _TOTAL.match(t):
            raise NoSeLee("total", "parece un renglón de total, no un dato")
        return t

    def _numero(self, c: Columna, celda: str | int | float | date) -> object:
        assert c.unidad is not None
        if isinstance(celda, date):
            raise NoSeLee("no_numero", "es una fecha, no un número: Excel pudo cambiarla")
        x = _un_numero(celda, self.decimal) if isinstance(celda, str) else exacto(celda)
        if c.viene_en is not None:
            x = x * exacto(c.viene_en.factor)
        if c.entre is not None and not c.entre[0] <= x <= c.entre[1]:
            raise NoSeLee("limites", f"queda fuera de {float(c.entre[0]):g} a {float(c.entre[1]):g} {c.unidad.nombre}{'/' + c.por.nombre if c.por else ''}")
        if c.por is not None:
            return Tasa(x, c.unidad, c.por)
        if c.unidad.entera and x.denominator != 1:
            raise NoSeLee("no_entera", f"trae decimales, y esto se cuenta de uno en uno, en {c.unidad.nombre}")
        return Cantidad(x, c.unidad)

    def _fecha(self, c: Columna, celda: str | int | float | date, hoy: date | None) -> date:
        if isinstance(celda, (int, float)):
            raise NoSeLee("serie", "es el número con que Excel guarda una fecha: dale formato de fecha a la columna")
        if isinstance(celda, date):
            d = celda.date() if isinstance(celda, datetime) else celda
            if c.nombre in self.volteadas and d.day <= 12 and d.day != d.month:
                raise NoSeLee("volteada", f"otras fechas de esta columna quedaron como texto, y Excel pudo voltear esta: {d} o {date(d.year, d.day, d.month)}")
        else:
            d = _una_fecha(celda, self.ordenes.get(c.nombre, self.orden))
        if not 1900 <= d.year <= 2100:
            raise NoSeLee("fecha", "queda antes de 1900 o después de 2100")
        if c.hasta_hoy and hoy is not None and d > hoy:
            raise NoSeLee("futura", f"queda después de hoy, {hoy}")
        return d


def _lee_con(t: str, decimal: Decimal_) -> Fraction | None:
    """El número si su decimal fuera ese, o None si así no se puede leer."""
    m = re.fullmatch(r"(-?)([0-9.,]*[0-9])", t)
    if not m:
        return None
    miles = "," if decimal == "." else "."
    entero, punto, resto = m[2].partition(decimal)
    if punto and not re.fullmatch("[0-9]+", resto):
        return None
    if miles in entero:
        g = entero.split(miles)
        if not re.fullmatch("[1-9][0-9]{0,2}", g[0]) or not all(re.fullmatch("[0-9]{3}", x) for x in g[1:]):
            return None
        entero = "".join(g)
    if entero == "" and punto:
        entero = "0"
    if not re.fullmatch("[0-9]+", entero):
        return None
    return Fraction(f"{m[1]}{entero}{'.' + resto if punto else ''}")


def _un_numero(t: str, decimal: Decimal_ | None) -> Fraction:
    p, k = _lee_con(t, "."), _lee_con(t, ",")
    if decimal is not None:
        x = p if decimal == "." else k
    elif p is not None and k is not None and p != k:
        raise NoSeLee("ambiguo", f"puede ser {float(p):.10g} o {float(k):.10g}: di si el decimal de este archivo es punto o coma")
    else:
        x = p if p is not None else k
    if x is None:
        raise NoSeLee("no_numero", "no es un número: escribe solo la cifra, sin unidad ni signos")
    if len(re.sub("[^0-9]", "", t).strip("0")) > 15:
        raise NoSeLee("digitos", "trae más de 15 cifras: Excel pierde las demás")
    return x


_ISO = re.compile(r"([0-9]{4})([-/.])([0-9]{1,2})\2([0-9]{1,2})$")
_DIAGONAL = re.compile(r"([0-9]{1,2})[-/.]([0-9]{1,2})[-/.]([0-9]{4})$")
_LETRAS = re.compile(r"([0-9]{1,2})(?:\.|\s|-|/|\sde\s)*([^\W\d_]+)\.?(?:,|\s|-|/|\sdel?\s)*([0-9]{4})$")
_LETRAS_MDA = re.compile(r"([^\W\d_]+)\.?\s+([0-9]{1,2}),?\s+([0-9]{4})$")
_HORA = re.compile(r"[ T][0-9]{1,2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]+)?)?(?:\s*[ap]\.?\s?m\.?)?$", re.I)


def _dia(a: int, m: int, d: int) -> date | None:
    try:
        return date(a, m, d)
    except ValueError:
        return None


def _una_fecha(t: str, orden: Orden | None) -> date:
    t = _HORA.sub("", t)
    m = _ISO.match(t)
    if c := re.fullmatch("((?:19|20)[0-9]{2})([0-9]{2})([0-9]{2})", t):
        x = _dia(int(c[1]), int(c[2]), int(c[3]))
    elif m:
        x = _dia(int(m[1]), int(m[3]), int(m[4]))
    elif m := _DIAGONAL.match(t):
        uno, dos, a = int(m[1]), int(m[2]), int(m[3])
        dma, mda = _dia(a, dos, uno), _dia(a, uno, dos)
        if orden is None and dma and mda and dma != mda:
            raise NoSeLee("ambiguo", f"puede ser {dma} o {mda}: di si en este archivo va primero el día o el mes")
        x = dma if orden == "dma" else mda if orden == "mda" else dma or mda
    elif (m := _LETRAS.match(t)) and m[2].casefold() in _MESES:
        x = _dia(int(m[3]), _MESES[m[2].casefold()], int(m[1]))
    elif (m := _LETRAS_MDA.match(t)) and m[1].casefold() in _MESES:
        x = _dia(int(m[3]), _MESES[m[1].casefold()], int(m[2]))
    elif re.fullmatch("[0-9]{5}(?:[.,][0-9]+)?", t):
        raise NoSeLee("serie", "es el número con que Excel guarda una fecha: dale formato de fecha a la columna")
    elif re.fullmatch(r"[0-9]{1,2}[-/. ].{1,12}[-/. ][0-9]{2}", t):
        raise NoSeLee("ano_corto", "escribe el año con cuatro cifras: así puede ser más de un día")
    else:
        raise NoSeLee("no_fecha", "no es una fecha que se pueda leer; escribe año-mes-día, como 2026-12-21")
    if x is None:
        raise NoSeLee("fecha", "no es un día del calendario")
    return x


# ---------------------------------------------------------------- renglones

@dataclass(frozen=True, slots=True)
class _Renglon:
    numero: int
    celdas: Sequence[Celda] | None
    crudo: str


class _Detiene(Exception):
    def __init__(self, renglon: int, columna: str, valor: str, clave: str, motivo: str) -> None:
        super().__init__(motivo)
        self.renglon, self.columna, self.valor, self.clave, self.motivo = renglon, columna, valor, clave, motivo


def _vacia(c: Celda) -> bool:
    return c is None or isinstance(c, str) and c.strip() == ""


def _crudo(c: Celda) -> str:
    if isinstance(c, float) and c.is_integer() and abs(c) < 1e15:
        return str(int(c))
    return "" if c is None else str(c).strip()


def _norma(t: str) -> str:
    t = unicodedata.normalize("NFD", t.replace("\ufeff", "").replace("\u00a0", " ")).casefold()
    return " ".join("".join(x for x in t if unicodedata.category(x) != "Mn").split())


def misma_clave(t: str) -> str:
    """La forma común de una clave, para comparar lo que llega con lo que ya se tenía.

    Dos claves son la misma si solo cambian en mayúsculas, espacios, tipo de guion, ceros a la izquierda de un número
    o el «.0» que Excel le pone. `misma_clave("pc–9 ") == misma_clave("PC-9")`."""
    k = re.sub("[\u2010-\u2015\u2212]", "-", " ".join(unicodedata.normalize("NFC", t).replace("\u00a0", " ").split()).casefold())
    m = re.fullmatch(r"0*([0-9]+)(?:[.,]0{1,2})?", k)
    return str(m[1]) if m else k


def _nombres_unidad(c: Columna) -> set[str]:
    def de(u: type[Unidad]) -> list[str]:
        return [_norma(x) for x in (u.nombre, *u.nombres)]
    assert c.unidad is not None
    a = de(c.viene_en.de if c.viene_en is not None else c.unidad)
    return {f"{x}{s}{y}" for x in a for y in de(c.por) for s in ("/", " / ", " por ")} if c.por is not None else set(a)


def _unidad_de_lectura(c: Columna) -> str:
    assert c.unidad is not None
    return (c.viene_en.de if c.viene_en is not None else c.unidad).nombre + (f"/{c.por.nombre}" if c.por else "")


def _parte(linea: str, sep: str) -> list[str] | None:
    """Las celdas de un renglón, o None si sus comillas no cierran."""
    out: list[str] = []
    i = 0
    while True:
        if i < len(linea) and linea[i] == '"':
            t, i = "", i + 1
            while True:
                j = linea.find('"', i)
                if j < 0:
                    return None
                t, i = t + linea[i:j], j + 1
                if i < len(linea) and linea[i] == '"':
                    t, i = t + '"', i + 1
                    continue
                break
            if i < len(linea) and linea[i] != sep:
                return None
        else:
            j = linea.find(sep, i)
            j = len(linea) if j < 0 else j
            t, i = linea[i:j], j
        out.append(t)
        if i >= len(linea):
            return out
        i += 1


def _renglones(contenido: Contenido, nombres: set[str], hoja: str | None, avisos: list[str]) -> list[_Renglon]:
    if isinstance(contenido, bytes):
        if contenido[:4] == b"PK\x03\x04":
            return _de_excel(contenido, hoja)
        if contenido[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
            raise _Detiene(1, "", "", "formato", "es un Excel antiguo (.xls): guárdalo como .xlsx o CSV")
        contenido = _decodifica(contenido, avisos)
    if isinstance(contenido, str):
        contenido = contenido.splitlines() if "\n" in contenido or "\r" in contenido else [contenido]
    lineas = list(contenido)
    if any(not isinstance(x, str) for x in lineas):
        filas: list[Sequence[Celda]] = [x for x in lineas if not isinstance(x, str)]
        return _sin_blancos([_Renglon(n, list(x), " · ".join(map(_crudo, x))) for n, x in enumerate(filas, 1)])
    ls = [str(x).rstrip("\r\n") for x in lineas]
    n0 = 0
    while n0 < len(ls) and ls[n0].strip("\ufeff \t;,") == "":
        n0 += 1
    if n0 < len(ls) and re.fullmatch("\ufeff?sep=.", ls[n0]):
        n0 += 1
    if n0 >= len(ls):
        return []
    ls[n0] = ls[n0].lstrip("\ufeff")
    def cuantas(sep: str) -> int:
        cs = _parte(ls[n0], sep) or []
        return sum(any(_norma(x).startswith(n) for n in nombres) for x in cs)
    sep = max("\t;,", key=cuantas)
    return [_Renglon(n + 1, _parte(ls[n], sep), ls[n]) for n in range(n0, len(ls)) if n == n0 or ls[n].strip()]


def _sin_blancos(rs: list[_Renglon]) -> list[_Renglon]:
    return [r for r in rs if r.celdas is None or not all(map(_vacia, r.celdas))]


def _decodifica(b: bytes, avisos: list[str]) -> str:
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return b.decode("utf-16")
    try:
        return b.decode("utf-8-sig")
    except UnicodeDecodeError:
        avisos.append("el archivo no está en UTF-8: se leyó como lo guarda Excel en Windows. Revisa los acentos")
        return b.decode("cp1252", errors="replace")


def _de_excel(b: bytes, hoja: str | None) -> list[_Renglon]:
    try:
        import openpyxl  # type: ignore[import-untyped]
    except ImportError as falla:
        raise ImportError("para leer .xlsx instala openpyxl: pip install datosfirmes[excel]") from falla
    valores = openpyxl.load_workbook(io.BytesIO(b), data_only=True)
    formulas = openpyxl.load_workbook(io.BytesIO(b), data_only=False)
    if hoja is None and len(valores.sheetnames) > 1:
        raise _Detiene(1, "", "", "hoja", f"el libro tiene varias hojas; di cuál: {', '.join(valores.sheetnames)}")
    if hoja is not None and hoja not in valores.sheetnames:
        raise _Detiene(1, "", hoja, "hoja", f"no hay una hoja «{hoja}»; hay {', '.join(valores.sheetnames)}")
    v, f = (w[hoja] if hoja is not None else w[w.sheetnames[0]] for w in (valores, formulas))
    out: list[_Renglon] = []
    for n, (fv, ff) in enumerate(zip(v.iter_rows(), f.iter_rows()), 1):
        cs: list[Celda] = []
        for cv, cf in zip(fv, ff):
            x = cv.value
            # una fórmula que nadie calculó no es una celda vacía
            cs.append("#SIN_CALCULAR" if x is None and cf.data_type == "f" else x if isinstance(x, (str, int, float, date)) or x is None else str(x))
        out.append(_Renglon(n, cs, " · ".join(map(_crudo, cs))))
    out = _sin_blancos(out)
    # las columnas vacías de la derecha no son del encabezado
    if out and out[0].celdas is not None:
        k = max(i for i, x in enumerate(out[0].celdas) if not _vacia(x)) + 1
        out[0] = _Renglon(out[0].numero, out[0].celdas[:k], out[0].crudo)
    return out
