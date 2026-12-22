import subprocess
import sys
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import pytest

from datosfirmes import Conversion, DelFuturo, NoEsEntera, Unidad, UnidadDistinta, Vence, Vencido, Vigente, cantidad, el_mas_nuevo, tasa, total, total_o_falta
from datosfirmes.ensayo import ReglaRota, recorrer


class Kg(Unidad):
    nombre = "kg"


class Pesos(Unidad):
    nombre = "pesos"


class Pz(Unidad):
    nombre, entera = "pz", True


class Motores(Unidad):
    nombre, entera = "motores", True


D1 = date(2026, 12, 21)


def test_no_se_mezclan_unidades():
    k, p = cantidad(5, Kg), cantidad(5, Pesos)
    for f in (lambda: k + p, lambda: k - p, lambda: k < p, lambda: k >= p, lambda: k / p, lambda: k + 5, lambda: k * k, lambda: max(k, p), lambda: sum([k, k]), lambda: tasa(2, Pesos, Kg) * p):
        with pytest.raises(TypeError):
            f()
    assert k != p and k + k == cantidad(10, Kg) and k / k == 1 and k * 3 == cantidad(15, Kg) and str(cantidad("1234.5", Kg)) == "1,234.5 kg"


def test_cuentas_exactas_y_redondeo():
    assert (cantidad(3.3, Kg) * Fraction("1.04")).valor == Fraction("3.432")
    assert total([cantidad(x, Kg) for x in (1091.9, 1067.9, 1047.4, 292.8)], Kg) == cantidad(3500, Kg)
    assert (tasa("0.95", Pesos, Kg) * cantidad(1.1, Kg)).redondear(2) == cantidad("1.05", Pesos)
    for malo in (float("nan"), float("inf"), True):
        with pytest.raises((ValueError, TypeError)):
            cantidad(malo, Kg)


def test_lo_que_se_cuenta_de_uno_en_uno():
    lleva = tasa("1.1", Pz, Motores)
    assert lleva.techo(cantidad(10, Motores)) == cantidad(11, Pz) and tasa("0.55", Pz, Motores).techo(cantidad(10, Motores)) == cantidad(6, Pz)
    assert tasa("0.5", Motores, Pz).piso(cantidad(7, Pz)) == cantidad(3, Motores)
    with pytest.raises(NoEsEntera, match="techo o piso"):
        cantidad(5, Pz) / 2


def test_lo_que_falta_no_es_cero():
    assert total_o_falta([cantidad(1, Kg), None], Kg) is None and total_o_falta([], Kg) == cantidad(0, Kg)


def test_conversion():
    class Lb(Unidad):
        nombre = "lb"
    c = Conversion(Lb, Kg, "0.45359237")
    assert c(cantidad(1000, Lb)) == cantidad("453.59237", Kg)
    with pytest.raises(UnidadDistinta):
        c(cantidad(1, Kg))


def test_un_dato_vence_justo_cuando_dice():
    v = Vence(700, D1, 7)
    assert v.al(D1) == Vigente(700, 7) and v.al(D1 + timedelta(7)) == Vigente(700, 0) and v.al(D1 + timedelta(8)) == Vencido(700, 1)
    assert v.vigente(D1 + timedelta(8)) is None and v.con_vigencia(2).vigente(D1 + timedelta(3)) is None and v.aunque_vencido() == 700
    with pytest.raises(DelFuturo):
        v.al(D1 - timedelta(1))
    # no hay manera de leerlo sin decir el día
    with pytest.raises(AttributeError):
        v.valor
    with pytest.raises(AttributeError):
        v.desde = D1 + timedelta(30)
    assert v == Vence(700, D1, 7) and hash(v) == hash(Vence(700, D1, 7))


def test_cual_manda():
    viejo, nuevo, mismo = Vence(1, D1, 7), Vence(2, D1 + timedelta(1), 7), Vence(3, D1, 7)
    assert el_mas_nuevo(nuevo, viejo) is nuevo and el_mas_nuevo(viejo, nuevo) is nuevo and el_mas_nuevo(viejo, mismo) is mismo and el_mas_nuevo(None, viejo) is viejo


MEZCLA = '''
from datetime import date
from datosfirmes import *
class Kg(Unidad):
    nombre = "kg"
class Pesos(Unidad):
    nombre = "pesos"
k, p = cantidad(1, Kg), cantidad(1, Pesos)
v = Vence(k, date(2026, 1, 1), 7)
bien = tasa(2, Pesos, Kg) * k + p
{linea}
'''


@pytest.mark.parametrize("linea, marca", [("", False), ("k + p", True), ("k < p", True), ("tasa(2, Pesos, Kg) * p", True), ("total([k, p], Kg)", True), ("v.valor", True), ("v.al(date(2026, 1, 2)) + k", True), ("v.vigente(date(2026, 1, 2)) + k", True),
                                          ("total_o_falta([k], Kg) + k", True)])
def test_mypy_lo_marca_antes_de_correr(tmp_path, linea, marca):
    f = tmp_path / "m.py"
    f.write_text(MEZCLA.format(linea=linea))
    src = Path(__file__).parent.parent / "src"
    r = subprocess.run([sys.executable, "-m", "mypy", "--strict", str(f)], capture_output=True, text=True, env={"MYPYPATH": str(src), "PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}, cwd=tmp_path)
    assert (r.returncode != 0) == marca, r.stdout


def test_recorrer_ensena_la_serie_mas_corta_y_exige_llegar_lejos():
    with pytest.raises(ReglaRota) as x:
        recorrer(lambda: 0, lambda m, e: m + e, lambda r, m: r.choice([0, 1]), lambda a, e, d: d < 3)
    assert "\n".join(str(x.value).split("\n")[1:4]) == "  1. 1\n  2. 1\n  3. 1"
    with pytest.raises(AssertionError, match="casi no prueba"):
        recorrer(lambda: 0, lambda m, e: m, lambda r, m: 0, lambda a, e, d: True, corridas=2, exige={"sube": (lambda a, e, d: d > a, 1)})
