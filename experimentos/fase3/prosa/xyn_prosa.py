"""Pynchon: una tercera superficie de Xyn, en prosa, para quien firma las reglas sin leer código.
Lee el árbol de un programa (el mismo que dan el español y el alemán) y escribe cada función como frases.
Es de una sola vía: de la prosa no se vuelve al programa.
Uso: python3 experimentos/fase3/prosa/xyn_prosa.py programa.xyn [funcion ...]"""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import xyn

OPS = {'<=': 'es a lo más', '<': 'es menor que', '>=': 'es al menos', '>': 'es mayor que', '==': 'es', '!=': 'no es',
       '+': 'más', '-': 'menos', '*': 'por', '/': 'entre', '++': 'seguido de', 'y': 'y', 'o': 'o'}
FUNCIONES = {'suma': 'la suma de', 'largo': 'cuántos hay en', 'techo': 'redondeado hacia arriba al entero',
             'piso': 'redondeado hacia abajo al entero', 'abs': 'el valor absoluto de', 'todas': 'se cumple para todos',
             'alguna': 'se cumple para alguno', 'promedio': 'el promedio de'}


def palabra(n):
    return n.replace('_', ' ')


def funcion_de(n):
    t = palabra(n)
    return t[:-3] if t.endswith(' de') else t


def de(antes, despues):
    # «de el» se contrae en «del»
    if despues.startswith('el '):
        return f'{antes[:-3]} del {despues[3:]}'
    return f'{antes} {despues}'


class Prosa:
    def __init__(self, decl):
        self.consts = {d[1]: d[3] for d in decl if d[0] == 'const'}

    def e(self, x):
        k = x[0]
        if k == 'num':
            return str(x[1])
        if k == 'str':
            return f'«{x[1]}»'
        if k == 'bool':
            return 'verdadero' if x[1] else 'falso'
        if k == 'var':
            if x[1] in self.consts:
                return self.e(self.consts[x[1]])
            return x[1]
        if k == 'campo':
            return de(f'{palabra(x[2])} de', self.e(x[1]))
        if k == 'bin':
            op, a, b = x[1], x[2], x[3]
            fuerte = op in ('*', '/')
            def lado(y, derecha):
                if y[0] == 'bin' and ((fuerte and y[1] in ('+', '-', '++')) or (op in ('+', '-') and y[1] in ('*', '/')) or (derecha and op in ('-', '/') and y[1] in ('+', '-', '*', '/'))
                                      or (op in ('y', 'o') and y[1] in ('y', 'o') and y[1] != op)):
                    return f'({self.e(y)})'
                return self.e(y)
            return f'{lado(a, False)} {OPS.get(op, op)} {lado(b, True)}'
        if k == 'no':
            return f'no ({self.e(x[1])})'
        if k == 'llamada':
            nombre, args = x[1], x[2]
            if nombre == 'max' and len(args) == 2:
                return f'el mayor entre {self.e(args[0])} y {self.e(args[1])}'
            if nombre == 'min' and len(args) == 2:
                return f'el menor entre {self.e(args[0])} y {self.e(args[1])}'
            if nombre in ('techo', 'piso'):
                return f'{self.paren(args[0])} {FUNCIONES[nombre]}'
            if nombre in FUNCIONES:
                return f'{FUNCIONES[nombre]} {", ".join(self.e(a) for a in args)}'
            return de(f'{funcion_de(nombre)} de', ', '.join(self.e(a) for a in args))
        if k == 'si':
            return f'si {self.e(x[1])}, {self.e(x[2])}; si no, {self.e(x[3])}'
        if k == 'bloque':
            return '; '.join(self.e(s) for s in x[1])
        if k == 'asigna':
            return f'llamemos {x[1]} a {self.e(x[2])}'
        if k == 'rec':
            art = 'una' if palabra(x[1]).lower().endswith('a') else 'un'
            return f'{art} {palabra(x[1]).lower()} con ' + ', '.join(f'{palabra(c)} igual a {self.e(v)}' for c, v in x[2])
        if k == 'comp':
            cuerpo, var, fuente, filtro = x[1], x[2], x[3], x[5] if len(x) > 5 else None
            t = f'{self.e(cuerpo)}, para cada {var} de {self.e(fuente)}'
            if filtro is not None:
                t += f' que cumple que {self.e(filtro)}'
            if len(x) > 7 and x[7]:
                t += ', ordenados por ' + ' y luego por '.join(self.e(c) for c in x[7])
            return f'[{t}]'
        if k == 'lista':
            return '[' + ', '.join(self.e(y) for y in x[1]) + ']'
        return repr(x)[:60]

    def paren(self, x):
        t = self.e(x)
        return f'({t})' if x[0] == 'bin' else t

    def regla(self, x, sangria=''):
        """Una decisión de varias ramas se escribe como una lista de casos."""
        if x[0] == 'bloque':
            pasos = [s for s in x[1]]
            lineas = [sangria + '- ' + self.e(s)[0].upper() + self.e(s)[1:] + '.' for s in pasos[:-1]]
            return lineas + self.regla(pasos[-1], sangria)
        if x[0] == 'si':
            casos, resto = [], x
            while resto[0] == 'si' or (resto[0] == 'bloque' and len(resto[1]) == 1 and resto[1][0][0] == 'si'):
                if resto[0] == 'bloque':
                    resto = resto[1][0]
                casos.append((resto[1], resto[2])); resto = resto[3]
            lineas = [f'{sangria}- Si {self.e(c)}: {self.e(v)}.' for c, v in casos]
            return lineas + [f'{sangria}- En otro caso: {self.e(resto)}.']
        return [f'{sangria}Da {self.e(x)}.']

    def funcion(self, d):
        _, nombre, params, ret, _ef, req, aseg, cuerpo = d[:8]
        quien = ', '.join(f'{p} ({palabra(xyn.nombre_tipo(t)).lower()})' for p, t in params)
        out = [f'**{funcion_de(nombre).capitalize()}** de {quien}:' if params else f'**{funcion_de(nombre).capitalize()}**:']
        if req is not None:
            out.append(f'- Solo vale si {self.e(req)}.')
        out += self.regla(cuerpo)
        if aseg is not None:
            out.append(f'- Promete que {self.e(aseg).replace("resultado", "lo que da")}.')
        return '\n'.join(out)


if __name__ == '__main__':
    src = open(sys.argv[1]).read()
    decl = xyn.P(xyn.tokenizar(src, 'es')).programa()
    p = Prosa(decl)
    quiero = sys.argv[2:]
    for d in decl:
        if d[0] == 'fn' and (not quiero or d[1] in quiero):
            print(p.funcion(d)); print()
