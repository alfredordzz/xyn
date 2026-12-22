"""Cantidades con unidad: los kilos no se suman con pesos, ni al revisar con mypy ni al correr.

    class Kg(Unidad):
        nombre = "kg"

    cantidad(812.5, Kg) + cantidad(3, Kg)      # Cantidad[Kg]
    cantidad(812.5, Kg) + cantidad(3, Pesos)   # mypy lo marca, y al correr da UnidadDistinta

Por dentro son fracciones exactas: 3500 kg justos son 3500, y 10 * 1.1 es 11.
"""
from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import Any, ClassVar, Generic, Never, TypeVar, overload

Numero = int | float | str | Decimal | Fraction


class UnidadDistinta(TypeError):
    """Se mezclaron dos unidades."""


class NoEsEntera(ValueError):
    """Llegó una fracción a algo que se cuenta de uno en uno."""


class Unidad:
    """Una unidad es una clase: `nombre` es cómo se escribe, `nombres` otras maneras de verla en un encabezado."""

    nombre: ClassVar[str] = ""
    nombres: ClassVar[tuple[str, ...]] = ()
    entera: ClassVar[bool] = False

    def __init_subclass__(cls) -> None:
        if isinstance(cls.nombres, str):
            raise TypeError(f"{cls.__name__}.nombres es una lista: escribe ({cls.nombres!r},), con la coma")


class SinUnidad(Unidad):
    """Para un número que no se mide en nada, como una prioridad."""


U = TypeVar("U", bound=Unidad)
A = TypeVar("A", bound=Unidad)
B = TypeVar("B", bound=Unidad)


def exacto(x: Numero) -> Fraction:
    """El número tal como se escribe: 1.1 es 11/10, no su aproximación binaria."""
    if isinstance(x, bool):
        raise TypeError("un sí o no no es un número")
    if isinstance(x, float):
        if not math.isfinite(x):
            raise ValueError(f"{x} no es una cantidad")
        return Fraction(repr(x))
    if isinstance(x, Decimal) and not x.is_finite():
        raise ValueError(f"{x} no es una cantidad")
    return Fraction(x)


def escribe(x: Fraction) -> str:
    """El número completo, sin recortarlo a unas cuantas cifras ni a 1e+06. Con seis decimales, o tres cifras si es más chico."""
    d = 6
    while x != 0 and abs(x) * 10**d < 100 and d < 30 and (x * 10**d).denominator != 1:
        d += 1
    v = medio_arriba(x, d)
    t = f"{Decimal(v.numerator) / Decimal(v.denominator):f}"
    return t.rstrip("0").rstrip(".") if "." in t else t


def medio_arriba(x: Numero, decimales: int = 0) -> Fraction:
    """Redondea la mitad hacia arriba, como en la escuela: 2.5 da 3 y 1.045 a centavos da 1.05."""
    f = 10**decimales
    return Fraction(math.floor(exacto(x) * f + Fraction(1, 2)), f)


def _con_comas(x: Fraction) -> str:
    entero, punto, resto = escribe(x).partition(".")
    return f"{'-' if entero.startswith('-') else ''}{int(entero.lstrip('-')):,}{punto}{resto}"


@dataclass(frozen=True, slots=True, eq=False)
class Cantidad(Generic[U]):
    valor: Fraction
    unidad: type[U]

    def __post_init__(self) -> None:
        if not isinstance(self.valor, Fraction):
            raise TypeError("usa cantidad(numero, Unidad)")
        if self.unidad.entera and self.valor.denominator != 1:
            raise NoEsEntera(f"{escribe(self.valor)} {self.unidad.nombre}: se cuenta de uno en uno; di hacia dónde se redondea, con techo o piso")

    def _misma(self, otra: Cantidad[Any]) -> None:
        if not isinstance(otra, Cantidad):
            raise UnidadDistinta(f"{self} con {otra!r}, que no dice en qué se mide")
        if otra.unidad is not self.unidad:
            if otra.unidad.__qualname__ == self.unidad.__qualname__:
                raise UnidadDistinta(f"{self} con {otra}: la unidad {self.unidad.__name__} se definió dos veces. Ponla en un archivo aparte e impórtala; Streamlit vuelve a correr el de la pantalla")
            raise UnidadDistinta(f"{self} con {otra}")

    def __eq__(self, otra: object) -> bool:
        """Comparar con un número o con otra unidad es un error, no «son distintas»: `faltan == 0` nunca se cumpliría."""
        if otra is None:
            return False
        self._misma(otra)  # type: ignore[arg-type]
        return isinstance(otra, Cantidad) and self.valor == otra.valor

    def __hash__(self) -> int:
        return hash((self.valor, self.unidad))

    def __add__(self, otra: Cantidad[U]) -> Cantidad[U]:
        self._misma(otra)
        return Cantidad(self.valor + otra.valor, self.unidad)

    def __sub__(self, otra: Cantidad[U]) -> Cantidad[U]:
        self._misma(otra)
        return Cantidad(self.valor - otra.valor, self.unidad)

    def __neg__(self) -> Cantidad[U]:
        return Cantidad(-self.valor, self.unidad)

    def __mul__(self, veces: int | Fraction | Decimal) -> Cantidad[U]:
        if isinstance(veces, (Cantidad, Tasa)):
            raise UnidadDistinta(f"{self} por {veces}: usa una Tasa a la izquierda")
        return Cantidad(self.valor * exacto(veces), self.unidad)

    def __rmul__(self, veces: int | Fraction | Decimal) -> Cantidad[U]:
        return self * veces

    def __radd__(self, otra: Never) -> Cantidad[U]:
        raise UnidadDistinta(f"{otra!r} más {self}: para sumar una lista usa total(lista, {self.unidad.__name__})")

    @overload
    def __truediv__(self, entre: Cantidad[U]) -> Fraction: ...
    @overload
    def __truediv__(self, entre: int | Fraction | Decimal) -> Cantidad[U]: ...
    def __truediv__(self, entre: Cantidad[U] | int | Fraction | Decimal) -> Fraction | Cantidad[U]:
        if isinstance(entre, Cantidad):
            self._misma(entre)
            return self.valor / entre.valor
        return Cantidad(self.valor / exacto(entre), self.unidad)

    def __lt__(self, otra: Cantidad[U]) -> bool:
        self._misma(otra)
        return self.valor < otra.valor

    def __le__(self, otra: Cantidad[U]) -> bool:
        self._misma(otra)
        return self.valor <= otra.valor

    def __gt__(self, otra: Cantidad[U]) -> bool:
        self._misma(otra)
        return self.valor > otra.valor

    def __ge__(self, otra: Cantidad[U]) -> bool:
        self._misma(otra)
        return self.valor >= otra.valor

    def redondear(self, decimales: int) -> Cantidad[U]:
        return Cantidad(medio_arriba(self.valor, decimales), self.unidad)

    def __str__(self) -> str:
        return f"{_con_comas(self.valor)} {self.unidad.nombre}".rstrip()


