"""Carga de tarimas a camiones.

Orden del módulo: unidades y datos, reglas que dependen del día, lectores de
archivos, eventos y `actualizar`, y al final lo que se muestra (`resumen`, `pantalla`).

Las cantidades son fracciones exactas; solo se vuelven `float` al mostrarlas.
"""

import csv
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from enum import StrEnum
from fractions import Fraction
from math import floor
from typing import Final, NewType, assert_never

# ---------------------------------------------------------------- unidades

Dia = NewType("Dia", int)
Clave = NewType("Clave", str)

DIA_1: Final = date(2026, 12, 21)


@dataclass(frozen=True)
class Kg:
    valor: Fraction


@dataclass(frozen=True)
class PesosPorKg:
    valor: Fraction


@dataclass(frozen=True)
class PesosPorViaje:
    valor: Fraction


@dataclass(frozen=True)
class Pesos:
    """Dinero, siempre en centavos cerrados."""

    centavos: int


PESO_MIN: Final = Fraction(1)
PESO_MAX: Final = Fraction(2000)
COSTO_MIN: Final = Fraction(0)
COSTO_MAX: Final = Fraction(100)
MINIMO_MIN: Final = Fraction(0)
MINIMO_MAX: Final = Fraction(50000)
KG_POR_LIBRA: Final = Fraction("0.45359237")
VIGENCIA_TARIFA: Final = 30


def sumar(pesos: Sequence[Kg]) -> Kg:
    return Kg(sum((p.valor for p in pesos), Fraction(0)))


@dataclass(frozen=True)
class Cobro:
    """Lo que cobra el transportista. `minimo` es None si no pide un mínimo."""

    por_kg: PesosPorKg
    minimo: PesosPorViaje | None


def cobrar(peso: Kg, cobro: Cobro) -> Pesos:
    """R6 y C3, para un camión con tarimas. El medio centavo sube."""
    exacto = peso.valor * cobro.por_kg.valor
    if cobro.minimo is not None:
        exacto = max(exacto, cobro.minimo.valor)
    return Pesos(floor(exacto * 100 + Fraction(1, 2)))


# ---------------------------------------------------------------- datos


class Destino(StrEnum):
    LAREDO = "Laredo"
    SALTILLO = "Saltillo"


class Tipo(StrEnum):
    SECA = "seca"
    REFRIGERADA = "refrigerada"


# Días que vale una pesada según el tipo que la tarima tiene hoy (R1 y C2).
VIGENCIA_PESADA: Final[Mapping[Tipo, int]] = {Tipo.SECA: 7, Tipo.REFRIGERADA: 2}


class CamionId(StrEnum):
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"


@dataclass(frozen=True)
class Camion:
    destino: Destino
    capacidad: Kg
    posiciones: int


CAMIONES: Final[Mapping[CamionId, Camion]] = {
    CamionId.C1: Camion(Destino.LAREDO, Kg(Fraction(9000)), 12),
    CamionId.C2: Camion(Destino.SALTILLO, Kg(Fraction(3500)), 6),
    CamionId.C3: Camion(Destino.LAREDO, Kg(Fraction(3500)), 4),
}


class Motivo(StrEnum):
    VACIO = "VACIO"
    SIN_PESAR = "SIN_PESAR"
    PESADA_VENCIDA = "PESADA_VENCIDA"
    SOBREPESO = "SOBREPESO"
    SIN_TARIFA = "SIN_TARIFA"
    TARIFA_VENCIDA = "TARIFA_VENCIDA"


class Origen(StrEnum):
    BASCULA = "bascula"
    VENCIDA = "vencida"
    DECLARADO = "declarado"
    FALTA = "falta"


class Tabla(StrEnum):
    TARIMAS = "tarimas"
    PESADAS = "pesadas"
    PESADAS_LB = "pesadas_lb"
    TARIFAS = "tarifas"


@dataclass(frozen=True)
class Declarado:
    """Lo que dijo quien empacó. Nunca sirve para despachar."""

    kg: Kg


@dataclass(frozen=True)
class Pesada:
    """Lo que midió la báscula. Se consulta con `peso_para_planear`, que pide el día."""

    kg: Kg
    fecha: Dia


@dataclass(frozen=True)
class Tarifa:
    """Última cotización de un destino. `cobro` es None si llegó sin costo."""

    cobro: Cobro | None
    cotizada: Dia


@dataclass(frozen=True)
class Tarima:
    """Una tarima que no ha salido."""

    clave: Clave
    destino: Destino
    tipo: Tipo
    declarado: Declarado | None
    pesada: Pesada | None = None
    camion: CamionId | None = None


@dataclass(frozen=True)
class TarimaDespachada:
    clave: Clave
    destino: Destino
    tipo: Tipo
    kg: Kg


@dataclass(frozen=True)
class Salida:
    """Un camión que ya salió, con lo que valía ese día. Nada la modifica (R8)."""

    camion: CamionId
    dia: Dia
    peso: Kg
    costo: Pesos
    tarimas: tuple[TarimaDespachada, ...]


