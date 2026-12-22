"""Entrada: los datos que llegan de fuera, como una tabla pegada o un archivo CSV.

    entrada leer_materiales: CargarMateriales
        clave: "Material" unica
        precio: "Precio" en pesos/ud entre 0 y 100000
        dueno: "Dueño" es "Compras" | "Calidad" o ""

Declara una función pura, de los renglones al evento. El evento lleva dos listas: lo que se pudo leer y lo que se
rechazó, cada rechazo con su renglón, su columna, lo que decía y el motivo. El lector no adivina: lo que se puede
leer de dos maneras se rechaza y dice las dos. En la página corre prototipo/entrada.js, escrito aparte; las pruebas
los comparan.
"""
import re, unicodedata
from datetime import date

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .lexico import FALTA
from .unidades import NOMBRES_LARGOS, enteras_de, u_texto

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['clave_de', 'analizar_entradas', 'carga_valida', 'entradas_de', 'leer_entrada', 'trae_conteo', 'MOTIVOS']

_UNIX = date(1970, 1, 1).toordinal()
ORIGENES_DE_FUERA = ('reportado', 'supuesto')
# palabras de un encabezado que dicen en qué se mide: si no son la unidad de la columna, el nombre la contradice
PALABRAS_UNIDAD = {'semana', 'semanas', 'week', 'weeks', 'mes', 'meses', 'month', 'months', 'año', 'años', 'usd', 'dolares', 'dólares', 'eur', 'euros', 'mxn',
                   'caja', 'cajas', 'tarima', 'tarimas', 'paquete', 'paquetes', 'bulto', 'bultos', 'pallet', 'pallets', 'millar', 'millares', 'ciento', 'cientos', 'docena', 'docenas', 'tonelada', 'toneladas', 'gramos', 'litros', 'libras'}


def _factor(decl, desde, hasta):
    """Por cuánto se multiplica un número en «desde» para tenerlo en «hasta»: 1, un factor declarado o None."""
    if desde == hasta:
        return 1.0
    if not desde or not hasta or len(desde) != 1 or len(hasta) != 1 or desde[0][1] != 1 or hasta[0][1] != 1:
        return None
    convs = {}
    for d in decl:
        if d[0] == 'conversion':
            _, nueva, f, base, _ = d
            for (o, dd), g in list(convs.items()):
                if o == base and dd != nueva:
                    convs[(nueva, dd)] = f * g; convs[(dd, nueva)] = 1 / (f * g)
            convs[(nueva, base)] = f; convs[(base, nueva)] = 1 / f
    return convs.get((desde[0][0], hasta[0][0]))


def _partes(decl, d):
    """El caso del evento que entrega una entrada, y los registros de sus dos listas (o None si no los tiene)."""
    anf = next((dict(x[1]) for x in decl if x[0] == 'anfitrion'), None)
    evento = (anf or {}).get('evento')
    tipo = next((x for x in decl if x[0] == 'tipo' and evento and x[1] == evento[0]), None)
    args = dict(zip(tipo[2], tipo[4])).get(d[2]) if tipo else None
    regs = {x[1]: x[2] for x in decl if x[0] == 'registro'}
    def fila(t):
        return t[1][0] if len(t) == 2 and t[0] == 'Lista' and len(t[1]) == 1 and t[1][0] in regs else None
    return evento, args, regs, fila


