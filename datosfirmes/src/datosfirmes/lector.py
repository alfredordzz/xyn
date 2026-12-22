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
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from fractions import Fraction
from typing import Any, Literal, TypeVar

from .vigencia import _dia as _solo_dia
from .unidades import Cantidad, Conversion, Numero, Tasa, Unidad, UnidadDistinta, escribe, exacto

U = TypeVar("U", bound=Unidad)
A = TypeVar("A", bound=Unidad)
B = TypeVar("B", bound=Unidad)
Celda = str | int | float | date | None
Contenido = str | bytes | Sequence[str] | Sequence[Sequence[Celda]]
Decimal_ = Literal[".", ","]
Orden = Literal["dma", "mda"]
_DECIMALES: tuple[Decimal_, Decimal_] = (".", ",")

_MESES = {n: i for i, ns in enumerate((
    "enero january januar ene jan", "febrero february februar feb", "marzo march märz mar mär", "abril april abr apr", "mayo may mai",
    "junio june juni jun", "julio july juli jul", "agosto august ago aug", "septiembre september setiembre sep sept", "octubre october oktober oct okt",
    "noviembre november nov", "diciembre december dezember dic dec dez"), 1) for n in ns.split()}
_ERROR = re.compile(r"#(?:N/A|N/D|NV|SIN_CALCULAR|Error|Eliminado|Deleted|[¡¿]?[A-ZÁÉÍÓÚÑ_/0]+[!?]|#+|\s*)$", re.I)
_CLAVE_PERDIDA = re.compile(r"[0-9](?:[.,][0-9]+)?E\+?[0-9]+$", re.I)
_TOTAL = re.compile(r"(?:gran |grand |sub[ -]?)?total(?:es)?\b|promedio\b|suma\b|sum$|summe\b|gesamt\b|\*+$|.*\s(?:sub)?total(?:es)?:?$", re.I)
# sin decir cuál es la clave, solo lo que no puede ser otra cosa: «Total 5W30» es un aceite
_SOLO_TOTAL = re.compile(r"(?:gran |grand |sub[ -]?)?total(?:es)?(?: general)?:?$|\*+$|.*\s(?:sub)?total(?:es)?:?$", re.I)
_UNIDADES = set("""kg kgs kilo kilos kilogramos g gr gramos mg t tn ton tons toneladas lb lbs libras oz m mts metros cm mm km in ft pulgadas pies yd m2 m3 ft2 ft3 cm3
    l lt lts litros ml gal galones pz pza pzas pzs pieza piezas pcs pc ea un und unid unidad unidades units docena docenas caja cajas box % por ciento porcentaje
    $ mxn mn m.n. usd eur pesos dolares euros dlls dls h hr hrs horas min minutos s seg dias semanas""".split()) | {"por ciento"}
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
    clave: bool = False


