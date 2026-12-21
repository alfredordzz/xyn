"""Regresión de una edición de Xyn contra la anterior, sobre el corpus y las cuatro herramientas.

    python3 regresion.py arboles       todo programa válido antes debe dar el mismo árbol ahora
    python3 regresion.py propiedades   toda propiedad debe dar el mismo resultado (200 casos cada una)

La versión anterior es la carpeta pruebas/anterior/compilador/ (desde la edición 9.39, el compilador
vive en compilador/, una etapa por archivo), o, si no existe, pruebas/anterior/xyn_anterior.py.
Antes de cambiar el lenguaje, copia compilador/ en pruebas/anterior/compilador/."""
import sys, os, glob, importlib.util, multiprocessing as mp
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANTERIOR = os.path.join(RAIZ, 'pruebas', 'anterior', 'xyn_anterior.py')
NUEVO = os.path.join(RAIZ, 'prototipo', 'xyn.py')
# programas con errores a propósito o demasiado lentos para la revisión de propiedades
FUERA_ARBOLES = ('__pruebas__',)
FUERA_PROPIEDADES = FUERA_ARBOLES + ('__mut__', 'exp11__', 'exp13__', 'exp15__', 'exp16__', 'exp17__', 'exp18__')

ANTERIOR_PAQUETE = os.path.join(RAIZ, 'pruebas', 'anterior', 'compilador')
if os.path.isdir(ANTERIOR_PAQUETE):
    ANTERIOR = os.path.join(ANTERIOR_PAQUETE, '__init__.py')

def cargar(ruta, nombre):
    if ruta.endswith('__init__.py'):
        # una copia del compilador por etapas, cargada con otro nombre para que no se mezcle con el actual
        spec = importlib.util.spec_from_file_location(nombre, ruta, submodule_search_locations=[os.path.dirname(ruta)])
    else:
        spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec); sys.modules[nombre] = m; spec.loader.exec_module(m); return m

def programas(fuera):
    fs = sorted(glob.glob(os.path.join(RAIZ, 'corpus', '*.xyn')) + glob.glob(os.path.join(RAIZ, 'herramientas', '*.xyn')))
    return [f for f in fs if not any(x in os.path.basename(f) for x in fuera)]

def limpiar(a):  # el árbol propio del programa, sin el preludio común
    return [d for d in a if not (d[0] == 'tipo' and d[1] == 'Figura')]

def arboles():
    ANT = cargar(ANTERIOR, 'xyn_anterior'); NUE = cargar(NUEVO, 'xyn_nuevo')
    validos = cambian = rotos = rescatados = 0
    for f in programas(FUERA_ARBOLES):
        src = open(f).read(); loc = 'de' if f.endswith('_de.xyn') else 'es'
        try:
            a = ANT.compilar(src, loc)[0]
        except Exception:
            try:
                NUE.compilar(src, loc); rescatados += 1
            except Exception:
                pass
            continue
        validos += 1
        try:
            b = NUE.compilar(src, loc)[0]
        except Exception as e:
            rotos += 1; print('ROTO', os.path.basename(f), e); continue
        if limpiar(a) != limpiar(b):
            cambian += 1; print('CAMBIA', os.path.basename(f))
    print(f'válidos en la versión anterior: {validos}; siguen compilando: {validos - rotos}; cambian de árbol: {cambian}; '
          f'rechazados antes y aceptados ahora: {rescatados}')

_cargados = {}

def una(f):
    # cada proceso carga las dos versiones una sola vez, no una por programa
    if not _cargados:
        _cargados['a'] = cargar(ANTERIOR, 'xa'); _cargados['n'] = cargar(NUEVO, 'xn')
    ANT, NUE = _cargados['a'], _cargados['n']
    src = open(f).read(); loc = 'de' if f.endswith('_de.xyn') else 'es'
    try:
        d = ANT.compilar(src, loc)[0]
    except Exception:
        return None
    if not any(x[0] == 'propiedad' for x in d):
        return None
    def correr(M, d):
        try:
            return [(t, bool(fl)) for t, n, fl in M.probar_propiedades(d, casos=200)]
        except Exception as e:
            return ('err', str(e)[:80])
    return f, correr(ANT, d), correr(NUE, NUE.compilar(src, loc)[0])

def propiedades():
    n = dif = props = 0
    with mp.Pool(os.cpu_count() or 2) as p:
        for r in p.imap_unordered(una, programas(FUERA_PROPIEDADES)):
            if not r:
                continue
            n += 1; f, a, b = r
            if isinstance(a, list):
                props += len(a)
            if a != b:
                dif += 1; print('DIFIERE', os.path.basename(f))
    print(f'programas con propiedades: {n}; propiedades: {props}; difieren: {dif}')

if __name__ == '__main__':
    {'arboles': arboles, 'propiedades': propiedades}[sys.argv[1] if len(sys.argv) > 1 else 'arboles']()
