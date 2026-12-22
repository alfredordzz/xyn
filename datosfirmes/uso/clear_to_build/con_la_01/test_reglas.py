"""Cada prueba trae su número calculado a mano. Todos los datos son inventados."""

from __future__ import annotations

import io
import random
from datetime import date, datetime, timedelta
from fractions import Fraction
from math import ceil
from typing import Any

import openpyxl
import pytest

from reglas import Informe, clave, clave_floja, evaluar

HOY = date(2026, 12, 21)
LISTA = "Producto,Parte,Por unidad,Merma\n"
INV = "Parte,Ubicacion,Hay,Contado\n"
ORD = "Orden,Producto,Cantidad,Fecha,Prioridad\n"
LLE = "Pedido,Parte,Cantidad,Promesa\n"


def corre(lista: Any = "A,p,1,\n", inv: Any = "p,E1,100,2026-12-20\n",
          ordenes: Any = "O1,A,10,2026-12-22,1\n", lle: Any = "", hoy: date = HOY) -> Informe:
    def arma(encabezado: str, x: Any) -> Any:
        return encabezado + x if isinstance(x, str) else x
    return evaluar(hoy, {"lista": arma(LISTA, lista), "inventario": arma(INV, inv),
                         "ordenes": arma(ORD, ordenes), "llegadas": arma(LLE, lle)})


def estados(i: Informe) -> dict[str, str]:
    assert i.detenido == ""
    return {o.orden: o.estado for o in i.ordenes}


def malos(i: Informe) -> list[tuple[str, int]]:
    return [(r.archivo, r.renglon) for r in i.rechazos]


def libro(filas: list[list[Any]], formatos: dict[str, str] | None = None) -> bytes:
    w = openpyxl.Workbook()
    assert w.active is not None
    for f in filas:
        w.active.append(f)
    for celda, formato in (formatos or {}).items():
        w.active[celda].number_format = formato
    b = io.BytesIO()
    w.save(b)
    return b.getvalue()


# R1

@pytest.mark.parametrize("cuantas, por, merma, piezas", [
    (100, 3, "2", 306), (10, 1, "10", 11), (10, 1, "11", 12), (10, 1, "", 10),
    (7, 3, "2.5", 22), (1, 1, "50", 2), (1000, 1, "0.1", 1001), (10000, 1000, "50", 15_000_000),
])
def test_necesidad(cuantas: int, por: int, merma: str, piezas: int) -> None:
    i = corre(f"A,p,{por},{merma}\n", "p,E1,0,2026-12-20\n", f"O1,A,{cuantas},2026-12-22,1\n")
    assert i.ordenes[0].faltan == {"p": piezas}


def test_alcanza_justo() -> None:
    orden = "O1,A,100,2026-12-22,1\n"
    assert estados(corre("A,p,3,2\n", "p,E1,306,2026-12-20\n", orden)) == {"O1": "LISTA"}
    i = corre("A,p,3,2\n", "p,E1,305,2026-12-20\n", orden)
    assert estados(i) == {"O1": "FALTA"} and i.ordenes[0].faltan == {"p": 1}


# R2

def test_el_conteo_vale_diez_dias() -> None:
    inv = "p,E1,10,2026-12-11\n"
    assert estados(corre(inv=inv, hoy=date(2026, 12, 21))) == {"O1": "LISTA"}
    i = corre(inv=inv, hoy=date(2026, 12, 22))
    assert estados(i) == {"O1": "RECONTAR"} and i.ordenes[0].faltan == {"p": 10}


def test_suma_ubicaciones_sin_cuarentena() -> None:
    inv = "p,E1,4,2026-12-20\nP,E2,5,2026-12-20\np,cuarentena ,90,2026-12-20\n"
    assert corre(inv=inv).ordenes[0].faltan == {"p": 1}
    assert estados(corre(inv="p,CUARENTENA,90,2026-12-01\n")) == {"O1": "FALTA"}


# R3

