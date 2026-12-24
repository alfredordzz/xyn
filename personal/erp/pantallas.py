"""Las pantallas del ERP.

    python -m pip install streamlit plotly
    python -m streamlit run pantallas.py

Abre con una planta inventada, para probar sin miedo. «La mía» guarda en mis_erp.db, en esta misma carpeta.
"""
import contextlib
import io
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

AQUI = Path(__file__).resolve().parent
sys.path.append(str(AQUI.parent))   # si Xyn no está instalado, sirve el de la carpeta de arriba
import xyn

MIO = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "mis_erp.db"
SECCIONES = ["Hoy", "Pedidos", "Compras", "Almacén", "Artículos", "Números", "Libro"]
AZUL, VERDE, NARANJA = "#338ced", "#00a888", "#e76624"
EJEMPLO, MIA = "Planta de ejemplo", "La mía"
estado = st.session_state


# ---------------------------------------------------------------- piezas

@st.cache_resource
def programa(codigo: str) -> dict:
    return xyn.corre(codigo, "erp.xyn")


def ejemplo() -> str:
    """Una copia nueva de la planta inventada, en un archivo temporal."""
    archivo = AQUI / "ejemplo.xyn"
    with contextlib.redirect_stdout(io.StringIO()):
        planta = xyn.corre(archivo.read_text(encoding="utf-8"), str(archivo))
    destino = Path(tempfile.mkdtemp(prefix="xyn_erp_")) / "ejemplo.db"
    copia = erp["sqlite3"].connect(destino)
    planta["e"].db.backup(copia)
    copia.close()
    planta["e"].db.close()
    return str(destino)


def q(valor: float, unidad: str):
    """Una cantidad con su unidad. Las piezas van sin decimales."""
    return xyn._en(int(valor) if float(valor).is_integer() else round(valor, 6), unidad)


def md(x) -> str:
    """Texto para la pantalla: Streamlit lee $...$ como una fórmula, y lo que escribe la gente puede traer símbolos."""
    return "".join("\\" + c if c in "\\$*_[]`<>#~|:" else c for c in str(x))


def redondo(x) -> str:
    """Pesos sin centavos ni la palabra MXN, para que quepan en grande."""
    return md(f"{x:,.0f}".removesuffix(" MXN"))


def corta(fecha: str) -> str:
    """sáb 20 mar"""
    d = date.fromisoformat(fecha)
    return f"{'lun mar mié jue vie sáb dom'.split()[d.weekday()]} {d.day} {'ene feb mar abr may jun jul ago sep oct nov dic'.split()[d.month - 1]}"


def grafica(fig, nombre: str, alto: int, orden: str = "normal") -> None:
    fig.update_layout(height=alto, margin=dict(l=8, r=16, t=40, b=8), separators=".,", showlegend=True,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, traceorder=orden))
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    st.plotly_chart(fig, width="stretch", key=nombre, config={"displayModeBar": False})


def tabla(filas: list[dict], vacia: str) -> None:
    if filas:
        st.dataframe(pd.DataFrame(filas).astype(str), hide_index=True, width="stretch")
    else:
        st.caption(vacia)


def hace(que: str, f) -> None:
    """Anota un hecho. Si una regla lo impide, dice cuál y no borra lo que se escribió."""
    if not estado.get("quien", "").strip():
        st.error("Escribe tu nombre en la barra de la izquierda: cada hecho lleva el de quien lo anota.")
        return
    try:
        folio = f(estado["quien"].strip(), estado["fecha"].isoformat())
    except (erp["NoSePuede"], xyn.ErrorXyn) as motivo:
        st.error(md(motivo))
        return
    estado["aviso"] = f"{que}. Folio {folio}."
    estado["forma"] = estado.get("forma", 0) + 1    # las formas salen limpias
    estado.pop("ir", None)
    st.rerun()


def forma(nombre: str):
    return st.form(f"{nombre}-{estado.get('forma', 0)}", border=True)


def clave(nombre: str) -> str:
    return f"{nombre}-{estado.get('forma', 0)}"


