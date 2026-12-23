"""python prueba_tablero.py: el tablero con un Yahoo simulado y cuentas hechas a mano."""
import sys
import tempfile
import types
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

AQUI = Path(__file__).parent
HOY = date.today()
COMPRA = HOY - timedelta(days=30)


class Yahoo:   # el dólar pasó de 18 a 20, y AAA de 50 a 60; BBB no contesta
    def __init__(self, t):
        self.t, self.history_metadata = t, {"currency": "MXN" if t == "MXN=X" else "USD"}

    def history(self, start, auto_adjust=True):
        if self.t == "BBB":
            raise ConnectionError("sin red")
        antes, hoy = (18.0, 20.0) if self.t == "MXN=X" else (50.0, 60.0)
        dias = pd.date_range(start, HOY)
        return pd.DataFrame({"Close": [hoy if d.date() == HOY else antes for d in dias]}, index=dias)


sys.modules["yfinance"] = types.SimpleNamespace(Ticker=Yahoo)
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "datos.xyn"
    compra = '{{"ticker": "{}", "fecha": date({}, {}, {}), "precio": 50.0, "titulos": 2.0, "comision": 1.0}}'
    f.write_text("TRANSACCIONES = [" + ", ".join(compra.format(x, COMPRA.year, COMPRA.month, COMPRA.day) for x in ("AAA", "BBB"))
                 + f']\nINPC = {{"{COMPRA:%Y-%m}": 100, "9999-12": 101}}\nraise ValueError("el tablero no debe correr esto")\n', encoding="utf-8")
    sys.argv = ["tablero.py", str(f)]
    a = AppTest.from_file(str(AQUI / "tablero.py"), default_timeout=60).run()
assert not a.exception, a.exception
# pagado: 101 dólares a 18 = 1,818. Hoy: 120 a 20 = 2,400. Por la acción: 19 a 18 = 342. Por el dólar: 120 por 2 = 240. Real: 2400/1818/1.01 - 1
assert [m.value for m in a.metric] == ["$1,818.00", "$2,400.00", "+$582.00", "+30.71%"], [m.value for m in a.metric]
assert any("342.00" in m.value and "240.00" in m.value for m in a.markdown)
assert "BBB" in a.warning[0].value and "sin red" in a.warning[0].value
print("tablero: bien")
