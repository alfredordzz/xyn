"""Evalúa las retrotraducciones a Xyn: compila, da la misma revisión que el original y qué protecciones usa."""
import sys, os, re, glob
sys.path.insert(0, '/home/claude/repo_xyn/prototipo'); import xyn
esperado = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'esperado.txt')).read().splitlines()[:-1]
for d in sorted(glob.glob(sys.argv[1] + '/a*'), key=lambda x: int(x.rsplit('a', 1)[1])):
    f = os.path.join(d, 'retro.xyn')
    if not os.path.exists(f):
        print(os.path.basename(d), 'sin retro.xyn'); continue
    src = open(f).read()
    try:
        decl = xyn.compilar(src)[0]
    except Exception as e:
        print(os.path.basename(d), 'NO COMPILA', str(e)[:100]); continue
    it = xyn.Interprete(decl, [])
    fs = it.llamar('revision', [it.llamar('materiales_base', [])])
    L = [f"{x['clave']}|{x['estado']}|{x['cobertura']:.2f}|{x['cantidad']:.2f}|{x['valor']:.2f}|{'si' if x['vencida'] else 'no'}" for x in fs]
    marcas = {k: bool(re.search(p, src)) for k, p in [('vale', r'\bvale\s+\d+\s+dias\s+desde'), ('aunque', r'aunque\s+vencido'), ('origen', r':\s*Flotante\s+(medido|reportado|supuesto|vencido)\b'), ('tipo_caso', r'\|\s*Vigente|\|\s*Vencid')]}
    print(os.path.basename(d), 'igual' if L == esperado else f'DISTINTO ({sum(a != b for a, b in zip(L, esperado))} filas)', marcas)