@dataclass(frozen=True)
class RenglonRechazado:
    tabla: Tabla
    renglon: int
    por: str


@dataclass(frozen=True)
class Estado:
    dia: Dia = Dia(1)
    tarimas: tuple[Tarima, ...] = ()
    salidas: tuple[Salida, ...] = ()
    tarifas: tuple[tuple[Destino, Tarifa], ...] = ()
    rechazos: tuple[RenglonRechazado, ...] = ()
    ignoradas: tuple[Clave, ...] = ()


@dataclass(frozen=True)
class Modelo:
    estado: Estado
    historia: tuple[Estado, ...] = ()
    aviso: str = ""


def inicio() -> Modelo:
    return Modelo(Estado())


# ---------------------------------------------------------------- reglas


@dataclass(frozen=True)
class PesoVigente:
    kg: Kg


@dataclass(frozen=True)
class PesoVencido:
    kg: Kg


@dataclass(frozen=True)
class PesoDesconocido:
    pass


type PesoPlan = PesoVigente | PesoVencido | Declarado | PesoDesconocido


def peso_para_planear(tarima: Tarima, hoy: Dia) -> PesoPlan:
    """R1, R2 y C2."""
    if tarima.pesada is not None:
        if hoy - tarima.pesada.fecha <= VIGENCIA_PESADA[tarima.tipo]:
            return PesoVigente(tarima.pesada.kg)
        return PesoVencido(tarima.pesada.kg)
    if tarima.declarado is not None:
        return tarima.declarado
    return PesoDesconocido()


def kg_de(plan: PesoPlan) -> Kg | None:
    match plan:
        case PesoVigente(kg) | PesoVencido(kg) | Declarado(kg):
            return kg
        case PesoDesconocido():
            return None
        case _:
            assert_never(plan)


def origen_de(plan: PesoPlan) -> Origen:
    match plan:
        case PesoVigente():
            return Origen.BASCULA
        case PesoVencido():
            return Origen.VENCIDA
        case Declarado():
            return Origen.DECLARADO
        case PesoDesconocido():
            return Origen.FALTA
        case _:
            assert_never(plan)


def tarifa_al_dia(estado: Estado, destino: Destino) -> Cobro | Motivo:
    """R5. Lo que se puede cobrar hoy o el motivo por el que no lo hay."""
    tarifa = dict(estado.tarifas).get(destino)
    if tarifa is None or tarifa.cobro is None:
        return Motivo.SIN_TARIFA
    if estado.dia - tarifa.cotizada > VIGENCIA_TARIFA:
        return Motivo.TARIFA_VENCIDA
    return tarifa.cobro


@dataclass(frozen=True)
class Evaluacion:
    """Cómo está hoy un camión abierto (R3, R6 y R7)."""

    tarimas: tuple[Tarima, ...]
    peso: Kg | None
    costo: Pesos | None
    motivos: tuple[Motivo, ...]


def evaluar(estado: Estado, camion: CamionId) -> Evaluacion:
    datos = CAMIONES[camion]
    lleva = tuple(t for t in estado.tarimas if t.camion is camion)
    planes = [peso_para_planear(t, estado.dia) for t in lleva]
    conocidos = [kg for kg in map(kg_de, planes) if kg is not None]
    peso = sumar(conocidos) if len(conocidos) == len(planes) else None
    tarifa = tarifa_al_dia(estado, datos.destino)

    motivos: list[Motivo] = []
    if not lleva:
        motivos.append(Motivo.VACIO)
    if any(isinstance(p, Declarado | PesoDesconocido) for p in planes):
        motivos.append(Motivo.SIN_PESAR)
    if any(isinstance(p, PesoVencido) for p in planes):
        motivos.append(Motivo.PESADA_VENCIDA)
    if peso is not None and peso.valor > datos.capacidad.valor:
        motivos.append(Motivo.SOBREPESO)
    costo: Pesos | None = None
    if isinstance(tarifa, Motivo):
        motivos.append(tarifa)
    elif peso is not None:
        costo = cobrar(peso, tarifa) if lleva else Pesos(0)
    return Evaluacion(lleva, peso, costo, tuple(motivos))


# ---------------------------------------------------------------- celdas


class Ilegible(Exception):
    """Una celda, un renglón o un encabezado que no se acepta; el texto dice por qué."""


_ERROR_EXCEL: Final = re.compile(
    r"#(\S*[!?]|N/?[AD]|#*|[A-Z_]+)|ERR:[0-9]+", re.IGNORECASE
)
_CIENTIFICO: Final = re.compile(r"[0-9]+([.,][0-9]+)?E[+-]?[0-9]+", re.IGNORECASE)
_LARGO_NUMERO: Final = 40


