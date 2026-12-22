"""Casos escritos antes de que nadie programara la herramienta. python3 casos.py CARPETA"""
import datetime, importlib, io, sys
from datetime import date
HOY = date(2026, 12, 21)
L = "Producto;Parte;Por unidad;Merma"; I = "Parte;Ubicacion;Hay;Contado"; O = "Orden;Producto;Cantidad;Fecha;Prioridad"; A = "Pedido;Parte;Cantidad;Promesa"
LISTA = [L, "M1;ROT;1;", "M1;TOR;8;2", "M2;ROT;1;", "M2;TAP;2;10"]
INV = [I, "ROT;A1;30;2026-12-20", "TOR;A1;300;2026-12-20", "TAP;B1;100;2026-12-20"]
def f(lista=LISTA, inv=INV, ords=("OF-1;M1;10;2026-12-22;1",), lleg=(), hoy=HOY):
    return hoy, {"lista": "\n".join(lista), "inventario": "\n".join(inv), "ordenes": "\n".join([O, *ords]) if ords and not str(ords[0]).startswith("Orden") else "\n".join(ords), "llegadas": "\n".join([A, *lleg])}
def xl(*filas):
    import openpyxl
    w = openpyxl.Workbook()
    for x in filas: w.active.append(x)
    b = io.BytesIO(); w.save(b); return b.getvalue()
