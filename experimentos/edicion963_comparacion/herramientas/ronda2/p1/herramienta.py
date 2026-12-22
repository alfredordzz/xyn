"""Carga de tarimas a camiones: qué va en cada camión, cuánto pesa y si puede salir.

Partes, en orden: unidades, camiones fijos, estado, lectura de archivos, reglas,
cambios (`actualizar`), `resumen` y `pantalla`. Todo es inmutable. Los números son
fracciones exactas; solo el `Resumen` los da como `float`.
"""

from __future__ import annotations

import csv
import math
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from enum import StrEnum
from fractions import Fraction
from typing import NewType, assert_never

# --------------------------------------------------------------------------
# Unidades y claves: tipos que no se mezclan
# --------------------------------------------------------------------------

Kg = NewType("Kg", Fraction)
KgBascula = NewType("KgBascula", Fraction)
LbBascula = NewType("LbBascula", Fraction)
KgDeclarado = NewType("KgDeclarado", Fraction)
Pesos = NewType("Pesos", Fraction)
PesosPorKg = NewType("PesosPorKg", Fraction)
Dia = NewType("Dia", int)
ClaveTarima = NewType("ClaveTarima", str)
Destino = NewType("Destino", str)

DIA_UNO = date(2026, 12, 21)
PESO_MIN, PESO_MAX = 1, 2000
COSTO_MIN, COSTO_MAX = 0, 100
MINIMO_MIN, MINIMO_MAX = 0, 50000
KG_POR_LIBRA = Fraction("0.45359237")
VIGENCIA_TARIFA = 30


class IdCamion(StrEnum):
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"


class Tabla(StrEnum):
    TARIMAS = "tarimas"
    PESADAS = "pesadas"
    PESADAS_LB = "pesadas_lb"
    TARIFAS = "tarifas"


class Tipo(StrEnum):
    SECA = "seca"
    REFRIGERADA = "refrigerada"


VIGENCIA_PESADA: dict[Tipo, int] = {Tipo.SECA: 7, Tipo.REFRIGERADA: 2}


class Origen(StrEnum):
    BASCULA = "bascula"
    VENCIDA = "vencida"
    DECLARADO = "declarado"
    FALTA = "falta"


class Motivo(StrEnum):
    VACIO = "VACIO"
    SIN_PESAR = "SIN_PESAR"
    PESADA_VENCIDA = "PESADA_VENCIDA"
    SOBREPESO = "SOBREPESO"
    SIN_TARIFA = "SIN_TARIFA"
    TARIFA_VENCIDA = "TARIFA_VENCIDA"


@dataclass(frozen=True)
class Camion:
    id: IdCamion
    destino: Destino
    capacidad: Kg
    posiciones: int


CAMIONES: tuple[Camion, ...] = (
    Camion(IdCamion.C1, Destino("Laredo"), Kg(Fraction(9000)), 12),
    Camion(IdCamion.C2, Destino("Saltillo"), Kg(Fraction(3500)), 6),
    Camion(IdCamion.C3, Destino("Laredo"), Kg(Fraction(3500)), 4),
)

# --------------------------------------------------------------------------
# Estado
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Pesada:
    kg: KgBascula
    dia: Dia


@dataclass(frozen=True)
class Tarima:
    """Una tarima que no ha salido."""

    clave: ClaveTarima
    destino: Destino
    tipo: Tipo
    declarado: KgDeclarado | None
    pesada: Pesada | None = None
    camion: IdCamion | None = None


@dataclass(frozen=True)
class Tarifa:
    destino: Destino
    costo: PesosPorKg | None
    minimo: Pesos | None
    cotizada: Dia


@dataclass(frozen=True)
class TarimaSalida:
    """Una tarima despachada, con el peso con que salió."""

    clave: ClaveTarima
    destino: Destino
    tipo: Tipo
    kg: KgBascula


@dataclass(frozen=True)
class Salida:
    """Un camión despachado: nada de esto se vuelve a calcular."""

    camion: IdCamion
    dia: Dia
    peso: Kg
    costo: Pesos
    tarimas: tuple[TarimaSalida, ...]


@dataclass(frozen=True)
class RenglonRechazado:
    tabla: Tabla
    renglon: int
    porque: str


@dataclass(frozen=True)
class Informe:
    """Lo que hay que decir de la última carga."""

    rechazados: tuple[RenglonRechazado, ...] = ()
    ignoradas: tuple[ClaveTarima, ...] = ()
    mas_viejas: tuple[str, ...] = ()
    fuera_de_lista: tuple[ClaveTarima, ...] = ()


@dataclass(frozen=True)
class Estado:
    dia: Dia = Dia(1)
    tarimas: tuple[Tarima, ...] = ()
    tarifas: tuple[Tarifa, ...] = ()
    salidas: tuple[Salida, ...] = ()
    informe: Informe = Informe()


@dataclass(frozen=True)
class Modelo:
    estado: Estado = Estado()
    historia: tuple[Estado, ...] = field(default=(), repr=False)
    aviso: str = ""


def inicio() -> Modelo:
    return Modelo()


# --------------------------------------------------------------------------
# Eventos
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class FilaTarima:
    renglon: int
    tarima: ClaveTarima
    destino: Destino
    tipo: Tipo
    declarado: KgDeclarado | None


@dataclass(frozen=True)
class FilaPesada:
    renglon: int
    tarima: ClaveTarima
    pesada: Pesada


@dataclass(frozen=True)
class FilaTarifa:
    renglon: int
    tarifa: Tarifa