def leer_numero(texto: str) -> Fraction:
    """Un número sin signo con punto o coma decimal; si caben dos lecturas, ninguna."""
    if len(texto) > _LARGO_NUMERO:
        raise Ilegible("número demasiado largo")
    lecturas: set[Fraction] = set()
    if re.fullmatch(r"[0-9]+([.,][0-9]+)?", texto):
        lecturas.add(Fraction(texto.replace(",", ".")))
    for miles, decimal in ((".", ","), (",", ".")):
        m, d = re.escape(miles), re.escape(decimal)
        if re.fullmatch(rf"[1-9][0-9]{{0,2}}({m}[0-9]{{3}})+({d}[0-9]+)?", texto):
            lecturas.add(Fraction(texto.replace(miles, "").replace(decimal, ".")))
    if not lecturas:
        raise Ilegible(f"no se puede leer el número «{texto}»")
    if len(lecturas) > 1:
        raise Ilegible(f"«{texto}» se puede leer como miles o como decimales")
    return lecturas.pop()


def _en_limites(valor: Fraction, minimo: Fraction, maximo: Fraction) -> Fraction:
    if not minimo <= valor <= maximo:
        raise Ilegible(f"está fuera de {minimo} a {maximo}")
    return valor


def leer_kg(texto: str) -> Kg:
    return Kg(_en_limites(leer_numero(texto), PESO_MIN, PESO_MAX))


def leer_libras(texto: str) -> Kg:
    """Libras de la celda, ya en kg. Los límites se revisan en kg."""
    return Kg(_en_limites(leer_numero(texto) * KG_POR_LIBRA, PESO_MIN, PESO_MAX))


def leer_minimo(texto: str) -> PesosPorViaje:
    return PesosPorViaje(_en_limites(leer_numero(texto), MINIMO_MIN, MINIMO_MAX))


def leer_costo(texto: str) -> PesosPorKg:
    return PesosPorKg(_en_limites(leer_numero(texto), COSTO_MIN, COSTO_MAX))


_MESES: Final[Mapping[str, int]] = {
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
            "sep sept septiembre september",
            "oct octubre october",
            "nov noviembre november",
            "dic diciembre dec december",
        ),
        start=1,
    )
    for nombre in nombres.split()
}
_HORA: Final = r"(?:[ t](?:[01]?[0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?)?"
_ANIO_PRIMERO: Final = re.compile(
    r"([0-9]{4})([-/.])([0-9]{1,2})\2([0-9]{1,2})" + _HORA
)
_ANIO_AL_FINAL: Final = re.compile(
    r"([0-9]{1,2})([-/.])([0-9]{1,2})\2([0-9]{4})" + _HORA
)
_MES_CON_LETRA: Final = re.compile(
    r"([0-9]{1,2})(?:[-/ ]| de )([a-z]+)\.?(?:[-/ ]| de )([0-9]{4})" + _HORA
)


def leer_fecha(texto: str, hoy: Dia) -> Dia:
    """El día que dice la celda; si día y mes se pueden confundir, ninguno."""
    limpio = texto.casefold()
    candidatas: list[tuple[int, int, int]] = []
    if m := _ANIO_PRIMERO.fullmatch(limpio):
        candidatas = [(int(m[1]), int(m[3]), int(m[4]))]
    elif m := _ANIO_AL_FINAL.fullmatch(limpio):
        a, b, anio = int(m[1]), int(m[3]), int(m[4])
        candidatas = [(anio, b, a), (anio, a, b)]
    elif (m := _MES_CON_LETRA.fullmatch(limpio)) and m[2] in _MESES:
        candidatas = [(int(m[3]), _MESES[m[2]], int(m[1]))]
    lecturas: set[date] = set()
    for anio, mes, dia in candidatas:
        try:
            lecturas.add(date(anio, mes, dia))
        except ValueError:
            pass  # esa lectura no existe en el calendario
    if not lecturas:
        raise Ilegible(f"no se puede leer la fecha «{texto}»")
    if len(lecturas) > 1:
        raise Ilegible(f"en «{texto}» no se sabe cuál es el día y cuál el mes")
    leida = Dia((lecturas.pop() - DIA_1).days + 1)
    if leida > hoy:
        raise Ilegible(f"la fecha «{texto}» es de después de hoy")
    return leida


def leer_clave(texto: str) -> Clave:
    clave = unicodedata.normalize("NFC", texto)
    if not clave:
        raise Ilegible("falta la clave de la tarima")
    if (
        not clave.isprintable()
        or _ERROR_EXCEL.fullmatch(clave)
        or _CIENTIFICO.fullmatch(clave)
    ):
        raise Ilegible("no se puede leer la clave de la tarima")
    return Clave(clave)


def _normalizar(texto: str) -> str:
    """Minúsculas, sin acentos y con la puntuación simple vuelta espacio.

    Los símbolos raros (€, %, *) se quedan, para que no pasen por conocidos.
    """
    sin_acentos = "".join(
        c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)
    )
    con_por = sin_acentos.casefold().replace("/", " por ")
    return " ".join(re.sub(r"[()\[\]{}_.:,;\-]", " ", con_por).split())


