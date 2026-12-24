"""python prueba_pantallas.py: usa las pantallas como una persona, primero en el ejemplo y luego en una empresa vacía."""
import sys
import tempfile
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

AQUI = Path(__file__).resolve().parent


def sin_error(a):
    assert not a.exception, a.exception
    return a


def ve(a, seccion):
    return sin_error(a.segmented_control(key="seccion").set_value(seccion).run())


def busca(cosas, etiqueta):
    """El campo que se ve con esa etiqueta; si hay varios, el primero."""
    return next(c for c in cosas if c.label.startswith(etiqueta))


def aprieta(a, texto):
    return sin_error(busca(a.button, texto).click().run())


def error(a):
    return " ".join(x.value for x in a.error)


def aviso(a):
    assert not a.error, error(a)
    return a.success[0].value


with tempfile.TemporaryDirectory() as t:
    mio = Path(t) / "mis_prueba.db"
    sys.argv = ["pantallas.py", str(mio)]
    a = sin_error(AppTest.from_file(str(AQUI / "pantallas.py"), default_timeout=60).run())

    # ---------- el ejemplo ----------
    assert [m.value for m in a.metric] == ["\\$357,517", "\\$85,904", "\\$37,603", "\\$25,531", "\\$251,350"], [m.value for m in a.metric]
    hacer = " ".join(m.value for m in a.markdown)
    assert "Autorizar la compra" in hacer and "Producir **12 pz de CHASIS**" in hacer and "3 días tarde" in hacer, hacer
    aprieta(a, "Autorizar")
    assert "Escribe tu nombre" in error(a)
    a.text_input(key="quien").set_value("Luis").run()
    aprieta(a, "Autorizar")
    assert "la autoriza otra persona" in error(a)
    a.text_input(key="quien").set_value("Eva").run()
    aprieta(a, "Autorizar")
    assert "Autorizar" not in [b.label for b in a.button]

    for paso, clave in enumerate(("CHASIS", "DIABLITO")):          # el botón lleva a Almacén con el artículo y la cantidad puestos
        aprieta(a, "Producir")
        assert a.segmented_control(key="seccion").value == "Almacén"
        assert busca(a.selectbox, "Artículo").value == clave and busca(a.number_input, "Cantidad").value == 12
        aprieta(a, "Producir")
        aviso(a)
        ve(a, "Hoy")
    aprieta(a, "Embarcar")
    assert busca([s for s in a.selectbox if s.key and s.key.startswith("emb")], "Pedido").value == 127
    aprieta(a, "Embarcar")
    aviso(a)
    ve(a, "Hoy")
    busca(a.multiselect, "¿Quién").set_value([186]).run()
    sin_error(a)

    aprieta(a, "Comprar")
    tela = busca(a.selectbox, "Artículo").value
    assert busca(a.selectbox, "Artículo").value == "LAMINA" and busca(a.number_input, "Cantidad").value == 100
    busca(a.text_input, "Proveedor").set_value("Aceros $A$ SA")
    busca(a.number_input, "Precio").set_value(0.0)
    aprieta(a, "Anotar compra")
    assert "mayor que cero" in error(a) and busca(a.text_input, "Proveedor").value == "Aceros $A$ SA", "un rechazo borró lo escrito"
    busca(a.number_input, "Precio").set_value(30.0)
    aprieta(a, "Anotar compra")
    aviso(a)
    assert busca(a.text_input, "Proveedor").value == ""
    ve(a, "Hoy")
    assert "de LAMINA**, a más" not in " ".join(m.value for m in a.markdown), "ya no debe pedir LAMINA"
    ve(a, "Libro")
    assert a.dataframe[0].value.iloc[0]["Qué pasó"] == "Compra a Aceros $A$ SA: 100 kg de LAMINA a $30.00 MXN"
    aprieta(a, "Cancelar este hecho")
    assert "(cancelado)" in a.dataframe[0].value.iloc[1]["Qué pasó"]
    ve(a, "Números")
    assert list(a.dataframe[0].value["Artículo"]) == ["ESTANTE", "CARRETILLA", "DIABLITO"]
    ve(a, "Almacén")
    busca(a.number_input, "Cantidad").set_value(300)
    aprieta(a, "Producir")
    assert "no alcanza TUBO" in error(a)

    # ---------- una empresa vacía, de principio a fin ----------
    sin_error(a.radio(key="empresa").set_value("La mía").run())
    assert a.sidebar.date_input[0].value == date.today()
    for s in ("Hoy", "Pedidos", "Compras", "Almacén", "Números", "Libro", "Artículos"):
        ve(a, s)
    busca(a.text_input, "Clave").set_value("tela")
    busca(a.selectbox, "Se cuenta en").set_value("m")
    aprieta(a, "Dar de alta")
    busca(a.multiselect, "De qué").set_value(["TELA"]).run()
    busca(a.text_input, "Clave").set_value("bolsa")
    busca(a.number_input, "Cuánto lleva de TELA").set_value(0.5)
    aprieta(a, "Dar de alta")
    assert a.dataframe[0].value.iloc[1]["Receta"] == "0.5 m de TELA"
    busca(a.number_input, "Pesos").set_value(5000.0)
    aprieta(a, "Anotar")

    ve(a, "Pedidos")
    busca(a.text_input, "Cliente").set_value("Tienda")
    busca(a.number_input, "Cantidad").set_value(4)
    busca(a.number_input, "Precio").set_value(10.0)
    busca([s for s in a.selectbox], "Moneda").set_value("USD")
    aprieta(a, "Anotar pedido")
    ve(a, "Hoy")
    aprieta(a, "Comprar")
    busca(a.selectbox, "Moneda").set_value("USD").run()
    busca(a.text_input, "Proveedor").set_value("Telas")
    busca(a.number_input, "Cantidad").set_value(2000.0)
    busca(a.number_input, "Precio").set_value(2.0)
    aprieta(a, "Anotar compra")
    assert "falta decir a cuánto el dólar" in error(a)
    busca(a.number_input, "Pesos por dólar").set_value(20.0).run()
    aprieta(a, "Anotar compra")                                        # 80,000 pesos: pide autorización
    ve(a, "Hoy")
    aprieta(a, "Autorizar")
    assert "la autoriza otra persona" in error(a)
    a.text_input(key="quien").set_value("Ana").run()
    aprieta(a, "Autorizar")
    ve(a, "Compras")
    busca(a.number_input, "Cantidad que llegó").set_value(2.0)
    busca(a.number_input, "Pesos por dólar ese día").set_value(20.0)
    aprieta(a, "Recibir")
    busca([n for n in a.number_input if n.key and n.key.startswith("pag-d")], "Pesos por dólar").set_value(21.0)
    aprieta(a, "Pagar")
    ve(a, "Almacén")
    assert busca(a.number_input, "Cantidad").value == 4
    aprieta(a, "Producir")
    ve(a, "Pedidos")
    busca([n for n in a.number_input if n.key and n.key.startswith("emb-d")], "Pesos por dólar").set_value(20.0)
    aprieta(a, "Embarcar")
    busca([n for n in a.number_input if n.key and n.key.startswith("cob-d")], "Pesos por dólar").set_value(19.0)
    aprieta(a, "Cobrar")
    ve(a, "Hoy")
    # 5,000 - 4 dólares a 21 + 40 dólares a 19 = 5,676. Utilidad: 800 - 80 de tela - 4 al pagar - 40 al cobrar = 676
    assert [m.value for m in a.metric] == ["\\$5,676", "\\$0", "\\$0", "\\$0", "\\$676"], [m.value for m in a.metric]

    # ---------- se cierra, se abre, y ahí sigue ----------
    b = sin_error(AppTest.from_file(str(AQUI / "pantallas.py"), default_timeout=60).run())
    assert b.radio(key="empresa").value == "La mía" and [m.value for m in b.metric] == [m.value for m in a.metric]
print("bien: el ejemplo, una empresa de principio a fin y volver a abrirla")