def cuanto(donde, texto: str, unidad: str, valor: float = 0.0, tope: float | None = None, **k) -> float:
    """Pide una cantidad. En piezas, solo enteros."""
    if unidad == "pz":
        return donde.number_input(f"{texto} (pz)", min_value=0, value=int(valor), max_value=None if tope is None else int(tope), step=1, **k)
    return donde.number_input(f"{texto} ({md(unidad)})", min_value=0.0, value=float(valor), max_value=None if tope is None else float(tope), step=1.0, format="%.3f", **k)


def dolar_si(donde, unidad: str, k: str):
    """La tasa, solo si la operación está en dólares."""
    if unidad == "USD":
        return donde.number_input("Pesos por dólar ese día", min_value=0.0, value=None, format="%.4f", key=clave(k), placeholder="por ejemplo 18.10")
    return None


def ir_a(seccion: str, **datos) -> None:
    """Lleva a otra sección con la forma ya llena: pestaña, folio, clave, cantidad."""
    estado["seccion"], estado["ir"] = seccion, datos
    estado["forma"] = estado.get("forma", 0) + 1


def lugar(opciones: list, dato: str, si_no: int = 0) -> int:
    """En qué lugar de la lista está lo que se pidió con ir_a."""
    valor = estado.get("ir", {}).get(dato)
    return opciones.index(valor) if valor in opciones else si_no


def pedida(clave_: str) -> float:
    """La cantidad que se pidió con ir_a, si era de este artículo."""
    ir = estado.get("ir", {})
    return ir["cantidad"].valor if ir.get("clave") == clave_ else 0


def pestanas(*nombres: str):
    pide = estado.get("ir", {}).get("pestana")
    return st.tabs(nombres, default=pide if pide in nombres else None, key=clave("pestanas"))


# ---------------------------------------------------------------- quién, cuándo y en qué empresa

st.set_page_config(page_title="ERP", layout="wide")
erp = programa((AQUI / "erp.xyn").read_text(encoding="utf-8"))
barra = st.sidebar
empresa = barra.radio("Empresa", [EJEMPLO, MIA], index=int(MIO.exists()), key="empresa")
if empresa == EJEMPLO:
    if barra.button("Empezar el ejemplo de nuevo", width="stretch"):
        estado.pop("ejemplo", None)
    if "ejemplo" not in estado or not Path(estado["ejemplo"]).exists():
        estado["ejemplo"] = ejemplo()
    archivo = estado["ejemplo"]
    barra.caption("Todo es inventado. Lo que anotes aquí se pierde al cerrar.")
else:
    archivo = str(MIO)
    barra.caption(f"Se guarda en {MIO.name}. Haz copias de ese archivo. No pongas datos de una empresa donde trabajes.")
barra.text_input("Quién anota", key="quien", placeholder="Tu nombre")
e = erp["Empresa"](archivo)
s = e.estado
hechos = list(e.hechos())
if estado.get("fecha_de") != archivo:     # el ejemplo ocurre en 2027: se sigue desde su último día
    estado["fecha_de"] = archivo
    estado["fecha"] = date.fromisoformat(max(h[1] for h in hechos)) if empresa == EJEMPLO else date.today()
barra.date_input("Fecha", key="fecha", format="DD/MM/YYYY")
hoy = estado["fecha"].isoformat()

st.title("ERP")
if "seccion" not in estado:
    estado["seccion"] = "Hoy" if s.articulos else "Artículos"
seccion = st.segmented_control("Sección", SECCIONES, key="seccion", on_change=lambda: estado.pop("ir", None), label_visibility="collapsed") or "Hoy"
if "aviso" in estado:
    st.success(md(estado.pop("aviso")))
if not s.articulos and seccion != "Artículos":
    st.info("Empieza por dar de alta lo que compras y lo que produces, en Artículos.")

PESOS = lambda x: xyn._en(x, "MXN")
saldo = lambda cuenta: s.cuentas.get(cuenta, PESOS(0))
pendientes = e.pendientes()
nombre_pedido = lambda f: f"{f} · {s.pedidos[f]['cliente']}"
nombre_compra = lambda f: f"{f} · {s.compras[f]['proveedor']}, {s.compras[f]['clave']}"


# ---------------------------------------------------------------- las secciones

