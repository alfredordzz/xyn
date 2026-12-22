"""Pruebas de la herramienta: casos a mano y una propiedad por regla.

Las propiedades de recorrido comparan contra `Libreta`, una segunda versión de las
reglas escrita aparte, con diccionarios y sin usar las funciones del módulo.
"""

from copy import deepcopy
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

import herramienta as h
from herramienta import (
    Asignar,
    AvanzarDia,
    Despachar,
    Deshacer,
    Pesar,
    Quitar,
    Reiniciar,
    actualizar,
    inicio,
    leer_pesadas,
    leer_tarifas,
    leer_tarimas,
    pantalla,
    resumen,
)

CAMIONES = {
    "C1": ("Laredo", 9000, 12),
    "C2": ("Saltillo", 3500, 6),
    "C3": ("Laredo", 3500, 4),
}


def fecha(dia):
    return (date(2026, 12, 20) + timedelta(days=dia)).isoformat()


def tarimas(*filas):
    return leer_tarimas(["Tarima,Destino,Peso", *(f"{t},{d},{p}" for t, d, p in filas)])


def pesadas(hoy, *filas):
    return leer_pesadas(
        hoy, ["Tarima,Peso,Fecha", *(f"{t},{p},{fecha(f)}" for t, p, f in filas)]
    )


def tarifas(hoy, *filas):
    return leer_tarifas(
        hoy, ["Destino,Costo,Cotizada", *(f"{d},{c},{fecha(f)}" for d, c, f in filas)]
    )


def correr(*eventos, desde=None):
    """Aplica eventos que deben hacerse todos."""
    modelo = desde or inicio()
    for evento in eventos:
        modelo = actualizar(modelo, evento)
        assert modelo.aviso == "", (evento, modelo.aviso)
    return modelo


def rechazada(modelo, evento):
    """Comprueba que la acción no cambia nada, que avisa, y que no cuenta."""
    despues = actualizar(modelo, evento)
    assert despues.aviso
    assert replace(despues, aviso=modelo.aviso) == modelo
    return despues


def tarima(modelo, clave):
    return next(t for t in resumen(modelo).tarimas if t.tarima == clave)


def camion(modelo, clave):
    return next(c for c in resumen(modelo).camiones if c.camion == clave)


def dias(n):
    return [AvanzarDia()] * n


def listo():
    """C2 con dos tarimas pesadas y tarifa: puede salir."""
    return correr(
        tarimas(("A", "Saltillo", "500"), ("B", "Saltillo", ""), ("L", "Laredo", "9")),
        Pesar("A", 850.5),
        Pesar("B", 1200.25),
        tarifas(1, ("Saltillo", "2.35", 1)),
        Asignar("A", "C2"),
        Asignar("B", "C2"),
    )


# ------------------------------------------------------------ casos a mano


def test_inicio():
    r = resumen(inicio())
    assert (r.dia, r.tarimas, r.rechazos, r.ignoradas, r.aviso) == (1, [], [], [], "")
    assert [(c.camion, c.despachado, c.posiciones) for c in r.camiones] == [
        ("C1", False, 0),
        ("C2", False, 0),
        ("C3", False, 0),
    ]
    for c in r.camiones:
        assert c.peso == [0] and c.costo == []
        assert set(c.motivos) == {"VACIO", "SIN_TARIFA"}


def test_despacho_calculado_a_mano():
    # 850.5 + 1200.25 = 2050.75 kg; por 2.35 = 4819.2625 pesos, o sea 4819.26
    m = listo()
    c = camion(m, "C2")
    assert (c.peso, c.costo, c.motivos) == ([2050.75], [4819.26], [])
    c = camion(correr(Despachar("C2"), desde=m), "C2")
    assert (c.despachado, c.posiciones, c.peso, c.costo) == (
        True,
        2,
        [2050.75],
        [4819.26],
    )


def test_medio_centavo_sube():
    # 1.5 kg por 0.67 = 1.005 pesos
    m = correr(
        tarimas(("A", "Laredo", "1.5")),
        tarifas(1, ("Laredo", "0.67", 1)),
        Asignar("A", "C1"),
    )
    assert camion(m, "C1").costo == [1.01]


def test_capacidad_exacta_no_es_sobrepeso():
    m = correr(
        tarimas(("A", "Laredo", ""), ("B", "Laredo", "")),
        tarifas(1, ("Laredo", "1", 1)),
        Pesar("A", 2000),
        Pesar("B", 1500),
        Asignar("A", "C3"),
        Asignar("B", "C3"),
    )
    assert camion(m, "C3").motivos == []
    m = correr(Pesar("B", 1500.001), desde=m)
    assert camion(m, "C3").motivos == ["SOBREPESO"]
    rechazada(m, Despachar("C3"))


