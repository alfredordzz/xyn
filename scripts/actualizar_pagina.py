import os
import sys, json, random, subprocess, re, tempfile
TMP = tempfile.mkdtemp(prefix='xyn_pagina_')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn, xyn_js
pagina, fuente = sys.argv[1], sys.argv[2]
src = open(fuente).read()
d, _, rev = xyn.compilar(src)
de = xyn.traducir(src, 'es', 'de'); assert xyn.compilar(de, 'de')[0] == d and xyn.traducir(de, 'de', 'es') == src
js = xyn_js.compilar_js(d)
# intérprete contra navegador en 150 recorridos
it = xyn.Interprete(d, []); g = xyn.Generador(d, random.Random(8)); g.it = it
anf = next(dict(x[1]) for x in d if x[0] == 'anfitrion')
plano = lambda v: (v.nombre if not v.args else {'c': v.nombre, 'a': [plano(x) for x in v.args]}) if isinstance(v, xyn.Ctor) else ([plano(x) for x in v] if isinstance(v, list) else ({k: plano(x) for k, x in v.items()} if isinstance(v, dict) else v))
recs = [g.recorrido() for _ in range(150)]
py = []
for r in recs:
    m = it.llamar(anf['inicio'], [])
    for e in r: m = it.llamar(anf['actualizar'], [m, e])
    py.append(plano(it.llamar(anf['dibujar'], [m])))
open(os.path.join(TMP, 'pag.js'), 'w').write(js + '\nconst R=' + json.dumps([[plano(e) for e in r] for r in recs]) + ';\nconst out=[];for(const r of R){let m=Xyn.anfitrion.inicio();for(const e of r){m=Xyn.anfitrion.actualizar(m,e);}out.push(Xyn.anfitrion.dibujar(m));}\nrequire("fs").writeFileSync(process.argv[2] + "/pag.json",JSON.stringify(out));\n')
subprocess.run(['node', os.path.join(TMP, 'pag.js'), TMP], check=True)
jsr = json.load(open(os.path.join(TMP, 'pag.json')))
def igual(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return abs(a - b) < 1e-9
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(igual(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(igual(a[k], b[k]) for k in a)
    return a == b
difs = sum(not igual(a, b) for a, b in zip(py, jsr)); clics = sum(len(r) for r in recs)
herr, props = src[:src.index('\npropiedad ')], src[src.index('\npropiedad '):]
nc = lambda t: len([l for l in t.split('\n') if l.strip() and not l.strip().startswith('#')])
fns = sum(1 for l in herr.split('\n') if l.startswith('fn '))
h = open(pagina).read()
esc = lambda t: t.replace('</script', '<\\/script')
def poner(h, id_, texto):
    a = f'<script id="{id_}" type="text/plain">'; i = h.index(a) + len(a); j = h.index('</script>', i)
    return h[:i] + texto + h[j:]
h = poner(h, 'fuenteEs', esc(src)); h = poner(h, 'fuenteDe', esc(de)); h = poner(h, 'fuenteJs', esc(js))
# el módulo que corre: el script ejecutable que define Xyn
k = h.rindex('const Xyn = {'); i = h.rindex('<script>', 0, k) + len('<script>'); j = h.index('</script>', k)
h = h[:i] + '\n' + js + '\n' + h[j:]
cif = {'difs': difs, 'clics': clics, 'lineas_h': nc(herr), 'fns_h': fns, 'lineas_p': nc(props)}
open(pagina, 'w').write(h)
print(json.dumps(cif))