def que_hacer(armar: dict, comprar: list, tarde: list) -> list[tuple]:
    """Lo que alguien tiene que hacer, de lo más urgente a lo menos: (fecha, texto, botón, sección o folio por autorizar, datos)."""
    cosas = []
    for f in e.por_autorizar():
        c = s.compras[f]
        cosas.append((hoy, f"Autorizar la compra **{md(nombre_compra(f))}** por {md(c['total'])}. La pidió {md(c['pidio'])}; la autoriza otra persona.", "Autorizar", f, {}))
    for f, c in s.compras.items():
        if c["autorizo"] and c["recibido"] < c["cantidad"] and c["llega"] <= hoy:
            cosas.append((c["llega"], f"Recibir la compra **{md(nombre_compra(f))}**, prometida para el {corta(c['llega'])}.", "Recibir", "Compras", {"pestana": "Recibir", "folio": f}))
    for f, faltan in armar.items():
        if not faltan:
            pasos, para = e.que_producir(f), s.pedidos[f]["entrega"]
            if pasos:
                k, x = pasos[0]
                va = f" Es el paso 1 de {len(pasos)}." if len(pasos) > 1 else ""
                cosas.append((para, f"Producir **{md(x)} de {md(k)}** para el pedido {md(nombre_pedido(f))}, que se entrega el {corta(para)}.{va}", "Producir", "Almacén", {"clave": k, "cantidad": x}))
            else:
                cosas.append((para, f"Embarcar el pedido **{md(nombre_pedido(f))}**: ya está en el almacén. Se entrega el {corta(para)}.", "Embarcar", "Pedidos", {"pestana": "Embarcar", "folio": f}))
    juntas: dict = {}
    for c in comprar:       # todo lo que falta de un material, en una sola compra
        x, cuando = juntas.get(c["clave"], (c["cantidad"] * 0, c["pedir"]))
        juntas[c["clave"]] = round(x + c["cantidad"], 6), min(cuando, c["pedir"])
    for k, (x, cuando) in juntas.items():
        cosas.append((cuando, f"Comprar **{md(x)} de {md(k)}**, a más tardar el {corta(cuando)}.", "Comprar", "Compras", {"pestana": "Nueva compra", "clave": k, "cantidad": x}))
    for t in tarde:
        dias = (date.fromisoformat(t["llega"]) - date.fromisoformat(t["se_ocupa"])).days
        cosas.append((t["se_ocupa"], f"Adelantar la compra **{md(nombre_compra(t['compra']))}**: {md(t['cantidad'])} llegan {dias} {'día' if dias == 1 else 'días'} tarde para el pedido {md(nombre_pedido(t['pedido']))}.", None, "", {}))
    for f, p in s.pedidos.items():
        if p["debe"] > 0:
            cosas.append(("9", f"Cobrar **{md(p['debe'])}** a {md(p['cliente'])}, pedido {f}.", "Cobrar", "Pedidos", {"pestana": "Cobrar", "folio": f}))
    for f, c in s.compras.items():
        if c["debe"] > 0:
            cosas.append(("9", f"Pagar **{md(c['debe'])}** a {md(c['proveedor'])}, compra {f}.", "Pagar", "Compras", {"pestana": "Pagar", "folio": f}))
    return sorted(cosas, key=lambda c: c[0])


def ver_cosa(i: int, cosa: tuple) -> None:
    cuando, texto, boton, donde, datos = cosa
    x, y = st.columns([4, 1], vertical_alignment="center")
    x.markdown((":red-badge[Vencido] " if cuando < hoy else ":orange-badge[Hoy] " if cuando == hoy else "") + texto)
    if boton == "Autorizar":
        if y.button(boton, key=f"cosa-{i}", width="stretch"):
            hace(f"Compra {donde} autorizada", lambda quien, fecha: e.autoriza(quien, fecha, donde))
    elif boton:
        y.button(boton, key=f"cosa-{i}", on_click=ir_a, args=(donde,), kwargs=datos, width="stretch")