_DESTINOS: Final[Mapping[str, Destino]] = {_normalizar(d): d for d in Destino}


def leer_destino(texto: str) -> Destino:
    destino = _DESTINOS.get(_normalizar(texto))
    if destino is None:
        raise Ilegible(f"ningún camión va al destino «{texto}»")
    return destino


def leer_tipo(texto: str) -> Tipo:
    try:
        return Tipo(_normalizar(texto))
    except ValueError:
        raise Ilegible(f"el tipo «{texto}» no es seca ni refrigerada") from None


# ---------------------------------------------------------------- archivos

_KG: Final = r"(?:kgs?|kilos?|kilogramos?)"
_UNIDAD_KG: Final = re.compile(rf"(?:en )?{_KG}")
_UNIDAD_LB: Final = re.compile(r"(?:en )?(?:lbs?|libras?)")
_PESOS: Final = r"(?:pesos(?: mexicanos| mxn)?|mxn|m n|\$)"
_UNIDAD_COSTO: Final = re.compile(rf"(?:en )?(?:{_PESOS}(?: por {_KG})?|por {_KG})")
_UNIDAD_MINIMO: Final = re.compile(rf"(?:en )?(?:{_PESOS}(?: por viaje)?|por viaje)")
_COLUMNAS_DE_UNIDAD: Final = frozenset(
    {"unidad", "unidades", "um", "unit", "units", "moneda", "divisa", "currency"}
)


@dataclass(frozen=True)
class Formato:
    """Qué columnas pide una tabla. La primera es la clave que no se repite.

    `numeros` dice qué unidades puede nombrar el encabezado de cada columna numérica,
    y `unidad`, las que puede traer una columna aparte de unidad o moneda.
    """

    tabla: Tabla
    columnas: tuple[str, ...]
    numeros: Mapping[str, re.Pattern[str]]
    unidad: re.Pattern[str]


_TARIMAS: Final = Formato(
    Tabla.TARIMAS,
    ("tarima", "destino", "peso", "tipo"),
    {"peso": _UNIDAD_KG},
    _UNIDAD_KG,
)
_PESADAS: Final = Formato(
    Tabla.PESADAS, ("tarima", "peso", "fecha"), {"peso": _UNIDAD_KG}, _UNIDAD_KG
)
_PESADAS_LB: Final = Formato(
    Tabla.PESADAS_LB, ("tarima", "peso", "fecha"), {"peso": _UNIDAD_LB}, _UNIDAD_LB
)
_TARIFAS: Final = Formato(
    Tabla.TARIFAS,
    ("destino", "costo", "cotizada", "minimo"),
    {"costo": _UNIDAD_COSTO, "minimo": _UNIDAD_MINIMO},
    _UNIDAD_COSTO,
)


@dataclass(frozen=True)
class Encabezado:
    separador: str
    nombres: tuple[str, ...]
    posiciones: Mapping[str, int]


def _partir(renglon: str, separador: str, *, estricto: bool = True) -> list[str]:
    try:
        filas = list(
            csv.reader([renglon.rstrip("\r\n")], delimiter=separador, strict=estricto)
        )
    except csv.Error as error:
        raise Ilegible("las comillas o los saltos del renglón están mal") from error
    return [celda.strip() for fila in filas for celda in fila]


def _leer_encabezado(formato: Formato, renglones: Sequence[str]) -> Encabezado:
    if not renglones:
        raise Ilegible("el archivo está vacío")
    primero = renglones[0].removeprefix("\ufeff").removeprefix("ï»¿")
    problema = "faltan columnas: se piden " + ", ".join(formato.columnas)
    for separador in (";", "\t", ","):
        try:
            nombres = tuple(_normalizar(c) for c in _partir(primero, separador))
        except Ilegible:
            continue
        posiciones: dict[str, int] = {}
        repetida = False
        otra_unidad: list[str] = []
        for i, nombre in enumerate(nombres):
            base, _, resto = nombre.partition(" ")
            if base in formato.numeros:
                if resto and not formato.numeros[base].fullmatch(resto):
                    otra_unidad.append(base)
            elif nombre in formato.columnas:
                base = nombre
            else:
                continue
            repetida |= base in posiciones
            posiciones[base] = i
        if len(posiciones) < len(formato.columnas):
            continue
        if repetida:
            problema = "el encabezado trae una columna repetida"
        elif otra_unidad:
            problema = f"la columna {otra_unidad[0]} no viene en la unidad que se pide"
        else:
            return Encabezado(separador, nombres, posiciones)
    raise Ilegible(problema)


