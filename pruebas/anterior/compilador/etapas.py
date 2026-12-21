"""El compilador completo: une las etapas; también traduce entre idiomas."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .herramientas import PRELUDIO
from .interprete import Interprete
from .lexico import CABECERA, CONTEXTUALES, ErrorCompilacion, LOCALES, Linea, NOMBRE_IDIOMA, leer_registro, tokenizar
from .sintaxis import P
from .tipos import Verificador, leer_numeros
from .unidades import u_norm

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['compilar', 'traducir', 'ultimos_avisos']


ULTIMOS_AVISOS = []


def ultimos_avisos():
    """Los avisos del último programa que compiló: (texto, columnas) por cada uno."""
    return list(ULTIMOS_AVISOS)


def compilar(fuente, locale='es'):
    registro = leer_registro(fuente)
    numeros = leer_numeros(fuente)
    num = 'Flotante' if numeros == 'flotante' else 'Decimal'
    analizador = P(tokenizar(fuente, locale))
    try:
        modulo = analizador.programa()
    except ErrorCompilacion as e:
        # un error de sintaxis casi siempre está en el token donde se detuvo el analizador: se marcan sus columnas
        if not getattr(e, 'columnas', None):
            try:
                tk = analizador.ver()
                m = re.match(r'línea (\d+):', str(e))
                if m and isinstance(tk[2], Linea) and tk[2].desde is not None and int(tk[2]) == int(m.group(1)):
                    e.columnas = [(tk[2].desde, tk[2].hasta)]
            except Exception:
                pass
        raise
    # Una Zona lleva un valor del tipo de evento que el módulo declara en su frontera:
    # el anfitrión lo devuelve tal cual cuando hay un clic, sin saber qué significa.
    ev = next((dict(d[1]).get('evento') for d in modulo if d[0] == 'anfitrion'), None)
    evento = ev[0] if ev and len(ev) == 1 else 'Texto'
    texto_preludio = PRELUDIO.replace('N,', num + ',').replace('N)', num + ')').replace('EVENTO', evento)
    preludio = P(tokenizar(texto_preludio, 'es')).programa()
    decl = [('numeros', numeros)] + preludio + modulo
    v = Verificador(decl, registro)
    revisadas = v.verificar(decl)
    # los avisos de un programa que sí compila: «xync revisar» y el verificador los muestran
    global ULTIMOS_AVISOS
    ULTIMOS_AVISOS = getattr(v, 'avisos', [])
    resueltas = getattr(v, 'conversiones_resueltas', {})
    if resueltas:
        # «x como s» con varias conversiones posibles: ya se sabe de qué unidad viene; se vuelve una multiplicación
        def reescribe(e):
            if isinstance(e, tuple):
                if e[:1] == ('convierte',) and id(e) in resueltas:
                    f, desde = resueltas[id(e)]
                    return ('bin', '*', reescribe(e[1]), ('num', repr(f), u_norm([e[2]], [desde])), e[3])
                return tuple(reescribe(x) for x in e)
            if isinstance(e, list):
                return [reescribe(x) for x in e]
            return e
        decl = [reescribe(d) for d in decl]
    return decl, registro, revisadas


def ejecutar(decl, principal='principal'):
    salida = []
    Interprete(decl, salida).llamar(principal, [])
    return salida


def traducir(fuente, de='es', a='de'):
    """Traduce sobre el árbol: solo cambia las palabras que el analizador leyó como palabras clave
    o como nombres del lenguaje, y las de la cabecera. Una palabra clave usada como nombre (una variable «o»)
    se conserva. Si un nombre del programa es una palabra del idioma de destino, la traducción diría otra cosa:
    no se hace, y el error dice cuáles son. Al final vuelve a leer lo que escribió y compara los dos árboles."""
    toks = tokenizar(fuente, de)
    p = P(toks)
    arbol = p.programa()
    destino = LOCALES[a]
    del_destino = {v: k for k, v in destino.items()}
    lineas = fuente.split('\n')
    cambios, choques = {}, {}
    for idx, tk in enumerate(toks):
        if len(tk) < 4 or tk[0] not in ('kw', 'name'):
            continue
        if idx in p.ctx:
            # «y» como nombre se queda «y» en todos los idiomas (una coordenada no se vuelve «and»); un campo que se
            # llama como otra palabra clave («segun») cambia con ella, y al leerlo es el mismo nombre
            cambios.setdefault(tk[2], []).append((tk[3][0], tk[3][1], tk[1] if tk[1] in CONTEXTUALES else destino[tk[1]]))
            continue
        nuevo = destino.get(tk[1])
        if nuevo is None or (de != 'es' and tk[0] == 'name' and tk[1] in CONTEXTUALES):
            if del_destino.get(tk[1], tk[1]) != tk[1]:
                choques.setdefault(tk[1], int(tk[2]))
            continue
        cambios.setdefault(tk[2], []).append((tk[3][0], tk[3][1], nuevo))
    if choques:
        raise ErrorCompilacion('\n'.join(
            f'línea {n}: «{v}» es un nombre de este programa, y en {NOMBRE_IDIOMA[a]} es una palabra de Xyn («{del_destino[v]}» en español): '
            f'cámbiale el nombre antes de traducir' for v, n in sorted(choques.items(), key=lambda x: x[1])))
    for n, cs in cambios.items():
        linea = lineas[n - 1]
        for c0, c1, nuevo in sorted(cs, reverse=True):
            linea = linea[:c0] + nuevo + linea[c1:]
        lineas[n - 1] = linea
    inv = {v: k for k, v in LOCALES[de].items()}
    for i, l in enumerate(lineas[:30]):
        m = re.match(r'(\s*#\s*)([^\W\d]\w*)(\s*:\s*)(.*)$', l)
        clave = next((c for c in ('registro', 'numeros', 'pruebas') if m and m.group(2) == CABECERA[de][c]), None)
        if clave == 'pruebas':
            valor = re.sub(r'[^\W\d]\w*', lambda x: destino[inv[x.group()]] if x.group() in inv and inv[x.group()] not in CONTEXTUALES else x.group(), m.group(4))
        elif clave:
            v_inv = {v: k for k, v in CABECERA[de].items()}
            valor = re.sub(r'^\w+', lambda x: CABECERA[a].get(v_inv.get(x.group(), ''), x.group()), m.group(4))
        if clave:
            lineas[i] = m.group(1) + CABECERA[a][clave] + m.group(3) + valor
    salida = '\n'.join(lineas)
    try:
        relectura = P(tokenizar(salida, a)).programa()
    except ErrorCompilacion:
        # «no» puede ser el nombre de una función en inglés, pero en español no se puede leer ahí
        cortas = {tk[1]: int(tk[2]) for tk in reversed(toks) if tk[0] == 'name' and tk[1] in CONTEXTUALES}
        if not cortas:
            raise
        raise ErrorCompilacion('\n'.join(
            f'línea {n}: «{v}» es un nombre de este programa, y en {NOMBRE_IDIOMA[a]} es una palabra de Xyn: cámbiale el nombre antes de traducir'
            for v, n in sorted(cortas.items(), key=lambda x: x[1])))
    if relectura != arbol:
        raise ErrorCompilacion(f'la traducción a {NOMBRE_IDIOMA[a]} no da el mismo árbol: es un error del traductor')
    return salida