def test_vigencia_de_la_pesada():
    m = correr(*dias(7), desde=listo())
    assert resumen(m).dia == 8 and tarima(m, "A").de == "bascula"
    m = correr(AvanzarDia(), desde=m)
    assert tarima(m, "A").de == "vencida" and tarima(m, "A").peso == [850.5]
    assert camion(m, "C2").motivos == ["PESADA_VENCIDA"]
    rechazada(m, Despachar("C2"))


def test_vigencia_de_la_tarifa():
    m = correr(*dias(30), desde=listo())
    assert resumen(m).dia == 31
    m = correr(Pesar("A", 10), Pesar("B", 10), desde=m)
    assert camion(m, "C2").motivos == [] and camion(m, "C2").costo == [47.0]
    m = correr(AvanzarDia(), desde=m)
    assert camion(m, "C2").motivos == ["TARIFA_VENCIDA"]
    assert camion(m, "C2").costo == []


def test_origen_del_peso():
    m = correr(tarimas(("A", "Laredo", "500"), ("B", "Laredo", "")))
    assert (tarima(m, "A").de, tarima(m, "A").peso) == ("declarado", [500])
    assert (tarima(m, "B").de, tarima(m, "B").peso) == ("falta", [])
    m = correr(Asignar("A", "C1"), desde=m)
    assert camion(m, "C1").peso == [500]
    assert set(camion(m, "C1").motivos) == {"SIN_PESAR", "SIN_TARIFA"}
    m = correr(Asignar("B", "C1"), desde=m)
    assert camion(m, "C1").peso == [] and "SIN_PESAR" in camion(m, "C1").motivos


def test_costo_cero_no_es_falta_de_tarifa():
    m = correr(tarifas(1, ("Saltillo", "0", 1)), desde=listo())
    assert camion(m, "C2").costo == [0] and camion(m, "C2").motivos == []


def test_cotizacion_sin_costo():
    m = correr(tarifas(1, ("Saltillo", "", 1)), desde=listo())
    assert camion(m, "C2").motivos == ["SIN_TARIFA"]
    # Una más vieja con costo no la revive.
    m = correr(tarifas(1, ("Saltillo", "3", 0)), desde=m)
    assert camion(m, "C2").motivos == ["SIN_TARIFA"]


def test_asignar_y_quitar():
    m = correr(
        tarimas(*((f"T{i}", "Laredo", "2000") for i in range(5)), ("S", "Saltillo", ""))
    )
    rechazada(m, Asignar("S", "C1"))
    rechazada(m, Asignar("S", "C9"))
    rechazada(m, Asignar("X", "C1"))
    rechazada(m, Quitar("S"))
    rechazada(m, Quitar("X"))
    m = correr(*(Asignar(f"T{i}", "C3") for i in range(4)), desde=m)
    assert "SOBREPESO" in camion(m, "C3").motivos
    rechazada(m, Asignar("T4", "C3"))
    # Volver a asignarla al mismo camión lleno no pide otra posición.
    assert tarima(correr(Asignar("T0", "C3"), desde=m), "T0").camion == "C3"
    m = correr(Asignar("T0", "C1"), Asignar("T4", "C3"), Quitar("T1"), desde=m)
    assert [tarima(m, f"T{i}").camion for i in range(5)] == ["C1", "", "C3", "C3", "C3"]


@pytest.mark.parametrize(
    "kg", [0, 0.99, 2000.01, -5, float("nan"), float("inf"), 10**400, True, "850", None]
)
def test_pesar_fuera_de_limites(kg):
    rechazada(listo(), Pesar("A", kg))


def test_ya_salio():
    m = correr(Despachar("C2"), desde=listo())
    for evento in (
        Pesar("A", 10),
        Quitar("A"),
        Asignar("A", "C2"),
        Asignar("A", "C1"),
        Despachar("C2"),
        Despachar("C9"),
    ):
        rechazada(m, evento)
    antes = camion(m, "C2"), tarima(m, "A"), tarima(m, "B")
    m = correr(
        pesadas(1, ("A", 1, 1), ("L", 2, 1)),
        tarifas(1, ("Saltillo", "99", 1)),
        *dias(60),
        tarimas(("B", "Laredo", "7"), ("N", "Saltillo", "8")),
        desde=m,
    )
    assert (camion(m, "C2"), tarima(m, "A"), tarima(m, "B")) == antes
    assert resumen(m).ignoradas == ["B"]
    assert sorted(t.tarima for t in resumen(m).tarimas) == ["A", "B", "N"]


def test_cargar_tarimas_otra_vez():
    m = correr(
        tarimas(*((c, "Laredo", "5") for c in "ABCD")),
        *(Asignar(c, "C1") for c in "ABCD"),
        Pesar("A", 100),
        Pesar("B", 200),
        Pesar("D", 300),
        tarimas(("A", "Laredo", ""), ("B", "Saltillo", "6"), ("C", "Laredo", "7")),
    )
    assert (tarima(m, "A").camion, tarima(m, "A").peso) == ("C1", [100])
    assert (tarima(m, "B").camion, tarima(m, "B").peso) == ("", [200])
    assert (tarima(m, "C").camion, tarima(m, "C").peso) == ("C1", [7])
    assert [t.tarima for t in resumen(m).tarimas] == ["A", "B", "C"]
    # D regresa: es una tarima nueva, sin la pesada de la otra.
    m = correr(tarimas(("D", "Laredo", "5")), desde=m)
    assert tarima(m, "D").de == "declarado" and tarima(m, "D").camion == ""


