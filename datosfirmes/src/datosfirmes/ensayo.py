"""Para tus pruebas: recorrer la herramienta al azar, y archivos sucios como los de verdad."""
from __future__ import annotations

import random
from collections.abc import Callable, Mapping, Sequence
from typing import TypeVar

M = TypeVar("M")
E = TypeVar("E")


class ReglaRota(AssertionError):
    """Una serie corta de acciones que rompe una regla."""


def recorrer(inicio: Callable[[], M], actualizar: Callable[[M, E], M], proponer: Callable[[random.Random, M], E], revisar: Callable[[M, E, M], object], *,
             corridas: int = 200, pasos: int = 40, semilla: int = 0, exige: Mapping[str, tuple[Callable[[M, E, M], bool], int]] | None = None) -> dict[str, int]:
    """Usa la herramienta al azar y revisa cada paso.

    `proponer` escoge la siguiente acción viendo el modelo: así llega lejos en lugar de chocar con avisos.
    `revisar(antes, accion, despues)` es la regla; falla con `assert`, o si da falso.
    `exige` cuenta lo que de verdad pasó, y falla si pasó poco: `{"salidas": (lambda a, e, d: salio(a, d), 50)}`. Un
    recorrido que nunca despacha un camión no prueba nada sobre despachar.

    Si algo falla, quita acciones mientras siga fallando y enseña la serie más corta."""
    cuenta = {k: 0 for k in exige or {}}
    for c in range(corridas):
        r = random.Random(semilla * 1_000_003 + c)
        m, hechas = inicio(), []
        for _ in range(pasos):
            e = proponer(r, m)
            hechas.append(e)
            try:
                d = actualizar(m, e)
                _exige_cierto(revisar(m, e, d))
            except Exception as x:
                corta, falla = _encoger(inicio, actualizar, revisar, hechas, x)
                raise ReglaRota("con estas acciones:\n" + "\n".join(f"  {i}. {e}" for i, e in enumerate(corta, 1)) + f"\n{type(falla).__name__}: {falla}") from falla
            for k, (paso, _n) in (exige or {}).items():
                cuenta[k] += bool(paso(m, e, d))
            m = d
    for k, (_, n) in (exige or {}).items():
        if cuenta[k] < n:
            raise AssertionError(f"«{k}» pasó {cuenta[k]} veces y se pedían {n}: el recorrido casi no prueba eso; cambia proponer")
    return cuenta


def _exige_cierto(x: object) -> None:
    if x is False:
        raise AssertionError("la regla no se cumple")


def _encoger(inicio: Callable[[], M], actualizar: Callable[[M, E], M], revisar: Callable[[M, E, M], object], es: list[E], falla: Exception) -> tuple[list[E], Exception]:
    def prueba(xs: Sequence[E]) -> tuple[int, Exception] | None:
        m = inicio()
        for i, e in enumerate(xs):
            try:
                d = actualizar(m, e)
                _exige_cierto(revisar(m, e, d))
            except Exception as x:
                return i + 1, x
            m = d
        return None
    i = len(es) - 2
    while i >= 0:
        otra = es[:i] + es[i + 1:]
        r = prueba(otra)
        if r is not None and type(r[1]) is type(falla):
            es, falla = otra[: r[0]], r[1]
            i = min(i, len(es) - 1)
        i -= 1
    return es, falla


NUMEROS_SUCIOS = ("1,250", "1.250", "12,5", "1.234,5", "", " ", "-", "#N/A", "#¡VALOR!", "########", "NaN", "inf", "1e3", "1E+05", "$5", "5 kg", "٣", "+4", "--1", "1 234", "-3", "0", "5O0", "7/8", "12345678901234567")
FECHAS_SUCIAS = ("10/12/2026", "3.4.2026", "30/02/2026", "2099-12-31", "21/12/26", "46377", "2026-12-21T03:00:00Z", "hoy", "", "#N/A", "2026-13-01", "12/2026", "31-nov-2026")
TEXTOS_SUCIOS = ("", " ", "#REF!", "4.41E+12", "Total", "Gran total", "CAÃ±A", "x\u200by", "\ufffd", "#N/A")


def ensuciar(r: random.Random, renglones: Sequence[str], sep: str = ";", cuantos: int = 3) -> list[str]:
    """Una copia de un archivo bueno con celdas sucias, renglones repetidos, cortados o con una celda de más."""
    out = list(renglones)
    for _ in range(cuantos):
        i = r.randrange(1, len(out))
        cs = out[i].split(sep)
        que = r.randrange(6)
        if que <= 2:
            cs[r.randrange(len(cs))] = r.choice(NUMEROS_SUCIOS + FECHAS_SUCIAS + TEXTOS_SUCIOS)
        elif que == 3 and len(cs) > 1:
            cs = cs[: r.randrange(1, len(cs))]
        elif que == 4:
            cs.insert(r.randrange(len(cs)), r.choice(("5", "x")))
        else:
            out.insert(r.randrange(1, len(out) + 1), out[i])
            continue
        out[i] = sep.join(cs)
    return out