def test_turno_fecha_prioridad_clave() -> None:
    ordenes = ("O4,A,1,2026-12-23,1\nO3,A,1,2026-12-22,2\n"
               "O2,A,1,2026-12-22,1\nO1,A,1,2026-12-22,1\n")
    i = corre(inv="p,E1,2,2026-12-20\n", ordenes=ordenes)
    assert [(o.orden, o.estado) for o in i.ordenes] == [
        ("O1", "LISTA"), ("O2", "LISTA"), ("O3", "FALTA"), ("O4", "FALTA")]


def test_solo_la_lista_aparta() -> None:
    # O1 lleva 8 de p y le falta q: no aparta. O2 toma 8 y a O3 le quedan 2.
    i = corre("A,p,1,\nA,q,1,\nB,p,1,\n", "p,E1,10,2026-12-20\n",
              "O1,A,8,2026-12-22,1\nO2,B,8,2026-12-22,2\nO3,B,5,2026-12-22,3\n")
    assert [(o.estado, o.faltan) for o in i.ordenes] == [
        ("FALTA", {"q": 8}), ("LISTA", {}), ("FALTA", {"p": 3})]


# R4 y R5

def test_vencidos_y_llegadas() -> None:
    inv = "p,E1,4,2026-12-20\np,E2,3,2026-12-01\n"
    assert estados(corre(inv=inv, lle="L1,p,2,2026-12-22\n")) == {"O1": "FALTA"}
    i = corre(inv=inv, lle="L1,p,3,2026-12-22\n")
    assert estados(i) == {"O1": "ESPERA"} and i.ordenes[0].faltan == {"p": 6}
    assert estados(corre(inv=inv, lle="L1,p,3,2026-12-23\n")) == {"O1": "FALTA"}
    assert estados(corre(inv="p,E1,4,2026-12-20\np,E2,6,2026-12-01\n")) == {"O1": "RECONTAR"}
    assert estados(corre(inv=inv, lle="L1,p,1,2026-12-01\nL2,p,2,2026-12-22\n")) == {"O1": "ESPERA"}


def test_vencidos_y_llegadas_no_se_apartan() -> None:
    dos = "O1,A,10,2026-12-22,1\nO2,A,10,2026-12-22,2\n"
    assert estados(corre(inv="p,E1,10,2026-12-01\n", ordenes=dos)) == {"O1": "RECONTAR", "O2": "RECONTAR"}
    assert estados(corre(inv="", ordenes=dos, lle="L,p,10,2026-12-22\n")) == {"O1": "ESPERA", "O2": "ESPERA"}


def test_faltan_como_en_la_lista() -> None:
    i = corre("A,Pc–9,1,\nA,q,1,\n", "PC-9,E1,1,2026-12-20\nq,E1,10,2026-12-20\n")
    assert i.ordenes[0].faltan == {"Pc–9": 9}
    assert i.ordenes[0]["faltan"] == {"Pc–9": 9}
    assert type(i.ordenes[0].faltan["Pc–9"]) is int
    with pytest.raises(KeyError):
        i["otra"]


def test_sin_lista() -> None:
    i = corre(ordenes="O1,Z,1,2026-12-22,1\n")
    assert estados(i) == {"O1": "SIN_LISTA"} and i.ordenes[0].faltan == {}


# La lista dudosa

DOS = "O1,A,1,2026-12-22,1\nO2,B,1,2026-12-22,1\n"


