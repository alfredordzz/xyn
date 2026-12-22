"""La herramienta con la interfaz de la comparación de la edición 9.63, para correrle los mismos casos ocultos."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta

import reglas as R
from datosfirmes import cantidad
from reglas import Asignar, AvanzarDia, Deshacer, Despachar, Quitar, Reiniciar, actualizar, inicio

__all__ = ["Asignar", "AvanzarDia", "Deshacer", "Despachar", "Quitar", "Reiniciar", "actualizar", "inicio", "Pesar", "leer_tarimas", "leer_pesadas", "leer_pesadas_lb", "leer_tarifas", "resumen"]


def _dia(n: int) -> date:
    return R.PRIMER_DIA + timedelta(days=n - 1)


def leer_tarimas(ls: Sequence[str]) -> R.Cargar:
    return R.Cargar(R.TARIMAS.leer(ls))


def leer_pesadas(hoy: int, ls: Sequence[str]) -> R.Cargar:
    return R.Cargar(R.PESADAS.leer(ls, hoy=_dia(hoy)))


def leer_pesadas_lb(hoy: int, ls: Sequence[str]) -> R.Cargar:
    return R.Cargar(R.PESADAS_LB.leer(ls, hoy=_dia(hoy)))


def leer_tarifas(hoy: int, ls: Sequence[str]) -> R.Cargar:
    return R.Cargar(R.TARIFAS.leer(ls, hoy=_dia(hoy)))


def Pesar(tarima: str, kg: float) -> R.Pesar:
    return R.Pesar(tarima, cantidad(kg, R.Kg))


@dataclass(frozen=True)
class Resumen:
    dia: int
    tarimas: list[dict[str, object]]
    camiones: list[dict[str, object]]
    rechazos: list[dict[str, object]]
    ignoradas: list[str]
    aviso: str


def resumen(e: R.Estado) -> Resumen:
    ts: list[dict[str, object]] = []
    for k, t in e.tarimas.items():
        salio = R.ya_salio(e, t)
        peso, de = (e.salidas[t.camion or ""].pesos[k], "bascula") if salio else R.peso_para_planear(t, e.hoy)
        ts.append({"tarima": t.clave, "destino": t.destino, "tipo": t.tipo, "camion": t.camion or "", "peso": [] if peso is None else [float(peso.valor)], "de": de, "despachada": salio})
    cs: list[dict[str, object]] = []
    for c in R.CAMIONES:
        p, q = R.peso_de(e, c), R.costo_de(e, c)
        cs.append({"camion": c, "despachado": c in e.salidas, "posiciones": len(R.van_en(e, c)), "peso": [] if p is None else [float(p.valor)], "costo": [] if q is None else [float(q.valor)], "motivos": R.motivos(e, c)})
    x = e.lectura
    return Resumen((e.hoy - R.PRIMER_DIA).days + 1, ts, cs, [{"tabla": x.tabla, "renglon": r.renglon} for r in x.rechazos] if x else [], list(e.ignoradas), e.aviso)