def test_pesadas_ignoradas():
    m = correr(Despachar("C2"), desde=listo())
    m = correr(pesadas(1, ("A", 5, 1), ("X", 5, 1), ("L", 5, 1)), desde=m)
    assert resumen(m).ignoradas == ["A", "X"] and tarima(m, "L").peso == [5]


def test_carga_sin_nada_que_entre():
    m = listo()
    for evento, renglones in (
        (tarimas(("A", "Saltillo", "x")), [2]),
        (pesadas(1, ("A", 5, 2)), [2]),
        (leer_tarifas(1, ["Destino,Costo"]), [1]),
        (leer_tarimas([]), [1]),
        (leer_tarimas(["Tarima,Destino,Peso"]), []),
    ):
        d = actualizar(m, evento)
        r = resumen(d)
        assert r.aviso and [x.renglon for x in r.rechazos] == renglones
        assert replace(r, aviso="", rechazos=[]) == resumen(m)
        assert d.historia == m.historia


def test_deshacer_y_reiniciar():
    m = listo()
    fuera = correr(Despachar("C2"), AvanzarDia(), desde=m)
    assert resumen(correr(Deshacer(), Deshacer(), desde=fuera)) == resumen(m)
    limpio = correr(Reiniciar(), desde=fuera)
    assert resumen(limpio) == resumen(inicio())
    assert resumen(correr(Deshacer(), desde=limpio)) == resumen(fuera)
    rechazada(inicio(), Deshacer())
    # Un rechazo en medio no gasta un paso.
    assert resumen(correr(Deshacer(), desde=rechazada(fuera, Quitar("X")))) == resumen(
        correr(Despachar("C2"), desde=m)
    )


def test_el_aviso_se_borra():
    m = rechazada(listo(), Quitar("X"))
    assert actualizar(m, AvanzarDia()).aviso == ""


def test_fecha_leida_con_otro_hoy_se_revisa_al_cargar():
    m = actualizar(listo(), pesadas(9, ("A", 5, 9), ("L", 5, 1)))
    assert tarima(m, "A").peso == [850.5] and tarima(m, "L").peso == [5]
    assert [(x.tabla, x.renglon) for x in resumen(m).rechazos] == [("pesadas", 2)]


def test_pantalla_dice_lo_dudoso():
    m = correr(*dias(8), desde=listo())
    texto = "\n".join(pantalla(actualizar(m, Despachar("C2"))))
    assert "VENCIDA" in texto and "AVISO" in texto and "NO PUEDE SALIR" in texto
    assert "\u2014" not in texto
    assert "PUEDE SALIR" in "\n".join(pantalla(listo())).replace("NO PUEDE", "")


# ------------------------------------------------------------ lectores a mano


def numeros_rechazados(evento):
    return [r.renglon for r in evento.rechazos]


@pytest.mark.parametrize(
    ("texto", "kg"),
    [
        ("850", "850"),
        ("850.5", "850.5"),
        ("850,5", "850.5"),
        ("850,25", "850.25"),
        ("1,234.5", "1234.5"),
        ("1.234,5", "1234.5"),
        ("1234.567", "1234.567"),
        ("1234,567", "1234.567"),
        ("1", "1"),
        ("2000", "2000"),
        ("2000.00", "2000"),
        ("  12 ", "12"),
        ("\xa012", "12"),
    ],
)
def test_numeros_que_si(texto, kg):
    e = leer_tarimas(["Tarima;Destino;Peso", f"A;Laredo;{texto}"])
    assert e.filas[0].declarado.kg.valor == Decimal(kg)


@pytest.mark.parametrize(
    "texto",
    """1,234 1.234 1.500 12,345 850.000 1,234,567 0 0.5 0.999 2000.01 2001 -5 +5 1e3
    1.00E+03 850kg 850_lb NaN inf N/A ? - 1.2.3 1,2,3 12,34.5 1,234,5 .5 5. #N/A #N/D
    #¡VALOR! #VALUE! #REF! #¡DIV/0! ##### ٨٥٠ $850 1'234""".split()
    + ["1 234", "9" * 5000, "8 5"],
)
def test_numeros_que_no(texto):
    e = leer_tarimas(["Tarima;Destino;Peso", f"A;Laredo;{texto}", "B;Laredo;5"])
    assert numeros_rechazados(e) == [2] and [f.clave for f in e.filas] == ["B"]