def ver_hoy() -> None:
    a, b, c, d, u = st.columns(5)
    a.metric("Caja", redondo(saldo("Caja")), border=True)
    b.metric("Por cobrar", redondo(saldo("Clientes")), border=True)
    c.metric("Por pagar", redondo(0 - saldo("Proveedores")), border=True)
    d.metric("Inventario", redondo(saldo("Inventario")), border=True)
    u.metric("Utilidad", redondo(PESOS(0) + e.utilidad()), border=True, help="Ventas menos el costo de los materiales, más o menos lo que movió el dólar. Sin sueldos, renta ni impuestos.")

    datos = {f: (k, x, entrega) for f, k, x, entrega in pendientes}
    primero = [f for f in estado.get("primero", []) if f in datos]
    armar = e.que_se_puede_armar(primero + [f for f in datos if f not in primero]) if datos else {}
    comprar, tarde = e.que_comprar()

    st.subheader("Qué hacer")
    cosas = que_hacer(armar, comprar, tarde)
    pronto = (estado["fecha"] + timedelta(days=7)).isoformat()
    ya = [c for c in cosas if c[0] <= pronto]
    luego = [c for c in cosas if pronto < c[0] < "9"]
    dinero = [c for c in cosas if c[0] == "9"]
    if not ya:
        st.success("Nada urgente en los próximos siete días.")
    for i, c in enumerate(ya):
        ver_cosa(i, c)
    for titulo, grupo, base in (("Más adelante", luego, 1000), ("Cobrar y pagar", dinero, 2000)):
        if grupo:
            with st.expander(f"{titulo}: {len(grupo)}"):
                for i, c in enumerate(grupo):
                    ver_cosa(base + i, c)

    izq, der = st.columns(2, gap="large")
    with izq:
        st.subheader("Pedidos pendientes")
        if not datos:
            st.caption("No hay pedidos pendientes.")
        if len(datos) > 1:
            st.multiselect("¿Quién va primero?", list(datos), format_func=nombre_pedido, placeholder="Por fecha de entrega", key="primero",
                           help="Si no alcanza para todos, los datos no dicen qué cliente importa más. Elígelos tú, en orden.")
        for f, faltan in armar.items():
            k, x, entrega = datos[f]
            dias = (date.fromisoformat(entrega) - estado["fecha"]).days
            with st.container(border=True):
                a, b = st.columns([3, 2])
                a.markdown(f"**{md(s.pedidos[f]['cliente'])}** · {md(x)} de {md(k)}")
                b.markdown(f":red[Venció el {corta(entrega)}]" if dias < 0 else f"{corta(entrega)}, " + ("hoy" if dias == 0 else "mañana" if dias == 1 else f"en {dias} días"))
                st.caption(":green[✔ Hay material para completarlo]" if not faltan else "Le falta " + ", ".join(f"{md(x)} de {md(m)}" for m, x in faltan.items()))
        if sum(bool(x) for x in armar.values()) > 1:
            st.caption("Cada pedido incompleto se revisa como si los otros incompletos no existieran. Lo que falta para todos juntos está en la gráfica.")
    with der:
        st.subheader("Material para esos pedidos")
        ver_materiales()
        st.subheader("Próximos treinta días")
        fin = (estado["fecha"] + timedelta(days=30)).isoformat()
        agenda = [(entrega, f"Entregar {x} de {k} a {s.pedidos[f]['cliente']}") for f, (k, x, entrega) in datos.items()]
        agenda += [(c["llega"], f"Llegan {round(c['cantidad'] - c['recibido'], 6)} de {c['clave']}" + ("" if c["autorizo"] else " (sin autorizar)")) for c in s.compras.values() if c["recibido"] < c["cantidad"]]
        tabla([{"Cuándo": corta(f), "Qué": q} for f, q in sorted(agenda) if hoy <= f <= fin], "No hay entregas ni llegadas.")


