"""Compara los dos lectores de una entrada, el de compilador/entrada.py y el de prototipo/entrada.js, con archivos sucios.

    python3 scripts/comparar_entrada.py [cuantos] [semilla]

Cada archivo sale al azar: separadores, comillas, decimales con punto y con coma, unidades en el encabezado, celdas de
más o de menos, claves repetidas, errores de Excel, letras perdidas y espacios raros. Los dos tienen que dar las mismas
filas, los mismos rechazos y las mismas columnas sin usar."""
import json, os, random, re, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import compilador as X
sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
from xyn_js import CLAVE_JS

ESQUEMAS = {
    'tabla': '''# registro: produccion
# numeros: flotante
unidad pesos, dias, ud
unidad semanas = 7 dias
tipo Fila = { clave: Texto, nombre: Texto, nota: Texto o falta, tipo_f: Texto, precio: Flotante pesos/ud reportado o falta, plazo: Flotante dias reportado, veces: Flotante supuesto }
tipo Malo = { r: Flotante, c: Texto, v: Texto, m: Texto }
tipo Ev = 
    | Cargar(Lista[Fila], Lista[Malo])
tipo Mundo = { filas: Lista[Fila], malos: Lista[Malo] }
anfitrion
    modelo: Mundo
    evento: Ev
    inicio: ini
    actualizar: act
    dibujar: dib
entrada leer: Cargar
    clave: "Clave", "Material" unica
    nombre: "Descripción" o ""
    nota: "Nota"
    tipo_f: "Tipo" es "A" | "B b" o ""
    precio: "Precio" en pesos/ud entre 0 y 5000 pesos/ud
    plazo: "Plazo" en semanas
    veces: "Veces" entre -3 y 2000.5
fn ini() -> Mundo
    efectos: ninguno
=
    Mundo { filas: [], malos: [] }
fn act(m: Mundo, e: Ev) -> Mundo
    efectos: ninguno
=
    segun e
        Cargar(fs, ms) -> Mundo { filas: fs, malos: ms }
fn dib(m: Mundo) -> Lista[Figura]
    efectos: ninguno
=
    []
propiedad "semana"
    (1 semanas como dias) == 7 dias
''',
    'conteos': '''# registro: produccion
# numeros: flotante
unidad pz entera, dias
unidad docenas = 12 pz
fecha 1 es "2026-12-21"
tipo Fila = { parte: Texto, lote: Texto, hay: Flotante pz medido vale 10 dias desde contado, extra: Flotante pz supuesto o falta, contado: Flotante fecha, llega: Flotante fecha o falta }
tipo Malo = { r: Flotante, c: Texto, v: Texto, m: Texto }
tipo Ev =
    | Cargar(Lista[Fila], Lista[Malo])
tipo Mundo = { filas: Lista[Fila], malos: Lista[Malo], hoy: Flotante fecha reloj }
anfitrion
    modelo: Mundo
    evento: Ev
    inicio: ini
    actualizar: act
    dibujar: dib
    cuenta: Cargar
entrada leer: Cargar
    parte: "Parte" unica con lote
    lote: "Lote"
    hay: "Hay" en pz como medido
    extra: "Extra" en docenas
    contado: "Contado" en fecha
    llega: "Llega" en fecha entre -3000 fecha y 300 fecha
fn ini() -> Mundo
    efectos: ninguno
=
    Mundo { filas: [], malos: [], hoy: 1 }
fn act(m: Mundo, e: Ev) -> Mundo
    efectos: cuenta
=
    segun e
        Cargar(fs, ms) -> m con { filas: fs, malos: ms }
fn dib(m: Mundo) -> Lista[Figura]
    efectos: ninguno
=
    []
propiedad "docena"
    (1 docenas como pz) == 12 pz
'''}
MESES = 'enero feb. marzo abr mayo Juni Juli AUG sept okt november Dez dezember märz mai january jan ene mär foo sepx'.split()


