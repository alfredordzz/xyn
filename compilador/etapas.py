"""El compilador completo: une las etapas; también traduce entre idiomas."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .herramientas import PRELUDIO
from .interprete import Interprete
from .lexico import ErrorCompilacion, LOCALES, Linea, leer_registro, tokenizar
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
    o como nombres del lenguaje. Una palabra clave usada como nombre (una variable «o») se conserva."""
    toks = tokenizar(fuente, de)
    p = P(toks)
    p.programa()
    destino = LOCALES[a]
    lineas = fuente.split('\n')
    cambios = {}
    for idx, tk in enumerate(toks):
        if len(tk) < 4 or tk[0] not in ('kw', 'name') or idx in p.ctx:
            continue
        nuevo = destino.get(tk[1])
        if nuevo is None:
            continue
        cambios.setdefault(tk[2], []).append((tk[3][0], tk[3][1], nuevo))
    for n, cs in cambios.items():
        linea = lineas[n - 1]
        for c0, c1, nuevo in sorted(cs, reverse=True):
            linea = linea[:c0] + nuevo + linea[c1:]
        lineas[n - 1] = linea
    salida = '\n'.join(lineas)
    m = re.match(r'(\s*#\s*)(registro|register)(\s*:\s*)(\w+)', salida)
    if m:
        reg = {'es': {'produccion': 'produccion', 'exploracion': 'exploracion', 'produktion': 'produccion', 'erkundung': 'exploracion'},
               'de': {'produccion': 'produktion', 'exploracion': 'erkundung', 'produktion': 'produktion', 'erkundung': 'erkundung'}}[a]
        salida = m.group(1) + ('registro' if a == 'es' else 'register') + m.group(3) + reg.get(m.group(4), m.group(4)) + salida[m.end():]
    return salida


def traducir_texto(fuente, de='es', a='de'):
    """Cambia solo las palabras clave y los nombres del lenguaje; el árbol no cambia."""
    src_inv = {v: k for k, v in LOCALES[de].items()}
    destino = LOCALES[a]
    lineas = []
    for linea in fuente.split('\n'):
        partes = re.split(r'("[^"\n]*"|#.*$)', linea)
        nuevas = []
        for p in partes:
            if p.startswith('"') or p.startswith('#'):
                if p.startswith('#') and 'registro' in p:
                    p = p.replace('registro', 'register').replace('produccion', 'produktion').replace('exploracion', 'erkundung')
                nuevas.append(p)
            else:
                nuevas.append(re.sub(r'[^\W\d]\w*', lambda m: destino.get(src_inv.get(m.group(), ''), m.group()), p))
        lineas.append(''.join(nuevas))
    return '\n'.join(lineas)