def ver_materiales() -> None:
    m = e.materiales()
    if not m:
        st.caption("Los pedidos pendientes no necesitan material.")
        return
    filas = []
    for k, x in m.items():
        hay = min(x["hay"], x["hace_falta"])
        viene = min(x["viene"], x["hace_falta"] - hay)
        filas.append((k, x["hace_falta"], hay, viene, round(x["hace_falta"] - hay - viene, 6)))
    filas.sort(key=lambda f: f[2] / f[1], reverse=True)      # en la gráfica, el que está peor queda arriba
    fig = go.Figure()
    for i, (nombre, color) in enumerate((("Hay", AZUL), ("Viene en camino", VERDE), ("Falta comprar", NARANJA)), 2):
        partes = [f[i] / f[1] for f in filas]
        fig.add_bar(name=nombre, orientation="h", y=[f[0] for f in filas], x=partes, marker=dict(color=color, line=dict(width=1, color="rgba(255,255,255,.9)")),
                    text=[str(f[i]) if p >= .14 else "" for f, p in zip(filas, partes)], textposition="inside", insidetextanchor="middle", textangle=0, textfont_color="white",
                    customdata=[[str(f[i]), str(f[1])] for f in filas], hovertemplate="%{y}: %{customdata[0]} de %{customdata[1]}<extra>" + nombre + "</extra>")
    fig.update_layout(barmode="stack", bargap=.4)
    fig.update_xaxes(range=[0, 1], tickformat=".0%", tickvals=[0, .5, 1], showgrid=False)
    grafica(fig, "materiales", 80 + 42 * len(filas))
    st.caption("El 100% es todo lo que piden los pedidos pendientes.")


def ver_numeros() -> None:
    vendidos = [p for p in s.pedidos.values() if p["embarcado"] > 0]
    if not vendidos:
        st.info("Aquí salen las gráficas cuando se embarque el primer pedido.")
        return
    dias = e.historia()
    st.subheader("Caja e inventario")
    fig = go.Figure()
    fechas = [date.fromisoformat(f) for f in dias]
    for cuenta, color in (("Caja", AZUL), ("Inventario", NARANJA)):
        fig.add_scatter(name=cuenta, x=fechas, y=[c[cuenta].valor if cuenta in c else 0 for c in dias.values()], mode="lines", line=dict(color=color, width=2, shape="hv"),
                        hovertemplate="%{x|%d/%m/%Y}: $%{y:,.0f}<extra>" + cuenta + "</extra>")
    fig.update_yaxes(tickprefix="$", tickformat=",.0f", rangemode="tozero")
    fig.update_xaxes(tickformat="%d/%m", showgrid=False)
    grafica(fig, "historia", 300)

    def grupos(campo: str) -> list[tuple]:
        g: dict = {}
        for p in vendidos:
            v, c = g.get(p[campo], (0, 0))
            g[p[campo]] = v + p["vendido"].valor, c + p["costo"].valor
        return sorted(((k, v, c) for k, (v, c) in g.items()), key=lambda f: f[1])

    for donde, titulo, campo in zip(st.columns(2, gap="large"), ("Por artículo", "Por cliente"), ("clave", "cliente")):
        with donde:
            st.subheader(titulo)
            filas = grupos(campo)
            fig = go.Figure()
            for i, (nombre, color) in ((2, ("Costo de materiales", NARANJA)), (1, ("Ventas", AZUL))):
                fig.add_bar(name=nombre, orientation="h", y=[f[0] for f in filas], x=[f[i] for f in filas], marker_color=color, hovertemplate="%{y}: $%{x:,.0f}<extra>" + nombre + "</extra>")
            fig.update_layout(barmode="group", bargap=.35, bargroupgap=.08)
            fig.update_xaxes(tickprefix="$", tickformat=",.0f", nticks=5)
            grafica(fig, campo, 80 + 56 * len(filas), "reversed")
            tabla([{titulo.removeprefix("Por ").capitalize(): k, "Ventas": f"${v:,.0f}", "Queda": f"${v - c:,.0f}", "De cada peso": f"{(v - c) / v:.1%}"} for k, v, c in reversed(filas)], "")
    st.caption("«Queda» es la venta menos los materiales. Falta restarle sueldos, renta e impuestos, que este ERP no lleva.")


