"""Tablero de inversiones en pesos.

    python -m pip install streamlit plotly yfinance
    python -m streamlit run tablero.py

Lee TRANSACCIONES, VENTAS e INPC de mis_compras.xyn, en esta misma carpeta, y hace las cuentas con cuentas.xyn.
"""
import ast
import os
import sys
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import xyn

AQUI = Path(__file__).parent
DATOS = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "mis_compras.xyn"
AZUL, NARANJA, GRIS, VERDE, ROJO = "#338ced", "#e76624", "#8a8a8a", "#0aac23", "#eb6263"
COLORES = [AZUL, NARANJA, "#00a888", "#d28e05", "#e24d8b", VERDE, "#9887ef", ROJO]
MERCADO = "S&P 500"
numero = st.column_config.NumberColumn


# ---------------------------------------------------------------- datos

def lee_datos(texto: str) -> dict:
    """Las listas de datos, sin correr el resto del programa."""
    arbol = ast.parse(xyn.traduce(texto))
    arbol.body = [n for n in arbol.body if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) in ("TRANSACCIONES", "VENTAS", "INPC")]
    d: dict = {"TRANSACCIONES": [], "VENTAS": [], "INPC": {}}
    exec("from datetime import date", d)
    exec(compile(arbol, str(DATOS), "exec"), d)
    return d


def cuentas(codigo: str) -> dict:
    return xyn.corre(codigo, "cuentas.xyn")


@st.cache_data(ttl=86400, show_spinner="Pidiendo el INPC al INEGI...")
def inpc_del_inegi(_token: str, codigo: str) -> dict:
    return cuentas(codigo)["inpc_del_inegi"](_token)


@st.cache_data(ttl=300, show_spinner="Bajando precios y dólar de Yahoo Finance...")
def calcula(datos: str, inpc: dict, codigo: str) -> dict:
    d = lee_datos(datos)
    return {**cuentas(codigo)["calcula"](d["TRANSACCIONES"], inpc, d["VENTAS"]), "hora": datetime.now()}


@st.cache_data(ttl=21600, show_spinner="Bajando los datos de cada empresa. Tarda unos segundos...")
def empresas(tickers: list, codigo: str) -> list:
    una = cuentas(codigo)["empresa"]
    return [una(t) for t in tickers]


@st.cache_data(ttl=1800, show_spinner="Bajando noticias...")
def noticias(ticker: str, codigo: str) -> list:
    return cuentas(codigo)["noticias"](ticker)


def token_inegi() -> str:
    try:
        return os.environ.get("INEGI_TOKEN") or st.secrets.get("INEGI_TOKEN", "")
    except Exception:
        return ""   # no hay archivo de secretos


# ---------------------------------------------------------------- piezas

def pesos(x: float | None, signo: bool = False) -> str:
    return "N/A" if x is None else f"{'-' if x < 0 else '+' if signo else ''}${abs(x):,.2f}"


def por_ciento(x: float | None) -> str:
    return "N/A" if x is None or pd.isna(x) else f"{x:+.2%}"


def dibuja(fig: go.Figure, nombre: str, alto: int = 360, margen: int = 0) -> None:
    fig.update_layout(height=alto, margin=dict(l=margen, r=margen + 10, t=margen + 10, b=margen), separators=".,")
    if fig.layout.legend.orientation is None:
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    st.plotly_chart(fig, width="stretch", key=nombre, config={"displayModeBar": False})


def barras_con_signo(datos: pd.DataFrame, columna: str, nombre: str) -> None:
    datos = datos.dropna(subset=[columna]).sort_values(columna)
    fig = go.Figure(go.Bar(
        y=datos["ticker"], x=datos[columna], orientation="h", text=datos[columna].map(por_ciento), textposition="outside", cliponaxis=False,
        marker=dict(color=[ROJO if x < 0 else VERDE for x in datos[columna]], cornerradius=4), hovertemplate="%{y}: %{x:+.2%}<extra></extra>",
    ))
    borde = max(datos[columna].abs().max() * 0.25, 0.01)
    fig.update_xaxes(tickformat=".0%", zeroline=True, zerolinecolor=GRIS, range=[min(datos[columna].min(), 0) - borde, max(datos[columna].max(), 0) + borde])
    fig.update_layout(bargap=0.4)
    dibuja(fig, nombre, 90 + 34 * len(datos))


def cien(tabla: pd.DataFrame, *columnas: str) -> pd.DataFrame:
    return tabla.assign(**{c: tabla[c].astype(float) * 100 for c in columnas})