@pytest.mark.parametrize(
    ("texto", "dia"),
    [
        ("2026-12-21", 1),
        ("2026/12/21", 1),
        ("21/12/2026", 1),
        ("12/21/2026", 1),
        ("21.12.2026", 1),
        ("21-12-2026", 1),
        ("12/12/2026", -8),
        ("2027-01-03", 14),
        ("21-dic-2026", 1),
        ("21 de diciembre de 2026", 1),
        ("3-Jan-2027", 14),
        ("2026-12-21 08:15", 1),
        ("2026-12-21T08:15:00", 1),
    ],
)
def test_fechas_que_si(texto, dia):
    e = leer_pesadas(20, ["Tarima,Peso,Fecha", f"A,5,{texto}"])
    assert e.filas[0].pesada.fecha == dia


@pytest.mark.parametrize(
    "texto",
    """03/01/2027 01/03/2027 1-3-2027 21/12/26 26-12-21 31/11/2026 2026-13-01 2026-02-30
    21/12-2026 46377 1 hoy 2026-12 0000-01-01 2027-01-10 00/01/1900 21-xyz-2026
    #N/A 2026-12-21T25:00""".split()
    + ["", "lunes"],
)
def test_fechas_que_no(texto):
    e = leer_pesadas(20, ["Tarima,Peso,Fecha", f"A,5,{texto}"])
    assert numeros_rechazados(e) == [2] and not e.filas


@pytest.mark.parametrize(
    "encabezado",
    [
        "Peso,Tarima,Destino",
        "\ufeffPeso,Tarima,Destino",
        '\ufeff"Peso","Tarima","Destino"',
        " PESO ,tarima, Destino",
        "Peso (kg),Tarima,Destino",
        "Peso_kg,Tarima,Destino",
        "Peso en kilos,Tarima,Destino",
        "Peso [KG.],Tarima,Destino",
    ],
)
def test_encabezados_que_si(encabezado):
    for sep in ",;\t":
        e = leer_tarimas([encabezado.replace(",", sep), sep.join(("5", "A", "laredo"))])
        assert not e.rechazos and e.filas[0].destino == "Laredo"


@pytest.mark.parametrize(
    "encabezado",
    [
        "Peso (lb),Tarima,Destino",
        "Peso lbs,Tarima,Destino",
        "Peso (toneladas),Tarima,Destino",
        "Peso (g),Tarima,Destino",
        "Peso,Peso (lb),Tarima,Destino",
        "Peso,Peso,Tarima,Destino",
        "Peso,Tarima,Tarima,Destino",
        "Peso,Tarima",
        "Peso|Tarima|Destino",
        "5,A,Laredo",
        "",
        '"Peso,Tarima,Destino',
    ],
)
def test_encabezados_que_no(encabezado):
    e = leer_tarimas([encabezado, "5,A,Laredo", "5,B,Laredo,5"])
    assert not e.filas and numeros_rechazados(e) == [1]


@pytest.mark.parametrize(
    ("costo", "entra"),
    [
        ("Costo ($/kg)", True),
        ("Costo por kg", True),
        ("Costo (MXN/kg)", True),
        ("Costo (pesos por kg)", True),
        ("Costo (USD/kg)", False),
        ("Costo (US$)", False),
        ("Costo (€/kg)", False),
        ("Costo (dólares)", False),
        ("Costo (pesos por tonelada)", False),
        ("Costo por lb", False),
        ("Costo (centavos)", False),
    ],
)
def test_unidad_del_costo(costo, entra):
    e = leer_tarifas(1, [f"Destino,{costo},Cotizada", "Laredo,2,2026-12-21"])
    assert bool(e.filas) is entra and numeros_rechazados(e) == ([] if entra else [1])


def test_columna_aparte_con_la_unidad():
    e = leer_tarimas(
        ["Tarima,Destino,Peso,Unidad", "A,Laredo,5,kg", "B,Laredo,5,lb", "C,Laredo,5,"]
    )
    assert [f.clave for f in e.filas] == ["A", "C"] and numeros_rechazados(e) == [3]


def test_renglones_mal_formados():
    e = leer_tarimas(
        [
            "Tarima,Destino,Peso",
            "A,Laredo,850,5",  # coma decimal sin comillas
            'B,Laredo,"850,5"',
            "",
            ",,",
            "C,Laredo",
            'D,"Laredo,5',
            ",Laredo,5",
            "#N/A,Laredo,5",
            "E,Monterrey,5",
            "E2,,5",
            "1.23E+11,Laredo,5",
            "F,Laredo,\r",
        ]
    )
    assert [f.clave for f in e.filas] == ["B", "F"]
    assert e.filas[1].declarado is None
    assert numeros_rechazados(e) == [2, 6, 7, 8, 9, 10, 11, 12]


def test_repetidas_aunque_una_este_mal():
    e = leer_tarimas(
        [
            "Tarima,Destino,Peso",
            "A,Laredo,5",
            "B,Laredo,5",
            "A,Laredo,x",
            "C,Laredo,5",
            "C,Laredo,5,5",
            "D,Laredo,5",
            'D,"Laredo,5',
        ]
    )
    assert [f.clave for f in e.filas] == ["B"]
    assert numeros_rechazados(e) == [2, 4, 5, 6, 7, 8]
    e = tarifas(1, ("Laredo", "5", 1), (" LAREDO", "6", 1), ("Saltillo", "", 1))
    assert [f.destino for f in e.filas] == ["Saltillo"]
    assert numeros_rechazados(e) == [2, 3]