@pytest.mark.parametrize("renglon, espera", [
    ("A,q,x,", "LISTA_DUDOSA LISTA"),
    ("a,,1,", "LISTA_DUDOSA LISTA"),
    ("A,q,0,", "LISTA_DUDOSA LISTA"),
    ("A,q,1,51", "LISTA_DUDOSA LISTA"),
    ("A,q,1,2%", "LISTA_DUDOSA LISTA"),
    ("A,p,2,", "LISTA_DUDOSA LISTA"),       # la parte repetida
    ("A,p,x,", "LISTA_DUDOSA LISTA"),       # repetida, y además mala
    ("A,q,1,2,5", "LISTA_DUDOSA LISTA"),    # le sobra una celda
    ("A,q,1,2,5,", "LISTA_DUDOSA LISTA"),
    ("A,q", "LISTA_DUDOSA LISTA"),          # le faltan
    ("A,mar-24,1,", "LISTA_DUDOSA LISTA"),  # Excel cambió la parte
    ("A,Total,1,", "LISTA_DUDOSA LISTA"),
    (",q,1,", "LISTA_DUDOSA LISTA_DUDOSA"),  # no se sabe de qué producto es
    ("#N/A,q,1,", "LISTA_DUDOSA LISTA_DUDOSA"),
    ("mar-24,q,1,", "LISTA_DUDOSA LISTA_DUDOSA"),
    ('"A,q,1,', "LISTA_DUDOSA LISTA_DUDOSA"),
    ("A\u200b,q,1,", "LISTA_DUDOSA LISTA"),
    ("Total,,3,", "LISTA LISTA"),
    (",Total,3,", "LISTA LISTA"),
    ("C,,3,", "LISTA LISTA"),
    ("Aq,1,", "LISTA_DUDOSA LISTA_DUDOSA"),  # se perdió la coma: puede ser de cualquiera
    ("q,1,", "LISTA_DUDOSA LISTA_DUDOSA"),
])
def test_renglon_de_la_lista_que_no_entra(renglon: str, espera: str) -> None:
    i = corre(f"A,p,1,\nB,p,1,\n{renglon}\n", ordenes=DOS)
    assert " ".join(estados(i).values()) == espera
    assert ("lista", 4) in malos(i)
    assert all(o.faltan == {} for o in i.ordenes)


def test_producto_sin_ningun_renglon_bueno_es_dudoso() -> None:
    assert estados(corre("A,p,x,\n")) == {"O1": "LISTA_DUDOSA"}


def test_primer_dato_con_letras_no_detiene_el_archivo() -> None:
    i = corre("A,p,tres,\nA,p,cuatro,\nB,p,1,\n", ordenes=DOS)
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"}
    assert malos(i) == [("lista", 2), ("lista", 3)]


@pytest.mark.parametrize("renglon", ["texto,texto,docenas,", "clave,clave,kg,", "texto,texto,piezas,", ",,docenas,",
                                     "texto,texto,docenas,%", ",,docenas,%"])
def test_un_renglon_de_unidades_si_detiene(renglon: str) -> None:
    i = corre(f"{renglon}\nA,p,1,\n")
    assert i.ordenes == [] and i.detenido.startswith("lista")


def test_comilla_suelta() -> None:
    i = corre('A,p,1,\nA",q,1,\nB,p,1,\n', ordenes=DOS)
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"}
    assert estados(corre(inv='p,CUARENTEN"A,50,2026-12-20\n')) == {"O1": "FALTA"}


def test_dudosa_no_aparta() -> None:
    i = corre("A,p,1,\nA,q,x,\nB,p,1,\n", "p,E1,1,2026-12-20\n", DOS)
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"}


def test_columnas_en_otro_orden() -> None:
    lista = "Merma,Por unidad,Parte,Producto\n,1,p,A\n,1,p,B\n2,5,1,q,A\n"
    i = evaluar(HOY, {"lista": lista, "inventario": INV + "p,E1,9,2026-12-20\n",
                      "ordenes": ORD + DOS, "llegadas": LLE})
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"}


@pytest.mark.parametrize("renglon, espera", [
    ("1,2,q", {"O1": "LISTA_DUDOSA", "O2": "LISTA_DUDOSA"}),    # se cortó antes del producto
    ("x,2,q", {"O1": "LISTA_DUDOSA", "O2": "LISTA_DUDOSA"}),
    ("x,2,q,", {"O1": "LISTA_DUDOSA", "O2": "LISTA_DUDOSA"}),
    ("x,2,q,A", {"O1": "LISTA_DUDOSA", "O2": "LISTA"}),
])
def test_producto_al_final(renglon: str, espera: dict[str, str]) -> None:
    lista = f"\n\nPor unidad,Merma,Parte,Producto\n1,,p,A\n1,,p,B\n{renglon}\n"
    i = evaluar(HOY, {"lista": lista, "inventario": INV + "p,E1,9,2026-12-20\n", "ordenes": ORD + DOS, "llegadas": LLE})
    assert estados(i) == espera and malos(i) == [("lista", 6)]