def archivo_fechas(r):
    limpio, estilo = r.random() < 0.6, r.choice([0, 1, 2, 3, 4, 5, 6, 7, 0, 11])
    def fecha():
        a, m, d = r.choice([2026, 2026, 2026, 2025, 2027, 2024, 1899, 2101]) if not limpio else r.choice([2026, 2026, 2025]), r.randint(1, 12), r.randint(1, 28)
        if not limpio and r.random() < 0.3: m, d = r.randint(0, 14), r.randint(0, 32)
        e = estilo if limpio and r.random() < 0.95 else r.randint(0, 15)
        t = ['%04d-%02d-%02d' % (a, m, d), '%02d/%02d/%04d' % (d, m, a), '%d/%d/%d' % (m, d, a), '%02d.%02d.%04d' % (d, m, a),
             '%d %s %d' % (d, r.choice(MESES), a), '%s %d, %d' % (r.choice(MESES), d, a), '%d-%d-%d' % (d, m, a), '%d de %s de %d' % (d, r.choice(MESES), a),
             '%04d%02d%02d' % (a, m, d), '%02d/%02d/%02d' % (d, m, a % 100), '%d-%s-%02d' % (d, r.choice(MESES), a % 100), str(r.randint(45000, 47000)),
             '%04d/%d/%d' % (a, m, d), '%d/%d-%d' % (d, m, a), r.choice(['', ' ', 'hoy', '-', '#N/A', '2026-12', '12/2026', '46377,5', '\ufffd', '######', '22.12', '٢٠٢٦-12-01', 'x']),
             r.choice(['%04d.%02d.%02d' % (a, m, d), '%d. %s %d' % (d, r.choice(MESES), a), '%d-%d-%d' % (a, m, d)])][e]
        if r.random() < 0.1: t += r.choice([' 00:00:00', 'T00:00', ' 0:00', ' 12:30 p. m.', ' 12:30 PM', ' 00:00:00.000', ' ', '\u00a0', ' x', 'T00:00:00Z'])
        return t
    sep = r.choice('\t;,')
    enc = ['Parte', 'Lote', r.choice(['Hay', 'Hay (pz)']), r.choice(['Contado'] * 5 + ['Contado (dd/mm/aaaa)', 'Contado (mm/dd/yyyy)', 'Contado (yyyy-mm-dd)', 'contado [TT.MM.JJJJ]', 'Contado (dia)', 'Contado (d-m-aaaa)']), r.choice(['Llega', 'Llega', 'Llega', 'Llega (dd/mm/yyyy)']), "Extra"]
    def clave(k):
        # la misma clave escrita de varias maneras
        k = r.randint(0, 3) if r.random() < 0.4 else k
        return r.choice(['P-%d', 'p-%d', 'P\u2013%d', ' P-%d ', 'P-%d']) % k if r.random() < 0.5 else r.choice(['%d', '00%d', '%d.0', '%d.00', '%d,0', '%d.000', '0%d']) % (4500 + k)
    def lote():
        return r.choice(['L1', 'l1', 'L2', '007', '7', '7.0', '125', '0', '00', ''])
    lineas = [sep.join(enc)] + [sep.join([clave(k), lote(), str(r.choice([r.randint(0, 9), r.randint(100, 1200), r.choice(['3', '3', '2.5', '4.0', '12.500'])])), fecha(), fecha() if r.random() < 0.6 else '', r.choice(['', '', '2', '1.5', '0.75', '0.3'])]) for k in range(r.randint(1, 8))]
    if r.random() < 0.15:
        # renglones a los que les faltan celdas
        for _ in range(3):
            k = r.randint(1, len(lineas) - 1); lineas[k] = sep.join(lineas[k].split(sep)[:r.randint(1, 4)])
    if r.random() < 0.1: lineas.insert(r.randint(1, len(lineas)), sep.join(r.choice([['Clave', 'Lote', 'Teórico', 'Corte', 'Entrega'], ['X', 'Y', 'n/a', 'por ver', 'z'], ['Material', '', 'Existencia', 'Fecha', 'Llega el'], ['Material', 'L', 'Existencia', 'Fecha', '']]) + [r.choice(['Paquete', 'Paquete', ''])]))
    if r.random() < 0.35: lineas.insert(0, r.choice(['fechas=dma', 'fechas=mda', 'fechas=mda', 'fechas=amd']))
    return lineas