def test_tarifas_vacias_y_limites():
    e = leer_tarifas(
        1,
        [
            "Cotizada;Destino;Costo",
            "2026-12-21;Laredo;100,01",
            ";Saltillo;5",
        ],
    )
    assert numeros_rechazados(e) == [2, 3] and not e.filas
    e = tarifas(1, ("Laredo", "100", 1), ("Saltillo", "", -40))
    assert not e.rechazos and e.filas[1].tarifa.costo is None


# ------------------------------------------------------------ propiedades de lectura

centesimas = st.integers(min_value=100, max_value=200000).map(
    lambda n: Decimal(n) / 100
)


@given(centesimas, st.sampled_from(["en", "es"]), st.booleans())
def test_prop_dos_decimales_se_leen_igual_en_los_dos_idiomas(valor, idioma, miles):
    texto = f"{valor:,.2f}" if miles else f"{valor:.2f}"
    if idioma == "es":
        texto = texto.translate(str.maketrans(",.", ".,"))
    e = leer_tarimas(["Tarima;Destino;Peso", f"A;Laredo;{texto}"])
    assert e.filas[0].declarado.kg.valor == valor


@given(st.integers(1, 999), st.integers(0, 999), st.sampled_from(".,"))
def test_prop_tres_cifras_despues_del_separador_no_se_adivina(a, b, sep):
    e = leer_tarimas(["Tarima;Destino;Peso", f"A;Laredo;{a}{sep}{b:03}"])
    assert not e.filas and numeros_rechazados(e) == [2]


@given(st.integers(-400, 60), st.integers(1, 60))
def test_prop_fechas(dia, hoy):
    d = date(2026, 12, 20) + timedelta(days=dia)
    for formato in ("%d/%m/%Y", "%m/%d/%Y"):
        e = leer_pesadas(hoy, ["Tarima,Peso,Fecha", f"A,5,{d.strftime(formato)}"])
        ambigua = d.day <= 12 and d.day != d.month
        assert [f.pesada.fecha for f in e.filas] == (
            [] if ambigua or dia > hoy else [dia]
        )


celdas = st.one_of(
    st.text(max_size=8),
    st.sampled_from(
        ["A", "B", "Laredo", "Saltillo", "5", "1,234", "850,5", "", "2026-12-21", '"']
        + ["#N/A", "01/02/2026", "3000", "0"]
    ),
)
encabezados = st.one_of(
    st.sampled_from(["Tarima,Destino,Peso", "Tarima;Peso;Fecha"]),
    st.sampled_from(["Destino\tCosto\tCotizada", "Tarima,Destino,Peso (lb)"]),
    st.text(max_size=20),
)


@given(encabezados, st.lists(st.lists(celdas, max_size=4), max_size=6))
def test_prop_cualquier_archivo_se_lee_sin_tronar_y_sin_callar(encabezado, filas):
    sep = next((s for s in ",;\t" if s in encabezado), ",")
    renglones = [encabezado, *(sep.join(f) for f in filas)]
    for evento in (
        leer_tarimas(renglones),
        leer_pesadas(1, renglones),
        leer_tarifas(1, renglones),
    ):
        entraron = {f.renglon for f in evento.filas}
        fuera = set(numeros_rechazados(evento))
        assert not entraron & fuera
        if fuera != {1}:
            for n, renglon in enumerate(renglones[1:], start=2):
                if n not in entraron | fuera:
                    assert not renglon.replace(sep, "").strip()
        for f in evento.filas:
            if isinstance(f, h.FilaPesada):
                assert 1 <= f.pesada.kg.valor <= 2000 and f.pesada.fecha <= 1
            elif isinstance(f, h.FilaTarima) and f.declarado:
                assert 1 <= f.declarado.kg.valor <= 2000
        pantalla(actualizar(inicio(), evento))


# ------------------------------------------------------------ propiedades por regla

kilos = st.integers(1, 2000)


@given(st.lists(st.tuples(kilos, st.integers(-20, 25)), min_size=1, max_size=6))
def test_prop_r1_manda_la_pesada_mas_nueva(lista):
    m = correr(*dias(24), tarimas(("A", "Laredo", "7")))
    for kg, f in lista:
        m = correr(pesadas(25, ("A", kg, f)), desde=m)
    kg, f = max(reversed(lista), key=lambda x: x[1])  # en empate, la última
    t = tarima(m, "A")
    assert t.peso == [kg] and t.de == ("bascula" if 25 - f <= 7 else "vencida")