def analizar_entradas(decl):
    """Los errores de las declaraciones «entrada»: [(línea, mensaje)]."""
    entradas = [d for d in decl if d[0] == 'entrada']
    errores = []
    calendarios = [d for d in decl if d[0] == 'calendario']
    for d in calendarios:
        if _dia(d[2]) is None:
            errores.append((d[-1], f'el calendario dice «{d[2]}», que no es un día: escríbelo como "2026-12-21"'))
        if d[1] != int(d[1]):
            errores.append((d[-1], f'el calendario numera un día con «{d[1]}»: un día completo lleva un número entero'))
        if d is not calendarios[0]:
            errores.append((d[-1], 'el calendario ya se dijo: un programa cuenta sus días desde un solo lugar'))
    if not entradas:
        return errores
    anf = next((dict(d[1]) for d in decl if d[0] == 'anfitrion'), None)
    unidades = {(d[1], cn): u for d in decl if d[0] == 'unidad_campos' for cn, u in d[2]}
    origenes = {(d[1], cn): o for d in decl if d[0] == 'origen_campos' for cn, o in d[2]}
    faltas = {(d[1], cn) for d in decl if d[0] == 'falta_campos' for cn in d[2]}
    vigentes = {(d[1], x[0]) for d in decl if d[0] == 'vigencia' for x in d[2]}
    nombres = {d[1] for d in decl if d[0] == 'fn'}
    casos = set()
    todas_unidades = PALABRAS_UNIDAD | {w for d in decl if d[0] == 'unidades' for u in d[1] for w in _nombres_de(((u, 1),))} | {w for v in NOMBRES_LARGOS.values() for w in v}
    todas_unidades -= {'unidad', 'unidades'}           # «Precio por unidad» no dice cuál
    for d in entradas:
        _, nombre, caso, columnas, n = d
        def err(m, linea=None):
            errores.append((linea if linea is not None else n, f'la entrada «{nombre}» {m}'))
        if nombre in nombres:
            err('se llama como otra función del programa: dale otro nombre')
        nombres.add(nombre)
        if anf is None:
            err('necesita un módulo con anfitrión: lo que lee llega a la herramienta como un evento')
            continue
        if next((x[1] for x in decl if x[0] == 'numeros'), None) != 'flotante':
            err('lee números de punto flotante: declara «# numeros: flotante» en la cabecera')
        evento, args, regs, fila = _partes(decl, d)
        if args is None:
            err(f'entrega «{caso}», y el evento no tiene ese caso')
            continue
        reg = fila(args[0]) if len(args) == 2 else None
        rech = fila(args[1]) if len(args) == 2 else None
        if reg is None or rech is None or [t for _, t in regs[rech]] != [('Flotante',), ('Texto',), ('Texto',), ('Texto',)]:
            err(f'necesita que «{caso}» lleve dos listas: los registros leídos y los rechazos, que son un registro con un Flotante '
                f'(el renglón) y tres Texto (la columna, lo que decía y el motivo)')
            continue
        if caso in casos:
            err(f'entrega «{caso}», y otra entrada ya lo entrega: cada entrada tiene su evento')
        casos.add(caso)
        contados = {c for x in decl if x[0] == 'entrada_medidos' and x[1] == nombre for c in x[2]}
        for marca in ('cuenta', 'regresa'):
            if caso in (anf.get(marca) or ()) and not (marca == 'cuenta' and contados):
                err(f'entrega «{caso}», y el anfitrión le deja «{marca}»: un archivo reporta lo que alguien escribió, no cuenta nada ni regresa el día')
        campos = dict(regs[reg])
        if trae_conteo(decl, d) and _campo_reloj(decl) is None:
            err('trae la fecha de un conteo, y el modelo no tiene reloj: sin saber qué día es hoy, un conteo de mañana entraría sin que nadie lo note')
        vistos, usados = set(), {}
        for col in columnas:
            campo, textos, unidad, limites, valores, vacia, unica, nc = col
            def errc(m):
                err(f'lee «{campo}» {m}', nc)
            if campo not in campos:
                err(f'llena «{campo}», y «{reg}» no tiene ese campo', nc)
                continue
            if campo in vistos:
                err(f'llena «{campo}» dos veces', nc)
            vistos.add(campo)
            for t in textos:
                k = _norma(t)
                if not k:
                    errc('de una columna sin nombre')
                elif k in usados:
                    errc(f'de la columna «{t}», que ya se usa para «{usados[k]}»' if usados[k] != campo else f'dos veces de la columna «{t}»')
                usados.setdefault(k, campo)
            t, u = campos[campo], unidades.get((reg, campo))
            if campo in contados and (t != ('Flotante',) or u == (('fecha', 1),)):
                errc('como medido, y solo un número que alguien contó se dice «como medido», no un texto ni una fecha')
            if any(x[0] == 'reloj_campos' and x[1] == reg and campo in x[2] for x in decl):
                errc('y el campo es un reloj: el día de hoy lo lleva la herramienta, no un archivo')
            if unidad is not None:
                suyas = _nombres_de(unidad)
                for x in textos:
                    ajena = next((w for w in re.findall(r'[^\W\d_]+', _norma(x)) if w not in suyas and w in todas_unidades), None)
                    if ajena:
                        errc(f'en {u_texto(unidad)}, y el nombre de la columna «{x}» dice «{ajena}»')
            puede_faltar = (reg, campo) in faltas
            if t == ('Texto',):
                if unidad is not None or limites is not None:
                    errc('con «en» o «entre», que son para números, y el campo es Texto')
                if puede_faltar and vacia:
                    errc('con «o ""», y el campo ya dice qué pasa si falta: quita uno de los dos')
                if isinstance(unica, str) and (unica == campo or campos.get(unica) != ('Texto',) or unica not in {c[0] for c in columnas}):
                    errc(f'como «unica con {unica}», y «{unica}» no es otra columna de texto de esta entrada')
                if unica and (vacia or puede_faltar):
                    errc('como «unica», y una clave no puede faltar')
                if valores is not None and len(set(valores)) != len(valores):
                    errc('con un valor repetido en «es»')
            elif t == ('Flotante',):
                if valores is not None or vacia or unica:
                    errc('con «es», «o ""» o «unica», que son para textos, y el campo es un número. Un número que puede faltar se marca «o falta» en su tipo')
                o = origenes.get((reg, campo))
                if u == (('fecha', 1),):
                    if any(x[0] == 'tiempo' for x in decl) or not any('dias' in x[1] for x in decl if x[0] == 'unidades'):
                        errc('como fecha, y este programa no mide el tiempo en días: una entrada solo lee días del calendario')
                    elif not calendarios:
                        errc('como fecha, y el programa no dice qué día es cada número: agrega, por ejemplo, «fecha 1 es "2026-12-21"»')
                elif o == 'medido' and campo not in contados:
                    errc(f'y el campo es «medido»: lo que llega en un archivo alguien lo escribió, no lo contó esta herramienta. Si es un conteo, dilo a la vista con «como medido» en la columna; si no, márcalo «reportado»')
                elif o == 'medido' and (reg, campo) not in vigentes:
                    errc('y el campo es «medido» y no vence: un conteo que llega en un archivo necesita la fecha en que se contó, «vale 10 dias desde contado»')
                elif o == 'medido' and caso not in (anf.get('cuenta') or ()):
                    errc(f'y el campo es «medido»: dale el permiso a la vista, «cuenta: {caso}» en el anfitrión')
                elif o == 'medido':
                    pass
                elif campo in contados:
                    errc('como medido, y el campo no está marcado «medido»')
                elif o not in ORIGENES_DE_FUERA:
                    errc(f'y el campo no dice de dónde viene: márcalo «reportado», o «supuesto» si es una estimación')
                if u is not None and unidad is None:
                    errc(f'sin decir en qué unidad viene la columna: escribe «en {u_texto(u)}», o la unidad del archivo si es otra')
                elif u is None and unidad is not None:
                    errc(f'en {u_texto(unidad)}, y el campo no tiene unidad: ponla también en su tipo')
                elif u is not None and _factor(decl, unidad, u) is None:
                    errc(f'en {u_texto(unidad)}, y ninguna conversión lleva a {u_texto(u)}')
                if limites is not None:
                    for v, uv in limites:
                        if uv is not None and uv != unidad:
                            errc(f'con un límite en {u_texto(uv)}: los límites van en la unidad de la columna')
                        elif uv is None and unidad is not None and float(v) != 0:
                            errc(f'con un límite sin unidad: escribe «{v} {u_texto(unidad)}»')
                    if float(limites[0][0]) > float(limites[1][0]):
                        errc('entre dos límites al revés: el primero es el menor')
            else:
                errc('y el campo no es Texto ni Flotante: una entrada solo lee esos dos')
        for campo in campos:
            if campo not in vistos:
                err(f'no dice de qué columna sale «{campo}»')
    # los rechazos se reciben con nombre y se usan: tirarlos haría pasar un archivo a medias por uno completo
    fns_prop = _solo_pruebas(decl)
    for f in decl:
        if f[0] != 'fn' or f[1] in fns_prop:
            continue
        armado = next((x[1] for x in _nodos(f[7]) if x[:1] == ('llamada',) and x[1] in casos | {d[1] for d in entradas}), None)
        if armado:
            errores.append((f[-1], f'«{f[1]}» arma «{armado}» dentro de la herramienta: ese evento solo llega de su entrada, con los rechazos que de verdad hubo'))
        for s in _nodos(f[7]):
            ramas = s[2] if s[:1] == ('segun',) else [(s[2], s[1])] if s[:1] == ('pcomp',) else ()
            for pat, cuerpo in ramas:
                for q in _nodos(pat):
                    if q[:1] in (('ctor',), ('ctorx',)) and q[1] in casos:
                        sub = q[2][1] if q[0] == 'ctor' and len(q[2]) == 2 else None
                        if not (sub and sub[0] == 'nombre' and sub[1] != '_' and any(x == ('var', sub[1]) or x[:2] == ('var', sub[1]) for x in _nodos(cuerpo))):
                            errores.append((f[-1], f'«{f[1]}» recibe «{q[1]}» y tira los rechazos: ponles nombre y úsalos, '
                                                   f'para que se vea qué renglones del archivo no entraron'))
    return errores