def archivo(r):
    limpio = r.random() < 0.5         # la mitad casi no trae problemas: si no, casi nada llegaría a leerse
    sep = r.choice(['\t', ';', ',', ';', ','])
    enc = [r.choice(x) for x in (['Clave', 'Material', 'clave ', 'CLAVE'], ['Descripción', ' descripción'], ['Nota'], ['Tipo', 'TIPO'],
           ['Precio', 'Precio (pesos/ud)', 'Precio [pesos/ud]', 'Precio (USD)', 'Precio'], ['Plazo', 'Plazo (semanas)', 'Plazo(semanas)', 'Plazo (dias)', 'Plazo'],
           ['Veces', 'Veces', 'Veces', 'Veces (h)'])]
    if r.random() < 0.6:
        enc = [e if '(U' not in e and '(d' not in e and '(h' not in e else e.split(' ')[0] for e in enc]
    orden = list(range(7)); r.shuffle(orden)
    extra = r.random() < 0.3
    if r.random() < 0.05: orden.pop()
    if r.random() < 0.05: orden.append(r.choice(orden))
    def celda(t):
        if sep in t or '"' in t:
            return '"' + t.replace('"', '""') + '"' if r.random() < 0.85 else t
        return '"' + t + '"' if r.random() < 0.05 else t
    def num():
        if limpio and r.random() < 0.95: return r.choice(['7', '12.5', '0', '1,50', ' 3', '1999.99', '1,234.5', '0.125'])
        x = r.random()
        e, d = str(r.randint(0, 4999)), ''.join(r.choice('0123456789') for _ in range(r.randint(1, 4)))
        if x < 0.35: return e
        if x < 0.6: return e + r.choice('.,') + d
        if x < 0.75: return str(r.randint(0, 12)) + r.choice('.,') + '%03d' % r.randint(0, 999)
        if x < 0.8: return '1' + r.choice(['.234,5', ',234.5', ',234,567', '.234.567', '.23,4', ',2345.6', '.234.56'])
        if x < 0.9: return r.choice(['', ' ', '-', '-1', '-0', '0', '00', '.5', ',5', '5.', '1e3', '1E+05', '$5', '5 %', '12 dias', ' 7 ', '\u00a07', '٣', '+4', '--1', '1 234', '0,125', '0.125', '01,234', '123456789012345678', '0.1234567890123456', '3000', '2000.5', '2000.6', '-3', '-3.1', '-1,234', '-2.500', '-12,5', '-1.234,5'])
        return r.choice(['#N/A', '#¡VALOR!', '######', '#DIV/0!', 'abc', '\ufffd', 'NaN', 'Infinity', '1\ufffd'])
    def txt():
        if limpio and r.random() < 0.95: return r.choice(['Tuerca', 'Placa 1/2"', 'a;b', 'Ñandú', ' x', '', 'a,b'])
        return r.choice(['Tuerca', 'Placa 1/2"', '"', '""', 'a;b', 'a,b', 'a\tb', '', ' ', 'x ', ' x', '#REF!', '#¿NOMBRE?', '4.41E+12', '4E+5', '1.2E+', 'Ñandú', 'pi\ufffda', '\u00a0', 'z' * 70, '😀' * 61, 'fin', '01-mar', '1/3/2024', '2024-03-01', 'MAR-24', '1234567890123450', 'N/A', '-', 'PlanciÃ³n', 'CAÃ‘A', 'x\u200by', '\u00a0x', 'a\u00a0b', 'n\u0303u', '=A2', '#SPILL!', '#¡DESBORDAMIENTO!', '#T-1'])
    lineas = [sep.join([celda(enc[i]) for i in orden] + (['Otra'] if extra else []))]
    for _ in range(r.randint(0, 9)):
        f = [r.choice(['K%d' % r.randint(1, 9999)] * 9 + ['K%d' % r.randint(1, 12), txt(), 'Total', 'Subtotal KG']) if limpio else r.choice(['K%d' % r.randint(1, 12), 'k%d ' % r.randint(1, 12), 'K-1', 'K\u20131', 'K\u22121', 'K%d' % r.randint(1, 99), txt()]), txt(), txt(), r.choice(['A', 'B b', '', ' a '] if limpio else ['A', 'B b', 'a', '', 'A ', 'C']), num(), num(), num()]
        cs = [celda(f[i]) for i in orden] + ([celda(txt())] if extra else [])
        if r.random() < 0.05: cs.append('')
        if r.random() < 0.05: cs.pop()
        lineas.append(sep.join(cs))
        if r.random() < 0.08: lineas.append(r.choice(['', '   ', sep * 6, '\t']))
    if r.random() < 0.05: lineas.insert(r.randint(1, len(lineas)), r.choice([lineas[0], sep.join(['Clave', 'x', 'Precio'])]))
    if r.random() < 0.05: lineas.insert(1, sep.join(celda(['', '', '', '', 'MXN', r.choice(['SEM', 'dias', '7', 'N/A']), 'veces'][i]) for i in orden) + (sep if extra else ''))
    if extra and r.random() < 0.7: lineas.insert(0, r.choice(['ignora=Otra', 'ignora=x\totra ', 'ignora=']))
    if r.random() < 0.1: lineas.insert(0, r.choice(['', ';;;', 'sep=' + sep, 'Reporte de materiales']))
    if r.random() < 0.3: lineas.insert(0, r.choice(['decimal=.', 'decimal=,']))
    if r.random() < 0.1: lineas[0] = '\ufeff' + lineas[0]
    if r.random() < 0.3: lineas = [l + '\r' for l in lineas]
    if r.random() < 0.03: lineas = r.choice([[], [''], ['\r'], ['"abc']])
    return lineas


