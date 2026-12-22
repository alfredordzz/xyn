import io
import random
from datetime import date, datetime
from fractions import Fraction

import openpyxl
import pytest

from datosfirmes import Conversion, NoEsEntera, Tabla, Unidad, UnidadDistinta, cantidad, fecha, misma_clave, numero, opcion, texto
from datosfirmes.ensayo import ensuciar


class Kg(Unidad):
    nombre, nombres = "kg", ("kilos",)


class Lb(Unidad):
    nombre, nombres = "lb", ("lbs", "libras")


class Pz(Unidad):
    nombre, entera = "pz", True


class Pesos(Unidad):
    nombre = "pesos"


HOY = date(2026, 12, 21)
T = Tabla("pesadas", [texto("Tarima", unica=True), numero("Peso", Kg, "Peso neto", entre=(1, 2000)), fecha("Fecha", hasta_hoy=True)])
P = Tabla("conteos", [texto("Parte", unica=True), texto("Descripción", vacia=True), numero("Hay", Pz)])


def lee(*renglones, tabla=T, **k):
    return tabla.leer(list(renglones), **({"hoy": HOY} if tabla is T else {}), **k)


def una(celda, columna="Peso", **k):
    peso, dia = (celda, "2026-12-20") if columna == "Peso" else ("700", celda)
    return lee("Tarima;Peso;Fecha", f"T-1;{peso};{dia}", **k)


@pytest.mark.parametrize("celda, vale", [("700", 700), ("812.5", 812.5), ("812,5", 812.5), ("1.234,5", 1234.5), ("1,234.5", 1234.5), ("0.125e", None), (" 700 ", 700), ("0700", 700)])
def test_numeros_de_una_sola_lectura(celda, vale):
    x = una(celda)
    assert [f.cantidad("Peso", Kg) for f in x.filas] == ([] if vale is None else [cantidad(vale, Kg)])


@pytest.mark.parametrize("celda, clave", [("1,250", "ambiguo"), ("1.250", "ambiguo"), ("0", "limites"), ("2000.01", "limites"), ("-5", "limites"), ("#N/A", "excel"), ("#¡VALOR!", "excel"), ("####", "excel"), ("NaN", "no_numero"),
                                          ("7E2", "no_numero"), ("700 kg", "no_numero"), ("$700", "no_numero"), ("٧٠٠", "no_numero"), ("", "vacia"), ("n/a", "sin_dato"), ("=B2", "excel"), ("1,23,456", "no_numero")])
def test_numeros_que_no_entran(celda, clave):
    x = una(celda)
    assert not x.filas and [(r.renglon, r.columna, r.clave) for r in x.rechazos] == [(2, "Peso", clave)]


def test_el_decimal_lo_dice_la_persona_y_el_archivo_la_puede_contradecir():
    assert una("1,250", decimal=".").filas[0].cantidad("Peso", Kg) == cantidad(1250, Kg)
    assert una("1,250", decimal=",").filas[0].cantidad("Peso", Kg) == cantidad(1.25, Kg)
    x = lee("Tarima;Peso;Fecha", "T-1;1,250;2026-12-20", "T-2;1.250,5;2026-12-20", decimal=".")
    assert [f.texto("Tarima") for f in x.filas] == ["T-2"] and x.rechazos[0].clave == "ambiguo" and x.avisos


@pytest.mark.parametrize("celda, dia", [("2026-12-05", (2026, 12, 5)), ("21/11/2026", (2026, 11, 21)), ("11/21/2026", (2026, 11, 21)), ("12.12.2026", (2026, 12, 12)), ("5 de diciembre de 2026", (2026, 12, 5)), ("5-dic-2026", (2026, 12, 5)),
                                        ("December 5, 2026", (2026, 12, 5)), ("5. Dez. 2026", (2026, 12, 5)), ("2026-12-05 00:00:00", (2026, 12, 5)), ("20261205", (2026, 12, 5))])
def test_fechas_de_una_sola_lectura(celda, dia):
    assert [f.fecha("Fecha") for f in una(celda, "Fecha").filas] == [date(*dia)]