@given(st.one_of(st.none(), kilos), st.one_of(st.none(), kilos), st.integers(0, 12))
def test_prop_r2_de_donde_sale_el_peso(declarado, pesado, espera):
    m = correr(tarimas(("A", "Laredo", "" if declarado is None else declarado)))
    if pesado is not None:
        m = correr(Pesar("A", pesado), desde=m)
    t = tarima(correr(*dias(espera), desde=m), "A")
    if pesado is not None:
        assert (t.peso, t.de) == ([pesado], "bascula" if espera <= 7 else "vencida")
    elif declarado is not None:
        assert (t.peso, t.de) == ([declarado], "declarado")
    else:
        assert (t.peso, t.de) == ([], "falta")


@given(
    st.lists(st.one_of(st.none(), centesimas), max_size=12),
    st.integers(0, 10000).map(lambda n: Decimal(n) / 100),
)
def test_prop_r3_r6_peso_y_costo_del_camion(lista, costo):
    m = correr(tarifas(1, ("Laredo", costo, 1)))
    if lista:
        filas = [(f"T{i}", "Laredo", p or "") for i, p in enumerate(lista)]
        m = correr(tarimas(*filas), *(Asignar(f[0], "C1") for f in filas), desde=m)
    c = camion(m, "C1")
    if None in lista:
        assert c.peso == [] and c.costo == [] and "SOBREPESO" not in c.motivos
    else:
        total = sum(lista, Decimal(0))
        centavos = (total * costo).quantize(Decimal("0.01"), ROUND_HALF_UP)
        assert c.peso == [float(total)] and c.costo == [float(centavos)]
        assert ("SOBREPESO" in c.motivos) == (total > 9000)


@given(
    st.lists(
        st.tuples(st.one_of(st.none(), st.integers(0, 100)), st.integers(-10, 40)),
        min_size=1,
        max_size=5,
    )
)
def test_prop_r5_tarifa(lista):
    m = correr(*dias(39), tarifas(40, ("Saltillo", "1", 40)))
    for costo, f in lista:
        m = correr(
            tarifas(40, ("Laredo", "" if costo is None else costo, f)), desde=m
        )
    costo, f = max(reversed(lista), key=lambda x: x[1])
    esperado = (
        "SIN_TARIFA" if costo is None else "TARIFA_VENCIDA" if 40 - f > 30 else None
    )
    for clave in ("C1", "C3"):
        c = camion(m, clave)
        assert set(c.motivos) - {"VACIO"} == ({esperado} if esperado else set())
        assert c.costo == ([] if esperado else [0])
    assert camion(m, "C2").motivos == ["VACIO"]


@given(st.floats() | st.integers())
@example(1)
@example(2000)
@example(0.9999999999999999)
@example(2000.0000000000002)
def test_prop_r9_pesar_a_mano(kg):
    m = listo()
    if 1 <= kg <= 2000:
        t = tarima(correr(Pesar("L", kg), desde=m), "L")
        assert t.peso == [kg] and t.de == "bascula"
    else:
        rechazada(m, Pesar("L", kg))


# ------------------------------------------------------------ recorridos al azar


@dataclass
class Libreta:
    """Las mismas reglas, escritas aparte, sin leer archivos."""

    dia: int = 1
    destino: dict = field(default_factory=dict)
    declarado: dict = field(default_factory=dict)
    pesada: dict = field(default_factory=dict)
    lugar: dict = field(default_factory=dict)
    tarifa: dict = field(default_factory=dict)
    salio: dict = field(default_factory=dict)  # camión -> (pesos por tarima, costo)
    ignoradas: list = field(default_factory=list)

    def fuera(self):
        return {t for pesos, _ in self.salio.values() for t in pesos}

    def en(self, c):
        return [t for t in self.destino if self.lugar.get(t) == c]

    def peso(self, t):
        if t in self.pesada:
            kg, f = self.pesada[t]
            return kg, "vencida" if self.dia > f + 7 else "bascula"
        if self.declarado[t] is not None:
            return self.declarado[t], "declarado"
        return None, "falta"

    def camion(self, c):
        destino, capacidad, _ = CAMIONES[c]
        ps = [self.peso(t) for t in self.en(c)]
        total = None if any(p is None for p, _ in ps) else sum(p for p, _ in ps)
        motivos = set()
        if not ps:
            motivos.add("VACIO")
        if {"declarado", "falta"} & {de for _, de in ps}:
            motivos.add("SIN_PESAR")
        if "vencida" in {de for _, de in ps}:
            motivos.add("PESADA_VENCIDA")
        if total is not None and total > capacidad:
            motivos.add("SOBREPESO")
        costo, f = self.tarifa.get(destino, (None, 0))
        if costo is None:
            motivos.add("SIN_TARIFA")
        elif self.dia > f + 30:
            motivos.add("TARIFA_VENCIDA")
            costo = None
        dinero = None if None in (total, costo) else total * costo
        return total, dinero, motivos

    def hacer(self, accion):
        """Aplica la acción y dice si se hizo."""
        match accion:
            case ("avanzar",):
                self.dia += 1
            case ("asignar", t, c):
                if t not in self.destino or c in self.salio:
                    return False
                destino, _, cabe = CAMIONES[c]
                if destino != self.destino[t] or len(set(self.en(c)) - {t}) >= cabe:
                    return False
                self.lugar[t] = c
            case ("quitar", t):
                if t not in self.destino or t not in self.lugar:
                    return False
                del self.lugar[t]
            case ("pesar", t, kg):
                if t not in self.destino or not 1 <= kg <= 2000:
                    return False
                self.pesada[t] = (kg, self.dia)
            case ("despachar", c):
                if c in self.salio or self.camion(c)[2]:
                    return False
                van = {t: self.peso(t)[0] for t in self.en(c)}
                self.salio[c] = (van, self.camion(c)[1])
                for t in van:
                    for d in (self.destino, self.declarado, self.pesada, self.lugar):
                        d.pop(t, None)
            case ("tarimas", filas):
                fuera = self.fuera()
                self.ignoradas = [t for t in filas if t in fuera]
                nuevas = {t: v for t, v in filas.items() if t not in fuera}
                for t in list(self.destino):
                    if t not in nuevas:
                        self.pesada.pop(t, None)
                    if t not in nuevas or nuevas[t][0] != self.destino[t]:
                        self.lugar.pop(t, None)
                self.destino = {t: d for t, (d, _) in nuevas.items()}
                self.declarado = {t: p for t, (_, p) in nuevas.items()}
            case ("pesadas", filas):
                self.ignoradas = [t for t in filas if t not in self.destino]
                for t, (kg, hace) in filas.items():
                    f = self.dia - hace
                    if t in self.destino and f >= self.pesada.get(t, (0, f))[1]:
                        self.pesada[t] = (kg, f)
            case ("tarifas", filas):
                self.ignoradas = []
                for d, (costo, hace) in filas.items():
                    f = self.dia - hace
                    if f >= self.tarifa.get(d, (0, f))[1]:
                        self.tarifa[d] = (costo, f)
        return True