def cantidad(x: Numero, unidad: type[U]) -> Cantidad[U]:
    return Cantidad(exacto(x), unidad)


@dataclass(frozen=True, slots=True)
class Tasa(Generic[A, B]):
    """Cuánto de A por cada B: pesos por kilo, piezas por motor. `tasa * cantidad_de_B` da A."""

    valor: Fraction
    de: type[A]
    por: type[B]

    def __post_init__(self) -> None:
        if not isinstance(self.valor, Fraction):
            raise TypeError("usa tasa(numero, De, Por)")

    def _cuenta(self, c: Cantidad[B]) -> Fraction:
        if not isinstance(c, Cantidad) or c.unidad is not self.por:
            raise UnidadDistinta(f"{self} por {c}")
        return self.valor * c.valor

    @overload
    def __mul__(self, c: Cantidad[B]) -> Cantidad[A]: ...
    @overload
    def __mul__(self, c: int | Fraction | Decimal) -> Tasa[A, B]: ...
    def __mul__(self, c: Cantidad[B] | int | Fraction | Decimal) -> Cantidad[A] | Tasa[A, B]:
        """Por una cantidad da cuánto de A; por un número, la tasa aumentada: `por_motor * Fraction(102, 100)` suma 2% de merma."""
        if isinstance(c, (int, Fraction, Decimal)):
            return Tasa(self.valor * exacto(c), self.de, self.por)
        return Cantidad(self._cuenta(c), self.de)

    def techo(self, c: Cantidad[B]) -> Cantidad[A]:
        """Redondeado hacia arriba: lo que tiene que alcanzar."""
        return Cantidad(Fraction(math.ceil(self._cuenta(c))), self.de)

    def piso(self, c: Cantidad[B]) -> Cantidad[A]:
        """Redondeado hacia abajo: lo que cabe o se completa."""
        return Cantidad(Fraction(math.floor(self._cuenta(c))), self.de)

    def __str__(self) -> str:
        return f"{_con_comas(self.valor)} {self.de.nombre}/{self.por.nombre}"


def tasa(x: Numero, de: type[A], por: type[B]) -> Tasa[A, B]:
    return Tasa(exacto(x), de, por)


def total(xs: Iterable[Cantidad[U]], unidad: type[U]) -> Cantidad[U]:
    """La suma. Pide la unidad porque una lista vacía también suma 0 de algo."""
    t = cantidad(0, unidad)
    for x in xs:
        t = t + x
    return t


def total_o_falta(xs: Iterable[Cantidad[U] | None], unidad: type[U]) -> Cantidad[U] | None:
    """La suma, o None si de alguna no se sabe: lo que falta no se cuenta como cero."""
    t = cantidad(0, unidad)
    for x in xs:
        if x is None:
            return None
        t = t + x
    return t


@dataclass(frozen=True, slots=True)
class Conversion(Generic[B, A]):
    """De una unidad a otra: Conversion(Lb, Kg, "0.45359237")(cantidad(1000, Lb)) son 453.59237 kg."""

    de: type[B]
    a: type[A]
    factor: Numero

    def __call__(self, c: Cantidad[B]) -> Cantidad[A]:
        if c.unidad is not self.de:
            raise UnidadDistinta(f"{c} no está en {self.de.nombre}")
        return Cantidad(c.valor * exacto(self.factor), self.a)
