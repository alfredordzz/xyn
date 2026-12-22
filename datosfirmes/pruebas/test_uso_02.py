"""Lo que encontraron los dos agentes que usaron la 0.1 sin haberla escrito. Ver uso/registro.md."""
from __future__ import annotations

import copy
import io
import pickle
import sys
from datetime import date, datetime, timezone
from fractions import Fraction
from pathlib import Path

import openpyxl
import pytest

from datosfirmes import (Conversion, SinUnidad, Tabla, Tasa, Unidad, UnidadDistinta, Vence, Vencido, cantidad, ensuciar, fecha, medio_arriba, misma_clave,
                         numero, recorrer, tasa, texto)
from datosfirmes.errores import medir

AQUI = Path(__file__).resolve().parent
HOY = date(2026, 12, 21)


class Kg(Unidad):
    nombre, nombres = "kg", ("kilos",)


class Pz(Unidad):
    nombre, nombres, entera = "pz", ("piezas",), True


class Pct(Unidad):
    nombre = "%"


class MW(Unidad):
    nombre = "mW"


class Caja(Unidad):
    nombre, entera = "caja", True


T = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg)])
TN = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), texto("Nota", vacia=True)])
TF = Tabla("t", [texto("Tarima", unica=True), numero("Peso", Kg), fecha("Fecha", vacia=True)])
TP = Tabla("t", [texto("Parte", clave=True), numero("Merma", Pct)])


def libro(*filas, formatos=None, arregla=None):
    w = openpyxl.Workbook()
    for f in filas:
        w.active.append(list(f))
    for c, z in (formatos or {}).items():
        w.active[c].number_format = z
    if arregla:
        arregla(w.active)
    b = io.BytesIO()
    w.save(b)
    return b.getvalue()


def ve(t, x, **k):
    """Lo que entró y por qué no entró lo demás."""
    l = t.leer(x, hoy=HOY, **k)
    return [tuple(getattr(v, "valor", v) for v in f._datos.values()) for f in l.filas], [r.clave for r in l.rechazos]


# ------------------------------------------------ de qué hablaba un renglón que no entró

def test_un_rechazo_dice_de_que_producto_hablaba():
    t = Tabla("lista", [texto("Producto", clave=True), texto("Parte", clave=True), numero("Por unidad", Pz)], unica_con=("Producto", "Parte"))
    l = t.leer("Producto;Parte;Por unidad\nM1;A;x\nM1;B;1;9\n#N/A;C;1\nM2;D;1\nm2;d;1")
    assert [(r.renglon, r.clave, r.texto_o_falta("Producto"), r.texto_o_falta("Parte")) for r in l.rechazos] == [
        (2, "no_numero", "M1", "A"), (3, "celdas", None, None), (4, "excel", None, "C"), (5, "repetida", "M2", "D"), (6, "repetida", "m2", "d")]
    with pytest.raises(KeyError):
        l.rechazos[0].texto_o_falta("Por unidad")


def test_clear_to_build_pasa_los_casos_escritos_antes(capsys, monkeypatch):
    monkeypatch.syspath_prepend(str(AQUI.parent / "uso/clear_to_build"))
    monkeypatch.syspath_prepend(str(AQUI.parent / "ejemplos/clear_to_build"))
    import casos
    import clear
    casos.correr(clear)
    assert capsys.readouterr().out == "31 de 31 casos (24 graves)\n"


def test_una_clave_que_se_repite_tambien_se_cuida():
    assert ve(TP, "Parte;Merma\nA;1\nA;2\nTOTAL;3\n4.41E+12;1\n2024-03-01;1") == ([("A", 1), ("A", 2)], ["total", "clave_perdida", "clave_fecha"])


@pytest.mark.parametrize("t", ["Total", "TOTALES", "Grand Total", "sub-total", "T1 Total", "*", "**", "Sum"])
def test_totales(t):
    assert ve(T, f"Tarima;Peso\nT1;5\n{t};5") == ([("T1", 5)], ["total"])


def test_total_en_una_tabla_sin_clave():
    t = Tabla("t", [texto("Cliente"), numero("Peso", Kg)])
    assert ve(t, "Cliente;Peso\nTotal Lubricantes;5\nTotal;5") == ([("Total Lubricantes", 5)], ["total"])


# ------------------------------------------------ Excel

