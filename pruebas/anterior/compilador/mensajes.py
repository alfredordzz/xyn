"""Mensajes: lo que dice el compilador, en el idioma del programa.

Las demás etapas escriben sus mensajes en español, y por el texto en español se reconoce su código (XU01...).
Esta etapa los traduce al mostrarlos: cada plantilla del compilador tiene aquí su versión en inglés, con los
huecos numerados en el orden en que aparecen. Una prueba recorre el código y exige que no falte ninguna.
Los nombres que llegan en los huecos están como en el árbol («fecha»), y salen como en el programa («date»).
"""
import re
from functools import lru_cache

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .lexico import CONTEXTUALES, LOCALES

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['MENSAJES', 'traducir_mensaje', 'traducir_valor']

EN = {
    'en {}, y el nombre de la columna «{}» dice «{}»':
        'in {0}, and the name of the column «{1}» says «{2}»',
    '«{}» arma «{}» dentro de la herramienta: ese evento solo llega de su entrada, con los rechazos que de verdad hubo':
        '«{0}» builds «{1}» inside the tool: that event only comes from its input, with the rejections there really were',
    'se llama como otra función del programa: dale otro nombre':
        'has the same name as another function of the program: give it another name',
    'necesita un módulo con anfitrión: lo que lee llega a la herramienta como un evento':
        'needs a module with a host: what it reads reaches the tool as an event',
    'lee números de punto flotante: declara «# numeros: flotante» en la cabecera':
        'reads floating-point numbers: declare «# numbers: float» in the header',
    'entrega «{}», y el evento no tiene ese caso':
        'delivers «{0}», and the event does not have that case',
    'necesita que «{}» lleve dos listas: los registros leídos y los rechazos, que son un registro con un Flotante (el renglón) y tres Texto (la columna, lo que decía y el motivo)':
        'needs «{0}» to carry two lists: the records that were read and the rejections, which are a record with one Float (the row) and three Text (the column, what it said and the reason)',
    'entrega «{}», y otra entrada ya lo entrega: cada entrada tiene su evento':
        'delivers «{0}», and another input already delivers it: each input has its own event',
    'la entrada «{}» {}':
        'the input «{0}» {1}',
    'entrega «{}», y el anfitrión le deja «{}»: un archivo reporta lo que alguien escribió, no cuenta nada ni regresa el día':
        'delivers «{0}», and the host allows it «{1}»: a file reports what someone wrote, it does not count anything or go back a day',
    'lee «{}» {}':
        'reads «{0}» {1}',
    'llena «{}», y «{}» no tiene ese campo':
        'fills «{0}», and «{1}» does not have that field',
    'llena «{}» dos veces':
        'fills «{0}» twice',
    'no dice de qué columna sale «{}»':
        'does not say which column «{0}» comes from',
    'de una columna sin nombre':
        'from a column with no name',
    'con «en» o «entre», que son para números, y el campo es Texto':
        'with «in» or «between», which are for numbers, and the field is Text',
    'con «o ""», y el campo ya dice qué pasa si falta: quita uno de los dos':
        'with «or ""», and the field already says what happens when it is missing: remove one of the two',
    'como «unica», y una clave no puede faltar':
        'as «unique», and a key cannot be missing',
    'con un valor repetido en «es»':
        'with a repeated value in «is»',
    'y el campo no es Texto ni Flotante: una entrada solo lee esos dos':
        'and the field is neither Text nor Float: an input only reads those two',
    'con «es», «o ""» o «unica», que son para textos, y el campo es un número. Un número que puede faltar se marca «o falta» en su tipo':
        'with «is», «or ""» or «unique», which are for texts, and the field is a number. A number that may be missing is marked «or missing» in its type',
    '«misma_clave» recibe 2 argumentos: las dos claves que se comparan':
        '«same_key» takes 2 arguments: the two keys to compare',
    '«misma_clave» compara dos Textos':
        '«same_key» compares two Texts',
    'como «unica con {}», y «{}» no es otra columna de texto de esta entrada':
        'as «unique with {0}», and «{1}» is not another text column of this input',
    'como fecha, y este programa no mide el tiempo en días: una entrada solo lee días del calendario':
        'as a date, and this program does not measure time in days: an input only reads calendar days',
    'como fecha, y el programa no dice qué día es cada número: agrega, por ejemplo, «fecha 1 es "2026-12-21"»':
        'as a date, and the program does not say which day each number is: add, for example, «date 1 is "2026-12-21"»',
    'como medido, y solo un número que alguien contó se dice «como medido», no un texto ni una fecha':
        'as measured, and only a number that someone counted is written «as measured», not a text or a date',
    'y el campo es un reloj: el día de hoy lo lleva la herramienta, no un archivo':
        'and the field is a clock: the tool keeps the current day, not a file',
    'trae la fecha de un conteo, y el modelo no tiene reloj: sin saber qué día es hoy, un conteo de mañana entraría sin que nadie lo note':
        'brings the date of a count, and the model has no clock: without knowing which day today is, a count from tomorrow would get in without anyone noticing',
    'el evento «{}» llega de un archivo y mueve el reloj: un archivo no adelanta el reloj, eso lo hace otro evento':
        'the event «{0}» comes from a file and moves the clock: a file does not move the clock forward, another event does that',
    '«{}» le pone fecha nueva a «{}» con lo que recibe en «{}», y aquí le llega un valor sacado del mismo «{}»: eso le alarga la vida sin volver a calcularlo':
        '«{0}» gives «{1}» a new date with what it receives in «{2}», and here it gets a value taken from the same «{3}»: that extends its life without calculating it again',
    'el calendario dice «{}», que no es un día: escríbelo como "2026-12-21"':
        'the calendar says «{0}», which is not a day: write it like "2026-12-21"',
    'el calendario numera un día con «{}»: un día completo lleva un número entero':
        'the calendar numbers a day with «{0}»: a full day has a whole number',
    'el calendario ya se dijo: un programa cuenta sus días desde un solo lugar':
        'the calendar was already given: a program counts its days from a single place',
    'y el campo es «medido»: lo que llega en un archivo alguien lo escribió, no lo contó esta herramienta. Si es un conteo, dilo a la vista con «como medido» en la columna; si no, márcalo «reportado»':
        'and the field is «measured»: what arrives in a file was written by someone, this tool did not count it. If it is a count, say so openly with «as measured» on the column; if not, mark it «reported»',
    'y el campo es «medido» y no vence: un conteo que llega en un archivo necesita la fecha en que se contó, «vale 10 dias desde contado»':
        'and the field is «measured» and does not expire: a count that arrives in a file needs the date it was counted, «valid 10 days since contado»',
    'y el campo es «medido»: dale el permiso a la vista, «cuenta: {}» en el anfitrión':
        'and the field is «measured»: give it the permission openly, «counts: {0}» in the host',
    'como medido, y el campo no está marcado «medido»':
        'as measured, and the field is not marked «measured»',
    'sin decir en qué unidad viene la columna: escribe «en {}», o la unidad del archivo si es otra':
        'without saying which unit the column uses: write «in {0}», or the unit of the file if it is another',
    'de la columna «{}», que ya se usa para «{}»':
        'from the column «{0}», which is already used for «{1}»',
    'dos veces de la columna «{}»':
        'twice from the column «{0}»',
    'y el campo no dice de dónde viene: márcalo «reportado», o «supuesto» si es una estimación':
        'and the field does not say where it comes from: mark it «reported», or «assumed» if it is an estimate',
    'en {}, y el campo no tiene unidad: ponla también en su tipo':
        'in {0}, and the field has no unit: put it in its type too',
    'entre dos límites al revés: el primero es el menor':
        'between two limits the wrong way round: the first one is the smaller',
    'en {}, y ninguna conversión lleva a {}':
        'in {0}, and no conversion leads to {1}',
    'con un límite en {}: los límites van en la unidad de la columna':
        'with a limit in {0}: the limits use the unit of the column',
    '«{}» recibe «{}» y tira los rechazos: ponles nombre y úsalos, para que se vea qué renglones del archivo no entraron':
        '«{0}» receives «{1}» and throws away the rejections: name them and use them, so that it shows which rows of the file did not get in',
    'con un límite sin unidad: escribe «{} {}»':
        'with a limit with no unit: write «{0} {1}»',
    'línea {}: la entrada «{}» lee «{}» en «{}», que no es una unidad declarada':
        'line {0}: the input «{1}» reads «{2}» in «{3}», which is not a declared unit',
    'línea {}: la entrada «{}» lee «{}» con un valor puesto cuando falta: solo se acepta o "", que dice que la celda puede venir vacía; lo que nadie escribió no se inventa':
        'line {0}: the input «{1}» reads «{2}» with a value filled in when it is missing: only or "" is accepted, which says that the cell may be empty; what nobody wrote is not made up',
    'línea {}: la línea termina en «{}» y no sigue nada':
        'line {0}: the line ends in «{1}» and nothing follows',
    'línea {}: «{}» se abre y nunca se cierra':
        'line {0}: «{1}» is opened and never closed',
    'línea {}: sangría inconsistente':
        'line {0}: inconsistent indentation',
    'línea {}: carácter inesperado {}':
        'line {0}: unexpected character {1}',
    'línea {}: «{}» es una palabra de Xyn en español, y este programa está en {}: si es la palabra del lenguaje, escribe «{}»; si es un nombre tuyo, usa otro':
        'line {0}: «{1}» is a Xyn word in Spanish, and this program is in {2}: if you mean the language word, write «{3}»; if it is a name of yours, choose another',
    'línea {}: «{}» no cierra nada abierto':
        'line {0}: «{1}» does not close anything open',
    'línea {}: «{}» cierra el «{}» de la línea {}, que necesita «{}»':
        'line {0}: «{1}» closes the «{2}» from line {3}, which needs «{4}»',
    'línea {}: expresión inesperada {}':
        'line {0}: unexpected expression {1}',
    'línea {}: se esperaba {} y llegó {}':
        'line {0}: expected {1} and got {2}',
    'línea {}: «{}» es palabra reservada y no puede ser nombre; usa otro nombre':
        'line {0}: «{1}» is a reserved word and cannot be a name; use another name',
    'línea {}: «vencido por ...» va en los parámetros y el resultado de una función; en un campo o en el dato de un caso, escribe solo «vencido»':
        'line {0}: «expired by ...» goes on the parameters and the result of a function; on a field or on the data of a case, write just «expired»',
    'línea {}: una búsqueda dice qué valores prueba con «con»: con a: Flotante entre 1 y 9':
        'line {0}: a search says which values it tries with «with»: with a: Float between 1 and 9',
    'línea {}: unir Hay y Falta en un mismo caso no decide nada: el dato puede faltar, y hay que decir qué hacer cuando está (Hay(q) -> ...) y cuando no (Falta -> ...), en dos casos':
        'line {0}: joining Known and Missing in one case decides nothing: the value may be missing, and you have to say what to do when it is there (Known(q) -> ...) and when it is not (Missing -> ...), in two cases',
    'línea {}: un «segun» no puede ir dentro de otra expresión (entre paréntesis, en una suma o como argumento): dale un nombre en su propio renglón (x = segun ...) o ponlo en una función':
        'line {0}: a «match» cannot go inside another expression (in parentheses, in a sum or as an argument): give it a name on its own line (x = match ...) or put it in a function',
    'línea {}: Xyn no tiene funciones como valor ni lambdas: escribe una función con nombre y llámala':
        'line {0}: Xyn has no functions as values and no lambdas: write a named function and call it',
    'línea {}: «{}» es palabra reservada y no puede usarse aquí como nombre; usa otro nombre':
        'line {0}: «{1}» is a reserved word and cannot be used here as a name; use another name',
    'línea {}: falta el caso {}: un dato que puede faltar puede estar o no, y hay que decir qué hacer en los dos':
        'line {0}: there is no case for {1}: a value that may be missing can be there or not, and you have to say what to do in both',
    'línea {}: «segun ... al» abre un campo con vigencia, como «segun m.demanda al HOY» o «segun e.a_mano al m.hoy»':
        'line {0}: «match ... at» opens a field that expires, like «match m.demand at TODAY» or «match e.on_hand at m.today»',
    'línea {}: falta el caso {}: un dato con vigencia puede estar vigente o vencido, y hay que decir qué hacer en los dos':
        'line {0}: there is no case for {1}: a value that expires can be current or expired, and you have to say what to do in both',
    'línea {}: el elemento y su posición necesitan nombres distintos':
        'line {0}: the element and its position need different names',
    'línea {}: falta «entonces» en el «si» de una línea':
        'line {0}: «then» is missing in the one-line «if»',
    'línea {}: un «si» de una línea necesita «sino»: si la condición no se cumple también hace falta un valor':
        'line {0}: a one-line «if» needs «else»: when the condition does not hold, a value is needed too',
    'línea {}: una fecha no se convierte: es un día del calendario, no una cantidad. Lo que se convierte son los días entre dos fechas':
        'line {0}: a date is not converted: it is a day on the calendar, not a quantity. What you convert is the days between two dates',
    'línea {}: «{}» ya está declarada: cada unidad se declara una sola vez y con una sola conversión, para que un mismo número no pueda valer dos cosas':
        'line {0}: «{1}» is already declared: each unit is declared once and with a single conversion, so that one number cannot be worth two things',
    'línea {}: el factor de «unidad {}» es negativo: una conversión dice cuántas de una unidad caben en otra, y es mayor que cero':
        'line {0}: the factor of «unit {1}» is negative: a conversion says how many of one unit fit in another, and is greater than zero',
    'línea {}: el factor de «unidad {}» es cero: una conversión dice cuántas de una unidad caben en otra, y es mayor que cero':
        'line {0}: the factor of «unit {1}» is zero: a conversion says how many of one unit fit in another, and is greater than zero',
    'línea {}: «{} = {} {}» convierte a «{}», que no se ha declarado: declara primero «unidad {}»':
        'line {0}: «{1} = {2} {3}» converts to «{4}», which has not been declared: declare «unit {5}» first',
    'línea {}: la vigencia se escribe «vale 30 dias desde fecha», o con otra unidad de tiempo declarada: «vale 2 h desde contado»':
        'line {0}: the lifetime is written «valid 30 days since date_field», or with another declared time unit: «valid 2 h since counted»',
    'línea {}: la vigencia se mide en «{}», que no se ha declarado: declara primero «unidad {}»':
        'line {0}: the lifetime is measured in «{1}», which has not been declared: declare «unit {2}» first',
    'línea {}: una vigencia en «{}» y otra en «{}» (línea {}): un programa mide el tiempo en una sola unidad, la de sus fechas y su reloj':
        'line {0}: one lifetime in «{1}» and another in «{2}» (line {3}): a program measures time in a single unit, that of its dates and its clock',
    'línea {}: la vigencia se escribe «vale 30 dias desde fecha»':
        'line {0}: the lifetime is written «valid 30 days since date_field»',
    'línea {}: «{}» puede faltar y también vence: por ahora un dato hace una de las dos cosas; si se sabe, vence; si no se sabe, falta':
        'line {0}: «{1}» may be missing and also expires: for now a value does one of the two; if it is known, it expires; if it is not known, it is missing',
    'línea {}: «{} = si ...» necesita un «sino»: si la condición no se cumple, {} también necesita un valor':
        'line {0}: «{1} = if ...» needs an «else»: when the condition does not hold, {2} needs a value too',
    'línea {}: «al ... es» pregunta por Vigente o Vencido, sin nombrar sus datos (para usarlos, abre el dato con «segun ... al»)':
        'line {0}: «at ... is» asks for Current or Expired, without naming their data (to use them, open the value with «match ... at»)',
    'línea {}: el estado y el elemento necesitan nombres distintos':
        'line {0}: the state and the element need different names',
    'línea {}: un recorrido que acumula termina después de su lista: no lleva «si», «por» ni otro «para»':
        'line {0}: a comprehension that accumulates ends after its list: it takes no «if», no «by» and no other «for»',
    'línea {}: un recorrido con un caso termina después de su filtro: no lleva «por» ni otro «para»':
        'line {0}: a comprehension over a case ends after its filter: it takes no «by» and no other «for»',
    'línea {}: un recorrido de dos listas a la par termina después de su filtro: no lleva «por» ni otro «para»':
        'line {0}: a comprehension over two lists in step ends after its filter: it takes no «by» and no other «for»',
    'línea {}: «por» no se usa con dos recorridos; ordena primero cada lista y después júntalas':
        'line {0}: «by» is not used with two comprehensions; sort each list first and combine them afterwards',
    'línea {}: cláusula desconocida {}':
        'line {0}: unknown clause {1}',
    'línea {}: un dato que puede faltar se abre con dos casos: Hay(q) y Falta':
        'line {0}: a value that may be missing is opened with two cases: Known(q) and Missing',
    'línea {}: «segun ... al» lleva dos casos: Vigente(d) y Vencido(d, dias)':
        'line {0}: «match ... at» takes two cases: Current(d) and Expired(d, days)',
    'línea {}: «como {}» ya no existe: lo único que cambia el origen de un número es contarlo («... como medido», donde se cuenta). Un dato más firme ya entra donde va uno {}, sin decir nada':
        'line {0}: «as {1}» no longer exists: the only thing that changes the origin of a number is counting it («... as measured», where it is counted). A firmer value already fits where a {2} one goes, without saying anything',
    'línea {}: «como {}»: «{}» no es una unidad declarada (las unidades son {}), ni un origen (medido, regreso)':
        'line {0}: «as {1}»: «{2}» is not a declared unit (the units are {3}), nor an origin (measured, rewind)',
    'línea {}: declaración inesperada {}':
        'line {0}: unexpected declaration {1}',
    'línea {}: «como {}»: ninguna conversión llega a {}. Si el número ya está en {}, quita el «como»; si es un número escrito, escríbelo con su unidad, como «20 {}»':
        'line {0}: «as {1}»: no conversion reaches {2}. If the number is already in {3}, remove the «as»; if it is a written number, write it with its unit, like «20 {4}»',
    'línea {}: Xyn no tiene índices de lista (xs[i]); usa ultimos(xs, n), largo, suma o un recorrido [... para x en xs]':
        'line {0}: Xyn has no list indexes (xs[i]); use last(xs, n), length, sum or a comprehension [... for x in xs]',
    'línea {}: «como {} desde {}»: no hay conversión declarada de {} a {}':
        'line {0}: «as {1} since {2}»: there is no declared conversion from {3} to {4}',
    'sin unidad':
        'no unit',
    'sin unidad conocida':
        'no known unit',
    'un número escrito':
        'a written number',
    ': escribe «... como {}»':
        ': write «... as {0}»',
    'une una lista de':
        'joins a list of',
    'una rama da':
        'one branch gives',
    'una acumulación junta':
        'an accumulation mixes',
    '«{}» promete un resultado {} y da {}{}':
        '«{0}» promises a result {1} and gives {2}{3}',
    '{} un número sin unidad con {}: ponle unidad al número (por ejemplo, «7 {}»), o, si es una posición o una proporción, divide lo que está en {} entre una cantidad de la misma unidad':
        '{0} a number with no unit with {1}: give the number a unit (for example, «7 {2}»), or, if it is a position or a proportion, divide what is in {3} by a quantity of the same unit',
    '{} {} con {}: las unidades no coinciden':
        '{0} {1} and {2}: the units do not match',
    ': hay un número en {} donde va uno en {}; conviértelo con «como {}» (un factor escrito a mano, como {}, no cambia la unidad)':
        ': there is a number in {0} where one in {1} goes; convert it with «as {2}» (a factor written by hand, like {3}, does not change the unit)',
    '«como {}» sobre una fecha: una fecha es un día del calendario y no se convierte; convierte los días entre dos fechas':
        '«as {0}» on a date: a date is a day on the calendar and is not converted; convert the days between two dates',
    '«como {}» no sabe de qué unidad convierte: el número no tiene unidad conocida; escribe «como {} desde ...»':
        '«as {0}» does not know which unit it converts from: the number has no known unit; write «as {1} since ...»',
    '«como {}» sobre un número que ya está en {}: quita el «como»':
        '«as {0}» on a number that is already in {1}: remove the «as»',
    '«como {}» recibe un número en {}, y a {} solo se convierte desde {}':
        '«as {0}» gets a number in {1}, and {2} is only reached from {3}',
    '{} una fecha con {}: a una fecha solo se le suman o restan {}':
        '{0} a date with {1}: only {2} can be added to or subtracted from a date',
    '{} una fecha: una fecha no se escala; usa los días entre dos fechas':
        '{0} a date: a date is not scaled; use the days between two dates',
    '«al» compara la fecha':
        '«at» compares the date',
    'una lista junta':
        'a list mixes',
    '«{}» promete un resultado {} y devuelve un número escrito sin unidad: escribe la unidad junto al número':
        '«{0}» promises a result {1} and returns a written number with no unit: write the unit next to the number',
    'la constante «{}» se mide {} y vale {}':
        'the constant «{0}» is measured {1} and is worth {2}',
    '«como {} desde {}» recibe un número en {}: quita el «desde», porque el número ya dice su unidad':
        '«as {0} since {1}» gets a number in {2}: remove the «since», because the number already says its unit',
    'suma dos fechas: a una fecha se le suman {}, no otra fecha':
        'adds two dates: you add {0} to a date, not another date',
    '{} se cuenta de uno en uno, en {}, y recibe {}: di hacia dónde se redondea, con «techo(...)» o «piso(...)», o guárdalo en un campo de otra unidad':
        '{0} is counted one by one, in {1}, and gets {2}: say which way it rounds, with «ceil(...)» or «floor(...)», or keep it in a field with another unit',
    'el dato {} de «{}»': 'value {0} of «{1}»',
    'el resultado de «{}»': 'the result of «{0}»',
    'la constante «{}»': 'the constant «{0}»',
    '«{}» de «{}»': '«{0}» of «{1}»',
    '{}, que trae decimales': '{0}, which has decimals',
    'el dato {} de «{}», que puede traer decimales': 'value {0} of «{1}», which may have decimals',
    '«{}», que trae decimales': '«{0}», which has decimals',
    '«.{}», que puede traer decimales': '«.{0}», which may have decimals',
    '«.{}», un campo sin unidad, que puede traer decimales (si es lo mismo que se cuenta, ponle la unidad al campo)':
        '«.{0}», a field without a unit, which may have decimals (if it is the same thing that is counted, give the field its unit)',
    '«{}», que puede traer decimales': '«{0}», which may have decimals',
    'una conversión a {}, que puede dar una fracción': 'a conversion to {0}, which may give a fraction',
    'una división, que puede dar una fracción': 'a division, which may give a fraction',
    'un número redondeado a decimales': 'a number rounded to decimals',
    'una raíz, que puede dar una fracción': 'a root, which may give a fraction',
    '«{} {}» no cambia el número, solo le cambia la unidad: si es una conversión, usa «como»; si depende del material, multiplica por el dato que lo dice (por ejemplo, las piezas por motor de cada parte)':
        '«{0} {1}» does not change the number, it only changes its unit: if it is a conversion, use «as»; if it depends on the material, multiply by the value that says so (for example, the pieces per motor of each part)',
    ' que vale 1)':
        ' that is worth 1)',
    '«{}» se mide {} y recibe {}{}':
        '«{0}» is measured {1} and gets {2}{3}',
    '«{}» junta':
        '«{0}» mixes',
    'el dato {} de «{}» se mide {} y recibe {}':
        'value {0} of «{1}» is measured {2} and gets {3}',
    'el caso compara':
        'the case compares',
    'los límites de «entre» juntan':
        'the limits of «between» mix',
    '«unidad {} = {} {}» no tiene una propiedad que la compare con el hecho escrito a mano: agrega una propiedad fija, por ejemplo «(1 {} como {}) == {} {}»':
        '«unit {0} = {1} {2}» has no property that compares it with the fact written by hand: add a fixed property, for example «(1 {3} as {4}) == {5} {6}»',
    '«unidad {} = {} {}» fija cuántas {} van en cada {}, y el campo «{}» dice que eso cambia con cada material: usa el dato, no una conversión':
        '«unit {0} = {1} {2}» fixes how many {3} go in each {4}, and the field «{5}» says that this changes with each material: use the field, not a conversion',
    'el texto pone «{}» junto a un número {}: escribe la unidad que es':
        'the text says «{0}» next to a number {1}: write the unit it is in',
    'resta una fecha a un número sin unidad: si ese número es un momento, como la hora del modelo o la de un conteo, márcalo «Flotante fecha»; si es una cantidad de tiempo, márcala «Flotante {}»':
        'subtracts a date from a number with no unit: if that number is a moment, like the hour of the model or of a count, mark it «Float date»; if it is an amount of time, mark it «Float {0}»',
    'resta una fecha a {}: se restan fechas entre sí, o {} a una fecha':
        'subtracts a date from {0}: you subtract dates from each other, or {1} from a date',
    '«al» abre «{}» con algo ':
        '«at» opens «{0}» with something ',
    ', y la fecha de ese dato es ':
        ', and the date of that value is ',
    ': «al» lleva el reloj del modelo, que es una fecha':
        ': «at» takes the clock of the model, which is a date',
    'una fecha':
        'a date',
    '; márcalo «Flotante fecha reloj»':
        '; mark it «Float date clock»',
    '«{}» recibe un uno con unidad ({}) para «{}», que no tiene unidad: no cambia el número, solo le cambia la unidad a lo que se multiplique con él':
        '«{0}» gets a one with a unit ({1}) for «{2}», which has no unit: it does not change the number, it only changes the unit of whatever is multiplied by it',
    '«{}» recibe un número {}: una posición o un tamaño en pantalla no tiene unidad; divide entre una cantidad de la misma unidad (por ejemplo, la capacidad) para sacar una proporción':
        '«{0}» gets a number {1}: a position or a size on screen has no unit; divide by a quantity of the same unit (for example, the capacity) to get a proportion',
    'el dato {} de «{}», «{}», se mide {}: escribe la unidad junto al número, «{}»':
        'value {0} of «{1}», «{2}», is measured {3}: write the unit next to the number, «{4}»',
    '«vale ...» de «{}» se mide {}: la vigencia se cuenta {}':
        '«valid ...» of «{0}» is measured {1}: the lifetime is counted {2}',
    '«{}», desde donde se cuenta la vigencia de «{}», es una duración ({}): la vigencia se cuenta desde una fecha, el día en que se contó o se calculó el dato':
        '«{0}», from which the lifetime of «{1}» is counted, is a duration ({2}): the lifetime is counted from a date, the day the value was counted or calculated',
    '; la conversión se usa en {} {}':
        '; the conversion is used on {0} {1}',
    'la línea':
        'line',
    'las líneas':
        'lines',
    '«{}: {}» se mide {}: escribe la unidad junto al número, «{}: {}»':
        '«{0}: {1}» is measured {2}: write the unit next to the number, «{3}: {4}»',
    ', o conviértelo si está en otra':
        ', or convert it if it is in another one',
    '«{}» recibe «{}» para «{}», que se mide {}: escribe la unidad junto al número, «{}»':
        '«{0}» gets «{1}» for «{2}», which is measured {3}: write the unit next to the number, «{4}»',
    '«{}» espera «{}» {} y recibe {}{}':
        '«{0}» expects «{1}» {2} and gets {3}{4}',
    '«{}», la fecha de «{}», se mide {}: márcala «Flotante fecha»':
        '«{0}», the date of «{1}», is measured {2}: mark it «Float date»',
    '«{}» espera «{}» sin unidad, un número puro, y recibe {}. Revisa primero lo que le pasas: ':
        '«{0}» expects «{1}» with no unit, a plain number, and gets {2}. Check what you pass it first: ',
    'si espera un día de la semana o un número de día, calcúlalo de la fecha (por ejemplo, restándole la fecha de origen); ':
        'if it expects a day of the week or a day number, work it out from the date (for example, by subtracting the starting date); ',
    'si espera una proporción, divide entre una cantidad de la misma unidad; ':
        'if it expects a proportion, divide by a quantity of the same unit; ',
    'solo si «{}» de verdad es {}, márcalo «Flotante {}» en la función':
        'only if «{0}» really is {1}, mark it «Float {2}» in the function',
    'una cantidad':
        'a quantity',
    '{}. Si este cálculo no debe usar el dato vencido, ábrelo con «segun ... al» y usa solo la rama Vigente; marcar «vencido» el campo, el parámetro o el resultado declara viejo todo lo que salga de ahí, y en una herramienta hay que decir de qué dato: «vencido por ...»':
        '{0}. If this calculation should not use the expired value, open it with «match ... at» and use only the Current branch; marking the field, the parameter or the result «expired» declares everything that comes out of it stale, and in a tool you have to say which value: «expired by ...»',
    '. Ábrelo con «segun ... al» y usa la rama Vigente; ampliar la marca a «vencido por {}» solo si este cálculo de verdad debe usar ese dato viejo, con una propiedad que lo diga':
        '. Open it with «match ... at» and use the Current branch; widen the mark to «expired by {0}» only if this calculation really must use that stale value, with a property that says so',
    'el caso Vencido de «segun ... .{} al»':
        'the Expired case of «match ... .{0} at»',
    '{} solo puede venir vencido por {}, y le llega un dato vencido de {}':
        '{0} can only be expired by {1}, and it gets an expired value of {2}',
    'el resultado de «{}»':
        'the result of «{0}»',
    '«segun ... al» abre datos con «{}» y con «{}»: todas las aperturas usan la misma fecha de hoy, o un dato vencido pasaría por vigente con la otra':
        '«match ... at» opens values with «{0}» and with «{1}»: every opening uses the same date for today, or a value expired by one would pass as current by the other',
    '«.{} aunque vencido»':
        '«.{0} though expired»',
    'un parámetro marcado «vencido» sin «por»':
        'a parameter marked «expired» with no «by»',
    '«como {}» no puede tomar un dato vencido: un dato vencido no se vuelve firme por decirlo, hay que recalcularlo':
        '«as {0}» cannot take an expired value: an expired value does not become firm by saying so, it has to be recalculated',
    '«al» lee el reloj de «{}», un registro armado aquí: lee el reloj del modelo que llega como parámetro':
        '«at» reads the clock of «{0}», a record built right here: read the clock of the model that comes in as a parameter',
    '«{}» promete datos hasta {}, y su resultado es {}':
        '«{0}» promises values up to {1}, and its result is {2}',
    '«{}» marca «{}» como «vencido» y no dice de qué dato puede venir: escribe «vencido por» y el campo':
        '«{0}» marks «{1}» as «expired» and does not say which value it may come from: write «expired by» and the field',
    'línea {}: «{}» ya tiene vigencia en {}; usa otro nombre de campo':
        'line {0}: «{1}» already has a lifetime in {2}; use another field name',
    '«como regreso» solo sirve para escribir un reloj con el de un día guardado (Deshacer): «hoy: f.hoy como regreso»':
        '«as rewind» is only for writing a clock with that of a saved day (Undo): «today: f.today as rewind»',
    '«como medido» toma un dato reportado: que alguien diga cuánto hay no es contarlo. Guarda en un campo aparte lo que la persona cuenta y escribe «como medido» sobre ese; el reportado sirve para comparar':
        '«as measured» takes a reported value: someone saying how much there is does not count it. Keep in a separate field what the person counts, and write «as measured» on that one; the reported value is for comparing',
    'el dato {} del evento «{}» no tiene marca y recibe uno {}: al atenderlo saldría medido; márcalo en el tipo del evento':
        'value {0} of the event «{1}» has no mark and gets a {2} one: when handled it would come out measured; mark it in the type of the event',
    '«como medido» toma una estimación (supuesto): una estimación no se cuenta, se recalcula. Guárdala en un campo «supuesto» sin «como medido»; contar es medir algo de fuera, como lo que llegó o lo que hay en el anaquel':
        '«as measured» takes an estimate (assumed): an estimate is not counted, it is recalculated. Keep it in an «assumed» field without «as measured»; to count is to measure something from outside, like what arrived or what is on the shelf',
    '«{}» es un reloj: solo avanza, con «x.{} + n» (n un número o constante que no sea negativo, o un nombre intermedio con esa suma), o empieza con una constante que no sea negativa en un registro nuevo; para volver a un día guardado (Deshacer), escribe «{}: f.{} como regreso», donde f es una foto cuyo «{}» solo se copia de otro reloj':
        '«{0}» is a clock: it only moves forward, with «x.{1} + n» (n a number or constant that is not negative, or an intermediate name with that sum), or it starts with a constant that is not negative in a new record; to go back to a saved day (Undo), write «{2}: f.{3} as rewind», where f is a snapshot whose «{4}» is only copied from another clock',
    'el campo «{}» no tiene marca y recibe un dato vencido: al leerlo se perdería la marca; si de verdad guarda un dato vencido, escríbelo en el tipo («{}: Flotante vencido»)':
        'the field «{0}» has no mark and gets an expired value: the mark would be lost when reading it; if it really keeps an expired value, write it in the type («{1}: Float expired»)',
    '«{}» de «{}»':
        '«{0}» of «{1}»',
    '«{}: {}», la fecha de «{}», queda después del día en que empieza el modelo ({}): en los datos iniciales, todo se contó o se calculó ese día o antes':
        '«{0}: {1}», the date of «{2}», is later than the day the model starts ({3}): in the initial data, everything was counted or calculated on that day or before',
    '. Si alguno no debe entrar, ábrelo con «segun ... al» y usa la rama Vigente':
        '. If one of them should not get in, open it with «match ... at» and use the Current branch',
    ', para que otro dato vencido no entre sin aviso':
        ', so that another expired value does not get in unnoticed',
    ', línea {}':
        ', line {0}',
    '«por» sigue a «vencido»: «{}» lo usa en ':
        '«by» follows «expired»: «{0}» uses it on ',
    'su resultado':
        'its result',
    '{} pone fecha nueva a «{}» con un valor sacado del mismo «{}»: eso le alarga la vida sin volver a calcularlo':
        '{0} gives «{1}» a new date with a value taken from the same «{2}»: that extends its life without calculating it again',
    'un registro nuevo':
        'a new record',
    'el campo «{}» no tiene marca y recibe un dato {}: al leerlo saldría medido; márcalo en el tipo (escribe «{}» después del tipo de «{}»), o si de verdad se contó, escribe «... como medido»':
        'the field «{0}» has no mark and gets a value that is {1}: it would read as measured; mark it in the type (write «{2}» after the type of «{3}»), or if it really was counted, write «... as measured»',
    'el dato {} de «{}» acepta hasta {}, y recibe uno {}':
        'value {0} of «{1}» accepts up to {2}, and gets one that is {3}',
    '«{}» no marca su resultado y le llegan datos vencidos: no dice de qué dato puede venir':
        '«{0}» does not mark its result and gets expired values: it does not say which value it may come from',
    '«{}» marca su resultado «vencido» y no dice de qué dato puede venir':
        '«{0}» marks its result «expired» and does not say which value it may come from',
    '«vencido por {}» en «{}»: «{}» no es un campo con vigencia ni un campo marcado «vencido»; nombra el campo cuyo dato puede llegar vencido':
        '«expired by {0}» in «{1}»: «{2}» is neither a field that expires nor a field marked «expired»; name the field whose value may arrive expired',
    '«{}» acepta en «{}» datos hasta {}, y recibe uno {}':
        '«{0}» accepts in «{1}» values up to {2}, and gets one that is {3}',
    '; si de verdad trabaja con esos datos viejos, márcalo «vencido por {}»':
        '; if it really works with those stale values, mark it «expired by {0}»',
    ': si de verdad trabaja con esos datos viejos, escribe «vencido por {}»; si alguno no debe entrar, ábrelo con «segun ... al»':
        ': if it really works with those stale values, write «expired by {0}»; if one of them should not get in, open it with «match ... at»',
    '«{}», la fecha de «{}», queda en el futuro: un dato se cuenta o se calcula hoy; escribe «{}: {}»':
        '«{0}», the date of «{1}», lies in the future: a value is counted or calculated today; write «{2}: {3}»',
    '{} pone fecha nueva a «{}» con un valor que no se acaba de contar: una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde se cuenta; si «{}» es una estimación que se recalcula (un pronóstico), márcalo «supuesto» en el tipo y escribe el valor recalculado':
        '{0} gives «{1}» a new date with a value that was not just counted: a new date needs a new count, written «... as measured» where it is counted; if «{2}» is an estimate that is recalculated (a forecast), mark it «assumed» in the type and write the recalculated value',
    'el campo «{}» acepta datos hasta {}, y recibe uno {}: ':
        'the field «{0}» accepts values up to {1}, and gets one that is {2}: ',
    '«{}» guarda «{}» en un campo que acepta hasta {}, y recibe uno {}':
        '«{0}» stores «{1}» in a field that accepts up to {2}, and gets one that is {3}',
    ': no le llega ningún dato vencido; márcalo «{}»':
        ': no expired value reaches it; mark it «{0}»',
    ': escribe «vencido por» y el campo':
        ': write «expired by» and the field',
    'el reloj ':
        'the clock ',
    '«con» pone en «{}», la fecha de «{}», un día escrito: en un cambio, la fecha de un dato que vence es el día de hoy, el reloj del modelo («{}: m.hoy»); un día escrito solo vale en los datos iniciales':
        '«with» sets «{0}», the date of «{1}», to a written day: in a change, the date of a value that expires is today, the clock of the model («{2}: m.today»); a written day is only valid in the initial data',
    '; un número escrito solo vale en un registro nuevo que no copia otro del mismo tipo':
        '; a written number is only valid in a new record that does not copy another of the same type',
    'márcalo «{}» en el tipo de «{}», o, si de verdad se contó, escribe «... como medido» donde se cuenta':
        'mark it «{0}» in the type of «{1}», or, if it really was counted, write «... as measured» where it is counted',
    'es un dato vencido':
        'it is an expired value',
    ': marca el parámetro o el campo':
        ': mark the parameter or the field',
    ' (a través de «{}»)':
        ' (through «{0}»)',
    'la propiedad «{}» compara con «{}»{}, y {} también la usa por dentro: si «{}» se equivoca, los dos lados se equivocan igual y la propiedad pasa. Escribe una propiedad que fije el valor de «{}» con valores escritos a mano, o una referencia que no la use':
        'the property «{0}» compares with «{1}»{2}, and {3} also uses it inside: if «{4}» is wrong, both sides are wrong in the same way and the property passes. Write a property that fixes the value of «{5}» with values written by hand, or a reference that does not use it',
    'sin tipo':
        'no type',
    'expresión no soportada: {}':
        'expression not supported: {0}',
    '{} mezcla Decimal con Flotante; convierte uno de los dos con decimal(...) o flotante(...)':
        '{0} mixes Decimal with Float; convert one of the two with decimal(...) or float(...)',
    'al anfitrión le falta: {}':
        'the host is missing: {0}',
    '; un Resultado puede ser un error: atiéndelo con segun o propágalo con ?':
        '; a Result may be an error: handle it with match or pass it on with ?',
    '«{}» declara {} pero su cuerpo da {}{}':
        '«{0}» declares {1} but its body gives {2}{3}',
    '«Falta» solo va como valor de un campo marcado «o falta»: un dato que falta no entra a una cuenta, una lista ni una función':
        '«Missing» is only the value of a field marked «or missing»: a missing value does not go into a calculation, a list or a function',
    'el anfitrión deja «{}» al evento «{}», y el evento no tiene ese caso':
        'the host allows «{0}» to the event «{1}», and the event has no such case',
    '«{}» llama a «{}»: dentro de la herramienta, cada evento llega una sola vez y por el anfitrión; llamar a «{}» con otro evento le saltaría sus permisos':
        '«{0}» calls «{1}»: inside the tool, each event arrives only once and through the host; calling «{2}» with another event would bypass its permissions',
    'el anfitrión nombra «{}» como {}, y no existe':
        'the host names «{0}» as {1}, and it does not exist',
    '«{}» debe tener la forma {} para servir como {}':
        '«{0}» must have the form {1} to serve as {2}',
    '«{}» tiene efectos ({}); en la frontera, solo el anfitrión los tiene':
        '«{0}» has effects ({1}); at the boundary, only the host has them',
    'registro de producción: «{}» necesita tipo de retorno':
        'production register: «{0}» needs a return type',
    'registro de producción: «{}» debe declarar sus efectos':
        'production register: «{0}» must declare its effects',
    '«requiere» de «{}» debe ser Bool':
        '«requires» of «{0}» must be Bool',
    '«asegura» de «{}» debe ser Bool':
        '«ensures» of «{0}» must be Bool',
    '«{}» declara efectos: {}, pero usa: {}':
        '«{0}» declares effects: {1}, but uses: {2}',
    '«{}» de {} no está marcado «o falta»: la rama Falta nunca se usaría. Márcalo en el tipo si de verdad puede no saberse, o léelo directamente':
        '«{0}» of {1} is not marked «or missing»: the Missing branch would never be used. Mark it in the type if it really may be unknown, or read it directly',
    '«Falta» solo existe en un programa con algún campo marcado «o falta»: márcalo en el tipo si de verdad puede no saberse':
        '«Missing» only exists in a program with some field marked «or missing»: mark it in the type if it really may be unknown',
    'nombre desconocido «{}»':
        'unknown name «{0}»',
    '«como {}» convierte un número, y esto es {}':
        '«as {0}» converts a number, and this is {1}',
    '«como {}» cambia el origen de un número, y esto es {}':
        '«as {0}» changes the origin of a number, and this is {1}',
    'no se puede negar un {}':
        'a {0} cannot be negated',
    '? solo se usa con Resultado, no con {}':
        '? is only used with Result, not with {0}',
    '? propaga un error, así que la función debe devolver Resultado':
        '? passes on an error, so the function must return Result',
    '«{}» recibe {} argumentos y se le dieron {}':
        '«{0}» takes {1} arguments and was given {2}',
    '«{}» no es un registro':
        '«{0}» is not a record',
    'a {} le faltan los campos: {}':
        '{0} is missing the fields: {1}',
    '{} no tiene campos':
        '{0} has no fields',
    '{} no tiene el campo «{}»':
        '{0} has no field «{1}»',
    '«{}» de {} puede faltar: ábrelo con «segun x.{}» y los casos Hay(q) y Falta, para decir qué hacer cuando no se sabe':
        '«{0}» of {1} may be missing: open it with «match x.{2}» and the cases Known(q) and Missing, to say what to do when it is not known',
    '«{}» de {} vale {} días desde «{}»: ábrelo con «segun x.{} al HOY» (o con el reloj, «al m.hoy»), con los casos Vigente(d) y Vencido(d, dias), o léelo a la vista con «x.{} aunque vencido»':
        '«{0}» of {1} is valid {2} days since «{3}»: open it with «match x.{4} at TODAY» (or with the clock, «at m.today»), with the cases Current(d) and Expired(d, days), or read it openly with «x.{5} though expired»',
    '«para ... en» recorre una Lista, no {}':
        '«for ... in» goes over a List, not {0}',
    'el estado «{}» empieza como {} y el paso siguiente da {}; deben ser del mismo tipo':
        'the state «{0}» starts as {1} and the next step gives {2}; they must be of the same type',
    'la condición de «si» debe ser Bool y es {}':
        'the condition of «if» must be Bool and is {0}',
    'las ramas de «si» dan {} y {}':
        'the branches of «if» give {0} and {1}',
    '«segun ... al» abre un campo con vigencia, y «{}» de {} no la tiene':
        '«match ... at» opens a field that expires, and «{0}» of {1} does not',
    'un caso unido con «|» no puede tomar datos con nombres; usa casos separados':
        'a case joined with «|» cannot take data with names; use separate cases',
    'los casos de «segun» dan tipos distintos: {} y {}':
        'the cases of «match» give different types: {0} and {1}',
    'registro de producción: el parámetro «{}» de «{}» necesita tipo':
        'production register: the parameter «{0}» of «{1}» needs a type',
    '++ no puede unir {} con {}':
        '++ cannot join {0} with {1}',
    'no se puede comparar {} con {}':
        '{0} cannot be compared with {1}',
    '{} necesita un número o un texto y recibió {}':
        '{0} needs a number or a text and got {1}',
    '? propaga {} pero la función devuelve errores {}':
        '? passes on {0} but the function returns errors {1}',
    '«aplanar» recibe 1 argumento: una lista de listas':
        '«flatten» takes 1 argument: a list of lists',
    '«aplanar» recibe una lista de listas, no {}':
        '«flatten» takes a list of lists, not {0}',
    '«{}» recibe 1 argumento: una lista de afirmaciones':
        '«{0}» takes 1 argument: a list of statements',
    '«{}» recibe 1 argumento: una lista de figuras':
        '«{0}» takes 1 argument: a list of figures',
    '«suma» recibe 1 argumento':
        '«sum» takes 1 argument',
    '«{}» recibe 2 argumentos: la lista y el valor para cuando está vacía':
        '«{0}» takes 2 arguments: the list and the value for when it is empty',
    '«casi_igual» recibe 2 números':
        '«almost_equal» takes 2 numbers',
    '«{}» recibe 1 argumento: un texto':
        '«{0}» takes 1 argument: a text',
    '«{}» recibe 2 argumentos: el texto y la parte que se busca':
        '«{0}» takes 2 arguments: the text and the part to look for',
    '«{}» recibe una Lista, no {}':
        '«{0}» takes a List, not {1}',
    ' (es un Resultado: usa ? o segun)':
        ' (it is a Result: use ? or match)',
    'argumento {} de «{}»: se esperaba {} y llegó {}{}':
        'argument {0} of «{1}»: expected {2} and got {3}{4}',
    '«con» solo actualiza registros, no {}':
        '«with» only updates records, not {0}',
    '«con» cambia «{}» sin cambiar «{}»: una fecha nueva necesita el dato nuevo que se calculó en ella':
        '«with» changes «{0}» without changing «{1}»: a new date needs the new value that was calculated on it',
    'una lista mezcla {} con {}':
        'a list mixes {0} with {1}',
    'en «para Caso(...) en» va un caso con sus datos entre paréntesis, como Elegir(h)':
        '«for Case(...) in» takes a case with its data in parentheses, like Choose(h)',
    'el filtro de «para ... en ... si» debe ser Bool, no {}':
        'the filter of «for ... in ... if» must be Bool, not {0}',
    '«para ... en» recorre listas, y «{}» va sobre {}':
        '«for ... in» goes over lists, and «{0}» goes over {1}',
    '«por» ordena por números o textos, no por {}':
        '«by» sorts by numbers or texts, not by {0}',
    'esta línea calcula un valor que nadie usa; si debía seguir a la de arriba, falta un operador al final de esa línea (por ejemplo «++»)':
        'this line calculates a value that nobody uses; if it was meant to continue the one above, an operator is missing at the end of that line (for example «++»)',
    '«{}» no es un caso de {}':
        '«{0}» is not a case of {1}',
    '«segun» tiene casos después del caso que toma todo lo demás; nunca se usarían':
        '«match» has cases after the one that takes everything else; they would never be used',
    'listas de {} o más elementos ([x, ...resto])':
        'lists of {0} or more elements ([x, ...rest])',
    '«segun» sobre una lista no cubre todos los largos; faltan: {}':
        '«match» on a list does not cover every length; missing: {0}',
    '«segun» no cubre todos los casos; faltan: {}':
        '«match» does not cover every case; missing: {0}',
    'la constante «{}» declara {} y vale {}':
        'the constant «{0}» is declared {1} and its value is {2}',
    'el evento «{}» llega a «{}» ({}), y el anfitrión no se lo deja: escribe «{}: {}» en el anfitrión si de verdad le toca, o quita la llamada de esa rama':
        'the event «{0}» reaches «{1}» ({2}), and the host does not allow it: write «{3}: {4}» in the host if it really should, or remove the call from that branch',
    ' (los textos se unen con ++)':
        ' (texts are joined with ++)',
    'la operación {} necesita un número y recibió {}{}':
        'the operation {0} needs a number and got {1}{2}',
    '++ une textos y recibió {}':
        '++ joins texts and got {0}',
    '{} compara dos números o dos textos, y recibió {} y {}':
        '{0} compares two numbers or two texts, and got {1} and {2}',
    '«{}» recibe una Lista[Bool], no {}':
        '«{0}» takes a List[Bool], not {1}',
    '«{}» recibe una Lista[Figura], no {}':
        '«{0}» takes a List[Figure], not {1}',
    '«suma» recibe una Lista de números, no {}':
        '«sum» takes a List of numbers, not {0}',
    '«{}» recibe una Lista de números, no {}':
        '«{0}» takes a List of numbers, not {1}',
    'el valor para la lista vacía de «{}» debe ser un número, no {}':
        'the value for the empty list in «{0}» must be a number, not {1}',
    '«casi_igual» compara números, no {}':
        '«almost_equal» compares numbers, not {0}',
    '«juntar» recibe 2 argumentos: la lista de textos y el texto que va entre ellos':
        '«join» takes 2 arguments: the list of texts and the text that goes between them',
    '«{}» recibe un Texto, no {}':
        '«{0}» takes a Text, not {1}',
    '«rango» recibe 1 argumento: rango(n) da 0, 1, ..., n-1; para los últimos valores usa ultimos(xs, n)':
        '«range» takes 1 argument: range(n) gives 0, 1, ..., n-1; for the last values use last(xs, n)',
    'función desconocida «{}»':
        'unknown function «{0}»',
    '«{}: Falta»: el campo «{}» de {} no puede faltar; márcalo «o falta» en el tipo si de verdad puede no saberse':
        '«{0}: Missing»: the field «{1}» of {2} cannot be missing; mark it «or missing» in the type if it really may be unknown',
    'el campo «{}» de {} es {} y recibió {}':
        'the field «{0}» of {1} is {2} and got {3}',
    '«es» solo pregunta por el caso: no puede tomar datos con nombres; usa «_» o «(..)»':
        '«is» only asks for the case: it cannot take data with names; use «_» or «(..)»',
    'el caso {} es {} y el «segun» es sobre {}':
        'the case {0} is {1} and the «match» is on {2}',
    'el caso {} aparece dos veces en el «segun»':
        'the case {0} appears twice in the «match»',
    '«segun» sobre {} necesita un último caso con un nombre que tome cualquier otro valor, por ejemplo «otro -> ...»':
        '«match» on {0} needs a last case with a name that takes any other value, for example «other -> ...»',
    '«al» solo pregunta por hoy o por un día que viene: restar o sumar un número negativo ({}) haría pasar por vigente un dato vencido':
        '«at» only asks about today or a day to come: subtracting or adding a negative number ({0}) would pass off an expired value as current',
    '«al {}» usa un nombre local: abre el dato con el reloj del modelo (como m.hoy) o con una constante del programa, como HOY':
        '«at {0}» uses a local name: open the value with the clock of the model (like m.today) or with a constant of the program, like TODAY',
    'decir que algo se contó':
        'saying that something was counted',
    'regresar el día':
        'going back a day',
    'recalcular una estimación':
        'recalculating an estimate',
    '«juntar» recibe una Lista de textos, no {}':
        '«join» takes a List of texts, not {0}',
    'el separador de «juntar» debe ser un Texto, no {}':
        'the separator of «join» must be a Text, not {0}',
    '«{}» recibe dos Textos, no {}':
        '«{0}» takes two Texts, not {1}',
    '«{}» no es un caso de ningún tipo':
        '«{0}» is not a case of any type',
    'un caso unido con «|» no puede tomar un valor con un nombre':
        'a case joined with «|» cannot take a value with a name',
    'listas de {} elemento':
        'lists of {0} element',
    '«segun» no cubre todos los casos de {}; faltan: {}':
        '«match» does not cover every case of {0}; missing: {1}',
    '«al» suma al reloj «{}», que es un nombre local: escribe el número o una constante del programa, para que se vea que no es negativo':
        '«at» adds «{0}» to the clock, which is a local name: write the number or a constant of the program, so that it is plain that it is not negative',
    '«al» suma al reloj «{}»: solo se puede sumar un número escrito o una constante del programa que no sean negativos':
        '«at» adds «{0}» to the clock: only a written number or a constant of the program that is not negative can be added',
    '«al» lee la fecha de una llamada ({}): lee el reloj del modelo que llega como parámetro, como m.hoy':
        '«at» reads the date from a call ({0}): read the clock of the model that comes in as a parameter, like m.today',
    'la fecha de «segun ... al» tiene que ser una constante del programa (como HOY) o un campo declarado «reloj» (como m.hoy): con otra fecha cualquier dato pasaría por vigente':
        'the date of «match ... at» has to be a constant of the program (like TODAY) or a field declared «clock» (like m.today): with another date, any value would pass as current',
    'la propiedad «{}» debe ser Bool y es {}':
        'the property «{0}» must be Bool and is {1}',
    '«{}» lleva {} datos y el patrón tiene {}':
        '«{0}» carries {1} values and the pattern has {2}',
    'en un recorrido, los datos del caso se toman con nombres o «_»; para elegir por valor usa el filtro «si»':
        'in a comprehension, the data of the case are taken with names or «_»; to choose by value use the filter «if»',
    '«es» compara {} con {}':
        '«is» compares {0} with {1}',
    'un patrón de lista solo aplica a una Lista, no a {}':
        'a list pattern only applies to a List, not to {0}',
    'para una Lista usa los patrones [], [x], [x, ...resto] o un nombre que la tome completa':
        'for a List use the patterns [], [x], [x, ...rest] or a name that takes it whole',
    '«{}»: «entre» solo se usa con variables numéricas':
        '«{0}»: «between» is only used with numeric variables',
    '«{}: Recorrido» necesita un módulo con anfitrión: un recorrido son clics sobre lo que la herramienta dibuja':
        '«{0}: Path» needs a module with a host: a path is a series of clicks on what the tool draws',
    '«{}»: los límites de «entre» deben ser números':
        '«{0}»: the limits of «between» must be numbers',
    'para un Resultado usa los patrones ok(...) y error(...)':
        'for a Result use the patterns ok(...) and error(...)',
    'ok(...) y error(...) solo aplican a Resultado, no a {}':
        'ok(...) and error(...) only apply to Result, not to {0}',
    'el programa':
        'the program',
    'no sé evaluar {}':
        'I do not know how to evaluate {0}',
    'segun sin caso: el verificador debió impedirlo':
        'match with no case: the checker should have prevented it',
    'contrato roto: «{}» requiere {}, y «{}» lo llamó con ':
        'contract broken: «{0}» requires {1}, and «{2}» called it with ',
    'rango: la lista no cabe':
        'range: the list does not fit',
    'contrato roto: «{}» asegura {} y devolvió {}':
        'contract broken: «{0}» ensures {1} and returned {2}',
    'una función se llama a sí misma sin terminar':
        'a function calls itself without ending',
    'no sé generar valores de tipo {}':
        'I do not know how to generate values of type {0}',
    'la herramienta no declara su interfaz de pruebas: falta una línea «# pruebas: f, g» en su cabecera':
        'the tool does not declare its test interface: a line «# tests: f, g» is missing in its header',
    '«# pruebas:» nombra «{}», que no es una función de la herramienta':
        '«# tests:» names «{0}», which is not a function of the tool',
    'línea {} de las pruebas: «{}» no está en la interfaz de pruebas de la herramienta (# pruebas: {})':
        'line {0} of the tests: «{1}» is not in the test interface of the tool (# tests: {2})',
    'línea {} de las pruebas: el tipo «{}» no está en la interfaz de pruebas de la herramienta':
        'line {0} of the tests: the type «{1}» is not in the test interface of the tool',
    'línea {} de las pruebas: «{}» es un caso de {}, que no está en la interfaz de pruebas':
        'line {0} of the tests: «{1}» is a case of {2}, which is not in the test interface',
    'la traducción a {} no da el mismo árbol: es un error del traductor':
        'the translation to {0} does not give the same tree: this is a bug in the translator',
    'línea {}: «{}» es un nombre de este programa, y en {} es una palabra de Xyn («{}» en español): cámbiale el nombre antes de traducir':
        'line {0}: «{1}» is a name in this program, and in {2} it is a Xyn word («{3}» in Spanish): rename it before translating',
    'línea {}: «{}» es un nombre de este programa, y en {} es una palabra de Xyn: cámbiale el nombre antes de traducir':
        'line {0}: «{1}» is a name in this program, and in {2} it is a Xyn word: rename it before translating',
}