def ver_pedidos() -> None:
    tabla([{"Pedido": f, "Cliente": p["cliente"], "Artículo": p["clave"], "Cantidad": p["cantidad"], "Embarcado": p["embarcado"], "Precio": p["precio"], "Entrega": p["entrega"], "Debe": p["debe"]}
           for f, p in s.pedidos.items()], "Todavía no hay pedidos.")
    nuevo, embarcar, cobrar = pestanas("Nuevo pedido", "Embarcar", "Cobrar")
    with nuevo:
        if s.articulos:
            k = st.selectbox("Artículo", list(s.articulos), key=clave("ped-art"), index=len(s.articulos) - 1)
            with forma("pedido"):
                a, b, c = st.columns(3)
                cliente = a.text_input("Cliente")
                x = cuanto(b, "Cantidad", s.articulos[k]["unidad"])
                entrega = c.date_input("Entrega", estado["fecha"] + timedelta(days=30), format="DD/MM/YYYY")
                precio = a.number_input("Precio por unidad", min_value=0.0, format="%.2f")
                moneda = b.selectbox("Moneda", ["MXN", "USD"])
                if st.form_submit_button("Anotar pedido", type="primary"):
                    if not cliente.strip():
                        st.error("Falta el cliente.")
                    else:
                        hace("Pedido anotado", lambda quien, fecha: e.pedido(quien, fecha, cliente.strip(), k, q(x, s.articulos[k]["unidad"]), xyn._en(precio, moneda), entrega.isoformat()))
    with embarcar:
        if not pendientes:
            st.caption("No hay nada por embarcar.")
        else:
            f = st.selectbox("Pedido", [p[0] for p in pendientes], index=lugar([p[0] for p in pendientes], "folio"), format_func=nombre_pedido, key=clave("emb"))
            p = s.pedidos[f]
            falta, hay = next(x[2] for x in pendientes if x[0] == f), s.existencias[p["clave"]]
            st.caption(f"Faltan {md(falta)} de {md(p['clave'])}. En el almacén hay {md(hay)}.")
            with forma("embarca"):
                a, b = st.columns(2)
                x = cuanto(a, "Cantidad", falta.unidad, min(falta, hay).valor, falta.valor, key=clave(f"emb-x-{f}"))
                dolar = dolar_si(b, p["precio"].unidad, f"emb-d-{f}")
                if st.form_submit_button("Embarcar", type="primary"):
                    hace(f"Embarque del pedido {f}", lambda quien, fecha: e.embarca(quien, fecha, f, q(x, falta.unidad), dolar=dolar))
    with cobrar:
        deben = [f for f, p in s.pedidos.items() if p["debe"] > 0]
        if not deben:
            st.caption("Nadie debe nada.")
        else:
            f = st.selectbox("Pedido", deben, index=lugar(deben, "folio"), format_func=lambda f: f"{nombre_pedido(f)}, {s.pedidos[f]['debe']}", key=clave("cob"))
            with forma("cobra"):
                dolar = dolar_si(st, s.pedidos[f]["debe"].unidad, f"cob-d-{f}")
                if st.form_submit_button("Cobrar todo", type="primary"):
                    hace(f"Cobro del pedido {f}", lambda quien, fecha: e.cobra(quien, fecha, f, dolar=dolar))