@dataclass(frozen=True)
class Lectura[F]:
    """Lo que salió de un archivo. `falla` dice por qué no se leyó ninguno."""

    tabla: Tabla
    filas: tuple[F, ...]
    rechazados: tuple[RenglonRechazado, ...]
    falla: str | None = None


@dataclass(frozen=True)
class CargarTarimas:
    lectura: Lectura[FilaTarima]


@dataclass(frozen=True)
class CargarPesadas:
    lectura: Lectura[FilaPesada]


@dataclass(frozen=True)
class CargarTarifas:
    lectura: Lectura[FilaTarifa]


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


type Cambio = (
    CargarTarimas | CargarPesadas | CargarTarifas
    | Asignar | Quitar | Pesar | Despachar | AvanzarDia | Reiniciar
)
type Evento = Cambio | Deshacer

# --------------------------------------------------------------------------
# Lectura de celdas
# --------------------------------------------------------------------------


class CeldaMala(Exception):
    """La celda no se puede usar; el texto dice por qué."""


class ArchivoMalo(Exception):
    """El encabezado no sirve: no entra nada del archivo."""


_ERROR_EXCEL = re.compile(r"#(N/A|N/D|GETTING_DATA|OBTENIENDO_DATOS|#+|\S*[!?])", re.IGNORECASE)
_LARGO_MAXIMO_NUMERO = 40


def _limpiar(texto: str) -> str:
    """Quita espacios de más (también los duros) y caracteres invisibles."""
    visible = re.sub("[\u200b\u200e\u200f\u2060\ufeff]", "", unicodedata.normalize("NFC", texto))
    return " ".join(visible.split())


def _igualar(texto: str) -> str:
    """Forma para comparar: sin mayúsculas."""
    return texto.casefold()


def leer_numero(texto: str) -> Fraction:
    """Lee un número con todas las convenciones a la vez; solo sirve si coinciden."""
    if len(texto) > _LARGO_MAXIMO_NUMERO:
        raise CeldaMala(f"«{texto[:20]}...» no es un número")
    lecturas: set[Fraction] = set()
    for decimal, miles in ((".", ","), (",", ".")):
        d, m = re.escape(decimal), re.escape(miles)
        simple = rf"[0-9]+({d}[0-9]+)?"
        agrupado = rf"[1-9][0-9]{{0,2}}({m}[0-9]{{3}})+({d}[0-9]+)?"
        if re.fullmatch(simple, texto) or re.fullmatch(agrupado, texto):
            lecturas.add(Fraction(texto.replace(miles, "").replace(decimal, ".")))
    if not lecturas:
        raise CeldaMala(f"«{texto}» no es un número")
    if len(lecturas) > 1:
        raise CeldaMala(f"«{texto}» se puede leer de dos maneras")
    return lecturas.pop()


def _numero_entre(texto: str, minimo: int, maximo: int, unidad: str) -> Fraction:
    numero = leer_numero(texto)
    if not minimo <= numero <= maximo:
        raise CeldaMala(f"«{texto}» no está entre {minimo} y {maximo} {unidad}")
    return numero


def libras_a_kg(libras: LbBascula) -> KgBascula:
    return KgBascula(libras * KG_POR_LIBRA)


def _kg_de_kg(texto: str) -> KgBascula:
    return KgBascula(_numero_entre(texto, PESO_MIN, PESO_MAX, "kg"))


def _kg_de_libras(texto: str) -> KgBascula:
    """Los límites son en kg, así que se revisan después de convertir."""
    kg = libras_a_kg(LbBascula(leer_numero(texto)))
    if not PESO_MIN <= kg <= PESO_MAX:
        raise CeldaMala(f"«{texto}» libras no está entre {PESO_MIN} y {PESO_MAX} kg")
    return kg


_MESES = {
    nombre: numero
    for numero, nombres in enumerate(
        (
            "ene enero jan january", "feb febrero february", "mar marzo march",
            "abr abril apr april", "may mayo", "jun junio june", "jul julio july",
            "ago agosto aug august", "sep sept septiembre setiembre september",
            "oct octubre october", "nov noviembre november", "dic diciembre dec december",
        ),
        start=1,
    )
    for nombre in nombres.split()
}
_HORA = re.compile(
    r"(?<=[0-9])[ T]([01]?[0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9](\.[0-9]+)?)?( ?[ap]\.? ?m\.?)?$",
    re.IGNORECASE,
)
_ANO = r"([12][0-9]{3})"
_ANO_PRIMERO = re.compile(rf"{_ANO}([-/.])([0-9]{{1,2}})\2([0-9]{{1,2}})")
_ANO_AL_FINAL = re.compile(rf"([0-9]{{1,2}})([-/.])([0-9]{{1,2}})\2{_ANO}")
_DIA_MES_CON_LETRA = re.compile(rf"([0-9]{{1,2}})(?:[-/ ]| de )([a-z]+)\.?(?:[-/ ]| del? ){_ANO}")
_MES_CON_LETRA_DIA = re.compile(rf"([a-z]+)\.? ([0-9]{{1,2}}),? {_ANO}")