@pytest.mark.parametrize("celda, clave", [("10/12/2026", "ambiguo"), ("3.4.2026", "ambiguo"), ("30/02/2026", "fecha"), ("21/12/26", "ano_corto"), ("21-dic-26", "ano_corto"), ("46377", "serie"), ("2026-12-22", "futura"),
                                          ("2026-12-05T03:00:00Z", "no_fecha"), ("hoy", "no_fecha"), ("1899-01-01", "fecha")])
def test_fechas_que_no_entran(celda, clave):
    assert [r.clave for r in una(celda, "Fecha").rechazos] == [clave]


def test_el_orden_de_las_fechas_lo_dice_la_persona_o_el_encabezado():
    assert una("10/11/2026", "Fecha", orden="dma").filas[0].fecha("Fecha") == date(2026, 11, 10)
    x = lee("Tarima;Peso;Fecha (mm/dd/aaaa)", "T-1;700;10/11/2026")
    assert x.filas[0].fecha("Fecha") == date(2026, 10, 11)
    assert lee("Tarima;Peso;Fecha (mm/dd/aaaa)", "T-1;700;10/11/2026", orden="dma").detenida
    # una celda que contradice a la persona: lo dudoso no entra
    x = lee("Tarima;Peso;Fecha", "T-1;700;10/11/2026", "T-2;700;11/21/2026", orden="dma")
    assert [f.texto("Tarima") for f in x.filas] == ["T-2"]


@pytest.mark.parametrize("encabezado, clave", [("Tarima;Peso (lb);Fecha", "otra_unidad"), ("Tarima;Peso toneladas;Fecha", "otra_unidad"), ("Tarima;Fecha", "falta_columna"), ("Tarima;Peso;Fecha;Moneda", "columna_desconocida"),
                                               ("Tarima;Peso;Peso neto;Fecha", "columna_doble")])
def test_un_encabezado_que_no_cuadra_detiene_todo(encabezado, clave):
    x = lee(encabezado, "T-1;700;2026-12-20;x")
    assert x.detenida and not x.filas and x.rechazos[0].clave == clave and "No se cargó nada" in x.resumen()


def test_un_archivo_vacio():
    for nada in ("", b"", [], ["", " ; ;"]):
        assert T.leer(nada, hoy=HOY).rechazos[0].clave == "vacio"


@pytest.mark.parametrize("encabezado", ["TARIMA;peso;Fecha", "Tarima;Peso (kg);Fecha", "Tarima;Peso [kilos];Fecha", "Tarima;Peso kg;Fecha", "Tarima;Peso en kg;Fecha", "\ufeffTarima; Peso neto ;Fecha"])
def test_encabezados_que_si(encabezado):
    assert len(lee(encabezado, "T-1;700;2026-12-20").filas) == 1


def test_separadores_comillas_orden_y_numero_de_renglon():
    x = T.leer('sep=,\nFecha,Peso,Tarima\n2026-12-20,"812,5","T ""1"""\n\n2026-12-20,x,T-2\n'.replace("\n", "\r\n"), hoy=HOY)
    assert [(f.renglon, f.texto("Tarima"), f.cantidad("Peso", Kg)) for f in x.filas] == [(3, 'T "1"', cantidad(812.5, Kg))] and x.renglones_fuera == (5,)


def test_celdas_de_mas_y_de_menos():
    x = lee("Tarima,Peso,Fecha", "T-1,812,5,2026-12-20", "T-2,700", "T-3,700,2026-12-20", "T-5,700,2026-12-20,,", 'T-4,"700,2026-12-20')
    assert [f.texto("Tarima") for f in x.filas] == ["T-3"] and [r.clave for r in x.rechazos] == ["celdas", "celdas", "celdas", "comillas"]


def test_un_numero_partido_por_su_coma_junto_a_una_columna_que_puede_ir_vacia():
    x = lee("Parte,Descripción,Hay", "A,1,400", "B,Tuerca,400", tabla=P)
    assert [f.texto("Parte") for f in x.filas] == ["B"] and x.rechazos[0].clave == "partida"


def test_repetidas_ninguna_entra_aunque_una_venga_mal():
    x = lee("Tarima;Peso;Fecha", "T-1;700;2026-12-20", "t–1 ;#N/A;2026-12-20", "T-2;700;2026-12-20", "T-3;700", "T-3;700;2026-12-20")
    assert [f.texto("Tarima") for f in x.filas] == ["T-2"] and {r.renglon for r in x.rechazos if r.clave == "repetida"} == {2, 3, 6}


