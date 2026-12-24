"""python prueba_tablero.py: el tablero con un Yahoo simulado y cuentas hechas a mano."""
import sys
import tempfile
import types
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import xyn
from streamlit.testing.v1 import AppTest

AQUI = Path(__file__).parent
HOY = date.today()
COMPRA = HOY - timedelta(days=30)


class Yahoo:   # el dólar pasó de 18 a 20, y AAA de 50 a 60; BBB no contesta
    def __init__(self, t):
        self.t, self.history_metadata = t, {"currency": "MXN" if t == "MXN=X" else "USD"}

        self.info = {"quoteType": "EQUITY", "currentPrice": 60.0, "targetMeanPrice": 66.0, "dividendRate": 1.5, "financialCurrency": "DKK"} if t == "AAA" else {"quoteType": "ETF"}
        self.calendar = {"Earnings Date": [HOY + timedelta(days=5)]}
        self.fast_info = {"last_price": 0.15}
        self.income_stmt = pd.DataFrame({"a": [200e9, 50e9], "b": [100e9, 40e9]}, index=["Total Revenue", "Gross Profit"])
        self.news = [{"content": {"title": "Una noticia", "canonicalUrl": {"url": "javascript:x"}, "pubDate": "2026-12-01T10:00:00Z"}}]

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
    todas = {}
    a = AppTest.from_file(str(AQUI / "tablero.py"), default_timeout=60).run()
    for s in ("Valuación", "Resultados", "Noticias"):
        b = AppTest.from_file(str(AQUI / "tablero.py"), default_timeout=60).run()
        b.segmented_control[0].set_value(s).run()
        assert not b.exception, (s, b.exception)
        todas[s] = b
assert not a.exception, a.exception
# pagado: 101 dólares a 18 = 1,818. Hoy: 120 a 20 = 2,400. Por la acción: 19 a 18 = 342. Por el dólar: 120 por 2 = 240. Real: 2400/1818/1.01 - 1
assert [m.value for m in a.metric] == ["$1,818.00", "$2,400.00", "+$582.00", "+30.71%"], [m.value for m in a.metric]
assert any("342.00" in m.value and "240.00" in m.value for m in a.markdown)
assert "BBB" in a.warning[0].value and "sin red" in a.warning[0].value
# El S&P 500 simulado sube igual que AAA, pero sin gastar en comisión: 1,818 por 1.2 por 20/18 = 2,424
assert any("24.00 menos" in m.value for m in a.markdown), [m.value for m in a.markdown]
assert any("BBB (es un fondo" in c.value for c in todas["Valuación"].caption)
assert todas["Resultados"].metric[4].label == "AAA" and todas["Resultados"].metric[4].delta == "en 5 días"
assert any(m.value == "**Una noticia**" for m in todas["Noticias"].markdown)      # la liga que no es https se descarta

m = xyn.corre((AQUI / "cuentas.xyn").read_text(encoding="utf-8"), "cuentas.xyn")
compra = {"ticker": "AAA", "fecha": COMPRA, "precio": 50.0, "titulos": 2.0, "comision": 1.0}
# Se vende uno a 60 menos 1 de comisión: 59 a 20 = 1,180. Costó la mitad de 101 a 18 = 909
r = m["calcula"]([compra], {}, [{**compra, "fecha": HOY, "precio": 60.0, "titulos": 1.0}])
assert round(r["vendido"][0]["ganancia"], 6) == 271 and round(r["costo"], 6) == 909 and round(r["valor"], 6) == 1200, r
try:
    m["calcula"]([compra], {}, [{**compra, "titulos": 3.0}])
    raise SystemExit("dejó vender de más")
except ValueError as e:
    assert "solo había 2.0" in str(e)
e = m["empresa"]("AAA")
assert (round(e["distancia"], 6), round(e["dividendo"], 6), e["crecimiento"], e["bruto_anual"], round(e["ingresos"] / 1e9, 6), e["pe"]) == (0.1, 0.025, 1.0, 0.25, 30.0, None), e

obs = [{"TIME_PERIOD": p, "OBS_VALUE": v} for p, v in [("2026/11/01", "102"), ("2026/10/02", "101"), ("2026/10/01", "100")]]
sys.modules["requests"] = types.SimpleNamespace(get=lambda *a, **k: types.SimpleNamespace(json=lambda: {"Series": [{"OBSERVATIONS": obs}]}))
assert m["inpc_del_inegi"]("x") == {"2026-10": 100.5}
print("tablero: bien")