def ver_compras() -> None:
    def como_va(c: dict) -> str:
        return "Por autorizar" if c["autorizo"] is None else "Completa" if c["recibido"] == c["cantidad"] else "Atrasada" if c["llega"] < hoy else "En camino"

    tabla([{"Compra": f, "Proveedor": c["proveedor"], "Artículo": c["clave"], "Cantidad": c["cantidad"], "Recibido": c["recibido"], "Precio": c["precio"], "Llega": c["llega"], "Cómo va": como_va(c), "Se debe": c["debe"]}
           for f, c in s.compras.items()], "Todavía no hay compras.")
    nueva, recibir, pagar = pestanas("Nueva compra", "Recibir", "Pagar")
    with nueva:
        se_compran = [k for k, a in s.articulos.items() if not a["receta"]]
        if se_compran:
            k = st.selectbox("Artículo", se_compran, index=lugar(se_compran, "clave"), key=clave("com-art"))
            a, b = st.columns(2)
            moneda = a.selectbox("Moneda", ["MXN", "USD"], key=clave("com-mon"))
            dolar = dolar_si(b, moneda, "com-d")
            with forma("compra"):
                a, b, c = st.columns(3)
                proveedor = a.text_input("Proveedor")
                x = cuanto(b, "Cantidad", s.articulos[k]["unidad"], pedida(k), key=clave(f"com-x-{k}"))
                precio = c.number_input("Precio por unidad", min_value=0.0, format="%.2f")
                llega = a.date_input("Llega", estado["fecha"] + timedelta(days=s.articulos[k]["dias"]), format="DD/MM/YYYY", key=clave(f"com-f-{k}"))
                if st.form_submit_button("Anotar compra", type="primary"):
                    if not proveedor.strip():
                        st.error("Falta el proveedor.")
                    else:
                        hace("Compra anotada", lambda quien, fecha: e.compra(quien, fecha, proveedor.strip(), k, q(x, s.articulos[k]["unidad"]), xyn._en(precio, moneda), llega.isoformat(), dolar=dolar))
        else:
            st.caption("No hay artículos que se compren. Los que tienen receta se producen.")
    with recibir:
        faltan = [f for f, c in s.compras.items() if c["autorizo"] and c["recibido"] < c["cantidad"]]
        if not faltan:
            st.caption("No hay nada por recibir.")
        else:
            f = st.selectbox("Compra", faltan, index=lugar(faltan, "folio"), format_func=nombre_compra, key=clave("rec"))
            c = s.compras[f]
            resta = round(c["cantidad"] - c["recibido"], 6)
            with forma("recibe"):
                a, b = st.columns(2)
                x = cuanto(a, "Cantidad que llegó", resta.unidad, resta.valor, resta.valor, key=clave(f"rec-x-{f}"))
                dolar = dolar_si(b, c["precio"].unidad, f"rec-d-{f}")
                if st.form_submit_button("Recibir", type="primary"):
                    hace(f"Recibido de la compra {f}", lambda quien, fecha: e.recibe(quien, fecha, f, q(x, resta.unidad), dolar=dolar))
    with pagar:
        debo = [f for f, c in s.compras.items() if c["debe"] > 0]
        if not debo:
            st.caption("No se debe nada.")
        else:
            f = st.selectbox("Compra", debo, index=lugar(debo, "folio"), format_func=lambda f: f"{nombre_compra(f)}, {s.compras[f]['debe']}", key=clave("pag"))
            with forma("paga"):
                dolar = dolar_si(st, s.compras[f]["debe"].unidad, f"pag-d-{f}")
                if st.form_submit_button("Pagar todo lo recibido", type="primary"):
                    hace(f"Pago de la compra {f}", lambda quien, fecha: e.paga(quien, fecha, f, dolar=dolar))


def ver_almacen() -> None:
    tabla([{"Artículo": k, "Hay": x, "Vale": s.valor[k], "Costo por unidad": PESOS(s.valor[k].valor / x.valor) if x > 0 else ""} for k, x in s.existencias.items()], "El almacén está vacío.")
    hechos_aqui = [k for k, a in s.articulos.items() if a["receta"]]
    st.subheader("Producir")
    if not hechos_aqui:
        st.caption("Ningún artículo tiene receta todavía.")
        return
    k = st.selectbox("Artículo", hechos_aqui, index=lugar(hechos_aqui, "clave"), key=clave("pro"))
    receta, u = s.articulos[k]["receta"], s.articulos[k]["unidad"]
    alcanza = max(0, min(int(s.existencias[p].valor / x.valor + 1e-9) for p, x in receta.items()))
    st.caption(f"Cada {md(u)} lleva " + ", ".join(f"{md(x)} de {md(p)}" for p, x in receta.items()) + f". Con lo que hay alcanza para {alcanza}.")
    with forma("produce"):
        x = cuanto(st, "Cantidad", u, pedida(k) or alcanza, key=clave(f"pro-x-{k}"))
        if st.form_submit_button("Producir", type="primary"):
            hace(f"Producción de {k}", lambda quien, fecha: e.produce(quien, fecha, k, q(x, u)))