# trozos de una o dos palabras, y los que se arman con otros trozos
EN_TROZOS = {
    'sin unidad': 'no unit', 'suma': 'adds', 'resta': 'subtracts', 'compara': 'compares', 'multiplica': 'multiplies',
    'divide': 'divides', 'inglés': 'English', "'NL'": 'the end of the line', "'INDENT'": 'an indented block', "'DEDENT'": 'the end of the block',
    "'EOF'": 'the end of the program', "'name'": 'a name', "'num'": 'a number', "'str'": 'a text',
    'alemán': 'German', 'español': 'Spanish', 'el programa': 'the program', 'recorrido': 'path', 'motivo': 'reason',
}
EN_ARMADOS = {
    'en {}': 'in {0}',
    ' (sale {})': ' (it comes {0})',
    'del caso Vencido de «segun ... .{} al», línea {} y {}': 'from the Expired case of «match ... .{0} at», line {1} and {2}',
    'del caso Vencido de «segun ... .{} al», línea {}': 'from the Expired case of «match ... .{0} at», line {1}',
    'de «.{} aunque vencido», línea {} y {}': 'from «.{0} though expired», line {1} and {2}',
    'de «.{} aunque vencido», línea {}': 'from «.{0} though expired», line {1}',
    'contrato roto: «{}» requiere {}': 'contract broken: «{0}» requires {1}',
    'contrato roto: «{}» asegura {}': 'contract broken: «{0}» ensures {1}',
    'listas de {} elementos': 'lists of {0} elements',
    '; la conversión se usa en la línea {}': '; the conversion is used on line {0}',
    '; la conversión se usa en las líneas {}': '; the conversion is used on lines {0}',
}
# «una lista junta pz con h»: el primer hueco de estas dos plantillas es otra plantilla de varias palabras
for _t in ('{} {} con {}: las unidades no coinciden', next(k for k in EN if k.startswith('{} un número sin unidad con {}'))):
    for _q in ('une una lista de', 'una rama da', 'una acumulación junta', 'una lista junta', '«al» compara la fecha',
               'el caso compara', 'los límites de «entre» juntan', '«{}» junta'):
        _h = _q.count('{}')
        EN_ARMADOS[_q + _t[2:]] = EN[_q] + re.sub(r'\{(\d)\}', lambda m: '{%d}' % (int(m.group(1)) - 1 + _h), EN[_t][3:])
