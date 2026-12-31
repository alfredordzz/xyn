"""python prueba_tablero.py: abre cada parte del tablero, con varios datos."""
import json
from pathlib import Path

from streamlit.testing.v1 import AppTest

import pantalla_banco as b
import pantalla_refacciones as p

AQUI = Path(__file__).parent
assert set(b.FICHAS) == set(b.banco.REGLAS) and set(p.FICHAS) == set(p.datos()["reglas"])


def abre(empresa: str, mas: str | None = None) -> AppTest:
    a = AppTest.from_file(str(AQUI / "tablero.py"), default_timeout=60).run()
    a.segmented_control(key="empresa").set_value(empresa).run()
    if mas:
        a.pills(key=f"mas-{empresa}").set_value(mas).run()
    return bien(a, empresa, mas)


def bien(a: AppTest, *que) -> AppTest:
    assert not a.exception and not a.error, (que, a.exception, a.error)
    return a


assert abre("Banco").metric[0].value == "32 de 32"
assert abre("Refaccionaria").metric[0].value == "8 de 8"

guardadas = {n: (f := AQUI / f"mis_decisiones_{n}.json", f.read_bytes() if f.exists() else None) for n in ("banco", "refacciones")}
try:
    for f, _ in guardadas.values():
        f.unlink(missing_ok=True)

    for empresa, clave, fichas in (("Banco", None, b.FICHAS), ("Refaccionaria", "codigo-pino", p.FICHAS)):
        a = abre(empresa, "El código")
        for r in fichas:
            (a.selectbox(key=clave) if clave else a.selectbox[0]).set_value(r).run()
            bien(a, r)
            assert all(c.value for c in a.code), f"{r}: no se ve la línea que lo causa"

    a = abre("Banco", "Los errores")
    for datos in (0, -1):
        a.selectbox(key="datos-banco").set_value(datos).run()
        for r in b.FICHAS:
            a.toggle(key=f"regla-{r}").set_value(False).run()
            bien(a, datos, r)
            assert bool(a.warning) == (datos == -1 and r == "saldo_se_desborda"), r   # ahí el cierre se detiene
            if (datos, r) == (0, "traspaso_sin_regreso"):
                assert a.metric[-1].value == "$0.00", a.metric
            a.toggle(key=f"regla-{r}").set_value(True).run()
    a = abre("Refaccionaria", "Los errores")
    for datos in ("0", "1", "2", "-1"):
        a.selectbox(key="datos-pino").set_value(datos).run()
        for r in p.FICHAS:
            a.segmented_control(key="regla-pino").set_value(r).run()
            bien(a, datos, r)
    for empresa, detalle, clave, cuales in (("Banco", "Una cuenta", "datos-banco", (0, -1)), ("Refaccionaria", "Un producto", "datos-pino", ("0", "1", "2", "-1"))):
        a = abre(empresa, detalle)
        for datos in cuales:
            bien(a.selectbox(key=clave).set_value(datos).run(), detalle, datos)

    # las decisiones sobreviven a cerrar el tablero
    a = abre("Refaccionaria", "Decisiones")
    a.segmented_control(key="refacciones-descuento_pegado-que").set_value("Corregir al migrar")
    a.text_area(key="refacciones-descuento_pegado-razon").set_value("Se regala dinero").run()
    assert abre("Refaccionaria", "Decisiones").text_area(key="refacciones-descuento_pegado-razon").value == "Se regala dinero"
    assert json.loads(guardadas["refacciones"][0].read_text(encoding="utf-8"))["descuento_pegado"]["eleccion"] == "Corregir al migrar"
    abre("Banco", "Decisiones")
finally:
    for f, antes in guardadas.values():
        f.unlink(missing_ok=True) if antes is None else f.write_bytes(antes)
print("tablero: bien")
