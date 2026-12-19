"""¿Llegan las propiedades al azar a las fronteras? Siembra errores automáticos (cambiar <= por <, < por <=,
>= por >, techo por piso, 7 por 8, 30 por 31) en la parte de cálculo de los tres módulos del piloto 9.22
y cuenta cuántos atrapan solo sus propiedades «para todo» (sin los casos fijos).
Uso: python3 experimentos/fronteras/medir.py"""
import glob, os, random, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo')); sys.path.insert(0, os.path.join(RAIZ, 'experimentos')); sys.path.insert(0, os.path.join(RAIZ, 'experimentos', 'piloto'))
import xyn, verificar_js, medir_formas as MF, referencia as R

OPERADORES = [(r'<=', '<'), (r'(?<![<>=!-])<(?![=-])', '<='), (r'>=', '>'), (r'\btecho\b', 'piso'), (r'(?<=[ (])7(?=\b)', '8'), (r'(?<=[ (])30(?=\b)', '31')]

def solo_al_azar(src):
    out, dentro, fija = [], False, False
    lineas = src.split('\n')
    for i, l in enumerate(lineas):
        if l.startswith('propiedad '):
            sig = next((x for x in lineas[i + 1:] if x.strip()), '')
            dentro, fija = True, not sig.strip().startswith('para todo')
            if fija: continue
        elif dentro and (l.strip() == '' or l[0] in ' \t'):
            if fija: continue
        else:
            dentro = fija = False
        out.append(l)
    return '\n'.join(out)

def atrapa(src):
    try:
        xyn.compilar(src)
        out, _, _ = verificar_js.revisar(src)
    except Exception:
        return None
    return any(o[1] is not None for o in out)

def distinto_de_referencia(src):
    try:
        d, _, _ = xyn.compilar(src)
        it = xyn.Interprete(d, [])
        rng = random.Random(3)
        ms = R.leer()
        if MF.comparar(it, ms): return True
        for _ in range(300):
            if MF.comparar(it, MF.al_azar(rng)): return True
        # fronteras: materiales armados para caer justo en el punto de reorden y en el límite de «Vigilar»
        for dem in (1.0, 3.0, 8.0):
            for ent, seg in ((5.0, 2.0), (10.0, 5.0)):
                ro = dem * (ent + seg)
                for pos in (ro, ro + 1, ro + 7 * dem, ro + 7 * dem + 1):
                    m = dict(clave='F-1', descripcion='f', inventario=pos, transito=0.0, demanda=dem, entrega=ent, seguridad=seg, lote=1.0, precio=1.0)
                    if MF.comparar(it, [m, dict(m, clave='F-0')]): return True
    except Exception:
        return True
    return False

if __name__ == '__main__':
    filas = []
    for f in sorted(glob.glob(os.path.join(RAIZ, 'experimentos', 'piloto', 'programas_922', 'q*.xyn'))):
        src = open(f).read()
        corte = src.index('\npropiedad ')
        cuerpo, props = src[:corte], src[corte:]
        cuerpo_sin_datos = cuerpo
        for patron, nuevo in OPERADORES:
            for m in re.finditer(patron, cuerpo):
                linea = cuerpo[:m.start()].count('\n') + 1
                if 'materiales_base' in cuerpo[max(0, cuerpo.rfind('\nfn ', 0, m.start())):m.start()]: continue
                mut = cuerpo[:m.start()] + nuevo + cuerpo[m.end():] + props
                real = distinto_de_referencia(mut)
                if not real: continue
                filas.append((os.path.basename(f), linea, patron, atrapa(solo_al_azar(mut))))
    total = len(filas); atrapados = sum(1 for x in filas if x[3])
    print(f'errores sembrados que cambian el resultado: {total}; atrapados por las propiedades al azar: {atrapados}')
    for x in filas:
        if not x[3]: print('  se escapa:', x)