def evento_de(accion, dia):
    match accion:
        case ("avanzar",):
            return AvanzarDia()
        case ("asignar", t, c):
            return Asignar(t, c)
        case ("quitar", t):
            return Quitar(t)
        case ("pesar", t, kg):
            return Pesar(t, kg)
        case ("despachar", c):
            return Despachar(c)
        case ("tarimas", filas):
            return tarimas(*((t, d, p or "") for t, (d, p) in filas.items()))
        case ("pesadas", filas):
            return pesadas(dia, *((t, kg, dia - n) for t, (kg, n) in filas.items()))
        case ("tarifas", filas):
            return tarifas(
                dia,
                *(
                    (d, "" if c is None else c, dia - n)
                    for d, (c, n) in filas.items()
                ),
            )
        case ("deshacer",):
            return Deshacer()
        case ("reiniciar",):
            return Reiniciar()


def comparar(modelo, libreta):
    r = resumen(modelo)
    assert r.dia == libreta.dia and r.ignoradas == libreta.ignoradas
    esperadas = {}
    for t in libreta.destino:
        kg, de = libreta.peso(t)
        lugar = libreta.lugar.get(t, "")
        kgs = [] if kg is None else [kg]
        esperadas[t] = (libreta.destino[t], lugar, kgs, de, False)
    for c, (van, _) in libreta.salio.items():
        for t, kg in van.items():
            esperadas[t] = (CAMIONES[c][0], c, [kg], "bascula", True)
    assert len(r.tarimas) == len(esperadas)
    assert {
        t.tarima: (t.destino, t.camion, t.peso, t.de, t.despachada) for t in r.tarimas
    } == esperadas
    for c in r.camiones:
        if c.camion in libreta.salio:
            van, costo = libreta.salio[c.camion]
            assert (c.despachado, c.posiciones, c.motivos) == (True, len(van), [])
            assert c.peso == [sum(van.values())] and c.costo == [costo]
        else:
            peso, costo, motivos = libreta.camion(c.camion)
            assert (c.despachado, c.posiciones) == (False, len(libreta.en(c.camion)))
            assert c.peso == ([] if peso is None else [peso])
            assert c.costo == ([] if costo is None else [costo])
            assert set(c.motivos) == motivos and len(c.motivos) == len(motivos)


