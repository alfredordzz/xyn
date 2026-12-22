"""Pruebas de las reglas: una por regla con el número calculado a mano, y la herramienta usada al azar."""
from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction

import pytest

import reglas as R
from datosfirmes import Cantidad, cantidad
from datosfirmes.ensayo import ensuciar, recorrer

D = R.PRIMER_DIA
TARIMAS = ["Tarima;Destino;Tipo;Peso", "T-1;Laredo;seca;800", "T-2;Laredo;refrigerada;500,5", "T-3;Laredo;seca;", "T-4;Saltillo;seca;1900", "T-5;Saltillo;seca;1700"]
PESADAS = ["Tarima;Peso;Fecha", "T-1;812,5;2026-12-21", "T-2;500;21/12/2026", "T-4;1900;2026-12-21", "T-5;1700;2026-12-21"]
TARIFAS = ["Destino;Costo;Minimo;Cotizada", "Laredo;1,5;1000;2026-12-21", "Saltillo;2;;2026-12-01"]


def haz(e: R.Estado, *acciones: R.Accion) -> R.Estado:
    for a in acciones:
        e = R.actualizar(e, a)
    return e


def kg(x: float | None) -> Cantidad[R.Kg] | None:
    return None if x is None else cantidad(x, R.Kg)


def cargada() -> R.Estado:
    e = haz(R.inicio(), R.Cargar(R.TARIMAS.leer(TARIMAS)), R.Cargar(R.PESADAS.leer(PESADAS, hoy=D)), R.Cargar(R.TARIFAS.leer(TARIFAS, hoy=D)))
    assert e.aviso == "" and e.lectura and not e.lectura.rechazos
    return e


def test_de_donde_sale_cada_peso() -> None:
    e = cargada()
    def ve(e: R.Estado) -> dict[str, tuple[Cantidad[R.Kg] | None, str]]:
        return {t.clave: R.peso_para_planear(t, e.hoy) for t in e.tarimas.values()}
    assert ve(e)["T-1"] == (kg(812.5), "bascula") and ve(e)["T-3"] == (None, "falta")
    tarde = haz(e, *[R.AvanzarDia()] * 3)       # día 4: la refrigerada vale 2 días, la seca 7
    assert ve(tarde)["T-2"] == (kg(500), "vencida") and ve(tarde)["T-1"][1] == "bascula"
    assert [ve(haz(e, *[R.AvanzarDia()] * n))["T-1"][1] for n in (7, 8)] == ["bascula", "vencida"]
    assert [ve(haz(e, *[R.AvanzarDia()] * n))["T-2"][1] for n in (2, 3)] == ["bascula", "vencida"]


def test_si_falta_un_peso_el_del_camion_no_se_sabe() -> None:
    e = haz(cargada(), R.Asignar("T-1", "C1"), R.Asignar("T-3", "C1"))
    assert R.peso_de(e, "C1") is None and R.costo_de(e, "C1") is None and R.motivos(e, "C1") == ["SIN_PESAR"]
    assert R.peso_de(e, "C3") == kg(0)


def test_costo_a_mano() -> None:
    e = haz(cargada(), R.Asignar("T-1", "C1"), R.Asignar("T-2", "C3"))
    assert R.costo_de(e, "C1") == cantidad("1218.75", R.Pesos)                 # 812.5 * 1.5
    assert R.costo_de(e, "C3") == cantidad(1000, R.Pesos)                      # 500 * 1.5 = 750, y el mínimo es 1000
    vence = haz(e, *[R.AvanzarDia()] * 11)                                       # Saltillo, del 1 de diciembre, sirve hasta el 31
    assert [R.motivos(haz(e, *[R.AvanzarDia()] * n), "C2") for n in (10, 11)] == [["VACIO"], ["VACIO", "TARIFA_VENCIDA"]] and vence.hoy == date(2027, 1, 1)


def test_sobrepeso_justo_en_la_frontera() -> None:
    e = haz(cargada(), R.Asignar("T-4", "C2"), R.Asignar("T-5", "C2"))
    assert R.motivos(e, "C2") == ["SOBREPESO"] and haz(e, R.Despachar("C2")).salidas == {}
    justo = haz(e, R.Pesar("T-4", cantidad(1800, R.Kg)))
    assert R.motivos(justo, "C2") == [] and haz(justo, R.Despachar("C2")).salidas["C2"].costo == cantidad(7000, R.Pesos)
    assert R.motivos(haz(e, R.Pesar("T-4", cantidad("1800.01", R.Kg))), "C2") == ["SOBREPESO"]


