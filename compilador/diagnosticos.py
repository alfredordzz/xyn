"""Diagnósticos: cada error con un código, su renglón del programa y una explicación.

El verificador junta sus errores como «línea N: mensaje». Esta etapa los separa, les pone un código
estable (XU01, XE02...), muestra el renglón con una marca debajo de lo que el mensaje nombra entre «»,
y sabe explicar cada código con la sección de la guía que lo cuenta.
"""
import re

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .mensajes import traducir_mensaje

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['AVISOS', 'AVISOS_SUAVES', 'CODIGOS', 'CODIGOS_EN', 'Diagnostico', 'diagnosticos', 'explicar']

# código, familia, cómo reconocerlo en el mensaje, título, explicación, sección de la guía
CODIGOS = [
    ('XN02', 'entrada', r'y el campo es «medido»|le deja «(cuenta|regresa)»: un archivo reporta|un archivo no adelanta el reloj',
     'Un archivo no cuenta',
     'Lo que llega en un archivo alguien lo escribió: es un dato reportado, o supuesto si es una estimación. Un conteo que hizo alguien más puede llegar en un archivo si trae su fecha, si la columna lo dice («como medido») y si el anfitrión le da «cuenta» a ese evento.',
     'Datos que llegan en un archivo'),
    ('XN03', 'entrada', r'tira los rechazos',
     'Los renglones rechazados se pierden',
     'El evento de una entrada trae dos listas: lo leído y lo rechazado. Si la herramienta tira la segunda, un archivo que entró a medias se ve igual que uno completo.',
     'Datos que llegan en un archivo'),
    ('XN04', 'entrada', r'dentro de la herramienta: ese evento solo llega',
     'Una carga que no viene de un archivo',
     'El evento de una entrada trae lo que se leyó y lo que se rechazó de un archivo. Si la herramienta lo arma por su cuenta, puede decir que no hubo rechazos cuando sí los hubo.',
     'Datos que llegan en un archivo'),
    ('XN01', 'entrada', r'^la entrada «|^el calendario ',
     'Una entrada que no corresponde con sus datos',
     'Una entrada dice de qué columna sale cada campo del registro: todos, una sola vez, con la unidad en que viene el archivo y de dónde viene el dato. Lo que el campo no pueda guardar no se lee.',
     'Datos que llegan en un archivo'),
    ('XS01', 'sintaxis', r'palabra reservada|se esperaba|inesperad|índices de lista|no puede ir dentro de otra expresión|funciones como valor',
     'El texto no se puede leer como Xyn',
     'El programa no tiene la forma que Xyn espera: falta o sobra una palabra, un paréntesis o un renglón. El mensaje dice qué se esperaba.',
     'Expresiones en varias líneas'),
    ('XE03', 'efectos', r'llama a «[^»]+»: dentro de la herramienta',
     'La herramienta llama a actualizar',
     'Dentro de la herramienta cada evento llega una sola vez y por el anfitrión. Llamar a actualizar con otro evento le saltaría los permisos de «cuenta» y «regresa».',
     'Contar y regresar el día'),
    ('XE02', 'efectos', r'el evento «[^»]+» llega a|el anfitrión deja',
     'Un evento usa un permiso que el anfitrión no le da',
     'El bloque anfitrion dice qué eventos pueden contar (cuenta:) y cuáles regresar el día (regresa:). Si la rama de otro evento llega a uno de esos efectos, no compila. Dale el permiso a la vista, o quita la llamada de esa rama.',
     'Contar y regresar el día'),
    ('XE01', 'efectos', r'declara efectos|tiene efectos|debe declarar sus efectos',
     'Efectos sin declarar',
     'Cada función declara sus efectos, y los de las funciones que llama. «como medido» es el efecto cuenta y «como regreso» el efecto regresa.',
     'Funciones'),
    ('XU02', 'unidades', r'en pantalla no tiene unidad|el texto pone «',
     'Una unidad llega mal a la pantalla',
     'Una figura no recibe números con unidad (hay que sacar una proporción), y la unidad escrita junto a un número tiene que ser la suya.',
     'Unidades de medida'),
    ('XD01', 'datos', r'puede faltar|no puede faltar|«Falta» solo|falta el caso (Hay|Falta)|dos casos: Hay|marcado «o falta»|unir Hay y Falta',
     'Un dato que puede faltar',
     'Un campo marcado «o falta» puede no saberse. Se escribe «Falta» en su lugar, y para usarlo se abre con «segun x.campo» y sus dos casos, Hay(q) y Falta. «Falta» no es un cero: no entra a una cuenta, una lista ni una función.',
     'Datos que faltan'),
    ('XU04', 'unidades', r'escribe la unidad junto al número',
     'Un número escrito sin su unidad',
     'Un número escrito para un campo con unidad lleva su unidad («entrega: 5 dias»), para que se vea si son días o semanas. El cero y las fechas no la necesitan.',
     'Unidades de medida'),
    ('XU06', 'unidades', r'no tiene una propiedad que la compare',
     'Una conversión sin prueba',
     'El compilador no sabe si un factor es el correcto. Cada conversión se compara, en una propiedad fija, con el hecho escrito a mano: (1 h como s) == 3600 s.',
     'Unidades de medida'),
    ('XU07', 'unidades', r'se cuenta de uno en uno',
     'Una fracción de algo que se cuenta de uno en uno',
     'Con «unidad pz entera» no hay media pieza. Una división o una tasa se redondea a la vista antes de guardarla: «techo» si lo que falta es que alcance, «piso» si es cuántas caben.',
     'Unidades que se cuentan de uno en uno'),
    ('XU05', 'unidades', r'solo le cambia la unidad|dice que eso cambia con cada material|uno con unidad',
     'Una unidad puesta a la fuerza',
     'Multiplicar por «1 pz/motores» no cambia el número, solo esconde que faltaba un dato; y lo que depende del material (piezas por tarima, piezas por motor) es un dato de cada material, no una conversión.',
     'Unidades de medida'),
    ('XO01', 'origen', r'^«como medido» toma',
     'Un número con un origen menos firme que el que se pide',
     'Medido (se contó) es más firme que reportado (alguien lo dijo), supuesto (se estimó) y vencido. «como medido» se escribe sobre lo que alguien contó, no sobre lo que otro dijo ni sobre una estimación.',
     'De dónde viene un número'),
    ('XU03', 'unidades', r'«como [^»]+» (no sabe|convierte|sobre|recibe|desde)|«como [^»]+»: |conversión|ya está declarada|el factor de «unidad|una fecha no se convierte',
     'Una conversión que no se puede hacer',
     'Una conversión se declara una vez, con un factor mayor que cero (unidad min = 60 s), y se usa con «como». El número tiene que estar en una unidad que se convierta a la de destino; las fechas no se convierten.',
     'Unidades de medida'),
    ('XV03', 'vigencia', r'queda en el futuro|queda después del día en que empieza|un día escrito: en un cambio',
     'Un dato fechado en el futuro',
     'Un dato se cuenta o se calcula hoy: en un cambio, su fecha es el reloj del modelo (o la constante de «al»); en los datos iniciales, no pasa del día en que empieza el reloj.',
     'Datos que vencen'),
    ('XP01', 'propiedades', r'los dos lados se equivocan igual',
     'Una propiedad que se prueba a sí misma',
     'Si la referencia de una propiedad usa una función que lo probado también usa por dentro, un error en esa función sale igual en los dos lados. Esa función necesita su ancla: una igualdad que fije su valor contra algo escrito a mano.',
     'Una propiedad no se prueba a sí misma'),
    ('XV05', 'vigencia', r'no dice de qué dato|no dice de qué dato puede venir',
     'Un vencido sin decir de qué',
     'En una herramienta, una función que entrega o recibe datos vencidos dice de qué campo pueden venir: «-> Flotante h vencido por estandar». Así otro dato vencido no entra sin aviso.',
     'Datos que vencen'),
    ('XV04', 'vigencia', r'solo puede venir vencido por|«vencido por [^»]*» en «|«por» sigue a «vencido»|«vencido por \.\.\.» va en',
     'Un vencido de otro dato',
     'Un resultado o un parámetro «vencido por estandar» solo acepta datos vencidos de ese campo. Si llega otro dato vencido, o se abre con «segun ... al» y se usa la rama Vigente, o se agrega a la marca: «vencido por estandar o piezas».',
     'Datos que vencen'),
    ('XV01', 'vigencia', r'«al»|segun \.\.\. al|vale [^ ]+ días desde|reloj',
     'Un dato que vence se abre mal',
     'Un dato con vigencia se abre con «segun x.c al HOY» (o «al m.hoy»), con sus dos casos, o se lee a la vista con «aunque vencido». El reloj solo avanza.',
     'Datos que vencen'),
    ('XV02', 'vigencia', r'fecha nueva|cambia «[^»]+» sin cambiar|alarga la vida',
     'Una fecha nueva sin un dato nuevo',
     'Renovar la fecha de un dato que vence pide el dato nuevo que se calculó o contó en ella.',
     'Datos que vencen'),
    ('XF01', 'fechas', r'fecha',
     'Una fecha usada como duración, o al revés',
     'Una fecha más días es una fecha; una fecha menos otra son días. Dos fechas no se suman, una fecha no se escala y fecha y días no se comparan. Si el programa mide el tiempo en otra unidad, como horas, donde dice días lee esa unidad: la hora del reloj menos la hora de un conteo son horas.',
     'Fechas y duraciones'),
    ('XU01', 'unidades', r'unidad|se mide en|espera «[^»]+» en|promete un resultado en|junta',
     'Unidades que no coinciden',
     'Sumar, restar, comparar, guardar y pasar a una función piden la misma unidad. Multiplicar y dividir combinan las unidades.',
     'Unidades de medida'),
    ('XO01', 'origen', r'medido|reportado|supuesto|vencido|no tiene marca|acepta en «|promete datos hasta',
     'Un número con un origen menos firme que el que se pide',
     'Medido (se contó) es más firme que reportado (alguien lo dijo), supuesto (se estimó) y vencido. Un campo, un parámetro o un resultado marcado aceptan hasta su marca.',
     'De dónde viene un número'),
    ('XC01', 'casos', r'no cubre todos|casos de «segun»|tiene casos después',
     'Un segun incompleto',
     'Un segun atiende todos los casos posibles, y ninguno sobra.',
     'Según: casos completos'),
    ('XT01', 'tipos', r'',
     'Tipos que no coinciden',
     'Un valor no es del tipo que se espera en ese lugar.',
     'Tipos básicos'),
]