def leer_fecha(texto: str) -> Dia:
    """Lee una fecha con año de cuatro cifras. Si día y mes se pueden cambiar, no sirve."""
    t = _HORA.sub("", texto).casefold()
    candidatas: list[tuple[int, int, int]] = []
    if c := _ANO_PRIMERO.fullmatch(t):
        candidatas = [(int(c[1]), int(c[3]), int(c[4]))]
    elif c := _ANO_AL_FINAL.fullmatch(t):
        a, b, ano = int(c[1]), int(c[3]), int(c[4])
        candidatas = [(ano, b, a), (ano, a, b)]
    elif c := _DIA_MES_CON_LETRA.fullmatch(t):
        candidatas = [(int(c[3]), _MESES.get(c[2], 0), int(c[1]))]
    elif c := _MES_CON_LETRA_DIA.fullmatch(t):
        candidatas = [(int(c[3]), _MESES.get(c[1], 0), int(c[2]))]
    lecturas: set[date] = set()
    for ano, mes, dia in candidatas:
        try:
            lecturas.add(date(ano, mes, dia))
        except ValueError:
            continue
    if not lecturas:
        raise CeldaMala(f"«{texto}» no es una fecha clara con año de cuatro cifras")
    if len(lecturas) > 1:
        raise CeldaMala(f"«{texto}» se puede leer de dos maneras")
    return Dia((lecturas.pop() - DIA_UNO).days + 1)


def _fecha_hasta(hoy: Dia, texto: str) -> Dia:
    dia = leer_fecha(texto)
    if dia > hoy:
        raise CeldaMala(f"«{texto}» es después de hoy")
    return dia


def _clave(texto: str, columna: str) -> str:
    if not texto:
        raise CeldaMala(f"falta {columna}")
    return texto


def _destino(texto: str) -> Destino:
    """Un destino escrito con otras mayúsculas es el mismo destino."""
    clave = _clave(texto, "Destino")
    for camion in CAMIONES:
        if _igualar(camion.destino) == _igualar(clave):
            return camion.destino
    return Destino(clave)


def _tipo(texto: str) -> Tipo:
    try:
        return Tipo(_igualar(_clave(texto, "Tipo")))
    except ValueError as error:
        raise CeldaMala(f"«{texto}» no es seca ni refrigerada") from error


# --------------------------------------------------------------------------
# Lectura de archivos
# --------------------------------------------------------------------------

_KG = "kg kgs kilo kilos kilogramo kilogramos".split()
_LB = "lb lbs libra libras pound pounds".split()
_PESOS = ("pesos", "en pesos", "mxn", "en mxn")
_EN_KG = frozenset(["", *_KG, *(f"en {u}" for u in _KG)])
_EN_LB = frozenset(["", *_LB, *(f"en {u}" for u in _LB)])
_EN_PESOS = frozenset(["", *_PESOS])
_EN_PESOS_POR_KG = _EN_PESOS | {f"{m} por {u}".strip() for m in ("", *_PESOS) for u in _KG}

# Por archivo: sus columnas (la primera es la clave que no se repite) y, en las que
# llevan un número, lo único que puede seguir al nombre sin cambiar la unidad.
_COLUMNAS: dict[Tabla, dict[str, frozenset[str] | None]] = {
    Tabla.TARIMAS: {"Tarima": None, "Destino": None, "Peso": _EN_KG, "Tipo": None},
    Tabla.PESADAS: {"Tarima": None, "Peso": _EN_KG, "Fecha": None},
    Tabla.PESADAS_LB: {"Tarima": None, "Peso": _EN_LB, "Fecha": None},
    Tabla.TARIFAS: {
        "Destino": None, "Costo": _EN_PESOS_POR_KG, "Minimo": _EN_PESOS, "Cotizada": None,
    },
}
_COLUMNAS_DE_UNIDAD = frozenset(
    "unidad unidades um udm unit units uom moneda divisa currency".split()
)


def _partir(renglon: str, separador: str) -> list[str]:
    """Parte un renglón en celdas limpias. Falla si las comillas no cierran."""
    texto = renglon.rstrip("\r\n")
    if texto.count('"') % 2:
        raise CeldaMala("tiene comillas sin cerrar")
    try:
        filas = list(csv.reader([texto], delimiter=separador, strict=True, skipinitialspace=True))
    except csv.Error as error:
        raise CeldaMala("no se puede separar en celdas") from error
    return [_limpiar(celda) for celda in filas[0]] if filas else []


def _columna_y_unidad(encabezado: str) -> tuple[str, str]:
    """`Peso (kg)` da `("peso", "kg")`. Un signo desconocido se queda en la unidad.

    Los acentos no cuentan: `Mínimo` es `Minimo`.
    """
    sin_acentos = re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFD", encabezado))
    texto = re.sub(r"[()\[\]._:,\-]", " ", _igualar(sin_acentos).replace("/", " por "))
    nombre, _, unidad = " ".join(texto.split()).partition(" ")
    return nombre, unidad


def _ubicar(
    celdas: Sequence[str], columnas: Mapping[str, frozenset[str] | None]
) -> dict[str, int]:
    """Dónde está cada columna, o `ArchivoMalo`."""
    lugares: dict[str, int] = {}
    for lugar, celda in enumerate(celdas):
        nombre, unidad = _columna_y_unidad(celda)
        if nombre in _COLUMNAS_DE_UNIDAD:
            raise ArchivoMalo(f"la columna «{celda}» puede decir que los números vienen en otra unidad")
        columna = next((c for c in columnas if _igualar(c) == nombre), None)
        if columna is None:
            continue
        unidades = columnas[columna]
        if unidades is not None:
            if unidad not in unidades:
                raise ArchivoMalo(f"la columna «{celda}» no está en la unidad que se usa aquí")
        elif unidad:
            continue
        if columna in lugares:
            raise ArchivoMalo(f"la columna {columna} viene dos veces")
        lugares[columna] = lugar
    faltan = [c for c in columnas if c not in lugares]
    if faltan:
        raise ArchivoMalo("falta la columna " + ", ".join(faltan))
    return lugares


