"""python3 califica.py CARPETA: corre los casos sobre solucion.xyn o solucion.py de cada problema."""
import importlib.util, json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent.parent / "xyn10"))
from verifica import igual
from motor import corre
raiz, total = Path(sys.argv[1]), [0, 0, 0, 0]
problemas = Path(sys.argv[2]) if len(sys.argv) > 2 else AQUI / "problemas"
for d in sorted(x for x in raiz.iterdir() if x.is_dir() and (problemas / x.name).exists()):
    x, p = d / "solucion.xyn", d / "solucion.py"
    if x.exists():
        fuente = x.read_text(); f = lambda e: corre(fuente, e)
    elif p.exists():
        s = importlib.util.spec_from_file_location(d.name, p); m = importlib.util.module_from_spec(s); sys.path.insert(0, str(d)); s.loader.exec_module(m); f = m.resolver
    else:
        f = lambda e: "no entregó"
    casos = json.loads((problemas / d.name / "casos.json").read_text())
    mal = []
    for c in casos:
        try: r = json.loads(json.dumps(f(json.loads(json.dumps(c["entrada"]))), default=float))
        except Exception as e: r = repr(e)
        if not igual(r, c["salida"], max(c.get("tolerancia", 0), 1e-6)): mal.append(c); print("  FALLA", "GRAVE" if c["grave"] else "", d.name, c["nombre"], "\n    dio", str(r)[:300], "\n    era", str(c["salida"])[:300])
    total = [a + b for a, b in zip(total, (len(casos), sum(c["grave"] for c in casos), len(mal), sum(c["grave"] for c in mal)))]
    print(d.name, f"{len(casos) - len(mal)} de {len(casos)}")
print(f"{total[0]} casos, {total[1]} graves; fallan {total[2]}, {total[3]} graves")