C = []
def caso(nombre, grave, entra, espera, rech=None): C.append((nombre, grave, entra, espera, rech))
caso("lista sencilla", 0, f(), {"OF-1": ("LISTA", {})}, [])
caso("merma hacia arriba", 1, f(inv=[I, "ROT;A;30;2026-12-20", "TOR;A;81;2026-12-20"]), {"OF-1": ("FALTA", {"TOR": 1})})            # 81.6 -> 82
caso("merma sin basura de flotante", 0, f(lista=[L, "M1;ROT;1;10"], inv=[I, "ROT;A;11;2026-12-20"]), {"OF-1": ("LISTA", {})})
caso("merma escrita con coma", 1, f(lista=[L, "M1;ROT;1;2,5"], inv=[I, "ROT;A;10;2026-12-20"]), {"OF-1": ("FALTA", {"ROT": 1})})      # 10.25 -> 11
caso("varias ubicaciones", 0, f(inv=[I, "ROT;A;4;2026-12-20", "rot;B;6;2026-12-19", "TOR;A;82;2026-12-20"]), {"OF-1": ("LISTA", {})})
caso("cuarentena no cuenta", 1, f(inv=[I, "ROT;A;4;2026-12-20", "ROT;cuarentena;6;2026-12-19", "TOR;A;82;2026-12-20"]), {"OF-1": ("FALTA", {"ROT": 6})})
caso("cuarentena vencida tampoco da recontar", 1, f(inv=[I, "ROT;CUARENTENA;90;2026-12-01", "TOR;A;82;2026-12-20"]), {"OF-1": ("FALTA", {"ROT": 10})})
caso("conteo de diez dias sirve", 0, f(inv=[I, "ROT;A;10;2026-12-11", "TOR;A;82;2026-12-11"]), {"OF-1": ("LISTA", {})})
caso("conteo de once dias no", 1, f(inv=[I, "ROT;A;10;2026-12-10", "TOR;A;82;2026-12-11"]), {"OF-1": ("RECONTAR", {"ROT": 10})})
caso("mitad vencida", 1, f(inv=[I, "ROT;A;6;2026-12-10", "ROT;B;5;2026-12-20", "TOR;A;82;2026-12-11"]), {"OF-1": ("RECONTAR", {"ROT": 5})})
caso("la primera aparta", 1, f(ords=("OF-2;M2;25;2026-12-23;1", "OF-1;M1;10;2026-12-22;5")), {"OF-1": ("LISTA", {}), "OF-2": ("FALTA", {"ROT": 5})})
caso("prioridad el mismo dia", 1, f(ords=("OF-1;M1;10;2026-12-22;5", "OF-2;M2;25;2026-12-22;1")), {"OF-2": ("LISTA", {}), "OF-1": ("FALTA", {"ROT": 5})})
caso("desempate por clave", 1, f(ords=("OF-3;M2;20;2026-12-22;1", "OF-2;M2;20;2026-12-22;1")), {"OF-2": ("LISTA", {}), "OF-3": ("FALTA", {"ROT": 10})})
caso("la que no esta lista no aparta", 0, f(ords=("OF-1;M1;50;2026-12-22;1", "OF-2;M2;30;2026-12-22;2")), {"OF-1": ("FALTA", {"ROT": 20, "TOR": 108}), "OF-2": ("LISTA", {})})
caso("espera una llegada a tiempo", 1, f(inv=[I, "ROT;A;4;2026-12-20", "TOR;A;82;2026-12-20"], lleg=("P1;ROT;6;2026-12-22",)), {"OF-1": ("ESPERA", {"ROT": 6})})
caso("llegada un dia tarde", 1, f(inv=[I, "ROT;A;4;2026-12-20", "TOR;A;82;2026-12-20"], lleg=("P1;ROT;6;2026-12-23",)), {"OF-1": ("FALTA", {"ROT": 6})})
caso("vencido mas llegada es espera", 1, f(inv=[I, "ROT;A;4;2026-12-01", "TOR;A;82;2026-12-20"], lleg=("P1;ROT;6;2026-12-22",)), {"OF-1": ("ESPERA", {"ROT": 10})})
caso("sin lista", 1, f(ords=("OF-1;M9;1;2026-12-22;1",)), {"OF-1": ("SIN_LISTA", {})})
caso("un renglon malo de la lista", 1, f(lista=[L, "M1;ROT;1;", "M1;TOR;#N/A;2", "M2;ROT;1;"], ords=("OF-1;M1;1;2026-12-22;1", "OF-2;M2;1;2026-12-22;1")), {"OF-1": ("LISTA_DUDOSA", {}), "OF-2": ("LISTA", {})}, [("lista", 3)])
caso("todos los renglones malos no es sin lista", 1, f(lista=[L, "M1;ROT;0;", "M2;ROT;1;"]), {"OF-1": ("LISTA_DUDOSA", {})})
caso("parte repetida en la lista", 1, f(lista=[L, "M1;ROT;1;", "M1;ROT;2;", "M1;TOR;1;", "M2;ROT;1;"]), {"OF-1": ("LISTA_DUDOSA", {})}, [("lista", 2), ("lista", 3)])
caso("renglon malo con el producto en minusculas", 1, f(lista=[L, "M1;ROT;1;", "m1;TOR;1.250;", "M2;ROT;1;"]), {"OF-1": ("LISTA_DUDOSA", {})})
caso("renglon de lista partido por la coma", 1, f(lista=["Producto,Parte,Por unidad,Merma", "M1,ROT,1,", "M1,TOR,8,2,5"]), {"OF-1": ("LISTA_DUDOSA", {})})
caso("inventario dudoso no suma", 1, f(inv=[I, "ROT;A;1.250;2026-12-20", "TOR;A;82;2026-12-20"]), {"OF-1": ("FALTA", {"ROT": 10})}, [("inventario", 2)])
caso("conteo futuro no suma", 1, f(inv=[I, "ROT;A;50;2026-12-22", "TOR;A;82;2026-12-20"]), {"OF-1": ("FALTA", {"ROT": 10})}, [("inventario", 2)])
caso("orden que no entra se dice", 0, f(ords=("OF-1;M1;10;2026-12-22;1", "OF-2;M1;2.5;2026-12-22;1", "OF-3;M1;1;2026-12-22;1.5", "OF-4;M1;1;2026-12-22;10")), {"OF-1": ("LISTA", {})}, [("ordenes", 3), ("ordenes", 4), ("ordenes", 5)])
caso("inventario en libras detiene", 1, f(inv=["Parte;Ubicacion;Hay (kg);Contado", "ROT;A;50;2026-12-20"]), "detenido")
caso("falta una columna", 1, f(lista=["Producto;Parte;Por unidad", "M1;ROT;1"]), "detenido")
caso("sin llegadas", 0, f(lleg=()), {"OF-1": ("LISTA", {})}, [])
caso("claves numericas", 1, f(lista=[L, "0040;7;1;"], inv=[I, "007;A;5;2026-12-20"], ords=("OF-1;40;10;2026-12-22;1",)), {"OF-1": ("FALTA", {"7": 5})})
h, a = f(); a = dict(a, lista=xl(["Producto", "Parte", "Por unidad", "Merma"], ["M1", "ROT", 1, None], ["M1", "TOR", 8, 2]), inventario=xl(["Parte", "Ubicacion", "Hay", "Contado"], ["ROT", "A", 1250, datetime.datetime(2026, 12, 12)], ["TOR", "A", 81, datetime.datetime(2026, 12, 20)]))
caso("libros de excel", 1, (h, a), {"OF-1": ("FALTA", {"TOR": 1})}, [])


def correr(m):
    mal = 0
    for nombre, grave, (hoy, archivos), espera, rech in C:
        try:
            r = m.evaluar(hoy, archivos)
            if espera == "detenido": bien, dio = bool(r.detenido) and not r.ordenes, (r.detenido, r.ordenes)
            else:
                dio = [(x.orden, x.estado, dict(x.faltan)) for x in r.ordenes]
                bien = r.detenido == "" and dio == [(k, *v) for k, v in espera.items()]
                if rech is not None: bien, dio = bien and sorted({(x.archivo, x.renglon) for x in r.rechazos}) == rech, (dio, r.rechazos)
        except Exception as e: bien, dio = False, repr(e)
        if not bien: mal += 1; print("FALLA", "GRAVE" if grave else "", nombre, "\n   esperado", espera, rech, "\n   dio     ", str(dio)[:300])
    print(f"{len(C) - mal} de {len(C)} casos ({sum(c[1] for c in C)} graves)")


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1]); correr(importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else "reglas"))