def test_lo_que_ya_salio_no_cambia() -> None:
    e = haz(cargada(), R.Asignar("T-1", "C1"), R.Despachar("C1"))
    assert e.salidas["C1"].pesos == {"t-1": kg(812.5)}
    otra = haz(e, R.Pesar("T-1", cantidad(100, R.Kg)), R.Quitar("T-1"), R.Cargar(R.TARIFAS.leer(["Destino;Costo;Minimo;Cotizada", "Laredo;9;;2026-12-21"], hoy=D)),
               R.Cargar(R.TARIMAS.leer(["Tarima;Destino;Tipo;Peso", "T-1;Saltillo;seca;5", "T-9;Laredo;seca;5"])), *[R.AvanzarDia()] * 40)
    assert otra.salidas == e.salidas and otra.tarimas["t-1"] == e.tarimas["t-1"] and R.motivos(otra, "C1") == []


def test_recargar_tarimas() -> None:
    e = haz(cargada(), R.Asignar("T-1", "C1"), R.Asignar("T-2", "C1"), R.Asignar("T-4", "C2"))
    d = haz(e, R.Cargar(R.TARIMAS.leer(["Tarima;Destino;Tipo;Peso", "T-1;LAREDO;refrigerada;1", "T-4;Laredo;seca;1"])))
    assert set(d.tarimas) == {"t-1", "t-4"} and d.tarimas["t-1"].camion == "C1" and d.tarimas["t-4"].camion is None and d.tarimas["t-4"].pesada == e.tarimas["t-4"].pesada


def test_libras_y_kilos_compiten() -> None:
    e = haz(cargada(), R.Cargar(R.PESADAS_LB.leer(["Tarima;Peso (lb);Fecha", "T-1;1000;2026-12-20", "T-2;1000;2026-12-21"], hoy=D)))
    assert R.peso_para_planear(e.tarimas["t-1"], D)[0] == kg(812.5) and R.peso_para_planear(e.tarimas["t-2"], D)[0] == kg(453.59237)


@pytest.mark.parametrize("a", [R.Asignar("T-1", "C2"), R.Asignar("T-2", "C3"), R.Asignar("T-9", "C1"), R.Asignar("T-1", "C9"), R.Quitar("T-1"), R.Quitar("T-9"), R.Pesar("T-1", cantidad("0.9", R.Kg)), R.Pesar("T-1", cantidad("2000.1", R.Kg)), R.Despachar("C1"),
                               R.Cargar(R.TARIMAS.leer(["Tarima;Destino;Peso", "T-1;Laredo;1"]))])
def test_lo_que_no_se_puede_avisa_y_no_cambia_nada(a: R.Accion) -> None:
    e = haz(cargada(), R.Asignar("T-2", "C3"))
    d = haz(e, a)
    assert d.aviso and replace(d, aviso="", lectura=e.lectura, ignoradas=e.ignoradas) == e


def test_c3_tiene_cuatro_lugares() -> None:
    e = haz(R.inicio(), R.Cargar(R.TARIMAS.leer(["Tarima;Destino;Tipo;Peso"] + [f"A{i};Laredo;seca;10" for i in range(5)])), *[R.Asignar(f"A{i}", "C3") for i in range(5)])
    assert len(R.van_en(e, "C3")) == 4 and "posición" in e.aviso


def test_los_numeros_de_la_especificacion() -> None:
    """Copiados a mano de especificacion.md: si alguien cambia uno en las reglas, aquí se nota."""
    assert {c.clave: (c.destino, c.capacidad, c.posiciones) for c in R.CAMIONES.values()} == {"C1": ("Laredo", kg(9000), 12), "C2": ("Saltillo", kg(3500), 6), "C3": ("Laredo", kg(3500), 4)}
    def cobro(costo: str, minimo: str) -> int:
        return len(R.TARIFAS.leer(["Destino;Costo;Minimo;Cotizada", f"Laredo;{costo};{minimo};2026-12-21"], hoy=D).filas)
    assert [cobro("0", "0"), cobro("100", "50000"), cobro("100.01", "0"), cobro("-0.01", "0"), cobro("1", "50000.01"), cobro("1", "-1")] == [1, 1, 0, 0, 0, 0]


def test_pesar_a_mano_en_los_limites_justos() -> None:
    e = haz(cargada(), R.Pesar("T-3", cantidad(1, R.Kg)), R.Pesar("T-1", cantidad(2000, R.Kg)))
    assert e.aviso == "" and [R.peso_para_planear(e.tarimas[k], D)[0] for k in ("t-3", "t-1")] == [kg(1), kg(2000)]


def test_el_costo_va_a_centavos() -> None:
    e = haz(cargada(), R.Cargar(R.TARIFAS.leer(["Destino;Costo;Minimo;Cotizada", "Laredo;1,04;;2026-12-21"], hoy=D)), R.Pesar("T-1", cantidad("3.3", R.Kg)), R.Asignar("T-1", "C1"))
    assert R.costo_de(e, "C1") == cantidad("3.43", R.Pesos)      # 3.3 * 1.04 = 3.432