def texto(nombre: str, *otros: str, unica: bool = False, clave: bool = False, vacia: bool = False) -> Columna:
    """Un texto o una clave. `otros` son más nombres para la misma columna.

    `clave` es para un número de parte o de pedido que se puede repetir: no entra si Excel lo cambió o si es un total.
    `unica` es una clave que además no se repite; si son varias columnas juntas, va en la tabla, con `unica_con`."""
    return Columna(nombre, "texto", otros, vacia, unica, clave=clave)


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
    """Una palabra fija para el motivo, para contarlos o probarlos: «ambiguo», «limites», «repetida», «total»..."""
    _textos: Mapping[str, str | None] = field(default_factory=dict, repr=False, compare=False)

    def texto_o_falta(self, nombre: str) -> str | None:
        """Lo que ese renglón decía en una columna de texto, si esa celda sí se entendió. Sirve para saber de qué producto
        hablaba un renglón que no entró. None es «no se sabe»: pudo hablar de cualquiera."""
        if self._textos and nombre not in self._textos:
            raise KeyError(f"la tabla no tiene una columna de texto llamada «{nombre}»; tiene {', '.join(self._textos)}")
        return self._textos.get(nombre)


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

    def clave(self, nombre: str) -> str:
        """El texto en la forma en que se comparan las claves, para buscarlo en otra tabla: ver `misma_clave`."""
        return misma_clave(self.texto(nombre))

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
    """El archivo completo no se pudo leer, por su encabezado o su formato: no entró nada, y `rechazos[0].motivo` dice por qué."""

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
        if self.avisos:
            t += f"; {'hay un aviso' if len(self.avisos) == 1 else f'hay {len(self.avisos)} avisos'}"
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
        if decimal not in (None, ".", ","):
            raise ValueError(f"decimal es «.» o «,», no {decimal!r}")
        if orden not in (None, "dma", "mda"):
            raise ValueError(f"orden es «dma» (día primero) o «mda» (mes primero), no {orden!r}")
        if isinstance(ignora, str):
            ignora = [ignora]
        if isinstance(hoy, datetime):
            hoy = _solo_dia(hoy)
        avisos: list[str] = []
        try:
            renglones, sep = _renglones(contenido, {_norma(n) for c in self.columnas for n in (c.nombre, *c.otros)}, hoja, avisos)
            lugar, ordenes = self._encabezado(renglones, {_norma(x) for x in ignora}, orden)
            return self._cuerpo(renglones, sep, lugar, hoy, decimal, orden, ordenes, avisos)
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
            try:
                c = self._reconoce(n, t)
            except _Detiene as x:
                abajo = next((r.numero for r in renglones[1:12] if self._nombra(r.celdas or ()) >= max(1, len(self.columnas) - 1)), None)
                if x.clave == "columna_desconocida" and abajo is not None and self._nombra(celdas) == 0:
                    raise _Detiene(n, "", t, "encabezado_abajo", f"el encabezado parece estar en el renglón {abajo}, y tiene que ser el primero: quita lo de arriba") from None
                raise
            if c.nombre in lugar:
                raise _Detiene(n, c.nombre, t, "columna_doble", f"«{c.nombre}» aparece dos veces en el encabezado")
            lugar[c.nombre] = i
            if c.tipo == "fecha" and re.search(r"[(\[]\s*[ayj]+[-/. ]+[dt]+[-/. ]+m", k):
                raise _Detiene(n, c.nombre, t, "otro_orden", f"el encabezado dice «{t.strip()}», año-día-mes, y nadie escribe así sus fechas: revísalo")
            # «Llega (dd/mm/aaaa)» dice en qué orden vienen sus fechas
            m = re.search(r"[(\[]\s*(dd?|tt?|mm?)[-/.]", k) if c.tipo == "fecha" else None
            if m:
                ordenes[c.nombre] = "mda" if m[1].startswith("m") else "dma"
                if orden is not None and orden != ordenes[c.nombre]:
                    raise _Detiene(n, c.nombre, t, "otro_orden", f"el encabezado dice «{t.strip()}», y se eligió el otro orden")
        for c in self.columnas:
            if c.nombre not in lugar:
                raise _Detiene(n, c.nombre, "", "falta_columna", f"falta la columna «{c.nombre}» en el encabezado, que tiene que ser el primer renglón")
        for i, celda in enumerate(celdas):
            con = next((r for r in renglones[1:] if r.celdas is not None and i < len(r.celdas) and not _vacia(r.celdas[i])), None) if _vacia(celda) else None
            if con is not None and con.celdas is not None:
                raise _Detiene(n, "", _crudo(con.celdas[i]), "sin_nombre", f"la columna {i + 1} no tiene nombre en el encabezado y trae datos, como «{_crudo(con.celdas[i])}» en el renglón {con.numero}: ponle nombre, o quítala")
        return lugar, ordenes

    def _nombra(self, celdas: Sequence[Celda]) -> int:
        """Cuántas de estas celdas son nombres de columna, con o sin su unidad entre paréntesis."""
        nombres = {_norma(n) for c in self.columnas for n in (c.nombre, *c.otros)}
        return sum(isinstance(x, str) and (_norma(x) in nombres or re.sub(r"\s*[(\[].*[)\]]$", "", _norma(x)) in nombres) for x in celdas)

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
                    if dice in _nombres_unidad(c) and not _otro_prefijo(c, dice, t):
                        return c
                    raise _Detiene(renglon, c.nombre, t, "otra_unidad", f"el encabezado dice «{t.strip()}» y esta columna se lee en {_unidad_de_lectura(c)}")
                if m and c.tipo == "fecha" and m[1] is not None and re.fullmatch(r"[adymtj/.\- ]+", m[1]):
                    return c
        raise _Detiene(renglon, t.strip(), t, "columna_desconocida", f"no conozco la columna «{t.strip()}»: puede cambiar lo que dicen las otras. Quítala, o confirma que se ignora")

    def _cuerpo(self, renglones: list[_Renglon], sep: str, lugar: dict[str, int], hoy: date | None, decimal: Decimal_ | None, orden: Orden | None, ordenes: dict[str, Orden], avisos: list[str]) -> Lectura:
        ancho = len(renglones[0].celdas or ())
        # Excel pone los mismos separadores de más en todos los renglones; si solo uno trae uno de más, algo se partió ahí
        sobran = {len(r.celdas) - ancho for r in renglones[1:] if r.celdas is not None}
        parejo = sobran.pop() if len(sobran) == 1 and len(renglones) > 2 else 0
        opcionales = {lugar[c.nombre] for c in self.columnas if c.vacia}
        rechazos: list[Rechazo] = []
        buenos: list[_Leido] = []
        primera = next((lugar[c.nombre] for c in self.columnas if c.tipo == "texto"), None)
        # si todas las claves traen números, un renglón de puras letras no es un dato mal escrito
        con_cifra = [r.numero for r in renglones[1:] if r.celdas and primera is not None and primera < len(r.celdas) and re.search("[0-9]", _crudo(r.celdas[primera]))]

        def fuera(r: _Renglon, cs: list[Celda], clave: str, motivo: str) -> None:
            rechazos.append(Rechazo(r.numero, "", r.crudo, motivo, clave, {c.nombre: None for c in self.columnas if c.tipo in ("texto", "opcion")}))
            # una clave repetida cuenta aunque este renglón no sirva
            buenos.append(_Leido(r, (cs + [None] * ancho)[:ancho], False))

        for r in renglones[1:]:
            if r.celdas is None:
                fuera(r, [x.strip().strip('"') for x in r.crudo.split(sep)], "comillas", "tiene comillas que abren una celda y no la cierran bien")
                continue
            cs = list(r.celdas)
            while len(cs) > ancho and _vacia(cs[-1]) and (sep != "," or parejo > 0):
                cs.pop()
            if all(map(_vacia, cs)):
                continue
            if len(cs) < ancho and sep != "," and all(i in opcionales or _vacia((renglones[0].celdas or ())[i]) for i in range(len(cs), ancho)):
                cs += [None] * (ancho - len(cs))
            if len(cs) != ancho:
                fuera(r, cs, "celdas", f"trae {len(cs)} celdas y el encabezado {ancho}: " + (
                    "falta alguna" if len(cs) < ancho else "quizá un número o un nombre partido por su coma: escríbelo entre comillas" if sep == "," else "hay algo escrito de más a la derecha"))
                continue
            self._otra_tabla(r, cs, lugar, primero=r is renglones[1], hay_mas=r is not renglones[-1], raro=len(con_cifra) >= max(2, len(renglones) - 3))
            junto = self._partido(r, cs, lugar) if sep == "," else None
            if junto:
                fuera(r, cs, "partida", f"puede ser {junto} partido en dos celdas por su coma: escribe el número sin separador de miles, o entre comillas")
                continue
            buenos.append(_Leido(r, cs, True))
        claves = {*self.unica_con, *(c.nombre for c in self.columnas if c.unica or c.clave)}
        como = _Como(self.columnas, lugar, [b.celdas for b in buenos if b.sirve], decimal, orden, ordenes, avisos, claves)
        filas: list[Fila] = []
        repetidas = self._repetidas(buenos, lugar, como)
        for b in buenos:
            n = b.renglon.numero
            datos: dict[str, object] = {}
            malas: list[tuple[str, str, str, str]] = []
            for c in self.columnas if b.sirve else ():
                i = lugar[c.nombre]
                try:
                    if i in b.renglon.malas:
                        raise NoSeLee(*b.renglon.malas[i])
                    datos[c.nombre] = como.valor(c, b.celdas[i], hoy, b.renglon.formatos.get(i))
                except NoSeLee as x:
                    malas.append((c.nombre, _crudo(b.celdas[i]), x.motivo, x.clave))
            if n in repetidas and b.sirve:
                malas.append((*repetidas[n], "repetida"))
            textos = {c.nombre: str(datos[c.nombre]) if datos.get(c.nombre) is not None else None for c in self.columnas if c.tipo in ("texto", "opcion")}
            rechazos += [Rechazo(n, *m, textos) for m in malas]
            if b.sirve and not malas:
                filas.append(Fila(n, datos, self._por_nombre))
        for que, cuales in (("escondidos, quizá por un filtro", [b.renglon.numero for b in buenos if b.renglon.escondido]), ("tachados", [b.renglon.numero for b in buenos if b.renglon.tachado])):
            if cuales:
                avisos.append(f"hay renglones {que}, y se leyeron como los demás: {', '.join(map(str, cuales[:10]))}{'…' if len(cuales) > 10 else ''}")
        rechazos.sort(key=lambda r: r.renglon)
        return Lectura(self.nombre, tuple(filas), tuple(rechazos), tuple(dict.fromkeys(avisos)))

    def _otra_tabla(self, r: _Renglon, cs: list[Celda], lugar: dict[str, int], primero: bool, hay_mas: bool, raro: bool) -> None:
        """A media hoja puede empezar otra tabla, con otras unidades o con existencias teóricas: ahí se detiene la carga."""
        if self._nombra(cs) >= 2:
            raise _Detiene(r.numero, "", r.crudo, "otra_tabla", f"en el renglón {r.numero} empieza otra tabla: carga una a la vez")
        columnas = [c for c in self.columnas if c.tipo in ("numero", "fecha")]
        medidas = [_crudo(cs[lugar[c.nombre]]) for c in columnas]
        letras = [bool(re.fullmatch(r"[^\W\d_][^0-9]*", t)) and _norma(t) not in _SIN_DATO for t in medidas]
        solas = all(x or t == "" for x, t in zip(letras, medidas)) and any(letras)
        textos = [_crudo(cs[lugar[c.nombre]]) for c in self.columnas if c.tipo == "texto"]
        if primero:
            def unidad(c: Columna, t: str) -> bool:
                k = _norma(t).strip("()[] ")
                return bool(re.fullmatch("[dmayjt]{1,4}([-/. ][dmayjt]{1,4}){2}", k)) if c.tipo == "fecha" else k in _UNIDADES or k in _nombres_unidad(c)
            if any(map(unidad, columnas, medidas)) or solas and not any(textos):
                raise _Detiene(r.numero, "", r.crudo, "renglon_unidades", f"el renglón {r.numero} parece decir las unidades: quítalo, y revisa que sean las de esta tabla")
        nadie = not any(_TOTAL.match(t) or re.search("[0-9]", t) for t in textos)
        if not primero and hay_mas and nadie and (len(medidas) >= 2 and all(letras) and not any(map(_vacia, cs)) or (r.tras_vacio or raro) and solas and any(textos)):
            raise _Detiene(r.numero, "", r.crudo, "otra_tabla", f"el renglón {r.numero} parece el encabezado de otra tabla: carga una a la vez")

    def _partido(self, r: _Renglon, cs: list[Celda], lugar: dict[str, int]) -> str | None:
        """1,400 sin comillas son dos celdas. Si el programa que lo guardó quitó las vacías del final, el renglón cuadra y
        nadie lo nota: se prueba a juntarlas, y si el renglón también se entiende así, no se adivina."""
        en = {i: self._por_nombre[n] for n, i in lugar.items()}
        def cabe(i: int, x: str) -> bool:
            c = en.get(i)
            if c is None or x == "":
                return c is None or c.vacia
            return c.tipo == "texto" or c.tipo == "opcion" and x.casefold() in map(str.casefold, c.opciones) or c.tipo == "numero" and any(_lee_con(x, d) is not None for d in _DECIMALES) or c.tipo == "fecha" and bool(re.search("[0-9]", x)) and not re.fullmatch("[0-9]{1,3}", x)
        for i in range(len(cs) - 1):
            a, b = en.get(i), en.get(i + 1)
            x, y = _crudo(cs[i]), _crudo(cs[i + 1])
            if not a or not b or {i, i + 1} & r.citadas or not re.fullmatch("-?[0-9]+", x) or not re.fullmatch("[0-9]{1,3}", y):
                continue
            if re.fullmatch("-?[0-9]{1,3}", x) and len(y) == 3 and {a.tipo, b.tipo} == {"numero", "texto"} and (a if a.tipo == "texto" else b).vacia:
                return f"{x},{y}"
            otro = [*map(_crudo, cs[:i]), f"{x},{y}", *map(_crudo, cs[i + 2:]), ""]
            if a.tipo == "numero" and all(cabe(j, t) for j, t in enumerate(otro)):
                return f"{x},{y}"
        return None

    def _repetidas(self, buenos: list[_Leido], lugar: dict[str, int], como: _Como) -> dict[int, tuple[str, str, str]]:
        out: dict[int, tuple[str, str, str]] = {}
        claves = [(c.nombre,) for c in self.columnas if c.unica] + ([self.unica_con] if self.unica_con else [])
        for ns in claves:
            donde: dict[tuple[str, ...], list[_Leido]] = {}
            for b in buenos:
                k = tuple(como.para_comparar(self._por_nombre[x], b.celdas[lugar[x]], b.renglon.formatos.get(lugar[x])) for x in ns)
                if any(k) and all(p or self._por_nombre[x].vacia for p, x in zip(k, ns)):
                    donde.setdefault(k, []).append(b)
            for bs in donde.values():
                if len(bs) > 1:
                    for b in bs:
                        otros = ", ".join(str(o.renglon.numero) for o in bs if o is not b)
                        out[b.renglon.numero] = (" y ".join(ns), " · ".join(_crudo(b.celdas[lugar[x]]) for x in ns), f"también viene en el renglón {otros}: no se sabe cuál es el bueno")
        return out