# los mismos códigos en inglés: título, explicación, sección de la guía en inglés
CODIGOS_EN = {
    'XN02': ('A file does not count', 'What arrives in a file was written by someone: it is a reported value, or an assumed one if it is an estimate. A count made by someone else may arrive in a file if it brings its date, if the column says so («as measured») and if the host gives «counts» to that event.', 'Data that arrives in a file'),
    'XN03': ('The rejected rows are lost', 'The event of an input carries two lists: what was read and what was rejected. If the tool throws the second away, a file that got in halfway looks the same as a complete one.', 'Data that arrives in a file'),
    'XN04': ('A load that does not come from a file', 'The event of an input carries what was read and what was rejected from a file. If the tool builds it on its own, it can say there were no rejections when there were.', 'Data that arrives in a file'),
    'XN01': ('An input that does not match its data', 'An input says which column each field of the record comes from: all of them, once each, with the unit the file uses and where the value comes from. What the field cannot hold is not read.', 'Data that arrives in a file'),
    'XS01': ('The text cannot be read as Xyn', 'The program does not have the form Xyn expects: a word, a parenthesis or a line is missing or left over. The message says what was expected.', 'Expressions over several lines'),
    'XE03': ('The tool calls update', 'Inside the tool each event arrives only once and through the host. Calling update with another event would bypass the permissions of «counts» and «rewinds».', 'Counting and going back a day'),
    'XE02': ('An event uses a permission the host does not give it', 'The host block says which events may count (counts:) and which may go back a day (rewinds:). If the branch of another event reaches one of those effects, it does not compile. Give it the permission openly, or remove the call from that branch.', 'Counting and going back a day'),
    'XE01': ('Undeclared effects', 'Each function declares its effects, and those of the functions it calls. «as measured» is the effect counts and «as rewind» the effect rewinds.', 'Functions'),
    'XU02': ('A unit reaches the screen the wrong way', 'A figure does not take numbers with a unit (work out a proportion), and the unit written next to a number has to be its own.', 'Units of measure'),
    'XD01': ('A value that may be missing', 'A field marked «or missing» may be unknown. Write «Missing» in its place, and to use it open it with «match x.field» and its two cases, Known(q) and Missing. «Missing» is not a zero: it does not go into a calculation, a list or a function.', 'Missing values'),
    'XU04': ('A number written without its unit', 'A number written for a field with a unit carries its unit («delivery: 5 days»), so that it is plain whether it is days or weeks. Zero and dates do not need it.', 'Units of measure'),
    'XU06': ('A conversion with no property', 'The compiler does not know whether a factor is the right one. Each conversion is compared, in a fixed property, with the fact written by hand: (1 h as s) == 3600 s.', 'Units of measure'),
    'XU07': ('A fraction of something counted one by one', 'With «unit pcs whole» there is no half piece. A division or a rate is rounded in plain sight before it is stored: «ceil» if it has to be enough, «floor» if it is how many fit.', 'Units counted one by one'),
    'XU05': ('A unit put on by force', 'Multiplying by «1 pcs/motors» does not change the number, it only hides that a value was missing; and what depends on the material (pieces per pallet, pieces per motor) is a value of each material, not a conversion.', 'Units of measure'),
    'XU03': ('A conversion that cannot be done', 'A conversion is declared once, with a factor greater than zero (unit min = 60 s), and is used with «as». The number has to be in a unit that converts to the target one; dates are not converted.', 'Units of measure'),
    'XV03': ('A value dated in the future', 'A value is counted or calculated today: in a change, its date is the clock of the model (or the constant of «at»); in the initial data, it is not later than the day the clock starts.', 'Values that expire'),
    'XP01': ('A property that tests itself', 'If the reference of a property uses a function that the tested code also uses inside, an error in that function comes out the same on both sides. That function needs its anchor: an equality that fixes its value against something written by hand.', 'A property does not test itself'),
    'XV05': ('An expired value that does not say of what', 'In a tool, a function that returns or receives expired values says which field they may come from: «-> Float h expired by standard». That way another expired value does not get in unnoticed.', 'Values that expire'),
    'XV04': ('An expired value of another field', 'A result or a parameter «expired by standard» only accepts expired values of that field. If another one arrives, either open it with «match ... at» and use the Current branch, or add it to the mark: «expired by standard or pieces».', 'Values that expire'),
    'XV01': ('A value that expires is opened the wrong way', 'A value with a lifetime is opened with «match x.c at TODAY» (or «at m.today»), with its two cases, or read openly with «though expired». The clock only moves forward.', 'Values that expire'),
    'XV02': ('A new date without a new value', 'Renewing the date of a value that expires needs the new value that was calculated or counted on it.', 'Values that expire'),
    'XF01': ('A date used as a duration, or the other way round', 'A date plus days is a date; a date minus another is days. Two dates are not added, a date is not scaled, and a date and days are not compared. If the program measures time in another unit, like hours, read that unit where it says days: the hour of the clock minus the hour of a count is hours.', 'Dates and durations'),
    'XU01': ('Units that do not match', 'Adding, subtracting, comparing, storing and passing to a function need the same unit. Multiplying and dividing combine units.', 'Units of measure'),
    'XO01': ('A number with a less firm origin than the one asked for', 'Measured (it was counted) is firmer than reported (someone said so), assumed (it was estimated) and expired. A marked field, parameter or result accepts up to its mark.', 'Where a number comes from'),
    'XC01': ('An incomplete match', 'A match handles every possible case, and none is left over.', 'Match: complete cases'),
    'XT01': ('Types that do not match', 'A value is not of the type expected in that place.', 'Basic types'),
}