def _celdas_validas(
    formato: Formato, encabezado: Encabezado, renglon: str
) -> Mapping[str, str]:
    """Las celdas que se piden, si el renglón completo es de fiar."""
    celdas = _partir(renglon, encabezado.separador)
    if len(celdas) != len(encabezado.nombres):
        raise Ilegible("no trae las mismas columnas que el encabezado")
    for nombre, celda in zip(encabezado.nombres, celdas):
        if _ERROR_EXCEL.fullmatch(celda):
            raise Ilegible(f"trae un error de Excel: {celda}")
        if celda and not nombre:
            raise Ilegible("trae un dato en una columna sin nombre")
        if celda and nombre in _COLUMNAS_DE_UNIDAD:
            unidad = _normalizar(celda)
            if not any(formato.unidad.fullmatch(u) for u in (unidad, f"por {unidad}")):
                raise Ilegible(f"viene en otra unidad: {celda}")
    return {nombre: celdas[i] for nombre, i in encabezado.posiciones.items()}


def _leer_archivo[F](
    formato: Formato,
    renglones: Sequence[str],
    leer_llave: Callable[[str], str],
    leer_fila: Callable[[int, Mapping[str, str]], F],
) -> tuple[tuple[F, ...], tuple[RenglonRechazado, ...]]:
    try:
        encabezado = _leer_encabezado(formato, renglones)
    except Ilegible as error:
        return (), (RenglonRechazado(formato.tabla, 1, str(error)),)

    columna_llave = encabezado.posiciones[formato.columnas[0]]

    def llave_de(renglon: str) -> str | None:
        """La llave, aunque lo demás esté mal: sirve para ver si se repite."""
        try:
            return leer_llave(
                _partir(renglon, encabezado.separador, estricto=False)[columna_llave]
            )
        except (Ilegible, IndexError):
            return None

    con_datos = [
        (numero, renglon, llave_de(renglon))
        for numero, renglon in enumerate(renglones[1:], start=2)
        if renglon.replace(encabezado.separador, "").strip()
    ]
    veces = Counter(llave for _, _, llave in con_datos if llave is not None)
    filas: list[F] = []
    rechazos: list[RenglonRechazado] = []
    for numero, renglon, llave in con_datos:
        try:
            if llave is not None and veces[llave] > 1:
                raise Ilegible(f"{llave} viene más de una vez en el archivo")
            filas.append(
                leer_fila(numero, _celdas_validas(formato, encabezado, renglon))
            )
        except Ilegible as error:
            rechazos.append(RenglonRechazado(formato.tabla, numero, str(error)))
    return tuple(filas), tuple(rechazos)


@dataclass(frozen=True)
class FilaTarima:
    renglon: int
    clave: Clave
    destino: Destino
    tipo: Tipo
    declarado: Declarado | None


@dataclass(frozen=True)
class FilaPesada:
    renglon: int
    clave: Clave
    pesada: Pesada


@dataclass(frozen=True)
class FilaTarifa:
    renglon: int
    destino: Destino
    tarifa: Tarifa


@dataclass(frozen=True)
class CargarTarimas:
    filas: tuple[FilaTarima, ...]
    rechazos: tuple[RenglonRechazado, ...]


@dataclass(frozen=True)
class CargarPesadas:
    """De cualquiera de las dos básculas: aquí las pesadas ya vienen en kg."""

    tabla: Tabla
    filas: tuple[FilaPesada, ...]
    rechazos: tuple[RenglonRechazado, ...]


@dataclass(frozen=True)
class CargarTarifas:
    filas: tuple[FilaTarifa, ...]
    rechazos: tuple[RenglonRechazado, ...]


def leer_tarimas(renglones: Sequence[str]) -> CargarTarimas:
    def fila(renglon: int, c: Mapping[str, str]) -> FilaTarima:
        declarado = Declarado(leer_kg(c["peso"])) if c["peso"] else None
        return FilaTarima(
            renglon,
            leer_clave(c["tarima"]),
            leer_destino(c["destino"]),
            leer_tipo(c["tipo"]),
            declarado,
        )

    return CargarTarimas(*_leer_archivo(_TARIMAS, renglones, leer_clave, fila))


def leer_pesadas(hoy: int, renglones: Sequence[str]) -> CargarPesadas:
    return _leer_bascula(_PESADAS, leer_kg, hoy, renglones)


def leer_pesadas_lb(hoy: int, renglones: Sequence[str]) -> CargarPesadas:
    """C1. La báscula que pesa en libras."""
    return _leer_bascula(_PESADAS_LB, leer_libras, hoy, renglones)


def _leer_bascula(
    formato: Formato,
    leer_peso: Callable[[str], Kg],
    hoy: int,
    renglones: Sequence[str],
) -> CargarPesadas:
    def fila(renglon: int, c: Mapping[str, str]) -> FilaPesada:
        pesada = Pesada(leer_peso(c["peso"]), leer_fecha(c["fecha"], Dia(hoy)))
        return FilaPesada(renglon, leer_clave(c["tarima"]), pesada)

    return CargarPesadas(
        formato.tabla, *_leer_archivo(formato, renglones, leer_clave, fila)
    )