# ---------------------------------------------------------------- celdas

class _Como:
    """Cómo se lee este archivo: lo que dijo la persona, y lo que el propio archivo delata."""

    def __init__(self, columnas: Sequence[Columna], lugar: dict[str, int], renglones: list[list[Celda]], decimal: Decimal_ | None, orden: Orden | None, ordenes: dict[str, Orden], avisos: list[str], claves: set[str]) -> None:
        self.claves, self.avisos = claves, avisos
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
        self.volteadas = {c.nombre for c in fechas if any(re.match(r"[0-9]{1,2}[-/.][0-9]{1,2}[-/.][0-9]{2}", t) for t in textos(c)) and any(isinstance(x, date) for x in celdas(c))}
        for c in fechas:
            ts = textos(c)
            iso = [t for t in ts if _ISO.match(t)]
            if iso and (len(iso) < len(ts) or c.nombre in ordenes):
                avisos.append(f"las fechas de «{c.nombre}» vienen escritas de varias formas: revisa que Excel no haya volteado ninguna")

    def para_comparar(self, c: Columna, celda: Celda, formato: str | None) -> str:
        """La celda como parte de una clave: dos maneras de escribir un día son el mismo día."""
        if c.tipo == "fecha" and not _vacia(celda):
            try:
                return str(self._fecha(c, celda.strip() if isinstance(celda, str) else celda or "", None))
            except NoSeLee:
                pass
        return misma_clave(_con_ceros(celda, formato))

    def valor(self, c: Columna, celda: Celda, hoy: date | None, formato: str | None = None) -> object:
        if isinstance(celda, str):
            celda = unicodedata.normalize("NFC", celda).replace("\u00a0", " ").replace("\t", " ").strip()
            if c.tipo == "texto" and re.search("[\n\r\x0b]", celda):
                if c.nombre in self.claves:
                    raise NoSeLee("salto", "trae un salto de renglón adentro: escríbela en uno solo")
                celda = " ".join(celda.split())
            if celda.startswith("="):
                raise NoSeLee("excel", "es una fórmula de Excel, no su resultado")
            if celda.casefold() in _SIN_DATO:
                raise NoSeLee("sin_dato", "dice que no hay dato" + (": déjala vacía" if c.vacia else ""))
            if celda == "#SIN_CALCULAR":
                raise NoSeLee("excel", "es una fórmula sin resultado guardado: ábrelo en Excel y guárdalo, o pega solo los valores")
            if celda and _ERROR.match(celda):
                raise NoSeLee("excel", f"es un error de Excel: {celda}")
            if "\ufffd" in celda or _letras_perdidas(celda):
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
        return self._numero(c, celda, formato) if c.tipo == "numero" else self._fecha(c, celda, hoy) if c.tipo == "fecha" else self._texto(c, celda, formato)

    def _texto(self, c: Columna, celda: str | int | float | date, formato: str | None) -> str:
        t = _con_ceros(celda, formato)
        if c.tipo == "opcion":
            for o in c.opciones:
                if o.casefold() == t.casefold():
                    return o
            raise NoSeLee("opcion", f"no es {' ni '.join(f'«{o}»' for o in c.opciones)}")
        clave = c.nombre in self.claves
        if _CLAVE_PERDIDA.match(t) and (clave or "+" in t) or isinstance(celda, (int, float)) and abs(celda) >= 1e15:
            raise NoSeLee("clave_perdida", "Excel la volvió un número y perdió cifras: pásala como texto")
        if isinstance(celda, date) or clave and _CLAVE_FECHA.match(t):
            raise NoSeLee("clave_fecha", "es una fecha, y aquí va un texto: Excel pudo ponerla en lugar de la clave")
        if (_TOTAL if clave else _SOLO_TOTAL).match(t) and (clave or not self.claves and not c.vacia):
            raise NoSeLee("total", "parece un renglón de total, no un dato")
        return t

    def _numero(self, c: Columna, celda: str | int | float | date, formato: str | None) -> object:
        assert c.unidad is not None
        if isinstance(celda, date):
            raise NoSeLee("no_numero", "es una fecha, no un número: Excel pudo cambiarla")
        # Excel guarda 15 cifras; las de más son ruido de sus cuentas, como en 0.30000000000000004
        x = _un_numero(celda, self.decimal) if isinstance(celda, str) else exacto(float(f"{celda:.15g}") if isinstance(celda, float) else celda)
        if formato is not None and not isinstance(celda, str):
            x = self._con_formato(c, x, formato)
        if c.viene_en is not None:
            if c.viene_en.de.entera and x.denominator != 1:
                raise NoSeLee("no_entera", "trae decimales, y esto se cuenta de uno en uno")
            x = x * exacto(c.viene_en.factor)
        if c.entre is not None and not c.entre[0] <= x <= c.entre[1]:
            raise NoSeLee("limites", f"queda fuera de {escribe(c.entre[0])} a {escribe(c.entre[1])} {c.unidad.nombre}{'/' + c.por.nombre if c.por else ''}")
        if c.por is not None:
            return Tasa(x, c.unidad, c.por)
        if c.unidad.entera and x.denominator != 1:
            raise NoSeLee("no_entera", f"trae decimales, y esto se cuenta de uno en uno, en {c.unidad.nombre}")
        return Cantidad(x, c.unidad)

    def _con_formato(self, c: Columna, x: Fraction, formato: str) -> Fraction:
        """Lo que la persona ve en la celda cuenta: 0.15 con formato de porcentaje es 15%, y «1000 lb» no son kilos."""
        f = _formato(formato, x)
        if f is None:
            return x
        nombres = _nombres_unidad(c)
        if not f.cifras and not f.dice:
            raise NoSeLee("escondida", f"la celda se ve vacía y guarda {escribe(x)}: su formato lo esconde")
        if f.porciento:
            if not nombres & {"%", "por ciento", "porcentaje"}:
                raise NoSeLee("otra_unidad", f"Excel la enseña como {escribe(x * 100)}%, y esta columna se lee en {_unidad_de_lectura(c)}")
            x = x * 100
        dice = _norma(f.dice).strip("()[]/ -.")
        if dice in ("$", "$ mxn", "mxn $"):
            self.avisos.append(f"el formato de «{c.nombre}» dice «$», que puede ser pesos o dólares: se leyó en {_unidad_de_lectura(c)}") if "$" not in nombres and "mxn" not in dice else None
        elif re.search(r"[^\W\d_]|[€£¥$]", dice) and dice not in nombres and dice.removesuffix("s") not in nombres:
            raise NoSeLee("otra_unidad", f"Excel la enseña con «{f.dice.strip()}», y esta columna se lee en {_unidad_de_lectura(c)}")
        if f.en_miles:
            self.avisos.append(f"Excel enseña «{c.nombre}» en miles: se leyó el número completo")
        return x

    def _fecha(self, c: Columna, celda: str | int | float | date, hoy: date | None) -> date:
        if isinstance(celda, int) and re.fullmatch("(?:19|20)[0-9]{6}", str(celda)):
            celda = str(celda)      # así las saca SAP: 20261201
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
    if re.fullmatch("[0-9.,]*[0-9]-", t):
        t = "-" + t[:-1]        # SAP pone el signo al final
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
    citadas: frozenset[int] = frozenset()
    """Las celdas que venían entre comillas."""
    tras_vacio: bool = False
    formatos: Mapping[int, str] = field(default_factory=dict)
    malas: Mapping[int, tuple[str, str]] = field(default_factory=dict)
    escondido: bool = False
    tachado: bool = False