def test_clave_de_dos_columnas():
    t = Tabla("llegadas", [texto("Pedido"), texto("Parte"), numero("Cantidad", Pz)], unica_con=("Pedido", "Parte"))
    x = t.leer(["Pedido;Parte;Cantidad", "7;A;1", "7;B;2", "07;a;3"])
    assert [f.texto("Parte") for f in x.filas] == ["B"]


def test_claves_que_excel_cambio_y_totales():
    x = lee("Parte;Descripción;Hay", "4.41E+12;;1", "2024-03-01;;1", "Total;;9", "A;01-mar;1", tabla=P)
    assert [f.texto("Parte") for f in x.filas] == ["A"] and [r.clave for r in x.rechazos] == ["clave_perdida", "clave_fecha", "total"]


def test_otra_tabla_abajo_detiene_la_carga():
    assert lee("Tarima;Peso;Fecha", "T-1;700;2026-12-20", "Tarima;Peso;Fecha", "T-2;900;2026-12-20").rechazos[0].clave == "otra_tabla"
    assert lee("Tarima;Peso;Fecha", "T-1;700;2026-12-20", "Material;Teórico;Corte", "T-2;900;2026-12-20").rechazos[0].clave == "otra_tabla"
    assert lee("Tarima;Peso;Fecha", ";lb;", "T-2;900;2026-12-20").rechazos[0].clave == "renglon_unidades"


def test_piezas_enteras():
    x = lee("Parte;Descripción;Hay", "A;;2.5", "B;;24.0", tabla=P)
    assert [f.cantidad("Hay", Pz) for f in x.filas] == [cantidad(24, Pz)] and x.rechazos[0].clave == "no_entera"
    # «1.250» en piezas delata que «1.000» eran mil
    assert not lee("Parte;Descripción;Hay", "A;;1.250", "B;;1.000", tabla=P, decimal=".").filas


def test_una_bascula_en_libras_guarda_kilos_con_limites_en_kilos():
    t = Tabla("lb", [texto("Tarima", unica=True), numero("Peso", Kg, entre=(1, 2000), viene_en=Conversion(Lb, Kg, "0.45359237"))])
    x = t.leer(["Tarima;Peso (libras)", "A;1000", "B;2.2", "C;4409.3"])
    assert [f.cantidad("Peso", Kg).valor for f in x.filas] == [Fraction("453.59237")] and [r.clave for r in x.rechazos] == ["limites", "limites"]
    assert t.leer(["Tarima;Peso (kg)", "A;1000"]).rechazos[0].clave == "otra_unidad"
    with pytest.raises(UnidadDistinta):
        numero("Peso", Pesos, viene_en=Conversion(Lb, Kg, 1))


def test_opciones_tasas_y_vacias():
    t = Tabla("tarifas", [texto("Destino", unica=True), opcion("Tipo", ["seca", "fría"]), numero("Costo", Pesos, por=Kg, vacia=True)])
    x = t.leer(["Destino;Tipo;Costo (pesos/kg)", "A;SECA;1.5", "B;fría;", "C;tibia;2"])
    assert [f.texto("Tipo") for f in x.filas] == ["seca", "fría"] and x.filas[1].tasa_o_falta("Costo", Pesos, Kg) is None
    # lo que puede faltar no se pide como si siempre estuviera, aunque hoy esté
    with pytest.raises(TypeError, match="puede venir vacía"):
        x.filas[0].tasa("Costo", Pesos, Kg)
    with pytest.raises(UnidadDistinta):
        x.filas[0].cantidad_o_falta("Costo", Pesos)
    with pytest.raises(KeyError, match="Destino, Tipo, Costo"):
        x.filas[0].texto("Destno")


def test_columnas_que_alguien_confirmo():
    x = lee("Tarima;Peso;Fecha;Comentarios", "T-1;700;2026-12-20;frágil", ignora=["comentarios"])
    assert len(x.filas) == 1


def test_bytes_de_windows_y_de_otras_codificaciones():
    b = "Parte;Descripción;Hay\nA;Rodamiento cónico;5\n"
    for cod, avisa in (("utf-8", False), ("utf-8-sig", False), ("cp1252", True), ("utf-16", False)):
        x = P.leer(b.encode(cod))
        assert x.filas[0].texto_o_falta("Descripción") == "Rodamiento cónico" and bool(x.avisos) == avisa
    assert P.leer(b.encode("utf-8").decode("cp1252").encode("utf-8")).detenida     # letras perdidas en el encabezado