claves = st.sampled_from(["T1", "T2", "T3", "T4", "T5", "T6", "T7"])
lugares = st.sampled_from(["Laredo", "Laredo", "Saltillo"])
camiones = st.sampled_from(["C1", "C2", "C3"])
pesos = st.one_of(st.integers(1, 2000), st.integers(1600, 2000))
hace = st.sampled_from([0, 0, 1, 5, 7, 8])
muchas = st.dictionaries(
    claves, st.tuples(lugares, st.one_of(st.none(), pesos)), min_size=3, max_size=7
)
acciones = st.one_of(
    st.tuples(st.just("tarimas"), muchas),
    st.tuples(
        st.just("pesadas"),
        st.dictionaries(claves, st.tuples(pesos, hace), min_size=1, max_size=7),
    ),
    st.tuples(
        st.just("tarifas"),
        st.dictionaries(
            lugares,
            st.tuples(
                st.one_of(st.none(), st.integers(0, 100), st.integers(1, 100)),
                st.sampled_from([0, 0, 3, 29, 30, 31]),
            ),
            min_size=1,
        ),
    ),
    *[st.tuples(st.just("asignar"), claves, camiones)] * 4,
    st.tuples(st.just("quitar"), claves),
    *[st.tuples(st.just("pesar"), claves, st.one_of(pesos, st.just(2001)))] * 2,
    *[st.tuples(st.just("despachar"), camiones)] * 3,
    st.just(("avanzar",)),
    st.just(("deshacer",)),
    st.just(("reiniciar",)),
)


@st.composite
def recorridos(draw):
    """Empieza con camiones casi listos, para que al azar sí salgan algunos."""
    lista = draw(
        st.fixed_dictionaries(
            {f"T{i}": st.tuples(lugares, st.none() | pesos) for i in range(1, 8)}
        )
    )
    sin_pesar = draw(st.sampled_from([None, None, "T1", "T2", "T3"]))
    edades = draw(st.sampled_from([(0, 1), (0, 5, 7), (6, 7, 8)]))
    medidas = {
        t: (draw(st.integers(1, 1900)), draw(st.sampled_from(edades)))
        for t in lista
        if t != sin_pesar
    }
    primeras = [
        ("tarimas", lista),
        ("pesadas", medidas),
        ("tarifas", {"Laredo": (3, draw(hace)), "Saltillo": (7, 29)}),
    ]
    for t, (destino, _) in lista.items():
        opciones = ["C2"] if destino == "Saltillo" else ["C1", "C1", "C3"]
        primeras.append(("asignar", t, draw(st.sampled_from(opciones))))
    primeras.extend(("despachar", c) for c in draw(st.sets(camiones, max_size=2)))
    return primeras + draw(st.lists(acciones, min_size=5, max_size=30))


@settings(max_examples=400, deadline=None)
@given(recorridos())
def test_prop_recorridos_contra_la_libreta(recorrido):
    """R1 a R12: cada paso coincide con la libreta, y con lo que ya había salido."""
    m, libreta, pila = inicio(), Libreta(), []
    for accion in recorrido:
        evento = evento_de(accion, libreta.dia)
        antes, foto = m, resumen(m)
        m = actualizar(m, evento)
        assert resumen(antes) == foto  # el modelo anterior no cambia
        if accion == ("deshacer",):
            hecha = bool(pila)
            if pila:
                libreta = pila.pop()
        else:
            previa = deepcopy(libreta)
            if accion == ("reiniciar",):
                libreta, hecha = Libreta(), True
            else:
                hecha = libreta.hacer(accion)
            if hecha:
                pila.append(previa)
                assert resumen(actualizar(m, Deshacer())) == replace(foto, aviso="")
        assert (m.aviso == "") == hecha
        if not hecha:
            assert replace(resumen(m), aviso="") == replace(foto, aviso="")
        comparar(m, libreta)
        pantalla(m)
        if accion not in (("deshacer",), ("reiniciar",)):
            ahora = {c.camion: c for c in resumen(m).camiones}
            for c in foto.camiones:
                assert not c.despachado or ahora[c.camion] == c  # R8
    for _ in range(len(pila)):
        m = correr(Deshacer(), desde=m)
    assert resumen(m) == resumen(inicio())


@settings(max_examples=200, deadline=None)
@given(
    st.sampled_from(["C2", "C3"]),
    st.lists(st.tuples(st.integers(700, 1300), hace), max_size=4),
    st.sampled_from([None, 0, 5, 30, 31]),
    st.sampled_from([None, "declarado", "falta"]),
)
def test_prop_r7_sale_solo_si_nada_lo_detiene(c, lleva, edad_tarifa, extra):
    destino = CAMIONES[c][0]
    m = correr(*dias(39))
    filas = [(f"T{i}", destino, "") for i in range(len(lleva))]
    if extra and len(lleva) < 4:
        filas.append(("X", destino, "5" if extra == "declarado" else ""))
    if filas:
        m = correr(tarimas(*filas), *(Asignar(f[0], c) for f in filas), desde=m)
    if lleva:
        m = correr(
            pesadas(40, *((f"T{i}", kg, 40 - n) for i, (kg, n) in enumerate(lleva))),
            desde=m,
        )
    if edad_tarifa is not None:
        m = correr(tarifas(40, (destino, "2", 40 - edad_tarifa)), desde=m)
    debe = (
        bool(lleva)
        and len(filas) == len(lleva)
        and all(n <= 7 for _, n in lleva)
        and sum(kg for kg, _ in lleva) <= 3500
        and edad_tarifa in (0, 5, 30)
    )
    if debe:
        assert camion(correr(Despachar(c), desde=m), c).despachado
    else:
        rechazada(m, Despachar(c))