MENSAJES = {'en': (EN, EN_TROZOS, EN_ARMADOS)}
# el título de una propiedad es texto del autor: se deja como está (mensaje -> hueco)
TITULOS = {'la propiedad «{}» compara con «{}»': 0, 'la propiedad «{}» debe ser Bool y es {}': 0}


@lru_cache(None)
def _patrones(idioma):
    plantillas, _, armados = MENSAJES[idioma]
    # «línea N: » se quita antes de buscar, del mensaje y de las plantillas que lo llevan
    todas = {}
    for es, t in {**plantillas, **armados}.items():
        if es.startswith('línea {}: '):
            es = es[len('línea {}: '):]
            t = re.sub(r'\{(\d+)\}', lambda m: '{%d}' % (int(m.group(1)) - 1), t[len('line {0}: '):])
        todas[es] = t
    out = []
    # primero la que más texto fijo tiene: es la que menos deja a los huecos
    for es in sorted(todas, key=lambda s: (-len(s.replace('{}', '')), s)):
        patron = '(.*?)'.join(map(re.escape, es.split('{}')))
        titulo = next((h for t, h in TITULOS.items() if es.startswith(t)), None)
        out.append((re.compile(patron + r'\Z', re.S),
                    re.compile(patron + r'(?P<resto>.+)\Z', re.S) if not es.endswith('{}') else None,
                    # las que empiezan con un signo siguen a otra cosa: «... vencido» + «. Ábrelo con ...»
                    re.compile(r'(?P<previo>.+?)' + patron + r'(?P<resto>.*)\Z', re.S) if es[0] in '.;:, ' else None,
                    todas[es], titulo))
    return out