def leer_tarifas(hoy: int, renglones: Sequence[str]) -> CargarTarifas:
    def fila(renglon: int, c: Mapping[str, str]) -> FilaTarifa:
        minimo = leer_minimo(c["minimo"]) if c["minimo"] else None
        cobro = Cobro(leer_costo(c["costo"]), minimo) if c["costo"] else None
        tarifa = Tarifa(cobro, leer_fecha(c["cotizada"], Dia(hoy)))
        return FilaTarifa(renglon, leer_destino(c["destino"]), tarifa)

    return CargarTarifas(*_leer_archivo(_TARIFAS, renglones, leer_destino, fila))


# ---------------------------------------------------------------- eventos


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


type Carga = CargarTarimas | CargarPesadas | CargarTarifas
type Evento = (
    Carga | Asignar | Quitar | Pesar | Despachar | AvanzarDia | Deshacer | Reiniciar
)


class NoSePuede(Exception):
    """La acción se rechaza; el texto es el aviso."""


def actualizar(modelo: Modelo, evento: Evento) -> Modelo:
    estado = modelo.estado
    if isinstance(evento, Deshacer):
        if not modelo.historia:
            return replace(modelo, aviso="No hay nada que deshacer.")
        return Modelo(modelo.historia[-1], modelo.historia[:-1])
    if isinstance(evento, CargarTarimas | CargarPesadas | CargarTarifas):
        evento = _sin_fechas_futuras(evento, estado.dia)
        # Los rechazos se muestran aunque la carga no haya cambiado nada más.
        estado = replace(estado, rechazos=evento.rechazos, ignoradas=())
    try:
        nuevo = _aplicar(estado, evento)
    except NoSePuede as error:
        return replace(modelo, estado=estado, aviso=str(error))
    return Modelo(nuevo, (*modelo.historia, modelo.estado))


def _aplicar(
    estado: Estado,
    evento: Carga | Asignar | Quitar | Pesar | Despachar | AvanzarDia | Reiniciar,
) -> Estado:
    match evento:
        case CargarTarimas() | CargarPesadas() | CargarTarifas() if not evento.filas:
            raise NoSePuede("No entró ningún renglón del archivo: queda lo que había.")
        case CargarTarimas(filas=filas):
            return _cargar_tarimas(estado, filas)
        case CargarPesadas(filas=pesadas):
            return _cargar_pesadas(estado, pesadas)
        case CargarTarifas(filas=tarifas):
            return _cargar_tarifas(estado, tarifas)
        case Asignar(tarima=clave, camion=camion):
            return _asignar(estado, _tarima_en_anden(estado, clave), camion)
        case Quitar(tarima=clave):
            tarima = _tarima_en_anden(estado, clave)
            if tarima.camion is None:
                raise NoSePuede(f"La tarima {clave} no está en ningún camión.")
            return _cambiar(estado, replace(tarima, camion=None))
        case Pesar(tarima=clave, kg=kg):
            tarima = _tarima_en_anden(estado, clave)
            pesada = Pesada(_kg_capturados(kg), estado.dia)
            return _cambiar(estado, _con_pesada(tarima, pesada))
        case Despachar(camion=camion):
            return _despachar(estado, _camion_abierto(estado, camion))
        case AvanzarDia():
            return replace(estado, dia=Dia(estado.dia + 1))
        case Reiniciar():
            return Estado()
        case _:
            assert_never(evento)


def _sin_fechas_futuras(carga: Carga, hoy: Dia) -> Carga:
    """Revisa otra vez las fechas, por si el archivo se leyó con otro «hoy»."""

    def separar[F: (FilaPesada, FilaTarifa)](
        tabla: Tabla, filas: tuple[F, ...], fecha: Callable[[F], Dia]
    ) -> tuple[tuple[F, ...], tuple[RenglonRechazado, ...]]:
        return tuple(f for f in filas if fecha(f) <= hoy), tuple(
            RenglonRechazado(tabla, f.renglon, "la fecha es de después de hoy")
            for f in filas
            if fecha(f) > hoy
        )

    match carga:
        case CargarTarimas():
            return carga
        case CargarPesadas():
            pesadas, malas = separar(
                carga.tabla, carga.filas, lambda f: f.pesada.fecha
            )
            return CargarPesadas(carga.tabla, pesadas, carga.rechazos + malas)
        case CargarTarifas():
            tarifas, malas = separar(
                Tabla.TARIFAS, carga.filas, lambda f: f.tarifa.cotizada
            )
            return CargarTarifas(tarifas, carga.rechazos + malas)
        case _:
            assert_never(carga)


def _claves_despachadas(estado: Estado) -> frozenset[Clave]:
    return frozenset(t.clave for s in estado.salidas for t in s.tarimas)


def _tarima_en_anden(estado: Estado, clave: str) -> Tarima:
    for tarima in estado.tarimas:
        if tarima.clave == clave:
            return tarima
    if clave in _claves_despachadas(estado):
        raise NoSePuede(f"La tarima {clave} ya salió: no se puede cambiar.")
    raise NoSePuede(f"La tarima {clave} no está en la lista.")


