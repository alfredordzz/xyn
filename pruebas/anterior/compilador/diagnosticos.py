"""Diagnósticos: cada error con un código, su renglón del programa y una explicación.

El verificador junta sus errores como «línea N: mensaje». Esta etapa los separa, les pone un código
estable (XU01, XE02...), muestra el renglón con una marca debajo de lo que el mensaje nombra entre «»,
y sabe explicar cada código con la sección de la guía que lo cuenta.
"""
import re

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['AVISOS', 'AVISOS_SUAVES', 'CODIGOS', 'Diagnostico', 'diagnosticos', 'explicar']

# código, familia, cómo reconocerlo en el mensaje, título, explicación, sección de la guía
CODIGOS = [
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
    ('XU05', 'unidades', r'solo le cambia la unidad|dice que eso cambia con cada material|uno con unidad',
     'Una unidad puesta a la fuerza',
     'Multiplicar por «1 pz/motores» no cambia el número, solo esconde que faltaba un dato; y lo que depende del material (piezas por tarima, piezas por motor) es un dato de cada material, no una conversión.',
     'Unidades de medida'),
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

    def texto(self, fuente=None):
        cab = f'línea {self.linea} · {self.codigo}{" · aviso" if self.codigo in AVISOS else ""} · {self.mensaje}'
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
        for nombre in re.findall(r'«([^»]+)»', self.mensaje):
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


def explicar(codigo):
    for c, familia, _, titulo, explicacion, seccion in CODIGOS:
        if c == codigo.upper():
            return f'{c} · {titulo}\n\n{explicacion}\n\nEn la guía: «{seccion}».'
    return f'No hay un código {codigo}. Los códigos son: ' + ', '.join(c for c, *_ in CODIGOS)