@pytest.mark.parametrize("formato, entra", [("0%", 15), ("0.0%", 15), ("General", Fraction("0.15")), ('0.00"%"', Fraction("0.15"))])
def test_porcentaje_en_la_celda(formato, entra):
    assert ve(TP, libro(["Parte", "Merma"], ["A", 0.15], formatos={"B2": formato})) == ([("A", entra)], [])


@pytest.mark.parametrize("formato, x, clave", [("0%", 5, "otra_unidad"), ('0.0" lb"', 5, "otra_unidad"), ("[$USD] 0.00", 5, "otra_unidad"), ("[$€-407] 0", 5, "otra_unidad"), ("0;-0;;@", 0, "escondida"), (";;;", 5, "escondida"),
                                                ('0.0" kg"', 5, None), ('0" Kilos"', 5, None), ("#,##0.00", 5, None), ("0;-0;;@", 5, None), ("[Red]0;[Blue]-0", -5, None), ("0_);(0)", -5, None), ('0;-0;"-"', 0, None)])
def test_la_unidad_escrita_en_el_formato(formato, x, clave):
    assert ve(T, libro(["Tarima", "Peso"], ["T1", x], formatos={"B2": formato})) == (([("T1", x)], []) if clave is None else ([], [clave]))


def test_formatos_que_solo_se_avisan():
    for formato, dice in (('"$"#,##0.00', "«$»"), ("#,##0,", "en miles")):
        l = T.leer(libro(["Tarima", "Peso"], ["T1", 5000], formatos={"B2": formato}))
        assert len(l.filas) == 1 and len(l.avisos) == 1 and dice in l.avisos[0] and l.resumen().endswith("; hay un aviso")


def test_ceros_ruido_y_fechas_de_sap():
    assert ve(T, libro(["Tarima", "Peso"], [123, 0.1 + 0.2], formatos={"A2": "00000"})) == ([("00123", Fraction("0.3"))], [])
    assert ve(Tabla("t", [texto("T"), numero("N", Pz)]), libro(["T", "N"], ["a", 3.0000000000000004])) == ([("a", 3)], [])
    assert ve(TF, libro(["Tarima", "Peso", "Fecha"], ["T1", 5, 20261201])) == ([("T1", 5, date(2026, 12, 1))], [])


def test_combinadas_escondidos_y_tachados():
    assert ve(TN, libro(["Tarima", "Peso", "Nota"], ["T1", 5, "x"], ["T2", 6, None], arregla=lambda h: h.merge_cells("C2:C3"))) == ([("T1", 5, "x")], ["combinada"])
    def arregla(h):
        h.row_dimensions[2].hidden = True
        h["A3"].font = openpyxl.styles.Font(strike=True)
    l = T.leer(libro(["Tarima", "Peso"], ["T1", 5], ["T2", 6], arregla=arregla))
    assert len(l.filas) == 2 and [a.split(": ")[-1] for a in l.avisos] == ["2", "3"]


def test_una_hoja_oculta_no_estorba():
    w = openpyxl.load_workbook(io.BytesIO(libro(["Tarima", "Peso"], ["T1", 5])))
    w.create_sheet("vieja").sheet_state = "hidden"
    b = io.BytesIO()
    w.save(b)
    assert ve(T, b.getvalue()) == ([("T1", 5)], [])


@pytest.mark.parametrize("b, dice", [(b"PK\x03\x04roto", "dañado"), (b"PK\x03\x04" + b"\0" * 26 + b"mimetypeapplication/vnd.oasis.opendocument.spreadsheet", ".ods"),
                                     (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + "EncryptedPackage".encode("utf-16-le"), "contraseña")])
def test_archivos_que_no_se_abren(b, dice):
    l = T.leer(b)
    assert l.detenida and l.rechazos[0].clave == "formato" and dice in l.rechazos[0].motivo


def test_una_fecha_iso_en_texto_no_delata_que_excel_volteo():
    assert ve(TF, libro(["Tarima", "Peso", "Fecha"], ["T1", 5, datetime(2026, 12, 3)], ["T2", 5, "2026-12-11"]))[1] == []
    assert ve(TF, libro(["Tarima", "Peso", "Fecha"], ["T1", 5, datetime(2026, 12, 3)], ["T2", 5, "21/11/2026"]))[1] == ["volteada"]


# ------------------------------------------------ CSV

@pytest.mark.parametrize("renglon", ["T1,812,5", '"T1",1,250', "T1,1,250"])
def test_numero_partido_por_su_coma(renglon):
    assert ve(TN, f"Tarima,Peso,Nota\n{renglon}") == ([], ["partida"])