def _llenar(en, huecos, titulo, idioma):
    return en.format(*(h if i == titulo else _trozo(h, idioma) for i, h in enumerate(huecos)))


def _codigo(t, idioma):
    """Un trozo de programa o un nombre: cada palabra del lenguaje, en el idioma de destino."""
    destino = LOCALES[idioma]
    def palabra(m):
        w = m.group('w')
        if w is None or w not in destino:
            return m.group()
        if w in CONTEXTUALES:
            # «y» entre dos valores es el operador; sola, el nombre de una coordenada
            if t[m.start() - 1:m.start()] == "'" == t[m.end():m.end() + 1]:
                return destino[w]              # «llegó 'o'»: la palabra que leyó el analizador
            antes, luego = t[:m.start()].rstrip(' '), t[m.end():]
            izq = bool(antes) and (antes[-1].isalnum() or antes[-1] in ')]»"_')
            der = bool(re.match(r' +[\w("\[«-]', luego))
            if not (der and (izq if w in 'yo' else not izq or antes.split()[-1] in LOCALES['es'])):
                return w
        return destino[w]
    return re.sub(r'"[^"]*"|(?P<w>[^\W\d]\w*)', palabra, t)


def _trozo(t, idioma):
    if not t:
        return t
    trozos = MENSAJES[idioma][1]
    if t in trozos:
        return trozos[t]
    if re.search(r', (?=listas de )', t):
        return ', '.join(_trozo(x, idioma) for x in re.split(r', (?=listas de )', t))
    r = _plantilla(t, idioma)
    if r is not None:
        return r
    for _, _, en_medio, en, titulo in _patrones(idioma):
        m = en_medio.match(t) if en_medio else None
        if m:
            return (_trozo(m.group('previo'), idioma) + _llenar(en, m.groups()[1:-1], titulo, idioma)
                    + _trozo(m.group('resto'), idioma))
    return _codigo(t, idioma)


