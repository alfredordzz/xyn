"""python3 pruebas.py: las palabras propias, y que ningún archivo de la biblioteca de Python cambie al pasar por Xyn."""
import contextlib, io, sys, sysconfig, tokenize, types
from pathlib import Path
from xyn import BASE, Consola, ErrorXyn, Falta, corre, falta, traduce

mal = hechas = 0


def revisa(que, bien, dio=""):
    global mal, hechas
    hechas += 1
    if not bien:
        mal += 1
        print("MAL", que, "->", dio)


DA = [   # programa, lo que imprime
    ("muestra 40.5 en USD", "40.5 en USD: $40.50 USD"),
    ('x = -3 en USD\nmuestra x', "x: -$3.00 USD"),
    ("a = 2 en USD; b = 3 en USD\nmuestra a + b, a / b como %", "a + b: $5.00 USD\na / b: 66.67%"),
    ("muestra (10 en USD) en MXN a 18.5", "(10 en USD) en MXN a 18.5: $185.00 MXN"),
    ("muestra 10 en USD en MXN a 18", "10 en USD en MXN a 18: $180.00 MXN"),
    ("t = {'hoy': 17}\nd = [1, 2]\nmuestra d[1] en USD en MXN a t['hoy']", "d[1] en USD en MXN a t['hoy']: $34.00 MXN"),
    ("muestra (30 en km) / (2 en h)", "(30 en km) / (2 en h): 15 km/h"),
    ("muestra (30 en km) / (2 en h) * (4 en h)", "(30 en km) / (2 en h) * (4 en h): 60 km"),
    ("muestra sum(x en pz for x in [1, 2, 3])", "sum(x en pz for x in [1, 2, 3]): 6 pz"),
    ("muestra 'hola', 1234567", "hola\n1234567: 1,234,567"),
    ("muestra intenta int('x')", "intenta int('x'): N/A (ValueError: invalid literal for int() with base 10: 'x')"),
    ("p = intenta {}['a'] en USD\nmuestra p * 2 + (1 en USD)", "p * 2 + (1 en USD): N/A (KeyError: 'a')"),
    ("p = intenta None\nmuestra falta(p), si_falta(p, 0)", "falta(p): True\nsi_falta(p, 0): 0"),
    ("p = intenta float('nan')\nprint(f'{p:.2f}')", "N/A"),
    ("a, b = intenta 1/0, 5\nmuestra b\nif falta(a): muestra 'falta a'", "b: 5\nfalta a"),
    ("xs = [intenta int(t) for t in ['1', 'z']]\nmuestra xs[0], falta(xs[1])", "xs[0]: 1\nfalta(xs[1]): True"),
    ("f = intenta sorted([3, 1], key=lambda v: v)\nmuestra f", "f: [1, 3]"),
    ("x = 5 en USD\nprint(f'{x} {x:.0f}')", "$5.00 USD $5 USD"),
    ("muestra (1 en USD) > 0, max([1 en USD, 3 en USD])", "(1 en USD) > 0: True\nmax([1 en USD, 3 en USD]): $3.00 USD"),
    ("def g(x):\n    return x en USD\nmuestra g(\n  3)", "g( 3): $3.00 USD"),
    ("en = 1; intenta = 2; muestra = 3; a = 4\nprint(en, intenta, muestra, a)\nfor en in [7]: print(en)", "1 2 3 4\n7"),
    ("muestra = [1]\nprint(muestra [0])\nintenta = 3\nprint(intenta - 1)", "1\n2"),
    ("def muestra(x): print('mía', x)\nmuestra (3)", "mía 3"), ("muestra [1, 2]", "[1, 2]: [1, 2]"), ("y = intenta (1 / 0)\nmuestra falta(y)", "falta(y): True"),
    ("print(f'{(2 en USD) * 3}')", "$6.00 USD"),
]
for p, sale in DA:
    o = io.StringIO()
    try:
        with contextlib.redirect_stdout(o):
            corre(p)
        dio = o.getvalue().rstrip("\n")
    except Exception as e:
        dio = f"{type(e).__name__}: {e}"
    revisa(p, dio == sale, dio)

NO = [   # programa, parte del error
    ("(1 en USD) + (1 en MXN)", "sumar USD con MXN"), ("(1 en USD) - 5", "no tiene unidad"), ("5 - (1 en USD)", "no tiene unidad"), ("(1 en USD) < (2 en MXN)", "comparar USD con MXN"),
    ("(1 en USD) == (1 en MXN)", "comparar USD con MXN"), ("(1 en USD) en MXN", "hace falta la tasa"), ("5 en USD a 3", "no tiene"), ("'5' en USD", "no es un número"),
    ("muestra (1 en USD) como %", "proporción"), ("if Falta('x'): pass", "dato que falta (x)"), ("Falta('x') > 3", "dato que falta"), ("Falta('x') == 3", "dato que falta"),
    ("float(Falta('x'))", "dato que falta"), ("intenta (1 en USD) + (1 en MXN)" .replace("intenta (", "y = intenta None or ("), "sumar USD con MXN"), ("y = intenta no_existe + 1", "no_existe"),
]
for p, dice in NO:
    try:
        corre(p)
        dio = "no dio error"
    except (ErrorXyn, NameError) as e:
        dio = str(e)
    except Exception as e:
        dio = f"{type(e).__name__}: {e}"
    revisa(p, dice in dio, dio)