def test_producto_con_coma_sin_comillas() -> None:
    lista = '"A,B",p,1,\nC,p,1,\nA,B,q,1,\n'
    ordenes = 'O1,"A,B",1,2026-12-22,1\nO2,C,1,2026-12-22,1\nO3,"A,B,q",1,2026-12-22,1\n'
    assert estados(corre(lista, ordenes=ordenes)) == {"O1": "LISTA_DUDOSA", "O2": "LISTA", "O3": "SIN_LISTA"}


def test_ceros_de_la_izquierda() -> None:
    # Puede ser la misma parte o no: no se suma, y repetida no entra.
    assert estados(corre("A,007,1,\n", "7,E1,100,2026-12-20\n")) == {"O1": "FALTA"}
    i = corre("A,7,1,\n", "7,E1,100,2026-12-20\n007,E1,3,2026-12-20\n")
    assert estados(i) == {"O1": "FALTA"} and malos(i) == [("inventario", 2), ("inventario", 3)]
    i = corre("007,p,1,\n7,q,1,\n", "p,E1,9,2026-12-20\n", "O1,007,1,2026-12-22,1\n")
    assert estados(i) == {"O1": "LISTA_DUDOSA"}
    assert (clave("007"), clave_floja("007"), clave_floja("7.0"), clave_floja("100")) == ("007", "7", "7", "100")


# R6

@pytest.mark.parametrize("renglones, cuales", [
    ("p,E1,50,2026-12-20\nP,e1,50,2026-12-20\n", [2, 3]),
    ("p,E1,50,2026-12-20\np,E1,x,2026-12-20\n", [2, 3]),
    ("p,E1,50,2026-12-20\np,E1,1,250,2026-12-20\n", [2, 3]),
    ("p,E1,50,2026-12-22\n", [2]),
    ("p,E1,50,10/12/2026\n", [2]),
    ("p,E1,\"1,250\",2026-12-20\n", [2]),
    ("p,E1,,2026-12-20\n", [2]),
    ("p,E1,1000001,2026-12-20\n", [2]),
    ("p,TOTAL,50,2026-12-20\n", [2]),
    ("p,Totales,50,2026-12-20\n", [2]),
    ("p,Grand Total,50,2026-12-20\n", [2]),
    ("p,sub-total,50,2026-12-20\n", [2]),
])
def test_inventario_que_no_entra(renglones: str, cuales: list[int]) -> None:
    i = corre(inv=renglones)
    assert estados(i) == {"O1": "FALTA"}
    assert malos(i) == [("inventario", r) for r in cuales]
    assert all(r.motivo for r in i.rechazos)


def test_ordenes_y_llegadas_que_no_entran() -> None:
    i = corre(ordenes="O1,A,1,2026-12-22,1\no1,A,1,2026-12-22,1\nO2,A,1,2026-12-22,1\nO3,A,1,2026-12-22,10\n",
              lle="L,p,5,2026-12-22\nL,P,5,2026-12-22\nL,q,5,2026-12-22\n")
    assert estados(i) == {"O2": "LISTA"}
    assert malos(i) == [("ordenes", 2), ("ordenes", 3), ("ordenes", 5), ("llegadas", 2), ("llegadas", 3)]


def test_llegada_que_no_entra_no_da_espera() -> None:
    assert estados(corre(inv="", lle="L,p,50,2026-12-22\nL,p,50,2026-12-22\n")) == {"O1": "FALTA"}


@pytest.mark.parametrize("archivo", ["lista", "inventario", "ordenes", "llegadas"])
@pytest.mark.parametrize("datos", ["", "Nada,Que ver\n1,2\n", b"PK\x03\x04roto", None])
def test_detenido(archivo: str, datos: Any) -> None:
    archivos: dict[str, Any] = {"lista": LISTA + "A,p,1,\n", "inventario": INV + "p,Total,1,2026-12-20\n",
                                "ordenes": ORD, "llegadas": LLE}
    if datos is None:
        del archivos[archivo]
    else:
        archivos[archivo] = datos
    i = evaluar(HOY, archivos)
    assert i.ordenes == [] and archivo in i.detenido
    assert malos(i) == ([] if archivo == "inventario" else [("inventario", 2)])