def _leer_encabezado(
    renglon: str, columnas: Mapping[str, frozenset[str] | None]
) -> tuple[str, list[str], dict[str, int]]:
    """Prueba los tres separadores y se queda con el que da más columnas."""
    texto = renglon.removeprefix("\ufeff").removeprefix("ï»¿")
    opciones: list[tuple[str, list[str]]] = []
    for posible in (",", ";", "\t"):
        try:
            opciones.append((posible, _partir(texto, posible)))
        except CeldaMala:
            continue  # `"Tarima";"Peso"` no se puede partir por comas, y sí por punto y coma
    if not opciones:
        raise ArchivoMalo("el encabezado no se puede separar en columnas")

    def reconocidas(opcion: tuple[str, list[str]]) -> int:
        nombres = {_columna_y_unidad(celda)[0] for celda in opcion[1]}
        return sum(_igualar(c) in nombres for c in columnas)

    separador, celdas = max(opciones, key=reconocidas)
    return separador, celdas, _ubicar(celdas, columnas)


def _celdas_de(renglon: str, separador: str, encabezado: Sequence[str]) -> list[str]:
    """Las celdas de un renglón, si caben exactamente bajo el encabezado."""
    celdas = _partir(renglon, separador)
    if len(celdas) < len(encabezado):
        raise CeldaMala("tiene menos celdas que el encabezado")
    # Un `1,5` sin comillas en un archivo de comas cae aquí: el 5 queda sin columna.
    if any(celdas[len(encabezado):]) or any(
        celda and not titulo for celda, titulo in zip(celdas, encabezado)
    ):
        raise CeldaMala("tiene celdas de más, sin columna")
    return celdas


def _leer[F](
    tabla: Tabla,
    renglones: Sequence[str],
    fila: Callable[[int, Mapping[str, str]], F],
) -> Lectura[F]:
    """Lee un archivo. `fila` recibe el número de renglón y sus celdas por columna."""
    columnas = _COLUMNAS[tabla]
    columna_clave = next(iter(columnas))
    try:
        if not renglones:
            raise ArchivoMalo("el archivo está vacío")
        separador, encabezado, lugares = _leer_encabezado(renglones[0], columnas)
    except ArchivoMalo as error:
        return Lectura(tabla, (), (RenglonRechazado(tabla, 1, str(error)),), str(error))

    filas: list[tuple[int, str, F]] = []
    rechazos: dict[int, str] = {}
    veces: Counter[str] = Counter()
    claves: dict[int, str] = {}
    for numero, renglon in enumerate(renglones[1:], start=2):
        if not renglon.strip(" \r\n"):
            continue
        try:
            celdas = _celdas_de(renglon, separador, encabezado)
            por_columna = {c: celdas[lugares[c]] for c in columnas}
            clave = por_columna[columna_clave]
            # La repetición cuenta aunque el otro renglón esté mal por otra cosa.
            if clave and not _ERROR_EXCEL.fullmatch(clave):
                claves[numero] = _igualar(clave)
                veces[_igualar(clave)] += 1
            for celda in celdas:
                if _ERROR_EXCEL.fullmatch(celda):
                    raise CeldaMala(f"trae el error de Excel «{celda}»")
            filas.append((numero, _igualar(clave), fila(numero, por_columna)))
        except CeldaMala as error:
            rechazos[numero] = str(error)
    for numero, igual in claves.items():
        if veces[igual] > 1:
            rechazos[numero] = f"{columna_clave} repetida en el archivo: «{igual}»"
    return Lectura(
        tabla,
        tuple(f for _, igual, f in filas if veces[igual] == 1),
        tuple(RenglonRechazado(tabla, n, rechazos[n]) for n in sorted(rechazos)),
    )


def leer_tarimas(renglones: Sequence[str]) -> CargarTarimas:
    def fila(numero: int, celdas: Mapping[str, str]) -> FilaTarima:
        peso = celdas["Peso"]
        return FilaTarima(
            numero,
            ClaveTarima(_clave(celdas["Tarima"], "Tarima")),
            _destino(celdas["Destino"]),
            _tipo(celdas["Tipo"]),
            KgDeclarado(_numero_entre(peso, PESO_MIN, PESO_MAX, "kg")) if peso else None,
        )

    return CargarTarimas(_leer(Tabla.TARIMAS, renglones, fila))


def _leer_bascula(
    tabla: Tabla, hoy: int, renglones: Sequence[str], a_kg: Callable[[str], KgBascula]
) -> CargarPesadas:
    def fila(numero: int, celdas: Mapping[str, str]) -> FilaPesada:
        clave = ClaveTarima(_clave(celdas["Tarima"], "Tarima"))
        kg = a_kg(celdas["Peso"])
        return FilaPesada(numero, clave, Pesada(kg, _fecha_hasta(Dia(hoy), celdas["Fecha"])))

    return CargarPesadas(_leer(tabla, renglones, fila))


def leer_pesadas(hoy: int, renglones: Sequence[str]) -> CargarPesadas:
    return _leer_bascula(Tabla.PESADAS, hoy, renglones, _kg_de_kg)


def leer_pesadas_lb(hoy: int, renglones: Sequence[str]) -> CargarPesadas:
    """La báscula que pesa en libras. De aquí en adelante todo va en kg."""
    return _leer_bascula(Tabla.PESADAS_LB, hoy, renglones, _kg_de_libras)


