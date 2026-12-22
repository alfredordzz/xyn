"""Carga de tarimas a camiones: qué va en cada camión, cuánto pesa y si puede salir.

Lo dudoso no entra en silencio y lo que no se sabe es None, nunca cero.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal, localcontext
from enum import Enum
from typing import NewType, assert_never

# --- Unidades y claves -------------------------------------------------------

Dia = NewType("Dia", int)
Clave = NewType("Clave", str)
Destino = NewType("Destino", str)
KgDeclarado = NewType("KgDeclarado", Decimal)
KgBascula = NewType("KgBascula", Decimal)
Libras = NewType("Libras", Decimal)
KgPlan = NewType("KgPlan", Decimal)
PesosPorKg = NewType("PesosPorKg", Decimal)
Pesos = NewType("Pesos", Decimal)

DIA_UNO = date(2026, 12, 21)
KG_MIN, KG_MAX = Decimal(1), Decimal(2000)
COSTO_MIN, COSTO_MAX = Decimal(0), Decimal(100)
MINIMO_MIN, MINIMO_MAX = Decimal(0), Decimal(50000)
KG_POR_LIBRA = Decimal("0.45359237")
VIGENCIA_TARIFA = 30
# Con este límite toda suma y todo producto son exactos (ver PRECISION).
DIGITOS_MAX = 20
PRECISION = 80


class CamionId(Enum):
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"


@dataclass(frozen=True)
class Camion:
    id: CamionId
    destino: Destino
    capacidad: Decimal
    posiciones: int


CAMIONES: tuple[Camion, ...] = (
    Camion(CamionId.C1, Destino("Laredo"), Decimal(9000), 12),
    Camion(CamionId.C2, Destino("Saltillo"), Decimal(3500), 6),
    Camion(CamionId.C3, Destino("Laredo"), Decimal(3500), 4),
)


class Motivo(Enum):
    VACIO = "VACIO"
    SIN_PESAR = "SIN_PESAR"
    PESADA_VENCIDA = "PESADA_VENCIDA"
    SOBREPESO = "SOBREPESO"
    SIN_TARIFA = "SIN_TARIFA"
    TARIFA_VENCIDA = "TARIFA_VENCIDA"


class Tipo(Enum):
    SECA = "seca"
    REFRIGERADA = "refrigerada"


class Tabla(Enum):
    TARIMAS = "tarimas"
    PESADAS = "pesadas"
    PESADAS_LB = "pesadas_lb"
    TARIFAS = "tarifas"


# --- Datos que vencen: se leen con el día de hoy -----------------------------


@dataclass(frozen=True)
class Pesada:
    kg: KgBascula
    fecha: Dia


@dataclass(frozen=True)
class Tarifa:
    """costo None: la cotización más nueva vino sin costo. minimo None: no hay."""

    destino: Destino
    costo: PesosPorKg | None
    minimo: Pesos | None
    cotizada: Dia


@dataclass(frozen=True)
class DeBascula:
    kg: KgBascula


@dataclass(frozen=True)
class DeBasculaVencida:
    kg: KgBascula
    fecha: Dia


@dataclass(frozen=True)
class SoloDeclarado:
    kg: KgDeclarado


@dataclass(frozen=True)
class PesoFalta:
    pass


type LecturaPeso = DeBascula | DeBasculaVencida | SoloDeclarado | PesoFalta


@dataclass(frozen=True)
class TarifaVigente:
    costo: PesosPorKg
    minimo: Pesos | None


@dataclass(frozen=True)
class TarifaVencida:
    cotizada: Dia


@dataclass(frozen=True)
class SinTarifa:
    pass


type LecturaTarifa = TarifaVigente | TarifaVencida | SinTarifa


def vigencia_pesada(tipo: Tipo) -> int:
    """Días que vale una pesada."""
    match tipo:
        case Tipo.SECA:
            return 7
        case Tipo.REFRIGERADA:
            return 2
        case _:
            assert_never(tipo)


def leer_pesada_hoy(
    pesada: Pesada, tipo: Tipo, hoy: Dia
) -> DeBascula | DeBasculaVencida:
    if hoy - pesada.fecha <= vigencia_pesada(tipo):
        return DeBascula(pesada.kg)
    return DeBasculaVencida(pesada.kg, pesada.fecha)


def leer_tarifa_hoy(tarifa: Tarifa | None, hoy: Dia) -> LecturaTarifa:
    if tarifa is None or tarifa.costo is None:
        return SinTarifa()
    if hoy - tarifa.cotizada <= VIGENCIA_TARIFA:
        return TarifaVigente(tarifa.costo, tarifa.minimo)
    return TarifaVencida(tarifa.cotizada)


# --- Estado ------------------------------------------------------------------


@dataclass(frozen=True)
class Tarima:
    """Una tarima que no ha salido."""

    clave: Clave
    destino: Destino
    tipo: Tipo
    declarado: KgDeclarado | None
    pesada: Pesada | None = None
    camion: CamionId | None = None


@dataclass(frozen=True)
class TarimaSalida:
    clave: Clave
    destino: Destino
    tipo: Tipo
    kg: KgBascula


@dataclass(frozen=True)
class Salida:
    """Un camión despachado, con lo que valía ese día. Nada lo recalcula."""

    camion: CamionId
    dia: Dia
    peso: KgPlan
    costo: Pesos
    tarimas: tuple[TarimaSalida, ...]


@dataclass(frozen=True)
class RenglonRechazado:
    tabla: Tabla
    renglon: int
    razon: str


@dataclass(frozen=True)
class Estado:
    dia: Dia = Dia(1)
    tarimas: tuple[Tarima, ...] = ()
    tarifas: tuple[Tarifa, ...] = ()
    salidas: tuple[Salida, ...] = ()
    rechazos: tuple[RenglonRechazado, ...] = ()
    ignoradas: tuple[Clave, ...] = ()


@dataclass(frozen=True)
class Modelo:
    estado: Estado = Estado()
    historia: tuple[Estado, ...] = ()
    aviso: str = ""


def inicio() -> Modelo:
    return Modelo()


# --- Eventos -----------------------------------------------------------------


@dataclass(frozen=True)
class FilaTarima:
    renglon: int
    clave: Clave
    destino: Destino
    tipo: Tipo
    declarado: KgDeclarado | None


@dataclass(frozen=True)
class FilaPesada:
    renglon: int
    clave: Clave
    pesada: Pesada


@dataclass(frozen=True)
class FilaTarifa:
    renglon: int
    tarifa: Tarifa


@dataclass(frozen=True)
class CargarTarimas:
    filas: tuple[FilaTarima, ...]
    rechazos: tuple[RenglonRechazado, ...]


@dataclass(frozen=True)
class CargarPesadas:
    """De cualquiera de las dos básculas; tabla dice cuál. El peso ya viene en kg."""

    tabla: Tabla
    filas: tuple[FilaPesada, ...]
    rechazos: tuple[RenglonRechazado, ...]


@dataclass(frozen=True)
class CargarTarifas:
    filas: tuple[FilaTarifa, ...]
    rechazos: tuple[RenglonRechazado, ...]


@dataclass(frozen=True)
class Asignar:
    tarima: str
    camion: str


@dataclass(frozen=True)
class Quitar:
    tarima: str


@dataclass(frozen=True)
class Pesar:
    tarima: str
    kg: float


@dataclass(frozen=True)
class Despachar:
    camion: str


@dataclass(frozen=True)
class AvanzarDia:
    pass


@dataclass(frozen=True)
class Deshacer:
    pass


@dataclass(frozen=True)
class Reiniciar:
    pass


type Evento = (
    CargarTarimas
    | CargarPesadas
    | CargarTarifas
    | Asignar
    | Quitar
    | Pesar
    | Despachar
    | AvanzarDia
    | Deshacer
    | Reiniciar
)

# --- Lectura de celdas -------------------------------------------------------


class NoSeLee(Exception):
    """La celda, el renglón o el encabezado no se acepta; el texto dice por qué."""


def _limpiar(texto: str) -> str:
    """Quita espacios de sobra, también los duros que deja Excel.

    NFC y no NFKC: NFKC volvería 50² un 502.
    """
    return " ".join(unicodedata.normalize("NFC", texto).split())


def _doblar(texto: str) -> str:
    """Forma para comparar sin mayúsculas ni acentos."""
    partes = unicodedata.normalize("NFD", _limpiar(texto).casefold())
    return "".join(c for c in partes if not unicodedata.combining(c))


_ERROR_EXCEL = re.compile(
    r"#(?:N/?[AD]|[¡¿]?[^\W\d_][\w/ ]*[!?]|#+|GETTING_DATA|OBTENIENDO_DATOS)",
    re.IGNORECASE,
)
_CIENTIFICA = re.compile(r"[0-9]+(?:[.,][0-9]+)?E[+-]?[0-9]+", re.IGNORECASE)
_ENTERO = r"(?:0|[1-9][0-9]*)"
_SIMPLE = re.compile(rf"({_ENTERO})(?:[.,]([0-9]+))?")
_MILES_COMA = re.compile(r"[1-9][0-9]{0,2}(?:,[0-9]{3})+(?:\.[0-9]+)?")
_MILES_PUNTO = re.compile(r"[1-9][0-9]{0,2}(?:\.[0-9]{3})+(?:,[0-9]+)?")


def leer_numero(texto: str) -> Decimal:
    """El número, solo si se puede leer de una manera. 1,234 y 1.234 tienen dos."""
    lecturas: set[Decimal] = set()
    if _SIMPLE.fullmatch(texto):
        lecturas.add(Decimal(texto.replace(",", ".")))
    if _MILES_COMA.fullmatch(texto):
        lecturas.add(Decimal(texto.replace(",", "")))
    if _MILES_PUNTO.fullmatch(texto):
        lecturas.add(Decimal(texto.replace(".", "").replace(",", ".")))
    if not lecturas:
        raise NoSeLee(f"no se puede leer el número {texto!r}")
    if len(lecturas) > 1:
        raise NoSeLee(f"el número {texto!r} se puede leer de dos maneras")
    if sum(c.isdigit() for c in texto) > DIGITOS_MAX:
        raise NoSeLee("el número tiene demasiados dígitos")
    return lecturas.pop()


def _en_limites(valor: Decimal, minimo: Decimal, maximo: Decimal) -> Decimal:
    if not minimo <= valor <= maximo:
        raise NoSeLee(f"{valor} está fuera de los límites ({minimo} a {maximo})")
    return valor


def _leer_kg(celda: str) -> Decimal:
    sin_unidad = re.sub(r" ?kgs?$", "", celda, flags=re.IGNORECASE)
    return _en_limites(leer_numero(sin_unidad), KG_MIN, KG_MAX)


def libras_a_kg(libras: Libras) -> Decimal:
    with localcontext(prec=PRECISION):
        return libras * KG_POR_LIBRA


def _leer_libras(celda: str) -> Decimal:
    """Los kg de una celda en libras. Los límites son en kg."""
    sin_unidad = re.sub(r" ?lbs?$", "", celda, flags=re.IGNORECASE)
    kg = libras_a_kg(Libras(leer_numero(sin_unidad)))
    return _en_limites(kg, KG_MIN, KG_MAX)


def _leer_dinero(celda: str, minimo: Decimal, maximo: Decimal) -> Decimal | None:
    if not celda:
        return None
    return _en_limites(leer_numero(re.sub(r"^\$ ?", "", celda)), minimo, maximo)


_MESES: dict[str, int] = {
    nombre: numero
    for numero, nombres in enumerate(
        (
            "ene enero jan january",
            "feb febrero february",
            "mar marzo march",
            "abr abril apr april",
            "may mayo",
            "jun junio june",
            "jul julio july",
            "ago agosto aug august",
            "sep sept septiembre setiembre september",
            "oct octubre october",
            "nov noviembre november",
            "dic diciembre dec december",
        ),
        start=1,
    )
    for nombre in nombres.split()
}
_HORA = re.compile(r"[ T](?:[01]?[0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9](?:\.0+)?)?$")
_ANIO_PRIMERO = re.compile(r"([0-9]{4})([-/.])([0-9]{1,2})\2([0-9]{1,2})")
_ANIO_AL_FINAL = re.compile(r"([0-9]{1,2})([-/.])([0-9]{1,2})\2([0-9]{4})")
_CON_MES = re.compile(r"([0-9]{1,2})(-|/| | de )([a-z]+)\.?\2([0-9]{4})")


def _dia_de(fecha: date) -> Dia:
    return Dia((fecha - DIA_UNO).days + 1)


def leer_fecha(texto: str) -> Dia:
    """La fecha, solo si se puede leer de una manera. 05/12/2026 tiene dos."""
    solo_fecha = _doblar(_HORA.sub("", texto))
    candidatas: list[tuple[int, int, int]] = []
    if m := _ANIO_PRIMERO.fullmatch(solo_fecha):
        candidatas = [(int(m[1]), int(m[3]), int(m[4]))]
    elif m := _ANIO_AL_FINAL.fullmatch(solo_fecha):
        a, b, anio = int(m[1]), int(m[3]), int(m[4])
        candidatas = [(anio, b, a), (anio, a, b)]
    elif (m := _CON_MES.fullmatch(solo_fecha)) and m[3] in _MESES:
        candidatas = [(int(m[4]), _MESES[m[3]], int(m[1]))]
    fechas: set[date] = set()
    for anio, mes, dia in candidatas:
        try:
            fechas.add(date(anio, mes, dia))
        except ValueError:
            continue
    if not fechas:
        raise NoSeLee(f"no se puede leer la fecha {texto!r}")
    if len(fechas) > 1:
        raise NoSeLee(f"la fecha {texto!r} se puede leer de dos maneras")
    return _dia_de(fechas.pop())


def _leer_fecha_pasada(texto: str, hoy: Dia) -> Dia:
    dia = leer_fecha(texto)
    if dia > hoy:
        raise NoSeLee("la fecha es de después de hoy")
    return dia


def _leer_texto(celda: str, que: str) -> str:
    if not celda:
        raise NoSeLee(f"falta {que}")
    if '"' in celda or not celda.isprintable() or "\ufffd" in celda:
        raise NoSeLee(f"no se puede leer {que}")
    return celda


def _leer_clave(celda: str) -> Clave:
    texto = _leer_texto(celda, "la tarima")
    if _ERROR_EXCEL.fullmatch(texto) or _CIENTIFICA.fullmatch(texto):
        raise NoSeLee("Excel dañó la clave de la tarima")
    if not any(c.isalnum() for c in texto):
        raise NoSeLee("no se puede leer la tarima")
    return Clave(texto)


_DESTINOS: dict[str, Destino] = {_doblar(c.destino): c.destino for c in CAMIONES}


def _leer_destino(celda: str) -> Destino:
    texto = _leer_texto(celda, "el destino")
    if _ERROR_EXCEL.fullmatch(texto) or not any(c.isalpha() for c in texto):
        raise NoSeLee("no se puede leer el destino")
    return _DESTINOS.get(_doblar(texto), Destino(texto))


def _leer_tipo(celda: str) -> Tipo:
    tipo = next((t for t in Tipo if t.value == _doblar(celda)), None)
    if tipo is None:
        raise NoSeLee(f"el tipo {celda!r} no es seca ni refrigerada")
    return tipo


# --- Lectura de archivos -----------------------------------------------------

_KG = r"(?:kgs?|kilos?|kilogramos?)"
_PESOS = r"(?:en )?(?:pesos|mxn|m n|mn|\$)"
# Por columna con número, las unidades que puede decir el archivo.
type Unidades = dict[str, re.Pattern[str]]
_EN_KG: Unidades = {"peso": re.compile(rf"(?:en )?{_KG}")}
_EN_LIBRAS: Unidades = {"peso": re.compile(r"(?:en )?(?:lbs?|libras?)")}
_EN_PESOS: Unidades = {
    "costo": re.compile(rf"{_PESOS}(?: ?(?:/|por) ?{_KG})?|(?:/|por) ?{_KG}"),
    "minimo": re.compile(rf"{_PESOS}(?: ?(?:/|por) ?viaje)?|(?:/|por) ?viaje"),
}
_COLUMNAS_DE_UNIDAD = {"unidad", "unit", "um", "u m", "moneda", "currency", "divisa"}


def _sin_signos(texto: str) -> str:
    return " ".join(re.sub(r"[()\[\]_.,:;-]", " ", _doblar(texto)).split())


@dataclass(frozen=True)
class _Encabezado:
    separador: str
    columnas: dict[str, int]
    nombres: tuple[str, ...]


@dataclass(frozen=True)
class _Fila:
    renglon: int
    celdas: dict[str, str]


def _partir(renglon: str, separador: str, *, estricto: bool) -> list[str] | None:
    try:
        filas = list(csv.reader([renglon], delimiter=separador, strict=estricto))
    except csv.Error:
        return None
    return [_limpiar(c) for c in filas[0]] if filas else []


def _buscar_columna(nombres: Sequence[str], columna: str, unidades: Unidades) -> int:
    unidad = unidades.get(columna)
    if unidad is None:
        lugares = [i for i, n in enumerate(nombres) if n == columna]
    else:
        lugares = [
            i for i, n in enumerate(nombres) if re.match(rf"{columna}(?![a-z0-9])", n)
        ]
    if not lugares:
        raise NoSeLee(f"falta la columna {columna.capitalize()}")
    if len(lugares) > 1:
        raise NoSeLee(f"hay más de una columna {columna.capitalize()}")
    resto = nombres[lugares[0]].removeprefix(columna).strip()
    if unidad is not None and resto and not unidad.fullmatch(resto):
        raise NoSeLee(f"la columna {columna.capitalize()} viene en otra unidad: {resto}")
    return lugares[0]


def _leer_encabezado(
    renglon: str, columnas: Sequence[str], unidades: Unidades
) -> _Encabezado:
    limpio = renglon.removeprefix("\ufeff").removeprefix("ï»¿").rstrip("\r\n")
    fallas: list[tuple[int, NoSeLee]] = []
    for separador in (",", ";", "\t"):
        celdas = _partir(limpio, separador, estricto=True)
        if celdas is None:
            continue
        nombres = tuple(_sin_signos(c) for c in celdas)
        try:
            lugares = {c: _buscar_columna(nombres, c, unidades) for c in columnas}
        except NoSeLee as falla:
            fallas.append((len(celdas), falla))
            continue
        return _Encabezado(separador, lugares, nombres)
    if not fallas:
        raise NoSeLee("no se puede leer el encabezado")
    raise max(fallas, key=lambda f: f[0])[1]


def _revisar_forma(
    renglon: str, celdas: Sequence[str], encabezado: _Encabezado, unidad: re.Pattern[str]
) -> None:
    """El renglón completo: celdas en su lugar, sin errores de Excel ni otra unidad."""
    if _partir(renglon, encabezado.separador, estricto=True) is None:
        raise NoSeLee("las comillas no cierran")
    ancho = len(encabezado.nombres)
    if len(celdas) < ancho:
        raise NoSeLee("le faltan celdas")
    # Una celda de más suele ser un decimal con coma partido en dos.
    sin_nombre = [
        c for i, c in enumerate(celdas) if i >= ancho or not encabezado.nombres[i]
    ]
    if any(sin_nombre):
        raise NoSeLee("tiene celdas de más")
    if any(_ERROR_EXCEL.fullmatch(c) for c in celdas):
        raise NoSeLee("trae un error de Excel")
    for nombre, celda in zip(encabezado.nombres, celdas):
        if nombre in _COLUMNAS_DE_UNIDAD and celda:
            if not unidad.fullmatch(_sin_signos(celda)):
                raise NoSeLee(f"viene en otra unidad: {celda}")


def _leer_archivo[F](
    tabla: Tabla,
    renglones: Sequence[str],
    columnas: tuple[str, ...],
    unidades: Unidades,
    leer_fila: Callable[[_Fila], F],
) -> tuple[tuple[F, ...], tuple[RenglonRechazado, ...]]:
    """Las filas buenas y los rechazos. La primera columna es la que no se repite."""
    try:
        if not renglones:
            raise NoSeLee("el archivo está vacío")
        encabezado = _leer_encabezado(renglones[0], columnas, unidades)
    except NoSeLee as falla:
        return (), (RenglonRechazado(tabla, 1, str(falla)),)

    llave = columnas[0]
    unidad = next(unidades[c] for c in columnas if c in unidades)
    buenas: list[tuple[int, str, F]] = []
    rechazos: list[RenglonRechazado] = []
    veces: Counter[str] = Counter()
    for n, crudo in enumerate(renglones[1:], start=2):
        renglon = crudo.rstrip("\r\n")
        celdas = _partir(renglon, encabezado.separador, estricto=False)
        if celdas is not None and not any(celdas):
            continue
        # La clave se cuenta aunque el renglón salga malo: sigue siendo repetida.
        lugar = encabezado.columnas[llave]
        clave = ""
        if celdas is not None and lugar < len(celdas):
            clave = _doblar(celdas[lugar])
            veces[clave] += 1
        try:
            if celdas is None:
                raise NoSeLee("no se puede leer el renglón")
            _revisar_forma(renglon, celdas, encabezado, unidad)
            por_nombre = {c: celdas[i] for c, i in encabezado.columnas.items()}
            buenas.append((n, clave, leer_fila(_Fila(n, por_nombre))))
        except NoSeLee as falla:
            rechazos.append(RenglonRechazado(tabla, n, str(falla)))
    filas: list[F] = []
    for n, clave, fila in buenas:
        if veces[clave] > 1:
            rechazos.append(RenglonRechazado(tabla, n, f"{llave} repetida en el archivo"))
        else:
            filas.append(fila)
    return tuple(filas), tuple(sorted(rechazos, key=lambda r: r.renglon))


def leer_tarimas(renglones: Sequence[str]) -> CargarTarimas:
    def fila(f: _Fila) -> FilaTarima:
        peso = f.celdas["peso"]
        return FilaTarima(
            f.renglon,
            _leer_clave(f.celdas["tarima"]),
            _leer_destino(f.celdas["destino"]),
            _leer_tipo(f.celdas["tipo"]),
            KgDeclarado(_leer_kg(peso)) if peso else None,
        )

    columnas = ("tarima", "destino", "peso", "tipo")
    return CargarTarimas(
        *_leer_archivo(Tabla.TARIMAS, renglones, columnas, _EN_KG, fila)
    )


def _leer_bascula(
    tabla: Tabla,
    hoy: int,
    renglones: Sequence[str],
    unidades: Unidades,
    leer_peso: Callable[[str], Decimal],
) -> CargarPesadas:
    def fila(f: _Fila) -> FilaPesada:
        clave = _leer_clave(f.celdas["tarima"])
        kg = KgBascula(leer_peso(f.celdas["peso"]))
        fecha = _leer_fecha_pasada(f.celdas["fecha"], Dia(hoy))
        return FilaPesada(f.renglon, clave, Pesada(kg, fecha))

    columnas = ("tarima", "peso", "fecha")
    return CargarPesadas(
        tabla, *_leer_archivo(tabla, renglones, columnas, unidades, fila)
    )


def leer_pesadas(hoy: int, renglones: Sequence[str]) -> CargarPesadas:
    return _leer_bascula(Tabla.PESADAS, hoy, renglones, _EN_KG, _leer_kg)


def leer_pesadas_lb(hoy: int, renglones: Sequence[str]) -> CargarPesadas:
    return _leer_bascula(Tabla.PESADAS_LB, hoy, renglones, _EN_LIBRAS, _leer_libras)


def leer_tarifas(hoy: int, renglones: Sequence[str]) -> CargarTarifas:
    def fila(f: _Fila) -> FilaTarifa:
        destino = _leer_destino(f.celdas["destino"])
        costo = _leer_dinero(f.celdas["costo"], COSTO_MIN, COSTO_MAX)
        minimo = _leer_dinero(f.celdas["minimo"], MINIMO_MIN, MINIMO_MAX)
        cotizada = _leer_fecha_pasada(f.celdas["cotizada"], Dia(hoy))
        tarifa = Tarifa(
            destino,
            None if costo is None else PesosPorKg(costo),
            None if minimo is None else Pesos(minimo),
            cotizada,
        )
        return FilaTarifa(f.renglon, tarifa)

    columnas = ("destino", "costo", "minimo", "cotizada")
    return CargarTarifas(
        *_leer_archivo(Tabla.TARIFAS, renglones, columnas, _EN_PESOS, fila)
    )


# --- Cálculos ----------------------------------------------------------------


def peso_para_planear(tarima: Tarima, hoy: Dia) -> LecturaPeso:
    """R1 y R2."""
    if tarima.pesada is not None:
        return leer_pesada_hoy(tarima.pesada, tarima.tipo, hoy)
    if tarima.declarado is not None:
        return SoloDeclarado(tarima.declarado)
    return PesoFalta()


def _kg_y_origen(lectura: LecturaPeso) -> tuple[KgPlan | None, str]:
    match lectura:
        case DeBascula(kg):
            return KgPlan(kg), "bascula"
        case DeBasculaVencida(kg):
            return KgPlan(kg), "vencida"
        case SoloDeclarado(declarado):
            return KgPlan(declarado), "declarado"
        case PesoFalta():
            return None, "falta"
        case _:
            assert_never(lectura)


def _sumar(pesos: Iterable[Decimal]) -> KgPlan:
    with localcontext(prec=PRECISION):
        return KgPlan(sum(pesos, Decimal(0)))


def calcular_costo(peso: KgPlan, tarifa: TarifaVigente) -> Pesos:
    """R6 y C3, para un camión con tarimas. El medio centavo sube."""
    with localcontext(prec=PRECISION):
        costo = peso * tarifa.costo
        if tarifa.minimo is not None:
            costo = max(costo, tarifa.minimo)
        return Pesos(costo.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class Cuenta:
    """Lo que se sabe hoy de un camión abierto."""

    tarimas: tuple[Tarima, ...]
    peso: KgPlan | None
    costo: Pesos | None
    motivos: tuple[Motivo, ...]


def _tarifa_de(estado: Estado, destino: Destino) -> Tarifa | None:
    return next((t for t in estado.tarifas if t.destino == destino), None)


def _salida_de(estado: Estado, camion: CamionId) -> Salida | None:
    return next((s for s in estado.salidas if s.camion is camion), None)


def cuenta_de(estado: Estado, camion: Camion) -> Cuenta:
    """R3, R6 y R7."""
    tarimas = tuple(t for t in estado.tarimas if t.camion is camion.id)
    lecturas = [peso_para_planear(t, estado.dia) for t in tarimas]
    conocidos = [kg for kg, _ in map(_kg_y_origen, lecturas) if kg is not None]
    peso = _sumar(conocidos) if len(conocidos) == len(tarimas) else None

    motivos: list[Motivo] = []
    if not tarimas:
        motivos.append(Motivo.VACIO)
    if any(isinstance(x, SoloDeclarado | PesoFalta) for x in lecturas):
        motivos.append(Motivo.SIN_PESAR)
    if any(isinstance(x, DeBasculaVencida) for x in lecturas):
        motivos.append(Motivo.PESADA_VENCIDA)
    if peso is not None and peso > camion.capacidad:
        motivos.append(Motivo.SOBREPESO)

    costo: Pesos | None = None
    tarifa = leer_tarifa_hoy(_tarifa_de(estado, camion.destino), estado.dia)
    match tarifa:
        case TarifaVigente():
            if not tarimas:
                costo = Pesos(Decimal(0))
            elif peso is not None:
                costo = calcular_costo(peso, tarifa)
        case TarifaVencida():
            motivos.append(Motivo.TARIFA_VENCIDA)
        case SinTarifa():
            motivos.append(Motivo.SIN_TARIFA)
        case _:
            assert_never(tarifa)
    return Cuenta(tarimas, peso, costo, tuple(motivos))


# --- Acciones ----------------------------------------------------------------


class NoSePuede(Exception):
    """La acción se rechaza; el texto es el aviso."""


def _despachadas(estado: Estado) -> dict[str, CamionId]:
    """Por clave doblada: 't1' no vuelve a salir si ya salió 'T1'."""
    return {_doblar(t.clave): s.camion for s in estado.salidas for t in s.tarimas}


def _tarima_abierta(estado: Estado, clave: str) -> Tarima:
    for tarima in estado.tarimas:
        if tarima.clave == clave:
            return tarima
    if any(t.clave == clave for s in estado.salidas for t in s.tarimas):
        raise NoSePuede(f"La tarima {clave} ya salió.")
    raise NoSePuede(f"La tarima {clave} no está en la lista.")


def _camion_abierto(estado: Estado, texto: str) -> Camion:
    camion = next((c for c in CAMIONES if c.id.value == texto), None)
    if camion is None:
        raise NoSePuede(f"No existe el camión {texto}.")
    if _salida_de(estado, camion.id) is not None:
        raise NoSePuede(f"El camión {texto} ya salió.")
    return camion


def _cambiar_tarima(estado: Estado, nueva: Tarima) -> Estado:
    return replace(
        estado,
        tarimas=tuple(nueva if t.clave == nueva.clave else t for t in estado.tarimas),
    )


def _asignar(estado: Estado, evento: Asignar) -> Estado:
    tarima = _tarima_abierta(estado, evento.tarima)
    camion = _camion_abierto(estado, evento.camion)
    if tarima.destino != camion.destino:
        raise NoSePuede(
            f"La tarima {tarima.clave} va a {tarima.destino} y el camión "
            f"{camion.id.value} va a {camion.destino}."
        )
    if tarima.camion is camion.id:
        raise NoSePuede(f"La tarima {tarima.clave} ya está en {camion.id.value}.")
    if sum(t.camion is camion.id for t in estado.tarimas) >= camion.posiciones:
        raise NoSePuede(f"El camión {camion.id.value} no tiene posición libre.")
    return _cambiar_tarima(estado, replace(tarima, camion=camion.id))


def _quitar(estado: Estado, evento: Quitar) -> Estado:
    tarima = _tarima_abierta(estado, evento.tarima)
    if tarima.camion is None:
        raise NoSePuede(f"La tarima {tarima.clave} no está en ningún camión.")
    return _cambiar_tarima(estado, replace(tarima, camion=None))


def _pesar(estado: Estado, evento: Pesar) -> Estado:
    tarima = _tarima_abierta(estado, evento.tarima)
    # La anotación no obliga a quien llama, y comparar un Decimal con NaN truena.
    es_numero = isinstance(evento.kg, int | float) and not isinstance(evento.kg, bool)
    if not es_numero or evento.kg != evento.kg or not KG_MIN <= evento.kg <= KG_MAX:
        raise NoSePuede(f"El peso debe estar entre {KG_MIN} y {KG_MAX} kg.")
    pesada = Pesada(KgBascula(Decimal(str(evento.kg))), estado.dia)
    return _cambiar_tarima(estado, replace(tarima, pesada=pesada))


def _despachar(estado: Estado, evento: Despachar) -> Estado:
    camion = _camion_abierto(estado, evento.camion)
    cuenta = cuenta_de(estado, camion)
    if cuenta.motivos:
        lista = ", ".join(m.value for m in cuenta.motivos)
        raise NoSePuede(f"El camión {camion.id.value} no puede salir: {lista}.")
    salen: list[TarimaSalida] = []
    for tarima in cuenta.tarimas:
        lectura = peso_para_planear(tarima, estado.dia)
        # Segundo candado: aunque alguien cambie los motivos, solo sale lo pesado.
        if not isinstance(lectura, DeBascula):
            raise NoSePuede(f"La tarima {tarima.clave} no tiene pesada vigente.")
        salen.append(
            TarimaSalida(tarima.clave, tarima.destino, tarima.tipo, lectura.kg)
        )
    if cuenta.peso is None or cuenta.costo is None:
        raise NoSePuede(f"No se sabe el peso o el costo de {camion.id.value}.")
    salida = Salida(camion.id, estado.dia, cuenta.peso, cuenta.costo, tuple(salen))
    return replace(
        estado,
        tarimas=tuple(t for t in estado.tarimas if t.camion is not camion.id),
        salidas=(*estado.salidas, salida),
    )


def _cargar_tarimas(estado: Estado, evento: CargarTarimas) -> Estado:
    """R10."""
    salieron = _despachadas(estado)
    antes = {t.clave: t for t in estado.tarimas}
    lista: list[Tarima] = []
    ignoradas: list[Clave] = []
    for fila in evento.filas:
        if _doblar(fila.clave) in salieron:
            ignoradas.append(fila.clave)
            continue
        nueva = Tarima(fila.clave, fila.destino, fila.tipo, fila.declarado)
        vieja = antes.get(fila.clave)
        if vieja is not None:
            sigue = vieja.destino == fila.destino
            nueva = replace(
                nueva, pesada=vieja.pesada, camion=vieja.camion if sigue else None
            )
        lista.append(nueva)
    return replace(
        estado,
        tarimas=tuple(lista),
        rechazos=evento.rechazos,
        ignoradas=tuple(ignoradas),
    )


def _cargar_pesadas(estado: Estado, evento: CargarPesadas) -> Estado:
    """R1 y R11."""
    lista = {t.clave: t for t in estado.tarimas}
    ignoradas: list[Clave] = []
    for fila in evento.filas:
        tarima = lista.get(fila.clave)
        if tarima is None:
            ignoradas.append(fila.clave)
        elif tarima.pesada is None or fila.pesada.fecha >= tarima.pesada.fecha:
            lista[fila.clave] = replace(tarima, pesada=fila.pesada)
    return replace(
        estado,
        tarimas=tuple(lista.values()),
        rechazos=evento.rechazos,
        ignoradas=tuple(ignoradas),
    )


def _cargar_tarifas(estado: Estado, evento: CargarTarifas) -> Estado:
    """R5."""
    tarifas = {t.destino: t for t in estado.tarifas}
    for fila in evento.filas:
        actual = tarifas.get(fila.tarifa.destino)
        if actual is None or fila.tarifa.cotizada >= actual.cotizada:
            tarifas[fila.tarifa.destino] = fila.tarifa
    return replace(
        estado,
        tarifas=tuple(tarifas.values()),
        rechazos=evento.rechazos,
        ignoradas=(),
    )


def _pesadas_a_hoy(evento: CargarPesadas, hoy: Dia) -> CargarPesadas:
    """El archivo pudo leerse otro día (y deshacerse): la fecha se revisa otra vez."""
    futuras = {f.renglon for f in evento.filas if f.pesada.fecha > hoy}
    return CargarPesadas(
        evento.tabla,
        tuple(f for f in evento.filas if f.renglon not in futuras),
        _con_futuras(evento.rechazos, evento.tabla, futuras),
    )


def _tarifas_a_hoy(evento: CargarTarifas, hoy: Dia) -> CargarTarifas:
    futuras = {f.renglon for f in evento.filas if f.tarifa.cotizada > hoy}
    return CargarTarifas(
        tuple(f for f in evento.filas if f.renglon not in futuras),
        _con_futuras(evento.rechazos, Tabla.TARIFAS, futuras),
    )


def _con_futuras(
    rechazos: tuple[RenglonRechazado, ...], tabla: Tabla, futuras: set[int]
) -> tuple[RenglonRechazado, ...]:
    nuevos = (
        RenglonRechazado(tabla, n, "la fecha es de después de hoy") for n in futuras
    )
    return tuple(sorted((*rechazos, *nuevos), key=lambda r: r.renglon))


def _aplicar(estado: Estado, evento: Evento) -> Estado:
    match evento:
        case CargarTarimas():
            return _cargar_tarimas(estado, evento)
        case CargarPesadas():
            return _cargar_pesadas(estado, evento)
        case CargarTarifas():
            return _cargar_tarifas(estado, evento)
        case Asignar():
            return _asignar(estado, evento)
        case Quitar():
            return _quitar(estado, evento)
        case Pesar():
            return _pesar(estado, evento)
        case Despachar():
            return _despachar(estado, evento)
        case AvanzarDia():
            return replace(estado, dia=Dia(estado.dia + 1))
        case Reiniciar():
            return Estado()
        case Deshacer():
            raise NoSePuede("No hay nada que deshacer.")
        case _:
            assert_never(evento)


def actualizar(modelo: Modelo, evento: Evento) -> Modelo:
    """El modelo siguiente. Si la acción se rechaza, los datos quedan iguales."""
    estado = modelo.estado
    if isinstance(evento, Deshacer) and modelo.historia:
        return Modelo(modelo.historia[-1], modelo.historia[:-1])
    if isinstance(evento, CargarPesadas):
        evento = _pesadas_a_hoy(evento, estado.dia)
    elif isinstance(evento, CargarTarifas):
        evento = _tarifas_a_hoy(evento, estado.dia)
    if isinstance(evento, CargarTarimas | CargarPesadas | CargarTarifas):
        if not evento.filas:
            # No es un cambio (no va a la historia), pero sí se dice qué no entró.
            informe = replace(estado, rechazos=evento.rechazos, ignoradas=())
            aviso = "No entró ningún renglón del archivo; queda lo que había."
            return replace(modelo, estado=informe, aviso=aviso)
    try:
        nuevo = _aplicar(estado, evento)
    except NoSePuede as falla:
        return replace(modelo, aviso=str(falla))
    return Modelo(nuevo, (*modelo.historia, estado))


# --- Resumen -----------------------------------------------------------------


@dataclass(frozen=True)
class ResumenTarima:
    tarima: str
    destino: str
    camion: str
    peso: list[float]
    de: str
    despachada: bool
    tipo: str


@dataclass(frozen=True)
class ResumenCamion:
    camion: str
    despachado: bool
    posiciones: int
    peso: list[float]
    costo: list[float]
    motivos: list[str]


@dataclass(frozen=True)
class Rechazo:
    tabla: str
    renglon: int


@dataclass(frozen=True)
class Resumen:
    dia: int
    tarimas: list[ResumenTarima]
    camiones: list[ResumenCamion]
    rechazos: list[Rechazo]
    ignoradas: list[str]
    aviso: str


def _lista(valor: Decimal | None) -> list[float]:
    return [] if valor is None else [float(valor)]


def _resumen_tarima(tarima: Tarima, hoy: Dia) -> ResumenTarima:
    kg, de = _kg_y_origen(peso_para_planear(tarima, hoy))
    camion = "" if tarima.camion is None else tarima.camion.value
    return ResumenTarima(
        tarima.clave,
        tarima.destino,
        camion,
        _lista(kg),
        de,
        despachada=False,
        tipo=tarima.tipo.value,
    )


def _resumen_camion(estado: Estado, camion: Camion) -> ResumenCamion:
    nombre = camion.id.value
    salida = _salida_de(estado, camion.id)
    if salida is not None:
        peso, costo = _lista(salida.peso), _lista(salida.costo)
        return ResumenCamion(nombre, True, len(salida.tarimas), peso, costo, [])
    cuenta = cuenta_de(estado, camion)
    return ResumenCamion(
        nombre,
        False,
        len(cuenta.tarimas),
        _lista(cuenta.peso),
        _lista(cuenta.costo),
        [m.value for m in cuenta.motivos],
    )


def resumen(modelo: Modelo) -> Resumen:
    estado = modelo.estado
    salieron = [
        ResumenTarima(
            t.clave,
            t.destino,
            s.camion.value,
            [float(t.kg)],
            "bascula",
            despachada=True,
            tipo=t.tipo.value,
        )
        for s in estado.salidas
        for t in s.tarimas
    ]
    return Resumen(
        dia=estado.dia,
        tarimas=salieron + [_resumen_tarima(t, estado.dia) for t in estado.tarimas],
        camiones=[_resumen_camion(estado, c) for c in CAMIONES],
        rechazos=[Rechazo(r.tabla.value, r.renglon) for r in estado.rechazos],
        ignoradas=list(estado.ignoradas),
        aviso=modelo.aviso,
    )


# --- Pantalla ----------------------------------------------------------------

_ORIGEN = {
    "bascula": "báscula",
    "vencida": "PESADA VENCIDA",
    "declarado": "declarado, sin pesar",
    "falta": "sin pesar ni declarar",
}


def _mostrar(valor: list[float], unidad: str) -> str:
    return f"{valor[0]:.15g} {unidad}" if valor else "no se sabe"


def _fecha_de(dia: int) -> str:
    try:
        return (DIA_UNO + timedelta(days=dia - 1)).isoformat()
    except OverflowError:
        return "fecha fuera de calendario"


def pantalla(modelo: Modelo) -> list[str]:
    datos = resumen(modelo)
    lineas = [f"Día {datos.dia} ({_fecha_de(datos.dia)})"]
    if datos.aviso:
        lineas.append(f"AVISO: {datos.aviso}")
    lineas.append("Camiones")
    for camion, c in zip(CAMIONES, datos.camiones):
        if c.despachado:
            estado = "YA SALIÓ"
        elif c.motivos:
            estado = "NO PUEDE SALIR: " + ", ".join(c.motivos)
        else:
            estado = "puede salir"
        lineas.append(
            f"  {c.camion} a {camion.destino}: {c.posiciones}/{camion.posiciones} "
            f"posiciones, peso {_mostrar(c.peso, 'kg')} de {camion.capacidad} kg, "
            f"costo {_mostrar(c.costo, 'pesos')}. {estado}"
        )
    lineas.append("Tarimas")
    destinos = {str(c.destino) for c in CAMIONES}
    for t in datos.tarimas:
        lugar = t.camion or "sin camión"
        if t.destino not in destinos:
            lugar = "ningún camión va a ese destino"
        salio = ", ya salió" if t.despachada else ""
        lineas.append(
            f"  {t.tarima} ({t.tipo}) a {t.destino}: {_mostrar(t.peso, 'kg')} "
            f"({_ORIGEN[t.de]}), {lugar}{salio}"
        )
    if modelo.estado.rechazos:
        lineas.append("Renglones que no entraron en la última carga")
        lineas += [
            f"  {r.tabla.value}, renglón {r.renglon}: {r.razon}"
            for r in modelo.estado.rechazos
        ]
    if datos.ignoradas:
        lineas.append("Tarimas ignoradas en la última carga: " + ", ".join(datos.ignoradas))
    return lineas