def test_lo_que_no_esta_partido_entra():
    assert ve(TN, 'Tarima,Peso,Nota\nT1,812,"5"\nT2,1,\nT3,812,roja')[1] == []
    dos = Tabla("t", [texto("T"), numero("Peso", Kg), numero("Tara", Kg)])
    assert ve(dos, "T,Peso,Tara\na,500,400") == ([("a", 500, 400)], [])


def test_partido_entre_dos_numeros():
    t = Tabla("t", [texto("T"), numero("Peso", Kg), numero("Tara", Kg), texto("Nota", vacia=True)])
    assert ve(t, "T,Peso,Tara,Nota\na,1,400,20") == ([], ["partida"])


def test_un_nombre_partido_y_la_vacia_del_final():
    assert ve(TN, "Tarima,Peso,Nota\nA,B,5,\nT2,5,") == ([("T2", 5, None)], ["celdas"])
    assert ve(TN, "Tarima,Peso,Nota\nT1,5,,\nT2,5,,") == ([("T1", 5, None), ("T2", 5, None)], [])


def test_columna_sin_nombre():
    assert ve(T, "Tarima;Peso;\nT1;1000;lb") == ([], ["sin_nombre"])
    assert ve(T, "Tarima;Peso;\nT1;1000;") == ([("T1", 1000)], [])


def test_saltos_dentro_de_comillas():
    assert ve(TN, 'Tarima;Peso;Nota\nT1;5;"cambia:\nT9;700;urge"\nT2;6;b') == ([("T1", 5, "cambia: T9;700;urge"), ("T2", 6, "b")], [])
    assert ve(TN, 'Tarima;Peso;Nota\n"T1\nrota";5;a\nT2;6;b') == ([("T2", 6, "b")], ["salto"])
    # una comilla suelta no se traga lo de abajo
    assert ve(TN, 'Tarima;Peso;Nota\n"T1;5;a\nT2;6;b\nT3;7;c') == ([("T2", 6, "b"), ("T3", 7, "c")], ["comillas"])


def test_renglon_corto_barra_y_ceros():
    assert ve(TN, "Tarima;Peso;Nota\nT1;5") == ([("T1", 5, None)], [])
    assert ve(TN, "Tarima;Peso;Nota\nT1") == ([], ["celdas"])
    assert ve(T, "|Tarima|Peso|\n|------|----|\n|T1|5|") == ([("T1", 5)], [])
    assert ve(T, 'Tarima;Peso\n="00123";500-') == ([("00123", -500)], [])


def test_el_separador_con_una_sola_columna_conocida():
    assert ve(Tabla("t", [texto("Producto")]), "Producto,Parte\nM1,A", ignora="Parte") == ([("M1",)], [])


# ------------------------------------------------ encabezados, unidades y otras tablas

@pytest.mark.parametrize("t, x, clave", [
    (T, "Tarima;Peso\nUnidad;lb\nT1;5", "renglon_unidades"), (TF, "Tarima;Peso;Fecha\n;kg;dd/mm/aaaa\nT1;5;", "renglon_unidades"),
    (T, "Tarima;Peso\nT1;5\nTarima;Peso (lb)\nT2;5", "otra_tabla"), (TF, "Tarima;Peso;Fecha\nT1;5;\nT2;5;\nParte;Piezas;\nP1;40;", "otra_tabla"),
    (TF, "Tarima;Peso;Fecha (aaaa-dd-mm)\nT1;5;2026-10-12", "otro_orden"), (Tabla("t", [texto("M"), numero("P", MW)]), "M;P (MW)\na;5", "otra_unidad"),
    (T, "Pesadas de hoy\n\nTarima;Peso\nT1;5", "encabezado_abajo")])
def test_detiene_la_carga(t, x, clave):
    l = t.leer(x)
    assert l.detenida and l.rechazos[0].clave == clave


def test_una_palabra_en_el_primer_renglon_solo_tira_ese():
    assert ve(TN, "Tarima;Peso;Nota\nA;tres;\nB;5;") == ([("B", 5, None)], ["no_numero"])
    assert ve(Tabla("t", [texto("M"), numero("P", MW)]), "M;P (mW)\na;5") == ([("a", 5)], [])