# ---------------------------------------------------------------- secciones

def seccion_portafolio(r: dict, filas: pd.DataFrame, buenas: pd.DataFrame, color: dict) -> None:
    st.subheader("¿De dónde viene la ganancia?")
    frase = f"**{pesos(r['por_accion'], True)}** porque cambió el precio de tus acciones y **{pesos(r['por_dolar'], True)}** porque cambió el dólar."
    st.write(frase.replace("$", "\\$"))   # entre dos signos de pesos, Streamlit lo leería como fórmula
    orden = buenas.sort_values("ganancia")
    fig = go.Figure()
    for columna, nombre, c in [("por_dolar", "Por el dólar", NARANJA), ("por_accion", "Por la acción", AZUL)]:
        fig.add_bar(y=orden["ticker"], x=orden[columna], name=nombre, orientation="h", marker=dict(color=c, cornerradius=4),
                    hovertemplate="%{y}: %{x:$,.2f} MXN<extra>" + nombre + "</extra>")
    fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08, legend_traceorder="reversed")
    fig.update_xaxes(tickformat="$,.0f", title="Pesos", zeroline=True, zerolinecolor=GRIS)
    dibuja(fig, "origen", 120 + 44 * len(orden))

    izquierda, derecha = st.columns(2, gap="large")
    with izquierda:
        st.subheader("Cuánto pesa cada acción")
        p = buenas.sort_values("valor", ascending=False)
        fig = go.Figure(go.Pie(labels=p["ticker"], values=p["valor"], hole=0.55, sort=False, direction="clockwise", textinfo="label+percent", textposition="outside",
                               marker=dict(colors=[color[t] for t in p["ticker"]]), hovertemplate="%{label}: %{value:$,.2f} MXN, %{percent}<extra></extra>"))
        fig.update_layout(showlegend=False)
        dibuja(fig, "peso", 90 + 34 * max(len(p), 7), 40)
    with derecha:
        st.subheader("Ganancia de cada una, en pesos")
        barras_con_signo(buenas, "pct", "ganancia_pct")

    st.subheader("Cómo ha cambiado")
    dias = pd.DataFrame(r["dias"])
    if len(dias) > 1:
        hoy, indice = dias.iloc[-1]["Lo que valía"], dias.iloc[-1]["En el S&P 500"]
        if pd.notna(indice):
            que = "más" if hoy >= indice else "menos"
            st.write(f"Tus acciones valen **{pesos(abs(hoy - indice))} {que}** que si hubieras puesto el mismo dinero, los mismos días, en el {MERCADO}.".replace("$", "\\$"))
        fig = go.Figure()
        for columna, estilo in [("Lo que pagaste", dict(color=GRIS, shape="hv")), ("En el S&P 500", dict(color=NARANJA, dash="dot")), ("Lo que valía", dict(color=AZUL))]:
            if dias[columna].notna().any():
                fig.add_scatter(x=dias["dia"], y=dias[columna], name=columna, mode="lines", line=dict(width=2, **estilo), hovertemplate="$%{y:,.2f}")
        fig.update_layout(hovermode="x unified")
        fig.update_xaxes(tickformat="%d/%m/%y", hoverformat="%d/%m/%Y")
        fig.update_yaxes(tickprefix="$", tickformat=",.0f")
        dibuja(fig, "dias")
        st.caption("En pesos, con el dólar de cada día y sin dividendos. Solo lo que sigues teniendo. Cada escalón es una compra.")
    else:
        st.info("Todavía no hay suficientes días para la gráfica.")

    st.subheader("El precio de cada acción desde que la compraste")
    cambios = pd.DataFrame(r["rendimientos"])
    if not cambios.empty:
        hay = list(dict.fromkeys(cambios["ticker"]))
        elegidas = st.pills("Acciones", hay, selection_mode="multi", default=hay, label_visibility="collapsed")
        fig = go.Figure()
        for t in elegidas:
            c = cambios[cambios["ticker"] == t]
            linea = dict(color=GRIS, width=3, dash="dot") if t == MERCADO else dict(color=color[t], width=2)
            fig.add_scatter(x=c["dia"], y=c["cambio"], name=t, mode="lines", line=linea, hovertemplate="%{y:+.2%}")
        fig.update_layout(hovermode="x unified")
        fig.update_xaxes(tickformat="%d/%m/%y", hoverformat="%d/%m/%Y")
        fig.update_yaxes(tickformat=".0%", zeroline=True, zerolinecolor=GRIS)
        dibuja(fig, "rendimientos", 420)
        st.caption(f"En dólares, sin el efecto del tipo de cambio. Cada acción empieza en 0% el día de su primera compra; el {MERCADO}, el día de la más antigua.")

    st.subheader("Cada acción")
    tabla = cien(filas.assign(peso=filas["valor"].where(filas["motivo"] == "") / r["valor"]), "peso", "pct", "real", "volatilidad").sort_values("peso", ascending=False, na_position="last")
    columnas = {
        "ticker": "Acción", "titulos": numero("Títulos", format="%.5f"), "precio": numero("Precio (USD)", format="dollar"),
        "costo": numero("Pagaste (MXN)", format="dollar"), "valor": numero("Vale (MXN)", format="dollar"), "ganancia": numero("Ganancia (MXN)", format="dollar"),
        "pct": numero("Ganancia %", format="%.2f%%"), "real": numero("Real %", format="%.2f%%"), "peso": numero("Peso %", format="%.1f%%"),
        "dias": numero("Días", help="Desde la primera compra"), "volatilidad": numero("Volatilidad", format="%.1f%%", help="Cuánto se mueve su precio en un año típico, en dólares"),
    }
    if tabla["real"].isna().all():
        columnas.pop("real")
    st.dataframe(tabla[list(columnas)], width="stretch", hide_index=True, column_config=columnas)

    if r["vendido"]:
        st.subheader("Lo que ya vendiste")
        v = pd.DataFrame(r["vendido"])
        if v["ganancia"].notna().all():
            st.metric("Ganancia de tus ventas", pesos(v["ganancia"].sum(), True))
        st.dataframe(v, width="stretch", hide_index=True, column_config={
            "ticker": "Acción", "fecha": st.column_config.DateColumn("Fecha", format="DD/MM/YYYY"), "titulos": numero("Títulos", format="%.5f"),
            "recibido": numero("Recibiste (MXN)", format="dollar"), "costo": numero("Te costó (MXN)", format="dollar"), "ganancia": numero("Ganancia (MXN)", format="dollar")})
        st.caption("Con costo promedio. No es el cálculo de impuestos, que tiene sus propias reglas.")


