// Anexo E. Diccionario de Xyn (edición 9.62). La columna de los otros idiomas sale de las tablas de compilador/lexico.py.
const DIC = [
 [
  "Archivo y declaraciones",
  [
   [
    "`# registro: produccion`",
    "`# register: produktion`\n`# register: production`",
    "Primera línea del archivo: el registro decide qué exige el verificador. En producción cada función declara tipos y efectos.",
    "`# registro: produccion`",
    "base"
   ],
   [
    "`# numeros: flotante`",
    "`# zahlen: gleitkomma`\n`# numbers: float`",
    "Segunda línea: todos los números del módulo son de punto flotante, como en JavaScript.",
    "`# numeros: flotante`",
    "antes de 9.5"
   ],
   [
    "`# pruebas: f, g`",
    "`# prüfungen: f, g`\n`# tests: f, g`",
    "Funciones que pueden usar las pruebas escritas por otro.",
    "`# pruebas: materiales_base, normalizar`",
    "9.20"
   ],
   [
    "`tipo`",
    "`typ`\n`type`",
    "Declara un tipo con casos o un registro.",
    "`tipo Envio = { guia: Texto }`",
    "base"
   ],
   [
    "`fn`",
    "igual",
    "Declara una función.",
    "`fn costo(e: Envio) -> Decimal`",
    "base"
   ],
   [
    "`efectos`",
    "`effekte`\n`effects`",
    "Qué toca la función fuera de sí misma. Obligatorio en producción.",
    "`efectos: ninguno`",
    "base"
   ],
   [
    "`ninguno`",
    "`keine`\n`none`",
    "La función no tiene efectos.",
    "`efectos: ninguno`",
    "base"
   ],
   [
    "`escribe`",
    "`schreibt`\n`writes`",
    "Efecto: la función escribe en pantalla.",
    "`efectos: escribe`",
    "base"
   ],
   [
    "`requiere`",
    "`erfordert`\n`requires`",
    "Condición de entrada: quien llama debe cumplirla.",
    "`requiere: b > 0`",
    "base"
   ],
   [
    "`asegura`",
    "`sichert`\n`ensures`",
    "Condición de salida, sobre `resultado`.",
    "`asegura: resultado >= 0`",
    "base"
   ],
   [
    "`resultado`",
    "`ergebnis`\n`result`",
    "En `asegura`, lo que devuelve la función.",
    "`asegura: resultado >= 0`",
    "base"
   ],
   [
    "`constante`",
    "`konstante`\n`constant`",
    "Un valor con nombre que no cambia.",
    "`constante HOY: Flotante = 355`",
    "base"
   ],
   [
    "`=`",
    "igual",
    "Solo en su línea, separa la firma del cuerpo; dentro del cuerpo, nombra un valor.",
    "`total = suma(xs)`",
    "base"
   ],
   [
    "`->`",
    "igual",
    "Tipo que devuelve una función; también separa un caso de su rama.",
    "`Aereo -> 18`",
    "base"
   ]
  ]
 ],
 [
  "Tipos",
  [
   [
    "`Decimal`",
    "`Dezimal`\n`Decimal`",
    "Número decimal exacto. El número por omisión.",
    "`0.95`",
    "base"
   ],
   [
    "`Flotante`",
    "`Gleitkomma`\n`Float`",
    "Número de punto flotante.",
    "`x: Flotante`",
    "base"
   ],
   [
    "`Texto`",
    "`Text`\n`Text`",
    "Texto entre comillas dobles.",
    "`\"Saltillo\"`",
    "base"
   ],
   [
    "`Bool`",
    "`Wahrheit`\n`Bool`",
    "Verdadero o falso.",
    "`listo: Bool`",
    "base"
   ],
   [
    "`verdadero, falso`",
    "`wahr, falsch`\n`true, false`",
    "Los dos valores de `Bool`.",
    "`vencida: falso`",
    "base"
   ],
   [
    "`Nada`",
    "`Nichts`\n`Nothing`",
    "Lo que devuelve una función que no devuelve nada.",
    "`-> Nada`",
    "base"
   ],
   [
    "`Lista[T]`",
    "`Liste[T]`\n`List[T]`",
    "Lista de valores del mismo tipo.",
    "`Lista[Orden]`",
    "base"
   ],
   [
    "`Resultado[T, E]`",
    "`Ergebnis[T, E]`\n`Result[T, E]`",
    "Un valor o un error; hay que atender los dos.",
    "`Resultado[Piezas, ErrorDatos]`",
    "base"
   ],
   [
    "`ok(v), error(E)`",
    "`ok(v), fehler(E)`\n`ok(v), error(E)`",
    "Construyen un `Resultado`.",
    "`error(SinPeso)`",
    "base"
   ],
   [
    "`?`",
    "igual",
    "Saca el valor de un `ok`; con un error, regresa ese error.",
    "`sigma = desviacion(d)?`",
    "base"
   ],
   [
    "`{ campo: T }`",
    "igual",
    "Registro: campos con nombre.",
    "`tipo Envio = { guia: Texto, kilos: Decimal }`",
    "base"
   ],
   [
    "`con`",
    "`mit`\n`with`",
    "Copia de un registro con cambios. En `buscar`, también presenta las variables.",
    "`e con { kilos: 40 }`",
    "base"
   ],
   [
    "`|`",
    "igual",
    "Separa los casos de un tipo; en un `segun` o `es`, une casos.",
    "`DiaMenos | DiaMas -> mover(o)`",
    "base"
   ]
  ]
 ],
 [
  "Decisiones",
  [
   [
    "`si, sino`",
    "`wenn, sonst`\n`if, else`",
    "Decisión en bloques. Palabras contextuales: `si` también puede ser un nombre.",
    "`si x > 10`\n`    \"alto\"`\n`sino`\n`    \"bajo\"`",
    "base"
   ],
   [
    "`si ... entonces ... sino`",
    "`wenn ... dann ... sonst`\n`if ... then ... else`",
    "Decisión que cabe en una expresión; el `sino` es obligatorio.",
    "`si excede entonces ROJO sino VERDE`",
    "9.12"
   ],
   [
    "`segun`",
    "`gemäß`\n`match`",
    "Separa un valor por sus casos; el verificador exige todos.",
    "`segun t`\n`    Terrestre -> 4.5`\n`    Aereo -> 18`",
    "base"
   ],
   [
    "`segun, ramas de varias líneas`",
    "`gemäß`\n`match`",
    "Una rama larga va debajo, con sangría, y termina con su valor.",
    "`Faltan(p, n) ->`\n`    base ++ texto(n)`",
    "9.9"
   ],
   [
    "`segun sobre números y textos`",
    "`gemäß`\n`match`",
    "Separa por valor; el último caso es un nombre que toma lo demás.",
    "`segun d`\n`    1 -> \"Lunes\"`\n`    otro -> \"Día\"`",
    "9.13"
   ],
   [
    "`_`",
    "igual",
    "Dato o caso que no se usa.",
    "`Faltan(_, n) -> n`",
    "9.13"
   ],
   [
    "`Caso(..)`",
    "igual",
    "El caso con los datos que traiga, sin nombrarlos.",
    "`Linea(..) -> []`",
    "9.14"
   ],
   [
    "`es`",
    "`ist`\n`is`",
    "Pregunta si un valor es de un caso. Da `Bool`.",
    "`e.estado es Parada`",
    "9.14"
   ],
   [
    "`[x, ...resto]`",
    "igual",
    "Patrón de lista: el primero y lo demás. También `[]`, `[x]` y `[x, y]`.",
    "`[x, ...resto] -> x`",
    "antes de 9.5"
   ],
   [
    "`y, o, no`",
    "`und, oder, nicht`\n`and, or, not`",
    "Operadores lógicos. Contextuales: también pueden ser nombres.",
    "`no a > b y c`",
    "base"
   ]
  ]
 ],
 [
  "Listas",
  [
   [
    "`para ... en`",
    "`für ... in`\n`for ... in`",
    "Recorrido: una lista nueva a partir de otra.",
    "`[e.kilos para e en envios]`",
    "base"
   ],
   [
    "`para ... en ... si`",
    "`für ... in ... wenn`\n`for ... in ... if`",
    "Recorrido con filtro.",
    "`[e para e en envios si e.kilos > 100]`",
    "base"
   ],
   [
    "`para a en xs para b en ys`",
    "`für a in xs für b in ys`\n`for a in xs for b in ys`",
    "Dos recorridos: todos los pares.",
    "`[a.folio para a en os para b en os si a.dia == b.dia]`",
    "9.6"
   ],
   [
    "`para x, k en xs`",
    "`für x, k in xs`\n`for x, k in xs`",
    "Recorrido con posición, contando desde 0.",
    "`[texto(k) para o, k en ordenes]`",
    "9.10"
   ],
   [
    "`para r, f en xs, ys`",
    "`für r, f in xs, ys`\n`for r, f in xs, ys`",
    "Dos listas a la par.",
    "`[r - f para r, f en reales, pronosticos]`",
    "9.17"
   ],
   [
    "`[f = inicio, ... para d en xs]`",
    "`[f = start, ... für d in xs]`\n`[f = start, ... for d in xs]`",
    "Recorrido que acumula un estado de un elemento al siguiente.",
    "`[f = d1, a * d + (1 - a) * f para d en demanda]`",
    "9.17"
   ],
   [
    "`para Caso(x) en xs`",
    "`für Caso(x) in xs`\n`for Caso(x) in xs`",
    "Recorrido con un caso: toma solo los elementos de ese caso.",
    "`[ev para Zona(_, _, _, _, ev) en figuras]`",
    "9.19"
   ],
   [
    "`por`",
    "`nach`\n`by`",
    "Forma en prueba: ordena un recorrido por claves.",
    "`[o para o en os por o.prioridad, o.folio]`",
    "9.11"
   ],
   [
    "`largo`",
    "`länge`\n`length`",
    "Cuántos elementos tiene una lista.",
    "`largo(ordenes)`",
    "9.16 o antes"
   ],
   [
    "`suma`",
    "`summe`\n`sum`",
    "Suma de una lista de números.",
    "`suma([o.kilos para o en os])`",
    "9.16 o antes"
   ],
   [
    "`primeros, ultimos`",
    "`erste, letzte`\n`first, last`",
    "Los primeros o los últimos n elementos.",
    "`ultimos(primeros(xs, k), 1)`",
    "9.16 o antes"
   ],
   [
    "`rango`",
    "`bereich`\n`range`",
    "La lista 0, 1, ..., n-1.",
    "`rango(12)`",
    "9.16 o antes"
   ],
   [
    "`aplanar`",
    "`abflachen`\n`flatten`",
    "Junta una lista de listas.",
    "`aplanar([fila(o) para o en os])`",
    "antes de 9.5"
   ],
   [
    "`todas, alguna`",
    "`jede, irgendeine`\n`every, any`",
    "Si todas o alguna de una lista de afirmaciones son verdaderas.",
    "`todas([o.cantidad > 0 para o en os])`",
    "9.8"
   ],
   [
    "`menor_de, mayor_de`",
    "`kleinstes_von, größtes_von`\n`smallest_of, largest_of`",
    "El menor o el mayor número; el segundo argumento es lo que dan con la lista vacía.",
    "`mayor_de([c.carga para c en dias], 0)`",
    "9.11"
   ],
   [
    "`++`",
    "igual",
    "Une dos textos o dos listas.",
    "`\"G\" ++ texto(n)`",
    "base"
   ]
  ]
 ],
 [
  "Números y textos",
  [
   [
    "`raiz, abs`",
    "`wurzel, betrag`\n`sqrt, abs`",
    "Raíz cuadrada y valor absoluto.",
    "`raiz(entrega)`",
    "base"
   ],
   [
    "`min, max, acotar`",
    "`min, max, begrenze`\n`min, max, clamp`",
    "El menor, el mayor, y un valor dentro de un rango.",
    "`acotar(x, 0, 100)`",
    "9.16 o antes"
   ],
   [
    "`techo, piso, redondear`",
    "`aufrunden, abrunden, runde`\n`ceil, floor, round`",
    "Redondeo hacia arriba, hacia abajo y a n decimales, con la mitad hacia arriba.",
    "`redondear(41.25, 1)`",
    "9.16 o antes"
   ],
   [
    "`casi_igual`",
    "`fast_gleich`\n`almost_equal`",
    "Iguales salvo el error de redondeo de los flotantes.",
    "`casi_igual(q / l * l, q)`",
    "9.23"
   ],
   [
    "`texto`",
    "`text`\n`text`",
    "Convierte un número en texto.",
    "`texto(12)`",
    "base"
   ],
   [
    "`incluye, empieza_con, termina_con`",
    "`enthält, beginnt_mit, endet_mit`\n`contains, starts_with, ends_with`",
    "Buscan una parte dentro de un texto.",
    "`termina_con(folio, \"-R\")`",
    "9.16 o antes"
   ],
   [
    "`mayusculas, palabras, juntar`",
    "`großbuchstaben, wörter, verbinde`\n`uppercase, words, join`",
    "Normalizan textos escritos de formas distintas.",
    "`juntar(palabras(mayusculas(t)), \" \")`",
    "9.18"
   ],
   [
    "`<, > sobre textos`",
    "igual",
    "Comparan textos por el código de sus caracteres.",
    "`\"MAT-1001\" < \"MAT-1010\"`",
    "9.18"
   ],
   [
    "`mostrar`",
    "`zeige`\n`show`",
    "Escribe un texto en pantalla; tiene el efecto `escribe`.",
    "`mostrar(texto(x))`",
    "base"
   ]
  ]
 ],
 [
  "Propiedades y búsquedas",
  [
   [
    "`propiedad`",
    "`eigenschaft`\n`property`",
    "Una afirmación que el verificador prueba.",
    "`propiedad \"un envío sin peso es un error\"`",
    "base"
   ],
   [
    "`para todo`",
    "`für alle`\n`for all`",
    "Variables que el verificador arma al azar, unas mil veces.",
    "`para todo k: Decimal`",
    "base"
   ],
   [
    "`propiedad sin para todo`",
    "`eigenschaft`\n`property`",
    "Caso fijo: se revisa una sola vez.",
    "`propiedad \"los 19 hallazgos\"`\n`    largo(hs) == 19`",
    "9.20"
   ],
   [
    "`entre ... y`",
    "`zwischen ... und`\n`between ... and`",
    "Rango de una variable de `para todo` o de `buscar`.",
    "`d: Flotante entre 1 y 5`",
    "9.8"
   ],
   [
    "`cuando`",
    "`falls`\n`when`",
    "Descarta los casos que no cumplen la condición antes de calcular.",
    "`para todo m: Material cuando m.lote > 0`",
    "9.22"
   ],
   [
    "`Recorrido`",
    "`Klickweg`\n`Path`",
    "Lista de clics que el verificador arma sobre la herramienta.",
    "`para todo r: Recorrido`",
    "9.5"
   ],
   [
    "`buscar ... con`",
    "`suche ... mit`\n`search ... with`",
    "Forma en prueba: pide valores con los que algo se cumple.",
    "`buscar \"α con MAPE < 5 %\"`\n`    con a: Flotante entre 1 y 9`",
    "9.21"
   ]
  ]
 ],
 [
  "Datos que vencen y origen",
  [
   [
    "`vale N dias desde f`",
    "`gilt N tage ab f`\n`valid N days since f`",
    "Un campo vale N días desde la fecha de otro campo.",
    "`demanda: Flotante vale 30 dias desde calculada`",
    "9.24"
   ],
   [
    "`segun x.c al HOY`",
    "`gemäß x.c am HOY`\n`match x.c at HOY`",
    "Abre un dato con vigencia; exige los dos casos. La fecha es una sola: una constante o el reloj del modelo.",
    "`segun m.demanda al HOY`",
    "9.24"
   ],
   [
    "`Vigente(d), Vencido(d, dias)`",
    "`Gueltig(d), Abgelaufen(d, tage)`\n`Current(d), Expired(d, days)`",
    "Los dos casos de un dato con vigencia.",
    "`Vencido(d, dias) -> 0`",
    "9.24"
   ],
   [
    "`aunque vencido`",
    "`obwohl abgelaufen`\n`though expired`",
    "Lee el dato sin abrirlo, a la vista de quien revisa.",
    "`m.demanda aunque vencido`",
    "9.24"
   ],
   [
    "`medido, reportado, supuesto`",
    "`gemessen, gemeldet, angenommen`\n`measured, reported, assumed`",
    "Origen de un número, de más firme a menos; en un campo, parámetro o resultado.",
    "`inventario: Flotante medido`",
    "9.25"
   ],
   [
    "`vencido (como marca)`",
    "`abgelaufen`\n`expired`",
    "El origen menos firme; un campo que de verdad guarda un dato vencido lo dice.",
    "`cobertura: Flotante vencido`",
    "9.25"
   ],
   [
    "`x.c al HOY es Vencido`",
    "`x.c am HOY ist Abgelaufen`\n`x.c at HOY is Expired`",
    "Pregunta corta: si un dato con vigencia venció, sin abrir los dos casos.",
    "`si m.demanda al HOY es Vencido`",
    "9.26"
   ],
   [
    "`reloj`",
    "`uhr`\n`clock`",
    "Campo del modelo que guarda el día; solo avanza, y `al` puede leerlo.",
    "`hoy: Flotante reloj`",
    "9.27"
   ],
   [
    "`como medido`",
    "`als gemessen`\n`as measured`",
    "Cambia el origen de un número a la vista, al contarlo; no acepta un dato vencido.",
    "`l.cantidad como medido`",
    "9.27"
   ],
   [
    "`Caso(Texto, Flotante medido)`",
    "`Caso(Text, Gleitkomma gemessen)`\n`Caso(Text, Float measured)`",
    "Marca de origen en los datos de un caso; se revisa al construirlo.",
    "`FaltaMedido(Texto, Flotante medido)`",
    "9.27"
   ],
   [
    "`como regreso`",
    "`als rückkehr`\n`as rewind`",
    "Lo único que regresa un reloj: el día guardado en una foto, en Deshacer.",
    "`hoy: f.hoy como regreso`",
    "9.29"
   ],
   [
    "`efectos: cuenta`",
    "`effekte: zählt`\n`effects: counts`",
    "Efecto de decir que algo se contó (`como medido`) o de poner fecha nueva a un dato que vence.",
    "`fn guardar_conteo(m: Mundo) -> Mundo`",
    "9.32"
   ],
   [
    "`efectos: recalcula`",
    "`effekte: schätzt_neu`\n`effects: recalculates`",
    "Efecto de recalcular una estimación que vence: renovar un dato `supuesto` sin contarlo.",
    "`fn recalcular(m: Mundo) -> Mundo`",
    "9.44"
   ],
   [
    "`recalcula:`",
    "`schätzt_neu:`\n`recalculates:`",
    "En el anfitrión: los eventos que pueden recalcular una estimación.",
    "`recalcula: Recalcular`",
    "9.44"
   ],
   [
    "`efectos: regresa`",
    "`effekte: geht_zurück`\n`effects: rewinds`",
    "Efecto de regresar el día: `como regreso`, volver al inicio o armar el modelo con un día escrito.",
    "`fn deshacer(m: Mundo) -> Mundo`",
    "9.32"
   ],
   [
    "`cuenta:` / `regresa:`",
    "`zählt:` / `geht_zurück:`\n`counts:` / `rewinds:`",
    "En el anfitrión: los eventos que pueden llegar a cada efecto.",
    "`cuenta: GuardarConteo`",
    "9.32"
   ],
   [
    "`unidad pz, dias`",
    "`einheit pz, tage`\n`unit pz, days`",
    "Declara unidades de medida; con `dias` también existe `fecha`.",
    "`unidad pz, dias, tarimas`",
    "9.33"
   ],
   [
    "`Flotante pz`",
    "`Gleitkomma pz`\n`Float pz`",
    "Un número que se mide en piezas; también `pz/tarimas`, `Lista[Flotante pz]`.",
    "`a_mano: Flotante pz medido`",
    "9.33"
   ],
   [
    "`Flotante fecha`",
    "`Gleitkomma datum`\n`Float date`",
    "Un día del calendario: más días da una fecha; menos otra fecha da días.",
    "`contado: Flotante fecha`",
    "9.34"
   ],
   [
    "`7 dias`",
    "`7 tage`\n`7 days`",
    "Un número escrito con su unidad, que se revisa como cualquier otro.",
    "`q - 20 pz`",
    "9.38"
   ],
   [
    "`unidad h = 60 min`",
    "`einheit h = 60 min`\n`unit h = 60 min`",
    "Declara una conversión con su factor; se encadenan.",
    "`unidad min = 60 s`",
    "9.38"
   ],
   [
    "`x como s`",
    "`x als s`\n`x as s`",
    "Convierte con el factor declarado; si hace falta, `como dias desde semanas`.",
    "`UNA_HORA como s`",
    "9.38"
   ],
   [
    "`o falta`",
    "`oder fehlt`\n`or missing`",
    "Marca un campo cuyo dato puede no saberse: vale `Falta`, que no es un cero.",
    "`horas: Flotante h reportado o falta`",
    "9.46"
   ],
   [
    "`Falta` / `Hay(x)`",
    "`Fehlt` / `Vorhanden(x)`\n`Missing` / `Known(x)`",
    "El valor de un dato que no se sabe, y los dos casos con que se lee en un `segun`.",
    "`segun cd.horas`\n`    Hay(x) -> [x]`\n`    Falta -> []`",
    "9.46"
   ],
   [
    "`vale N h desde t`",
    "`gilt N h ab t`\n`valid N h since t`",
    "Vigencia en otra unidad de tiempo declarada: esa unidad mide el tiempo del programa, y `fecha` es un momento en ella.",
    "`llenos: Flotante cont medido vale 2 h desde contado`",
    "9.47"
   ],
   [
    "`vencido por c`",
    "`abgelaufen nach c`\n`expired by c`",
    "En un parámetro o un resultado: solo acepta lo vencido que sale del campo `c`; varios con `o`.",
    "`-> Flotante h vencido por estandar`",
    "9.48"
   ]
  ]
 ],
 [
  "Archivos y piezas enteras",
  [
   [
    "`entrada`",
    "`eingabe`\n`input`",
    "Declara cómo se lee una tabla pegada o un CSV y a qué evento llega. Un renglón por campo, con el nombre de su columna.",
    "`entrada leer_partes: CargarPartes`",
    "9.59"
   ],
   [
    "`unica`",
    "`eindeutig`\n`unique`",
    "La columna no se repite: si una clave sale dos veces, se rechazan los dos renglones. Con otra columna, la clave son las dos.",
    "`pedido: \"Pedido\" unica con parte`",
    "9.59"
   ],
   [
    "`en` (columna)",
    "`in`\n`in`",
    "En qué unidad viene la columna. `en fecha` lee fechas del calendario.",
    "`entrega: \"Entrega\" en semanas`",
    "9.59"
   ],
   [
    "`entre a y b` (columna)",
    "`zwischen a und b`\n`between a and b`",
    "Los límites que se aceptan, en la unidad de la columna.",
    "`en dias entre 0 y 730 dias`",
    "9.59"
   ],
   [
    "`es` (columna)",
    "`ist`\n`is`",
    "Los únicos textos que se aceptan.",
    "`dueno: \"Dueño\" es \"Compras\" | \"Calidad\"`",
    "9.59"
   ],
   [
    "`como medido` (columna)",
    "`als gemessen`\n`as measured`",
    "La columna es un conteo. Pide que el dato venza, que su fecha venga en el renglón y que el anfitrión lo permita.",
    "`a_mano: \"Conteo\" en pz como medido`",
    "9.60"
   ],
   [
    "`fecha 1 es`",
    "`datum 1 ist`\n`date 1 is`",
    "Qué día del calendario es el día 1 del programa. Una sola vez, fuera de las funciones.",
    "`fecha 1 es \"2026-12-21\"`",
    "9.60"
   ],
   [
    "`misma_clave`",
    "`gleicher_schlüssel`\n`same_key`",
    "Compara dos textos como lo hace `unica`: sin mayúsculas, espacios de más, tipo de guion ni ceros a la izquierda.",
    "`misma_clave(l.pedido, p.pedido)`",
    "9.61"
   ],
   [
    "`entera`",
    "`ganz`\n`whole`",
    "De esa unidad no existe la mitad: a un campo que la usa solo llega un número que no puede traer decimales.",
    "`unidad pz entera, dias`",
    "9.62"
   ]
  ]
 ],
 [
  "Interfaz",
  [
   [
    "`anfitrion`",
    "`gastgeber`\n`host`",
    "Frontera con el navegador: modelo, evento y tres funciones puras.",
    "`anfitrion`\n`    modelo: Mundo`",
    "antes de 9.5"
   ],
   [
    "`modelo, evento`",
    "`modell, ereignis`\n`model, event`",
    "El estado y el tipo de los clics.",
    "`evento: Evento`",
    "antes de 9.5"
   ],
   [
    "`inicio, actualizar, dibujar`",
    "`start, aktualisieren, zeichnen`\n`start, update, draw`",
    "Las tres funciones del anfitrión.",
    "`dibujar: dibujar`",
    "antes de 9.5"
   ],
   [
    "`Rect, Circulo, Linea`",
    "`Rechteck, Kreis, Linie`\n`Rect, Circle, Line`",
    "Figuras.",
    "`Rect(x, y, 10, 10, ROJO)`",
    "antes de 9.5"
   ],
   [
    "`Letrero, Etiqueta`",
    "`Schild, Beschriftung`\n`Sign, Label`",
    "Texto centrado y texto a la izquierda.",
    "`Etiqueta(x, y, t, 11, 400, GRIS)`",
    "antes de 9.5"
   ],
   [
    "`Caja`",
    "`Kasten`\n`Box`",
    "Rectángulo con esquinas redondas.",
    "`Caja(x, y, 80, 30, 6, GRIS)`",
    "9.16 o antes"
   ],
   [
    "`Zona`",
    "`Zone`\n`Zone`",
    "Lugar invisible donde se hace clic; lleva un evento.",
    "`Zona(x, y, 80, 30, Elegir(o))`",
    "antes de 9.5"
   ],
   [
    "`Figura`",
    "`Figur`\n`Figure`",
    "El tipo de todas las figuras.",
    "`Lista[Figura]`",
    "antes de 9.5"
   ],
   [
    "`textos_en, zonas_en`",
    "`texte_in, zonen_in`\n`texts_in, zones_in`",
    "Lo que se ve y dónde se puede hacer clic, para las propiedades.",
    "`textos_en(dibujar(m))`",
    "9.6"
   ]
  ]
 ]
];
module.exports = function (H) {
const { c, p, h1, h2, tabla, caja, lista } = H;
c.push(h1('Anexo E. Diccionario de Xyn'));
c.push(p('Todas las palabras y formas de Xyn en la edición 9.62, agrupadas por lo que hacen. Es un diccionario trilingüe, como el lenguaje: la segunda columna da la forma en alemán y, debajo, en inglés. Sale de la tabla de traducción del compilador, la misma que lleva un programa de un idioma al otro sin cambiar su árbol. «Igual» quiere decir que se escribe lo mismo en los otros dos idiomas. En las versiones anteriores faltaban varias palabras en alemán y otras decían «igual» sin serlo; ya están corregidas.'));
c.push(p('La columna «Desde» dice en qué edición entró cada forma, según la bitácora del anexo D. «Base» es el núcleo del diseño, anterior a las herramientas; «antes de 9.5» son las formas que trajeron el juego de Pong y el planeador, que ya estaban cuando se midió el planeador en el ensayo 2; «9.16 o antes» son las que ya estaban en la primera edición del repositorio sin que la bitácora registre cuándo entraron.'));
c.push(...caja('nota', ['Las palabras van sin acento en el código (`segun`, `anfitrion`, `dias`) para que cualquier teclado las escriba; en alemán sí llevan sus letras propias (`gemäß`, `länge`). Los nombres de varias palabras se unen con guion bajo (`menor_de`). Las palabras clave contextuales, `y`, `o`, `si` y `no`, también pueden ser nombres, porque la inicial de una orden chocaba con la disyunción.'], 'Cómo leer el diccionario'));
for (const [grupo, filas] of DIC) {
  c.push(h2(grupo));
  c.push(...tabla(['Español', 'Alemán\nInglés', 'Qué hace', 'Ejemplo', 'Desde'], filas, [1900, 2060, 2340, 2200, 860], { primeraCol: true }));
}
c.push(h2('Xyn 10, aparte'));
c.push(p('Xyn 10 es otro lenguaje, sin código en común con este. Sus expresiones son las de Python y solo existe en español. Estas son sus palabras propias.'));
c.push(...tabla(['Palabra', 'Qué hace'], [
  ['`recorre ... con`', 'Avanza periodo por periodo y arrastra una cuenta. Al terminar, cada nombre es la lista de sus valores'],
  ['`decide ... de ... a`', 'Lo que se busca, con sus límites. Entero, salvo que diga `continua`'],
  ['`sujeto`', 'Lo que el plan tiene que cumplir'],
  ['`maximiza`, `minimiza`', 'La meta. Una segunda se busca sin empeorar la primera'],
  ['`fn`, `da`, `alto si`', 'Una función, el resultado y una salida anticipada'],
  ['`ejemplo`, `donde`, `cumple`', 'Una entrada, qué entradas valen y qué debe cumplir el resultado; el motor lo prueba con cientos de entradas'],
  ['`arriba`, `abajo`, `redondea`, `sin`, `promedio`', 'Redondear a un múltiplo, dar un valor a lo que falta y promediar sin contarlo'],
], [3400, 5960], { primeraCol: true }));
c.push(h2('Lo que no está en el diccionario'));
c.push(p('Un diccionario también dice qué palabras no existen. Estas son las que más busca quien llega de otro lenguaje, y lo que Xyn usa en su lugar.'));
c.push(...tabla(['Se busca', 'Viene de', 'En Xyn'], [
  ['`for`, `while`', 'C, Python, JavaScript', 'Recorridos de listas y recorridos que acumulan'],
  ['`xs[i]`', 'Casi todos', '`primeros`, `ultimos`, patrones de lista y recorridos con posición'],
  ['`null`, `None`', 'Java, Python', '`Resultado[T, E]` y casos que el `segun` obliga a atender'],
  ['`x = x + 1`', 'Casi todos', 'No hay variables que cambien: se nombra un valor nuevo'],
  ['`class`, métodos', 'Java, Python, C++', 'Tipos con casos, registros y funciones'],
  ['`try`, `catch`', 'Java, Python, JavaScript', '`Resultado` y `?`'],
  ['`default` en un `switch`', 'C, Java', 'Sobre un tipo con casos, ninguno: hay que nombrar cada caso'],
  ['`any`', 'TypeScript', 'Nada: cada valor tiene su tipo'],
  ['`assert`', 'Python, C', '`requiere`, `asegura` y propiedades'],
  ['`now()`', 'Casi todos', 'Una constante de fecha, la misma en todo el programa (`HOY`), o un campo `reloj` en el modelo'],
], [2200, 2400, 4760], { primeraCol: true }));
c.push(p('Las palabras reservadas, que no pueden ser nombres de variables ni de parámetros, son 19: `tipo fn efectos requiere asegura segun sino propiedad para todo verdadero falso ninguno ok error constante con en anfitrion`, más `y`, `o`, `si` y `no` en su papel de operadores. Todas las demás palabras del diccionario son nombres de la biblioteca o palabras que solo cuentan en su lugar, como `vale`, `al` o `cuando`.', { size: 20, color: H.GRIS }));
};
