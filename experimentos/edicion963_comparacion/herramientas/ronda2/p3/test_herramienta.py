"""Pruebas: casos a mano con el número calculado aparte y propiedades por regla."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from fractions import Fraction

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import herramienta as h
from herramienta import (
    Asignar, AvanzarDia, Deshacer, Despachar, Evento, Modelo, Pesar, Quitar,
    Reiniciar, actualizar, inicio, leer_pesadas, leer_pesadas_lb, leer_tarifas, leer_tarimas,
    pantalla, resumen,
)

CAPACIDAD = {"C1": 9000, "C2": 3500, "C3": 3500}
LUGARES = {"C1": 12, "C2": 6, "C3": 4}
DESTINO = {"C1": "Laredo", "C2": "Saltillo", "C3": "Laredo"}


def iso(dia: int) -> str:
    return (date(2026, 12, 21) + timedelta(days=dia - 1)).isoformat()


def correr(*eventos: Evento, desde: Modelo | None = None) -> Modelo:
    m = inicio() if desde is None else desde
    for e in eventos:
        m = actualizar(m, e)
    return m


def tarimas(*filas: str) -> Evento:
    return leer_tarimas(["Tipo,Tarima,Destino,Peso", *(f"seca,{f}" for f in filas)])


def frias(*filas: str) -> Evento:
    return leer_tarimas(["Tipo,Tarima,Destino,Peso", *(f"refrigerada,{f}" for f in filas)])


def pesadas(hoy: int, *filas: tuple[str, object, int]) -> Evento:
    return leer_pesadas(hoy, ["Tarima,Peso,Fecha", *(f"{t},{p},{iso(d)}" for t, p, d in filas)])


def tarifas(hoy: int, *filas: tuple[str, object, int]) -> Evento:
    return leer_tarifas(hoy, ["Destino,Costo,Cotizada,Minimo", *(f"{t},{p},{iso(d)}," for t, p, d in filas)])


def con_minimo(hoy: int, costo: object, minimo: object, dia: int = 1) -> Evento:
    return leer_tarifas(hoy, ["Destino,Costo,Cotizada,Minimo", f"Laredo,{costo},{iso(dia)},{minimo}"])


def libras(hoy: int, *filas: tuple[str, object, int]) -> Evento:
    return leer_pesadas_lb(hoy, ["Tarima,Peso,Fecha", *(f"{t},{p},{iso(d)}" for t, p, d in filas)])


def dias(n: int) -> list[Evento]:
    return [AvanzarDia()] * n


def tarima(m: Modelo, clave: str) -> h.ResumenTarima:
    return next(t for t in resumen(m).tarimas if t.tarima == clave)


def camion(m: Modelo, clave: str) -> h.ResumenCamion:
    return next(c for c in resumen(m).camiones if c.camion == clave)


def renglones(m: Modelo) -> list[int]:
    return [r.renglon for r in resumen(m).rechazos]


def rechazada(m: Modelo, e: Evento) -> None:
    d = actualizar(m, e)
    assert d.aviso and d.estado == m.estado and d.historia == m.historia


def listo() -> Modelo:
    """C1 con dos tarimas pesadas y tarifa: puede salir."""
    return correr(
        tarimas("T1,Laredo,500", "T2,Laredo,", "S1,Saltillo,300"),
        pesadas(1, ("T1", 510.5, 1), ("T2", 700, 1)),
        tarifas(1, ("Laredo", 2.35, 1), ("Saltillo", 1, 1)),
        Asignar("T1", "C1"), Asignar("T2", "C1"),
    )


# --- Lectura -----------------------------------------------------------------


@pytest.mark.parametrize("celda,kg", [
    ("500", 500), ("1234.5", 1234.5), ('"1234,5"', 1234.5), ('"1,234.5"', 1234.5),
    ('"1.234,50"', 1234.5), ('"1,5"', 1.5), ("1", 1), ("2000", 2000), (" 500 kg ", 500),
    ("1234.567", 1234.567), ("\u00a0500\u00a0", 500),
])
def test_numeros_que_se_leen(celda: str, kg: float) -> None:
    m = correr(tarimas(f"T1,Laredo,{celda}"))
    assert tarima(m, "T1").peso == [kg] and renglones(m) == []


@pytest.mark.parametrize("celda", [
    '"1,234"', "1.234", '"500,000"', "0", "0.99", "2000.01", "-5", "1e3", "nan", "inf",
    "500 lb", "#N/A", "#¡VALOR!", "########", "abc", "1 200", "50²", "٥٠٠", '"1,23,4"',
    "500.", "(500)", "=500", "5_0", "N/A", "-", "0500", "1" + "." + "1" * 40,
])
def test_numeros_que_no_entran(celda: str) -> None:
    m = correr(tarimas(f"T1,Laredo,{celda}", "T2,Laredo,7"))
    assert renglones(m) == [2] and [t.tarima for t in resumen(m).tarimas] == ["T2"]


@pytest.mark.parametrize("texto,dia", [
    ("2026-12-21", 1), ("21/12/2026", 1), ("12/21/2026", 1), ("12/12/2026", -8),
    ("21-dic-2026", 1), ("21 Dec 2026", 1), ("21 de diciembre de 2026", 1),
    ("2026-12-21 14:30", 1), ("2026-12-21T00:00:00", 1), ("2026/12/20", 0), ("20.12.2026", 0),
])
def test_fechas_que_se_leen(texto: str, dia: int) -> None:
    assert h.leer_fecha(texto) == dia


@pytest.mark.parametrize("texto", [
    "05/12/2026", "12/5/2026", "21/12/26", "46377", "31/02/2026", "2026-02-30", "", "21/12",
    "22/12/2026", "21/12-2026", "hoy", "#N/A", "2026-12-21 25:00",
])
def test_fechas_que_no_entran(texto: str) -> None:
    m = correr(tarimas("T1,Laredo,5"), leer_pesadas(1, ["Tarima,Peso,Fecha", f"T1,100,{texto}"]))
    assert renglones(m) == [2] and tarima(m, "T1").de == "declarado" and m.aviso


@pytest.mark.parametrize("archivo", [
    ["Peso;Tarima;Destino;Tipo", "500,5;T1;laredo;Seca"],
    ["\ufeffDESTINO\tTarima\tTIPO\tPeso (kg)", "LAREDO\tT1\tSECA\t500.5"],
    ['Notas,Peso_kg,"Destino",Tarima,Tipo', '"a, b",500.5,Laredo,T1,seca'],
    ["Tarima,Tipo,Destino,Peso,,", "T1,seca,Laredo,500.5,,", ",,,,,", ""],
    ["Tarima,Tipo,Destino,Peso,Unidad", "T1,seca,Laredo,500.5,KG"],
])
def test_formas_del_archivo(archivo: list[str]) -> None:
    m = correr(leer_tarimas(archivo))
    assert resumen(m).tarimas == [h.ResumenTarima("T1", "Laredo", "", [500.5], "declarado", False, "seca")]
    assert renglones(m) == []


@pytest.mark.parametrize("encabezado", [
    "Tipo,Tarima,Destino", "Tipo,Tarima,Destino,Peso (lb)", "Tipo,Tarima,Destino,Peso [t]",
    "Tipo,Tarima,Destino,Peso g", "Tipo,Tarima,Destino,Peso,Peso (lb)", "Tipo,Tarima,Tarima,Destino,Peso",
    "Tipo|Tarima|Destino|Peso", "", "Tipo,Tarima,Destino,Weight", '"Tipo,Tarima,Destino,Peso',
    "Tipo,Tarima,Destino,PesoLb", "Tarima,Destino,Peso",
])
def test_encabezado_malo_no_entra_nada(encabezado: str) -> None:
    antes = listo()
    m = actualizar(antes, leer_tarimas([encabezado, "seca,T9,Laredo,5"]))
    assert resumen(m).rechazos == [h.Rechazo("tarimas", 1)] and m.aviso
    assert m.estado.tarimas == antes.estado.tarimas and m.historia == antes.historia


def test_archivo_vacio() -> None:
    assert renglones(correr(leer_tarimas([]))) == [1]
    assert correr(leer_tarimas(["Tarima,Destino,Peso,Tipo"])).aviso


@pytest.mark.parametrize("encabezado,entra", [
    ("Costo", True), ("Costo (pesos/kg)", True), ("Costo MXN por kg", True), ("Costo ($/kg)", True),
    ("Costo (USD)", False), ("Costo (pesos/t)", False), ("Costo US$", False), ("Costo por tarima", False),
])
def test_unidad_del_costo(encabezado: str, entra: bool) -> None:
    m = correr(leer_tarifas(1, [f"Minimo,Destino,{encabezado},Cotizada", f",Laredo,2,{iso(1)}"]))
    assert (camion(m, "C1").costo == [0]) is entra


@pytest.mark.parametrize("fila", [
    "T1,Laredo,500,5", "T1,Laredo", 'T1,Laredo,"500', ",Laredo,5", "T1,,5", "#REF!,Laredo,5",
    "1.2E+15,Laredo,5", "T1,#N/A,5", "T1,55,5", "T\u200b1,Laredo,5",
])
def test_renglones_que_no_entran(fila: str) -> None:
    m = correr(tarimas(fila, "T2,Laredo,7"))
    assert renglones(m) == [2] and [t.tarima for t in resumen(m).tarimas] == ["T2"]


def test_decimal_partido_bajo_columna_sin_nombre() -> None:
    assert renglones(correr(leer_tarimas(["Tipo,Tarima,Destino,Peso,", "seca,T1,Laredo,500,5"]))) == [2]


def test_error_de_excel_o_unidad_en_otra_columna() -> None:
    m = correr(leer_tarimas(["Tipo,Tarima,Destino,Peso,Unidad", "seca,T1,Laredo,5,lb", "seca,T2,Laredo,5,#N/D"]))
    assert renglones(m) == [2, 3]


def test_repetidas_no_entra_ninguna() -> None:
    m = correr(tarimas("T1,Laredo,5", "t1,Laredo,6", "T2,Laredo,mal", "T2,Laredo,7", "T3,Laredo,8"))
    assert renglones(m) == [2, 3, 4, 5] and [t.tarima for t in resumen(m).tarimas] == ["T3"]
    m = correr(tarifas(1, ("Laredo", 1, 1), ("LAREDO", 2, 1), ("Saltillo", 3, 1)))
    assert renglones(m) == [2, 3] and camion(m, "C1").costo == [] and camion(m, "C2").costo == [0]


def test_archivo_leido_despues_de_deshacer_un_dia() -> None:
    m = correr(tarimas("T1,Laredo,5"), AvanzarDia())
    carga, precio = pesadas(2, ("T1", 9, 2)), tarifas(2, ("Laredo", 9, 2))
    m = correr(Deshacer(), desde=m)
    for e in (carga, precio):
        d = actualizar(m, e)
        assert renglones(d) == [2] and d.aviso and tarima(d, "T1").de == "declarado"


@given(st.lists(st.text(max_size=30), max_size=8), st.sampled_from([
    "Tarima,Destino,Peso,Tipo", "Tarima,Peso,Fecha", "Destino;Costo;Cotizada;Minimo"]))
def test_lectores_nunca_truenan(filas: list[str], encabezado: str) -> None:
    for archivo in (filas, [encabezado, *filas]):
        m = correr(leer_tarimas(archivo), leer_pesadas(1, archivo), leer_pesadas_lb(1, archivo), leer_tarifas(1, archivo))
        pantalla(m)


@given(st.integers(1, 2000), st.integers(0, 999), st.integers(0, 3), st.sampled_from(".,"), st.booleans())
def test_un_numero_entra_exacto_o_no_entra(entero: int, frac: int, n: int, decimal: str, miles: bool) -> None:
    """Lo escrito en español o inglés nunca se lee como otro número."""
    otro = "," if decimal == "." else "."
    texto = f"{entero:,}".replace(",", otro) if miles else str(entero)
    cifras = f"{frac:03d}"[:n]
    if n:
        texto += decimal + cifras
    verdad = Fraction(entero) + (Fraction(int(cifras), 10**n) if n else 0)
    try:
        leido = Fraction(h.leer_numero(texto))
    except h.NoSeLee:
        # Solo se rechaza lo que de verdad es ambiguo: un separador y tres cifras.
        assert sum(texto.count(c) for c in ".,") == 1 and texto[-4] in ".,"
    else:
        assert leido == verdad


@given(st.dates(date(2020, 1, 1), date(2030, 12, 31)), st.sampled_from(["%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d"]))
def test_una_fecha_entra_exacta_o_no_entra(d: date, formato: str) -> None:
    try:
        assert h.leer_fecha(d.strftime(formato)) == (d - date(2026, 12, 21)).days + 1
    except h.NoSeLee:
        assert formato != "%Y-%m-%d" and d.day <= 12 and d.day != d.month


# --- Reglas ------------------------------------------------------------------


@given(st.lists(st.tuples(st.integers(-10, 10), st.integers(1, 2000)), min_size=1, max_size=6), st.integers(0, 12))
def test_r1_r2_manda_la_mas_nueva_y_vale_7_dias(capturas: list[tuple[int, int]], pasan: int) -> None:
    m = correr(tarimas("T1,Laredo,50"), *dias(9))
    for dia, kg in capturas:
        m = actualizar(m, pesadas(10, ("T1", kg, dia)))
        assert m.aviso == ""
    m = correr(*dias(pasan), desde=m)
    mejor = max(range(len(capturas)), key=lambda i: (capturas[i][0], i))
    fecha, kg = capturas[mejor]
    t = tarima(m, "T1")
    assert t.peso == [kg] and t.de == ("bascula" if 10 + pasan - fecha <= 7 else "vencida")


def test_r1_dia_8_si_dia_9_no() -> None:
    m = correr(*dias(7), desde=listo())
    assert tarima(m, "T1").de == "bascula" and camion(m, "C1").motivos == []
    m = actualizar(m, AvanzarDia())
    assert tarima(m, "T1") == h.ResumenTarima("T1", "Laredo", "C1", [510.5], "vencida", False, "seca")
    assert camion(m, "C1").motivos == ["PESADA_VENCIDA"]
    rechazada(m, Despachar("C1"))


@given(st.lists(st.one_of(st.none(), st.integers(10, 20000)), max_size=4))
def test_r3_suma_o_no_se_sabe(decimas: list[int | None]) -> None:
    filas = [f"T{i},Laredo,{'' if p is None else p / 10}" for i, p in enumerate(decimas)]
    m = correr(tarimas(*filas), *(Asignar(f"T{i}", "C3") for i in range(len(decimas))))
    c = camion(m, "C3")
    conocidos = [p for p in decimas if p is not None]
    if len(conocidos) < len(decimas):
        assert c.peso == [] and "SOBREPESO" not in c.motivos
    else:
        assert c.peso == [sum(conocidos) / 10]
        assert ("SOBREPESO" in c.motivos) == (sum(conocidos) > 35000)
    assert ("SIN_PESAR" in c.motivos) == bool(decimas)


def test_r3_capacidad_exacta_sale_y_un_poco_mas_no() -> None:
    base = correr(tarimas("A,Saltillo,", "B,Saltillo,"), tarifas(1, ("Saltillo", 1, 1)),
                  Asignar("A", "C2"), Asignar("B", "C2"), Pesar("A", 1750.1), Pesar("B", 1749.9))
    salio = camion(actualizar(base, Despachar("C2")), "C2")
    assert salio.despachado and salio.peso == [3500]
    m = actualizar(base, Pesar("B", 1749.9000000000003))
    assert camion(m, "C2").motivos == ["SOBREPESO"]
    rechazada(m, Despachar("C2"))


@given(st.sampled_from(sorted(LUGARES)), st.integers(0, 14))
def test_r4_posiciones_y_destino(clave: str, cuantas: int) -> None:
    filas = [f"T{i},{DESTINO[clave]},2000" for i in range(cuantas)]
    m = correr(tarimas(*filas, "X,Monterrey,1"))
    for i in range(cuantas):
        m = actualizar(m, Asignar(f"T{i}", clave))
        assert (m.aviso == "") == (i < LUGARES[clave])
    assert camion(m, clave).posiciones == min(cuantas, LUGARES[clave])
    for c in LUGARES:
        rechazada(m, Asignar("X", c))


def test_r4_cambiar_quitar_y_rechazos() -> None:
    m = actualizar(listo(), Asignar("T1", "C3"))
    assert (camion(m, "C1").posiciones, camion(m, "C3").posiciones) == (1, 1)
    m = actualizar(m, Quitar("T1"))
    assert tarima(m, "T1").camion == "" and m.aviso == ""
    for e in (Quitar("T1"), Quitar("ZZ"), Asignar("T2", "C1"), Asignar("T1", "C2"), Asignar("T1", "C9"),
              Asignar("ZZ", "C1")):
        rechazada(m, e)


@given(st.lists(st.tuples(st.integers(-40, 40), st.one_of(st.none(), st.integers(0, 100))), min_size=1, max_size=5),
       st.integers(0, 35))
def test_r5_tarifa_mas_nueva_y_30_dias(cotizaciones: list[tuple[int, int | None]], pasan: int) -> None:
    m = correr(*dias(39))
    for dia, costo in cotizaciones:
        m = actualizar(m, tarifas(40, ("Laredo", "" if costo is None else costo, dia)))
    m = correr(*dias(pasan), desde=m)
    fecha, costo = cotizaciones[max(range(len(cotizaciones)), key=lambda i: (cotizaciones[i][0], i))]
    esperado = {"VACIO"}
    if costo is None:
        esperado.add("SIN_TARIFA")
    elif 40 + pasan - fecha > 30:
        esperado.add("TARIFA_VENCIDA")
    for c in ("C1", "C3"):
        assert set(camion(m, c).motivos) == esperado
        assert camion(m, c).costo == ([0] if esperado == {"VACIO"} else [])
    assert "SIN_TARIFA" in camion(m, "C2").motivos


def test_r5_dia_31_si_dia_32_no() -> None:
    m = correr(tarifas(1, ("Laredo", 2, 1)), *dias(30))
    assert camion(m, "C1").motivos == ["VACIO"]
    assert set(camion(actualizar(m, AvanzarDia()), "C1").motivos) == {"VACIO", "TARIFA_VENCIDA"}


def test_r6_a_mano() -> None:
    # 510.5 + 700 = 1210.5 kg; por 2.35 = 2844.675, el medio centavo sube a 2844.68.
    assert camion(listo(), "C1").costo == [2844.68]
    m = actualizar(listo(), tarifas(1, ("Laredo", 0, 1)))
    assert camion(m, "C1").costo == [0] and camion(m, "C1").motivos == []


@given(st.integers(10, 20000), st.integers(0, 10000))
def test_r6_redondeo(decimas: int, centavos: int) -> None:
    m = correr(tarimas(f"T1,Laredo,{decimas / 10}"), tarifas(1, ("Laredo", centavos / 100, 1)), Asignar("T1", "C1"))
    # En milésimas de peso, con enteros: se redondea la última cifra.
    assert camion(m, "C1").costo == [(decimas * centavos + 5) // 10 / 100]


def test_r7_cada_motivo_detiene() -> None:
    bueno = listo()
    casos: list[tuple[Modelo, str]] = [
        (correr(Quitar("T1"), Quitar("T2"), desde=bueno), "VACIO"),
        (correr(tarimas("T1,Laredo,5", "T2,Laredo,5", "T3,Laredo,5"), Asignar("T3", "C1"), desde=bueno), "SIN_PESAR"),
        (actualizar(bueno, tarifas(1, ("Laredo", "", 1))), "SIN_TARIFA"),
        (correr(*dias(30), Pesar("T1", 5), Pesar("T2", 5), AvanzarDia(), desde=bueno), "TARIFA_VENCIDA"),
    ]
    for m, motivo in casos:
        assert camion(m, "C1").motivos == [motivo]
        rechazada(m, Despachar("C1"))
        assert motivo in actualizar(m, Despachar("C1")).aviso
    assert camion(actualizar(bueno, Despachar("C1")), "C1").despachado
    rechazada(bueno, Despachar("C7"))


def test_r8_lo_que_salio_no_cambia() -> None:
    m = actualizar(listo(), Despachar("C1"))
    salio, t1 = camion(m, "C1"), tarima(m, "T1")
    assert salio == h.ResumenCamion("C1", True, 2, [1210.5], [2844.68], [])
    for e in (Pesar("T1", 9), Quitar("T1"), Asignar("T1", "C3"), Despachar("C1")):
        rechazada(m, e)
    m = correr(tarimas("T1,Saltillo,9", "t2,Laredo,9", "T4,Laredo,1"), desde=m)
    assert resumen(m).ignoradas == ["T1", "t2"]
    rechazada(m, Asignar("T4", "C1"))
    m = correr(pesadas(1, ("T1", 9, 1), ("T4", 8, 1), ("ZZ", 7, 1)), desde=m)
    assert resumen(m).ignoradas == ["T1", "ZZ"] and tarima(m, "T4").peso == [8]
    m = correr(tarifas(1, ("Laredo", 99, 1)), *dias(50), desde=m)
    assert camion(m, "C1") == salio and tarima(m, "T1") == t1 and t1.despachada and t1.de == "bascula"


@given(st.one_of(st.floats(), st.integers(-5, 2005)))
def test_r9_pesar_a_mano(kg: float) -> None:
    m = correr(tarimas("T1,Laredo,5"), AvanzarDia())
    if 1 <= kg <= 2000:
        d = actualizar(m, Pesar("T1", kg))
        assert tarima(d, "T1").peso == [kg] and tarima(d, "T1").de == "bascula"
        assert tarima(correr(*dias(7), desde=d), "T1").de == "bascula"
        assert tarima(correr(*dias(8), desde=d), "T1").de == "vencida"
    else:
        rechazada(m, Pesar("T1", kg))
    rechazada(m, Pesar("ZZ", 5))


@pytest.mark.parametrize("kg", [float("nan"), float("inf"), True, "500", None, 0.999, 2000.001])
def test_r9_no_es_un_peso(kg: float) -> None:
    rechazada(listo(), Pesar("T1", kg))


def test_r10_cargar_otra_vez() -> None:
    m = actualizar(listo(), tarimas("T2,Laredo,1", "T3,Laredo,2"))
    assert [t.tarima for t in resumen(m).tarimas] == ["T2", "T3"]
    assert tarima(m, "T2").camion == "C1" and tarima(m, "T2").peso == [700]
    m = actualizar(m, tarimas("T2,Saltillo,1"))
    assert tarima(m, "T2") == h.ResumenTarima("T2", "Saltillo", "", [700], "bascula", False, "seca")
    # Si se va y regresa, su pesada no revive.
    m = correr(tarimas("X,Laredo,1"), tarimas("T2,Laredo,1"), desde=m)
    assert tarima(m, "T2").de == "declarado"


def test_carga_que_no_entra_conserva_todo() -> None:
    antes = correr(Despachar("C9"), desde=listo())
    m = actualizar(antes, tarimas("T1,Laredo,0", "T2,Laredo,x"))
    assert renglones(m) == [2, 3] and m.aviso and m.historia == antes.historia
    assert m.estado.tarimas == antes.estado.tarimas
    assert actualizar(m, AvanzarDia()).aviso == ""


def test_r12_a_mano() -> None:
    rechazada(inicio(), Deshacer())
    m = actualizar(listo(), Reiniciar())
    assert resumen(m) == resumen(inicio())
    assert resumen(actualizar(m, Deshacer())) == resumen(listo())


# --- Cambio de reglas --------------------------------------------------------


def test_c1_a_mano() -> None:
    # 1000 lb son 453.59237 kg; por 2 pesos, 907.18474, que se cobra 907.18.
    m = correr(tarimas("T1,Laredo,"), libras(1, ("T1", 1000, 1)), tarifas(1, ("Laredo", 2, 1)), Asignar("T1", "C1"))
    assert tarima(m, "T1").peso == [453.59237] and tarima(m, "T1").de == "bascula"
    assert camion(m, "C1").costo == [907.18]


@given(st.integers(1, 500000))
def test_c1_libras_en_kg_y_limites_en_kg(centesimas: int) -> None:
    kg = Fraction(centesimas, 100) * Fraction(45359237, 10**8)
    m = correr(tarimas("T1,Laredo,"), libras(1, ("T1", f"{centesimas / 100:.2f}", 1)))
    if 1 <= kg <= 2000:
        assert tarima(m, "T1").peso == [float(kg)] and m.aviso == ""
    else:
        assert resumen(m).rechazos == [h.Rechazo("pesadas_lb", 2)] and tarima(m, "T1").peso == []


@pytest.mark.parametrize("lb,entra", [("2.2", False), ("2.21", True), ("4409.24", True), ("4409.25", False), ("2000", True)])
def test_c1_orillas(lb: str, entra: bool) -> None:
    assert (correr(tarimas("T1,Laredo,"), libras(1, ("T1", lb, 1))).aviso == "") is entra


@given(st.lists(st.tuples(st.booleans(), st.integers(1, 10), st.integers(10, 2000)), min_size=1, max_size=6))
def test_c1_las_dos_basculas_compiten(capturas: list[tuple[bool, int, int]]) -> None:
    m = correr(tarimas("T1,Laredo,"), *dias(9))
    for en_libras, dia, peso in capturas:
        m = actualizar(m, (libras if en_libras else pesadas)(10, ("T1", peso, dia)))
    en_libras, _, peso = capturas[max(range(len(capturas)), key=lambda i: (capturas[i][1], i))]
    assert tarima(m, "T1").peso == [float(peso * Fraction(45359237, 10**8)) if en_libras else peso]


@pytest.mark.parametrize("encabezado,kg,lb", [
    ("Peso", True, True), ("Peso (kg)", True, False), ("Peso (lb)", False, True), ("Peso en libras", False, True),
    ("Peso LBS", False, True), ("Peso (g)", False, False), ("Peso (kg/lb)", False, False),
])
def test_c1_encabezado_de_la_otra_bascula(encabezado: str, kg: bool, lb: bool) -> None:
    archivo = [f"Tarima,{encabezado},Fecha", f"T1,500,{iso(1)}"]
    for evento, entra, tabla in ((leer_pesadas(1, archivo), kg, "pesadas"), (leer_pesadas_lb(1, archivo), lb, "pesadas_lb")):
        m = correr(tarimas("T1,Laredo,"), evento)
        assert resumen(m).rechazos == ([] if entra else [h.Rechazo(tabla, 1)])
        assert (tarima(m, "T1").de == "bascula") is entra


def test_c1_celda_con_unidad_y_columna_unidad() -> None:
    m = correr(tarimas("T1,Laredo,", "T2,Laredo,"), libras(1, ("T1", "500 kg", 1), ("T2", "1000 lb", 1)))
    assert renglones(m) == [2] and tarima(m, "T2").peso == [453.59237]
    filas = [f"T1,500,{iso(1)},kg", f"T2,500,{iso(1)},lb"]
    assert renglones(correr(leer_pesadas_lb(1, ["Tarima,Peso,Fecha,Unidad", *filas]))) == [2]
    assert renglones(correr(leer_pesadas(1, ["Tarima,Peso,Fecha,Unidad", *filas]))) == [3]


def test_c1_fecha_futura_y_leida_antes_de_deshacer() -> None:
    m = correr(tarimas("T1,Laredo,5"), libras(1, ("T1", 100, 2)))
    assert resumen(m).rechazos == [h.Rechazo("pesadas_lb", 2)]
    m = correr(tarimas("T1,Laredo,5"), libras(2, ("T1", 100, 2)))
    assert resumen(m).rechazos == [h.Rechazo("pesadas_lb", 2)] and tarima(m, "T1").de == "declarado"


@given(st.booleans(), st.booleans(), st.integers(0, 10))
def test_c2_vigencia_segun_el_tipo_de_hoy(fria: bool, cambia: bool, pasan: int) -> None:
    m = correr((frias if fria else tarimas)("T1,Laredo,5"), Pesar("T1", 100), Asignar("T1", "C1"), *dias(pasan))
    if cambia:
        fria = not fria
        m = actualizar(m, (frias if fria else tarimas)("T1,Laredo,5"))
    t = tarima(m, "T1")
    assert t.tipo == ("refrigerada" if fria else "seca") and t.camion == "C1" and t.peso == [100]
    assert t.de == ("bascula" if pasan <= (2 if fria else 7) else "vencida")
    assert ("PESADA_VENCIDA" in camion(m, "C1").motivos) == (t.de == "vencida")


def test_c2_dia_3_sale_y_dia_4_no() -> None:
    m = correr(frias("T1,Laredo,5"), Pesar("T1", 100), tarifas(1, ("Laredo", 1, 1)), Asignar("T1", "C1"), *dias(2))
    assert tarima(correr(Despachar("C1"), *dias(9), desde=m), "T1") == h.ResumenTarima(
        "T1", "Laredo", "C1", [100], "bascula", True, "refrigerada")
    rechazada(actualizar(m, AvanzarDia()), Despachar("C1"))


@pytest.mark.parametrize("tipo", ["", "congelada", "refrigerado", "s", "#N/A", "seca refrigerada"])
def test_c2_tipo_que_no_se_lee(tipo: str) -> None:
    m = correr(leer_tarimas(["Tarima,Destino,Peso,Tipo", f"T1,Laredo,5,{tipo}", "T2,Laredo,5,Refrigerada"]))
    assert renglones(m) == [2] and tarima(m, "T2").tipo == "refrigerada"


@given(st.integers(10, 20000), st.integers(0, 10000), st.one_of(st.none(), st.integers(0, 5000000)))
def test_c3_el_mayor_y_vacio_cero(decimas: int, centavos: int, minimo: int | None) -> None:
    m = correr(tarimas(f"T1,Laredo,{decimas / 10}"),
               con_minimo(1, centavos / 100, "" if minimo is None else f"{minimo // 100}.{minimo % 100:02d}"),
               Asignar("T1", "C1"))
    assert m.aviso == "" and renglones(m) == []
    assert camion(m, "C1").costo == [max((decimas * centavos + 5) // 10, minimo or 0) / 100]
    assert camion(m, "C3").costo == [0]


def test_c3_vence_se_reemplaza_y_no_tapa_lo_que_no_se_sabe() -> None:
    m = correr(tarimas("T1,Laredo,10", "T2,Laredo,"), con_minimo(1, 2, 1500), Asignar("T1", "C1"))
    assert camion(m, "C1").costo == [1500]
    assert camion(correr(*dias(30), desde=m), "C1").costo == [1500]
    assert camion(correr(*dias(31), desde=m), "C1").costo == []
    assert camion(actualizar(m, Asignar("T2", "C1")), "C1").costo == []
    assert camion(actualizar(m, con_minimo(1, 2, "")), "C1").costo == [20]
    sin_costo = actualizar(m, con_minimo(1, "", 1500))
    assert camion(sin_costo, "C1").costo == [] and "SIN_TARIFA" in camion(sin_costo, "C1").motivos
    m = correr(Pesar("T1", 10), Despachar("C1"), con_minimo(1, 2, 9000), desde=m)
    assert camion(m, "C1").costo == [1500]


@pytest.mark.parametrize("minimo,entra", [
    ("0", True), ("50000", True), ('"$1,500.00"', True), ("50000.01", False), ("-1", False), ('"1,500"', False),
    ("#N/A", False), ("USD 5", False),
])
def test_c3_celda_del_minimo(minimo: str, entra: bool) -> None:
    assert renglones(correr(con_minimo(1, 2, minimo))) == ([] if entra else [2])


@pytest.mark.parametrize("columna,entra", [
    (",Minimo", True), (",Mínimo (pesos)", True), (",Minimo por viaje", True), (",Minimo USD", False),
    (",Minimo (pesos/kg)", False), (",Notas", False), (",Minimo,Minimo", False),
])
def test_c3_encabezado(columna: str, entra: bool) -> None:
    m = correr(leer_tarifas(1, ["Destino,Costo,Cotizada" + columna, f"Laredo,2,{iso(1)}" + "," * columna.count(",")]))
    assert resumen(m).rechazos == ([] if entra else [h.Rechazo("tarifas", 1)])


LISTA = st.dictionaries(st.sampled_from(["T1", "T2", "T3", "S1"]), st.tuples(
    st.sampled_from(["Laredo", "Saltillo"]), st.integers(1, 2000)), min_size=1)


@given(LISTA, st.booleans())
def test_r10_reemplaza_solo_lo_que_no_ha_salido(lista: dict[str, tuple[str, int]], sale: bool) -> None:
    antes = actualizar(listo(), Despachar("C1")) if sale else listo()
    m = actualizar(antes, tarimas(*(f"{k},{d},{p}" for k, (d, p) in lista.items())))
    fuera = {"T1", "T2"} if sale else set()
    viejas = {t.tarima: t for t in resumen(antes).tarimas}
    assert set(resumen(m).ignoradas) == fuera & set(lista)
    assert {t.tarima for t in resumen(m).tarimas} == fuera | set(lista)
    for t in resumen(m).tarimas:
        v = viejas.get(t.tarima)
        if t.tarima in fuera:
            assert t == v
            continue
        destino, declarado = lista[t.tarima]
        assert t.destino == destino
        assert t.camion == (v.camion if v and v.destino == destino else "")
        assert (t.peso, t.de) == ((v.peso, "bascula") if v and v.de == "bascula" else ([declarado], "declarado"))


@given(st.dictionaries(st.sampled_from(["T1", "T2", "S1", "ZZ", "t1"]), st.integers(1, 2000), min_size=1), st.booleans())
def test_r11_pesadas_ignoradas(filas: dict[str, int], sale: bool) -> None:
    antes = actualizar(listo(), Despachar("C1")) if sale else listo()
    m = actualizar(antes, pesadas(1, *((k, p, 1) for k, p in filas.items())))
    abiertas = {"S1"} if sale else {"T1", "T2", "S1"}
    distintas = set(filas) - ({"T1", "t1"} if {"T1", "t1"} <= set(filas) else set())
    assert set(resumen(m).ignoradas) == distintas - abiertas
    for v in resumen(antes).tarimas:
        cambia = v.tarima in distintas & abiertas
        assert tarima(m, v.tarima).peso == ([filas[v.tarima]] if cambia else v.peso)


# --- Recorridos al azar ------------------------------------------------------

CLAVES = ["T1", "T2", "T3", "T4", "S1", "S2"]
PESOS = st.sampled_from([1, 700, 1166.7, 1750, 2000])
claves = st.sampled_from(CLAVES)
camiones = st.sampled_from(sorted(LUGARES))
DESTINOS = st.sampled_from(["Laredo", "Laredo", "Saltillo"])

# Cada paso recibe el día de hoy, como los lectores.
Paso = Callable[[int], Evento]


def fijo(e: Evento) -> Paso:
    return lambda hoy: e


pasos: st.SearchStrategy[Paso] = st.one_of(
    st.builds(Asignar, claves, camiones).map(fijo),
    st.builds(Asignar, claves, camiones).map(fijo),
    st.builds(Pesar, claves, st.one_of(PESOS, st.just(0))).map(fijo),
    st.builds(Despachar, camiones).map(fijo),
    st.builds(Quitar, claves).map(fijo),
    st.sampled_from([AvanzarDia(), AvanzarDia(), Deshacer(), Reiniciar()]).map(fijo),
    st.tuples(st.sampled_from([tarimas, frias]), st.dictionaries(
        claves, st.tuples(DESTINOS, st.one_of(st.just(""), PESOS)), max_size=6)).map(
        lambda x: fijo(x[0](*(f"{k},{a},{b}" for k, (a, b) in x[1].items())))),
    st.tuples(st.sampled_from([pesadas, libras]), st.dictionaries(
        claves, st.tuples(PESOS, st.integers(-1, 9)), max_size=6)).map(
        lambda x: lambda hoy: x[0](hoy, *((k, p, hoy - e) for k, (p, e) in x[1].items()))),
    st.tuples(st.sampled_from(["", 0, 2.35]), st.sampled_from(["", 0, 4000])).map(
        lambda x: lambda hoy: con_minimo(hoy, x[0], x[1], hoy)),
    st.dictionaries(DESTINOS, st.tuples(st.sampled_from(["", 0, 2.35]), st.integers(-1, 32)), max_size=2).map(
        lambda d: lambda hoy: tarifas(hoy, *((k, p, hoy - e) for k, (p, e) in d.items()))),
)
arranques = st.sampled_from([inicio(), listo()])


@settings(max_examples=400, deadline=None)
@given(arranques, st.lists(pasos, max_size=25))
def test_recorrido_al_azar(m: Modelo, camino: list[Paso]) -> None:
    for paso in camino:
        evento = paso(m.estado.dia)
        antes = resumen(m)
        d = actualizar(m, evento)
        r = resumen(d)
        assert resumen(m) == antes
        assert pantalla(d)
        if r.aviso:
            assert (r.dia, r.tarimas, r.camiones) == (antes.dia, antes.tarimas, antes.camiones)
            assert d.historia == m.historia
        elif not isinstance(evento, Deshacer):
            assert actualizar(d, Deshacer()).estado == m.estado
        assert len({t.tarima for t in r.tarimas}) == len(r.tarimas)
        for c, c0 in zip(r.camiones, antes.camiones):
            suyas = [t for t in r.tarimas if t.camion == c.camion]
            assert c.posiciones == len(suyas) <= LUGARES[c.camion]
            assert all(t.destino == DESTINO[c.camion] and t.despachada == c.despachado for t in suyas)
            assert (c.peso == []) == any(t.peso == [] for t in suyas)
            if c.peso:
                assert c.peso[0] == pytest.approx(sum(t.peso[0] for t in suyas))
            if c.despachado:
                assert suyas and c.costo and c.motivos == [] and c.peso[0] <= CAPACIDAD[c.camion]
            if c0.despachado and not isinstance(evento, Deshacer | Reiniciar):
                assert c == c0 and suyas == [t for t in antes.tarimas if t.camion == c.camion]
            if c.despachado and not c0.despachado and not isinstance(evento, Deshacer):
                assert evento == Despachar(c.camion) and c0.motivos == []
                assert all(t.de == "bascula" for t in antes.tarimas if t.camion == c.camion)
                assert (c.peso, c.costo) == (c0.peso, c0.costo)
        if isinstance(evento, Despachar) and r.aviso:
            c0 = next(c for c in antes.camiones if c.camion == evento.camion)
            assert c0.despachado or c0.motivos
        m = d


@settings(deadline=None)
@given(st.lists(pasos, max_size=25))
def test_deshacer_todo_llega_al_inicio(camino: list[Paso]) -> None:
    m = inicio()
    for paso in camino:
        m = actualizar(m, paso(m.estado.dia))
    while m.historia:
        m = actualizar(m, Deshacer())
    # Los rechazos de una carga fallida siguen a la vista: no fue un cambio.
    r, r0 = resumen(m), resumen(inicio())
    assert (r.dia, r.tarimas, r.camiones) == (r0.dia, r0.tarimas, r0.camiones)
    rechazada(m, Deshacer())


def test_pantalla_dice_lo_que_no_se_sabe() -> None:
    m = correr(tarimas("T1,Laredo,", "T2,Laredo,x", "T3,Monterrey,4"), Asignar("T1", "C1"), Despachar("C1"))
    texto = "\n".join(pantalla(m))
    for parte in ("AVISO", "no se sabe", "SIN_PESAR", "renglón 3", "ningún camión va"):
        assert parte in texto
    assert "\u2014" not in texto
