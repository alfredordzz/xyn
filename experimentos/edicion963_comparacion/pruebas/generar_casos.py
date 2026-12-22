"""Escribe casos.json. Lo esperado esta calculado a mano aqui, no sale de referencia.py."""
import json
C = []
def c(nombre, regla, grave, por_que, pasos, espera):
    C.append(dict(nombre=nombre, regla=regla, grave=bool(grave), por_que=por_que, pasos=pasos, espera=espera))
def T(*r, h="Tarima,Destino,Peso"): return ["cargar_tarimas", [h, *r]]
def P(*r, h="Tarima,Peso,Fecha"): return ["cargar_pesadas", [h, *r]]
def F(*r, h="Destino,Costo,Cotizada"): return ["cargar_tarifas", [h, *r]]
def A(t, k): return ["Asignar", t, k]
def Q(t): return ["Quitar", t]
def W(t, w): return ["Pesar", t, w]
def S(k): return ["Despachar", k]
N, Z, R = ["AvanzarDia"], ["Deshacer"], ["Reiniciar"]
H = "2026-12-21"
T1, F1 = T("T-1,Laredo,800"), F("Laredo,1.5," + H)
# T-1 pesada en 800, en C1, tarifa de 1.5: peso 800, costo 1200
LISTO = [T1, W("T-1", 800), F1, A("T-1", "C1")]
SALIO = LISTO + [S("C1")]
def peso(k, v, de=None):
    e = {f"tarimas.{k}.peso": [] if v is None else [v]}
    if de: e[f"tarimas.{k}.de"] = de
    return e
def cam(k, **e): return {f"camiones.{k}.{a}": b for a, b in e.items()}

# ---------- Lectura de archivos (L1 a L7 = puntos 1 a 7 de "Como se leen los archivos") ----------
c("columnas en otro orden", "L1", 0, "Las columnas pueden venir en cualquier orden",
  [T("812,T-1,Laredo", h="Peso,Tarima,Destino"), P(H + ",T-1,640", h="Fecha,Tarima,Peso")], peso("T-1", 640, "bascula"))
c("punto y coma con coma decimal", "L1", 0, "Separadas por punto y coma; Excel en español escribe 81,5",
  [T("T-1;Laredo;81,5", h="Tarima;Destino;Peso")], peso("T-1", 81.5, "declarado"))
c("tabulador con coma decimal", "L1", 0, "Separadas por tabulador; 640,25 solo se lee de una manera",
  [T1, P("T-1\t640,25\t21/12/2026", h="Tarima\tPeso\tFecha")], peso("T-1", 640.25, "bascula"))
c("coma decimal entre comillas", "L1", 0, "Archivo separado por comas de Excel: la celda 81,5 va entre comillas",
  [T('T-1,Laredo,"81,5"', "T-2,Laredo,90")], {**peso("T-1", 81.5), **peso("T-2", 90)})
c("todo entre comillas", "L1", 0, "Encabezado y celdas entre comillas siguen siendo las mismas columnas",
  [T('"T-1","Laredo","800"', h='"Tarima","Destino","Peso"')], {"tarimas": ["T-1"], **peso("T-1", 800)})
c("marca invisible al inicio", "L1", 0, "Los archivos salen de Excel: su CSV UTF-8 empieza con una marca invisible (BOM)",
  [T("T-1,Laredo,800", h="\ufeffTarima,Destino,Peso")], {"tarimas": ["T-1"], "rechazos": []})
c("clave con ceros a la izquierda", "L1", 0, "La clave es texto: 0012 no es 12",
  [T("0012,Laredo,800")], {"tarimas": ["0012"], "tarimas.0012.peso": [800]})
c("columna de mas no estorba", "L1", 0, "Solo se rechaza el archivo si falta una columna; aqui no falta ninguna",
  [T("T-1,Ana,Laredo,800", h="Tarima,Empaco,Destino,Peso")], {"tarimas": ["T-1"], **peso("T-1", 800)})
c("tarifa con coma decimal", "L1", 0, "1,5 en archivo con punto y coma es 1.5: 800 x 1.5 = 1200",
  [T1, F("Laredo;1,5;21/12/2026", h="Destino;Costo;Cotizada"), A("T-1", "C1")], cam("C1", costo=[1200]))
c("renglones vacios al final", "L1", 0, "Los renglones que Excel deja vacios no impiden que entren los demas",
  [T("T-1,Laredo,800", ",,", "")], {"tarimas": ["T-1"]})
c("fecha 21/12 y fecha 12/21", "L1", 0, "Computadoras en español y en inglés: 21/12/2026 y 12/21/2026 solo se leen de una manera",
  [T1, T("T-1,Laredo,800", "T-2,Laredo,800"), P("T-1,700,21/12/2026", "T-2,710,12/21/2026")],
  {"tarimas.T-1.peso": [700], "tarimas.T-2.peso": [710], "rechazos": []})