def _dia(t):
    """El número de un día del calendario escrito «2026-12-21», o None."""
    m = re.fullmatch('([0-9]{4})-([0-9]{2})-([0-9]{2})', t)
    return _ordinal(*map(int, m.groups())) if m else None


def _ordinal(a, m, d):
    try:
        return date(a, m, d).toordinal() if 1900 <= a <= 2100 else None
    except ValueError:
        return None


def _nombres_de(unidad):
    """Las palabras con que un encabezado puede decir esta unidad."""
    out = {_norma(u_texto(unidad))}
    for u, _ in unidad:
        out |= {_norma(u), *NOMBRES_LARGOS.get(u, ())} | ({'día', 'días'} if u == 'dias' else set())
        if u.endswith('s'):
            out.add(_norma(u[:-1]))
    return out


def _nodos(e):
    if isinstance(e, (tuple, list)):
        if isinstance(e, tuple) and e:
            yield e
        for x in e:
            yield from _nodos(x)


def _solo_pruebas(decl):
    # las funciones a las que no se llega desde el anfitrión
    cuerpos = {d[1]: d[7] for d in decl if d[0] == 'fn'}
    pend = [v for d in decl if d[0] == 'anfitrion' for _, v in d[1] if isinstance(v, str) and v in cuerpos]
    vistas = set()
    while pend:
        f = pend.pop()
        if f not in vistas:
            vistas.add(f)
            pend += [x[1] for x in _nodos(cuerpos[f]) if x[:1] == ('llamada',) and isinstance(x[1], str) and x[1] in cuerpos]
    return set(cuerpos) - vistas


def trae_conteo(decl, d):
    """Si esta entrada llena la fecha de un dato que vence: entonces necesita saber qué día es hoy."""
    _, args, _, fila = _partes(decl, d)
    reg = fila(args[0]) if args and len(args) == 2 else None
    fechas = {x[2] for v in decl if v[0] == 'vigencia' and v[1] == reg for x in v[2]}
    return any(c[0] in fechas for c in d[3])


def _campo_reloj(decl):
    anf = next(dict(d[1]) for d in decl if d[0] == 'anfitrion')
    return next((c for d in decl if d[0] == 'reloj_campos' and d[1] == anf['modelo'][0] for c in d[2]), None)


def entradas_de(decl):
    """Lo que el lector necesita de cada entrada, sin nada del árbol: {nombre: esquema}. Pasa tal cual a la página."""
    out = {}
    for d in decl:
        if d[0] != 'entrada':
            continue
        _, nombre, caso, columnas, _ = d
        _, args, regs, fila = _partes(decl, d)
        reg, rech = fila(args[0]), fila(args[1])
        tipos = dict(regs[reg])
        unidades = {cn: u for x in decl if x[0] == 'unidad_campos' and x[1] == reg for cn, u in x[2]}
        faltas = {cn for x in decl if x[0] == 'falta_campos' and x[1] == reg for cn in x[2]}
        cal = next((x for x in decl if x[0] == 'calendario'), None)
        de_conteo = {x[2] for v in decl if v[0] == 'vigencia' and v[1] == reg for x in v[2]}
        enteras = enteras_de(decl)[2]
        cols = []
        for campo, textos, unidad, limites, valores, vacia, unica, _ in columnas:
            fecha = unidades.get(campo) == (('fecha', 1),)
            num = tipos[campo] == ('Flotante',) and not fecha
            ut = u_texto(unidad) if unidad else None
            sola = unidad[0][0] if unidad and len(unidad) == 1 and unidad[0][1] == 1 else None
            cols.append({
                'campo': campo, 'columnas': list(textos), 'numero': num, 'unidad': ut,
                # lo que se cuenta de uno en uno no admite decimales: el nombre de la unidad en que se guarda
                'entera': u_texto(unidades[campo]) if (reg, campo) in enteras else None,
                'nombres_unidad': sorted(_nombres_de(unidad) if sola else {_norma(ut)}) if ut else [],
                'factor': _factor(decl, unidad, unidades.get(campo)) if unidad else 1.0,
                'minimo': float(limites[0][0]) if limites else None, 'maximo': float(limites[1][0]) if limites else None,
                'valores': list(valores) if valores is not None else None,
                'vacia': vacia, 'falta': campo in faltas, 'unica': unica,
                # una fecha: a qué número del programa equivale el día 0 del calendario (1970-01-01), y si es la de un
                # conteo, que no puede ser de un día que no ha llegado
                'fecha': {'cero': cal[1] - (_dia(cal[2]) - _UNIX), 'pasada': campo in de_conteo} if fecha else None})
        out[nombre] = {'caso': caso, 'registro': reg, 'campos': [cn for cn, _ in regs[reg]],
                       'rechazo': [cn for cn, _ in regs[rech]], 'columnas': cols,
                       'hoy': _campo_reloj(decl) if any(c['fecha'] and c['fecha']['pasada'] for c in cols) else None}
    return out