def ver_articulos() -> None:
    tabla([{"Artículo": k, "Unidad": a["unidad"], "Se": "produce" if a["receta"] else "compra", "Días de entrega": a["dias"], "Receta": ", ".join(f"{x} de {p}" for p, x in a["receta"].items())}
           for k, a in s.articulos.items()], "Todavía no hay artículos. Da de alta primero los materiales y después lo que se hace con ellos.")
    st.subheader("Nuevo artículo")
    partes = st.multiselect("De qué está hecho", list(s.articulos), key=clave("art-p"), placeholder="Déjalo vacío si se compra") if s.articulos else []
    with forma("articulo"):
        a, b, c = st.columns(3)
        nombre = a.text_input("Clave", placeholder="TORNILLO")
        unidad = b.selectbox("Se cuenta en", ["pz", "kg", "m", "l"])
        dias = c.number_input("Días para tenerlo", min_value=0, step=1, help="Lo que tarda el proveedor en entregar, o la planta en producirlo.")
        receta = {p: cuanto(st, f"Cuánto lleva de {md(p)}", s.articulos[p]["unidad"], key=clave(f"art-{p}")) for p in partes}
        if st.form_submit_button("Dar de alta", type="primary"):
            if not nombre.strip():
                st.error("Falta la clave.")
            else:
                hace("Artículo dado de alta", lambda quien, fecha: e.articulo(quien, fecha, nombre.strip().upper(), unidad, {p: q(x, s.articulos[p]["unidad"]) for p, x in receta.items()}, dias))
    st.subheader("Poner dinero en la caja")
    with forma("capital"):
        monto = st.number_input("Pesos", min_value=0.0, format="%.2f", help="El capital con el que empieza la empresa.")
        if st.form_submit_button("Anotar"):
            hace("Capital anotado", lambda quien, fecha: e.capital(quien, fecha, xyn._en(monto, "MXN")))


CUENTA = {
    "articulo": lambda d: f"Alta de {d['clave']}",
    "capital": lambda d: f"Capital por {d['monto']}",
    "compra": lambda d: f"Compra a {d['proveedor']}: {d['cantidad']} de {d['clave']} a {d['precio']}",
    "autoriza": lambda d: f"Autoriza la compra {d['compra']}",
    "recibe": lambda d: f"Recibe {d['cantidad']} de la compra {d['compra']}",
    "paga": lambda d: f"Paga la compra {d['compra']}",
    "pedido": lambda d: f"Pedido de {d['cliente']}: {d['cantidad']} de {d['clave']} a {d['precio']}",
    "produce": lambda d: f"Produce {d['cantidad']} de {d['clave']}",
    "embarca": lambda d: f"Embarca {d['cantidad']} del pedido {d['pedido']}",
    "cobra": lambda d: f"Cobra el pedido {d['pedido']}",
    "cancela": lambda d: f"Cancela el folio {d['folio']}",
}


def ver_libro() -> None:
    cancelados = {d["folio"] for *_, tipo, d in hechos if tipo == "cancela"}
    tabla([{"Folio": f, "Fecha": fecha, "Quién": quien, "Qué pasó": CUENTA[tipo](d) + (" (cancelado)" if f in cancelados else "")} for f, fecha, quien, tipo, d in reversed(hechos)], "Todavía no pasa nada.")
    a, b = st.columns(2)
    with a:
        st.subheader("Cancelar un hecho")
        st.caption("Nada se borra: se anota otro hecho que lo cancela. No se puede si algo posterior depende de él.")
        vivos = [f for f, _, _, tipo, _ in hechos if tipo != "cancela" and f not in cancelados]
        if vivos:
            textos = {f: f"{f} · {CUENTA[tipo](d)}" for f, _, _, tipo, d in hechos}
            with forma("cancela"):
                f = st.selectbox("Folio", vivos[::-1], format_func=textos.get)
                if st.form_submit_button("Cancelar este hecho"):
                    hace(f"Folio {f} cancelado", lambda quien, fecha: e.cancela(quien, fecha, f))
    with b:
        st.subheader("Cuentas")
        st.caption("Lo que se debe, lo que se vendió y el capital salen negativos. Todas suman cero.")
        tabla([{"Cuenta": k, "Saldo": v} for k, v in e.balance().items()], "Sin movimientos.")


try:
    {"Hoy": ver_hoy, "Pedidos": ver_pedidos, "Compras": ver_compras, "Almacén": ver_almacen, "Artículos": ver_articulos, "Números": ver_numeros, "Libro": ver_libro}[seccion]()
finally:
    e.db.close()