def avisa(datos: list) -> pd.DataFrame:
    """Las empresas con datos. Las demás se dicen, con su motivo."""
    fuera = [f"{d['ticker']} ({d['motivo']})" for d in datos if d["motivo"]]
    if fuera:
        st.caption("No aparecen aquí: " + ", ".join(fuera) + ".")
    return pd.DataFrame([d for d in datos if not d["motivo"]])


def seccion_valuacion(datos: list) -> None:
    e = avisa(datos)
    if e.empty:
        st.info("Yahoo no dio datos de ninguna empresa. Intenta en un rato con Actualizar.")
        return
    izquierda, derecha = st.columns(2, gap="large")
    with izquierda:
        st.subheader("Distancia al precio objetivo")
        if e["distancia"].notna().any():
            barras_con_signo(e, "distancia", "distancia")
        st.caption("Qué tan lejos está el precio de hoy del promedio que esperan los analistas. Se equivocan seguido, y esto no dice si conviene comprar.")
    with derecha:
        st.subheader("Precio entre utilidad (P/E)")
        p = e.dropna(subset=["pe", "pe_futuro"], how="all").iloc[::-1]
        fig = go.Figure()
        for columna, nombre, c in [("pe_futuro", "Con la utilidad esperada", NARANJA), ("pe", "Con la de los últimos 12 meses", AZUL)]:
            fig.add_bar(y=p["ticker"], x=p[columna], name=nombre, orientation="h", marker=dict(color=c, cornerradius=4), hovertemplate="%{y}: %{x:.1f}<extra>" + nombre + "</extra>")
        fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08, legend_traceorder="reversed")
        dibuja(fig, "pe", 110 + 40 * len(p))
        st.caption("Cuántos años de utilidad pagas por la acción. Compárala con empresas de su mismo sector.")

    st.subheader("Todas las medidas")
    columnas = {
        "ticker": "Acción", "sector": "Sector", "pe": numero("P/E", format="%.1f"), "pe_futuro": numero("P/E esperado", format="%.1f"), "peg": numero("PEG", format="%.1f"),
        "margen_bruto": numero("Margen bruto", format="%.1f%%"), "margen_operativo": numero("Margen operativo", format="%.1f%%"),
        "roe": numero("ROE", format="%.1f%%", help="Utilidad entre el capital de los dueños"), "roa": numero("ROA", format="%.1f%%", help="Utilidad entre todo lo que tiene la empresa"),
        "beta": numero("Beta", format="%.2f", help="Más de 1: se mueve más que el mercado"), "dividendo": numero("Dividendo", format="%.2f%%", help="Lo que paga al año entre el precio de hoy"),
        "objetivo": numero("Precio objetivo (USD)", format="dollar"), "analistas": numero("Analistas", format="%d"),
    }
    st.dataframe(cien(e, "margen_bruto", "margen_operativo", "roe", "roa", "dividendo")[list(columnas)], width="stretch", hide_index=True, column_config=columnas)