def test_pesadas_que_no_son_de_nadie() -> None:
    e = haz(cargada(), R.Asignar("T-1", "C1"), R.Despachar("C1"), R.Cargar(R.PESADAS.leer(["Tarima;Peso;Fecha", "T-1;5;2026-12-21", "T-9;5;2026-12-21", "T-2;600;2026-12-21"], hoy=D)))
    assert e.ignoradas == ("T-1", "T-9") and "t-9" not in e.tarimas and R.peso_para_planear(e.tarimas["t-2"], D)[0] == kg(600)


# ---- al azar

def proponer(r: random.Random, e: R.Estado) -> R.Accion:
    ts = [t for t in e.tarimas.values() if not R.ya_salio(e, t)]
    que = r.random()
    hoy = e.hoy - timedelta(r.choice([0, 0, 1, 3, 9]))
    if not ts or que < 0.06:
        ls = ["Tarima;Destino;Tipo;Peso"] + [f"T-{i};{r.choice(['Laredo', 'Laredo', 'Saltillo'])};{r.choice(['seca', 'refrigerada'])};{r.choice(['', '900', '1500,5'])}" for i in range(r.randint(3, 8))]
        return R.Cargar(R.TARIMAS.leer(ensuciar(r, ls, cuantos=r.randint(0, 2))))
    if que < 0.12:
        return R.Cargar(R.TARIFAS.leer(["Destino;Costo;Minimo;Cotizada"] + [f"{d};{r.choice(['', '1,5', '2'])};{r.choice(['', '3000'])};{hoy}" for d in ("Laredo", "Saltillo")], hoy=e.hoy))
    if que < 0.2:
        t = r.choice([R.PESADAS, R.PESADAS_LB])
        return R.Cargar(t.leer(["Tarima;Peso;Fecha"] + [f"{x.clave};{r.randint(300, 1900)};{hoy}" for x in ts], hoy=e.hoy))
    if que < 0.5:
        t2 = r.choice(ts)
        return R.Asignar(t2.clave, r.choice([c.clave for c in R.CAMIONES.values() if c.destino == t2.destino] or ["C1"]))
    if que < 0.68:
        return R.Pesar(r.choice(ts).clave, cantidad(r.randint(1, 1900), R.Kg))
    if que < 0.88:
        return R.Despachar(r.choice([c for c in R.CAMIONES if not R.motivos(e, c)] or list(R.CAMIONES)))
    otras: list[R.Accion] = [R.AvanzarDia(), R.AvanzarDia(), R.Deshacer(), R.Quitar(r.choice(ts).clave)]
    return r.choice(otras)


def revisar(a: R.Estado, x: R.Accion, d: R.Estado) -> None:
    if d.aviso:
        assert replace(d, aviso="", lectura=a.lectura, ignoradas=a.ignoradas) == replace(a, aviso=""), "una acción rechazada cambió algo"
    elif not isinstance(x, (R.Deshacer, R.Reiniciar)):
        assert R.actualizar(d, R.Deshacer()) == replace(a, aviso=""), "deshacer no regresa a lo anterior"
        assert all(d.salidas[c] == s for c, s in a.salidas.items()), "cambió algo que ya había salido"
    if isinstance(x, R.Despachar) and not d.aviso:
        # las condiciones para salir, revisadas aparte y una por una
        van, c = [t for t in a.tarimas.values() if t.camion == x.camion], R.CAMIONES[x.camion]
        suma = Fraction(0)
        for t in van:
            assert t.pesada is not None and 0 <= (a.hoy - t.pesada.desde).days <= (2 if t.tipo == "refrigerada" else 7) and t.destino == c.destino
            suma += t.pesada.aunque_vencido().valor
        cobro = a.cobros[c.destino]
        assert van and suma <= c.capacidad.valor and (a.hoy - cobro.desde).days <= 30 and cobro.aunque_vencido().por_kg is not None
        assert d.salidas[x.camion].peso.valor == suma
    for c in R.CAMIONES.values():
        assert len(R.van_en(d, c.clave)) <= c.posiciones


def test_usada_al_azar_nunca_sale_un_camion_que_no_debe() -> None:
    recorrer(R.inicio, R.actualizar, proponer, revisar, corridas=250, pasos=40,
             exige={"salidas": (lambda a, x, d: len(d.salidas) > len(a.salidas), 100), "con refrigeradas": (lambda a, x, d: isinstance(x, R.Despachar) and not d.aviso and any(t.tipo == "refrigerada" for t in R.van_en(d, x.camion)), 20),
                    "archivos con rechazos": (lambda a, x, d: isinstance(x, R.Cargar) and bool(x.lectura.rechazos), 100), "deshacer": (lambda a, x, d: isinstance(x, R.Deshacer) and not d.aviso, 50)})