def test_declaraciones_mal_hechas():
    with pytest.raises(TypeError, match="con la coma"):
        class K(Unidad):
            nombre, nombres = "kg", ("kilos")  # type: ignore[assignment]
    for k in ({"orden": "mdy"}, {"orden": "MDA"}, {"decimal": "coma"}):
        with pytest.raises(ValueError):
            T.leer("Tarima;Peso\nT1;5", **k)
    with pytest.raises(TypeError, match="mezcla"):
        T.leer([["Tarima", "Peso"], "T1;5"])
    with pytest.raises(TypeError, match="NoneType"):
        T.leer(None)


def test_viene_en_una_unidad_entera():
    t = Tabla("t", [texto("P"), numero("Hay", Pz, viene_en=Conversion(Caja, Pz, 12))])
    assert ve(t, "P;Hay\na;2.5\nb;2") == ([("b", 24)], ["no_entera"])


def test_pandas():
    assert ve(TN, [["Tarima", "Peso", "Nota"], ["T1", 5.0, float("nan")], ["T2", float("nan"), "x"]]) == ([("T1", 5, None)], ["vacia"])


# ------------------------------------------------ repetidas y letras

def test_repetidas_escritas_distinto():
    assert ve(T, "Tarima;Peso\nA1;5\nА1;6")[1] == ["repetida"] * 2
    assert ve(T, "Tarima;Peso\nA1;5\nA\u200b1;6")[1] == ["repetida", "invisibles", "repetida"]
    assert ve(T, 'Tarima;Peso\nT1;5\n"T1;6')[1] == ["repetida", "comillas"]
    t = Tabla("t", [texto("T"), fecha("F"), numero("N", Kg)], unica_con=("T", "F"))
    assert ve(t, "T;F;N\na;2026-12-21;5\na;21-dic-2026;6")[1] == ["repetida"] * 2
    t = Tabla("t", [texto("T"), texto("U", vacia=True), numero("N", Kg)], unica_con=("T", "U"))
    assert ve(t, "T;U;N\na;;5\na;;6\na;x;6") == ([("a", "x", 6)], ["repetida"] * 2)
    assert misma_clave("10µF") != misma_clave("10mF")


@pytest.mark.parametrize("t, clave", [("MÃœLLER", "letras"), ("CAÃ±A", "letras"), ("#Error", "excel"), ("#Eliminado", "excel"), ("#¡CAMPO!", "excel"), ("#12", None), ("MÜLLER", None), ("Peña", None)])
def test_letras_y_errores(t, clave):
    assert ve(T, f"Tarima;Peso\n{t};5") == (([(t, 5)], []) if clave is None else ([], [clave]))


# ------------------------------------------------ cantidades y vigencias

def test_cantidades():
    k = cantidad(5, Kg)
    for otra in (0, cantidad(5, Pz)):
        with pytest.raises(UnidadDistinta):
            k == otra
    assert k != None and 3 * k == cantidad(15, Kg) and len({k, cantidad(5, Kg)}) == 1  # noqa: E711
    with pytest.raises(UnidadDistinta, match="total"):
        sum([k, k])
    with pytest.raises(TypeError):
        Tasa(0.07, Pz, Kg)  # type: ignore[arg-type]
    assert (tasa(3, Pz, Kg) * Fraction(102, 100)).techo(cantidad(100, Kg)) == cantidad(306, Pz)
    assert medio_arriba(1.005, 2) == Fraction("1.01")
    assert [str(x) for x in (tasa(1234567, Kg, Pz), cantidad("0.0000004", Kg), cantidad(-1234.5, Kg), cantidad(Fraction(1, 3), Kg), cantidad(3, SinUnidad), cantidad(-0.5, Kg))] == [
        "1,234,567 kg/pz", "0.0000004 kg", "-1,234.5 kg", "0.333333 kg", "3", "-0.5 kg"]


def test_limites_escritos_completos():
    t = Tabla("t", [texto("T"), numero("N", Kg, entre=(0, 1_000_000))])
    assert "0 a 1000000 kg" in t.leer("T;N\na;2000000").rechazos[0].motivo


def test_vigencias():
    v = Vence(5, datetime(2026, 12, 1, 23), 7)
    assert v.al(datetime(2026, 12, 9, 8)) == Vencido(5, 1) and copy.deepcopy(v) == v == pickle.loads(pickle.dumps(v))
    assert not hasattr(Vencido(5, 1), "valor")
    with pytest.raises(TypeError, match="zona"):
        Vence(5, datetime(2026, 12, 1, tzinfo=timezone.utc), 7)


