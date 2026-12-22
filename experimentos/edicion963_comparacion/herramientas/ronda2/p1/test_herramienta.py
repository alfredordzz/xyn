"""Pruebas: casos a mano con el número calculado aparte y propiedades por regla."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import herramienta as h
from herramienta import (
    Asignar, AvanzarDia, Deshacer, Despachar, Evento, Modelo, Pesar, Quitar, Reiniciar,
    actualizar, inicio, leer_pesadas, leer_pesadas_lb, leer_tarifas, leer_tarimas, pantalla, resumen,
)

CAPACIDAD = {"C1": 9000, "C2": 3500, "C3": 3500}
POSICIONES = {"C1": 12, "C2": 6, "C3": 4}
DESTINO = {"C1": "Laredo", "C2": "Saltillo", "C3": "Laredo"}


def fecha(dia: int) -> str:
    return (date(2026, 12, 21) + timedelta(days=dia - 1)).isoformat()


def tarimas(*filas: str) -> Evento:
    """Todas secas. Para dar el tipo, `tarimas_con_tipo`."""
    return tarimas_con_tipo(*[f"seca,{f}" if f else f for f in filas])


def tarimas_con_tipo(*filas: str) -> Evento:
    return leer_tarimas(["Tipo,Tarima,Destino,Peso", *filas])


def pesadas_lb(hoy: int, *filas: str) -> Evento:
    return leer_pesadas_lb(hoy, ["Tarima,Peso,Fecha", *filas])


def pesadas(hoy: int, *filas: str) -> Evento:
    return leer_pesadas(hoy, ["Tarima,Peso,Fecha", *filas])


def tarifas(hoy: int, *filas: str) -> Evento:
    """Sin mínimo. Para darlo, `tarifas_con_minimo`."""
    return tarifas_con_minimo(hoy, *[f",{f}" for f in filas])


def tarifas_con_minimo(hoy: int, *filas: str) -> Evento:
    return leer_tarifas(hoy, ["Minimo,Destino,Costo,Cotizada", *filas])


def correr(*eventos: Evento, desde: Modelo | None = None) -> Modelo:
    m = desde or inicio()
    for e in eventos:
        m = actualizar(m, e)
    return m


def bien(*eventos: Evento, desde: Modelo | None = None) -> Modelo:
    m = desde or inicio()
    for e in eventos:
        m = actualizar(m, e)
        assert m.aviso == "", (e, m.aviso)
    return m


def dias(n: int) -> list[Evento]:
    return [AvanzarDia()] * n


def tar(m: Modelo, clave: str) -> h.ResumenTarima:
    (t,) = [t for t in resumen(m).tarimas if t.tarima == clave]
    return t


def cam(m: Modelo, clave: str) -> h.ResumenCamion:
    (c,) = [c for c in resumen(m).camiones if c.camion == clave]
    return c


def rechazos(m: Modelo) -> list[tuple[str, int]]:
    return [(r.tabla, r.renglon) for r in resumen(m).rechazos]


def rechazado(m: Modelo, e: Evento) -> None:
    despues = actualizar(m, e)
    assert despues.aviso
    assert despues.estado == m.estado and despues.historia == m.historia


def listo() -> Modelo:
    """T1 y T2 en C1, pesadas y con tarifa."""
    return bien(
        tarimas("T1,Laredo,500", "T2,Laredo,", "S1,Saltillo,300"),
        Pesar("T1", 512.5), Pesar("T2", 700.3), tarifas(1, "Laredo,1.25,2026-12-21"),
        Asignar("T1", "C1"), Asignar("T2", "C1"),
    )


# --- Celdas ---------------------------------------------------------------


@pytest.mark.parametrize("texto, valor", [
    ("500", "500"), ("500.5", "500.5"), ("500,5", "500.5"), ("1,234.5", "1234.5"),
    ("1.234,5", "1234.5"), ("1234,567", "1234.567"), ("0,750", "0.75"), ("0.750", "0.75"),
    ("12,50", "12.5"), ("1500", "1500"),
])
def test_numeros_claros(texto: str, valor: str) -> None:
    assert h.leer_numero(texto) == Fraction(valor)


@pytest.mark.parametrize("texto", [
    "1,234", "1.234", "1,000", "12.500", "", "-5", "+5", "1e3", "1.2E+03", "nan", "inf", "500 kg",
    "$5", "5%", "1 234", "1.2.3", "1,23,4", "٥٠٠", "½", "1_000", "0x10", "9" * 5000, "=5",
])
def test_numeros_que_no_entran(texto: str) -> None:
    with pytest.raises(h.CeldaMala):
        h.leer_numero(texto)


@pytest.mark.parametrize("texto", [
    "2026-12-20", "2026/12/20", "20/12/2026", "12/20/2026", "20-12-2026", "20.12.2026",
    "20-dic-2026", "20-Dec-2026", "20 de diciembre de 2026", "Dec 20, 2026",
    "2026-12-20 00:00:00", "2026-12-20T08:30", "20/12/2026 08:30", "12/20/2026 8:30 PM",
])
def test_fechas_claras(texto: str) -> None:
    assert h.leer_fecha(texto) == 0


@pytest.mark.parametrize("texto", [
    "01/12/2026", "05-06-2026", "05.06.2026", "20/12/26", "20-dic-26", "46377", "", "ayer",
    "31/02/2026", "2026-02-30", "2026-13-01", "2026-20-12", "20/12", "20/12-2026", "99-foo-2026",
    "2026-12-20 25:00", "20261220",
])
def test_fechas_que_no_entran(texto: str) -> None:
    with pytest.raises(h.CeldaMala):
        h.leer_fecha(texto)


def test_dia_y_mes_iguales_no_son_dudosos() -> None:
    assert h.leer_fecha("12/12/2026") == -8


@given(st.dates(date(2000, 1, 1), date(2100, 12, 31)))
def test_una_fecha_nunca_se_lee_mal(d: date) -> None:
    dia = (d - date(2026, 12, 21)).days + 1
    assert h.leer_fecha(d.isoformat()) == dia
    for texto in (d.strftime("%d/%m/%Y"), d.strftime("%m/%d/%Y")):
        if d.day > 12 or d.day == d.month:
            assert h.leer_fecha(texto) == dia
        else:
            with pytest.raises(h.CeldaMala):
                h.leer_fecha(texto)


@given(st.decimals(0, 99999, places=3), st.sampled_from(["es", "en"]), st.booleans())
def test_un_numero_nunca_se_lee_mal(n: Decimal, idioma: str, miles: bool) -> None:
    texto = f"{n:,}" if miles else str(n)
    if idioma == "es":
        texto = texto.translate(str.maketrans(",.", ".,"))
    try:
        assert h.leer_numero(texto) == Fraction(n)
    except h.CeldaMala as error:
        assert "dos maneras" in str(error) and 1 <= n < 1000


# --- Archivos -------------------------------------------------------------


@pytest.mark.parametrize("renglones", [
    ["Peso,Tarima,Tipo,Destino", '"500,5",T1,seca,Laredo'],
    ["Destino;Peso;Tarima;Tipo", "Laredo;500,5;T1;seca"],
    ["Tarima\tDestino\tPeso\tTipo", "T1\tLaredo\t500.5\tseca"],
    ["\ufeffTarima;Destino;Peso (kg);Tipo", " T1 ;LAREDO;500,5; Seca\r", ""],
    ["TARIMA,destino,Peso_kg,tipo,Notas", "T1,Laredo,500.5,SECA,frágil"],
    ['"Tarima";"Destino";"Peso, kg";"Tipo"', '"T1";"Laredo";"500,5";"seca"'],
    ["Tarima,Destino,Peso,Tipo", "T1,Laredo,500.5,seca,"],
])
def test_formatos_que_entran(renglones: list[str]) -> None:
    m = bien(leer_tarimas(renglones))
    t = tar(m, "T1")
    assert (t.destino, t.peso, t.de) == ("Laredo", [500.5], "declarado")
    assert rechazos(m) == []


@pytest.mark.parametrize("encabezado", [
    "Tarima,Destino,Peso", "Tarima,Destino,Tipo", "Tarima,Destino,Tipo,Peso (lb)",
    "Tarima,Destino,Tipo,Peso (t)", "Tarima,Destino,Tipo,Peso en toneladas",
    "Tarima,Destino,Tipo,Peso lb", "Tarima,Destino,Tipo,Peso,Peso", "Tarima,Destino,Tipo,Peso,Peso (lb)",
    "Tarima,Destino,Tipo,Peso,Unidad", "Tarima|Destino|Tipo|Peso", "", 'Tarima,Destino,Tipo,"Peso',
    "Tarima,Destino,Tipo,Peso (miles de kg)",
])
def test_encabezado_malo_no_entra_nada(encabezado: str) -> None:
    antes = bien(tarimas("V1,Laredo,100"))
    m = actualizar(antes, leer_tarimas([encabezado, "T1,Laredo,seca,500", "T1,Laredo,seca,500,1"]))
    assert m.aviso and rechazos(m) == [("tarimas", 1)]
    assert resumen(m).tarimas == resumen(antes).tarimas and m.historia == antes.historia


@pytest.mark.parametrize("columnas, entra", [
    ("Costo,Minimo", True), ("Costo (pesos/kg),Minimo (pesos)", True), ("Costo por kg,Mínimo", True),
    ("Costo (MXN/kg),MINIMO MXN", True), ("Costo (USD/kg),Minimo", False),
    ("Costo por tonelada,Minimo", False), ("Costo (pesos/lb),Minimo", False),
    ("Costo ($/kg),Minimo", False), ("Costo (%),Minimo", False), ("Costo,Notas", False),
    ("Costo,Minimo (USD)", False), ("Costo,Minimo (miles de pesos)", False),
    ("Costo,Minimo por kg", False),
])
def test_unidad_del_costo_y_del_minimo(columnas: str, entra: bool) -> None:
    m = actualizar(inicio(), leer_tarifas(1, [f"Destino,{columnas},Cotizada", "Laredo,1,5,2026-12-21"]))
    assert (m.aviso == "") is entra
    assert ("SIN_TARIFA" in cam(m, "C1").motivos) is not entra
    assert entra or rechazos(m) == [("tarifas", 1)]


def test_archivo_vacio_y_solo_encabezado() -> None:
    antes = bien(tarimas("V1,Laredo,100"))
    for renglones, malos in (([], [("tarimas", 1)]), (["Tarima,Destino,Peso,Tipo"], [])):
        m = actualizar(antes, leer_tarimas(renglones))
        assert m.aviso and rechazos(m) == malos and tar(m, "V1")


def test_renglones_malos_no_detienen_a_los_buenos() -> None:
    m = bien(tarimas(
        "T1,Laredo,500",      # 2 entra
        "T2,Laredo,1,5",      # 3 coma decimal sin comillas
        "T3,Laredo",          # 4 le falta una celda
        "T4,Laredo,#N/A",     # 5
        "#¡REF!,Laredo,5",    # 6
        "T5,#¿NOMBRE?,5",     # 7
        "T6,Laredo,0.99",     # 8
        "T7,Laredo,2000.01",  # 9
        "T8,Laredo,2000",     # 10 entra
        "",                   # 11 en blanco
        ",Laredo,5",          # 12
        "T9,,5",              # 13
        "T10,Laredo,1",       # 14 entra
        'T11,Laredo,"5',      # 15
        'T12,Laredo,"1,500"', # 16 dudoso
    ))
    assert [n for _, n in rechazos(m)] == [3, 4, 5, 6, 7, 8, 9, 12, 13, 15, 16]
    assert [t.tarima for t in resumen(m).tarimas] == ["T1", "T8", "T10"]


def test_celda_bajo_encabezado_vacio_no_entra() -> None:
    m = actualizar(inicio(), leer_tarimas(["Tipo,Tarima,Destino,Peso,", "seca,T1,Laredo,1,5", "seca,T2,Laredo,7,"]))
    assert rechazos(m) == [("tarimas", 2)] and tar(m, "T2").peso == [7]


def test_repetidas_aunque_una_este_mal() -> None:
    m = bien(tarimas("T1,Laredo,5", "T2,Laredo,6", "t1 ,Laredo,xx"))
    assert [n for _, n in rechazos(m)] == [2, 4]
    m = bien(tarifas(1, "Saltillo,1,2026-12-21", "Laredo,1,2026-12-21", "LAREDO,2,2026-12-20"))
    assert [n for _, n in rechazos(m)] == [3, 4]
    assert "SIN_TARIFA" in cam(m, "C1").motivos


def test_futuro_y_vacios_en_pesadas_y_tarifas() -> None:
    m = bien(tarimas("A,Laredo,1", "B,Laredo,1", "C,Laredo,1", "D,Laredo,1"),
             pesadas(1, "A,5,2026-12-22", "B,,2026-12-21", "C,5,", "D,5,2026-12-21"))
    assert rechazos(m) == [("pesadas", 2), ("pesadas", 3), ("pesadas", 4)]
    m = actualizar(m, tarifas(1, "Laredo,1,2026-12-22"))
    assert m.aviso and rechazos(m) == [("tarifas", 2)]


def test_archivo_leido_en_un_dia_que_se_deshizo() -> None:
    m = bien(tarimas("A,Laredo,1"), AvanzarDia())
    e = pesadas(2, f"A,5,{fecha(2)}")
    m = correr(Deshacer(), e, desde=m)
    assert m.aviso and rechazos(m) == [("pesadas", 2)] and tar(m, "A").de == "declarado"


@given(st.lists(st.text(max_size=30), max_size=6), st.integers(1, 50))
def test_ningun_archivo_rompe_los_lectores(renglones: list[str], hoy: int) -> None:
    for filas in (renglones, ["Tarima,Destino,Peso,Tipo,Fecha,Costo,Minimo,Cotizada", *renglones]):
        m = correr(leer_tarimas(filas), leer_pesadas(hoy, filas), leer_pesadas_lb(hoy, filas),
                   leer_tarifas(hoy, filas))
        assert pantalla(m)


# --- Reglas, a mano -------------------------------------------------------


def test_costo_a_mano() -> None:
    # 512.5 + 700.3 = 1212.8 kg; por 1.25 = 1516.00
    c = cam(listo(), "C1")
    assert (c.peso, c.costo, c.motivos, c.posiciones) == ([1212.8], [1516.0], [], 2)
    # 1.5 kg por 0.33 = 0.495, medio centavo sube a 0.50
    m = bien(tarimas("A,Saltillo,1.5"), tarifas(1, "Saltillo,0.33,2026-12-21"), Asignar("A", "C2"))
    assert cam(m, "C2").costo == [0.5]


def test_tarifa_cero_es_tarifa_y_vacia_no() -> None:
    m = bien(tarifas(1, "Laredo,0,2026-12-21", "Saltillo,,2026-12-21"))
    assert cam(m, "C1").costo == [0] and cam(m, "C1").motivos == ["VACIO"]
    assert cam(m, "C2").costo == [] and set(cam(m, "C2").motivos) == {"VACIO", "SIN_TARIFA"}


def test_vence_la_pesada_en_el_dia_9_y_la_tarifa_en_el_32() -> None:
    m = bien(*dias(7), desde=listo())
    assert resumen(m).dia == 8 and cam(m, "C1").motivos == []
    m = bien(AvanzarDia(), desde=m)
    assert cam(m, "C1").motivos == ["PESADA_VENCIDA"] and tar(m, "T1").de == "vencida"
    assert cam(m, "C1").peso == [1212.8]
    m = bien(*dias(22), desde=m)
    assert resumen(m).dia == 31 and cam(m, "C1").costo == [1516.0]
    m = bien(AvanzarDia(), desde=m)
    assert set(cam(m, "C1").motivos) == {"PESADA_VENCIDA", "TARIFA_VENCIDA"}
    assert cam(m, "C1").costo == []


def test_sobrepeso_justo() -> None:
    m = bien(tarimas("A,Laredo,", "B,Laredo,"), tarifas(1, "Laredo,1,2026-12-21"),
             Pesar("A", 2000), Pesar("B", 1500), Asignar("A", "C3"), Asignar("B", "C3"))
    assert cam(m, "C3").motivos == []
    m = bien(Pesar("B", 1500.01), desde=m)
    assert cam(m, "C3").motivos == ["SOBREPESO"]
    rechazado(m, Despachar("C3"))


def test_lo_declarado_no_deja_salir_y_lo_desconocido_no_suma() -> None:
    m = bien(tarimas("A,Laredo,100", "B,Laredo,"), tarifas(1, "Laredo,1,2026-12-21"),
             Asignar("A", "C3"))
    assert cam(m, "C3").peso == [100] and cam(m, "C3").motivos == ["SIN_PESAR"]
    m = bien(Asignar("B", "C3"), desde=m)
    assert cam(m, "C3").peso == [] == cam(m, "C3").costo and tar(m, "B").de == "falta"
    rechazado(m, Despachar("C3"))


def test_acciones_que_no_se_pueden() -> None:
    m = listo()
    e: Evento
    for e in (Asignar("T1", "C2"), Asignar("T1", "C9"), Asignar("X", "C1"), Asignar("T1", "C1"),
              Quitar("S1"), Quitar("X"), Pesar("X", 5), Pesar("T1", 0.99), Pesar("T1", 2000.1),
              Pesar("T1", float("nan")), Pesar("T1", float("inf")), Pesar("T1", True),
              Despachar("C2"), Despachar("C9")):
        rechazado(m, e)
    con_aviso = actualizar(m, Quitar("X"))
    assert actualizar(con_aviso, AvanzarDia()).aviso == ""
    rechazado(inicio(), Deshacer())


def test_camion_lleno() -> None:
    m = bien(tarimas(*[f"L{i},Laredo,1" for i in range(5)]), *[Asignar(f"L{i}", "C3") for i in range(4)])
    rechazado(m, Asignar("L4", "C3"))
    m = bien(Asignar("L0", "C1"), Asignar("L4", "C3"), desde=m)
    assert (cam(m, "C1").posiciones, cam(m, "C3").posiciones) == (1, 4)


def test_recargar_tarimas() -> None:
    m = bien(Despachar("C1"), Pesar("S1", 310), Asignar("S1", "C2"), desde=listo())
    m = bien(tarimas("T1,Saltillo,9", "S1,Saltillo,", "N1,Laredo,8"), desde=m)
    assert resumen(m).ignoradas == ["T1"]
    assert (tar(m, "T1").destino, tar(m, "T1").peso) == ("Laredo", [512.5])
    assert (tar(m, "S1").camion, tar(m, "S1").peso) == ("C2", [310])
    m = bien(tarimas("S1,Laredo,5"), desde=m)
    assert "  N1 salió de la lista: no entró en el archivo nuevo" in pantalla(m)
    assert (tar(m, "S1").camion, tar(m, "S1").de) == ("", "bascula")
    m = bien(tarimas("N2,Laredo,5"), tarimas("S1,Laredo,5"), desde=m)
    assert tar(m, "S1").de == "declarado"  # salió de la lista: volvió sin pesada


def test_pesadas_ignoradas() -> None:
    m = bien(Despachar("C1"), pesadas(1, "T1,9,2026-12-21", "X,9,2026-12-21", "S1,9,2026-12-21"),
             desde=listo())
    assert resumen(m).ignoradas == ["T1", "X"] and tar(m, "S1").peso == [9]
    assert tar(m, "T1").peso == [512.5]


def test_deshacer_regresa_tambien_el_informe_de_la_carga() -> None:
    m = bien(tarimas("A,Laredo,1", "B,Laredo,x"))
    despues = bien(tarimas("A,Laredo,2"), Deshacer(), desde=m)
    assert despues == m and rechazos(despues) == [("tarimas", 3)]
    m = listo()
    assert bien(Reiniciar(), Deshacer(), desde=m) == m


def test_pantalla_dice_lo_dudoso() -> None:
    m = bien(tarimas("A,Laredo,100", "B,Monterrey,"), Asignar("A", "C1"))
    texto = "\n".join(pantalla(m))
    assert "SIN PESAR" in texto and "no se sabe" in texto and "estimado" in texto
    assert "NO PUEDE SALIR" in texto and "\u2014" not in texto
    lejos = Modelo(h.Estado(dia=h.Dia(10**9)))
    assert pantalla(actualizar(lejos, AvanzarDia()))


# --- Propiedades por regla ------------------------------------------------

kilos = st.decimals(1, 2000, places=2)
costos = st.decimals(0, 100, places=2)


@given(st.lists(st.tuples(st.integers(-20, 10), kilos), min_size=1, max_size=6), st.integers(0, 20))
def test_r1_r2_manda_la_mas_nueva_y_vale_7_dias(cargas: list[tuple[int, Decimal]], extra: int) -> None:
    m = bien(tarimas("A,Laredo,77"), *dias(9 + extra))
    hoy = 10 + extra
    mejor: tuple[int, Decimal] | None = None
    for d, kg in cargas:
        m = bien(pesadas(hoy, f'A,"{kg}",{fecha(d)}'), desde=m)
        if mejor is None or d >= mejor[0]:
            mejor = (d, kg)
    assert mejor is not None
    t = tar(m, "A")
    assert t.peso == [float(mejor[1])]
    assert t.de == ("bascula" if hoy <= mejor[0] + 7 else "vencida")


@given(st.lists(st.one_of(st.none(), kilos), max_size=6), costos)
def test_r3_r6_peso_y_costo(pesos: list[Decimal | None], costo: Decimal) -> None:
    m = bien(tarifas(1, f"Saltillo,{costo},2026-12-21"))
    if pesos:
        m = bien(tarimas(*[f"S{i},Saltillo,{'' if p is None else p}" for i, p in enumerate(pesos)]),
                 *[Asignar(f"S{i}", "C2") for i in range(len(pesos))], desde=m)
    c = cam(m, "C2")
    if None in pesos:
        assert c.peso == [] == c.costo and "SOBREPESO" not in c.motivos
    else:
        total = sum((p for p in pesos if p is not None), Decimal(0))
        assert c.peso == [float(total)]
        assert c.costo == [float((total * costo).quantize(Decimal("0.01"), ROUND_HALF_UP))]
        assert ("SOBREPESO" in c.motivos) is (total > 3500)


@given(st.lists(st.tuples(st.integers(-40, 10), st.one_of(st.none(), costos)), min_size=1, max_size=6),
       st.integers(0, 35))
def test_r5_tarifas(cargas: list[tuple[int, Decimal | None]], extra: int) -> None:
    m = bien(*dias(9), tarifas(10, f"Saltillo,3,{fecha(10)}"))
    mejor: tuple[int, Decimal | None] | None = None
    for d, costo in cargas:
        m = bien(tarifas(10, f"Laredo,{'' if costo is None else costo},{fecha(d)}"), desde=m)
        if mejor is None or d >= mejor[0]:
            mejor = (d, costo)
    assert mejor is not None
    assert not {"SIN_TARIFA", "TARIFA_VENCIDA"} & set(cam(m, "C2").motivos)
    motivos = set(cam(bien(*dias(extra), desde=m), "C1").motivos) - {"VACIO"}
    if mejor[1] is None:
        assert motivos == {"SIN_TARIFA"}
    else:
        assert motivos == (set() if 10 + extra <= mejor[0] + 30 else {"TARIFA_VENCIDA"})


@given(st.floats())
def test_r9_pesar_a_mano(kg: float) -> None:
    m = bien(tarimas("A,Laredo,77"), AvanzarDia())
    d = actualizar(m, Pesar("A", kg))
    if 1 <= kg <= 2000:
        assert d.aviso == "" and (tar(d, "A").peso, tar(d, "A").de) == ([kg], "bascula")
        assert tar(bien(*dias(7), desde=d), "A").de == "bascula"
        assert tar(bien(*dias(8), desde=d), "A").de == "vencida"
    else:
        rechazado(m, Pesar("A", kg))


@given(st.lists(st.tuples(st.integers(0, 13), st.sampled_from(["C1", "C2", "C3"])), max_size=40))
def test_r4_asignar(asignaciones: list[tuple[int, str]]) -> None:
    m = bien(tarimas(*[f"T{i},{'Saltillo' if i > 10 else 'Laredo'},2000" for i in range(14)]))
    lugar: dict[int, str] = {}
    for i, camion in asignaciones:
        libre = list(lugar.values()).count(camion) < POSICIONES[camion]
        puede = DESTINO[camion] == ("Saltillo" if i > 10 else "Laredo") and libre
        m = actualizar(m, Asignar(f"T{i}", camion))
        assert (m.aviso == "") is (puede and lugar.get(i) != camion)
        if puede:
            lugar[i] = camion
        assert {t.tarima: t.camion for t in resumen(m).tarimas if t.camion} == {
            f"T{k}": c for k, c in lugar.items()
        }


@given(st.dictionaries(st.sampled_from(["T1", "T2", "S1", "N1", "N2"]),
                       st.tuples(st.sampled_from(["Laredo", "Saltillo"]), kilos), min_size=1))
def test_r8_r10_r11_recargar(nuevas: dict[str, tuple[str, Decimal]]) -> None:
    m = bien(Asignar("S1", "C2"), Pesar("S1", 310), tarimas("T1,Laredo,1", "S1,Saltillo,1", "Q,Laredo,1"),
             desde=bien(Pesar("T2", 700), Quitar("T2"), Despachar("C1"), desde=listo()))
    salio = tar(m, "T1"), cam(m, "C1")
    m = bien(tarimas(*[f"{k},{d},{kg}" for k, (d, kg) in nuevas.items()]), desde=m)
    assert resumen(m).ignoradas == [k for k in nuevas if k == "T1"]
    assert {t.tarima for t in resumen(m).tarimas} == {"T1", *nuevas}
    for k, (destino, kg) in nuevas.items():
        if k == "S1":
            assert tar(m, k) == h.ResumenTarima(
                k, destino, "C2" if destino == "Saltillo" else "", [310.0], h.Origen.BASCULA, False, h.Tipo.SECA)
        elif k != "T1":
            assert tar(m, k) == h.ResumenTarima(k, destino, "", [float(kg)], h.Origen.DECLARADO, False, h.Tipo.SECA)
    m = bien(pesadas(1, *[f"{k},55,{fecha(1)}" for k in ("T1", "T2", "S1", "N1")]), desde=m)
    assert resumen(m).ignoradas == [k for k in ("T1", "T2", "S1", "N1") if k == "T1" or k not in nuevas]
    assert (tar(m, "T1"), cam(m, "C1")) == salio


# --- Cambio de reglas ----------------------------------------------------


def test_c1_libras_a_mano() -> None:
    # 1000 lb = 453.59237 kg; con T1 de 500 kg, 953.59237 kg; por 2 = 1907.18474
    m = bien(tarimas("T1,Laredo,", "T2,Laredo,"), tarifas(1, "Laredo,2,2026-12-21"),
             pesadas(1, "T1,500,2026-12-21"), pesadas_lb(1, "T2,1000,2026-12-21"),
             Asignar("T1", "C1"), Asignar("T2", "C1"))
    assert (tar(m, "T2").peso, tar(m, "T2").de) == ([453.59237], "bascula")
    assert (cam(m, "C1").peso, cam(m, "C1").costo) == ([953.59237], [1907.18])


def test_c1_limites_en_kg_y_nombre_de_la_tabla() -> None:
    # 1 kg = 2.20462262... lb; 2000 kg = 4409.24524... lb
    m = bien(tarimas(*[f"{k},Laredo," for k in "ABCDEF"]), pesadas_lb(
        1, "A,2.2046,2026-12-21", "B,2.2047,2026-12-21", "C,4409.245,2026-12-21",
        "D,4409.246,2026-12-21", "E,2,2026-12-21", 'F,"1,500",2026-12-21', "X,900,2026-12-21"))
    assert rechazos(m) == [("pesadas_lb", n) for n in (2, 5, 6, 7)]
    assert resumen(m).ignoradas == ["X"]
    assert [t.tarima for t in resumen(m).tarimas if t.peso] == ["B", "C"]


@pytest.mark.parametrize("columna, en_kg, en_lb", [
    ("Peso", True, True), ("Peso (kg)", True, False), ("Peso kilos", True, False),
    ("Peso (lb)", False, True), ("Peso_LBS", False, True), ("Peso en libras", False, True),
    ("Peso (kg/lb)", False, False), ("Peso (oz)", False, False),
])
def test_c1_el_encabezado_de_la_otra_bascula_no_entra(columna: str, en_kg: bool, en_lb: bool) -> None:
    base = bien(tarimas("A,Laredo,"))
    archivo = [f"Tarima,{columna},Fecha", "A,1000,2026-12-21"]
    for lector, entra, tabla in ((leer_pesadas, en_kg, "pesadas"), (leer_pesadas_lb, en_lb, "pesadas_lb")):
        m = actualizar(base, lector(1, archivo))
        assert (m.aviso == "") is entra and (tar(m, "A").peso != []) is entra
        assert rechazos(m) == ([] if entra else [(tabla, 1)])


@given(st.lists(st.tuples(st.booleans(), st.integers(1, 10), st.decimals(3, 1999, places=2)),
                min_size=1, max_size=6))
def test_c1_las_dos_basculas_compiten_igual(cargas: list[tuple[bool, int, Decimal]]) -> None:
    m = bien(tarimas("A,Laredo,"), *dias(9))
    mejor = (-1, Decimal(0))
    for en_libras, d, n in cargas:
        m = bien((pesadas_lb if en_libras else pesadas)(10, f'A,"{n}",{fecha(d)}'), desde=m)
        if d >= mejor[0]:
            mejor = (d, n * Decimal("0.45359237") if en_libras else n)
    assert tar(m, "A").peso == [float(mejor[1])]


@given(st.sampled_from(["seca", "refrigerada"]), st.sampled_from(["seca", "refrigerada"]),
       st.integers(0, 10))
def test_c2_vigencia_segun_el_tipo_de_ahora(antes: str, ahora: str, pasan: int) -> None:
    m = bien(tarimas_con_tipo(f"{antes},A,Laredo,9"), tarifas(1, "Laredo,1,2026-12-21"),
             Pesar("A", 500), Asignar("A", "C1"), *dias(pasan))
    for tipo in (antes, ahora):
        m = bien(tarimas_con_tipo(f"{tipo},A,Laredo,9"), desde=m)
        sirve = pasan <= {"seca": 7, "refrigerada": 2}[tipo]
        t = tar(m, "A")
        assert (t.tipo, t.camion, t.peso, t.de) == (tipo, "C1", [500], "bascula" if sirve else "vencida")
        assert cam(m, "C1").motivos == ([] if sirve else ["PESADA_VENCIDA"])
        assert (actualizar(m, Despachar("C1")).aviso == "") is sirve


def test_c2_tipo_que_no_se_entiende() -> None:
    m = bien(tarimas_con_tipo("Refrigerada,A,Laredo,1", ",B,Laredo,1", "fría,C,Laredo,1",
                              "#N/A,D,Laredo,1", "SECA,E,Laredo,1"))
    assert [n for _, n in rechazos(m)] == [3, 4, 5]
    assert [(t.tarima, t.tipo) for t in resumen(m).tarimas] == [("A", "refrigerada"), ("E", "seca")]


def test_c2_c3_lo_que_salio_no_cambia() -> None:
    m = bien(tarimas_con_tipo("refrigerada,A,Laredo,"), tarifas_con_minimo(1, "900,Laredo,1,2026-12-21"),
             Pesar("A", 500), Asignar("A", "C1"), Despachar("C1"))
    d = bien(tarimas_con_tipo("seca,A,Laredo,7"), tarifas_con_minimo(1, "5000,Laredo,9,2026-12-21"),
             *dias(40), desde=m)
    assert (tar(d, "A"), cam(d, "C1")) == (tar(m, "A"), cam(m, "C1"))
    assert tar(d, "A").tipo == "refrigerada" and cam(d, "C1").costo == [900]


@given(st.one_of(st.none(), st.decimals(0, 50000, places=2)), costos, st.lists(kilos, max_size=4))
def test_c3_cobro_minimo(minimo: Decimal | None, costo: Decimal, pesos: list[Decimal]) -> None:
    m = bien(tarifas_con_minimo(1, f"{'' if minimo is None else minimo},Laredo,{costo},2026-12-21"))
    if pesos:
        m = bien(tarimas(*[f"T{i},Laredo,{p}" for i, p in enumerate(pesos)]),
                 *[Asignar(f"T{i}", "C3") for i in range(len(pesos))], desde=m)
        esperado = max(sum(pesos, Decimal(0)) * costo, minimo or Decimal(0))
    else:
        esperado = Decimal(0)
    assert cam(m, "C3").costo == [float(esperado.quantize(Decimal("0.01"), ROUND_HALF_UP))]
    vencida = bien(*dias(31), desde=m)
    assert cam(vencida, "C3").costo == [] and "TARIFA_VENCIDA" in cam(vencida, "C3").motivos


def test_c3_a_mano() -> None:
    # 100 kg por 2 = 200, menos que 1500; 1000 kg por 2 = 2000, más que 1500
    m = bien(tarimas("A,Laredo,100", "B,Laredo,900", "D,Laredo,"),
             tarifas_con_minimo(1, "1500,Laredo,2,2026-12-21"), Asignar("A", "C1"))
    assert cam(m, "C1").costo == [1500] and cam(m, "C3").costo == [0]
    assert cam(bien(Asignar("B", "C1"), desde=m), "C1").costo == [2000]
    # Sin peso, o sin costo por kg, el mínimo no alcanza para saber el costo.
    assert cam(bien(Asignar("D", "C1"), desde=m), "C1").costo == []
    n = bien(tarifas_con_minimo(1, "1500,Laredo,,2026-12-21"), desde=m)
    assert cam(n, "C1").costo == [] and "SIN_TARIFA" in cam(n, "C1").motivos
    # Una cotización nueva sin mínimo quita el anterior.
    assert cam(bien(tarifas(1, "Laredo,2,2026-12-21"), desde=m), "C1").costo == [200]
    malos = actualizar(m, tarifas_con_minimo(
        1, "50000.01,Laredo,2,2026-12-21", '"1,500",Saltillo,2,2026-12-21'))
    assert malos.aviso and rechazos(malos) == [("tarifas", 2), ("tarifas", 3)]


# --- Recorrido al azar ----------------------------------------------------

CLAVES = [f"L{i}" for i in range(7)] + [f"S{i}" for i in range(3)]
claves = st.sampled_from([*CLAVES, "X"])
camiones = st.sampled_from(["C1", "C2", "C3", "C3", "C9"])
tipos = st.sampled_from(["seca", "refrigerada", "seca", "refrigerada", "otra"])
minimos = st.sampled_from(["", "0", "1500", "50000", "50001"])
destino_de = st.sampled_from([0] * 8 + [1])


@st.composite
def paso(draw: st.DrawFn) -> tuple[str, Any]:
    tipo = draw(st.sampled_from(
        ["asignar"] * 6 + ["pesar"] * 6 + ["despachar"] * 2 + ["pesar_y_despachar"] * 4 + ["tarifas"] * 3 + ["pesadas", "pesadas_lb"] * 2
        + ["dia"] * 2 + ["tarimas", "quitar", "salto", "deshacer", "reiniciar"]
    ))
    celda = st.sampled_from(["", "1", "300", "900.5", "2000", "2001", "1,5", "#N/A"])
    atras = st.integers(-1, 12)
    match tipo:
        case "asignar":
            return tipo, (draw(claves), draw(camiones))
        case "quitar":
            return tipo, draw(claves)
        case "pesar":
            return tipo, (draw(claves), draw(st.sampled_from([0.5, 1, 400, 950.25, 2000, 2000.5])))
        case "despachar" | "pesar_y_despachar":
            return tipo, draw(camiones)
        case "tarimas":
            return tipo, draw(st.lists(st.tuples(claves, destino_de, celda, tipos), max_size=10))
        case "pesadas" | "pesadas_lb":
            return tipo, draw(st.lists(st.tuples(claves, celda, atras), max_size=6))
        case "tarifas":
            return tipo, draw(st.lists(st.tuples(
                st.sampled_from(["Laredo", "Saltillo"]), st.sampled_from(["", "0", "1.25", "101"]),
                st.integers(-1, 40), minimos), max_size=3))
    return tipo, None


def eventos_de(tipo: str, d: Any, m: Modelo) -> list[Evento]:
    hoy = m.estado.dia
    match tipo:
        case "pesar_y_despachar":
            return [*[Pesar(t.clave, 850) for t in m.estado.tarimas if t.camion == d], Despachar(d)]
        case "asignar":
            return [Asignar(*d)]
        case "quitar":
            return [Quitar(d)]
        case "pesar":
            return [Pesar(*d)]
        case "despachar":
            return [Despachar(d)]
        case "tarimas":
            def destino(clave: str, otro: int) -> str:
                return ["Laredo", "Saltillo"][clave.startswith("S") ^ bool(otro)]
            return [tarimas_con_tipo(*[f"{t},{k},{destino(k, o)},{p}" for k, o, p, t in d])]
        case "pesadas":
            return [pesadas(hoy, *[f"{k},{p},{fecha(hoy - a)}" for k, p, a in d])]
        case "pesadas_lb":
            return [pesadas_lb(hoy, *[f"{k},{p},{fecha(hoy - a)}" for k, p, a in d])]
        case "tarifas":
            return [tarifas_con_minimo(hoy, *[f"{x},{k},{c},{fecha(hoy - a)}" for k, c, a, x in d])]
        case "dia":
            return [AvanzarDia()]
        case "salto":
            return dias(6)
        case "deshacer":
            return [Deshacer()]
    return [Reiniciar()]


def revisar_invariantes(m: Modelo) -> None:
    r = resumen(m)
    hoy = r.dia
    assert len({t.tarima for t in r.tarimas}) == len(r.tarimas)
    registro = {t.clave: t.pesada for t in m.estado.tarimas}
    for t in r.tarimas:
        assert (t.peso == []) is (t.de == "falta")
        assert not t.camion or DESTINO[t.camion] == t.destino
        assert not t.despachada or t.de == "bascula"
    for c in r.camiones:
        suyas = [t for t in r.tarimas if t.camion == c.camion]
        assert c.posiciones == len(suyas) <= POSICIONES[c.camion]
        if c.despachado:
            assert suyas and all(t.despachada for t in suyas) and c.motivos == [] and c.costo
            assert c.peso[0] <= CAPACIDAD[c.camion]
            assert c.peso == [pytest.approx(sum(t.peso[0] for t in suyas))]
            rechazado(m, Despachar(c.camion))
            continue
        assert not any(t.despachada for t in suyas)
        esperados = set()
        if not suyas:
            esperados.add("VACIO")
        for t in suyas:
            p = registro[h.ClaveTarima(t.tarima)]
            if p is None:
                esperados.add("SIN_PESAR")
            elif hoy - p.dia > (2 if t.tipo == "refrigerada" else 7):
                esperados.add("PESADA_VENCIDA")
        if all(t.peso for t in suyas) and sum(t.peso[0] for t in suyas) > CAPACIDAD[c.camion]:
            esperados.add("SOBREPESO")
        tarifa = {x.destino: x for x in m.estado.tarifas}.get(h.Destino(DESTINO[c.camion]))
        if tarifa is None or tarifa.costo is None:
            esperados.add("SIN_TARIFA")
        elif hoy - tarifa.cotizada > 30:
            esperados.add("TARIFA_VENCIDA")
        assert set(c.motivos) == esperados and len(c.motivos) == len(esperados)
        assert (c.peso == []) is any(not t.peso for t in suyas)
        assert (c.costo == []) is (not c.peso or bool({"SIN_TARIFA", "TARIFA_VENCIDA"} & esperados))
        if c.costo:
            assert tarifa is not None and tarifa.costo is not None
            minimo = float(tarifa.minimo or 0) if suyas else 0.0
            assert c.costo == [pytest.approx(max(c.peso[0] * float(tarifa.costo), minimo), abs=0.006)]
        assert (actualizar(m, Despachar(c.camion)).aviso == "") is (not c.motivos)
    assert pantalla(m)


BASE = tarimas_con_tipo(*[f"{'refrigerada' if k[1] in '02' else 'seca'},{k},{'Saltillo' if k[0] == 'S' else 'Laredo'},800" for k in CLAVES])
salidas_vistas = 0


@settings(max_examples=150, deadline=None)
@given(st.lists(paso(), min_size=8, max_size=40))
def recorrer(pasos: list[tuple[str, Any]]) -> None:
    global salidas_vistas
    m = bien(BASE, tarifas(1, "Laredo,1.25,2026-12-21", "Saltillo,2,2026-12-21"),
             Asignar("L0", "C1"), Asignar("L1", "C1"), Asignar("L2", "C3"), Asignar("S0", "C2"))
    for tipo, datos in pasos:
        for e in eventos_de(tipo, datos, m):
            antes, foto = m, resumen(m)
            m = actualizar(m, e)
            assert resumen(antes) == foto
            if m.aviso:
                # Una acción rechazada solo deja el aviso y, si es carga, sus rechazos.
                assert m.historia == antes.historia
                assert replace(m.estado, informe=antes.estado.informe) == antes.estado
            elif not isinstance(e, Deshacer):
                assert actualizar(m, Deshacer()) == Modelo(antes.estado, antes.historia)
                if not isinstance(e, Reiniciar):  # R8
                    assert m.estado.salidas[: len(antes.estado.salidas)] == antes.estado.salidas
            salidas_vistas += isinstance(e, Despachar) and not m.aviso
            revisar_invariantes(m)
    while m.historia:
        m = actualizar(m, Deshacer())
    assert resumen(m) == resumen(inicio())


def test_recorrido_al_azar() -> None:
    """Recorre y además comprueba que hubo despachos: sin ellos no se probaría R8."""
    recorrer()
    assert salidas_vistas > 50