# códigos que son avisos: no cambian ningún valor; en una herramienta bloquean igual que un error
AVISOS = {'XU04', 'XU06', 'XV05', 'XP01'}
AVISOS_SUAVES = {'XP01'}     # se dicen y no bloquean, ni en una herramienta


class Diagnostico:
    def __init__(self, linea, mensaje, columnas=None):
        self.linea, self.mensaje, self.columnas = linea, mensaje, columnas
        for codigo, familia, patron, titulo, _, seccion in CODIGOS:
            if re.search(patron, mensaje):
                self.codigo, self.familia, self.titulo, self.seccion = codigo, familia, titulo, seccion
                break

    def texto(self, fuente=None, idioma='es'):
        # el código se reconoce por el mensaje en español; al mostrarlo sale en el idioma del programa
        mensaje = traducir_mensaje(self.mensaje, idioma)
        renglon, aviso = ('line', 'warning') if idioma == 'en' else ('línea', 'aviso')
        cab = f'{renglon} {self.linea} · {self.codigo}{" · " + aviso if self.codigo in AVISOS else ""} · {mensaje}'
        if not fuente or not self.linea:
            return cab
        renglones = fuente.split('\n')
        if not 1 <= self.linea <= len(renglones):
            return cab
        r = renglones[self.linea - 1]
        out = [cab, f'{self.linea:>6} | {r}']
        if self.columnas and 0 <= self.columnas[0] < self.columnas[1] <= len(r):
            # el compilador sabe qué columnas ocupa lo que el error señala
            out.append(' ' * 6 + ' | ' + ' ' * self.columnas[0] + '^' * (self.columnas[1] - self.columnas[0]))
            return '\n'.join(out)
        # si no, marca debajo del primer nombre entre «» del mensaje que aparece en el renglón
        for nombre in re.findall(r'«([^»]+)»', mensaje):
            i = r.find(nombre)
            if nombre.strip() and i >= 0:
                out.append(' ' * 6 + ' | ' + ' ' * i + '^' * len(nombre))
                break
        return '\n'.join(out)