# ------------------------------------------------ las ayudas para probar

def test_recorrer_no_se_deja_enganar():
    def anda(regla, act=lambda m, e: m + e, inicio=lambda: 0, **k):
        return recorrer(inicio, act, lambda r, m: 1, regla, **k)
    def olvida(a, e, d):
        d > a
    for mal in (dict(regla=olvida), dict(regla=lambda a, e, d: 0), dict(regla=lambda a, e, d: []), dict(regla=lambda a, e, d: True, corridas=0),
                dict(regla=lambda a, e, d: True, inicio=lambda: [], act=lambda m, e: (m.append(e), m)[1])):
        with pytest.raises((TypeError, ValueError, AssertionError)):
            anda(**mal)
    anda(lambda a, e, d: d > a)


def test_ensuciar_saca_el_separador():
    import random
    salen = {c for s in range(200) for c in ensuciar(random.Random(s), ["T,P", "a,5", "b,6"])[1].split(",")}
    assert "#N/A" in salen and "a" in salen
    with pytest.raises(ValueError):
        ensuciar(random.Random(0), ["T,P"])


def _medir(tmp_path, reglas, prueba, sub="", **k):
    (tmp_path / sub).mkdir(exist_ok=True)
    (tmp_path / sub / "reglas.py").write_text(reglas)
    (tmp_path / "prueba.py").write_text(f"import sys; sys.path.insert(0, {sub or '.'!r})\nimport reglas\n{prueba}\n")
    return [e.clase for e in medir(tmp_path / sub / "reglas.py", f"{sys.executable} -B prueba.py", dice=lambda _: None, **k)]


def test_errores_mira_mas_cosas(tmp_path):
    assert _medir(tmp_path, "F = '0.5'\ndef f(x, tope=9): return x * tope\ng = lambda x: x in (1, 2)\n", "reglas.f, reglas.g") == ["número más uno"] * 2 + ["operación", "comparación"] + ["número más uno"] * 2


def test_errores_no_dice_que_si_a_nada(tmp_path):
    with pytest.raises(SystemExit, match="no hay ningún error"):
        _medir(tmp_path, "def f(x): return x\n", "reglas.f")
    with pytest.raises(SystemExit, match="no lo usan"):
        (tmp_path / "sola.py").write_text("")
        (tmp_path / "reglas.py").write_text("A = 1\n")
        medir(tmp_path / "reglas.py", f"{sys.executable} sola.py")


def test_errores_en_otra_carpeta(tmp_path):
    assert _medir(tmp_path, "def f(x): return x <= 5\n", "assert reglas.f(5) and not reglas.f(6)", sub="src", raiz=tmp_path) == []


# ------------------------------------------------ lo que `datosfirmes errores` dijo que nadie cuidaba

def test_un_encabezado_con_unidad_abajo_es_otra_tabla():
    assert ve(T, "Tarima;Peso\nT1;5\nTarima (clave);Peso (kg)\nT2;5")[1] == ["otra_tabla"]


def test_una_fecha_imposible_en_el_orden_dicho_quita_la_confianza():
    x = "Tarima;Peso;Fecha\nT1;5;{}\nT2;5;10/12/2026"
    assert ve(TF, x.format("10/21/2026"), orden="dma") == ([("T1", 5, date(2026, 10, 21))], ["ambiguo"])
    assert ve(TF, x.format("21/10/2026"), orden="mda") == ([("T1", 5, date(2026, 10, 21))], ["ambiguo"])
    assert ve(TF, x.format("21/10/2026"), orden="dma")[1] == []


def test_el_signo_de_pesos_no_se_avisa_si_la_columna_es_de_pesos():
    class Mxn(Unidad):
        nombre, nombres = "pesos", ("$",)
    t = Tabla("t", [texto("P"), numero("Precio", Mxn)])
    assert t.leer(libro(["P", "Precio"], ["a", 5], formatos={"B2": '"$"0.00'})).avisos == ()


def test_una_celda_en_varios_renglones_puede_ser_la_ultima():
    assert ve(TN, 'Tarima;Peso;Nota\nT1;5;"uno\ndos\ntres"') == ([("T1", 5, "uno dos tres")], [])
    assert TN.leer('Tarima;Peso;Nota\nT1;5;"uno\ndos"\nT2;x;').rechazos[0].renglon == 4
