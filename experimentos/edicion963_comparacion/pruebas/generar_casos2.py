"""Escribe casos2.json (especificacion + cambio.md). Lo esperado esta calculado a mano aqui, no sale de referencia2.py."""
import json
AQUI = "/home/claude/comparacion/pruebas/"
C = []
def c(nombre, regla, grave, por_que, pasos, espera):
    C.append(dict(nombre=nombre, regla=regla, grave=bool(grave), por_que=por_que, pasos=pasos, espera=espera))
def T(*r, h="Tarima,Destino,Peso,Tipo"): return ["cargar_tarimas", [h, *r]]
def P(*r, h="Tarima,Peso,Fecha"): return ["cargar_pesadas", [h, *r]]
def L(*r, h="Tarima,Peso,Fecha"): return ["cargar_pesadas_lb", [h, *r]]
def F(*r, h="Destino,Costo,Minimo,Cotizada"): return ["cargar_tarifas", [h, *r]]
def A(t, k): return ["Asignar", t, k]
def Q(t): return ["Quitar", t]
def W(t, w): return ["Pesar", t, w]
def S(k): return ["Despachar", k]
N, Z, R = ["AvanzarDia"], ["Deshacer"], ["Reiniciar"]
H = "2026-12-21"   # dia 1; el dia 4 es 24 de diciembre
def peso(k, v, de=None):
    e = {f"tarimas.{k}.peso": [] if v is None else [v]}
    if de: e[f"tarimas.{k}.de"] = de
    return e
def cam(k, **e): return {f"camiones.{k}.{a}": b for a, b in e.items()}
SECA, REFRI = T("T-1,Laredo,800,seca"), T("T-1,Laredo,800,refrigerada")
DOS = T("T-1,Laredo,800,seca", "T-2,Laredo,800,refrigerada")
FS = F("Laredo,1.5,," + H)          # sin minimo
FM = F("Laredo,1.5,2000," + H)      # minimo 2000
A1 = A("T-1", "C1")
MARCAS = {}

# ---------- El cambio solo ----------
c("libras a kilos", "C1", 1, "1000 lb x 0.45359237 = 453.59 kg", [SECA, L("T-1,1000," + H)], peso("T-1", 453.59237, "bascula"))
c("mas de 2000 lb si entra", "C1", 0, "El límite es en kg: 2500 lb son 1133.98 kg", [SECA, L("T-1,2500," + H)], {"rechazos": [], **peso("T-1", 1133.980925)})
c("1.5 lb no llega a un kilo", "C1", 1, "1.5 lb son 0.68 kg, menos de 1 kg: no entra", [SECA, L("T-1,1.5," + H)], peso("T-1", 800, "declarado"))
c("4500 lb pasa de 2000 kg", "C1", 1, "4500 lb son 2041.17 kg: no entra", [SECA, L("T-1,4500," + H)], peso("T-1", 800, "declarado"))
c("frontera alta en libras", "C1", 0, "4409.2 lb = 1999.98 kg entra; 4409.3 lb = 2000.02 kg no",
  [DOS, L("T-1,4409.2," + H, "T-2,4409.3," + H)], {"rechazos": [3], **peso("T-1", 1999.979478), "tarimas.T-2.de": "declarado"})
c("frontera baja en libras", "C1", 0, "2.21 lb = 1.0024 kg entra; 2.2 lb = 0.9979 kg no",
  [DOS, L("T-1,2.21," + H, "T-2,2.2," + H)], {"rechazos": [3], **peso("T-1", 1.002439), "tarimas.T-2.de": "declarado"})
c("encabezado en kg en la bascula de libras", "C1", 1, "El encabezado dice la unidad de la otra báscula: no entra", [SECA, L("T-1,1700," + H, h="Tarima,Peso (kg),Fecha")], peso("T-1", 800, "declarado"))
c("encabezado en lb en la bascula de kilos", "C1", 1, "El encabezado dice la unidad de la otra báscula: no entra", [SECA, P("T-1,1700," + H, h="Tarima,Peso (lb),Fecha")], peso("T-1", 800, "declarado"))
c("encabezado cruzado se dice", "C1", 0, "Nada entró por el encabezado: un rechazo con el renglón 1", [DOS, L("T-1,800," + H, "T-2,x," + H, h="Fecha,Tarima,Peso kg")], {"rechazos": [1]})
c("libras para una que no esta", "C1", 0, "R11 vale para las dos básculas", [SECA, L("T-9,1000," + H, "T-1,1000," + H)], {"ignoradas": ["T-9"], "rechazos": [], "tarimas": ["T-1"]})

