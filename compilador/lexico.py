"""Etapa 1, léxico: palabras clave en español y alemán, errores y tokens."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['CONTEXTUALES', 'ContratoRoto', 'EMPIEZA_OPERANDO', 'ErrorCompilacion', 'FALTA', 'LOCALES', 'Linea', 'Pos', 'XynError', 'leer_registro', 'tokenizar']

# ---------------------------------------------------------------- palabras clave
CANON = ['tipo', 'fn', 'efectos', 'requiere', 'asegura', 'segun', 'si', 'sino',
         'propiedad', 'para', 'todo', 'y', 'o', 'no', 'verdadero', 'falso',
         'ninguno', 'ok', 'error', 'resultado', 'Decimal', 'Texto', 'Bool',
         'Nada', 'Resultado', 'mostrar', 'texto', 'raiz', 'abs', 'escribe',
         'constante', 'con', 'min', 'max', 'acotar', 'Flotante', 'flotante', 'decimal',
         'anfitrion', 'en', 'Lista', 'largo', 'ultimos', 'rango', 'Figura', 'Rect', 'Circulo',
         'Letrero', 'Linea', 'inicio', 'actualizar', 'dibujar', 'modelo', 'evento',
         'suma', 'techo', 'piso', 'redondear', 'aplanar', 'Etiqueta', 'Caja', 'Zona',
         'textos_en', 'zonas_en', 'todas', 'alguna', 'entre', 'primeros', 'incluye', 'empieza_con', 'termina_con', 'por', 'menor_de', 'mayor_de', 'entonces', 'es',
         'mayusculas', 'palabras', 'juntar', 'cuando', 'buscar', 'casi_igual',
         'vale', 'dias', 'desde', 'al', 'aunque', 'vencido', 'Vigente', 'Vencido',
         'medido', 'reportado', 'supuesto', 'como', 'reloj', 'regreso']
ES = {w: w for w in CANON}
DE = {'tipo': 'typ', 'fn': 'fn', 'efectos': 'effekte', 'requiere': 'erfordert',
      'asegura': 'sichert', 'segun': 'gemäß', 'si': 'wenn', 'sino': 'sonst',
      'propiedad': 'eigenschaft', 'para': 'für', 'todo': 'alle', 'y': 'und',
      'o': 'oder', 'no': 'nicht', 'verdadero': 'wahr', 'falso': 'falsch',
      'ninguno': 'keine', 'ok': 'ok', 'error': 'fehler', 'resultado': 'ergebnis',
      'Decimal': 'Dezimal', 'Texto': 'Text', 'Bool': 'Wahrheit', 'Nada': 'Nichts',
      'Resultado': 'Ergebnis', 'mostrar': 'zeige', 'texto': 'text', 'raiz': 'wurzel',
      'abs': 'betrag', 'escribe': 'schreibt', 'constante': 'konstante', 'con': 'mit',
      'min': 'min', 'max': 'max', 'acotar': 'begrenze', 'Flotante': 'Gleitkomma',
      'flotante': 'gleitkomma', 'decimal': 'dezimal', 'anfitrion': 'gastgeber', 'en': 'in',
      'Lista': 'Liste', 'largo': 'länge', 'ultimos': 'letzte', 'rango': 'bereich', 'Figura': 'Figur',
      'Rect': 'Rechteck', 'Circulo': 'Kreis', 'Letrero': 'Schild', 'Linea': 'Linie',
      'inicio': 'start', 'actualizar': 'aktualisieren', 'dibujar': 'zeichnen', 'modelo': 'modell',
      'evento': 'ereignis', 'suma': 'summe', 'techo': 'aufrunden', 'piso': 'abrunden',
      'redondear': 'runde', 'aplanar': 'abflachen', 'Etiqueta': 'Beschriftung', 'Caja': 'Kasten', 'Zona': 'Zone',
      'textos_en': 'texte_in', 'zonas_en': 'zonen_in',
      'todas': 'jede', 'alguna': 'irgendeine', 'entre': 'zwischen',
      'primeros': 'erste', 'incluye': 'enthält', 'empieza_con': 'beginnt_mit', 'termina_con': 'endet_mit',
      'por': 'nach', 'menor_de': 'kleinstes_von', 'mayor_de': 'größtes_von', 'entonces': 'dann', 'es': 'ist',
      'mayusculas': 'großbuchstaben', 'palabras': 'wörter', 'juntar': 'verbinde', 'cuando': 'falls', 'buscar': 'suche', 'casi_igual': 'fast_gleich',
      'vale': 'gilt', 'dias': 'tage', 'desde': 'ab', 'al': 'am', 'aunque': 'obwohl', 'vencido': 'abgelaufen', 'Vigente': 'Gueltig', 'Vencido': 'Abgelaufen',
      'medido': 'gemessen', 'reportado': 'gemeldet', 'supuesto': 'angenommen', 'como': 'als', 'reloj': 'uhr', 'regreso': 'rückkehr'}
LOCALES = {'es': ES, 'de': DE}
KEYWORDS = {'tipo', 'fn', 'efectos', 'requiere', 'asegura', 'segun', 'si', 'sino',
            'propiedad', 'para', 'todo', 'y', 'o', 'no', 'verdadero', 'falso',
            'ninguno', 'ok', 'error', 'constante', 'con', 'anfitrion', 'en'}


# Palabras clave contextuales (versión 8): valen como nombres donde se espera un nombre.
CONTEXTUALES = {'o', 'y', 'si', 'no'}
EMPIEZA_OPERANDO = {'name', 'num', 'str'}


class XynError(Exception):
    pass

class ErrorCompilacion(XynError):
    pass


class Linea(int):
    """El número de renglón de un token, que además recuerda sus columnas (desde, hasta).
    Se compara y se imprime como el número: los árboles y los mensajes no cambian; los diagnósticos usan las columnas."""
    def __new__(cls, n, desde=None, hasta=None):
        x = int.__new__(cls, n); x.desde, x.hasta = desde, hasta; return x
    def __reduce__(self):
        return (Linea, (int(self), self.desde, self.hasta))


class _Falta:
    """El valor de un dato que falta: no es un cero ni un texto vacío. Solo cabe en un campo marcado «o falta»."""
    def __repr__(self):
        return 'Falta'
    __str__ = __repr__
    def __reduce__(self):
        return (_falta, ())

def _falta():
    return FALTA

FALTA = _Falta()


class Pos(str):
    """El texto de un número escrito, que recuerda su renglón y sus columnas (con la unidad, si la lleva)."""
    def __new__(cls, v, linea, desde, hasta):
        x = str.__new__(cls, v); x.linea, x.desde, x.hasta = linea, desde, hasta; return x
    def __reduce__(self):
        return (Pos, (str(self), self.linea, self.desde, self.hasta))

class ContratoRoto(XynError):
    pass


# ---------------------------------------------------------------- léxico
TOKEN_RE = re.compile(r'''
    (?P<num>\d+(\.\d+)?)
  | (?P<str>"[^"\n]*")
  | (?P<op>\+\+|->|==|!=|<=|>=|\|>|[-+*/<>=(),:\[\]|?{}.])
  | (?P<name>[^\W\d]\w*)
  | (?P<ws>[ \t]+)
  | (?P<bad>.)
''', re.X)


def leer_registro(fuente):
    m = re.match(r'\s*#\s*(registro|register)\s*:\s*(\w+)', fuente)
    if not m:
        return 'exploracion'
    r = m.group(2)
    return {'produktion': 'produccion', 'erkundung': 'exploracion'}.get(r, r)


OPS_QUE_SIGUEN = {'++', '+', '-', '*', '/', '==', '!=', '<', '>', '<=', '>='}


def tokenizar(fuente, locale='es'):
    inv = {v: k for k, v in LOCALES[locale].items()}
    toks, pila = [], [0]
    abiertos = []                      # paréntesis, corchetes y llaves sin cerrar: la línea sigue abajo
    colgada = False                    # la línea anterior terminó en un operador
    for n, linea in enumerate(fuente.split('\n'), 1):
        sin_com = re.sub(r'#.*$', '', linea) if '"' not in linea else _quitar_comentario(linea)
        if not sin_com.strip():
            continue
        ind = len(sin_com) - len(sin_com.lstrip(' '))
        if not abiertos and not colgada:   # en una continuación la sangría no cuenta
            if ind > pila[-1]:
                pila.append(ind); toks.append(('INDENT', None, n))
            while ind < pila[-1]:
                pila.pop(); toks.append(('DEDENT', None, n))
            if ind != pila[-1]:
                raise ErrorCompilacion(f'línea {n}: sangría inconsistente')
        for m in TOKEN_RE.finditer(sin_com.strip()):
            k = m.lastgroup
            v = m.group()
            if k == 'ws':
                continue
            if k == 'bad':
                raise ErrorCompilacion(f'línea {n}: carácter inesperado {v!r}')
            if k == 'op' and v in ')]}' and toks and toks[-1][:2] == ('op', ','):
                toks.pop()                 # coma final: [a, b,] es [a, b]
            if k == 'op' and v in '([{':
                abiertos.append((v, n))
            elif k == 'op' and v in ')]}':
                if not abiertos or '([{'[')]}'.index(v)] != abiertos[-1][0]:
                    raise ErrorCompilacion(f'línea {n}: «{v}» no cierra nada abierto' if not abiertos else f'línea {n}: «{v}» cierra el «{abiertos[-1][0]}» de la línea {abiertos[-1][1]}, que necesita «{")]}"["([{".index(abiertos[-1][0])]}»')
                abiertos.pop()
            if k == 'name':
                v = inv.get(v, v)          # a la forma canónica
                k = 'kw' if v in KEYWORDS else 'name'
            toks.append((k, v, Linea(n, ind + m.start(), ind + m.end()), (ind + m.start(), ind + m.end())))
        ultimo = toks[-1] if toks else None
        colgada = ultimo is not None and ultimo[0] == 'op' and (ultimo[1] in OPS_QUE_SIGUEN or ultimo[1] == ',') and ultimo[2] == n
        # «y» y «o» al final también siguen, si hacen de operador: hay algo antes en la línea y no es «.», «->» ni «=»
        # (así «j.pelota.y», «-> o» o una línea con solo «o» no siguen). Regla probada en experimentos/fase2/hofstadter.
        if ultimo is not None and ultimo[2] == n and ultimo[0] == 'kw' and ultimo[1] in ('y', 'o') and len(toks) > 1:
            previo = toks[-2]
            if previo[2] == n and previo[0] not in ('NL', 'INDENT', 'DEDENT') and previo[1] not in ('.', '->', '='):
                colgada = True
        if not abiertos and not colgada:   # termina en un operador: la expresión sigue abajo
            toks.append(('NL', None, n))
    if colgada:
        raise ErrorCompilacion(f'línea {ultimo[2]}: la línea termina en «{ultimo[1]}» y no sigue nada')
    if abiertos:
        v, n = abiertos[-1]
        raise ErrorCompilacion(f'línea {n}: «{v}» se abre y nunca se cierra')
    while len(pila) > 1:
        pila.pop(); toks.append(('DEDENT', None, 0))
    toks.append(('EOF', None, 0))
    return toks


def _quitar_comentario(linea):
    dentro = False
    for i, ch in enumerate(linea):
        if ch == '"':
            dentro = not dentro
        elif ch == '#' and not dentro:
            return linea[:i]
    return linea