# ---------------------------------------------------------------- el lector

MOTIVOS = {
    'sin_renglones': 'no hay nada que leer',
    'sin_datos': 'no hay renglones debajo del encabezado',
    'falta_columna': 'no está en el encabezado, que tiene que ser el primer renglón',
    'columna_doble': 'aparece dos veces en el encabezado: no se sabe cuál es',
    'otra_unidad': 'el encabezado dice «{0}» y esta columna se lee en {1}',
    'sin_unidad': 'el encabezado dice «{0}» y esta columna se lee sin unidad',
    'partida': 'puede ser {0} partido en dos celdas por su coma: escribe el número sin separador de miles, o entre comillas',
    'celdas': 'trae {0} celdas y el encabezado {1}',
    'comillas': 'tiene unas comillas que abren una celda y no la cierran bien',
    'no_entera': 'trae decimales, y esto se cuenta de uno en uno, en {0}',
    'vacia': 'está vacía',
    'no_se_lee': 'es una columna que esta herramienta no lee: si cambia lo que dicen las otras, corrige el archivo; si no, confírmala',
    'otra_tabla': 'aquí empieza otra tabla, con su propio encabezado: carga una a la vez',
    'otro_encabezado': 'parece el encabezado de otra tabla: ninguna de sus celdas trae un número ni una fecha. Carga cada tabla por separado',
    'renglon_unidades': 'parece un renglón de unidades: pásalas al encabezado, como «Entrega (dias)», y quita este renglón',
    'letras': 'perdió letras al abrir el archivo: guárdalo en UTF-8',
    'invisibles': 'tiene caracteres que no se ven: escríbela de nuevo',
    'excel': 'es un error o una fórmula de Excel, no un dato',
    'exponente': 'Excel la guardó como número y perdió dígitos',
    'fecha': 'parece una fecha que Excel puso en lugar de lo que decía',
    'sin_dato': 'dice que no hay dato: déjala vacía',
    'total': 'parece un total, no un registro',
    'repetida': 'está repetida, o es casi igual, en los renglones {0}',
    'y_mas': ' y {0} más',
    'no_esta': 'no es uno de los valores que se aceptan: {0}',
    'no_numero': 'no es un número',
    'no_numero_u': 'no es un número: escribe solo la cantidad, en {0}',
    'digitos': 'tiene más dígitos de los que se pueden guardar',
    'dos_lecturas': 'puede ser {0} o {1}: di si el decimal de este archivo es punto o coma',
    'otro_decimal': 'no se puede leer si el decimal es {0}',
    'no_fecha': 'no es un día del calendario',
    'no_se_lee_fecha': 'no se lee como una fecha: escríbela como 2026-12-21',
    'mezcla': 'las fechas de esta columna vienen escritas de otra forma, y Excel pudo voltear esta: puede ser {0} o {1}; deja toda la columna escrita igual',
    'orden_contrario': 'el encabezado dice «{0}», y aquí se eligió que va primero el {1}',
    'ano_corto': 'escribe el año con cuatro cifras: así puede ser más de un día',
    'serial': 'es el número con que Excel guarda una fecha: dale formato de fecha a la columna',
    'dos_fechas': 'puede ser {0} o {1}: di si en este archivo va primero el día o el mes',
    'otra_fecha': 'no se puede leer si va primero el {0}',
    'otro_orden': 'el encabezado dice «{0}»: para una fecha solo se lee ahí el orden, como dd/mm/aaaa',
    'futura': 'queda después de hoy, {0}: nadie ha contado eso todavía',
    'fuera': 'está fuera de lo que se acepta: entre {0} y {1}',
}
_BLANCOS = ' \t\u00a0\u2007\u2009\u202f\ufeff'
_EXCEL = re.compile(r'#(N/[AD]|[¡¿]?[A-ZÁÉÍÓÚÑ_/0]+[!?]|#+)|=.*')
_EXPONENTE = re.compile(r'[0-9]([.,][0-9]+)?[eE]\+[0-9]+|[0-9]{15}0+')
_MES = '(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|apr|aug|dec)'
_FECHA = re.compile(rf'[0-9]{{1,2}}-{_MES}(-[0-9]{{2,4}})?|{_MES}-[0-9]{{2}}|[0-9]{{1,2}}/[0-9]{{1,2}}/([0-9]{{2}}|[0-9]{{4}})|[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}', re.I)
_LETRAS = re.compile('\ufffd|[ÃÂ][\u0080-\u00bf\u0152-\u0178\u02c6\u02dc\u2013-\u203a\u20ac\u2122]')
_INVISIBLES = re.compile('[\u0000-\u001f\u007f-\u009f\u00ad\u200b-\u200f\u2028-\u202e\u2060-\u2064\ufeff]')
_SIN_DATO = {'n/a', 'n/d', 's/d', 'null', '-', '--', '?'}
_TOTAL = re.compile(r'(gran )?(sub ?)?total(es)?( .*)?')


