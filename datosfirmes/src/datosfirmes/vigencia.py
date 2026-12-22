"""Un valor que vence no se lee sin decir qué día es hoy.

    pesada = Vence(cantidad(812.5, Kg), desde=date(2026, 12, 21), dias=7)
    match pesada.al(hoy):
        case Vigente(kg): ...
        case Vencido(era, hace): ...

No hay `pesada.valor`. Si de veras quieres el valor viejo, `aunque_vencido()` lo dice a la vista.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Generic, TypeVar

T = TypeVar("T")


class DelFuturo(ValueError):
    """Un dato con fecha de después de hoy."""


@dataclass(frozen=True, slots=True)
class Vigente(Generic[T]):
    valor: T
    quedan: int
    """Días que le quedan: 0 si hoy es el último que sirve."""


@dataclass(frozen=True, slots=True)
class Vencido(Generic[T]):
    era: T
    """Lo que decía. No se llama `valor`: así `dato.al(hoy).valor` no lee un dato vencido sin querer."""
    hace: int
    """Días desde que dejó de servir."""


def _dia(d: date) -> date:
    """Se cuentan días, no horas. Una hora con zona no dice qué día es aquí."""
    if isinstance(d, datetime) and d.tzinfo is not None:
        raise TypeError(f"{d} trae zona horaria: pásala a la hora de la planta y usa su día, con .astimezone(...).date()")
    return d.date() if isinstance(d, datetime) else d


class Vence(Generic[T]):
    """`dias` es cuántos días después de `desde` todavía sirve: con 7, uno del día 1 sirve el 8 y ya no el 9."""

    __slots__ = ("__valor", "desde", "dias")
    desde: date
    dias: int

    def __init__(self, valor: T, desde: date, dias: int) -> None:
        if dias < 0:
            raise ValueError("una vigencia no es negativa")
        object.__setattr__(self, "_Vence__valor", valor)
        object.__setattr__(self, "desde", _dia(desde))
        object.__setattr__(self, "dias", dias)

    def __setattr__(self, nombre: str, valor: object) -> None:
        raise AttributeError("un dato que vence no se cambia: haz otro con su fecha")

    def __reduce__(self) -> tuple[type[Vence[T]], tuple[T, date, int]]:
        return type(self), (self._dentro(), self.desde, self.dias)

    def _dentro(self) -> T:
        v: T = object.__getattribute__(self, "_Vence__valor")
        return v

    def al(self, hoy: date) -> Vigente[T] | Vencido[T]:
        hoy = _dia(hoy)
        edad = (hoy - self.desde).days
        if edad < 0:
            raise DelFuturo(f"es del {self.desde} y hoy es {hoy}")
        return Vigente(self._dentro(), self.dias - edad) if edad <= self.dias else Vencido(self._dentro(), edad - self.dias)

    def vigente(self, hoy: date) -> T | None:
        """El valor si todavía sirve; None si venció."""
        r = self.al(hoy)
        return r.valor if isinstance(r, Vigente) else None

    def aunque_vencido(self) -> T:
        return self._dentro()

    def con_vigencia(self, dias: int) -> Vence[T]:
        """El mismo dato con otra vigencia: lo refrigerado vence antes que lo seco."""
        return Vence(self._dentro(), self.desde, dias)

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Vence) and (self._dentro(), self.desde, self.dias) == (otro._dentro(), otro.desde, otro.dias)

    def __hash__(self) -> int:
        return hash((self._dentro(), self.desde, self.dias))

    def __repr__(self) -> str:
        return f"Vence({self._dentro()}, del {self.desde}, vale {self.dias} días)"


def el_mas_nuevo(tengo: Vence[T] | None, llega: Vence[T]) -> Vence[T]:
    """Cuál manda: el de fecha más nueva; si son del mismo día, el que llega. Un archivo viejo no pisa a uno nuevo."""
    return llega if tengo is None or llega.desde >= tengo.desde else tengo