def leer_tarifas(hoy: int, renglones: Sequence[str]) -> CargarTarifas:
    def fila(numero: int, celdas: Mapping[str, str]) -> FilaTarifa:
        costo, minimo = celdas["Costo"], celdas["Minimo"]
        tarifa = Tarifa(
            _destino(celdas["Destino"]),
            PesosPorKg(_numero_entre(costo, COSTO_MIN, COSTO_MAX, "pesos por kg"))
            if costo else None,
            Pesos(_numero_entre(minimo, MINIMO_MIN, MINIMO_MAX, "pesos")) if minimo else None,
            _fecha_hasta(Dia(hoy), celdas["Cotizada"]),
        )
        return FilaTarifa(numero, tarifa)

    return CargarTarifas(_leer(Tabla.TARIFAS, renglones, fila))


# --------------------------------------------------------------------------
# Reglas
# --------------------------------------------------------------------------


def _vigente(desde: Dia, dias: int, hoy: Dia) -> bool:
    return 0 <= hoy - desde <= dias


def pesada_vigente(tarima: Tarima, hoy: Dia) -> KgBascula | None:
    """R1. El peso de báscula, solo si hoy todavía vale para el tipo de la tarima."""
    pesada = tarima.pesada
    if pesada is None or not _vigente(pesada.dia, VIGENCIA_PESADA[tarima.tipo], hoy):
        return None
    return pesada.kg


@dataclass(frozen=True)
class SinTarifa:
    pass


@dataclass(frozen=True)
class TarifaVencida:
    pass


@dataclass(frozen=True)
class CostoVigente:
    """Lo que se cobra hoy. El mínimo va junto con el costo: vencen a la vez."""

    por_kg: PesosPorKg
    minimo: Pesos | None


type EstadoTarifa = CostoVigente | SinTarifa | TarifaVencida


def tarifa_vigente(
    tarifas: Iterable[Tarifa], destino: Destino, hoy: Dia
) -> EstadoTarifa:
    """R5. El costo que vale hoy, o por qué no hay."""
    tarifa = next((t for t in tarifas if _igualar(t.destino) == _igualar(destino)), None)
    if tarifa is None or tarifa.costo is None:
        return SinTarifa()
    if not _vigente(tarifa.cotizada, VIGENCIA_TARIFA, hoy):
        return TarifaVencida()
    return CostoVigente(tarifa.costo, tarifa.minimo)


def peso_para_planear(tarima: Tarima, hoy: Dia) -> tuple[Kg | None, Origen]:
    """R2. El peso para planear y de dónde salió."""
    vigente = pesada_vigente(tarima, hoy)
    if vigente is not None:
        return Kg(vigente), Origen.BASCULA
    if tarima.pesada is not None:
        return Kg(tarima.pesada.kg), Origen.VENCIDA
    if tarima.declarado is not None:
        return Kg(tarima.declarado), Origen.DECLARADO
    return None, Origen.FALTA


def _tarimas_en(estado: Estado, camion: IdCamion) -> tuple[Tarima, ...]:
    return tuple(t for t in estado.tarimas if t.camion is camion)


def peso_camion(tarimas: Iterable[Tarima], hoy: Dia) -> Kg | None:
    """R3. La suma, o `None` si falta el peso de alguna."""
    total = Fraction(0)
    for tarima in tarimas:
        kg, _ = peso_para_planear(tarima, hoy)
        if kg is None:
            return None
        total += kg
    return Kg(total)


def _a_centavos(pesos: Fraction) -> Pesos:
    """Medio centavo sube."""
    return Pesos(Fraction(math.floor(pesos * 100 + Fraction(1, 2)), 100))


def costo_camion(tarimas: Sequence[Tarima], hoy: Dia, tarifa: EstadoTarifa) -> Pesos | None:
    """R6. Peso por costo, o el mínimo si es mayor. El mínimo no se cobra a un camión vacío."""
    peso = peso_camion(tarimas, hoy)
    match tarifa:
        case SinTarifa() | TarifaVencida():
            return None
        case CostoVigente(por_kg, minimo):
            if peso is None:
                return None
            por_peso = Fraction(peso * por_kg)
            if not tarimas or minimo is None:
                return _a_centavos(por_peso)
            return _a_centavos(max(por_peso, minimo))
        case _:
            assert_never(tarifa)


@dataclass(frozen=True)
class Listo:
    """Un camión sin motivos que lo detengan, con todo lo que se guarda al salir."""

    salida: Salida


def revisar_salida(estado: Estado, camion: Camion) -> Listo | tuple[Motivo, ...]:
    """R7. O todo lo necesario para salir, o los motivos que lo detienen."""
    tarimas = _tarimas_en(estado, camion.id)
    motivos: list[Motivo] = []
    pesadas: list[TarimaSalida] = []
    if not tarimas:
        motivos.append(Motivo.VACIO)
    if any(t.pesada is None for t in tarimas):
        motivos.append(Motivo.SIN_PESAR)
    for t in tarimas:
        kg = pesada_vigente(t, estado.dia)
        if kg is not None:
            pesadas.append(TarimaSalida(t.clave, t.destino, t.tipo, kg))
        elif t.pesada is not None and Motivo.PESADA_VENCIDA not in motivos:
            motivos.append(Motivo.PESADA_VENCIDA)
    peso = peso_camion(tarimas, estado.dia)
    if peso is not None and peso > camion.capacidad:
        motivos.append(Motivo.SOBREPESO)
    tarifa = tarifa_vigente(estado.tarifas, camion.destino, estado.dia)
    match tarifa:
        case SinTarifa():
            motivos.append(Motivo.SIN_TARIFA)
        case TarifaVencida():
            motivos.append(Motivo.TARIFA_VENCIDA)
        case CostoVigente():
            pass
        case _:
            assert_never(tarifa)
    costo = costo_camion(tarimas, estado.dia, tarifa)
    if motivos or peso is None or costo is None:
        return tuple(motivos)
    return Listo(Salida(camion.id, estado.dia, peso, costo, tuple(pesadas)))