def _sin_orilla(t):
    return t.strip(_BLANCOS)


def _norma(t):
    return re.sub('[' + _BLANCOS + ']+', ' ', unicodedata.normalize('NFC', t)).strip(' ').lower()


def clave_de(t):
    """Lo que tienen en común dos claves que se confunden: sin mayúsculas, espacios de más ni tipo de guion y, si es un
    número, sin los ceros de la izquierda ni el .0 que le agrega Excel."""
    t = re.sub('[\u2010-\u2015\u2212]', '-', _norma(t))
    m = re.fullmatch('0*([0-9]+)([.,]00?)?', t)
    return m.group(1) if m else t


def _texto(c, t):
    """(valor, None) o (None, (motivo, datos...)) de una celda de texto que no está vacía."""
    # los espacios de la orilla y los que no son el de la barra no los quiso decir nadie
    s = re.sub('[' + _BLANCOS[1:-1] + ']', ' ', _sin_orilla(unicodedata.normalize('NFC', t)))
    if _LETRAS.search(s):
        return None, ('letras',)
    if _INVISIBLES.search(s):
        return None, ('invisibles',)
    if _EXCEL.fullmatch(s):
        return None, ('excel',)
    if _EXPONENTE.fullmatch(s):
        return None, ('exponente',)
    if _FECHA.fullmatch(s):
        return None, ('fecha',)
    if s.lower() in _SIN_DATO:
        return None, ('sin_dato',)
    if c['valores'] is not None and s not in c['valores']:
        iguales = [v for v in c['valores'] if _norma(v) == _norma(s)]
        if len(iguales) != 1:
            return None, ('no_esta', ', '.join(c['valores']))
        s = iguales[0]                     # «activo» es «Activo»: no hay otra lectura
    if c['unica'] and _TOTAL.fullmatch(s.lower()):
        return None, ('total',)
    return s, None


def _celdas(linea, sep):
    """Las celdas de un renglón, o None si unas comillas abren una celda y no la cierran."""
    out, i = [], 0
    while True:
        if linea[i:i + 1] == '"':
            celda, i = '', i + 1
            while True:
                j = linea.find('"', i)
                if j < 0:
                    return None
                celda += linea[i:j]
                if linea[j + 1:j + 2] == '"':
                    celda += '"'; i = j + 2
                    continue
                i = j + 1
                break
            if i < len(linea) and linea[i] != sep:
                return None
            out.append(celda)
        else:
            j = linea.find(sep, i)
            fin = len(linea) if j < 0 else j
            out.append(linea[i:fin]); i = fin
        if i >= len(linea):
            return out
        i += 1


_MILES = re.compile('-?[0-9]{1,3}[.,][0-9]{3}')


def _numero(t, decimal):
    """(valor, None), o (None, (motivo, datos...)). decimal es «.», «,» o None si el archivo no lo dice."""
    m = re.fullmatch(r'(-?)([0-9.,]*[0-9])', t)
    if not m:
        return None, ('no_numero',)
    signo, c = m.groups()
    def leer(d):
        # como se leería si el decimal fuera d, o None
        miles = ',' if d == '.' else '.'
        entero, punto, resto = c.partition(d)
        if punto and not re.fullmatch('[0-9]+', resto):
            return None
        if miles in entero:
            grupos = entero.split(miles)
            if not re.fullmatch('[1-9][0-9]{0,2}', grupos[0]) or not all(re.fullmatch('[0-9]{3}', g) for g in grupos[1:]):
                return None
            entero = ''.join(grupos)
        if entero == '' and punto:
            entero = '0'
        return entero + ('.' + resto if punto else '') if re.fullmatch('[0-9]+', entero) else None
    p, k = leer('.'), leer(',')
    if decimal is not None:
        s = p if decimal == '.' else k
        if s is None:
            return None, ('no_numero',) if p is None and k is None else ('otro_decimal', 'punto' if decimal == '.' else 'coma')
    elif p is not None and k is not None and p != k:
        return None, ('dos_lecturas', signo + p, signo + k)
    else:
        s = p if p is not None else k
        if s is None:
            return None, ('no_numero',)
    if len(s.replace('.', '').strip('0')) > 15:
        return None, ('digitos',)
    v = float(signo + s)
    return (0.0 if v == 0 else v), None


# los meses en español, inglés y alemán, enteros y como los abrevia Excel
_MESES = dict(
    enero=1, january=1, januar=1, ene=1, jan=1,
    febrero=2, february=2, februar=2, feb=2,
    marzo=3, march=3, märz=3, mar=3, mär=3,
    abril=4, april=4, abr=4, apr=4,
    mayo=5, may=5, mai=5,
    junio=6, june=6, juni=6, jun=6,
    julio=7, july=7, juli=7, jul=7,
    agosto=8, august=8, ago=8, aug=8,
    septiembre=9, september=9, sep=9, sept=9,
    octubre=10, october=10, oktober=10, oct=10, okt=10,
    noviembre=11, november=11, nov=11,
    diciembre=12, december=12, dezember=12, dic=12, dec=12, dez=12)


_ISO = re.compile('[0-9]{4}[-/.]?[0-9]')


def _iso(dia):
    return date.fromordinal(dia).isoformat()