@dataclass(frozen=True, slots=True)
class _Leido:
    renglon: _Renglon
    celdas: list[Celda]
    sirve: bool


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


_IGUALES = str.maketrans("авсенкмортхуіјѕαβεηικνορτυχζ", "abcehkmoptxyijsabehiknoptyxz")


def _letras_perdidas(t: str) -> bool:
    """«CAÃ±A»: UTF-8 leído como si fuera de Windows. Si al revés sí se entiende, es eso."""
    if t.isascii():
        return False
    if re.search("Ã[\u0080-\u00bf\u2018-\u203a]", t):
        return True
    try:
        return t.encode("cp1252").decode("utf-8") != t
    except UnicodeError:
        return False


def _con_ceros(c: Celda, formato: str | None) -> str:
    """Un número con formato 00000 se ve 00123, y así se lee: es una clave."""
    if formato is not None and isinstance(c, (int, float)) and not isinstance(c, bool) and c >= 0 and float(c).is_integer() and re.fullmatch("0{2,}", formato):
        return str(int(c)).zfill(len(formato))
    return _crudo(c)


def misma_clave(t: str) -> str:
    """La forma común de una clave, para comparar lo que llega con lo que ya se tenía.

    Dos claves son la misma si solo cambian en mayúsculas, espacios, tipo de guion, ceros a la izquierda de un número,
    el «.0» que Excel le pone, letras que no se ven o letras griegas y cirílicas idénticas a las nuestras.
    `misma_clave("pc–9 ") == misma_clave("PC-9")`, y también `misma_clave("007") == misma_clave("7")`."""
    t = "".join(x for x in unicodedata.normalize("NFC", t) if unicodedata.category(x) != "Cf")
    k = re.sub("[\u2010-\u2015\u2212]", "-", " ".join(t.replace("\u00a0", " ").split()).casefold()).translate(_IGUALES)
    m = re.fullmatch(r"0*([0-9]+)(?:[.,]0{1,2})?", k)
    return str(m[1]) if m else k


