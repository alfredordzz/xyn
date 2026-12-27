"""python prueba_tablero.py: abre cada sección de cada simulación, con varios datos."""
import json
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

import pantalla_banco as b
import pantalla_refacciones as p
import piezas

AQUI = Path(__file__).parent
assert set(b.FICHAS) == set(b.banco.REGLAS) and set(p.FICHAS) == set(p.datos()["reglas"])


def abre(modulo: str) -> AppTest:
    a = AppTest.from_string(f"import sys; sys.path.insert(0, {str(AQUI)!r})\nimport {modulo} as m\nm.pantalla()", default_timeout=60).run()
    assert not a.exception and a.success, (modulo, a.exception)
    return a


def bien(a: AppTest, *que) -> None:
    assert not a.exception and not a.error, (que, a.exception, a.error)


inicio = AppTest.from_file(str(AQUI / "tablero.py"), default_timeout=60).run()
bien(inicio, "inicio")
assert [m.value for m in inicio.metric][:2] == ["32 de 32", "8"], inicio.metric

guardadas = {n: (f := AQUI / f"mis_decisiones_{n}.json", f.read_bytes() if f.exists() else None) for n in ("banco", "refacciones")}
try:
    for f, _ in guardadas.values():
        f.unlink(missing_ok=True)
    a = abre("pantalla_banco")
    for datos in (0, -1):
        for s in ("Resultado", "¿Y si lo arreglo?", "Una cuenta", "El código", "Decisiones"):
            a.selectbox(key="datos-banco").set_value(datos)
            a.segmented_control(key="seccion-banco").set_value(s).run()
            bien(a, datos, s)
            if s == "El código":
                for r in b.FICHAS:
                    a.selectbox[1].set_value(r).run()
                    bien(a, r)
                    assert a.code[0].value and a.code[2].value, f"{r}: no se ve la línea que lo causa"
            if s == "¿Y si lo arreglo?":
                for r in b.FICHAS:
                    a.toggle(key=f"regla-{r}").set_value(False).run()
                    bien(a, r)
                    assert bool(a.warning) == (datos == -1 and r == "saldo_se_desborda"), r   # ahí el cierre se detiene
                    if (datos, r) == (0, "traspaso_sin_regreso"):
                        assert a.metric[2].value == "$0.00", a.metric[2]
                    a.toggle(key=f"regla-{r}").set_value(True).run()

    a = abre("pantalla_refacciones")
    for datos in ("0", "1", "2", "-1"):
        for s in ("Resultado", "Qué cuesta cada regla", "Un producto", "El código", "Decisiones"):
            a.selectbox(key="datos-pino").set_value(datos)
            a.segmented_control(key="seccion-pino").set_value(s).run()
            bien(a, datos, s)
            for r in p.FICHAS:
                if s == "Qué cuesta cada regla":
                    a.segmented_control(key="regla-pino").set_value(r).run()
                elif s == "El código":
                    a.selectbox(key="codigo-pino").set_value(r).run()
                    assert a.code[0].value and a.code[2].value, f"{r}: no se ve la línea que lo causa"
                bien(a, datos, s, r)

    # las decisiones sobreviven a cambiar de sección y a cerrar el tablero
    a.segmented_control(key="refacciones-descuento_pegado-que").set_value("Corregir al migrar")
    a.text_area(key="refacciones-descuento_pegado-razon").set_value("Se regala dinero").run()
    a.segmented_control(key="seccion-pino").set_value("Resultado").run()
    a = abre("pantalla_refacciones")
    a.segmented_control(key="seccion-pino").set_value("Decisiones").run()
    assert a.text_area(key="refacciones-descuento_pegado-razon").value == "Se regala dinero"
    assert json.loads(guardadas["refacciones"][0].read_text(encoding="utf-8"))["descuento_pegado"]["eleccion"] == "Corregir al migrar"
finally:
    for f, antes in guardadas.values():
        f.unlink(missing_ok=True) if antes is None else f.write_bytes(antes)
print("tablero: bien")
