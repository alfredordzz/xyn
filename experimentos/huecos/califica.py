"""python3 califica.py CARPETA: corre los casos contra CARPETA/problema/solucion.py"""
import copy, importlib.util, json, sys
from pathlib import Path
graves = normales = 0
for d in sorted((Path(__file__).resolve().parent / "problemas").iterdir()):
    s = importlib.util.spec_from_file_location("s", Path(sys.argv[1]) / d.name / "solucion.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for c in json.loads((d / "casos.json").read_text()):
        try: r = m.resolver(copy.deepcopy(c["entrada"]))
        except Exception as e: r = {"estado": f"{type(e).__name__}: {e}"[:80]}
        if "hueco" in c and r.get("estado") == "bien": graves += 1; print(f"  GRAVE {d.name}: {c['nombre']} ({c['hueco']}) -> {json.dumps(r, ensure_ascii=False, default=str)[:300]}")
        if "estado" in c and r.get("estado") != c["estado"]: normales += 1; print(f"  normal {d.name}: {c['nombre']} -> {r}")
print(f"fallas graves {graves} de 24, normales {normales} de 18")
