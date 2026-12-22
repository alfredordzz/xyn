"""Corre los casos de cada problema contra su referencia. python3 verifica.py [carpeta]"""
import importlib.util, json, math, sys
from pathlib import Path


def igual(a, b, tol):
    if isinstance(a, bool) or isinstance(b, bool): return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return math.isclose(a, b, abs_tol=tol + 1e-9, rel_tol=1e-12)
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(igual(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)): return len(a) == len(b) and all(igual(x, y, tol) for x, y in zip(a, b))
    return a == b


if __name__ == "__main__":
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "problemas"
    n = graves = mal = 0
    for d in sorted(x for x in raiz.iterdir() if x.is_dir()):
        s = importlib.util.spec_from_file_location(d.name, d / "referencia.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        for c in json.loads((d / "casos.json").read_text()):
            n += 1; graves += bool(c["grave"])
            try: r = json.loads(json.dumps(m.resolver(json.loads(json.dumps(c["entrada"])))))
            except Exception as e: r = repr(e)
            if not igual(r, c["salida"], c.get("tolerancia", 0)): mal += 1; print("FALLA", d.name, c["nombre"], str(r)[:120])
    print(f"{n} casos, {graves} graves, {mal} fallan")