def _nombres_unidad(c: Columna) -> set[str]:
    def de(u: type[Unidad]) -> list[str]:
        return [_norma(x) for x in (u.nombre, *u.nombres)]
    assert c.unidad is not None
    a = de(c.viene_en.de if c.viene_en is not None else c.unidad)
    return {f"{x}{s}{y}" for x in a for y in de(c.por) for s in ("/", " / ", " por ")} if c.por is not None else set(a)


def _otro_prefijo(c: Columna, dice: str, t: str) -> bool:
    """MW y mW solo cambian en una mayúscula, y en mil millones."""
    if dice not in {"mw", "mg", "mwh", "mj", "mv", "ma", "mpa", "mhz", "mbit"} or c.unidad is None:
        return False
    m = re.search(re.escape(dice), t, re.I)
    u = c.viene_en.de if c.viene_en is not None else c.unidad
    return m is not None and not any(x[:1] == m[0][:1] for x in (u.nombre, *u.nombres) if _norma(x) == dice)


@dataclass(frozen=True, slots=True)
class _Formato:
    cifras: bool
    porciento: bool
    en_miles: bool
    dice: str
    """Lo que el formato escribe junto al número: «lb», «USD», «$»."""


def _formato(formato: str, x: Fraction) -> _Formato | None:
    if formato in ("General", "@", ""):
        return None
    partes: list[list[tuple[str, str]]] = [[]]
    for m in re.finditer(r'"([^"]*)"|\\(.)|\[([^\]]*)\]|[_*].|(;)|(.)', formato, re.S):
        if m[4]:
            partes.append([])
        elif m[5]:
            partes[-1].append(("f", m[5]))
        elif m[3] is not None:
            if m[3].startswith("$"):
                partes[-1].append(("t", m[3][1:].split("-")[0]))
        elif m[1] is not None or m[2] is not None:
            partes[-1].append(("t", m[1] or m[2] or ""))
    cual = 2 if x == 0 and len(partes) > 2 else 1 if x < 0 and len(partes) > 1 else 0
    if "[" in re.sub(r'"[^"]*"|\[\$[^\]]*\]|\[(?:red|black|blue|green|white|yellow|cyan|magenta|rojo|color ?[0-9]+)\]', "", formato, flags=re.I):
        cual = 0        # con condiciones propias no se sabe cuál toca; se mira la primera
    p = partes[cual]
    f = "".join(t for que, t in p if que == "f")
    if "general" in f.casefold():
        return _Formato(True, "%" in f, False, "".join(t for que, t in p if que == "t"))
    return _Formato(bool(re.search("[0#?]", f)), "%" in f, bool(re.search("[0#?],+(?![0#?,])", f)), "".join(t for que, t in p if que == "t" or t in "$€£¥"))