o = io.StringIO()
with contextlib.redirect_stderr(o):
    c = Consola(dict(BASE))
    c.push("(1 en USD) + (5 en MXN)")
    c.push("1 / 0")
revisa("consola", o.getvalue().startswith("no se puede sumar USD con MXN") and "ZeroDivisionError" in o.getvalue() and "xyn.py" not in o.getvalue(), o.getvalue())


class Yahoo:   # un yfinance simulado: dólar a 18.00 y 17.50 hoy, KO a 80, MSFT no contesta
    def __init__(self, t):
        self.t, self.history_metadata = t, {"currency": "USD"}

    def history(self, **_):
        import datetime as dt
        import pandas as pd
        if self.t == "MSFT":
            raise ConnectionError("sin red")
        if self.t == "KO":
            return pd.DataFrame({"Close": [79.0, 80.0]})
        hoy = dt.date.today()
        d = {dt.date(2026, 8, 12): 18.0, dt.date(2026, 10, 2): 18.0, dt.date(2026, 9, 17): 18.0, hoy: 17.5}   # el 5 de octubre no viene: usa el del 2
        return pd.DataFrame({"Close": list(d.values())}, index=pd.DatetimeIndex(list(d)))


try:
    import pandas
    sys.modules["yfinance"] = types.SimpleNamespace(Ticker=Yahoo)
    p = (Path(__file__).parent / "ejemplos" / "portafolio_yahoo.xyn").read_text(encoding="utf-8")
    for q, espera in [(p, ["titulos: 2.5", "precio: $80.00 USD", "costo: $3,175.20 MXN", "valor: $3,500.00 MXN", "ganancia: 10.23%", "real: N/A (ValueError: falta el INPC de 2026-08)",
                           "precio: N/A (ConnectionError: sin red)", "No incluye: MSFT", "total_costo: $3,175.20 MXN"]),
                      (p.replace("INPC = {}", 'INPC = {"2026-08": 100, "2026-10": 100, "2026-11": 101}'), ["real: 9.14%"])]:
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            corre(q)
        revisa("portafolio con Yahoo simulado", all(e in o.getvalue() for e in espera), o.getvalue())
    del sys.modules["yfinance"]
except ImportError:
    pass

try:
    import numpy as np
    import pandas as pd
    s = corre("import pandas as pd\ns = pd.Series([1.0, 2.0]) en USD\nt = s * 2\nu = pd.Series([1.0, 2.0]) * (3 en USD)\nv = pd.Series([1.0, 2.0]) * Falta('x')")
    revisa("pandas", list(s["t"].valor) == [2, 4] and s["u"].unidad == "USD" and list(s["u"].valor) == [3, 6] and falta(s["v"]), s["t"])
    revisa("numpy", str(corre("import numpy as np\nx = np.array([1, 2]) * (2 en kg)")["x"].valor) == "[2 4]")
except ImportError:
    print("sin pandas: no se probó")

import subprocess, tempfile
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "p.xyn"
    f.write_text("from xyn import Cantidad\nprint(isinstance(1 en kg, Cantidad))", encoding="utf-8")
    s = subprocess.run([sys.executable, str(Path(__file__).with_name("xyn.py")), str(f)], capture_output=True, text=True)
    revisa("importar xyn desde un programa da las mismas clases", s.stdout.strip() == "True", s.stdout + s.stderr)

lib, iguales = Path(sysconfig.get_paths()["stdlib"]), 0
for f in sorted(lib.rglob("*.py")):
    if "site-packages" in f.parts or "lib2to3" in f.parts:
        continue
    try:
        with tokenize.open(f) as g:
            t = g.read()
        compile(t, str(f), "exec")
    except (SyntaxError, UnicodeDecodeError, ValueError):
        continue   # archivos que a propósito no son Python válido
    try:
        igual = traduce(t) == t
    except Exception as e:
        igual = False
        print(f, type(e).__name__, e)
    iguales += igual
    if not igual:
        revisa(f"cambió {f}", False)
revisa("biblioteca de Python", iguales > 100)
print(f"{hechas - mal} de {hechas}; {iguales} archivos de la biblioteca de Python quedan idénticos")
raise SystemExit(mal > 0)