def _fecha(t, orden):
    """(día, None) o (None, (motivo, datos...)). orden es «dma», «mda» o None si nadie lo ha dicho."""
    t = re.sub('[' + _BLANCOS + ']+', ' ', t).lower()
    # la hora no cambia el día: Excel la agrega al exportar
    t = re.sub(r'[ t][0-9]{1,2}:[0-9]{2}(:[0-9]{2}(\.[0-9]+)?)?( ?[ap]\.? ?m\.?)?', '', t) if re.search(r'[ t][0-9]{1,2}:[0-9]{2}(:[0-9]{2}(\.[0-9]+)?)?( ?[ap]\.? ?m\.?)?\Z', t) else t
    m = re.fullmatch(r'([0-9]{4})([/.])([0-9]{1,2})\2([0-9]{1,2})', t) or re.fullmatch('([0-9]{4})(-)([0-9]{2})-([0-9]{2})', t) or re.fullmatch('([0-9]{4})()([0-9]{2})([0-9]{2})', t)
    if m:
        d = _ordinal(int(m[1]), int(m[3]), int(m[4]))
        return (d, None) if d else (None, ('no_fecha',))
    m = re.fullmatch(r'([0-9]{1,2})(?:[-/ .]|\. )(?:de )?([^\W\d_]+)\.?[-/ .](?:del? )?([0-9]{4})', t)
    d, mes, a = m.groups() if m else (None, None, None)
    if not m:
        m = re.fullmatch(r'([^\W\d_]+)\.? ([0-9]{1,2}),? ([0-9]{4})', t)
        mes, d, a = m.groups() if m else (None, None, None)
    if m:
        x = _ordinal(int(a), _MESES[mes], int(d)) if mes in _MESES else None
        return (x, None) if x else (None, ('no_fecha',))
    m = re.fullmatch(r'([0-9]{1,2})([-/.])([0-9]{1,2})\2([0-9]{4})', t)
    if m:
        a, b, c = int(m[1]), int(m[3]), int(m[4])
        dma, mda = _ordinal(c, b, a), _ordinal(c, a, b)
        if m[2] == '.' and not orden:
            mda = None                     # con puntos se escribe día.mes.año, si nadie dice otra cosa
        if dma is None and mda is None:
            return None, ('no_fecha',)
        if orden:
            x = dma if orden == 'dma' else mda
            return (x, None) if x else (None, ('otra_fecha', 'día' if orden == 'dma' else 'mes'))
        if dma and mda and dma != mda:
            return None, ('dos_fechas', _iso(dma), _iso(mda))
        return dma or mda, None
    if re.fullmatch(r'[0-9]{1,2}([-/.])[0-9]{1,2}\1[0-9]{2}', t) or re.fullmatch(r'[0-9]{1,2}[- ][^\W\d_]+\.?[- ][0-9]{2}', t):
        return None, ('ano_corto',)
    return None, ('serial',) if re.fullmatch(r'[0-9]{5}([.,][0-9]+)?', t) else ('no_se_lee_fecha',)


def _orden_de(u):
    # «Contado (dd/mm/aaaa)»: el encabezado dice en qué orden van
    m = re.fullmatch(r'(d{1,2}|m{1,2})[-/. ](d{1,2}|m{1,2})[-/. ][ayj]{4}', u)
    if re.fullmatch(r'[ayj]{4}[-/. ]m{1,2}[-/. ][dt]{1,2}', u):
        return ''
    return {'dm': 'dma', 'md': 'mda'}.get(m[1][0] + m[2][0]) if m else None


def _corto(x):
    # los límites, en el motivo: 100000 y no 100000.0
    return str(int(x)) if x == int(x) and abs(x) < 1e15 else repr(x)