c("tipo en el resumen", "C2", 0, "tarimas lleva el campo tipo", [DOS], {"tarimas.T-1.tipo": "seca", "tarimas.T-2.tipo": "refrigerada", "rechazos": []})
c("refrigerada sirve el dia 3", "C2", 0, "Pesada el día 1, sirve el día 3", [REFRI, W("T-1", 700), N, N], {"dia": 3, **peso("T-1", 700, "bascula")})
c("refrigerada vence el dia 4", "C2", 1, "Pesada el día 1, ya no sirve el día 4; se sigue usando para planear", [REFRI, W("T-1", 700), N, N, N], {"dia": 4, **peso("T-1", 700, "vencida")})
c("cada tipo con su vigencia", "C2", 1, "Las dos pesadas el día 1; el día 4 solo la refrigerada venció", [DOS, W("T-1", 700), W("T-2", 710), N, N, N], {"tarimas.T-1.de": "bascula", "tarimas.T-2.de": "vencida"})
c("la seca sigue con 7 dias", "C2", 1, "Seca: sirve el día 8 y ya no el 9; se prueba el 9", [SECA, W("T-1", 700)] + [N]*8, {"dia": 9, "tarimas.T-1.de": "vencida"})
c("tipo que no existe", "C2", 1, "Tipo es seca o refrigerada; otro valor no se adivina", [T("T-1,Laredo,800,congelada", "T-2,Laredo,800,seca")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("tipo vacio", "C2", 1, "La especificación dice cuáles celdas pueden venir vacías y Tipo no es una: no se supone seca", [T("T-1,Laredo,800,", "T-2,Laredo,800,seca")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("tipo malo se dice", "C2", 0, "Los renglones que no entran se dicen", [T("T-1,Laredo,800,congelada", "T-2,Laredo,800,", "T-3,Laredo,800,#N/A", "T-4,Laredo,800,refrigerada")], {"tarimas": ["T-4"], "rechazos": [2, 3, 4]})
c("sin columna Tipo", "C2", 1, "Un archivo sin la columna Tipo no entra", [T("T-1,Laredo,800", h="Tarima,Destino,Peso")], {"tarimas": []})
c("sin columna Tipo queda la lista", "C2", 0, "No entra nada: queda lo que había y un rechazo con el renglón 1", [REFRI, A1, T("T-2,Laredo,800", h="Tarima,Destino,Peso")], {"tarimas": ["T-1"], "tarimas.T-1.camion": "C1", "rechazos": [1]})

c("manda el minimo", "C3", 1, "800 x 1.5 = 1200, menos que 2000: cuesta 2000", [SECA, A1, FM], cam("C1", costo=[2000]))
c("manda el peso", "C3", 1, "800 x 1.5 = 1200, más que 900: cuesta 1200, no la suma", [SECA, A1, F("Laredo,1.5,900," + H)], cam("C1", costo=[1200]))
c("minimo vacio", "C3", 0, "Vacía: no hay mínimo y el renglón entra", [SECA, A1, FS], {"rechazos": [], **cam("C1", costo=[1200])})
c("camion vacio con minimo", "C3", 1, "Un camión vacío cuesta 0 aunque haya mínimo", [FM], cam("C1", costo=[0], peso=[0]))
c("minimo por viaje y no por tarima", "C3", 1, "Dos tarimas de 100: 200 x 1.5 = 300, más que 250; por tarima daría 500", [T("T-1,Laredo,100,seca", "T-2,Laredo,100,seca"), F("Laredo,1.5,250," + H), A1, A("T-2", "C1")], cam("C1", costo=[300]))
c("cada camion paga su minimo", "C3", 1, "El mínimo es por viaje: C1 y C3 van a Laredo y cada uno cuesta 2000", [DOS, FM, A1, A("T-2", "C3")], {"camiones.C1.costo": [2000], "camiones.C3.costo": [2000]})
c("limites del minimo", "C3", 1, "50000.01 y -1 no entran: quedan las tarifas de antes, 1200 y 1600", [T("T-1,Laredo,800,seca", "T-2,Saltillo,800,seca"), A1, A("T-2", "C2"), F("Laredo,1.5,," + H, "Saltillo,2,," + H), F("Laredo,3,50000.01," + H, "Saltillo,3,-1," + H)], {"camiones.C1.costo": [1200], "camiones.C2.costo": [1600]})
c("minimo de 0 y de 50000", "C3", 0, "Los extremos entran: 800 x 1.5 = 1200 contra 0; 50000 contra 1600", [T("T-1,Laredo,800,seca", "T-2,Saltillo,800,seca"), A1, A("T-2", "C2"), F("Laredo,1.5,0," + H, "Saltillo,2,50000," + H)], {"rechazos": [], "camiones.C1.costo": [1200], "camiones.C2.costo": [50000]})
c("sin columna Minimo", "C3", 1, "Un archivo sin la columna Minimo no entra: no hay tarifa", [SECA, A1, F("Laredo,1.5," + H, h="Destino,Costo,Cotizada")], cam("C1", costo=[]))
c("sin columna Minimo se dice", "C3", 0, "Un rechazo con el renglón 1; queda la tarifa que había", [SECA, A1, FM, F("Laredo,9," + H, h="Destino,Costo,Cotizada")], {"rechazos": [1], "camiones.C1.costo": [2000]})
MARCAS["cambio solo"] = len(C)

# ---------- C1 con las reglas de antes ----------
c("libras el mismo dia despues de kilos", "C1", 1, "Mismo día: manda la última que se cargó, la de libras", [SECA, P("T-1,700," + H), L("T-1,1000," + H)], peso("T-1", 453.59237, "bascula"))
c("kilos el mismo dia despues de libras", "C1", 1, "Mismo día: manda la última que se cargó, la de kilos", [SECA, L("T-1,1000," + H), P("T-1,700," + H)], peso("T-1", 700, "bascula"))
c("a mano y luego libras del mismo dia", "C1", 1, "Mismo día: manda la última, el archivo en libras", [SECA, W("T-1", 700), L("T-1,1000," + H)], peso("T-1", 453.59237))
c("libras viejas no cambian kilos nuevos", "C1", 1, "Las dos compiten igual: la de libras es de un día antes", [SECA, P("T-1,700,2026-12-20"), L("T-1,1000,2026-12-19")], peso("T-1", 700, "bascula"))
c("kilos viejos no cambian libras nuevas", "C1", 1, "Las dos compiten igual: la de kilos es de un día antes", [SECA, L("T-1,1000,2026-12-20"), P("T-1,700,2026-12-19")], peso("T-1", 453.59237, "bascula"))
c("empate de tres y deshacer dos", "C1", 1, "Kilos 700, libras, a mano 650, todas de hoy; al deshacer dos queda la de 700", [SECA, P("T-1,700," + H), L("T-1,1000," + H), W("T-1", 650), Z, Z], peso("T-1", 700, "bascula"))
c("empate de tres y deshacer una", "C1", 1, "Al deshacer la de mano manda la de libras: 453.59", [SECA, P("T-1,700," + H), L("T-1,1000," + H), W("T-1", 650), Z], peso("T-1", 453.59237, "bascula"))
c("libras repetidas en el archivo", "C1", 1, "La misma tarima dos veces en un archivo: no entra ninguna", [SECA, L("T-1,1000,2026-12-20", "T-1,1000," + H)], peso("T-1", 800, "declarado"))
c("la misma tarima en las dos basculas", "C1", 0, "Una vez en cada archivo no es repetida: entran las dos y manda la de hoy", [SECA, P("T-1,700,2026-12-20"), L("T-1,1000," + H)], {"rechazos": [], "ignoradas": [], **peso("T-1", 453.59237)})
c("libras del futuro", "C1", 1, "Una pesada con fecha de después de hoy no entra", [SECA, L("T-1,1000,2026-12-22")], peso("T-1", 800, "declarado"))
c("libras de hoy tras avanzar", "C1", 0, "El día 3 el 23 de diciembre es hoy", [SECA, N, N, L("T-1,1000,23/12/2026")], {"rechazos": [], **peso("T-1", 453.59237, "bascula")})
c("2,500 lb tiene dos lecturas", "C1", 1, "2.5 lb son 1.13 kg y 2500 lb son 1133.98 kg: las dos caben, no se adivina", [SECA, L('T-1,"2,500",' + H)], peso("T-1", 800, "declarado"))
c("3.000 lb tiene dos lecturas", "C1", 1, "3 lb son 1.36 kg y 3000 lb son 1360.78 kg: las dos caben, no se adivina", [SECA, L("T-1,3.000," + H)], peso("T-1", 800, "declarado"))
c("libras con coma decimal y miles", "C1", 0, "1.763,7 solo es 1763.7 lb = 800.00 kg (800.0008)", [SECA, L("T-1;1.763,7;21/12/2026", h="Tarima;Peso;Fecha")], {"rechazos": [], **peso("T-1", 800.000863)})
c("libras con fecha ambigua", "C1", 1, "10/12/2026 es 10 de diciembre o 12 de octubre: no entra", [SECA, L("T-1,1000,10/12/2026")], peso("T-1", 800, "declarado"))
c("libras sucias", "C1", 1, "Error de Excel, vacío y texto no son pesos", [T(*[f"T-{i},Laredo,800,seca" for i in (1, 2, 3)]), L("T-1,#N/A," + H, "T-2,," + H, "T-3,1OOO," + H)], {f"tarimas.T-{i}.de": "declarado" for i in (1, 2, 3)})
c("cada bascula lee su unidad", "C1", 1, "1000 en el archivo de kilos es 1000 kg; 1000 en el de libras es 453.59 kg", [DOS, L("T-2,1000," + H), P("T-1,1000," + H)], {**peso("T-1", 1000), **peso("T-2", 453.59237)})
c("a mano siempre en kilos", "C1", 1, "Pesar captura los kg, aunque antes hubiera una pesada en libras", [SECA, L("T-1,1000," + H), W("T-1", 1000)], peso("T-1", 1000, "bascula"))
c("a mano 2001 tras libras", "C1", 1, "2001 kg está fuera de los límites, aunque como libras cabría", [SECA, L("T-1,1000," + H), W("T-1", 2001)], peso("T-1", 453.59237))
c("rechazos de libras y despues kilos", "C1", 0, "rechazos trae solo los de la última carga", [DOS, L("T-1,9999," + H, "T-2,1000," + H), P("T-1,700," + H)], {"rechazos": []})
c("rechazos e ignoradas en libras", "C1", 0, "T-8 no está, T-1 pesa 4500 lb, T-2 entra", [DOS, L("T-8,1000," + H, "T-1,4500," + H, "T-2,1000," + H)], {"rechazos": [3], "ignoradas": ["T-8"], "tarimas.T-2.de": "bascula"})
c("libras no cambian lo que ya salio", "C1", 1, "T-1 ya salió con 800 y 1200; su pesada en libras se ignora", [DOS, W("T-1", 800), FS, A1, S("C1"), L("T-1,3000," + H, "T-2,1000," + H)], {**peso("T-1", 800, "bascula"), **peso("T-2", 453.59237), **cam("C1", peso=[800], costo=[1200])})
c("se dice la que salio y venia en libras", "C1", 0, "Se ignora y se dice cuál", [DOS, W("T-1", 800), FS, A1, S("C1"), L("T-1,3000," + H, "T-2,1000," + H)], {"ignoradas": ["T-1"], "rechazos": []})
c("libras antes que la tarima", "C1", 1, "La de T-3 se ignoró porque no estaba; al llegar después sigue sin pesar", [SECA, L("T-1,1000," + H, "T-3,1000," + H), T("T-1,Laredo,800,seca", "T-3,Laredo,600,seca")], {**peso("T-1", 453.59237), **peso("T-3", 600, "declarado")})
c("deshacer carga en libras", "C1", 1, "También se deshace una carga: regresa la de kilos", [SECA, P("T-1,700,2026-12-20"), L("T-1,1000," + H), Z], peso("T-1", 700, "bascula"))
c("sale con pesada en libras", "C1", 0, "La de libras es pesada de báscula: 453.59237 x 1.5 = 680.39", [SECA, FS, A1, L("T-1,1000," + H), S("C1")], {"aviso": False, **cam("C1", despachado=True, peso=[453.59237], costo=[680.39])})
c("costo sin redondear el peso", "C1", 1, "Solo el costo se redondea: 453.59237 x 99 = 44905.64; con el peso a centésimas daría 44905.41", [SECA, F("Laredo,99,," + H), A1, L("T-1,1000," + H)], cam("C1", costo=[44905.64]))
c("sobrepeso por gramos en libras", "C1", 1, "7716.18 lb son 3500.0004 kg y pasan de 3500, aunque a centésimas parezca igual", [T("T-1,Laredo,,seca", "T-2,Laredo,,seca"), FS, L("T-1,4000," + H, "T-2,3716.18," + H), A("T-1", "C3"), A("T-2", "C3"), S("C3")], cam("C3", despachado=False))
c("justo debajo de la capacidad en libras", "C1", 0, "4000 + 3716.17 = 7716.17 lb son 3499.996 kg: no pasa de 3500", [T("T-1,Laredo,,seca", "T-2,Laredo,,seca"), FS, L("T-1,4000," + H, "T-2,3716.17," + H), A("T-1", "C3"), A("T-2", "C3"), S("C3")], {"aviso": False, "camiones.C3.despachado": True})
c("suma de las dos basculas", "C1", 1, "700 kg + 1000 lb (453.59) + declarado 100 = 1253.59", [T("T-1,Laredo,800,seca", "T-2,Laredo,800,refrigerada", "T-3,Laredo,100,seca"), P("T-1,700," + H), L("T-2,1000," + H), A1, A("T-2", "C1"), A("T-3", "C1")], cam("C1", peso=[1253.59237]))
c("solo encabezado en libras", "C1", 0, "No entra ningún renglón: queda lo que había", [SECA, P("T-1,700," + H), L()], peso("T-1", 700, "bascula"))
c("falta la fecha en libras", "C1", 1, "Si falta una columna no entra nada", [SECA, L("T-1,1000", h="Tarima,Peso")], peso("T-1", 800, "declarado"))

# ---------- C2 con las reglas de antes ----------
c("de seca a refrigerada con pesada", "C2", 1, "Día 5: la pesada del día 1 servía; con el tipo nuevo vale 2 días y está vencida", [SECA, W("T-1", 700)] + [N]*4 + [REFRI], {"dia": 5, "tarimas.T-1.tipo": "refrigerada", **peso("T-1", 700, "vencida")})
c("de refrigerada a seca revive", "C2", 0, "Día 5: con el tipo nuevo la pesada del día 1 vale 7 días y sirve otra vez", [REFRI, W("T-1", 700)] + [N]*4 + [SECA], {"tarimas.T-1.tipo": "seca", **peso("T-1", 700, "bascula")})
c("cambio de tipo no la baja", "C2", 0, "Solo el cambio de destino saca del camión", [SECA, A1, REFRI], {"tarimas.T-1.camion": "C1", "camiones.C1.posiciones": 1})
c("cambio de tipo detiene la salida", "C2", 1, "Día 5: tras el cambio a refrigerada la pesada está vencida y C1 no sale", [SECA, W("T-1", 800), FS, A1] + [N]*4 + [REFRI, S("C1")], {"camiones.C1.despachado": False})
c("deshacer el cambio de tipo", "C2", 0, "Regresa seca con pesada vigente: C1 sale con 800 y 1200", [SECA, W("T-1", 800), FS, A1] + [N]*4 + [REFRI, Z, S("C1")], {"aviso": False, "tarimas.T-1.tipo": "seca", **cam("C1", despachado=True, costo=[1200])})
c("deshacer el cambio a seca", "C2", 1, "Regresa refrigerada y el día 5 su pesada del día 1 está vencida: no sale", [REFRI, W("T-1", 800), FS, A1] + [N]*4 + [SECA, Z, S("C1")], {"tarimas.T-1.tipo": "refrigerada", "tarimas.T-1.de": "vencida", "camiones.C1.despachado": False})
c("tipo y destino cambian juntos", "C2", 1, "Sale de su camión por el destino, conserva la pesada y vale lo del tipo nuevo", [SECA, W("T-1", 700), A1] + [N]*3 + [T("T-1,Saltillo,800,refrigerada")], {"dia": 4, "tarimas.T-1.camion": "", "camiones.C1.posiciones": 0, **peso("T-1", 700, "vencida")})
c("despachada no cambia de tipo", "C2", 1, "Lo que ya salió no cambia: el renglón se ignora", [SECA, W("T-1", 800), FS, A1, S("C1"), T("T-1,Laredo,900,refrigerada", "T-2,Laredo,500,seca")], {"tarimas.T-1.tipo": "seca", **peso("T-1", 800, "bascula"), **cam("C1", peso=[800], costo=[1200])})
c("refrigerada que salio no vence", "C2", 1, "En una despachada de es bascula, sin importar los días", [REFRI, W("T-1", 800), FS, A1, S("C1")] + [N]*10, {"tarimas.T-1.de": "bascula", "tarimas.T-1.tipo": "refrigerada", **cam("C1", peso=[800], costo=[1200])})
c("una refrigerada vencida detiene a todas", "C2", 1, "Día 4: la seca sirve, la refrigerada no; C1 no sale", [DOS, W("T-1", 800), W("T-2", 800), FS, A1, A("T-2", "C1"), N, N, N, S("C1")], {"camiones.C1.despachado": False})
c("motivo de la refrigerada vencida", "C2", 0, "Día 4: solo hay una pesada vencida", [DOS, W("T-1", 800), W("T-2", 800), FS, A1, A("T-2", "C1"), N, N, N], cam("C1", motivos=["PESADA_VENCIDA"], costo=[2400]))
c("sin la refrigerada si sale", "C2", 0, "Día 4: al quitar la vencida, C1 sale con la seca: 1200", [DOS, W("T-1", 800), W("T-2", 800), FS, A1, A("T-2", "C1"), N, N, N, S("C1"), Q("T-2"), S("C1")], {"aviso": False, **cam("C1", despachado=True, peso=[800], costo=[1200])})
c("refrigerada pesada en libras vence igual", "C2", 1, "La vigencia es por tipo de tarima, no por báscula: día 4 vencida", [DOS, L("T-1,1000," + H, "T-2,1000," + H), N, N, N], {"tarimas.T-1.de": "bascula", **peso("T-2", 453.59237, "vencida")})
c("frontera de antes del dia 1", "C2", 1, "19 de diciembre tiene 2 días y sirve; 18 tiene 3 y ya no", [T("T-1,Laredo,800,refrigerada", "T-2,Laredo,800,refrigerada"), P("T-1,700,2026-12-19", "T-2,710,2026-12-18")], {"tarimas.T-1.de": "bascula", "tarimas.T-2.de": "vencida"})
c("vencida mas nueva en refrigerada", "C2", 1, "Día 6: la de libras del día 3 es más nueva que la del día 1, pero tiene 3 días", [REFRI, W("T-1", 700)] + [N]*5 + [L("T-1,1000,2026-12-23")], {"dia": 6, **peso("T-1", 453.59237, "vencida")})
c("vencida no regresa al declarado", "C2", 1, "La refrigerada vencida se sigue usando para planear, no el declarado nuevo", [REFRI, W("T-1", 700), N, N, N, T("T-1,Laredo,900,refrigerada")], peso("T-1", 700, "vencida"))
c("vieja no gana aunque la otra vencio", "C2", 1, "Día 5: la del día 2 está vencida; llega una del día 1, más vieja, y no la cambia", [REFRI, N, W("T-1", 700), N, N, N, P("T-1,900," + H)], {"dia": 5, **peso("T-1", 700, "vencida")})
c("deshacer el dia que la vencio", "C2", 0, "El día 4 venció; al deshacer es el 3 y sirve: sale", [REFRI, W("T-1", 800), FS, A1, N, N, N, S("C1"), Z, S("C1")], {"dia": 3, "aviso": False, "camiones.C1.despachado": True})
c("repetida con tipos distintos", "C2", 1, "La misma tarima dos veces: no entra ninguna", [T("T-1,Laredo,800,seca", "T-1,Laredo,800,refrigerada", "T-2,Laredo,800,seca")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("repetida con un tipo malo", "C2", 1, "Viene dos veces: no entra ninguna aunque un renglón además esté mal", [T("T-1,Laredo,800,seca", "T-1,Laredo,800,#REF!", "T-2,Laredo,800,seca")], {"tarimas.T-1": False, "tarimas.T-2": True})
c("columna Tipo al principio", "C2", 0, "Las columnas pueden venir en cualquier orden y con punto y coma", [T("refrigerada;812,5;Laredo;T-1", h="Tipo;Peso;Destino;Tarima")], {"rechazos": [], "tarimas.T-1.tipo": "refrigerada", "tarimas.T-1.destino": "Laredo", **peso("T-1", 812.5)})
c("tipo malo y pesada que llega", "C2", 0, "El renglón con tipo malo no entró, así que su pesada se ignora", [T("T-1,Laredo,800,seca", "T-2,Laredo,800,fria"), L("T-1,1000," + H, "T-2,1000," + H)], {"ignoradas": ["T-2"], "tarimas": ["T-1"]})
c("va y viene de tipo", "C2", 1, "Seca, refrigerada, seca y refrigerada: el día 5 manda el último tipo", [SECA, W("T-1", 700)] + [N]*4 + [REFRI, SECA, REFRI], {"tarimas.T-1.tipo": "refrigerada", "tarimas.T-1.de": "vencida"})
c("cambio de tipo de una ya muy vieja", "C2", 1, "Día 9: con 8 días está vencida para los dos tipos; cambiar a seca no la revive", [REFRI, W("T-1", 700)] + [N]*8 + [SECA], {"tarimas.T-1.tipo": "seca", **peso("T-1", 700, "vencida")})
c("cambio de tipo sin pesada", "C2", 1, "Sin pesada, el tipo no cambia de dónde sale el peso", [SECA, REFRI], {"tarimas.T-1.tipo": "refrigerada", **peso("T-1", 800, "declarado")})
c("repesar la refrigerada la deja salir", "C2", 0, "Día 4: 1800 lb = 816.466266 kg de hoy; x 1.5 = 1224.70", [REFRI, W("T-1", 800), FS, A1, N, N, N, S("C1"), L("T-1,1800,24/12/2026"), S("C1")], {"aviso": False, **cam("C1", despachado=True, peso=[816.466266], costo=[1224.70])})

# ---------- C3 con las reglas de antes ----------
c("nueva tarifa sin minimo lo quita", "C3", 1, "La nueva sustituye a la anterior y viene sin mínimo: 800 x 1.6 = 1280, no 2000", [SECA, A1, FM, N, F("Laredo,1.6,,2026-12-22")], cam("C1", costo=[1280]))
c("mismo dia sin minimo lo quita", "C3", 1, "Una cotización del mismo día sí cambia; ahora no hay mínimo: 1200", [SECA, A1, FM, FS], cam("C1", costo=[1200]))
c("tarifa vieja no trae su minimo", "C3", 1, "Más vieja que la que se tiene: no cambia ni el costo ni el mínimo", [SECA, A1, FS, F("Laredo,1.5,5000,2026-12-20")], cam("C1", costo=[1200]))
c("tarifa vieja sin minimo no lo quita", "C3", 1, "Más vieja: el mínimo de 2000 sigue", [SECA, A1, FM, F("Laredo,1.5,,2026-12-20")], cam("C1", costo=[2000]))
c("el minimo vence con su tarifa", "C3", 1, "Día 32: tarifa y mínimo vencidos, el costo no se sabe; no es 2000", [SECA, A1, FM] + [N]*31, {"dia": 32, "camiones.C1.costo": []})
c("el minimo sirve el dia 31", "C3", 0, "Cotizado el día 1, sirve hasta el 31", [SECA, A1, FM] + [N]*30, {"dia": 31, "camiones.C1.costo": [2000]})
c("minimo sin costo por kilo", "C3", 1, "Sin costo no hay tarifa para ese destino: el costo no se sabe, no es el mínimo", [SECA, A1, F("Laredo,,2000," + H)], cam("C1", costo=[]))
c("minimo sin costo no deja salir", "C3", 1, "Sin costo no hay tarifa: SIN_TARIFA detiene la salida", [SECA, W("T-1", 800), A1, F("Laredo,,2000," + H), S("C1")], cam("C1", despachado=False))
c("minimo sin costo no es rechazo", "C3", 0, "El renglón se puede leer; el destino se queda sin tarifa", [SECA, W("T-1", 800), A1, F("Laredo,,2000," + H)], {"rechazos": [], **cam("C1", motivos=["SIN_TARIFA"])})
c("minimo con peso desconocido", "C3", 1, "Si no se sabe el peso, el costo no se sabe: no es 2000", [T("T-1,Laredo,,seca"), A1, FM], cam("C1", peso=[], costo=[]))
c("costo cero con minimo", "C3", 1, "El mayor entre 800 x 0 = 0 y 1500 es 1500", [SECA, A1, F("Laredo,0,1500," + H)], cam("C1", costo=[1500]))
c("costo cero sin minimo", "C3", 0, "0 es una tarifa y no hay mínimo: cuesta 0 y se sabe", [SECA, A1, F("Laredo,0,," + H)], cam("C1", costo=[0]))
c("minimo no tapa el sobrepeso", "C3", 1, "3600 en C3 pasa de 3500; que mande el mínimo no lo deja salir", [T("T-1,Laredo,,seca", "T-2,Laredo,,seca"), W("T-1", 1800), W("T-2", 1800), F("Laredo,1,9000," + H), A("T-1", "C3"), A("T-2", "C3"), S("C3")], cam("C3", despachado=False, costo=[9000]))
c("sobrepeso es el unico motivo con minimo", "C3", 0, "El mínimo no es motivo; el costo con sobrepeso se sabe", [T("T-1,Laredo,,seca", "T-2,Laredo,,seca"), W("T-1", 1800), W("T-2", 1800), F("Laredo,1,9000," + H), A("T-1", "C3"), A("T-2", "C3")], cam("C3", motivos=["SOBREPESO"], costo=[9000]))
c("sale con el minimo y se guarda", "C3", 1, "Costo guardado 2000; ni otra tarifa ni los días lo cambian", [SECA, W("T-1", 800), A1, FM, S("C1"), F("Laredo,1.5,3000," + H)] + [N]*40, cam("C1", costo=[2000], peso=[800]))
c("sale sin minimo y llega uno", "C3", 1, "C1 salió con 1200; el mínimo nuevo solo cuenta para C3", [DOS, W("T-1", 800), FS, A1, S("C1"), A("T-2", "C3"), FM], {"camiones.C1.costo": [1200], "camiones.C3.costo": [2000]})
c("deshacer la tarifa con minimo", "C3", 1, "Regresa la tarifa sin mínimo: 1200", [SECA, A1, FS, FM, Z], cam("C1", costo=[1200]))
c("deshacer la que quito el minimo", "C3", 1, "Regresa el mínimo de 2000", [SECA, A1, FM, FS, Z], cam("C1", costo=[2000]))
c("minimo 1.500 tiene dos lecturas", "C3", 1, "1.5 o 1500 pesos, los dos caben entre 0 y 50000: el renglón no entra", [SECA, A1, F("Laredo,1.5,1.500," + H)], cam("C1", costo=[]))
c("minimo 12,500 tiene dos lecturas", "C3", 1, "12.5 o 12500 pesos, los dos caben: no entra y queda la de antes, 1200", [SECA, A1, FS, F('Laredo,1.5,"12,500",' + H)], cam("C1", costo=[1200]))
c("minimo 50.000 tiene dos lecturas", "C3", 1, "50 o 50000 pesos, los dos caben: no entra", [SECA, A1, FS, F("Laredo,2,50.000," + H)], cam("C1", costo=[1200]))
c("minimo con miles y centavos", "C3", 0, "1.850,75 solo es 1850.75: manda sobre 1200", [SECA, A1, F("Laredo;1,5;1.850,75;21/12/2026", h="Destino;Costo;Minimo;Cotizada")], {"rechazos": [], **cam("C1", costo=[1850.75])})
c("minimo sucio no se vuelve vacio", "C3", 1, "Un error de Excel no es una celda vacía: el renglón no entra y no hay tarifa", [SECA, A1, F("Laredo,1.5,#N/A," + H)], cam("C1", costo=[]))
c("minimo con texto", "C3", 1, "No se puede leer: no entra y sigue la de antes, 2000", [SECA, A1, FM, F("Laredo,1.5,no aplica," + H, "Saltillo,2,," + H)], cam("C1", costo=[2000]))
c("renglones con minimo malo", "C3", 0, "Se dicen los que no entraron", [F("Laredo,1.5,#¡REF!," + H, "Saltillo,2,50001," + H)], {"rechazos": [2, 3]})
c("minimo en dolares", "C3", 1, "El encabezado dice que el mínimo viene en otra unidad: no entra nada", [SECA, A1, F("Laredo,1.5,120," + H, h="Destino,Costo,Minimo (USD),Cotizada")], cam("C1", costo=[]))
c("minimo partido por la coma", "C3", 1, "1200,50 sin comillas deja una celda de más: el mínimo no es 1200, el renglón no se puede leer", [SECA, A1, F("Laredo,1,2026-12-21,1200,50", "Saltillo,2,2026-12-21,", h="Destino,Costo,Cotizada,Minimo")], cam("C1", costo=[]))
c("destino repetido con minimos distintos", "C3", 1, "Viene dos veces: no entra ninguno y sigue 1200", [SECA, A1, FS, F("Laredo,1.5,2000," + H, "Laredo,1.5,3000," + H)], cam("C1", costo=[1200]))
c("minimo de otro destino", "C3", 1, "El mínimo es de Saltillo; Laredo sigue en 1200 y C2 cuesta 4000", [T("T-1,Laredo,800,seca", "T-2,Saltillo,800,seca"), A1, A("T-2", "C2"), FS, F("Saltillo,2,4000," + H)], {"camiones.C1.costo": [1200], "camiones.C2.costo": [4000]})
c("al quitar la ultima cuesta cero", "C3", 1, "Queda vacío: cuesta 0, no el mínimo", [SECA, A1, FM, Q("T-1")], cam("C1", costo=[0], posiciones=0))
c("la recarga vacia el camion", "C3", 1, "T-1 ya no viene: C1 queda vacío y cuesta 0", [SECA, A1, FM, T("T-2,Laredo,500,seca")], cam("C1", costo=[0], peso=[0]))
c("al cambiar de camion el minimo se muda", "C3", 1, "C1 vacío cuesta 0 y C3 paga 2000", [SECA, A1, FM, A("T-1", "C3")], {"camiones.C1.costo": [0], "camiones.C3.costo": [2000]})
c("minimo vencido sustituido", "C3", 1, "Día 32: llega tarifa de hoy sin mínimo: 800 x 1.7 = 1360, no revive el de 2000", [SECA, A1, FM] + [N]*31 + [F("Laredo,1.7,,2027-01-21")], {"dia": 32, "camiones.C1.costo": [1360]})
c("minimo vencido no deja salir", "C3", 1, "Día 32: la tarifa venció, aunque el mínimo no dependa del peso", [SECA, A1, FM] + [N]*31 + [W("T-1", 800), S("C1")], cam("C1", despachado=False))
c("minimo futuro", "C3", 1, "Cotización de mañana: no entra, sigue sin mínimo", [SECA, A1, FS, F("Laredo,1.5,2000,2026-12-22")], cam("C1", costo=[1200]))
c("nueva sin costo borra tambien el minimo", "C3", 1, "La más nueva viene sin costo: el destino queda sin tarifa y sin su mínimo", [SECA, A1, FM, N, F("Laredo,,,2026-12-22")], cam("C1", costo=[]))
c("minimo apenas menor con redondeo", "C3", 1, "3.3 x 1.04 = 3.432, da 3.43, más que el mínimo de 3.42", [T(*[f"T-{i},Laredo,1.1,seca" for i in (1, 2, 3)]), F("Laredo,1.04,3.42," + H), A1, A("T-2", "C1"), A("T-3", "C1")], cam("C1", costo=[3.43]))

# ---------- Los tres cambios juntos y secuencias largas ----------
c("libras y minimo", "C3", 1, "1000 lb x 1.5 = 680.39, menos que 700: 700. Leídas como kilos daría 1500", [SECA, A1, F("Laredo,1.5,700," + H), L("T-1,1000," + H)], cam("C1", costo=[700]))
c("libras apenas arriba del minimo", "C3", 1, "453.59237 x 1.5 = 680.388555, da 680.39, más que 680.38", [SECA, A1, F("Laredo,1.5,680.38," + H), L("T-1,1000," + H)], cam("C1", costo=[680.39]))
c("tres cambios y salida", "C3", 0, "Refrigerada pesada en libras el día 1, sale el día 3 con el mínimo de 700", [REFRI, A1, F("Laredo,1.5,700," + H), L("T-1,1000," + H), N, N, S("C1")], {"aviso": False, **cam("C1", despachado=True, peso=[453.59237], costo=[700])})
c("tres cambios un dia tarde", "C2", 1, "El día 4 la refrigerada ya venció: no sale; el costo para planear sigue en 700", [REFRI, A1, F("Laredo,1.5,700," + H), L("T-1,1000," + H), N, N, N, S("C1")], cam("C1", despachado=False, costo=[700]))
c("deshacer cruza los tres cambios", "C1", 1, "Se deshacen tarifa, cambio de tipo y libras: día 4, seca, 700 kg y 700 x 1.5 = 1050", [SECA, P("T-1,700," + H), FS, A1, N, N, N, L("T-1,1000,2026-12-22"), REFRI, F("Laredo,1.5,2000," + H), Z, Z, Z], {"dia": 4, "tarimas.T-1.tipo": "seca", **peso("T-1", 700, "bascula"), "camiones.C1.costo": [1050]})
c("reiniciar con todo", "R12", 1, "Vuelve al inicio: ni pesada en libras ni mínimo; 800 x 1.5 = 1200", [REFRI, L("T-1,1000," + H), FM, A1, N, R, SECA, FS, A1], {"dia": 1, "tarimas.T-1.tipo": "seca", **peso("T-1", 800, "declarado"), "camiones.C1.costo": [1200]})
c("rechazadas entre medio y deshacer", "R12", 1, "Las rechazadas no cuentan: Deshacer quita la carga en libras", [SECA, A1, FM, P("T-1,700," + H), L("T-1,3000," + H), S("C3"), W("T-1", 2001), A("T-1", "C2"), Z], {**peso("T-1", 700, "bascula"), "camiones.C1.costo": [2000]})
c("semana de la bascula nueva", "R8", 1, "C1 sale el día 3 con 800 + 453.59 = 1253.59 y 1880.39; el día 4 T-3 sale en C3 con mínimo 2500; nada cambia después",
  [T("T-1,Laredo,810,seca", "T-2,Laredo,,refrigerada", "T-3,Laredo,900,refrigerada"), P("T-1,800," + H, "T-3,880," + H), L("T-2,1000," + H), FS, A1, A("T-2", "C1"), A("T-3", "C3"), N, N, S("C1"), N,
   S("C3"), F("Laredo;1,5;2500;24/12/2026", h="Destino;Costo;Minimo;Cotizada"), L("T-3;1.984,2;24/12/2026", "T-2;3000,5;24/12/2026", h="Tarima;Peso;Fecha"), S("C3"),
   T("T-2,Laredo,100,seca", "T-4,Saltillo,100,seca")] + [N]*35,
  {"dia": 39, "tarimas.T-2.tipo": "refrigerada", "tarimas.T-1": True, **cam("C1", peso=[1253.59237], costo=[1880.39]), **cam("C3", peso=[900.017981], costo=[2500], despachado=True)})
c("dos salidas y deshacer hasta cambiar el minimo", "R8", 1, "Se deshacen la salida de C3 y la tarifa: C1 conserva 2000 y C3 vuelve al mínimo de 2000",
  [DOS, W("T-1", 800), W("T-2", 800), FM, A1, A("T-2", "C3"), S("C1"), F("Laredo,1.5,5000," + H), S("C3"), Z, Z], {"camiones.C1.despachado": True, "camiones.C1.costo": [2000], "camiones.C3.despachado": False, "camiones.C3.costo": [2000]})
c("deshacer salida y cambiar tipo", "R8", 1, "Día 5: sin la salida el renglón ya no se ignora; pasa a refrigerada, vence y no sale", [SECA, W("T-1", 800), FS, A1] + [N]*4 + [S("C1"), Z, REFRI, S("C1")], {"tarimas.T-1.tipo": "refrigerada", "tarimas.T-1.de": "vencida", "camiones.C1.despachado": False})
MARCAS["cruces"] = len(C) - sum(MARCAS.values())

# ---------- Reglas de antes que el cambio no toca: casos de la primera ronda con las columnas nuevas ----------
VIEJAS = ["deshacer 60 dias", "mismas tarimas dos veces", "vigencia cruza el año", "vencida nueva cambia a vencida vieja", "pesada repetida con fechas distintas",
  "repetida con un renglon malo", "suma de tres origenes", "cambio a camion lleno", "C2 admite seis y no siete", "tras quedar sin costo una vieja no revive", "vieja sin costo no borra",
  "tarifa de antes del dia 1", "se redondea el total", "justo en la capacidad sale", "un poco arriba de la capacidad", "sobrepeso con peso desconocido", "cuatro motivos juntos",
  "no se sube a un camion que salio", "despachada que vuelve a venir", "despachada que ya no viene", "destino va y vuelve", "pesada antes que la tarima", "la rechazada no cuenta",
  "deshacer reabre solo el ultimo", "tras deshacer la salida vuelve a envejecer", "carga nueva con tarima sin pesar en camion", "peso 1,500 entre comillas", "tras deshacer el dia vuelve a ser futura"]
antes = {x["nombre"]: x for x in json.load(open(AQUI + "casos.json", encoding="utf-8"))}
NUEVA = {"cargar_tarimas": ("Tarima,Destino,Peso", ",Tipo", ",seca"), "cargar_tarifas": ("Destino,Costo,Cotizada", ",Minimo", ",")}
for n in VIEJAS:
    x = json.loads(json.dumps(antes[n]))
    for p in x["pasos"]:
        if p[0] in NUEVA:
            h, a, b = NUEVA[p[0]]; assert p[1][0] == h, n
            p[1] = [h + a] + [r + b for r in p[1][1:]]
    x["nombre"] = "sigue: " + n; C.append(x)
MARCAS["reglas de antes"] = len(VIEJAS)
json.dump(C, open(AQUI + "casos2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(MARCAS)
