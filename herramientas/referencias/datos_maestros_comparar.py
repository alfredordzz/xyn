"""Compara la herramienta de datos maestros en Xyn con la referencia en Python."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'prototipo')); sys.path.insert(0, AQUI)
import xyn, datos_maestros_referencia as R
d = xyn.compilar(open(os.path.join(os.path.dirname(AQUI), 'datos_maestros.xyn')).read())[0]
it = xyn.Interprete(d, [])
P, M = R.leer()
ref = R.hallazgos(P, M)
tool = it.llamar('hallazgos', [])
campos = ['regla', 'clave', 'campo', 'otro', 'severidad', 'dueno']
dif = 0
for i, (a, b) in enumerate(zip(tool, ref)):
    if any((float(a[c]) != float(b[c])) if c == 'regla' else a[c] != b[c] for c in campos):
        dif += 1; print('renglón', i + 1, {c: a[c] for c in campos}, '≠', b)
dif += abs(len(tool) - len(ref))
print('hallazgos: herramienta', len(tool), 'referencia', len(ref), 'diferencias', dif)
print('índice: herramienta', it.llamar('indice', []), 'referencia', R.indice(M, R.hallazgos(P, M)))
