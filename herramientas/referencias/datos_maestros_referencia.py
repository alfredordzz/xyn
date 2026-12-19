"""Referencia en Python de la revisión de datos maestros, escrita aparte de la herramienta en Xyn.
Lee los datos de la especificación y aplica las siete reglas tal como están escritas."""
import ast, os, re

ESPEC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'especificaciones', 'datos_maestros.md')
SEV = {'Alta': 0, 'Media': 1, 'Baja': 2}


def leer():
    texto = open(ESPEC, encoding='utf-8').read()
    bloques = re.findall(r'```\n(.*?)```', texto, re.S)
    prov = [ast.literal_eval('[' + l + ']') for l in bloques[0].strip().split('\n')]
    mat = [ast.literal_eval('[' + l + ']') for l in bloques[1].strip().split('\n')]
    P = [dict(codigo=a, nombre=b, estado=c) for a, b, c in prov]
    M = [dict(clave=r[0], descripcion=r[1], unidad=r[2], proveedor=r[3], parte=r[4], precio=float(r[5]),
              entrega=float(r[6]), dueno=r[7], estado=r[8]) for r in mat]
    return P, M


def normalizar(t):
    return re.sub(' +', ' ', t.upper().strip(' '))


def hallazgos(P, M):
    H = []
    prov = {p['codigo']: p for p in P}
    def h(regla, clave, campo, otro, sev, dueno):
        H.append(dict(regla=regla, clave=clave, campo=campo, otro=otro, severidad=sev, dueno=dueno))
    dueno = lambda m: m['dueno'] if m['dueno'] != '' else 'Sin dueño'
    for m in M:
        for campo, nombre in [('descripcion', 'descripción'), ('unidad', 'unidad'), ('proveedor', 'proveedor'),
                              ('parte', 'parte del proveedor'), ('dueno', 'dueño')]:
            if m[campo] == '':
                h(1, m['clave'], nombre, '', 'Alta' if campo == 'proveedor' else 'Media', dueno(m))
        if m['precio'] == 0: h(1, m['clave'], 'precio', '', 'Alta', dueno(m))
        if m['entrega'] == 0: h(1, m['clave'], 'tiempo de entrega', '', 'Media', dueno(m))
        if m['proveedor'] != '' and m['proveedor'] not in prov: h(2, m['clave'], 'proveedor', '', 'Alta', dueno(m))
        if m['unidad'] != '' and m['unidad'] not in ('PZA', 'KG', 'M', 'LT'): h(5, m['clave'], 'unidad', '', 'Baja', dueno(m))
        if m['estado'] == 'Activo' and m['proveedor'] in prov and prov[m['proveedor']]['estado'] == 'Bloqueado':
            h(6, m['clave'], 'proveedor', '', 'Media', dueno(m))
    for i, a in enumerate(M):
        for b in M[i + 1:]:
            x, y = sorted([a, b], key=lambda m: m['clave'])
            seguro = a['proveedor'] != '' and a['parte'] != '' and a['proveedor'] == b['proveedor'] and a['parte'] == b['parte']
            if seguro:
                h(3, x['clave'], '', y['clave'], 'Alta', dueno(x))
            elif normalizar(a['descripcion']) != '' and normalizar(a['descripcion']) == normalizar(b['descripcion']):
                h(4, x['clave'], '', y['clave'], 'Media', dueno(x))
    for i, a in enumerate(P):
        for b in P[i + 1:]:
            if normalizar(a['nombre']) == normalizar(b['nombre']):
                x, y = sorted([a, b], key=lambda p: p['codigo'])
                h(7, x['codigo'], '', y['codigo'], 'Media', 'Compras')
    H.sort(key=lambda r: (SEV[r['severidad']], r['clave'], r['regla']))
    return H


def indice(M, H):
    con = {r['clave'] for r in H if r['regla'] <= 6} | {r['otro'] for r in H if r['regla'] in (3, 4)}
    return 100.0 * sum(1 for m in M if m['clave'] not in con) / len(M)


if __name__ == '__main__':
    P, M = leer()
    H = hallazgos(P, M)
    for r in H:
        print(r['severidad'], r['clave'], r['regla'], r['campo'], r['otro'], r['dueno'])
    print(len(H), 'hallazgos; índice', round(indice(M, H), 1))