# --------------------------------------------------------------------------
# Cambios
# --------------------------------------------------------------------------


class NoSePuede(Exception):
    """La acción no se hace; el texto es el aviso."""


def _buscar_camion(estado: Estado, clave: str) -> Camion:
    camion = next((c for c in CAMIONES if c.id == clave), None)
    if camion is None:
        raise NoSePuede(f"No hay ningún camión «{clave}».")
    if any(s.camion is camion.id for s in estado.salidas):
        raise NoSePuede(f"El camión {camion.id} ya salió.")
    return camion


def _despachadas(estado: Estado) -> frozenset[ClaveTarima]:
    return frozenset(t.clave for s in estado.salidas for t in s.tarimas)


def _buscar_tarima(estado: Estado, clave: str) -> Tarima:
    for tarima in estado.tarimas:
        if tarima.clave == clave:
            return tarima
    if clave in _despachadas(estado):
        raise NoSePuede(f"La tarima {clave} ya salió: no cambia.")
    raise NoSePuede(f"La tarima «{clave}» no está en la lista.")


def _con_tarima(estado: Estado, nueva: Tarima) -> Estado:
    return replace(
        estado, tarimas=tuple(nueva if t.clave == nueva.clave else t for t in estado.tarimas)
    )


def _pesada_que_manda(actual: Pesada | None, nueva: Pesada) -> Pesada:
    """R1. La de fecha más nueva; en el mismo día, la última que llegó."""
    return nueva if actual is None or nueva.dia >= actual.dia else actual


def _asignar(estado: Estado, evento: Asignar) -> Estado:
    tarima = _buscar_tarima(estado, evento.tarima)
    camion = _buscar_camion(estado, evento.camion)
    if _igualar(tarima.destino) != _igualar(camion.destino):
        raise NoSePuede(
            f"La tarima {tarima.clave} va a {tarima.destino} y el camión {camion.id} a {camion.destino}."
        )
    if tarima.camion is camion.id:
        raise NoSePuede(f"La tarima {tarima.clave} ya está en el camión {camion.id}.")
    if len(_tarimas_en(estado, camion.id)) >= camion.posiciones:
        raise NoSePuede(f"El camión {camion.id} ya no tiene posiciones libres.")
    return _con_tarima(estado, replace(tarima, camion=camion.id))


def _quitar(estado: Estado, evento: Quitar) -> Estado:
    tarima = _buscar_tarima(estado, evento.tarima)
    if tarima.camion is None:
        raise NoSePuede(f"La tarima {tarima.clave} no está en ningún camión.")
    return _con_tarima(estado, replace(tarima, camion=None))


def _pesar(estado: Estado, evento: Pesar) -> Estado:
    tarima = _buscar_tarima(estado, evento.tarima)
    kg: object = evento.kg
    if isinstance(kg, bool) or not isinstance(kg, int | float) or not PESO_MIN <= kg <= PESO_MAX:
        raise NoSePuede(f"El peso debe ser un número entre {PESO_MIN} y {PESO_MAX} kg.")
    # Por su texto: 0.1 es un décimo, no el binario más cercano.
    nueva = Pesada(KgBascula(Fraction(str(kg))), estado.dia)
    return _con_tarima(estado, replace(tarima, pesada=_pesada_que_manda(tarima.pesada, nueva)))


def _despachar(estado: Estado, evento: Despachar) -> Estado:
    camion = _buscar_camion(estado, evento.camion)
    match revisar_salida(estado, camion):
        case Listo(salida):
            return replace(
                estado,
                tarimas=tuple(t for t in estado.tarimas if t.camion is not camion.id),
                salidas=(*estado.salidas, salida),
            )
        case motivos:
            raise NoSePuede(f"El camión {camion.id} no puede salir: {', '.join(motivos)}.")


def _cargar_tarimas(estado: Estado, filas: Sequence[FilaTarima]) -> tuple[Estado, Informe]:
    """R10."""
    antes = {t.clave: t for t in estado.tarimas}
    salieron = _despachadas(estado)
    lista: list[Tarima] = []
    ignoradas: list[ClaveTarima] = []
    for fila in filas:
        if fila.tarima in salieron:
            ignoradas.append(fila.tarima)
            continue
        nueva = Tarima(fila.tarima, fila.destino, fila.tipo, fila.declarado)
        vieja = antes.get(fila.tarima)
        if vieja is not None:
            mismo = _igualar(vieja.destino) == _igualar(fila.destino)
            nueva = replace(nueva, pesada=vieja.pesada, camion=vieja.camion if mismo else None)
        lista.append(nueva)
    siguen = {t.clave for t in lista}
    return replace(estado, tarimas=tuple(lista)), Informe(
        ignoradas=tuple(ignoradas),
        fuera_de_lista=tuple(clave for clave in antes if clave not in siguen),
    )