def seccion_resultados(datos: list, peso: dict) -> None:
    e = avisa(datos)
    if e.empty:
        st.info("Yahoo no dio datos de ninguna empresa. Intenta en un rato con Actualizar.")
        return
    st.subheader("Próximos reportes trimestrales")
    vienen = sorted(((d["reporte"][0], d) for d in datos if d.get("reporte") and d["reporte"][0] >= date.today()), key=lambda x: x[0])
    for i in range(0, len(vienen), 4):
        for columna, (dia, d) in zip(st.columns(4), vienen[i:i + 4]):
            faltan = (dia - date.today()).days
            columna.metric(d["ticker"], f"{dia:%d/%m/%Y}", "hoy" if faltan == 0 else f"en {faltan} día{'s' if faltan > 1 else ''}", delta_color="off", delta_arrow="off")
            if d["utilidad_esperada"] is not None:
                columna.caption(f"Utilidad esperada por acción: {d['utilidad_esperada']:,.2f}")
    if vienen:
        st.caption("Las fechas pueden cambiar hasta que cada empresa las confirma. Ese día el precio suele moverse más de lo normal. La utilidad es el promedio de los analistas y puede venir en la moneda en que reporta la empresa.")
    else:
        st.info("Yahoo no tiene fechas próximas de reporte.")

    st.subheader("Último año reportado")
    i = e.dropna(subset=["ingresos"]).sort_values("ingresos")
    if i.empty:
        st.info("Yahoo no dio los estados de resultados.")
        return
    fig = go.Figure()
    for columna, nombre, c in [("utilidad_operativa", "Utilidad operativa", "#00a888"), ("utilidad_bruta", "Utilidad bruta", NARANJA), ("ingresos", "Ingresos", AZUL)]:
        fig.add_bar(y=i["ticker"], x=i[columna] / 1e9, name=nombre, orientation="h", marker=dict(color=c, cornerradius=4), hovertemplate="%{y}: $%{x:,.2f} mil millones<extra>" + nombre + "</extra>")
    fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.08, legend_traceorder="reversed")
    fig.update_xaxes(tickprefix="$", tickformat=",.0f", title="Miles de millones de dólares")
    dibuja(fig, "ingresos", 120 + 54 * len(i))

    tabla = cien(i.iloc[::-1], "bruto_anual", "operativo_anual", "crecimiento").assign(**{c: i[c] / 1e9 for c in ("ingresos", "utilidad_bruta", "utilidad_operativa")})
    columnas = {
        "ticker": "Acción", "periodo": st.column_config.DateColumn("Año que cerró", format="DD/MM/YYYY"), "moneda": "Reporta en",
        "ingresos": numero("Ingresos", format="$%.2f"), "utilidad_bruta": numero("Utilidad bruta", format="$%.2f"), "utilidad_operativa": numero("Utilidad operativa", format="$%.2f"),
        "bruto_anual": numero("Margen bruto", format="%.1f%%"), "operativo_anual": numero("Margen operativo", format="%.1f%%"), "crecimiento": numero("Crecimiento", format="%.1f%%", help="Ingresos contra el año anterior, en su moneda"),
    }
    st.dataframe(tabla[list(columnas)], width="stretch", hide_index=True, column_config=columnas)
    st.caption("Montos en miles de millones de dólares. Si la empresa reporta en otra moneda, se convierten con el tipo de cambio de hoy.")

    st.subheader("Tu portafolio, según cuánto pesa cada empresa")
    for columna, (clave, nombre) in zip(st.columns(3), [("bruto_anual", "Margen bruto"), ("operativo_anual", "Margen operativo"), ("crecimiento", "Crecimiento de ingresos")]):
        hay = e.dropna(subset=[clave])
        w = hay["ticker"].map(peso).fillna(0)
        columna.metric(nombre, f"{(hay[clave].astype(float) * w).sum() / w.sum():.1%}" if w.sum() else "N/A")
    st.caption("Promedio con el peso de cada empresa en tu portafolio, contando solo las que tienen el dato.")