def _unidad_de_lectura(c: Columna) -> str:
    assert c.unidad is not None
    return (c.viene_en.de if c.viene_en is not None else c.unidad).nombre + (f"/{c.por.nombre}" if c.por else "")


def _parte(linea: str, sep: str) -> tuple[list[str], frozenset[int]] | None:
    """Las celdas de un renglón y cuáles venían entre comillas, o None si sus comillas no cierran."""
    out: list[str] = []
    citadas: set[int] = set()
    i = 0
    while True:
        if i < len(linea) and linea[i] == '"':
            citadas.add(len(out))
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
        # ="00123" es como se le dice a Excel que no quite los ceros
        out.append(m[1] if (m := re.fullmatch('="([^"]*)"', t.strip())) else t)
        if i >= len(linea):
            return out, frozenset(citadas)
        i += 1


def _renglones(contenido: Contenido, nombres: set[str], hoja: str | None, avisos: list[str]) -> tuple[list[_Renglon], str]:
    if not isinstance(contenido, (bytes, str, Sequence)):
        raise TypeError(f"leer recibe el texto, los bytes o los renglones de un archivo, no {type(contenido).__name__}")
    if isinstance(contenido, bytes):
        if contenido[:4] == b"PK\x03\x04":
            return _de_excel(contenido, hoja), ""
        if contenido[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
            if "EncryptedPackage".encode("utf-16-le") in contenido:
                raise _Detiene(1, "", "", "formato", "el Excel tiene contraseña: guarda una copia sin ella")
            raise _Detiene(1, "", "", "formato", "es un Excel antiguo (.xls): guárdalo como .xlsx o CSV")
        contenido = _decodifica(contenido, avisos)
    if isinstance(contenido, str):
        contenido = re.split("\r\n|\n|\r", contenido)
    lineas = list(contenido)
    if any(not isinstance(x, str) for x in lineas):
        if any(isinstance(x, str) for x in lineas):
            raise TypeError("la lista mezcla renglones de texto con renglones ya partidos en celdas: usa una sola forma")
        filas = [[_de_python(c) for c in x] for x in lineas]
        return _sin_blancos([_Renglon(n, x, " · ".join(map(_crudo, x))) for n, x in enumerate(filas, 1)]), ""
    ls = [str(x).rstrip("\r\n") for x in lineas]
    n0 = 0
    while n0 < len(ls) and ls[n0].strip("\ufeff \t;,|-") == "":
        n0 += 1
    if n0 < len(ls) and re.fullmatch("\ufeff?sep=.", ls[n0]):
        n0 += 1
        while n0 < len(ls) and ls[n0].strip() == "":
            n0 += 1
    if n0 >= len(ls):
        return [], ""
    ls[n0] = ls[n0].lstrip("\ufeff")
    def cuantas(sep: str, n: int = n0) -> tuple[int, int]:
        cs = (_parte(ls[n], sep) or ([], None))[0]
        return sum(any(_norma(x).startswith(n) for n in nombres) for x in cs), len(cs)
    # con un título arriba, el separador lo dice el primer renglón que sí nombra columnas
    guia = next((n for n in range(n0, min(n0 + 12, len(ls))) if max(cuantas(s, n) for s in "\t;,|")[0] > 0), n0)
    sep = max("\t;,|", key=lambda s: cuantas(s, guia))
    ancho = len((_parte(ls[n0], sep) or ([], None))[0])
    out: list[_Renglon] = []
    n, hueco = n0, False
    while n < len(ls):
        linea, partida, k = ls[n], _parte(ls[n], sep), 1
        if linea.strip() == "" or sep == "|" and re.fullmatch(r"[-|+\s]+", linea):
            n, hueco = n + 1, True
            continue
        if partida is None:
            # una celda entre comillas puede seguir en el renglón de abajo; se junta solo si así cuadra
            for m in range(2, min(50, len(ls) - n) + 1):
                junta = "\n".join(ls[n:n + m])
                otra = _parte(junta, sep)
                if otra is not None:
                    if len(otra[0]) == ancho or n == n0:
                        linea, partida, k = junta, otra, m
                    break
        out.append(_Renglon(n + 1, partida[0] if partida else None, linea, partida[1] if partida else frozenset(), hueco))
        n, hueco = n + k, False
    return out, sep


def _de_python(x: Any) -> Celda:
    """Una celda que viene de pandas o numpy: su «no hay» es una celda vacía."""
    if x is None or isinstance(x, (str, bool)):
        return x
    if not isinstance(x, (int, float, date)) and hasattr(x, "item"):
        x = x.item()
    if x is None or x != x or type(x).__name__ in ("NAType", "NaTType"):
        return None
    return x if isinstance(x, (int, float, date)) else str(x)


def _sin_blancos(rs: list[_Renglon]) -> list[_Renglon]:
    out: list[_Renglon] = []
    hueco = False
    for r in rs:
        if r.celdas is not None and all(map(_vacia, r.celdas)):
            hueco = True
            continue
        out.append(replace(r, tras_vacio=hueco))
        hueco = False
    return out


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
    if b"application/vnd.oasis.opendocument" in b[:200]:
        raise _Detiene(1, "", "", "formato", "es un archivo de LibreOffice (.ods): guárdalo como .xlsx o CSV")
    try:
        valores = openpyxl.load_workbook(io.BytesIO(b), data_only=True)
        formulas = openpyxl.load_workbook(io.BytesIO(b), data_only=False)
    except Exception as falla:
        raise _Detiene(1, "", "", "formato", "el .xlsx está dañado o incompleto: ábrelo en Excel y guárdalo de nuevo") from falla
    if hoja is not None and hoja not in valores.sheetnames:
        raise _Detiene(1, "", hoja, "hoja", f"no hay una hoja «{hoja}»; hay {', '.join(valores.sheetnames)}")
    a_la_vista = [h.title for h in valores.worksheets if h.sheet_state == "visible"]
    if hoja is None and len(a_la_vista) != 1:
        raise _Detiene(1, "", "", "hoja", f"el libro tiene varias hojas; di cuál con hoja=: {', '.join(a_la_vista)}")
    v, f = valores[hoja or a_la_vista[0]], formulas[hoja or a_la_vista[0]]
    combinadas = {(n, k): z.coord.split(":")[0] for z in v.merged_cells.ranges for n in range(z.min_row, z.max_row + 1) for k in range(z.min_col, z.max_col + 1) if (n, k) != (z.min_row, z.min_col)}
    out: list[_Renglon] = []
    for n, (fv, ff) in enumerate(zip(v.iter_rows(min_row=1, min_col=1), f.iter_rows(min_row=1, min_col=1)), 1):
        cs: list[Celda] = []
        formatos: dict[int, str] = {}
        malas: dict[int, tuple[str, str]] = {}
        tachado = False
        for i, (cv, cf) in enumerate(zip(fv, ff)):
            x = cv.value
            # una fórmula que nadie calculó no es una celda vacía
            cs.append("#SIN_CALCULAR" if x is None and cf.data_type == "f" else x if isinstance(x, (str, int, float, date)) or x is None else str(x))
            if (n, i + 1) in combinadas:
                malas[i] = ("combinada", f"está combinada con {combinadas[n, i + 1]}: sepárala, y escribe el dato en cada renglón")
            elif x is not None:
                formatos[i] = cv.number_format
                tachado = tachado or bool(cv.font and cv.font.strike)
        d = v.row_dimensions.get(n)
        out.append(_Renglon(n, cs, " · ".join(map(_crudo, cs)), formatos=formatos, malas=malas, escondido=bool(d is not None and d.hidden), tachado=tachado))
    out = _sin_blancos(out)
    # las columnas vacías de la derecha no son del encabezado
    if out and out[0].celdas is not None:
        k = max(i for i, x in enumerate(out[0].celdas) if not _vacia(x)) + 1
        out[0] = replace(out[0], celdas=out[0].celdas[:k])
    return out
