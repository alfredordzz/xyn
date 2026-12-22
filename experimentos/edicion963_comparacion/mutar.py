"""python3 mutar.py cuantos casos.json carpeta [...]   Errores al azar: ¿los detiene la red de la propia herramienta?

Cada carpeta tiene herramienta.(py|xyn), sus pruebas y verificar.sh."""
import sys, os, re, json, random, shutil, subprocess, tempfile, ast
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
PARES = [(r'<=', '<'), (r'>=', '>'), (r'(?<![<>=!\-])<(?![=\-])', '<='), (r'(?<![\-=<>])>(?![=])', '>='), (r'==', '!='), (r'!=', '=='), (r'(?<=[\w)\]]) \+ (?=[\w(])', ' - '), (r'(?<=[\w)\]]) - (?=[\w(])', ' + '),
         (r'\bmax\(', 'min('), (r'\bmin\(', 'max('), (r'(?<![\w."#])\d+(?:\.\d+)?(?![\w."])', None)]
LENGUA = {'py': [(r' and ', ' or '), (r' or ', ' and '), (r'\bnot (?!in\b|None\b)', '')], 'xyn': [(r' y ', ' o '), (r' o ', ' y '), (r'\bno (?=[\w(])', '')]}


def zonas(src, ext):
    """Los renglones del código que decide: funciones, sin la pantalla ni las pruebas."""
    ls = src.split('\n'); fns = {}
    if ext == 'py':
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.FunctionDef): fns.setdefault(n.name, []).append((n.body[0].lineno, n.end_lineno, {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | {x.attr for x in ast.walk(n) if isinstance(x, ast.Attribute)}))
        raices = {'inicio', 'actualizar', 'resumen', 'leer_tarimas', 'leer_pesadas', 'leer_tarifas', 'leer_pesadas_lb'}
    else:
        i = 0
        while i < len(ls):
            m = re.match(r'fn (\w+)', ls[i])
            if m:
                j = i + 1
                while j < len(ls) and ls[j] != '=': j += 1
                k = j + 1
                while k < len(ls) and (not ls[k].strip() or ls[k][0] in ' '): k += 1
                fns.setdefault(m[1], []).append((j + 2, k, set(re.findall(r'\w+', '\n'.join(ls[j + 1:k]))))); i = k
            else: i += 1
        raices = {'inicio', 'actualizar', 'resumen', 'leer_tarimas', 'leer_pesadas', 'leer_tarifas', 'leer_pesadas_lb'}
    vistos, pend = set(), [r for r in raices if r in fns]
    while pend:
        f = pend.pop()
        if f in vistos: continue
        vistos.add(f); pend += [g for _, _, us in fns[f] for g in us if g in fns]
    out = set()
    for f in vistos:
        for a, b, _ in fns[f]: out |= set(range(a, b + 1))
    return out


def mutantes(src, ext):
    ls, ok, out = src.split('\n'), zonas(src, ext), []
    for n in sorted(ok):
        l = ls[n - 1]; cod = re.sub(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'', lambda m: '\0' * len(m[0]), l); cod = cod.split('#')[0]
        for pat, rep in PARES + LENGUA[ext]:
            for m in re.finditer(pat, cod):
                r = rep if rep is not None else str(int(m[0]) + 1) if '.' not in m[0] else str(float(m[0]) + 1)
                clase = 'numero' if rep is None else pat
                out.append((clase, n, l[:m.start()] + r + l[m.end():]))
    return out


def probar(carpeta, ext, casos, n, linea, orig):
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, 'h'); shutil.copytree(carpeta, d, symlinks=True, ignore=shutil.ignore_patterns('.hypothesis', '__pycache__', '.mypy_cache', '.pytest_cache'))
        f = os.path.join(d, 'herramienta.' + ext); ls = open(f, encoding='utf-8').read().split('\n'); ls[n - 1] = linea; open(f, 'w', encoding='utf-8').write('\n'.join(ls))
        det = os.path.join(t, 'd.json')
        try: r = subprocess.run([sys.executable, os.path.join(AQUI, 'correr.py'), casos, f], env=dict(os.environ, DETALLE=det), capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired: return 'cuelga', 0, 0
        if ext == 'xyn' and r.returncode: return ('compilador' if 'ErrorCompilacion' in r.stderr else 'cuelga'), None, None
        fallan = list(json.load(open(det)).values())[0] if os.path.exists(det) else None
        graves = {c['nombre'] for c in json.load(open(casos)) if c['grave']}
        nf, ng = (len(fallan), len(set(fallan) & graves)) if fallan is not None else (999, 999)
        if ext == 'py' and subprocess.run(['mypy', '--strict', 'herramienta.py'], cwd=d, capture_output=True).returncode: return 'compilador', nf, ng
        if nf == 0: return 'no cambia nada visible', 0, 0
        try: v = subprocess.run(['./verificar.sh'], cwd=d, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired: return 'propiedades', nf, ng
        return ('propiedades' if v.returncode else 'PASA'), nf, ng


if __name__ == '__main__':
    cuantos, casos, carpetas = int(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
    trabajos = []
    for c in carpetas:
        ext = 'xyn' if os.path.exists(os.path.join(c, 'herramienta.xyn')) else 'py'
        src = open(os.path.join(c, 'herramienta.' + ext), encoding='utf-8').read(); ms = mutantes(src, ext)
        r = random.Random(963); por = {}
        for m in ms: por.setdefault(m[0], []).append(m)
        for v in por.values(): r.shuffle(v)
        # parejo entre clases de error, para que un lenguaje con más comparaciones no reciba más de esas
        elegidos = []
        while len(elegidos) < cuantos and any(por.values()):
            for k in sorted(por):
                if por[k] and len(elegidos) < cuantos: elegidos.append(por[k].pop())
        print(c, 'posibles', len(ms), 'elegidos', len(elegidos), flush=True)
        trabajos += [(c, ext, casos, n, l, k) for k, n, l in elegidos]
    with ThreadPoolExecutor(2) as e:
        for t, r in zip(trabajos, e.map(lambda t: probar(*t[:5], None), trabajos)):
            print(json.dumps({'h': os.path.basename(t[0].rstrip('/')), 'clase': t[5], 'linea': t[3], 'texto': t[4].strip()[:110], 'red': r[0], 'fallan': r[1], 'graves': r[2]}, ensure_ascii=False), flush=True)