def libro(*filas, hojas=1):
    w = openpyxl.Workbook()
    for f in filas:
        w.active.append(f)
    for k in range(1, hojas):
        w.create_sheet(f"H{k}")
    b = io.BytesIO()
    w.save(b)
    return b.getvalue()


def test_excel_de_verdad_trae_numeros_y_fechas_sin_duda():
    x = T.leer(libro(["Tarima", "Peso", "Fecha", None], [None] * 4, [12.0, 1250, datetime(2026, 12, 10)], ["T-2", "1,250", date(2026, 12, 20)], ["T-3", datetime(2026, 1, 5), date(2026, 12, 20)], ["T-4", True, date(2026, 12, 20)]), hoy=HOY)
    assert [(f.renglon, f.texto("Tarima"), f.cantidad("Peso", Kg), f.fecha("Fecha")) for f in x.filas] == [(3, "12", cantidad(1250, Kg), date(2026, 12, 10))]
    assert [(r.renglon, r.clave) for r in x.rechazos] == [(4, "ambiguo"), (5, "no_numero"), (6, "tipo")]


def test_excel_fechas_volteadas_formulas_y_hojas():
    # Excel en inglés convierte 10/12/2026 en 12 de octubre y deja 21/12/2026 como texto
    x = T.leer(libro(["Tarima", "Peso", "Fecha"], ["T-1", 700, datetime(2026, 10, 12)], ["T-2", 700, "21/12/2026"], ["T-3", 700, datetime(2026, 10, 25)]), hoy=HOY)
    assert [f.texto("Tarima") for f in x.filas] == ["T-2", "T-3"] and x.rechazos[0].clave == "volteada"
    x = P.leer(libro(["Parte", "Descripción", "Hay"], ["A", "=B9", 5]))
    assert x.rechazos[0].clave == "excel"      # una fórmula sin calcular no es una celda vacía
    b = libro(["Parte", "Descripción", "Hay"], ["A", "x", 5], hojas=2)
    assert P.leer(b).rechazos[0].clave == "hoja" and len(P.leer(b, hoja="Sheet").filas) == 1


def test_hoy_se_pide_si_hace_falta():
    with pytest.raises(TypeError, match="hoy="):
        T.leer(["Tarima;Peso;Fecha"])


def test_misma_clave():
    assert misma_clave("PC-9") == misma_clave(" pc–9") and misma_clave("007") == misma_clave("7.0") and misma_clave("A1") != misma_clave("A-1") and misma_clave("7.5") != misma_clave("7")


def test_nada_dudoso_entra_y_nada_se_pierde_en_miles_de_archivos_sucios():
    r = random.Random(1)
    base = ["Tarima;Peso;Fecha"] + [f"T-{i};{100 + i}.5;2026-12-{i + 1:02d}" for i in range(1, 9)]
    vistos = set()
    for _ in range(3000):
        ls = ensuciar(r, base)
        x = T.leer(ls, hoy=HOY)
        vistos |= {q.clave for q in x.rechazos}
        for f in x.filas:
            # lo que entra dice lo mismo que su renglón, leído aparte
            t, p, d = ls[f.renglon - 1].split(";")
            assert f.texto("Tarima") == " ".join(t.split()) and 1 <= f.cantidad("Peso", Kg).valor <= 2000 and f.fecha("Fecha") <= HOY
            assert abs(float(f.cantidad("Peso", Kg).valor) - float(p.replace(".", "").replace(",", ".") if "," in p else p)) < 1e-9
        if not x.detenida:
            # cada renglón con algo entra o se dice por qué no
            assert {f.renglon for f in x.filas} | set(x.renglones_fuera) == {i for i, l in enumerate(ls, 1) if i > 1 and l.strip("; ")}
            assert not {f.renglon for f in x.filas} & set(x.renglones_fuera)
    assert {"ambiguo", "repetida", "celdas", "limites", "excel", "futura", "vacia"} <= vistos


def test_la_fraccion_no_entra_a_lo_que_se_cuenta():
    with pytest.raises(NoEsEntera):
        cantidad(2.5, Pz)