def _cargar_pesadas(estado: Estado, filas: Sequence[FilaPesada]) -> tuple[Estado, Informe]:
    """R1 y R11."""
    lista = {t.clave: t for t in estado.tarimas}
    ignoradas: list[ClaveTarima] = []
    mas_viejas: list[str] = []
    for fila in filas:
        tarima = lista.get(fila.tarima)
        if tarima is None:
            ignoradas.append(fila.tarima)
            continue
        manda = _pesada_que_manda(tarima.pesada, fila.pesada)
        if manda is not fila.pesada:
            mas_viejas.append(fila.tarima)
        lista[fila.tarima] = replace(tarima, pesada=manda)
    return (
        replace(estado, tarimas=tuple(lista.values())),
        Informe(ignoradas=tuple(ignoradas), mas_viejas=tuple(mas_viejas)),
    )


def _cargar_tarifas(estado: Estado, filas: Sequence[FilaTarifa]) -> tuple[Estado, Informe]:
    """R5."""
    tarifas = {_igualar(t.destino): t for t in estado.tarifas}
    mas_viejas: list[str] = []
    for fila in filas:
        clave = _igualar(fila.tarifa.destino)
        actual = tarifas.get(clave)
        if actual is not None and fila.tarifa.cotizada < actual.cotizada:
            mas_viejas.append(fila.tarifa.destino)
        else:
            tarifas[clave] = fila.tarifa
    return replace(estado, tarifas=tuple(tarifas.values())), Informe(mas_viejas=tuple(mas_viejas))


def _cargar[F](
    modelo: Modelo,
    lectura: Lectura[F],
    dia_de: Callable[[F], tuple[int, Dia | None]],
    aplicar: Callable[[Estado, Sequence[F]], tuple[Estado, Informe]],
) -> Modelo:
    """Una carga. Si no entra ningún renglón queda lo que había, pero se dice cuáles."""
    estado, tabla = modelo.estado, lectura.tabla
    filas: list[F] = []
    rechazados = list(lectura.rechazados)
    for fila in lectura.filas:
        renglon, dia = dia_de(fila)
        # El archivo pudo leerse un día y cargarse después de deshacer ese día.
        if dia is not None and dia > estado.dia:
            rechazados.append(RenglonRechazado(tabla, renglon, "la fecha es después de hoy"))
        else:
            filas.append(fila)
    rechazados.sort(key=lambda r: r.renglon)
    if not filas:
        porque = lectura.falla or "no entró ningún renglón"
        return replace(
            modelo,
            estado=replace(estado, informe=Informe(tuple(rechazados))),
            aviso=f"No se cargó el archivo de {tabla}: {porque}. Queda lo que había.",
        )
    nuevo, informe = aplicar(estado, filas)
    return _hecho(modelo, replace(nuevo, informe=replace(informe, rechazados=tuple(rechazados))))


def _hecho(modelo: Modelo, nuevo: Estado) -> Modelo:
    return Modelo(nuevo, (*modelo.historia, modelo.estado))


def actualizar(modelo: Modelo, evento: Evento) -> Modelo:
    """El modelo siguiente. Si la acción no se puede hacer, el mismo con un aviso."""
    estado = modelo.estado
    try:
        match evento:
            case CargarTarimas(tarimas):
                return _cargar(modelo, tarimas, lambda f: (f.renglon, None), _cargar_tarimas)
            case CargarPesadas(pesadas):
                return _cargar(
                    modelo, pesadas, lambda f: (f.renglon, f.pesada.dia), _cargar_pesadas
                )
            case CargarTarifas(tarifas):
                return _cargar(
                    modelo, tarifas, lambda f: (f.renglon, f.tarifa.cotizada), _cargar_tarifas
                )
            case Asignar():
                return _hecho(modelo, _asignar(estado, evento))
            case Quitar():
                return _hecho(modelo, _quitar(estado, evento))
            case Pesar():
                return _hecho(modelo, _pesar(estado, evento))
            case Despachar():
                return _hecho(modelo, _despachar(estado, evento))
            case AvanzarDia():
                return _hecho(modelo, replace(estado, dia=Dia(estado.dia + 1)))
            case Reiniciar():
                return _hecho(modelo, Estado())
            case Deshacer():
                if not modelo.historia:
                    raise NoSePuede("No hay nada que deshacer.")
                return Modelo(modelo.historia[-1], modelo.historia[:-1])
            case _:
                assert_never(evento)
    except NoSePuede as error:
        return replace(modelo, aviso=str(error))


# --------------------------------------------------------------------------
# Resumen
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ResumenTarima:
    tarima: str
    destino: str
    camion: str
    peso: list[float]
    de: Origen
    despachada: bool
    tipo: Tipo


@dataclass(frozen=True)
class ResumenCamion:
    camion: str
    despachado: bool
    posiciones: int
    peso: list[float]
    costo: list[float]
    motivos: list[Motivo]


@dataclass(frozen=True)
class Rechazo:
    tabla: Tabla
    renglon: int


@dataclass(frozen=True)
class Resumen:
    dia: int
    tarimas: list[ResumenTarima]
    camiones: list[ResumenCamion]
    rechazos: list[Rechazo]
    ignoradas: list[str]
    aviso: str


def _lista(valor: Kg | Pesos | None) -> list[float]:
    return [] if valor is None else [float(valor)]


def _resumen_tarima(tarima: Tarima, hoy: Dia) -> ResumenTarima:
    kg, origen = peso_para_planear(tarima, hoy)
    return ResumenTarima(
        tarima.clave, tarima.destino, str(tarima.camion or ""), _lista(kg), origen, False, tarima.tipo
    )


