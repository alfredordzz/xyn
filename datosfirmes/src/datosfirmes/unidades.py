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
from typing import Any, ClassVar, Generic, TypeVar, overload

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


def medio_arriba(x: Fraction, decimales: int = 0) -> Fraction:
    """Redondea la mitad hacia arriba, como en la escuela: 2.5 da 3 y 1.045 a centavos da 1.05."""
    f = 10**decimales
    return Fraction(math.floor(x * f + Fraction(1, 2)), f)


@dataclass(frozen=True, slots=True)
class Cantidad(Generic[U]):
    valor: Fraction
    unidad: type[U]

    def __post_init__(self) -> None:
        if not isinstance(self.valor, Fraction):
            raise TypeError("usa cantidad(numero, Unidad)")
        if self.unidad.entera and self.valor.denominator != 1:
            raise NoEsEntera(f"{float(self.valor):g} {self.unidad.nombre}: se cuenta de uno en uno; di hacia dónde se redondea, con techo o piso")

    def _misma(self, otra: Cantidad[Any]) -> None:
        if not isinstance(otra, Cantidad):
            raise UnidadDistinta(f"{self} con {otra!r}, que no dice en qué se mide")
        if otra.unidad is not self.unidad:
            raise UnidadDistinta(f"{self} con {otra}")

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
        v = medio_arriba(self.valor, 6)
        return f"{Decimal(v.numerator) / Decimal(v.denominator):,f} {self.unidad.nombre}"


def cantidad(x: Numero, unidad: type[U]) -> Cantidad[U]:
    return Cantidad(exacto(x), unidad)


@dataclass(frozen=True, slots=True)
class Tasa(Generic[A, B]):
    """Cuánto de A por cada B: pesos por kilo, piezas por motor. `tasa * cantidad_de_B` da A."""

    valor: Fraction
    de: type[A]
    por: type[B]

    def _cuenta(self, c: Cantidad[B]) -> Fraction:
        if not isinstance(c, Cantidad) or c.unidad is not self.por:
            raise UnidadDistinta(f"{self} por {c}")
        return self.valor * c.valor

    def __mul__(self, c: Cantidad[B]) -> Cantidad[A]:
        return Cantidad(self._cuenta(c), self.de)

    def techo(self, c: Cantidad[B]) -> Cantidad[A]:
        """Redondeado hacia arriba: lo que tiene que alcanzar."""
        return Cantidad(Fraction(math.ceil(self._cuenta(c))), self.de)

    def piso(self, c: Cantidad[B]) -> Cantidad[A]:
        """Redondeado hacia abajo: lo que cabe o se completa."""
        return Cantidad(Fraction(math.floor(self._cuenta(c))), self.de)

    def __str__(self) -> str:
        return f"{float(self.valor):g} {self.de.nombre}/{self.por.nombre}"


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