def plano(x):
    if x is X.FALTA: return None
    if isinstance(x, list): return [plano(y) for y in x]
    if isinstance(x, dict): return {k: plano(v) for k, v in x.items()}
    return x


def comparar(cuantos=20000, semilla=959):
    r = random.Random(semilla)
    difieren, filas, motivos = [], 0, {}
    for nombre, hacer in (('tabla', archivo), ('conteos', archivo_fechas)):
        d = X.compilar(ESQUEMAS[nombre])[0]
        esquema = next(iter(X.entradas_de(d).values()))
        casos = [(hacer(r), r.choice([1.0, 1.0, 5.0, -400.0])) for _ in range(cuantos // 2)]
        with tempfile.TemporaryDirectory() as tmp:
            ent, sal, js = (os.path.join(tmp, x) for x in ('e.json', 's.json', 'p.js'))
            json.dump({'E': esquema, 'casos': casos}, open(ent, 'w'))
            lector = CLAVE_JS + '\n' + open(os.path.join(RAIZ, 'prototipo', 'entrada.js')).read()
            open(js, 'w').write('const __MOTIVOS = ' + json.dumps(X.MOTIVOS) + ';\n' + lector + '\nconst fs = require("fs"), D = JSON.parse(fs.readFileSync(process.argv[2]));'
                                'fs.writeFileSync(process.argv[3], JSON.stringify(D.casos.map(([l, hoy]) => { const r = __leer(D.E, l, hoy); return [r.filas, r.rechazos, r.sobran]; })));')
            subprocess.run(['node', js, ent, sal], check=True)
            otros = json.load(open(sal))
        for (l, hoy), o in zip(casos, otros):
            m = [plano(x) for x in X.leer_entrada(esquema, l, hoy)]
            filas += len(m[0])
            for x in m[1]:
                k = max((k for k, t in X.MOTIVOS.items() if re.fullmatch('.*'.join(re.escape(z) for z in re.split(r'\{\d\}', t)), x['m'], re.S)), key=lambda k: len(X.MOTIVOS[k]))
                motivos[k] = motivos.get(k, 0) + 1
            if m != o:
                difieren.append((l, m, o))
            # lo que el lector entrega tiene que cumplir la declaración: así las propiedades prueban lo mismo que llega
            if not X.carga_valida(esquema, X.leer_entrada(esquema, l, hoy)[0], hoy):
                difieren.append((l, 'la carga no cumple su declaración', m[0]))
    return {'archivos': cuantos // 2 * 2, 'filas': filas, 'motivos': motivos, 'difieren': difieren}


if __name__ == '__main__':
    r = comparar(*(int(x) for x in sys.argv[1:3]))
    for l, a, b in r['difieren'][:4]:
        print('DIFIERE', l, '\n  Python', a, '\n  JS    ', b)
    print(f"{r['archivos']} archivos, {r['filas']} filas leídas, {len(r['difieren'])} diferencias")
    print('motivos que salieron:', ', '.join(f'{k} {v}' for k, v in sorted(r['motivos'].items(), key=lambda x: -x[1])))
    print('motivos que no salieron:', ', '.join(sorted(set(X.MOTIVOS) - set(r['motivos']) - {'y_mas'})) or 'ninguno')
    sys.exit(1 if r['difieren'] else 0)