def leer_entrada(esquema, lineas, hoy=None):
    """(filas, rechazos, columnas del archivo que no se usan)."""
    filas, rechazos = [], []
    nr, nc, nv, nm = esquema['rechazo']
    cols = esquema['columnas']
    def rechaza(renglon, columna, valor, motivo, *datos):
        valor = valor if len(valor) <= 60 else valor[:59] + '…'
        rechazos.append({nr: float(renglon), nc: columna, nv: valor, nm: MOTIVOS[motivo].format(*datos)})
    decimal, orden, ignora, dicho = None, None, set(), None
    lineas = [l[:-1] if l.endswith('\r') else l for l in lineas]
    if lineas and lineas[0].startswith('\ufeff'):
        lineas[0] = lineas[0][1:]
    # lo que la persona le dice a la página va en renglones antes del archivo, y no cuentan como suyos:
    # cuál es el decimal, y qué columnas confirmó que no hacen falta
    while lineas:
        if re.fullmatch('decimal=[.,]', lineas[0]):
            decimal = lineas[0][-1]
        elif re.fullmatch('fechas=(dma|mda)', lineas[0]):
            orden = lineas[0][7:]
        elif lineas[0].startswith('ignora='):
            ignora = {_norma(x) for x in lineas[0][7:].split('\t')}
        else:
            break
        lineas = lineas[1:]
    k = 0
    while k < len(lineas):
        if k == 0 and re.fullmatch('sep=[;,\t]', lineas[k]):
            dicho = lineas[k][-1]          # Excel la escribe así
        elif lineas[k].strip(_BLANCOS + ';,'):
            break
        k += 1
    if k >= len(lineas):
        rechaza(1, '', '', 'sin_renglones')
        return filas, rechazos, []
    # el separador es el que deja ver más columnas de las declaradas
    def busca(celdas):
        lugar, problemas, usadas, ordenes = {}, [], set(), {}
        for c in cols:
            hallados = []
            for i, t in enumerate(celdas):
                n = _norma(t)
                if any(n == _norma(x) for x in c['columnas']):
                    hallados.append((i, None))
                elif c['numero'] or c['fecha']:
                    m = re.fullmatch(r'(.*?) ?[(\[]([^()\[\]]*)[)\]]', n)
                    if m and any(m.group(1) == _norma(x) for x in c['columnas']):
                        hallados.append((i, m.group(2).strip(' ')))
            usadas |= {i for i, _ in hallados}
            if not hallados:
                problemas.append((c['columnas'][0], '', 'falta_columna'))
            elif len(hallados) > 1:
                problemas.append((c['columnas'][0], '', 'columna_doble'))
            else:
                i, u = hallados[0]
                lugar[c['campo']] = i
                if u is not None and c['fecha']:
                    if _orden_de(u) is None:
                        problemas.append((c['columnas'][0], celdas[i], 'otro_orden', u))
                    elif orden and _orden_de(u) and _orden_de(u) != orden:
                        problemas.append((c['columnas'][0], celdas[i], 'orden_contrario', u, 'día' if orden == 'dma' else 'mes'))
                    ordenes[c['campo']] = _orden_de(u)
                elif u is not None and c['unidad'] is None:
                    problemas.append((c['columnas'][0], celdas[i], 'sin_unidad', u))
                elif u is not None and u not in c['nombres_unidad']:
                    problemas.append((c['columnas'][0], celdas[i], 'otra_unidad', u, c['unidad']))
        return lugar, problemas, [t for i, t in enumerate(celdas) if i not in usadas and _sin_orilla(t)], ordenes
    mejor = None
    for sep in ([dicho] if dicho else ['\t', ';', ',']):
        celdas = _celdas(lineas[k], sep)
        if celdas is None:
            continue
        r = busca(celdas)
        if mejor is None or len(r[0]) > len(mejor[2][0]):
            mejor = (sep, celdas, r)
    if mejor is None:
        rechaza(k + 1, '', lineas[k], 'comillas')
        return filas, rechazos, []
    sep, encabezado, (lugar, problemas, sobran, ordenes) = mejor
    # una columna que nadie lee puede cambiar a las demás («Moneda», «Cantidad base»): la persona la confirma
    problemas += [(_sin_orilla(t), '', 'no_se_lee') for t in sobran if _norma(t) not in ignora]
    if problemas:
        for columna, valor, motivo, *datos in problemas:
            rechaza(k + 1, columna, valor, motivo, *datos)
        return filas, rechazos, sobran
    leidos = []
    for n in range(k + 1, len(lineas)):
        if not lineas[n].strip(_BLANCOS + sep):
            continue
        celdas = _celdas(lineas[n], sep)
        while celdas is not None and len(celdas) > len(encabezado) and not _sin_orilla(celdas[-1]):
            celdas.pop()                   # celdas vacías de más al final: no dicen nada
        leidos.append((n + 1, lineas[n], celdas))
    if not leidos:
        rechaza(k + 1, '', '', 'sin_datos')
        return filas, rechazos, sobran
    nombres = {_norma(t) for t in encabezado if _sin_orilla(t)}
    numeros = [c for c in cols if c['numero']]
    fechas = [c for c in cols if c['fecha']]
    textos = [c for c in cols if not c['numero'] and not c['fecha']]
    def dia_de(c, s, con=True):
        return _fecha(s, (ordenes.get(c['campo']) or orden) if con else None)
    for i, (n, linea, celdas) in enumerate(leidos):
        if celdas is None:
            continue
        if sum(_norma(t) in nombres for t in celdas) >= 2:
            rechaza(n, '', linea, 'otra_tabla')
            return filas, rechazos, sobran
        cuantas = [_sin_orilla(celdas[lugar[c['campo']]]) for c in numeros + fechas] if len(celdas) == len(encabezado) else []
        if i > 0 and len(cuantas) >= 2 and all(re.fullmatch(r'[^\W\d_][^0-9]*', t) and t.lower() not in _SIN_DATO for t in cuantas) and all(_sin_orilla(t) for t in celdas):
            rechaza(n, '', linea, 'otro_encabezado')
            return filas, rechazos, sobran
        if i == 0 and len(numeros) >= 2 and len(celdas) == len(encabezado):
            ts = [_sin_orilla(celdas[lugar[c['campo']]]) for c in numeros]
            if all(re.fullmatch(r'[^\W\d_][^0-9]*', t) for t in ts) and not any(t.lower() in _SIN_DATO for t in ts):
                rechaza(n, '', linea, 'renglon_unidades')
                return filas, rechazos, sobran
    # una clave cortada también cuenta: si el renglón se rechaza por otra cosa, el otro sigue sin ser de fiar
    donde = {c['campo']: {} for c in cols if c['unica']}
    pareja = {c['campo']: c['unica'] for c in cols if isinstance(c['unica'], str)}
    def clave_en(campo, celdas):
        # la clave de una columna «unica», o las dos juntas en «unica con»
        return tuple(clave_de(celdas[lugar[x]]) for x in (campo, pareja.get(campo)) if x)
    contradice = al_reves = False
    # columnas donde las fechas vienen escritas de otra forma que 2026-12-21, o donde su encabezado dice otro orden
    con_diagonal = {c['campo'] for c in fechas if ordenes.get(c['campo'])}
    for n, _, celdas in leidos:
        if celdas is None:
            continue
        for campo, vistos in donde.items():
            if all(lugar[x] < len(celdas) for x in (campo, pareja.get(campo)) if x) and _sin_orilla(celdas[lugar[campo]]):
                vistos.setdefault(clave_en(campo, celdas), []).append(n)
        # en un renglón con celdas de más o de menos no se sabe cuál es la fecha: se miran todas
        completo = len(celdas) == len(encabezado)
        for c in fechas:
            for t in [celdas[lugar[c['campo']]]] if completo else celdas:
                al_reves = al_reves or (dia_de(c, _sin_orilla(t))[1] or ('',))[0] == 'otra_fecha'
                s = _sin_orilla(t)
                if completo and s and not _ISO.match(s) and dia_de(c, s, False)[1] not in (('no_fecha',), ('no_se_lee_fecha',), ('serial',)):
                    con_diagonal.add(c['campo'])
        if decimal and len(celdas) == len(encabezado):
            contradice = contradice or any((_numero(_sin_orilla(celdas[lugar[c['campo']]]), decimal)[1] or ('',))[0] == 'otro_decimal' for c in numeros)
    # en una columna que se cuenta de uno en uno, «1.250» delata que «1.000» era mil: la persona eligió mal el decimal
    en_miles = {c['campo'] for c in numeros if decimal and c['entera'] and any(
        celdas is not None and len(celdas) == len(encabezado) and _MILES.fullmatch(_sin_orilla(celdas[lugar[c['campo']]])) and
        (_numero(_sin_orilla(celdas[lugar[c['campo']]]), decimal)[0] or 0) * c['factor'] % 1 for _, _, celdas in leidos)}
    for n, linea, celdas in leidos:
        if celdas is None:
            rechaza(n, '', linea, 'comillas')
            continue
        if len(celdas) != len(encabezado):
            rechaza(n, '', linea, 'celdas', len(celdas), len(encabezado))
            continue
        if sep == ',':
            # 1,400 sin comillas se parte en dos celdas, y si falta otra el renglón cuadra: se nota porque un texto queda en número
            de_texto = {lugar[c['campo']] for c in textos}
            de_numero = {lugar[c['campo']] for c in numeros}
            par = next((i for i in range(len(celdas) - 1) if re.fullmatch('[0-9]{1,3}', _sin_orilla(celdas[i])) and re.fullmatch('[0-9]{3}', _sin_orilla(celdas[i + 1]))
                        and ((i in de_texto and i + 1 in de_numero) or (i in de_numero and i + 1 in de_texto))), None)
            if par is not None:
                rechaza(n, '', linea, 'partida', _sin_orilla(celdas[par]) + ',' + _sin_orilla(celdas[par + 1]))
                continue
        antes, fila = len(rechazos), {}
        for c in cols:
            t = celdas[lugar[c['campo']]]
            s, nombre = _sin_orilla(t), c['columnas'][0]
            if s == '':
                if c['falta']:
                    fila[c['campo']] = FALTA
                elif c['vacia']:
                    fila[c['campo']] = ''
                else:
                    rechaza(n, nombre, '', 'vacia')
            elif c['numero']:
                v, mal = (None, ('letras',)) if _LETRAS.search(s) else (None, ('excel',)) if _EXCEL.fullmatch(s) else _numero(s, decimal)
                if (contradice or c['campo'] in en_miles and _MILES.fullmatch(s)) and not mal:
                    # otra celda no se puede leer con ese decimal: el archivo dice lo contrario que la persona
                    mal = _numero(s, None)[1]
                if mal:
                    if mal[0] == 'no_numero' and c['unidad']:
                        mal = ('no_numero_u', c['unidad'])
                    rechaza(n, nombre, t, *mal)
                elif c['minimo'] is not None and not c['minimo'] <= v <= c['maximo']:
                    rechaza(n, nombre, t, 'fuera', _corto(c['minimo']), _corto(c['maximo']))
                elif c['entera'] and v * c['factor'] % 1:
                    rechaza(n, nombre, t, 'no_entera', c['entera'])
                else:
                    fila[c['campo']] = v * c['factor']
            elif c['fecha']:
                v, mal = (None, ('letras',)) if _LETRAS.search(s) else (None, ('excel',)) if _EXCEL.fullmatch(s) else dia_de(c, s)
                if al_reves and not mal:
                    mal = dia_de(c, s, False)[1]      # otra celda dice que el orden es el contrario
                if not mal and c['campo'] in con_diagonal and _ISO.match(s):
                    a = date.fromordinal(v)
                    if a.day <= 12 and a.day != a.month:
                        mal = ('mezcla', _iso(v), _iso(date(a.year, a.day, a.month).toordinal()))
                x = None if mal else v - _UNIX + c['fecha']['cero']
                a_dia = lambda y: _iso(int(y - c['fecha']['cero']) + _UNIX)
                if mal:
                    rechaza(n, nombre, t, *mal)
                elif c['fecha']['pasada'] and hoy is not None and x > hoy:
                    rechaza(n, nombre, t, 'futura', a_dia(hoy))
                elif c['minimo'] is not None and not c['minimo'] <= x <= c['maximo']:
                    rechaza(n, nombre, t, 'fuera', a_dia(c['minimo']), a_dia(c['maximo']))
                else:
                    fila[c['campo']] = float(x)
            else:
                v, mal = _texto(c, t)
                rs = donde[c['campo']][clave_en(c['campo'], celdas)] if c['unica'] else ()
                if mal:
                    rechaza(n, nombre, t, *mal)
                elif len(rs) > 1:
                    rechaza(n, nombre, t, 'repetida', ', '.join(map(str, rs[:5])) + (MOTIVOS['y_mas'].format(len(rs) - 5) if len(rs) > 5 else ''))
                else:
                    fila[c['campo']] = v
        if len(rechazos) == antes:
            filas.append({cn: fila[cn] for cn in esquema['campos']})
    return filas, rechazos, sobran


def carga_valida(esquema, filas, hoy=None):
    """Si estas filas podrían salir del lector: las propiedades solo prueban cargas que pueden llegar."""
    for c in esquema['columnas']:
        vals = [f[c['campo']] for f in filas]
        if c['unica'] and len({(clave_de(v), clave_de(f[c['unica']]) if isinstance(c['unica'], str) else '') for v, f in zip(vals, filas)}) != len(vals):
            return False
        for v in vals:
            if v is FALTA:
                continue
            if c['numero']:
                x = v / c['factor']
                if c['entera'] and v % 1:
                    return False
                if v != v or (c['minimo'] is not None and not c['minimo'] - 1e-9 <= x <= c['maximo'] + 1e-9):
                    return False
            elif c['fecha']:
                if v != int(v) or (c['fecha']['pasada'] and hoy is not None and v > hoy) or (c['minimo'] is not None and not c['minimo'] <= v <= c['maximo']):
                    return False
            elif v == '':
                if not c['vacia']:
                    return False
            elif _sin_orilla(v) == '' or _texto(c, v) != (v, None):
                return False
    return True