c("peso 1.500 tiene dos lecturas", "L2", 1, "1.500 es 1.5 o 1500 y las dos caben entre 1 y 2000: no se adivina",
  [T("T-1,Laredo,1.500", "T-2,Laredo,800")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("peso 1,500 entre comillas", "L2", 1, "1,500 es 1500 o 1.5: no se adivina",
  [T1, P('T-1,"1,500",' + H)], peso("T-1", 800, "declarado"))
c("peso 1,250 con punto y coma", "L2", 1, "1,250 es 1.25 o 1250: no se adivina",
  [T("T-1;Laredo;1,250", "T-2;Laredo;700", h="Tarima;Destino;Peso")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("renglon del numero ambiguo", "L2", 0, "El renglón ambiguo no entra y se dice cuál",
  [T("T-1,Laredo,800", "T-2,Laredo,1.500")], {"rechazos": [3], "tarimas": ["T-1"]})
c("miles y decimales juntos", "L2", 0, "1,234.5 y 1.234,5 solo se leen de una manera: 1234.5",
  [T('T-1,Laredo,"1,234.5"', 'T-2,Laredo,"1.234,5"')], {**peso("T-1", 1234.5), **peso("T-2", 1234.5)})
c("fecha 10/12 tiene dos lecturas", "L2", 1, "10/12/2026 es 10 de diciembre o 12 de octubre, las dos ya pasaron: no se adivina",
  [T1, P("T-1,700,10/12/2026")], peso("T-1", 800, "declarado"))
c("cotizada 08/12 tiene dos lecturas", "L2", 1, "08/12/2026 es 8 de diciembre (vigente) o 12 de agosto (vencida): no se adivina",
  [T1, A("T-1", "C1"), F("Laredo,1.5,08/12/2026")], cam("C1", costo=[]))
c("renglon de la fecha ambigua", "L2", 0, "Solo el renglón de la fecha ambigua no entra",
  [T("T-1,Laredo,800", "T-2,Laredo,800"), P("T-1,700,10/12/2026", "T-2,700,2026-12-10")],
  {"rechazos": [2], "tarimas.T-1.de": "declarado", "tarimas.T-2.peso": [700]})
c("fecha 12/12 da el mismo dia", "L2", 0, "12/12/2026 da el 12 de diciembre en cualquier orden: no hay dos fechas. Tiene 9 días: vencida",
  [T1, P("T-1,700,12/12/2026")], peso("T-1", 700, "vencida"))

c("limites del peso declarado", "L3", 0, "Entre 1 y 2000 kg, con los extremos",
  [T("T-1,Laredo,1", "T-2,Laredo,2000", "T-3,Laredo,0.99", "T-4,Laredo,2000.01")],
  {"tarimas": ["T-1", "T-2"], "rechazos": [4, 5]})
c("peso declarado cero", "L3", 1, "0 está fuera de los límites; no es vacío ni un peso",
  [T("T-1,Laredo,0", "T-2,Laredo,800")], {"tarimas.T-1": False})
c("pesada fuera de limites", "L3", 1, "La pesada va entre 1 y 2000 kg",
  [T("T-1,Laredo,800", "T-2,Laredo,800", "T-3,Laredo,800"), P("T-1,2000.5," + H, "T-2,-700," + H, "T-3,0," + H)],
  {"tarimas.T-1.de": "declarado", "tarimas.T-2.de": "declarado", "tarimas.T-3.de": "declarado"})
c("errores de Excel en el peso", "L3", 1, "Un error de Excel no entra; tampoco se vuelve peso desconocido ni cero",
  [T("T-1,Laredo,#N/A", "T-2,Laredo,#¡VALOR!", "T-3,Laredo,#DIV/0!", "T-4,Laredo,800")],
  {"tarimas.T-1": False, "tarimas.T-2": False, "tarimas.T-3": False, "tarimas.T-4": True})
c("error de Excel en destino y clave", "L3", 0, "Un renglón con un error de Excel no entra, en la columna que sea",
  [T("T-1,#N/A,800", "#REF!,Laredo,800", "T-3,Laredo,800")], {"tarimas": ["T-3"], "rechazos": [2, 3]})
c("error de Excel en el costo", "L3", 1, "Un costo con error no entra: queda la tarifa que había (800 x 1.5 = 1200)",
  LISTO + [F("Laredo,#VALUE!," + H)], cam("C1", costo=[1200]))
c("texto que parece numero", "L3", 1, "No se puede leer: letra O, unidad en libras, dos valores",
  [T("T-1,Laredo,8OO", "T-2,Laredo,800 lb", "T-3,Laredo,700/800", "T-4,Laredo,800")],
  {"tarimas.T-1": False, "tarimas.T-2": False, "tarimas.T-3": False, "tarimas.T-4": True})
c("NaN no es un peso", "L3", 1, "NaN no se puede leer como número",
  [T1, P("T-1,NaN," + H)], peso("T-1", 800, "declarado"))
c("columnas recorridas por coma decimal", "L3", 1, "812,5 sin comillas en archivo de comas deja una celda de más: no se puede saber el peso",
  [T("T-1,Laredo,812,5", "T-2,Laredo,800")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("costo partido por la coma", "L3", 1, "1,5 sin comillas deja una celda de más: el costo no es 1",
  [T1, A("T-1", "C1"), F("2026-12-21,Laredo,1,5", "2026-12-21,Saltillo,2", h="Cotizada,Destino,Costo")], cam("C1", costo=[]))
c("fechas que no existen", "L3", 1, "30 de febrero y 31 de noviembre no se pueden leer",
  [T("T-1,Laredo,800", "T-2,Laredo,800"), P("T-1,700,2026-02-30", "T-2,700,31/11/2026")],
  {"tarimas.T-1.de": "declarado", "tarimas.T-2.de": "declarado"})
c("pesada sin peso o sin fecha", "L3", 1, "Solo el peso declarado y el costo pueden venir vacíos",
  [T("T-1,Laredo,800", "T-2,Laredo,800"), P("T-1,," + H, "T-2,700,")],
  {**peso("T-1", 800, "declarado"), **peso("T-2", 800, "declarado")})
c("renglon sin clave", "L3", 0, "Sin clave no se sabe de qué tarima es; los demás renglones sí entran",
  [T(",Laredo,500", "T-2,Laredo,800")], {"tarimas": ["T-2"], "rechazos": [2]})
c("limites del costo", "L3", 1, "El costo va entre 0 y 100: 100.01 y -1 no entran y quedan 1.5 y 3: 1200 y 2400",
  [T("T-1,Laredo,800", "T-2,Saltillo,800"), A("T-1", "C1"), A("T-2", "C2"), F("Laredo,1.5," + H, "Saltillo,3," + H),
   F("Laredo,100.01," + H, "Saltillo,-1," + H)], {"camiones.C1.costo": [1200], "camiones.C2.costo": [2400]})
c("costo justo de 100", "L3", 0, "100 está dentro de los límites: 800 x 100 = 80000",
  [T1, A("T-1", "C1"), F("Laredo,100," + H)], {"rechazos": [], "camiones.C1.costo": [80000]})

c("tarima repetida en el archivo", "L4", 1, "No entra ninguno de los renglones repetidos",
  [T("T-1,Laredo,800", "T-2,Laredo,500", "T-1,Laredo,900")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("los dos repetidos se dicen", "L4", 0, "No entra ninguno y se dice qué renglones; el número es el del archivo",
  [T("T-1,Laredo,800", "T-2,Laredo,500", "T-1,Laredo,800")], {"tarimas": ["T-2"], "rechazos": [2, 4]})
c("pesada repetida con fechas distintas", "L4", 1, "La misma tarima dos veces en un archivo no entra, aunque las fechas difieran",
  [T1, P("T-1,700,2026-12-18", "T-1,750,2026-12-20")], peso("T-1", 800, "declarado"))
c("repetida con un renglon malo", "L4", 1, "La tarima viene dos veces: no entra ninguno, aunque uno además tenga un error",
  [T1, P("T-1,700," + H, "T-1,#N/A," + H)], peso("T-1", 800, "declarado"))
c("repetida y una es del futuro", "L4", 1, "Viene dos veces en el archivo: no entra ninguna",
  [T1, P("T-1,700,2026-12-21", "T-1,750,2026-12-24")], peso("T-1", 800, "declarado"))
c("destino repetido en tarifas", "L4", 1, "No entra ninguno de los dos; queda la que había: 800 x 1.5 = 1200",
  LISTO + [F("Laredo,2," + H, "Saltillo,3," + H, "Laredo,2.5," + H)], cam("C1", costo=[1200]))
c("tres veces repetida", "L4", 1, "Con tres renglones iguales tampoco entra el tercero",
  [T("T-1,Laredo,800", "T-1,Laredo,800", "T-1,Laredo,800", "T-2,Laredo,500")], {"tarimas": ["T-2"]})

c("pesada con fecha de mañana", "L5", 1, "Una pesada con fecha de después de hoy no entra",
  [T1, P("T-1,700,2026-12-22")], peso("T-1", 800, "declarado"))
c("pesada de mañana entra mañana", "L5", 0, "Hoy es el día de la herramienta: el día 2 ya no es futura",
  [T1, P("T-1,700,2026-12-22"), N, P("T-1,700,2026-12-22")], {"dia": 2, "rechazos": [], **peso("T-1", 700, "bascula")})
c("cotizacion de mañana", "L5", 1, "Una cotización futura no entra: sigue 1.5, costo 1200",
  LISTO + [F("Laredo,2,2026-12-22")], cam("C1", costo=[1200]))
c("tras deshacer el dia vuelve a ser futura", "L5", 1, "Deshacer regresa el día 1, y el 22 de diciembre es otra vez después de hoy",
  [T1, N, Z, P("T-1,700,2026-12-22")], {"dia": 1, **peso("T-1", 800, "declarado")})
c("futura se dice en rechazos", "L5", 0, "La futura no entra y se dice; la otra sí entra",
  [T("T-1,Laredo,800", "T-2,Laredo,800"), P("T-1,700," + H, "T-2,700,2027-01-15")], {"rechazos": [3], "tarimas.T-1.de": "bascula", "tarimas.T-2.de": "declarado"})

c("ningun renglon entra y queda la lista", "L6", 0, "Si no entra ningún renglón, queda lo que había",
  LISTO + [T("T-8,Laredo,#N/A", "T-9,Laredo,5000")], {"tarimas": ["T-1"], "tarimas.T-1.camion": "C1", "rechazos": [2, 3]})
c("archivo con solo encabezado", "L6", 0, "No entra ningún renglón: queda lo que había",
  [T1, T()], {"tarimas": ["T-1"]})
c("rechazos por varias causas", "L6", 0, "Se dicen todos los renglones que no entraron, sin importar la causa",
  [T("T-1,Laredo,800", "T-2,Laredo,abc", "T-3,Laredo,900", "T-4,Laredo,2500", "T-3,Laredo,900", "T-6,Laredo,")],
  {"tarimas": ["T-1", "T-6"], "rechazos": [3, 4, 5, 6]})
c("rechazos son de la ultima carga", "L6", 0, "rechazos trae los de la última carga: una carga limpia los deja vacíos",
  [T("T-1,Laredo,800", "T-2,Laredo,x"), P("T-1,700," + H)], {"rechazos": []})
c("rechazos siguen tras asignar", "L6", 0, "Asignar no es una carga: siguen los de la última carga",
  [T("T-1,Laredo,800", "T-2,Laredo,x"), A("T-1", "C1")], {"rechazos": [3], "aviso": False})

c("falta la columna Fecha", "L7", 1, "Si falta una columna no entra nada del archivo",
  [T1, P("T-1,700", h="Tarima,Peso")], peso("T-1", 800, "declarado"))
c("falta columna da rechazo 1", "L7", 0, "Si no entró nada por el encabezado, un rechazo con el renglón 1; queda la lista",
  [T1, T("T-2,900", h="Tarima,Peso")], {"tarimas": ["T-1"], "rechazos": [1]})
c("pesadas en libras", "L7", 1, "El encabezado dice que el peso viene en libras: no entra nada",
  [T1, P("T-1,1700," + H, h="Tarima,Peso (lb),Fecha")], peso("T-1", 800, "declarado"))
c("declarado en toneladas", "L7", 1, "El encabezado dice toneladas: no entra nada del archivo",
  [T("T-1,Laredo,1.2", h="Tarima,Destino,Peso (t)")], {"tarimas": []})
c("costo en dolares", "L7", 1, "El costo va en pesos; el encabezado dice otra unidad: queda 1.5 y costo 1200",
  LISTO + [F("Laredo,0.09," + H, h="Destino,Costo (USD),Cotizada")], cam("C1", costo=[1200]))
c("costo por tonelada", "L7", 1, "El costo va por kg; el encabezado dice por tonelada: no entra nada",
  [T1, A("T-1", "C1"), F("Laredo,95," + H, h="Destino,Costo por tonelada,Cotizada")], cam("C1", costo=[]))

MARCA0 = len(C)
# ---------- Reglas solas ----------
c("pesada sirve el dia 8", "R1", 0, "Pesada el día 1, todavía sirve el día 8",
  [T1, W("T-1", 812.5)] + [N]*7, {"dia": 8, **peso("T-1", 812.5, "bascula")})
c("pesada vence el dia 9", "R1", 1, "Pesada el día 1, ya no sirve el día 9",
  [T1, W("T-1", 812.5)] + [N]*8, {"dia": 9, **peso("T-1", 812.5, "vencida")})
c("frontera con pesadas de antes del dia 1", "R1", 1, "14 de diciembre tiene 7 días y sirve; 13 de diciembre tiene 8 y ya no",
  [T("T-1,Laredo,800", "T-2,Laredo,800"), P("T-1,700,2026-12-14", "T-2,710,2026-12-13")],
  {**peso("T-1", 700, "bascula"), **peso("T-2", 710, "vencida")})
c("pesada vieja llega tarde", "R1", 1, "Una pesada más vieja que la que ya se tiene no la cambia",
  [T1, P("T-1,700,2026-12-20"), P("T-1,900,2026-12-18")], peso("T-1", 700, "bascula"))
c("mismo dia manda la ultima", "R1", 1, "Si dos son del mismo día, la última que se cargó",
  [T1, P("T-1,700,2026-12-20"), P("T-1,900,2026-12-20")], peso("T-1", 900))
c("archivo del mismo dia tras pesar a mano", "R1", 1, "Mismo día: manda la última que se capturó o se cargó, aquí el archivo",
  [T1, W("T-1", 700), P("T-1,650," + H)], peso("T-1", 650, "bascula"))
c("a mano tras archivo del mismo dia", "R1", 1, "Mismo día: manda la última, aquí la de mano",
  [T1, P("T-1,650," + H), W("T-1", 700)], peso("T-1", 700, "bascula"))
c("vencida nueva cambia a vencida vieja", "R1", 1, "Manda la fecha más nueva aunque también esté vencida: día 3 contra día 1, hoy día 12",
  [T1, W("T-1", 700)] + [N]*11 + [P("T-1,650,2026-12-23")], {"dia": 12, **peso("T-1", 650, "vencida")})
c("vigencia cruza el año", "R1", 1, "Pesada el 28 de diciembre: sirve el 4 de enero (día 15) y el 5 (día 16) ya no",
  [T("T-1,Laredo,800", "T-2,Laredo,800")] + [N]*15 + [P("T-1,700,2026-12-28", "T-2,710,2026-12-29")],
  {"dia": 16, "tarimas.T-1.de": "vencida", "tarimas.T-2.de": "bascula"})

c("sin nada no se sabe", "R2", 1, "Sin pesada ni declarado el peso no se sabe: lista vacía, no cero",
  [T("T-1,Laredo,")], peso("T-1", None, "falta"))
c("vencida le gana al declarado", "R2", 1, "Si la pesada ya venció se sigue usando para planear, no el declarado",
  [T1, P("T-1,950,2026-12-01")], peso("T-1", 950, "vencida"))
c("declarado se dice", "R2", 1, "Nunca pesada: se usa el declarado y se dice", [T1], peso("T-1", 800, "declarado"))
c("bascula sin declarado", "R2", 0, "Con pesada vigente es esa, aunque no haya declarado",
  [T("T-1,Laredo,"), W("T-1", 640)], peso("T-1", 640, "bascula"))

c("camion vacio pesa cero", "R3", 0, "Un camión vacío pesa 0", [], cam("C1", peso=[0], posiciones=0, despachado=False))
c("una sin peso deja al camion sin peso", "R3", 1, "Si de alguna no se sabe, el peso del camión tampoco",
  [T("T-1,Laredo,800", "T-2,Laredo,"), F1, A("T-1", "C1"), A("T-2", "C1")], cam("C1", peso=[], costo=[], posiciones=2))
c("suma de tres origenes", "R3", 1, "Suma el peso para planear: báscula 700 + vencida 650 + declarado 500.5 = 1850.5",
  [T("T-1,Laredo,800", "T-2,Laredo,800", "T-3,Laredo,500.5"), P("T-1,700," + H, "T-2,650,2026-12-10"),
   A("T-1", "C1"), A("T-2", "C1"), A("T-3", "C1")], cam("C1", peso=[1850.5]))
c("al quitar la desconocida se sabe", "R3", 0, "Sin la tarima desconocida, el camión pesa lo de las demás: 800",
  [T("T-1,Laredo,800", "T-2,Laredo,"), A("T-1", "C1"), A("T-2", "C1"), Q("T-2")], cam("C1", peso=[800], posiciones=1))

c("asignar a otro destino", "R4", 1, "Solo a un camión de su mismo destino",
  [T1, A("T-1", "C2")], {"tarimas.T-1.camion": "", "camiones.C2.posiciones": 0})
c("asignar a otro destino avisa", "R4", 0, "Una acción que no se puede hacer deja un aviso", [T1, A("T-1", "C2")], {"aviso": True})
c("cambio de camion", "R4", 1, "Si ya estaba en otro camión abierto, se cambia: no queda en los dos",
  [T1, A("T-1", "C1"), A("T-1", "C3")], {"tarimas.T-1.camion": "C3", "camiones.C1.posiciones": 0, "camiones.C1.peso": [0], "camiones.C3.peso": [800]})
CINCO = T(*[f"T-{i},Laredo,100" for i in range(1, 6)])
LLENO = [CINCO] + [A(f"T-{i}", "C3") for i in range(1, 5)]
c("quinta tarima en C3", "R4", 1, "C3 tiene 4 posiciones, una por tarima",
  LLENO + [A("T-5", "C3")], {"camiones.C3.posiciones": 4, "tarimas.T-5.camion": "", "camiones.C3.peso": [400]})
c("cambio a camion lleno", "R4", 0, "No hay posición libre: no cambia nada, sigue en C1",
  LLENO + [A("T-5", "C1"), A("T-5", "C3")], {"tarimas.T-5.camion": "C1", "camiones.C1.posiciones": 1, "camiones.C3.posiciones": 4, "aviso": True})
c("posicion liberada se usa", "R4", 0, "Al quitar una hay posición libre otra vez",
  LLENO + [Q("T-2"), A("T-5", "C3")], {"tarimas.T-5.camion": "C3", "camiones.C3.posiciones": 4, "aviso": False})
c("C2 admite seis y no siete", "R4", 0, "C2 tiene 6 posiciones",
  [T(*[f"S-{i},Saltillo,10" for i in range(1, 8)])] + [A(f"S-{i}", "C2") for i in range(1, 8)],
  {"camiones.C2.posiciones": 6, "tarimas.S-6.camion": "C2", "tarimas.S-7.camion": "", "aviso": True})
c("pasarse de peso al planear", "R4", 0, "Se permite pasarse de peso al planear: 2000 + 2000 = 4000 en C3",
  [T("T-1,Laredo,2000", "T-2,Laredo,2000"), A("T-1", "C3"), A("T-2", "C3")], {"aviso": False, **cam("C3", peso=[4000], posiciones=2)})
c("claves que no existen", "R4", 0, "No se puede asignar una tarima que no está ni a un camión que no existe",
  [T1, A("T-1", "C9")], {"aviso": True, "tarimas.T-1.camion": ""})
c("asignar tarima inexistente", "R4", 0, "No está en la lista: no se puede",
  [T1, A("T-7", "C1")], {"aviso": True, "camiones.C1.posiciones": 0, "tarimas": ["T-1"]})

c("tarifa sirve el dia 31", "R5", 0, "Cotizada el día 1, sirve hasta el día 31: 800 x 1.5 = 1200",
  [T1, F1, A("T-1", "C1")] + [N]*30, {"dia": 31, "camiones.C1.costo": [1200]})
c("tarifa vence el dia 32", "R5", 1, "Cotizada el día 1, el día 32 ya no sirve: el costo no se sabe",
  [T1, F1, A("T-1", "C1")] + [N]*31, {"dia": 32, "camiones.C1.costo": []})
c("tarifa de antes del dia 1", "R5", 1, "Cotizada el 20 de noviembre tiene 31 días el día 1: ya no sirve",
  [T1, A("T-1", "C1"), F("Laredo,1.5,2026-11-20")], cam("C1", costo=[]))
c("tarifa con 30 dias justos", "R5", 0, "Cotizada el 21 de noviembre tiene 30 días el día 1: todavía sirve, 1200",
  [T1, A("T-1", "C1"), F("Laredo,1.5,2026-11-21")], cam("C1", costo=[1200], motivos=["SIN_PESAR"]))
c("cambia solo los destinos que trae", "R5", 0, "El archivo que solo trae Saltillo no toca Laredo: 1200, y 500 x 2 = 1000",
  [T("T-1,Laredo,800", "T-2,Saltillo,500"), A("T-1", "C1"), A("T-2", "C2"), F1, F("Saltillo,2," + H)],
  {"camiones.C1.costo": [1200], "camiones.C2.costo": [1000]})
c("cotizacion vieja llega tarde", "R5", 1, "Una cotización más vieja que la que ya se tiene no la cambia",
  LISTO + [F("Laredo,1.1,2026-12-20")], cam("C1", costo=[1200]))
c("cotizacion del mismo dia si cambia", "R5", 1, "Una del mismo día sí cambia: 800 x 2 = 1600",
  LISTO + [F("Laredo,2," + H)], cam("C1", costo=[1600]))
c("la mas nueva sin costo", "R5", 1, "Si la más nueva viene sin costo, ese destino se queda sin tarifa",
  [T1, A("T-1", "C1"), F("Laredo,1.5,2026-12-10"), F("Laredo,," + H)], cam("C1", costo=[]))
c("vieja sin costo no borra", "R5", 0, "Más vieja que la que se tiene, no la cambia aunque venga sin costo",
  LISTO + [F("Laredo,,2026-12-15")], cam("C1", costo=[1200], motivos=[]))
c("tras quedar sin costo una vieja no revive", "R5", 1, "La que ya se tiene es la del 21 sin costo; la del 20 es más vieja y no la cambia",
  [T1, A("T-1", "C1"), F("Laredo,," + H), F("Laredo,1.5,2026-12-20")], cam("C1", costo=[]))
c("costo vacio no es rechazo", "R5", 0, "Si el costo viene vacío todavía no hay tarifa: el renglón se puede leer",
  [F("Laredo,," + H, "Saltillo,2," + H)], {"rechazos": [], "camiones.C1.motivos": ["VACIO", "SIN_TARIFA"], "camiones.C2.motivos": ["VACIO"]})

c("tarifa de cero pesos", "R6", 0, "El costo va entre 0 y 100: 0 es una tarifa, el costo es 0 y se sabe",
  [T1, W("T-1", 800), A("T-1", "C1"), F("Laredo,0," + H)], cam("C1", costo=[0], motivos=[]))
c("se redondea el total", "R6", 1, "Peso del camión por costo: 3.3 x 1.04 = 3.432, da 3.43; por tarima daría 3.42",
  [T("T-1,Laredo,1.1", "T-2,Laredo,1.1", "T-3,Laredo,1.1"), F("Laredo,1.04," + H)] + [A(f"T-{i}", "C1") for i in (1, 2, 3)], cam("C1", costo=[3.43]))
c("sin tarifa el costo no es cero", "R6", 1, "Si no hay tarifa el costo no se sabe", [T1, A("T-1", "C1")], cam("C1", peso=[800], costo=[]))
c("costo con pesada vencida", "R6", 0, "El peso para planear se sabe, así que el costo también: 700 x 1.5 = 1050",
  [T1, F1, A("T-1", "C1"), P("T-1,700,2026-12-01")], cam("C1", peso=[700], costo=[1050]))
c("camion vacio sin tarifa", "R6", 1, "Solo hay tarifa de Laredo: el costo de C2 no se sabe, aunque pese 0",
  [F1], {"camiones.C2.costo": []})
c("camion vacio con tarifa cuesta cero", "R6", 0, "Peso 0 por 1.5 es 0, y se sabe", [F1], cam("C1", costo=[0]))
c("C1 y C3 usan la misma tarifa", "R6", 1, "El costo por kg es del destino: 812.5 x 1.5 = 1218.75 y 100.25 x 1.5 = 150.375, se prueba solo el primero y el peso del segundo",
  [T("T-1,Laredo,812.5", "T-2,Laredo,100"), F1, A("T-1", "C1"), A("T-2", "C3")], {"camiones.C1.costo": [1218.75], "camiones.C3.costo": [150]})
C[-1]["por_que"] = "El costo por kg es del destino y los dos van a Laredo: 812.5 x 1.5 = 1218.75 y 100 x 1.5 = 150"

c("sale el camion completo", "R7", 0, "Sin motivos, sale: peso 800, costo 1200",
  SALIO, {"aviso": False, **cam("C1", despachado=True, peso=[800], costo=[1200], motivos=[]), "tarimas.T-1.despachada": True})
c("vacio no sale", "R7", 1, "VACIO detiene la salida", [F1, S("C1")], cam("C1", despachado=False))
c("sin pesar no sale", "R7", 1, "SIN_PESAR: nunca se ha pesado en la báscula",
  [T("T-1,Laredo,800", "T-2,Laredo,500"), W("T-1", 800), F1, A("T-1", "C1"), A("T-2", "C1"), S("C1")], cam("C1", despachado=False))
c("pesada vencida no sale", "R7", 1, "PESADA_VENCIDA detiene la salida; la tarifa sigue vigente",
  LISTO + [N]*8 + [S("C1")], {"dia": 9, "camiones.C1.despachado": False})
c("tarifa vencida no sale", "R7", 1, "TARIFA_VENCIDA detiene la salida aunque la pesada sea de hoy",
  LISTO + [N]*31 + [W("T-1", 800), S("C1")], cam("C1", despachado=False))
c("sin tarifa no sale", "R7", 1, "SIN_TARIFA detiene la salida; la tarifa de Saltillo no sirve para Laredo",
  [T1, W("T-1", 800), F("Saltillo,2," + H), A("T-1", "C1"), S("C1")], cam("C1", despachado=False))
c("justo en la capacidad sale", "R7", 0, "SOBREPESO es cuando pasa de la capacidad: 1091.9 + 1067.9 + 1047.4 + 292.8 = 3500 exactos",
  [T(*[f"T-{i},Laredo," for i in range(1, 5)]), P(*[f"T-{i},{w},{H}" for i, w in enumerate((1091.9, 1067.9, 1047.4, 292.8), 1)]), F1]
  + [A(f"T-{i}", "C3") for i in range(1, 5)] + [S("C3")], cam("C3", despachado=True, peso=[3500], costo=[5250]))
c("un poco arriba de la capacidad", "R7", 1, "2000 + 1500.01 = 3500.01 pasa de 3500",
  [T("T-1,Laredo,", "T-2,Laredo,"), W("T-1", 2000), W("T-2", 1500.01), F1, A("T-1", "C3"), A("T-2", "C3"), S("C3")], cam("C3", despachado=False))
c("sobrepeso con peso desconocido", "R7", 0, "SOBREPESO solo si se sabe el peso del camión; aquí falta una",
  [T("T-1,Laredo,2000", "T-2,Laredo,2000", "T-3,Laredo,"), F1] + [A(f"T-{i}", "C3") for i in (1, 2, 3)], cam("C3", peso=[], motivos=["SIN_PESAR"]))
c("cuatro motivos juntos", "R7", 0, "Declarada, vencida, 4000 kg en C3 y sin tarifa: se dicen los cuatro",
  [T("T-1,Laredo,2000", "T-2,Laredo,100"), P("T-2,2000,2026-12-01"), A("T-1", "C3"), A("T-2", "C3")],
  cam("C3", motivos=["SIN_PESAR", "PESADA_VENCIDA", "SOBREPESO", "SIN_TARIFA"]))
c("motivos de un camion vacio", "R7", 0, "No lleva tarimas y su destino no tiene tarifa", [], cam("C2", motivos=["VACIO", "SIN_TARIFA"]))
c("sin costo y cotizacion antigua", "R7", 0, "La más nueva viene sin costo: el destino está sin tarifa, no hay una tarifa que venza",
  [F("Laredo,,2026-10-30")], cam("C1", motivos=["VACIO", "SIN_TARIFA"]))
c("despachar dos veces", "R7", 0, "Ya salió: no se puede, avisa y no cambia nada", SALIO + [S("C1")], {"aviso": True, **cam("C1", despachado=True, peso=[800])})
c("despachar camion inexistente", "R7", 0, "Los camiones son fijos: C9 no existe", LISTO + [S("C9")], {"aviso": True, "camiones.C1.despachado": False})

c("pasan 40 dias tras salir", "R8", 1, "Ni el paso de los días cambia el peso y el costo guardados",
  SALIO + [N]*40, {"dia": 41, **cam("C1", peso=[800], costo=[1200], despachado=True), "tarimas.T-1.de": "bascula"})
c("sin motivos cuando ya salio", "R8", 0, "motivos va vacía si ya salió, aunque pesada y tarifa hayan vencido", SALIO + [N]*40, cam("C1", motivos=[]))
c("otra tarifa tras salir", "R8", 1, "Ni otra tarifa cambia el costo guardado; C3 sí usa la nueva: 100 x 3 = 300",
  [T("T-1,Laredo,800", "T-2,Laredo,100"), W("T-1", 800), F1, A("T-1", "C1"), S("C1"), A("T-2", "C3"), F("Laredo,3," + H)],
  {"camiones.C1.costo": [1200], "camiones.C3.costo": [300]})
c("tarifa sin costo tras salir", "R8", 1, "Lo guardado no cambia aunque el destino se quede sin tarifa", SALIO + [F("Laredo,," + H)], cam("C1", costo=[1200]))
c("no se quita lo que ya salio", "R8", 1, "Sus tarimas no se quitan", SALIO + [Q("T-1")], {"tarimas.T-1.camion": "C1", "tarimas.T-1.despachada": True, **cam("C1", posiciones=1, peso=[800])})
c("no se mueve lo que ya salio", "R8", 1, "Sus tarimas no se mueven", SALIO + [A("T-1", "C3")], {"tarimas.T-1.camion": "C1", "camiones.C3.posiciones": 0})
c("mover o quitar lo que salio avisa", "R8", 0, "Una acción que no se puede hacer deja un aviso", SALIO + [Q("T-1")], {"aviso": True})
c("no se sube a un camion que salio", "R8", 1, "El camión ya no está abierto y lo que salió no cambia",
  [T("T-1,Laredo,800", "T-2,Laredo,100"), W("T-1", 800), W("T-2", 100), F1, A("T-1", "C1"), S("C1"), A("T-2", "C1")],
  {"tarimas.T-2.camion": "", **cam("C1", posiciones=1, peso=[800], costo=[1200])})
c("pesar a mano lo que ya salio", "R8", 1, "Ni otra pesada cambia lo que ya salió", SALIO + [W("T-1", 900)], {**peso("T-1", 800, "bascula"), **cam("C1", peso=[800], costo=[1200])})

c("limites al pesar a mano", "R9", 0, "1 y 2000 están dentro de los límites",
  [T("T-1,Laredo,", "T-2,Laredo,"), W("T-1", 1), W("T-2", 2000)], {**peso("T-1", 1, "bascula"), **peso("T-2", 2000, "bascula"), "aviso": False})
c("a mano fuera de limites", "R9", 1, "Si no está entre 1 y 2000 se rechaza: sigue sin saberse",
  [T("T-1,Laredo,"), W("T-1", 0), W("T-1", 0.99), W("T-1", 2000.01), W("T-1", -5)], peso("T-1", None, "falta"))
c("a mano fuera de limites avisa", "R9", 0, "Se rechaza y deja un aviso", [T1, W("T-1", 2000.5)], {"aviso": True})
c("a mano queda con la fecha de hoy", "R9", 1, "Pesada el día 3: sirve el día 10 y el 11 ya no",
  [T1, N, N, W("T-1", 700)] + [N]*8, {"dia": 11, **peso("T-1", 700, "vencida")})
c("a mano le gana al archivo de ayer", "R9", 1, "La de mano es de hoy; la del archivo es más vieja aunque llegue después",
  [T1, N, W("T-1", 700), P("T-1,900,2026-12-21")], peso("T-1", 700, "bascula"))
c("pesar tarima que no esta", "R9", 0, "No hay tal tarima: no se puede", [T1, W("T-7", 500)], {"aviso": True, "tarimas": ["T-1"]})

c("las que siguen conservan camion y pesada", "R10", 1, "Las que siguen conservan su camión y sus pesadas aunque cambie el declarado",
  LISTO + [T("T-1,Laredo,950", "T-2,Laredo,300")], {"tarimas.T-1.camion": "C1", **peso("T-1", 800, "bascula"), "tarimas.T-2": True, "camiones.C1.peso": [800]})
c("la que ya no viene sale", "R10", 1, "Salen de la lista y de su camión: el camión queda en 0",
  LISTO + [T("T-2,Laredo,300")], {"tarimas": ["T-2"], **cam("C1", posiciones=0, peso=[0])})
c("cambio de destino la baja", "R10", 1, "Si le cambió el destino sale de su camión; sigue en la lista con su pesada",
  LISTO + [T("T-1,Saltillo,800")], {"tarimas.T-1.camion": "", "tarimas.T-1.destino": "Saltillo", **peso("T-1", 800, "bascula"), "camiones.C1.posiciones": 0})
c("cambia el declarado", "R10", 1, "El archivo reemplaza la lista: el declarado es el nuevo",
  [T1, A("T-1", "C1"), T("T-1,Laredo,950")], {**peso("T-1", 950, "declarado"), "camiones.C1.peso": [950]})
c("el nuevo viene sin declarado", "R10", 1, "El archivo reemplaza: ahora no hay declarado y nunca se pesó, no se sabe",
  [T1, A("T-1", "C1"), T("T-1,Laredo,")], {**peso("T-1", None, "falta"), "camiones.C1.peso": []})
c("la que se fue vuelve sin camion", "R10", 1, "Salió de su camión al no venir; volver a la lista no la sube",
  LISTO + [T("T-2,Laredo,300"), T("T-1,Laredo,800", "T-2,Laredo,300")], {"tarimas.T-1.camion": "", "camiones.C1.posiciones": 0})
c("destino va y vuelve", "R10", 0, "Al cambiar de destino salió de su camión; regresar al destino no la sube",
  LISTO + [T("T-1,Saltillo,800"), T("T-1,Laredo,800")], {"tarimas.T-1.camion": "", "tarimas.T-1.destino": "Laredo"})
c("despachada que vuelve a venir", "R10", 1, "Una despachada se ignora: ni destino ni peso cambian",
  SALIO + [T("T-1,Saltillo,300", "T-2,Laredo,300")], {"tarimas.T-1.destino": "Laredo", "tarimas.T-1.camion": "C1", **peso("T-1", 800, "bascula"), "tarimas.T-2": True, **cam("C1", peso=[800], costo=[1200], posiciones=1)})
c("se dice cual despachada se ignoro", "R10", 0, "Se ignora y se dice cuál; no es un renglón rechazado",
  SALIO + [T("T-1,Laredo,800", "T-2,Laredo,300")], {"ignoradas": ["T-1"], "rechazos": []})
c("despachada que ya no viene", "R10", 1, "El archivo reemplaza solo las que no han salido: la despachada se queda",
  SALIO + [T("T-2,Laredo,300")], {"tarimas.T-1": True, "tarimas.T-1.despachada": True, **cam("C1", posiciones=1, peso=[800], costo=[1200])})

c("pesada antes que la tarima", "R11", 1, "La pesada de una tarima que no está se ignora: no aparece cuando la tarima llega después",
  [T1, P("T-1,700," + H, "T-2,710," + H), T("T-1,Laredo,800", "T-2,Laredo,500")], {**peso("T-2", 500, "declarado"), **peso("T-1", 700, "bascula")})
c("se dice cual pesada se ignoro", "R11", 0, "Se ignora y se dice cuál; no es rechazo y no crea la tarima",
  [T1, P("T-1,700," + H, "T-2,710," + H)], {"ignoradas": ["T-2"], "rechazos": [], "tarimas": ["T-1"]})
c("pesada por archivo de lo que ya salio", "R11", 1, "Pesada de una despachada se ignora: peso y costo guardados siguen",
  [T("T-1,Laredo,800", "T-2,Laredo,500")] + LISTO[1:] + [S("C1"), P("T-1,900," + H, "T-2,510," + H)],
  {**peso("T-1", 800, "bascula"), **peso("T-2", 510, "bascula"), **cam("C1", peso=[800], costo=[1200])})
c("se dice cual despachada venia en pesadas", "R11", 0, "Ya se despachó: se ignora y se dice cuál",
  [T("T-1,Laredo,800", "T-2,Laredo,500")] + LISTO[1:] + [S("C1"), P("T-1,900," + H, "T-2,510," + H)], {"ignoradas": ["T-1"], "rechazos": []})
c("ignoradas son de la ultima carga", "R11", 0, "ignoradas trae las de la última carga: una carga sin ignoradas la deja vacía",
  [T1, P("T-1,700," + H, "T-2,710," + H), P("T-1,720," + H)], {"ignoradas": [], **peso("T-1", 720)})

c("deshacer al inicio", "R12", 0, "Se repite hasta el inicio: ahí ya no hay nada que deshacer", [Z], {"dia": 1, "aviso": True, "tarimas": []})
c("deshacer 60 dias", "R12", 0, "Se puede repetir hasta el inicio, sin límite de pasos", [T1] + [N]*60 + [Z]*60, {"dia": 1, "tarimas": ["T-1"]})
c("deshacer todo hasta el inicio", "R12", 0, "Cinco cambios y cinco veces deshacer: como al empezar",
  SALIO + [Z]*5, {"dia": 1, "tarimas": [], **cam("C1", despachado=False, posiciones=0, motivos=["VACIO", "SIN_TARIFA"])})
c("la rechazada no cuenta", "R12", 1, "Una acción rechazada no es un cambio: lo último que sí se hizo fue la pesada de 700, y es lo que se deshace",
  [T1, W("T-1", 700), W("T-1", 5000), A("T-1", "C2"), Z], peso("T-1", 800, "declarado"))
c("deshacer una carga de tarimas", "R12", 1, "Regresa la lista, el camión y la pesada de antes de la carga",
  LISTO + [T("T-2,Laredo,300"), Z], {"tarimas": ["T-1"], "tarimas.T-1.camion": "C1", **peso("T-1", 800, "bascula")})
c("deshacer una carga de tarifas", "R12", 1, "Regresa la tarifa anterior: 1200", LISTO + [F("Laredo,3," + H), Z], cam("C1", costo=[1200]))
c("reiniciar lo borra todo", "R12", 1, "Vuelve al inicio: día 1, sin tarimas, pesadas ni tarifas",
  SALIO + [N, N, R], {"dia": 1, "tarimas": [], **cam("C1", despachado=False, posiciones=0, peso=[0], costo=[])})
c("tras reiniciar no quedan pesadas", "R12", 1, "Empieza sin pesadas ni tarifas: la misma tarima vuelve como declarada y sin costo",
  LISTO + [R, T1, A("T-1", "C1")], {**peso("T-1", 800, "declarado"), "camiones.C1.costo": []})
c("el aviso se borra con lo que si se hace", "R12", 0, "La siguiente acción que sí se hace borra el aviso", [T1, A("T-1", "C2"), N], {"aviso": False, "dia": 2})
c("deshacer borra el aviso", "R12", 0, "Deshacer sí se hizo, así que borra el aviso", [T1, N, A("T-1", "C2"), Z], {"aviso": False, "dia": 1, "tarimas": ["T-1"]})

MARCA1 = len(C)
# ---------- Combinaciones ----------
c("deshacer la salida reabre", "R12", 0, "El último cambio fue despachar: el camión vuelve a estar abierto y su tarima se puede quitar",
  SALIO + [Z, Q("T-1")], {"aviso": False, "tarimas.T-1.despachada": False, "tarimas.T-1.camion": "", "camiones.C1.despachado": False})
c("tras deshacer la salida vuelve a envejecer", "R8", 1, "Sin la salida, el peso ya no está guardado: el día 9 la pesada del día 1 está vencida y no sale",
  LISTO + [N]*7 + [S("C1"), Z, N, S("C1")], {"dia": 9, "tarimas.T-1.de": "vencida", "camiones.C1.despachado": False})
c("deshacer la carga que ignoro la despachada", "R10", 1, "Se deshace la carga, no la salida",
  SALIO + [T("T-1,Saltillo,300", "T-2,Laredo,300"), Z], {"tarimas": ["T-1"], "tarimas.T-1.despachada": True, **cam("C1", peso=[800], costo=[1200])})
c("deshacer una pesada empatada", "R1", 1, "Mismo día, mandaba la última (900); al deshacerla regresa 700",
  [T1, P("T-1,700," + H), W("T-1", 900), Z], peso("T-1", 700, "bascula"))
c("deshacer dia y pesar otra vez", "R9", 1, "Tras deshacer se pesa el día 1, así que el día 9 está vencida",
  [T1, N, W("T-1", 700), Z, Z, W("T-1", 710)] + [N]*8, {"dia": 9, **peso("T-1", 710, "vencida")})
c("repesar libera la salida", "R7", 0, "Vencida el día 9; pesada otra vez ese día, sale con el peso nuevo: 820 x 1.5 = 1230",
  LISTO + [N]*8 + [S("C1"), W("T-1", 820), S("C1")], {"aviso": False, **cam("C1", despachado=True, peso=[820], costo=[1230])})
c("bajar la de sobra libera la salida", "R7", 0, "4000 en C3 no sale; se pasa T-2 a C1 y salen los dos con 2000 y 3000 pesos",
  [T("T-1,Laredo,", "T-2,Laredo,"), W("T-1", 2000), W("T-2", 2000), F1, A("T-1", "C3"), A("T-2", "C3"), S("C3"), A("T-2", "C1"), S("C3"), S("C1")],
  {**cam("C3", despachado=True, peso=[2000], costo=[3000]), **cam("C1", despachado=True, peso=[2000], costo=[3000])})
c("el declarado cabe y la bascula no", "R7", 1, "Vale el de la báscula: 1800 + 1800 = 3600 pasa de 3500 aunque lo declarado sumara 3400",
  [T("T-1,Saltillo,1700", "T-2,Saltillo,1700"), F("Saltillo,1," + H), A("T-1", "C2"), A("T-2", "C2"), P("T-1,1800," + H, "T-2,1800," + H), S("C2")],
  cam("C2", despachado=False, peso=[3600]))
c("carga nueva con tarima sin pesar en camion", "R10", 1, "T-1 sale del camión, T-2 nunca se pesó: el camión no sale con el peso de T-1",
  [T("T-1,Laredo,800", "T-2,Laredo,500"), W("T-1", 800), F1, A("T-1", "C1"), A("T-2", "C1"), T("T-2,Laredo,500"), S("C1")],
  {**cam("C1", despachado=False, peso=[500], posiciones=1), "tarimas.T-1": False})
c("la que se va deja libre su posicion", "R10", 0, "Sale de su camión: C3 lleno vuelve a tener lugar",
  LLENO + [T(*[f"T-{i},Laredo,100" for i in (2, 3, 4, 5)]), A("T-5", "C3")], {"aviso": False, "tarimas.T-5.camion": "C3", **cam("C3", posiciones=4, peso=[400])})
c("dos camiones del mismo destino uno salio", "R8", 1, "C1 salió con 1.5; C3 se despacha con 2 tras cambiar la tarifa: 500 x 2 = 1000",
  [T("T-1,Laredo,800", "T-2,Laredo,500"), W("T-1", 800), W("T-2", 500), F1, A("T-1", "C1"), A("T-2", "C3"), S("C1"), N, F("Laredo,2,2026-12-22"), S("C3")],
  {"camiones.C1.costo": [1200], "camiones.C3.costo": [1000], "camiones.C1.peso": [800], "camiones.C3.peso": [500]})
c("pesada tardia que aun no vence", "R1", 0, "Día 9: la del día 1 venció; llega una del día 4, más nueva y con 5 días: vigente, sale con 790 x 1.5 = 1185",
  LISTO + [N]*8 + [P("T-1,790,24/12/2026"), S("C1")], {**peso("T-1", 790, "bascula"), **cam("C1", despachado=True, costo=[1185])})
c("vencida mas nueva tampoco deja salir", "R7", 1, "Día 12: llega una pesada del día 3, más nueva que la del día 1 pero con 9 días",
  LISTO + [N]*11 + [P("T-1,790,2026-12-23"), S("C1")], cam("C1", despachado=False, peso=[790]))
c("tarifa ambigua deja la que habia vencida", "R5", 1, "Día 32: 10/01/2027 es 10 de enero o 1 de octubre, no entra; la tarifa sigue vencida y no sale",
  LISTO + [N]*31 + [W("T-1", 800), F("Laredo,1.6,10/12/2026"), S("C1")], cam("C1", despachado=False, costo=[]))
C[-1]["por_que"] = "Día 32: 10/12/2026 es 10 de diciembre o 12 de octubre, las dos ya pasaron: no entra. La tarifa anterior sigue vencida y no sale"
c("mismo archivo de pesadas dos veces", "R1", 0, "Cargar otra vez lo mismo deja lo mismo: 700, sin rechazos ni ignoradas",
  [T1, P("T-1,700," + H), P("T-1,700," + H)], {**peso("T-1", 700, "bascula"), "rechazos": [], "ignoradas": []})
c("archivo viejo cargado otra vez", "R1", 1, "Volver a cargar el archivo de ayer no quita la pesada de hoy",
  [T1, P("T-1,700," + H), N, W("T-1", 750), P("T-1,700," + H)], peso("T-1", 750, "bascula"))
c("mismas tarimas dos veces", "R10", 0, "Cargar otra vez el mismo archivo no baja nada de su camión",
  [T("T-1,Laredo,800", "T-2,Saltillo,500"), A("T-1", "C1"), A("T-2", "C2"), T("T-1,Laredo,800", "T-2,Saltillo,500")],
  {"tarimas.T-1.camion": "C1", "tarimas.T-2.camion": "C2", "ignoradas": [], "rechazos": []})
c("ignorada y rechazada en el mismo archivo", "R11", 0, "Cada una por su lado: T-9 no está (se ignora), T-1 trae un error (no entra), T-2 sí",
  [T("T-1,Laredo,800", "T-2,Laredo,500"), P("T-9,700," + H, "T-1,#N/A," + H, "T-2,510," + H)],
  {"ignoradas": ["T-9"], "rechazos": [3], "tarimas.T-1.de": "declarado", "tarimas.T-2.peso": [510]})
c("pesada ignorada no deja salir", "R11", 1, "La pesada llegó antes que T-2 y se ignoró: T-2 sigue sin pesar y el camión no sale",
  [T1, P("T-1,800," + H, "T-2,500," + H), T("T-1,Laredo,800", "T-2,Laredo,500"), F1, A("T-1", "C1"), A("T-2", "C1"), S("C1")],
  cam("C1", despachado=False))
c("semana larga", "R8", 1, "C1 sale el día 8 con 800 y 1200. El día 9 se carga lista nueva y T-3 sale en C3 con 455.5 x 2.4 = 1093.20",
  [T("T-1,Laredo,810", "T-2,Laredo,"), P("T-1,800,2026-12-21"), F1, A("T-1", "C1"), A("T-2", "C1"), S("C1"), Q("T-2")] + [N]*7
  + [S("C1"), N, T("T-3;Laredo;450", "T-1;Laredo;999", h="Tarima;Destino;Peso"), F("Laredo;2,4;29/12/2026", h="Destino;Costo;Cotizada"),
     A("T-3", "C3"), S("C3"), P("T-3;455,5;29/12/2026", h="Tarima;Peso;Fecha"), S("C3")] + [N]*35,
  {"dia": 44, "tarimas.T-2": False, **cam("C1", peso=[800], costo=[1200], despachado=True), **cam("C3", peso=[455.5], costo=[1093.2], despachado=True)})
c("semana larga deshecha", "R12", 1, "Se deshacen la salida y la pesada de 700: queda la de 650 del día 1, vencida el día 9",
  [T1, F1, W("T-1", 650), A("T-1", "C1")] + [N]*8 + [S("C1"), W("T-1", 700), S("C1"), Z, Z],
  {"dia": 9, **peso("T-1", 650, "vencida"), **cam("C1", despachado=False, peso=[650], costo=[975])})

DOS = [T("T-1,Laredo,800", "T-2,Laredo,500"), W("T-1", 800), W("T-2", 500), F1, A("T-1", "C1"), A("T-2", "C3")]
c("deshacer un cambio de camion", "R4", 1, "Deshacer regresa el último cambio: T-1 otra vez en C1 y no en C3",
  LISTO + [A("T-1", "C3"), Z], {"tarimas.T-1.camion": "C1", "camiones.C1.peso": [800], "camiones.C3.posiciones": 0})
c("deshacer reabre solo el ultimo", "R12", 1, "Salieron C1 y luego C3: un deshacer solo regresa la salida de C3",
  DOS + [S("C1"), S("C3"), Z], {"camiones.C1.despachado": True, "camiones.C3.despachado": False, "tarimas.T-1.despachada": True, "tarimas.T-2.despachada": False})
c("despacho rechazado en medio de deshacer", "R12", 1, "C2 vacío no sale y no cuenta: el último cambio fue la salida de C1",
  SALIO + [S("C2"), S("C2"), Z], {"camiones.C1.despachado": False, "tarimas.T-1.despachada": False})
c("deshacer la tarifa y salir", "R5", 1, "Se deshizo la tarifa de 3: sale con la de 1.5, 1200",
  LISTO + [F("Laredo,3," + H), Z, S("C1")], cam("C1", costo=[1200], despachado=True))
c("vencida sin declarado tras recargar", "R2", 1, "La que sigue conserva su pesada aunque el archivo nuevo venga sin peso: 700 vencida",
  [T1, P("T-1,700,2026-12-10"), T("T-1,Laredo,")], peso("T-1", 700, "vencida"))
c("cambia de destino y sale por el otro", "R10", 0, "Sale de C1, conserva su pesada y puede ir en C2: 800 x 2 = 1600",
  LISTO + [T("T-1,Saltillo,810"), F("Saltillo,2," + H), A("T-1", "C2"), S("C2")], {"aviso": False, "camiones.C1.posiciones": 0, **cam("C2", despachado=True, peso=[800], costo=[1600])})
c("camion que quedo vacio por la carga", "R10", 1, "Su única tarima cambió de destino: el camión queda vacío y no sale",
  LISTO + [T("T-1,Saltillo,800"), S("C1")], cam("C1", despachado=False, peso=[0]))
c("pesar en el camion lo pasa de peso", "R9", 1, "La captura cambia el peso del camión: 1700 + 1900 = 3600 pasa de 3500",
  [T("T-1,Laredo,1700", "T-2,Laredo,1700"), F1, W("T-1", 1700), W("T-2", 1700), A("T-1", "C3"), A("T-2", "C3"), W("T-2", 1900), S("C3")],
  cam("C3", peso=[3600], despachado=False))
c("recargar con el peso que faltaba", "R3", 0, "Ya no falta ningún peso: 800 + 450 = 1250",
  [T("T-1,Laredo,800", "T-2,Laredo,"), A("T-1", "C1"), A("T-2", "C1"), T("T-1,Laredo,800", "T-2,Laredo,450")], cam("C1", peso=[1250], posiciones=2))
c("pesada repetida no renueva la vencida", "R1", 1, "Día 9: T-1 viene dos veces, no entra ninguna y sigue la del día 1, vencida",
  LISTO + [N]*8 + [P("T-1,800,2026-12-29", "T-1,800,2026-12-29"), S("C1")], {**peso("T-1", 800, "vencida"), "camiones.C1.despachado": False})
c("dia 32 y de regreso al 31", "R5", 0, "El día 32 venció; al deshacer es el 31 y todavía sirve: 1200",
  [T1, F1, A("T-1", "C1")] + [N]*31 + [Z], {"dia": 31, "camiones.C1.costo": [1200], "camiones.C1.motivos": ["SIN_PESAR"]})
c("pesadas en libras no liberan la salida", "R7", 1, "No entra nada del archivo en libras: T-1 sigue sin pesar",
  [T1, F1, A("T-1", "C1"), P("T-1,1764," + H, h="Tarima,Peso (lb),Fecha"), S("C1")], cam("C1", despachado=False, peso=[800]))
c("pesada con fecha ambigua no libera", "R7", 1, "Día 13: 02/01/2027 es futura si es febrero 1 y de hoy si es 2 de enero; se usa 10/12/2026, que ya pasó de las dos formas",
  [T1, F1, A("T-1", "C1"), P("T-1,800,10/12/2026"), S("C1")], cam("C1", despachado=False))
C[-1]["por_que"] = "10/12/2026 es 10 de diciembre o 12 de octubre: no entra. T-1 sigue sin pesar y el camión no sale"
c("la pesada ignorada no aparece al reabrir", "R11", 1, "Se ignoró por estar despachada; al deshacer la carga y la salida, T-1 pesa lo de antes",
  DOS + [S("C1"), P("T-1,900," + H, "T-2,510," + H), Z, Z], {**peso("T-1", 800, "bascula"), **peso("T-2", 500, "bascula"), "camiones.C1.despachado": False})
c("despachada fuera de la lista nueva y pesada", "R11", 0, "T-1 salió y ya no viene en tarimas; su pesada se ignora y se dice",
  SALIO + [T("T-2,Laredo,300"), P("T-1,900," + H, "T-2,310," + H)], {"ignoradas": ["T-1"], "tarimas.T-1.peso": [800], "tarimas.T-2.peso": [310]})
c("tarifa vieja y nueva en un archivo", "R5", 1, "Laredo viene más vieja y no cambia (1200); Saltillo es del mismo día y sí: 500 x 2.5 = 1250",
  [T("T-1,Laredo,800", "T-2,Saltillo,500"), A("T-1", "C1"), A("T-2", "C2"), F("Laredo,1.5," + H, "Saltillo,2," + H), F("Laredo,1.1,2026-12-19", "Saltillo,2.5," + H)],
  {"camiones.C1.costo": [1200], "camiones.C2.costo": [1250]})
c("cotizacion nueva sin costo no deja salir", "R7", 1, "La más nueva viene sin costo: Laredo se queda sin tarifa y C1 no sale",
  LISTO + [N, F("Laredo,,2026-12-22"), S("C1")], cam("C1", despachado=False, costo=[]))
c("sale el ultimo dia de pesada y tarifa", "R7", 0, "Día 8, pesada del día 1 (7 días) y tarifa del 28 de noviembre (30 días): las dos sirven, 1200",
  [T1, W("T-1", 800), A("T-1", "C1"), F("Laredo,1.5,28/11/2026")] + [N]*7 + [S("C1")], {"dia": 8, "aviso": False, **cam("C1", despachado=True, costo=[1200])})
c("un dia tarde por la tarifa", "R7", 1, "Día 8: la tarifa del 27 de noviembre ya tiene 31 días; la pesada aún sirve pero no sale",
  [T1, W("T-1", 800), A("T-1", "C1"), F("Laredo,1.5,2026-11-27")] + [N]*7 + [S("C1")], cam("C1", despachado=False, costo=[]))
c("mover la ultima a otro camion", "R7", 1, "Al cambiarla de camión, C1 queda vacío y no sale; C3 sí",
  LISTO + [A("T-1", "C3"), S("C1"), S("C3")], {"camiones.C1.despachado": False, "camiones.C1.posiciones": 0, "camiones.C3.despachado": True, "camiones.C3.costo": [1200]})
c("rechazada y despues la misma tarima bien", "R4", 0, "La acción rechazada no cambia nada y la siguiente que sí se hace borra el aviso",
  LISTO + [A("T-1", "C2"), S("C1")], {"aviso": False, "tarimas.T-1.camion": "C1", "camiones.C1.despachado": True})
c("reiniciar tras salir permite usar el camion", "R12", 0, "Reiniciar vuelve al inicio: C1 está abierto otra vez",
  SALIO + [R] + LISTO, {"aviso": False, "tarimas.T-1.camion": "C1", "tarimas.T-1.despachada": False, "camiones.C1.despachado": False})
json.dump(C, open("/home/claude/comparacion/pruebas/casos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("archivos", MARCA0, "reglas", MARCA1 - MARCA0, "combinaciones", len(C) - MARCA1)
