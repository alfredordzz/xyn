"""La pantalla, usada como una persona: cargar, asignar y despachar."""
from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

import reglas as R

AQUI = Path(__file__).parent


def abre(*acciones: R.Accion) -> AppTest:
    e = R.inicio()
    for a in acciones:
        e = R.actualizar(e, a)
    at = AppTest.from_file(str(AQUI / "app.py"), default_timeout=20)
    at.session_state["estado"] = e
    at.run()
    assert not at.exception
    return at


def textos(at: AppTest) -> str:
    return "\n".join(str(x.value) for g in (at.markdown, at.error, at.warning, at.info, at.success, at.caption) for x in g)


def archivos() -> list[R.Accion]:
    hoy = R.PRIMER_DIA
    return [R.Cargar(R.TARIMAS.leer((AQUI / "archivos/tarimas_sucias.csv").read_bytes())), R.Cargar(R.TARIFAS.leer((AQUI / "archivos/tarifas.csv").read_bytes(), hoy=hoy)),
            R.Cargar(R.PESADAS.leer((AQUI / "archivos/pesadas.csv").read_bytes(), hoy=hoy))]


def test_empieza_vacia() -> None:
    assert "Todavía no hay tarimas" in textos(abre())


def test_dice_que_no_entro_y_por_que() -> None:
    at = abre(archivos()[0])
    assert "no entraron 3, renglones 5, 6, 7" in textos(at) and len(at.dataframe[0].value) == 3


def test_asignar_y_despachar_con_clics() -> None:
    at = abre(*archivos())
    sale = next(b for b in at.button if b.key == "sale C1")
    assert sale.disabled
    next(b for b in at.button if b.label == "Asignar").click().run()
    assert not at.exception and "820 kg de 9,000 kg" in textos(at) and "2,500 pesos" in textos(at)      # manda el mínimo: 820 * 1.5 = 1230
    next(b for b in at.button if b.key == "sale C1").click().run()
    assert "C1 · Laredo** · ya salió" in textos(at)