def _resumen_camion(estado: Estado, camion: Camion) -> ResumenCamion:
    salida = next((s for s in estado.salidas if s.camion is camion.id), None)
    if salida is not None:
        return ResumenCamion(
            str(camion.id), True, len(salida.tarimas), _lista(salida.peso), _lista(salida.costo), []
        )
    tarimas = _tarimas_en(estado, camion.id)
    peso = peso_camion(tarimas, estado.dia)
    tarifa = tarifa_vigente(estado.tarifas, camion.destino, estado.dia)
    costo = costo_camion(tarimas, estado.dia, tarifa)
    revision = revisar_salida(estado, camion)
    motivos = [] if isinstance(revision, Listo) else list(revision)
    return ResumenCamion(
        str(camion.id), False, len(tarimas), _lista(peso), _lista(costo), motivos
    )


def resumen(modelo: Modelo) -> Resumen:
    estado = modelo.estado
    salieron = [
        ResumenTarima(
            t.clave, t.destino, str(s.camion), [float(t.kg)], Origen.BASCULA, True, t.tipo
        )
        for s in estado.salidas
        for t in s.tarimas
    ]
    return Resumen(
        dia=estado.dia,
        tarimas=salieron + [_resumen_tarima(t, estado.dia) for t in estado.tarimas],
        camiones=[_resumen_camion(estado, c) for c in CAMIONES],
        rechazos=[Rechazo(r.tabla, r.renglon) for r in estado.informe.rechazados],
        ignoradas=list(estado.informe.ignoradas),
        aviso=modelo.aviso,
    )


# --------------------------------------------------------------------------
# Pantalla
# --------------------------------------------------------------------------

_TEXTO_ORIGEN = {
    Origen.BASCULA: "de báscula",
    Origen.VENCIDA: "PESADA VENCIDA",
    Origen.DECLARADO: "declarado, SIN PESAR",
    Origen.FALTA: "nunca pesada ni declarada",
}


def _fecha(dia: Dia) -> str:
    try:
        return f"día {dia} ({DIA_UNO + timedelta(days=dia - 1):%d/%m/%Y})"
    except OverflowError:
        return f"día {dia}"


def _cifra(valor: float, unidad: str, decimales: int | None = None) -> str:
    if decimales is not None:
        return f"{valor:,.{decimales}f} {unidad}"
    return f"{valor:,} {unidad}".replace(".0 ", " ")


def _o_no_se_sabe(valores: list[float], unidad: str, decimales: int | None = None) -> str:
    return _cifra(valores[0], unidad, decimales) if valores else "no se sabe"


def _texto_tarifa(estado: Estado, tarifa: Tarifa) -> str:
    match tarifa_vigente(estado.tarifas, tarifa.destino, estado.dia):
        case SinTarifa():
            valor = "sin tarifa"
        case TarifaVencida():
            valor = "VENCIDA"
        case CostoVigente(por_kg, minimo):
            valor = _cifra(float(por_kg), "pesos por kg") + (
                ", sin mínimo" if minimo is None else f", mínimo {_cifra(float(minimo), 'pesos', 2)}"
            )
    sin_camion = all(c.destino != tarifa.destino for c in CAMIONES)
    nota = " (ningún camión va a este destino)" if sin_camion else ""
    return f"  {tarifa.destino}: {valor}, cotizada el {_fecha(tarifa.cotizada)}{nota}"


def pantalla(modelo: Modelo) -> list[str]:
    estado, r = modelo.estado, resumen(modelo)
    lineas = [f"Carga de tarimas, {_fecha(estado.dia)}"]
    if r.aviso:
        lineas.append(f"AVISO: {r.aviso}")
    lineas.append("Camiones")
    for camion, c in zip(CAMIONES, r.camiones):
        suyas = [t for t in r.tarimas if t.camion == c.camion]
        dudas = sum(t.de is not Origen.BASCULA for t in suyas)
        if c.despachado:
            situacion = "YA SALIÓ"
        elif c.motivos:
            situacion = "NO PUEDE SALIR: " + ", ".join(c.motivos)
        else:
            situacion = "puede salir"
        estimado = f" (estimado: {dudas} sin pesada vigente)" if dudas and c.peso else ""
        lineas.append(
            f"  {c.camion} a {camion.destino}: {c.posiciones} de {camion.posiciones} posiciones, "
            f"peso {_o_no_se_sabe(c.peso, 'kg')}{estimado} de {_cifra(float(camion.capacidad), 'kg')}, "
            f"costo {_o_no_se_sabe(c.costo, 'pesos', 2)}{estimado if c.costo else ''}. {situacion}"
        )
    lineas.append("Tarimas")
    for t in r.tarimas:
        lugar = f"salió en {t.camion}" if t.despachada else t.camion or "sin camión"
        lineas.append(
            f"  {t.tarima} ({t.tipo}) a {t.destino}: {_o_no_se_sabe(t.peso, 'kg')} ({_TEXTO_ORIGEN[t.de]}), {lugar}"
        )
    lineas.append("Tarifas")
    lineas.extend(_texto_tarifa(estado, t) for t in estado.tarifas)
    informe = estado.informe
    if informe != Informe():
        lineas.append("Última carga")
        lineas.extend(
            f"  No entró el renglón {x.renglon} de {x.tabla}: {x.porque}" for x in informe.rechazados
        )
        lineas.extend(f"  Se ignoró {x}: ya salió o no está en la lista" for x in informe.ignoradas)
        lineas.extend(f"  No cambió {x}: ya había un dato más nuevo" for x in informe.mas_viejas)
        lineas.extend(
            f"  {x} salió de la lista: no entró en el archivo nuevo" for x in informe.fuera_de_lista
        )
    return lineas