def seccion_noticias(tickers: list, codigo: str) -> None:
    ticker = st.pills("Acción", tickers, default=tickers[0], label_visibility="collapsed") or tickers[0]
    try:
        lista = noticias(ticker, codigo)
    except Exception as e:
        st.warning(f"No se pudieron bajar las noticias de {ticker}: {e}")
        return
    if not lista:
        st.info(f"Yahoo no tiene noticias recientes de {ticker}, o cambió su formato.")
    for n in lista:
        with st.container(border=True):
            titulo = n["titulo"].replace("[", "(").replace("]", ")").replace("$", "\\$")
            st.markdown(f"**[{titulo}]({n['liga']})**" if n["liga"] else f"**{titulo}**")
            st.caption(" · ".join(x for x in (n["fuente"], n["cuando"] and f"{n['cuando'].astimezone():%d/%m/%Y %H:%M}") if x))
            if n["resumen"]:
                st.text(n["resumen"][:280] + ("…" if len(n["resumen"]) > 280 else ""))


# ---------------------------------------------------------------- pantalla

st.set_page_config(page_title="Mis inversiones en pesos", layout="wide")
arriba, boton = st.columns([5, 1], vertical_alignment="bottom")
arriba.title("Mis inversiones en pesos")
if boton.button("Actualizar", width="stretch"):
    st.cache_data.clear()

if not DATOS.exists():
    st.error(f"No encontré {DATOS.name}. Tiene que estar en la misma carpeta que tablero.py: {AQUI}")
    st.stop()
try:
    texto = DATOS.read_text(encoding="utf-8-sig")
    mios = lee_datos(texto)
except (SyntaxError, xyn.tokenize.TokenError) as e:
    st.error(f"{DATOS.name} tiene un error de escritura: {e}")
    st.stop()
if not mios["TRANSACCIONES"]:
    st.info(f"La lista TRANSACCIONES de {DATOS.name} está vacía. Agrega una compra.")
    st.stop()

codigo = (AQUI / "cuentas.xyn").read_text(encoding="utf-8-sig")
token = token_inegi()
inpc = mios["INPC"] or (inpc_del_inegi(token, codigo) if token else {})
try:
    r = calcula(texto, inpc, codigo)
except ValueError as e:
    st.error(f"Revisa {DATOS.name}: {e}")
    st.stop()
if not r["filas"]:
    st.info("Ya vendiste todas tus acciones.")
    st.stop()

filas = pd.DataFrame(r["filas"])
buenas = filas[filas["motivo"] == ""]
dolar = "N/A" if r["dolar_hoy"] is None else f"\\${r['dolar_hoy']:.2f}"
st.caption(f"Dólar: {dolar} · Datos de Yahoo Finance, {r['hora']:%d/%m/%Y %H:%M}")
for f in filas[filas["motivo"] != ""].itertuples():
    st.warning(f"{f.ticker} no entra en los totales ni en las gráficas: {f.motivo}")
if buenas.empty:
    st.error("Ninguna acción tiene todos sus datos. Revisa tu conexión y presiona Actualizar.")
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Lo que pagaste", pesos(r["costo"]))
b.metric("Lo que vale hoy", pesos(r["valor"]))
c.metric("Ganancia", pesos(r["valor"] - r["costo"], True), por_ciento(r["pct"]))
d.metric("Ganancia real, sin inflación", por_ciento(r["real"]))
if r["real"] is None:
    d.caption("El INEGI no contestó." if token and not inpc else f"{r['motivo_real'].removeprefix('ValueError: ')}. Escríbelo en {DATOS.name}.")

tickers = sorted(filas["ticker"])
color = {t: COLORES[i % len(COLORES)] for i, t in enumerate(tickers)}
# Un selector y no pestañas: así los datos de las empresas se bajan solo cuando se piden
seccion = st.segmented_control("Sección", ["Portafolio", "Valuación", "Resultados", "Noticias"], default="Portafolio", label_visibility="collapsed") or "Portafolio"
if seccion == "Portafolio":
    seccion_portafolio(r, filas, buenas, color)
elif seccion == "Valuación":
    seccion_valuacion(empresas(tickers, codigo))
elif seccion == "Resultados":
    seccion_resultados(empresas(tickers, codigo), dict(zip(buenas["ticker"], buenas["valor"])))
else:
    seccion_noticias(tickers, codigo)
st.caption("No descuenta impuestos ni dividendos. El costo incluye la comisión. Es para seguir tus inversiones, no una recomendación.")
