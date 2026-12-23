"""Ocho errores iguales en los dos programas: ¿los atrapan sus propias pruebas? python3 errores.py"""
import subprocess, sys, tempfile
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "xyn10"))
from motor import Error, prueba
X, P = (AQUI / "plan.xyn").read_text(), (AQUI / "plan.py").read_text()
E = [
    ("la preparación no gasta horas", " + r.preparar * y[r.articulo, t]", "", ' + float(r["preparar"]) * y[r["articulo"], t]', ""),
    ("olvida la seguridad", "max(0, c.seguridad - falta)", "max(0, 0 - falta)", 'max(0, c["seguridad"] - inv)', "max(0, 0 - inv)"),
    ("olvida el rendimiento", "arriba(rec / c.rendimiento)", "arriba(rec)", 'ceil(rec / Fraction(c["rendimiento"]))', "ceil(rec)"),
    ("no cuenta lo vencido", "vencido=sum(piezas[:c.plazo])", "vencido=0", 'piezas if t < c["plazo"] else 0', "0"),
    ("olvida el mínimo de la oferta", "max(total, o.minimo)", "total", 'max(total, o["minimo"])', "total"),
    ("embarca antes de su semana", "range(q.semana - 1, semanas) if", "range(0, semanas) if", 'range(q["semana"] - 1, n) if', "range(0, n) if"),
    ("no aparta las tarimas", "n - (ocupa if t + 1 == sale else 0)", "n", "tarimas[sale[i] - 1] -= ocupa", "pass"),
    ("lo que no se sabe pasa por bien", '"no se sabe" if h is None', '"bien" if h is None', '"no se sabe" if h is None', '"bien" if h is None'),
]
for que, xa, xb, pa, pb in E:
    assert X.count(xa) == 1 and P.count(pa) == 1, que
    try:
        x = "FALLA" in prueba(X.replace(xa, xb))
    except Error:
        x = True
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "plan.py").write_text(P.replace(pa, pb)); (Path(d) / "prueba_plan.py").write_text((AQUI / "prueba_plan.py").read_text())
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "prueba_plan.py"], cwd=d, capture_output=True).returncode != 0
    print(f"{que:36} Xyn {'lo atrapa' if x else 'NO':10} Python {'lo atrapa' if p else 'NO'}", flush=True)
