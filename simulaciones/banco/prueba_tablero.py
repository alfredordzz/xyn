"""python prueba_tablero.py: abre cada sección del tablero, con un banco al azar y con los casos de frontera."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

import tablero

a = AppTest.from_file(str(Path(__file__).parent / "tablero.py"), default_timeout=60).run()
assert not a.exception and a.success and a.metric[0].value == "32 de 32", (a.exception, a.metric)
for datos in (0, -1):
    for s in tablero.SECCIONES:
        a.selectbox[0].set_value(datos)
        a.segmented_control[0].set_value(s).run()
        assert not a.exception and not a.error, (datos, s, a.exception, a.error)
        if s == "El código":
            for r in tablero.FICHAS:
                a.selectbox[1].set_value(r).run()
                assert not a.exception, (r, a.exception)
        if s == "¿Y si lo arreglo?":
            for r in tablero.FICHAS:
                a.toggle(key=f"regla-{r}").set_value(False).run()
                assert not a.exception and not a.info, (r, a.exception)
                assert bool(a.warning) == (datos == -1 and r == "saldo_se_desborda"), r   # ahí el cierre se detiene
                if (datos, r) == (0, "traspaso_sin_regreso"):
                    assert a.metric[2].value == "$0.00", a.metric[2]
                a.toggle(key=f"regla-{r}").set_value(True).run()
assert set(tablero.FICHAS) == set(tablero.banco.REGLAS)
print("tablero: bien")
