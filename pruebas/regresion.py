"""Regresión de una edición de Xyn contra la anterior, sobre el corpus y las cuatro herramientas.

    python3 regresion.py arboles       todo programa válido antes debe dar el mismo árbol ahora
    python3 regresion.py rechazos      qué programas de experimentos/ se rechazaban y ahora se aceptan, y al revés
    python3 regresion.py propiedades   toda propiedad debe dar el mismo resultado (200 casos cada una), en el intérprete
    python3 regresion.py js            lo mismo, sobre el JavaScript que corre en la página; mucho más rápido.
                                       Un programa cuyo JavaScript no cambió no se vuelve a correr;
                                       con --todo se corren todos.

La regresión en JavaScript usa también pruebas/anterior/xyn_js.py, la copia del traductor, si existe.

La versión anterior es la carpeta pruebas/anterior/compilador/ (desde la edición 9.39, el compilador
vive en compilador/, una etapa por archivo), o, si no existe, pruebas/anterior/xyn_anterior.py.
Antes de cambiar el lenguaje, copia compilador/ en pruebas/anterior/compilador/ y prototipo/xyn_js.py en pruebas/anterior/."""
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

def idioma_de(f):
    return next((l for l in ('de', 'en') if f.endswith(f'_{l}.xyn')), 'es')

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
        src = open(f).read(); loc = idioma_de(f)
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

def rechazos():
    # los intentos de engañar al compilador viven en experimentos/: un cambio que afloja una regla se ve aquí
    ANT = cargar(ANTERIOR, 'xyn_anterior'); NUE = cargar(NUEVO, 'xyn_nuevo')
    def acepta(M, src, loc):
        try:
            M.compilar(src, loc); return True
        except Exception:
            return False
    fs = sorted(glob.glob(os.path.join(RAIZ, 'experimentos', '**', '*.xyn'), recursive=True)); aflojan = aprietan = rechazados = 0
    for f in fs:
        src = open(f).read(); a, b = (acepta(M, src, idioma_de(f)) for M in (ANT, NUE)); rechazados += not a
        if a != b:
            aflojan += b; aprietan += a; print('AHORA SE ACEPTA' if b else 'AHORA SE RECHAZA', os.path.relpath(f, RAIZ))
    print(f'programas: {len(fs)}; rechazados antes: {rechazados}; ahora se aceptan: {aflojan}; ahora se rechazan: {aprietan}')

_cargados = {}

def una(f):
    # cada proceso carga las dos versiones una sola vez, no una por programa
    if not _cargados:
        _cargados['a'] = cargar(ANTERIOR, 'xa'); _cargados['n'] = cargar(NUEVO, 'xn')
    ANT, NUE = _cargados['a'], _cargados['n']
    src = open(f).read(); loc = idioma_de(f)
    try:
        d = ANT.compilar(src, loc)[0]
    except Exception:
        return None
    if not any(x[0] == 'propiedad' for x in d):
        return None
    def correr(M, d):
        try:
            return [(t, fl is not None) for t, n, fl in M.probar_propiedades(d, casos=200)]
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

TRADUCTOR = os.path.join(RAIZ, 'prototipo', 'xyn_js.py')
TRADUCTOR_ANTERIOR = os.path.join(RAIZ, 'pruebas', 'anterior', 'xyn_js.py')
TODO = '--todo' in sys.argv

def traductor(ruta, M, nombre):
    # el traductor hace «import xyn»: se carga viendo el compilador de su misma versión
    previo = sys.modules.get('xyn'); sys.modules['xyn'] = M
    try:
        return cargar(ruta, nombre)
    finally:
        if previo is None:
            sys.modules.pop('xyn', None)
        else:
            sys.modules['xyn'] = previo

def una_js(f):
    if not _cargados:
        sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
        import verificar_js
        _cargados['v'] = verificar_js
        _cargados['a'] = cargar(ANTERIOR, 'xa'); _cargados['n'] = cargar(NUEVO, 'xn')
        _cargados['ja'] = traductor(TRADUCTOR_ANTERIOR if os.path.exists(TRADUCTOR_ANTERIOR) else TRADUCTOR, _cargados['a'], 'ja')
        _cargados['jn'] = traductor(TRADUCTOR, _cargados['n'], 'jn')
    V, ANT, NUE, JA, JN = (_cargados[k] for k in ('v', 'a', 'n', 'ja', 'jn'))
    src = open(f).read(); loc = idioma_de(f)
    try:
        da = ANT.compilar(src, loc)[0]
    except Exception:
        return None
    if not any(x[0] == 'propiedad' for x in da):
        return None
    try:
        dn = NUE.compilar(src, loc)[0]
    except Exception as e:
        return f, 'roto', str(e)[:80]
    try:
        # los programas con números Decimal no corren en la página; aquí se traducen con flotantes,
        # porque solo se comparan dos traducciones entre sí
        ja, jn = JA.compilar_js(da, propiedades=True, forzar_flotante=True), JN.compilar_js(dn, propiedades=True, forzar_flotante=True)
    except Exception as e:
        return f, 'roto', 'traducción: ' + str(e)[:80]
    if ja == jn and not TODO:
        return f, 'igual', sum(1 for x in da if x[0] == 'propiedad')
    def correr(M, J, d):
        try:
            props, res, _, _ = V.correr_en_node(d, casos=200, trabajos=1, M=M, J=J, forzar_flotante=True)
            return [(p[1], r['falla'] is None) for p, r in zip(props, res['resultados'])]
        except Exception as e:
            return ('err', str(e)[:80])
    a, b = correr(ANT, JA, da), correr(NUE, JN, dn)
    if isinstance(a, tuple) or isinstance(b, tuple):
        return f, 'error', f'anterior: {a[1] if isinstance(a, tuple) else "bien"}; nueva: {b[1] if isinstance(b, tuple) else "bien"}'
    return f, ('mismo' if a == b else 'difiere'), (len(a) if isinstance(a, list) else 0)

def js():
    import time
    t = time.time(); cuenta = {'igual': 0, 'mismo': 0, 'difiere': 0, 'roto': 0, 'error': 0}; props = 0
    with mp.Pool(os.cpu_count() or 2) as p:
        for r in p.imap_unordered(una_js, programas(FUERA_PROPIEDADES)):
            if not r:
                continue
            f, que, x = r; cuenta[que] += 1
            if que in ('difiere', 'roto', 'error'):
                print(que.upper(), os.path.basename(f), x if que != 'difiere' else '')
            else:
                props += x
    print(f"programas con propiedades: {sum(cuenta.values())}; mismo JavaScript (no se corren): {cuenta['igual']}; "
          f"corridos con el mismo resultado: {cuenta['mismo']}; difieren: {cuenta['difiere']}; ya no compilan: {cuenta['roto']}; no corren en Node: {cuenta['error']}; "
          f"propiedades: {props}; {time.time() - t:.0f} s")

if __name__ == '__main__':
    {'arboles': arboles, 'rechazos': rechazos, 'propiedades': propiedades, 'js': js}[next((a for a in sys.argv[1:] if not a.startswith('--')), 'arboles')]()