def test_punto_y_coma_windows_y_unidad() -> None:
    lista = "Producto;Parte;Por unidad (piezas);Merma (%)\r\nA;caño;1;2,5\r\nB;caño;x;\r\n".encode("cp1252")
    inv = "Parte;Ubicación;Hay (piezas);Contado\ncaño;E1;11;2026-12-20\n".encode("utf-16")
    assert estados(corre(lista, inv, DOS.replace("O1,A,1,", "O1,A,10,"))) == {"O1": "LISTA", "O2": "LISTA_DUDOSA"}


def test_limites() -> None:
    i = corre("A,p,1000,50\nB,q,1001,\n", "p,E1,1000000,2026-12-20\np,E2,0,2026-12-21\n",
              "O1,A,10000,2026-12-22,9\nO2,A,10001,2026-12-22,1\nO3,A,1,2026-12-22,0\nO4,A,0,2026-12-22,1\n",
              "L1,p,1000000,2026-12-22\nL2,p,1000001,2026-12-22\nL3,p,0,2026-12-22\nL4,p,1,2026-12-22\n")
    assert i.ordenes[0].faltan == {"p": 14_000_000} and len(i.ordenes) == 1
    assert malos(i) == [("lista", 3), ("ordenes", 3), ("ordenes", 4), ("ordenes", 5), ("llegadas", 3), ("llegadas", 4)]


def test_entra_con_renglones_antes_del_encabezado() -> None:
    lista = "sep=;\nProducto;Parte;Por unidad;Merma\nA;p;tres;\nB;p;1;\n"
    i = evaluar(HOY, {"lista": lista, "inventario": INV + "p,E1,9,2026-12-20\n", "ordenes": ORD + DOS, "llegadas": LLE})
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"} and malos(i) == [("lista", 3)]


# Excel

H = ["Producto", "Parte", "Por unidad", "Merma"]


def test_xlsx() -> None:
    lista = libro([H, ["A", 10234, 3, 2], ["B", 10234, "x", 2], [None, None, None, None], ["B", "z", 1, None]])
    inv = libro([["Parte", "Ubicacion", "Hay", "Contado"], [10234.0, "E1", 306, datetime(2026, 12, 11)]])
    i = corre(lista, inv, "O1,A,100,2026-12-22,1\nO2,B,1,2026-12-22,1\n")
    assert estados(i) == {"O1": "LISTA", "O2": "LISTA_DUDOSA"} and malos(i) == [("lista", 3)]


def test_xlsx_porcentaje() -> None:
    # Se ve 10% y guarda 0.1: hacen falta 110, no 101.
    lista = libro([H, ["A", "p", 1, 0.1], ["B", "p", 1, 0]], {"D2": "0%", "D3": "0%"})
    i = corre(lista, "p,E1,105,2026-12-20\n", "O1,A,100,2026-12-22,1\nO2,B,1,2026-12-22,1\n")
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"} and malos(i) == [("lista", 2)]


def test_xlsx_clave_que_excel_cambio() -> None:
    lista = libro([H, ["A", datetime(2024, 3, 1), 1, None], ["B", "p", 1, None]])
    inv = libro([["Parte", "Ubicacion", "Hay", "Contado"], [datetime(2024, 3, 1), "E1", 306, datetime(2026, 12, 11)],
                 ["p", "E1", 5, datetime(2026, 12, 11)]])
    i = corre(lista, inv, DOS)
    assert estados(i) == {"O1": "LISTA_DUDOSA", "O2": "LISTA"}
    assert malos(i) == [("lista", 2), ("inventario", 2)]


# Al azar: contra otra cuenta escrita aparte, y ensuciando un archivo bueno

