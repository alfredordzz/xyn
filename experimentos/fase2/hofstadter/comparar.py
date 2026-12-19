"""Compara la regla de continuación escrita en Xyn (continuacion.xyn) con el tokenizador de Python,
línea por línea, en todos los programas del corpus y las herramientas. También mide qué cambiaría
si «y» y «o» continuaran la línea."""
import glob, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo')); import xyn
d, _, _ = xyn.compilar(open(os.path.join(AQUI, 'continuacion.xyn')).read())
it = xyn.Interprete(d, [])
archivos = sorted(glob.glob(os.path.join(RAIZ, 'corpus', '*.xyn')) + glob.glob(os.path.join(RAIZ, 'herramientas', '*.xyn')))
lineas = iguales = programas = 0; difieren = []; con_y_o = []; refinada = []
for f in archivos:
    try:
        toks = xyn.tokenizar(open(f).read(), 'es')
    except Exception:
        continue
    programas += 1
    conNL = {t[2] for t in toks if t[0] == 'NL'}
    reales = [t for t in toks if t[0] not in ('NL', 'INDENT', 'DEDENT', 'EOF')]
    python = sorted({t[2] for t in reales} - conNL)
    entrada = [{'texto': str(t[1]), 'linea': float(t[2])} for t in reales]
    en_xyn = [int(x) for x in it.llamar('lineas_que_siguen', [entrada])]
    lineas += len({t[2] for t in reales})
    if en_xyn == python:
        iguales += 1
    else:
        difieren.append((os.path.basename(f), sorted(set(python) ^ set(en_xyn))[:5]))
    extra = sorted(set(int(x) for x in it.llamar('lineas_que_siguen_con_y_o', [entrada])) - set(en_xyn))
    if extra:
        con_y_o.append((os.path.basename(f), len(extra)))
    extra2 = sorted(set(int(x) for x in it.llamar('lineas_que_siguen_con_y_o_operador', [entrada])) - set(en_xyn))
    if extra2:
        refinada.append((os.path.basename(f), len(extra2)))
print(f'programas: {programas}; líneas: {lineas}; iguales a Python: {iguales}; distintos: {len(difieren)}')
for x in difieren[:10]:
    print('  distinto:', x)
print(f'si «y» y «o» continuaran: {len(con_y_o)} programas tendrían líneas que hoy terminan en y/o y pasarían a seguir ({sum(n for _, n in con_y_o)} líneas)')
for x in con_y_o[:10]:
    print('  ', x)
print(f'con la versión refinada (y/o como operador): {len(refinada)} programas cambiarían')
for x in refinada[:10]:
    print('  ', x)
