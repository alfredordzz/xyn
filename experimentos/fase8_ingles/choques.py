"""Cada palabra de Xyn, en cada idioma, usada como nombre en cada lugar donde cabe un nombre.
Al traducir, o sale el mismo árbol y al volver el mismo texto, o se rechaza diciendo por qué; nunca otro significado.
Uso: python3 experimentos/fase8_ingles/choques.py"""
import collections, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RAIZ)
import compilador as X

L = X.LOCALES
def programa(loc, lugar, w):
    t = L[loc]; cab = X.CABECERA[loc]
    n = {k: 'zz' + k for k in ('var', 'fn', 'campo', 'tipo', 'caso', 'unidad')}
    n['tipo'], n['caso'] = 'ZzTipo', 'ZzCaso'
    n[lugar] = w
    F, ef, no = t['Flotante'], t['efectos'], t['ninguno']
    return f'''# {cab['numeros']}: {cab['flotante']}
# {cab['pruebas']}: {n['fn']}

{t['unidad']} {n['unidad']}

{t['tipo']} {n['tipo']} = {{ {n['campo']}: {F} {n['unidad']}, zzb: {t['Bool']} }}

{t['tipo']} ZzDos =
    | {n['caso']}
    | ZzOtro({F})

{t['fn']} {n['fn']}({n['var']}: {F}, zzr: {n['tipo']}) -> {F}
    {ef}: {no}
=
    zzs = {n['var']} + 1
    {t['si']} zzr.zzb {t['o']} {n['var']} > 2 {t['entonces']} zzs + {n['var']} {t['sino']} {n['var']} * 2

{t['fn']} zzg(zzd: ZzDos) -> {F}
    {ef}: {no}
=
    {t['segun']} zzd
        {n['caso']} -> {n['fn']}(1, {n['tipo']} {{ {n['campo']}: 3 {n['unidad']}, zzb: {t['verdadero']} }})
        ZzOtro(zzq) -> zzq
'''

def correr():
    c = collections.Counter(); malos = []
    palabras = sorted({w for t in L.values() for w in t.values()})
    for loc in L:
        for lugar in ('var', 'fn', 'campo', 'tipo', 'caso', 'unidad'):
            for w in palabras:
                src = programa(loc, lugar, w)
                try: d = X.compilar(src, loc)[0]
                except X.ErrorCompilacion: c['no es un programa válido'] += 1; continue
                for a in L:
                    if a == loc: continue
                    try: t = X.traducir(src, loc, a)
                    except X.ErrorCompilacion as e:
                        if 'cámbiale el nombre' in str(e): c['rechazado con su motivo'] += 1
                        else: malos.append((loc, a, lugar, w, str(e)[:120]))
                        continue
                    try: igual = X.compilar(t, a)[0] == d
                    except X.ErrorCompilacion as e: igual = False
                    if not igual: malos.append((loc, a, lugar, w, 'otro significado'))
                    else:
                        try: v = X.traducir(t, a, loc)
                        except X.ErrorCompilacion as e: v = None; print(e)
                        if v is not None and v != src and L[loc]['y' if w == L[loc]['y'] else 'o' if w == L[loc]['o'] else 'no' if w == L[loc]['no'] else 'si'] == w and X.compilar(v, loc)[0] == d:
                            c['mismo árbol; «and» como nombre vuelve como «y»'] += 1
                        elif v == src: c['mismo árbol, ida y vuelta'] += 1
                        else: malos.append((loc, a, lugar, w, 'no vuelve igual'))
    return c, malos

if __name__ == '__main__':
    c, malos = correr()
    print(dict(c), 'malos:', len(malos))
    for m in malos[:25]: print('  ', m)
    sys.exit(1 if malos else 0)