def _azar(r: random.Random) -> dict[str, list[list[str]]]:
    dia = lambda a, b: str(HOY + timedelta(days=r.randint(a, b)))  # noqa: E731
    return {
        "lista": [[p, q, str(r.randint(1, 4)), r.choice(["", "0", "2", "10", "12.5"])]
                  for p in "ABC" for q in r.sample("wxyz", r.randint(1, 3))],
        "inventario": [[q, u, str(r.randint(0, 60)), dia(-13, 0)]
                       for q in "wxyz" for u in ("E1", "E2", "CUARENTENA") if r.random() < .8],
        "ordenes": [[f"O{n}", r.choice("ABCD"), str(r.randint(1, 15)), dia(0, 2), str(r.randint(1, 3))]
                    for n in range(1, 7)],
        "llegadas": [[f"L{n}", r.choice("wxyz"), str(r.randint(1, 40)), dia(-1, 3)] for n in range(4)],
    }


def _escribe(d: dict[str, list[list[str]]]) -> dict[str, str]:
    e = {"lista": LISTA, "inventario": INV, "ordenes": ORD, "llegadas": LLE}
    return {n: e[n] + "".join(",".join(f) + "\n" for f in filas) for n, filas in d.items()}


def _a_mano(d: dict[str, list[list[str]]]) -> list[tuple[str, str, dict[str, int]]]:
    fresco: dict[str, int] = dict.fromkeys("wxyz", 0)
    viejo = dict(fresco)
    for q, u, n, dia in d["inventario"]:
        if u != "CUARENTENA":
            (fresco if (HOY - date.fromisoformat(dia)).days <= 10 else viejo)[q] += int(n)
    sale = []
    for o, p, n, dia, _ in sorted(d["ordenes"], key=lambda f: (f[3], int(f[4]), f[0])):
        pide = {q: ceil(int(n) * int(k) * (1 + Fraction(m or "0") / 100)) for a, q, k, m in d["lista"] if a == p}
        falta = {q: x - fresco[q] for q, x in pide.items() if x > fresco[q]}
        llega = {q: sum(int(c) for _, b, c, f in d["llegadas"] if b == q and f <= dia) for q in "wxyz"}
        if not pide:
            sale.append((o, "SIN_LISTA", {}))
            continue
        if not falta:
            estado = "LISTA"
            for q, x in pide.items():
                fresco[q] -= x
        elif all(x <= viejo[q] for q, x in falta.items()):
            estado = "RECONTAR"
        elif all(x <= viejo[q] + llega[q] for q, x in falta.items()):
            estado = "ESPERA"
        else:
            estado = "FALTA"
        sale.append((o, estado, falta))
    return sale


def test_al_azar_igual_que_a_mano() -> None:
    vistos: dict[str, int] = {}
    for semilla in range(150):
        d = _azar(random.Random(semilla))
        i = evaluar(HOY, _escribe(d))
        assert i.detenido == "" and i.rechazos == []
        assert [(o.orden, o.estado, o.faltan) for o in i.ordenes] == _a_mano(d), semilla
        for o in i.ordenes:
            vistos[o.estado] = vistos.get(o.estado, 0) + 1
    assert all(vistos.get(e, 0) > 20 for e in ("LISTA", "RECONTAR", "ESPERA", "FALTA", "SIN_LISTA"))


def test_ensuciar_no_hace_lista_una_orden_que_no_lo_es() -> None:
    """Con una sola orden: ensuciar una celda nunca la vuelve LISTA."""
    probadas = 0
    for semilla in range(400):
        r = random.Random(semilla)
        d = _azar(r)
        d["ordenes"] = d["ordenes"][:1]
        antes = estados(evaluar(HOY, _escribe(d)))
        nombre = r.choice(["lista", "inventario", "llegadas"])
        fila = r.choice(d[nombre])
        fila[r.randrange(4)] = r.choice(["", "#N/A", "-", "1,250", "=B2", "mar-24", '"x', "TOTAL", "2%", "x\u200b"])
        i = evaluar(HOY, _escribe(d))
        if i.detenido == "" and antes["O1"] != "LISTA":
            probadas += 1
            assert estados(i)["O1"] != "LISTA", semilla
    assert probadas > 100
