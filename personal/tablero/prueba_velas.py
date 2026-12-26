"""python prueba_velas.py: las velas con un Yahoo simulado."""
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

PEDIDOS = []


class Yahoo:
    def __init__(self, t):
        self.t = t
        self.history_metadata = {"longName": "Empresa Inventada", "fullExchangeName": "NasdaqGS", "currency": "USD", "regularMarketPrice": 104.0, "previousClose": 100.0, "chartPreviousClose": 80.0}

    def history(self, period, interval, prepost, auto_adjust):
        PEDIDOS.append((period, interval))
        if self.t == "NOHAY":
            return pd.DataFrame()
        if interval == "1m":
            i = pd.date_range("2026-12-24 09:30", periods=210, freq="1min", tz="America/New_York")
            if prepost:
                i = i.append(pd.DatetimeIndex([pd.Timestamp("2026-12-24 16:59", tz="America/New_York")]))
        else:
            i = pd.date_range("2026-06-01", periods=120, freq="B", tz="America/New_York")
        azar = np.random.default_rng(1)
        cierre = 100 + azar.normal(0, .25, len(i)).cumsum()
        abre = np.r_[101, cierre[:-1]] + azar.normal(0, .08, len(i))
        if prepost:
            cierre[-1] = 105.04
        return pd.DataFrame({"Open": abre, "High": np.maximum(abre, cierre) + .1, "Low": np.minimum(abre, cierre) - .1, "Close": cierre, "Volume": azar.integers(1e4, 1e6, len(i))}, index=i)


sys.modules["yfinance"] = types.SimpleNamespace(Ticker=Yahoo)
if __name__ == "__main__":
    import velas as v
    # Sube contra la vela anterior pero cierra abajo de su apertura: verde y llena. Al revés: roja y hueca
    t = pd.DataFrame({"Open": [10, 13, 9], "Close": [11, 12, 10]})
    g = v.en_grupos(t.assign(High=0, Low=0, Volume=0), 12)
    assert list(zip(g["sube"], g["hueca"])) == [(False, True), (True, False), (False, True)], g

    sys.argv = ["velas.py", "INV"]
    a = AppTest.from_file(str(Path(__file__).parent / "velas.py"), default_timeout=60).run()
    assert not a.exception, a.exception
    assert [(m.value, m.delta) for m in a.metric] == [("104.00", "+4.00 (+4.00%)"), ("105.04", "+1.04 (+1.00%)")], a.metric
    assert "El 0% es 100.00" in a.caption[0].value
    for p, (yahoo, intervalos) in v.PERIODOS.items():
        a.segmented_control[0].set_value(p).run()
        assert not a.exception and not a.error, (p, a.exception, a.error)
        assert (yahoo, intervalos[0]) in PEDIDOS, p
    assert "El 0% es 80.00" in a.caption[0].value       # en los demás periodos, el cierre anterior al periodo
    a.segmented_control[1].set_value("Precio").run()
    a.text_input[0].set_value("inv, NOHAY inv").run()   # una clave mala no tira a las demás, y no se repiten
    assert not a.exception and len(a.subheader) == 1 and "NOHAY" in a.error[0].value
    # los límites de Yahoo: minutos, hasta 7 días; de 5 a 30 minutos, 60 días; una hora, 730 días
    dias = {"1d": 1, "5d": 5, "1mo": 31, "3mo": 92, "6mo": 183, "ytd": 366, "1y": 366, "5y": 1830, "max": 99999}
    tope = {"1m": 7, "5m": 59, "15m": 59, "30m": 59, "1h": 729}
    assert all(dias[y] <= tope.get(i, 1e9) for y, ii in v.PERIODOS.values() for i in ii)
    print("velas: bien")