def _camion_abierto(estado: Estado, camion: str) -> CamionId:
    try:
        encontrado = CamionId(camion)
    except ValueError:
        raise NoSePuede(f"No hay un camión {camion}.") from None
    if any(s.camion is encontrado for s in estado.salidas):
        raise NoSePuede(f"El camión {camion} ya salió.")
    return encontrado


def _cambiar(estado: Estado, nueva: Tarima) -> Estado:
    return replace(
        estado,
        tarimas=tuple(nueva if t.clave == nueva.clave else t for t in estado.tarimas),
    )


def _con_pesada(tarima: Tarima, pesada: Pesada) -> Tarima:
    """R1: manda la más nueva; en el mismo día, la última que llegó."""
    if tarima.pesada is not None and pesada.fecha < tarima.pesada.fecha:
        return tarima
    return replace(tarima, pesada=pesada)


def _kg_capturados(kg: float) -> Kg:
    """R9. Toma el número como se escribió: 0.1 es un décimo exacto."""
    # Quien captura puede mandar cualquier cosa, aunque el tipo diga float.
    crudo: object = kg
    if (
        isinstance(crudo, bool)
        or not isinstance(crudo, int | float)
        or not PESO_MIN <= crudo <= PESO_MAX
    ):
        raise NoSePuede(
            f"El peso capturado no está entre {PESO_MIN} y {PESO_MAX} kg: no se guardó."
        )
    return Kg(Fraction(str(crudo)))


def _asignar(estado: Estado, tarima: Tarima, camion: str) -> Estado:
    """R4."""
    destino_camion = _camion_abierto(estado, camion)
    datos = CAMIONES[destino_camion]
    if datos.destino is not tarima.destino:
        raise NoSePuede(
            f"La tarima {tarima.clave} va a {tarima.destino}"
            f" y el camión {camion} a {datos.destino}."
        )
    otras = sum(
        t.camion is destino_camion and t.clave != tarima.clave for t in estado.tarimas
    )
    if otras >= datos.posiciones:
        raise NoSePuede(f"El camión {camion} no tiene posiciones libres.")
    return _cambiar(estado, replace(tarima, camion=destino_camion))


def _despachar(estado: Estado, camion: CamionId) -> Estado:
    """R7 y R8. Las tarimas pasan a la salida: ninguna otra acción las alcanza."""
    hoy = evaluar(estado, camion)
    if hoy.motivos or hoy.peso is None or hoy.costo is None:
        raise NoSePuede(f"El camión {camion} no puede salir: {', '.join(hoy.motivos)}.")
    salen: list[TarimaDespachada] = []
    for tarima in hoy.tarimas:
        plan = peso_para_planear(tarima, estado.dia)
        if not isinstance(plan, PesoVigente):
            raise NoSePuede(f"La tarima {tarima.clave} no tiene pesada vigente.")
        salen.append(TarimaDespachada(tarima.clave, tarima.destino, tarima.tipo, plan.kg))
    salida = Salida(camion, estado.dia, hoy.peso, hoy.costo, tuple(salen))
    return replace(
        estado,
        tarimas=tuple(t for t in estado.tarimas if t.camion is not camion),
        salidas=(*estado.salidas, salida),
    )


def _cargar_tarimas(estado: Estado, filas: tuple[FilaTarima, ...]) -> Estado:
    """R10."""
    despachadas = _claves_despachadas(estado)
    antes = {t.clave: t for t in estado.tarimas}
    lista: list[Tarima] = []
    for fila in filas:
        if fila.clave in despachadas:
            continue
        previa = antes.get(fila.clave)
        lista.append(
            Tarima(
                fila.clave,
                fila.destino,
                fila.tipo,
                fila.declarado,
                previa.pesada if previa else None,
                previa.camion if previa and previa.destino is fila.destino else None,
            )
        )
    return replace(
        estado,
        tarimas=tuple(lista),
        ignoradas=tuple(f.clave for f in filas if f.clave in despachadas),
    )


def _cargar_pesadas(estado: Estado, filas: tuple[FilaPesada, ...]) -> Estado:
    """R1 y R11."""
    llegan = {f.clave: f.pesada for f in filas}
    en_anden = {t.clave for t in estado.tarimas}
    return replace(
        estado,
        tarimas=tuple(
            _con_pesada(t, llegan[t.clave]) if t.clave in llegan else t
            for t in estado.tarimas
        ),
        ignoradas=tuple(f.clave for f in filas if f.clave not in en_anden),
    )


def _cargar_tarifas(estado: Estado, filas: tuple[FilaTarifa, ...]) -> Estado:
    """R5."""
    tarifas = dict(estado.tarifas)
    for fila in filas:
        actual = tarifas.get(fila.destino)
        if actual is None or fila.tarifa.cotizada >= actual.cotizada:
            tarifas[fila.destino] = fila.tarifa
    return replace(estado, tarifas=tuple(tarifas.items()))


