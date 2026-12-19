"""Referencia en Python del punto de reorden, escrita aparte de los programas en Xyn."""
import ast, math, os, re
ESPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'especificacion', 'punto_de_reorden.md')
CAMPOS = ['clave', 'descripcion', 'inventario', 'transito', 'demanda', 'entrega', 'seguridad', 'lote', 'precio']

def leer():
    bloque = re.findall(r'```\n(.*?)```', open(ESPEC, encoding='utf-8').read(), re.S)[0]
    return [dict(zip(CAMPOS, [r[0], r[1]] + [float(x) for x in r[2:]])) for r in (ast.literal_eval('[' + l + ']') for l in bloque.strip().split('\n'))]

posicion = lambda m: m['inventario'] + m['transito']
reorden = lambda m: m['demanda'] * (m['entrega'] + m['seguridad'])
maximo = lambda m: reorden(m) + m['demanda'] * 30
cobertura = lambda m: 999.0 if m['demanda'] == 0 else posicion(m) / m['demanda']

def estado(m):
    if m['demanda'] == 0: return 'Bien'
    if posicion(m) <= reorden(m): return 'Pedir ya'
    if posicion(m) <= reorden(m) + m['demanda'] * 7: return 'Vigilar'
    return 'Bien'

def cantidad(m):
    if estado(m) != 'Pedir ya': return 0.0
    return math.ceil((maximo(m) - posicion(m)) / m['lote']) * m['lote']

def revision(ms):
    filas = [dict(clave=m['clave'], estado=estado(m), cobertura=cobertura(m), cantidad=cantidad(m), valor=cantidad(m) * m['precio']) for m in ms]
    return sorted(filas, key=lambda f: (f['cobertura'], f['clave']))

def resumen(ms):
    e = [estado(m) for m in ms]
    return dict(pedir=e.count('Pedir ya'), vigilar=e.count('Vigilar'), bien=e.count('Bien'), valor_total=sum(cantidad(m) * m['precio'] for m in ms))

if __name__ == '__main__':
    ms = leer()
    for f in revision(ms): print(f)
    print(resumen(ms))