def _plantilla(t, idioma):
    for entero, con_resto, _, en, titulo in _patrones(idioma):
        m = entero.match(t)
        if m:
            return _llenar(en, m.groups(), titulo, idioma)
        m = con_resto.match(t) if con_resto else None
        if m:
            resto = m.group('resto')
            r = _plantilla(resto, idioma)
            if r is None and (en.endswith(' ') or resto[0] in '.;:, '):
                r = _trozo(resto, idioma)
            if r is not None:
                return _llenar(en, m.groups()[:-1], titulo, idioma) + r
    return None


def traducir_mensaje(mensaje, idioma='es'):
    """El mensaje en el idioma del programa. Si alguno no tiene traducción, sale en español: nunca se pierde."""
    if idioma not in MENSAJES:
        return mensaje
    out = []
    for l in mensaje.split('\n'):
        m = re.match(r'línea (\d+): (.*)', l, re.S)
        cuerpo = m.group(2) if m else l
        r = (f'line {m.group(1)}: ' if m else '') + (_plantilla(cuerpo, idioma) or cuerpo)
        out.append(r)
    return '\n'.join(out)


def traducir_valor(t, idioma='es'):
    """Un valor o un trozo suelto, como los que se dan cuando falla una propiedad: «Vencido(3)» es «Expired(3)»."""
    return ' · '.join(_trozo(x, idioma) for x in t.split(' · ')) if idioma in MENSAJES else t
