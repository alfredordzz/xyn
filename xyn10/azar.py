"""Programas contra referencias con entradas cambiadas al azar. python3 azar.py [cuantas] [semilla]"""
import copy, importlib.util, json, random, sys, collections
from medir import AQUI, PROB, igual
from motor import corre

def cambia(r, x, k=""):
    if isinstance(x, dict): return {a: cambia(r, b, a) for a, b in x.items()}
    if isinstance(x, list): return [cambia(r, b, k) for b in x]
    if isinstance(x, bool) or not isinstance(x, (int, float)) or r.random() < .6 or k in ("servicios", "de", "a", "maquina", "semana", "probabilidades", "probabilidad"): return x
    if isinstance(x, int): return max(0 if x >= 0 else -99, x + r.choice([-3, -2, -1, 1, 2, 3])) or (1 if x > 0 else 0)
    return round(x * r.choice([.5, .9, 1.1, 1.5]), 3)

if __name__ == "__main__":
    n, r = int(sys.argv[1]) if len(sys.argv) > 1 else 30, random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    mal = 0
    for f in sorted((AQUI / "programas").glob("*.xyn")):
        d = PROB / "problemas" / f.stem
        s = importlib.util.spec_from_file_location(f.stem, d / "referencia.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        casos, c = json.loads((d / "casos.json").read_text()), collections.Counter()
        for _ in range(n):
            e = cambia(r, r.choice(casos)["entrada"])
            if f.stem.startswith("eficiencia") and e["ciclo_ideal"] <= 0: continue
            try: a = m.resolver(copy.deepcopy(e))
            except Exception: c["la referencia no lo acepta"] += 1; continue
            try: b = json.loads(json.dumps(corre(f.read_text(), e)))
            except Exception as x: b = repr(x)
            if igual(b, json.loads(json.dumps(a)), 1e-6): c["igual"] += 1
            else:
                c["DISTINTO"] += 1; mal += 1
                if c["DISTINTO"] == 1: print(f"  {json.dumps(e)[:420]}\n  xyn {str(b)[:300]}\n  ref {str(a)[:300]}")
        print(f.stem, dict(c))
    sys.exit(1 if mal else 0)