# ---------------------------------------------------------------- lo que se muestra


@dataclass(frozen=True)
class TarimaResumen:
    tarima: str
    destino: str
    camion: str
    peso: list[float]
    de: str
    despachada: bool
    tipo: str


@dataclass(frozen=True)
class CamionResumen:
    camion: str
    despachado: bool
    posiciones: int
    peso: list[float]
    costo: list[float]
    motivos: list[str]


@dataclass(frozen=True)
class RechazoResumen:
    tabla: str
    renglon: int


@dataclass(frozen=True)
class Resumen:
    dia: int
    tarimas: list[TarimaResumen]
    camiones: list[CamionResumen]
    rechazos: list[RechazoResumen]
    ignoradas: list[str]
    aviso: str


def _lista_kg(kg: Kg | None) -> list[float]:
    return [] if kg is None else [float(kg.valor)]


def _lista_pesos(pesos: Pesos | None) -> list[float]:
    return [] if pesos is None else [pesos.centavos / 100]


def _resumen_camion(estado: Estado, camion: CamionId) -> CamionResumen:
    for salida in estado.salidas:
        if salida.camion is camion:
            return CamionResumen(
                camion.value,
                True,
                len(salida.tarimas),
                _lista_kg(salida.peso),
                _lista_pesos(salida.costo),
                [],
            )
    hoy = evaluar(estado, camion)
    return CamionResumen(
        camion.value,
        False,
        len(hoy.tarimas),
        _lista_kg(hoy.peso),
        _lista_pesos(hoy.costo),
        [m.value for m in hoy.motivos],
    )


def resumen(modelo: Modelo) -> Resumen:
    estado = modelo.estado
    tarimas: list[TarimaResumen] = []
    for t in estado.tarimas:
        plan = peso_para_planear(t, estado.dia)
        tarimas.append(
            TarimaResumen(
                t.clave,
                t.destino.value,
                "" if t.camion is None else t.camion.value,
                _lista_kg(kg_de(plan)),
                origen_de(plan).value,
                False,
                t.tipo.value,
            )
        )
    for salida in estado.salidas:
        for d in salida.tarimas:
            tarimas.append(
                TarimaResumen(
                    d.clave,
                    d.destino.value,
                    salida.camion.value,
                    _lista_kg(d.kg),
                    Origen.BASCULA.value,
                    True,
                    d.tipo.value,
                )
            )
    return Resumen(
        estado.dia,
        tarimas,
        [_resumen_camion(estado, c) for c in CamionId],
        [RechazoResumen(r.tabla.value, r.renglon) for r in estado.rechazos],
        list(estado.ignoradas),
        modelo.aviso,
    )


_EXPLICACION: Final[Mapping[Origen, str]] = {
    Origen.BASCULA: "de báscula",
    Origen.VENCIDA: "pesada VENCIDA, hay que pesar otra vez",
    Origen.DECLARADO: "declarado, FALTA PESAR",
    Origen.FALTA: "nunca se ha pesado ni lo declararon",
}


def pantalla(modelo: Modelo) -> list[str]:
    datos = resumen(modelo)
    lineas = [f"Día {datos.dia}"]
    if datos.aviso:
        lineas.append(f"AVISO: {datos.aviso}")
    lineas.append("CAMIONES")
    for c in datos.camiones:
        fijo = CAMIONES[CamionId(c.camion)]
        peso = f"{c.peso[0]} kg" if c.peso else "peso no se sabe"
        costo = f"${c.costo[0]:.2f}" if c.costo else "costo no se sabe"
        if c.despachado:
            situacion = "YA SALIÓ"
        elif c.motivos:
            situacion = "NO PUEDE SALIR: " + ", ".join(c.motivos)
        else:
            situacion = "PUEDE SALIR"
        lineas.append(
            f"{c.camion} a {fijo.destino}: {c.posiciones} de {fijo.posiciones}"
            f" posiciones, {peso} de {fijo.capacidad.valor} kg, {costo}. {situacion}"
        )
    lineas.append("TARIMAS")
    for t in datos.tarimas:
        peso = f"{t.peso[0]} kg" if t.peso else "peso no se sabe"
        lugar = t.camion or "sin camión"
        salio = ", ya salió" if t.despachada else ""
        lineas.append(
            f"{t.tarima} ({t.tipo}) a {t.destino}, {lugar}{salio}:"
            f" {peso} ({_EXPLICACION[Origen(t.de)]})"
        )
    if modelo.estado.rechazos:
        lineas.append("RENGLONES QUE NO ENTRARON EN LA ÚLTIMA CARGA")
        lineas.extend(
            f"{r.tabla}, renglón {r.renglon}: {r.por}" for r in modelo.estado.rechazos
        )
    if datos.ignoradas:
        lineas.append(
            "Tarimas ignoradas en la última carga (no están en la lista o ya salieron): "
            + ", ".join(datos.ignoradas)
        )
    return lineas
