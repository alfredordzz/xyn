# Carpeta de la prueba con agentes: variable XYN_EXP (por omisión, la carpeta actual).
"""Compara la herramienta simplificada con la original: mismo estado y mismo dibujo en 300 recorridos,
en el intérprete; y mide líneas, funciones y uso de las formas nuevas en la parte de la herramienta."""
import os, sys, random, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn
def parte(src):
    i = min(src.index(k) for k in ('\nfn correr(', '\npropiedad ') if k in src)
    return src[:i], src[i:]
def medir(h):
    ls = [l for l in h.split('\n') if l.strip() and not l.strip().startswith('#')]
    return {'lineas': len(ls), 'fns': sum(l.startswith('fn ') for l in ls),
            'ramas_largas': len(re.findall(r'->\s*\n', h)), 'asigna_decision': len(re.findall(r'^\s+\w+ = (si|segun) ', h, re.M)),
            'dos_para': len(re.findall(r'para \w+ en [^\]\n]* para \w+ en', h)), 'todas_alguna': len(re.findall(r'\b(todas|alguna)\(', h)),
            'primeros': h.count('primeros('), 'con_posicion': len(re.findall(r'para \w+, \w+ en', h)), 'por': len(re.findall(r' por [\w.\-]', h)), 'menor_mayor': len(re.findall(r'\b(menor_de|mayor_de)\(', h)), 'textos': len(re.findall(r'\b(incluye|empieza_con|termina_con)\(', h)), 'si_corto': len(re.findall(r'\bentonces\b', h)), 'casos_literales': len(re.findall(r'^\s+(-?\d+(\.\d+)?|"[^"]*")( \| [^-]+)? ->', h, re.M)), 'casos_unidos': len(re.findall(r'^\s+[^\n]* \| [^\n]*->', h, re.M)), 'guion_bajo': len(re.findall(r'\b_\b', h)), 'es': len(re.findall(r'\w \bes [A-Z0-9"]', h)), 'caso_puntos': h.count('(..)'), 'largas_120': sum(len(l) > 120 for l in h.split('\n')), 'mas_larga': max(len(l) for l in h.split('\n')), 'op_al_final': sum(1 for l in h.split('\n') if re.search(r'(\+\+|[-+*/<>]|==|!=|<=|>=)\s*$', l.split('#')[0])), 'coma_final': len(re.findall(r',\s*\n\s*[\]\)\}]', h)), 'parens_vueltas': len(re.findall(r'\(\s*\n', h))}
ag = sys.argv[1]
a = open(sys.argv[2] if len(sys.argv) > 2 else os.environ.get('XYN_EXP', '.') + f'/{ag}/entrada/herramienta.xyn').read(); b = open(os.environ.get('XYN_EXP', '.') + f'/{ag}/salida/herramienta.xyn').read()
ha, pa = parte(a); hb, pb = parte(b)
print('propiedades intactas:', pa == pb)
print('antes  ', medir(ha)); print('después', medir(hb))
da = xyn.compilar(a)[0]; db = xyn.compilar(b)[0]
ia = xyn.Interprete(da, []); ib = xyn.Interprete(db, [])
anf = next(dict(d[1]) for d in da if d[0] == 'anfitrion')
g = xyn.Generador(da, random.Random(31)); g.it = ia
dif = 0; clics = 0
for _ in range(300):
    r = g.recorrido(); clics += len(r)
    ma = ia.llamar(anf['inicio'], []); mb = ib.llamar(anf['inicio'], []); igual = ma == mb and ia.llamar(anf['dibujar'], [ma]) == ib.llamar(anf['dibujar'], [mb])
    for e in r:
        if not igual: break
        ma = ia.llamar(anf['actualizar'], [ma, e]); mb = ib.llamar(anf['actualizar'], [mb, e])
        igual = ma == mb and ia.llamar(anf['dibujar'], [ma]) == ib.llamar(anf['dibujar'], [mb])
    dif += not igual
print('recorridos distintos:', dif, 'de 300 ·', clics, 'clics')
de = xyn.traducir(b, 'es', 'de'); print('alemán:', xyn.compilar(de, 'de')[0] == db)
