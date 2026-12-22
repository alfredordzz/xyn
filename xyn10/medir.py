"""Corre los programas contra los casos de su problema y mide su tamaño. python3 medir.py [nombre ...]"""
import io, json, sys, tokenize
from pathlib import Path
AQUI = Path(__file__).resolve().parent
PROB = AQUI.parent / "experimentos/edicion1000_uso"
sys.path[:0] = [str(AQUI), str(PROB)]
from motor import corre
from verifica import igual  # type: ignore

def tam(t):
    rs = [l for l in t.split("\n") if l.strip() and not l.strip().startswith("#")]
    return len(rs), sum(1 for k in tokenize.generate_tokens(io.StringIO("\n".join(rs) + "\n").readline) if k.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER, tokenize.COMMENT))

if __name__ == "__main__":
    T, malos = [0] * 4, 0
    for f in sorted((AQUI / "programas").glob("*.xyn")):
        if sys.argv[1:] and not any(a in f.stem for a in sys.argv[1:]): continue
        casos, src, mal, ej = json.loads((PROB / "problemas" / f.stem / "casos.json").read_text()), f.read_text(), 0, ""
        for c in casos:
            try: r = corre(src, c["entrada"])
            except Exception as e: r = f"{type(e).__name__}: {e}"
            if not igual(json.loads(json.dumps(r)), c["salida"], c.get("tolerancia", 0)): mal += 1; ej = ej or f"{c['nombre']}: {str(r)[:260]}  ESPERA {str(c['salida'])[:200]}"
        malos += mal
        a, b = tam(src), tam((PROB / "problemas" / f.stem / "referencia.py").read_text())
        T = [x + y for x, y in zip(T, (*a, *b))]
        print(f"{f.stem:48} falla {mal:2} de {len(casos):2}   renglones {a[0]:3} / {b[0]:3}   piezas {a[1]:4} / {b[1]:4}  {ej}")
    print(f"total: renglones {T[0]} / {T[2]} ({100*T[0]/T[2]:.0f}%), piezas {T[1]} / {T[3]} ({100*T[1]/T[3]:.0f}%)")
    sys.exit(1 if malos else 0)
