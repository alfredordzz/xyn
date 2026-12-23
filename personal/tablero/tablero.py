"""Tablero de inversiones en pesos.

    python -m pip install streamlit plotly yfinance
    streamlit run tablero.py

Lee TRANSACCIONES e INPC de mis_compras.xyn, en esta misma carpeta, y hace las cuentas con cuentas.xyn.
"""
import ast
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import xyn

AQUI = Path(__file__).parent
DATOS = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "mis_compras.xyn"
AZUL, NARANJA, GRIS = "#338ced", "#e76624", "#8a8a8a"


def lee_datos(texto: str) -> tuple[list, dict]:
    """TRANSACCIONES e INPC, sin correr el resto del programa."""
    arbol = ast.parse(xyn.traduce(texto))
    arbol.body = [n for n in arbol.body if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) in ("TRANSACCIONES", "INPC")]
    d: dict = {}
    exec("from datetime import date", d)
    exec(compile(arbol, str(DATOS), "exec"), d)
    return d.get("TRANSACCIONES", []), d.get("INPC", {})


@st.cache_data(ttl=300, show_spinner="Bajando precios y dólar de Yahoo Finance...")
def calcula(datos: str, cuentas: str) -> dict:
    compras, inpc = lee_datos(datos)
    r = xyn.corre(cuentas, "cuentas.xyn")["calcula"](compras, inpc)
    return {**r, "hora": datetime.now()}


def pesos(x: float | None, signo: bool = False) -> str:
    return "N/A" if x is None else f"{'-' if x < 0 else '+' if signo else ''}${abs(x):,.2f}"


def por_ciento(x: float | None) -> str:
    return "N/A" if x is None else f"{x:+.2%}"


def dibuja(fig: go.Figure, nombre: str, alto: int = 360) -> None:
    fig.update_layout(height=alto, margin=dict(l=0, r=10, t=10, b=0), legend=dict(orientation="h", y=1.12, x=0), separators=".,")
    st.plotly_chart(fig, width="stretch", key=nombre, config={"displayModeBar": False})


st.set_page_config(page_title="Mis inversiones en pesos", layout="wide")
arriba, boton = st.columns([5, 1], vertical_alignment="bottom")
arriba.title("Mis inversiones en pesos")
if boton.button("Actualizar", width="stretch"):
    st.cache_data.clear()

if not DATOS.exists():
    st.error(f"No encontré {DATOS.name}. Tiene que estar en la misma carpeta que tablero.py: {AQUI}")
    st.stop()
try:
    datos = DATOS.read_text(encoding="utf-8-sig")
    if not lee_datos(datos)[0]:
        st.info(f"La lista TRANSACCIONES de {DATOS.name} está vacía. Agrega una compra.")
        st.stop()
except (SyntaxError, xyn.tokenize.TokenError) as e:
    st.error(f"{DATOS.name} tiene un error de escritura: {e}")
    st.stop()

r = calcula(datos, (AQUI / "cuentas.xyn").read_text(encoding="utf-8-sig"))
filas = pd.DataFrame(r["filas"])
buenas = filas[filas["motivo"] == ""]
dolar = "N/A" if r["dolar_hoy"] is None else f"${r['dolar_hoy']:.2f}"
st.caption(f"Dólar: {dolar} · Datos de Yahoo Finance, {r['hora']:%d/%m/%Y %H:%M}")

for f in filas[filas["motivo"] != ""].itertuples():
    st.warning(f"{f.ticker} no entra en los totales ni en las gráficas: {f.motivo}")
if buenas.empty:
    st.error("Ninguna acción tiene todos sus datos. Revisa tu conexión y presiona Actualizar.")
    st.stop()

ganancia = r["valor"] - r["costo"]
a, b, c, d = st.columns(4)
a.metric("Lo que pagaste", pesos(r["costo"]))
b.metric("Lo que vale hoy", pesos(r["valor"]))
c.metric("Ganancia", pesos(ganancia, True), por_ciento(r["pct"]))
d.metric("Ganancia real, sin inflación", por_ciento(r["real"]))
if r["real"] is None:
    d.caption(f"{r['motivo_real'].removeprefix('ValueError: ')}. Escríbelo en {DATOS.name}.")

st.subheader("¿De dónde viene la ganancia?")
frase = f"**{pesos(r['por_accion'], True)}** porque cambió el precio de tus acciones y **{pesos(r['por_dolar'], True)}** porque cambió el dólar."
st.write(frase.replace("$", "\\$"))   # entre dos signos de pesos, Streamlit lo leería como fórmula
orden = buenas.sort_values("ganancia")
fig = go.Figure()
for columna, nombre, color in [("por_dolar", "Por el dólar", NARANJA), ("por_accion", "Por la acción", AZUL)]:
    fig.add_bar(y=orden["ticker"], x=orden[columna], name=nombre, orientation="h", marker=dict(color=color, cornerradius=4),
                hovertemplate="%{y}: %{x:$,.2f} MXN<extra>" + nombre + "</extra>")
fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08, legend_traceorder="reversed")
fig.update_xaxes(tickformat="$,.0f", title="Pesos", zeroline=True, zerolinecolor=GRIS)
dibuja(fig, "origen", 120 + 48 * len(orden))

st.subheader("Cómo ha cambiado")
dias = pd.DataFrame(r["dias"])
if len(dias) > 1:
    fig = go.Figure()
    fig.add_scatter(x=dias["dia"], y=dias["Lo que pagaste"], name="Lo que pagaste", line=dict(color=GRIS, width=2, shape="hv"), hovertemplate="$%{y:,.2f}")
    fig.add_scatter(x=dias["dia"], y=dias["Lo que valía"], name="Lo que valía", line=dict(color=AZUL, width=2), hovertemplate="$%{y:,.2f}")
    fig.update_layout(hovermode="x unified")
    fig.update_xaxes(tickformat="%d/%m/%y", hoverformat="%d/%m/%Y")
    fig.update_yaxes(tickprefix="$", tickformat=",.0f", rangemode="tozero")
    dibuja(fig, "dias")
    st.caption("En pesos, con el dólar de cada día. Cada escalón es una compra.")
else:
    st.info("Todavía no hay suficientes días para la gráfica.")

st.subheader("Cada acción")
tabla = filas.assign(peso=filas["valor"].where(filas["motivo"] == "") / r["valor"] * 100, pct=filas["pct"].astype(float) * 100, real=filas["real"].astype(float) * 100)
tabla = tabla.sort_values("peso", ascending=False, na_position="last")
columnas = ["ticker", "titulos", "precio", "costo", "valor", "ganancia", "por_accion", "por_dolar", "pct", "real", "peso"]
if tabla["real"].isna().all():
    columnas.remove("real")
dinero = st.column_config.NumberColumn
st.dataframe(
    tabla[columnas],
    width="stretch", hide_index=True,
    column_config={
        "ticker": "Acción", "titulos": dinero("Títulos", format="%.5f"), "precio": dinero("Precio (USD)", format="dollar"),
        "costo": dinero("Pagaste (MXN)", format="dollar"), "valor": dinero("Vale (MXN)", format="dollar"),
        "ganancia": dinero("Ganancia (MXN)", format="dollar"), "por_accion": dinero("Por la acción", format="dollar"),
        "por_dolar": dinero("Por el dólar", format="dollar"), "pct": dinero("Ganancia %", format="%.2f%%"),
        "real": dinero("Real %", format="%.2f%%"), "peso": dinero("Peso %", format="%.1f%%"),
    },
)
st.caption("No descuenta ventas, impuestos ni dividendos. El costo incluye la comisión. Es para seguir tus inversiones, no una recomendación.")