def diagnosticos(error):
    """Los diagnósticos de un ErrorCompilacion (o de su texto), en el orden en que salieron."""
    out = []
    columnas = getattr(error, 'columnas', None) or []
    for k, renglon in enumerate(str(error).split('\n')):
        m = re.match(r'línea (\d+): (.*)', renglon)
        if m:
            out.append(Diagnostico(int(m.group(1)), m.group(2), columnas[k] if k < len(columnas) else None))
        elif renglon.strip():
            out.append(Diagnostico(0, renglon.strip()))
    return out


def explicar(codigo, idioma='es'):
    c = codigo.upper()
    if idioma == 'en' and c in CODIGOS_EN:
        titulo, explicacion, seccion = CODIGOS_EN[c]
        return f'{c} · {titulo}\n\n{explicacion}\n\nIn the guide: «{seccion}».'
    if idioma == 'en':
        return f'There is no code {codigo}. The codes are: ' + ', '.join(CODIGOS_EN)
    for k, familia, _, titulo, explicacion, seccion in CODIGOS:
        if k == c:
            return f'{k} · {titulo}\n\n{explicacion}\n\nEn la guía: «{seccion}».'
    return f'No hay un código {codigo}. Los códigos son: ' + ', '.join(k for k, *_ in CODIGOS)
