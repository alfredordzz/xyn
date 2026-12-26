"""Gráficas de velas con datos de Yahoo Finance. No necesita Xyn.

    python -m pip install streamlit plotly yfinance
    python -m streamlit run velas.py --theme.base dark -- ANT

Después de los dos guiones van las acciones que quieres ver al abrir. Se pueden cambiar en la pantalla.
"""
import re
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

VERDE, ROJO, GRIS = "#0aac23", "#eb6263", "#8a8a8a"
# Lo que Yahoo deja pedir: el nombre del periodo, y sus intervalos. El primero es el que se usa al abrir
PERIODOS = {
    "1D": ("1d", ["1m", "5m", "15m"]), "5D": ("5d", ["15m", "5m", "1h"]), "1M": ("1mo", ["1h", "30m", "1d"]),
    "3M": ("3mo", ["1d", "1h"]), "6M": ("6mo", ["1d", "1wk"]), "En el año": ("ytd", ["1d", "1wk"]),
    "1A": ("1y", ["1d", "1wk"]), "5A": ("5y", ["1wk", "1d", "1mo"]), "Todo": ("max", ["1mo", "1wk"]),
}
INTERVALOS = {"1m": "1 min", "5m": "5 min", "15m": "15 min", "30m": "30 min", "1h": "1 hora", "1d": "1 día", "1wk": "1 semana", "1mo": "1 mes"}
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


# ---------------------------------------------------------------- datos

@st.cache_data(ttl=55, show_spinner="Bajando precios de Yahoo Finance...")
def baja(ticker: str, periodo: str, intervalo: str, extendido: bool = False) -> tuple[pd.DataFrame, dict]:
    import yfinance as yf
    y = yf.Ticker(ticker)
    velas = y.history(period=periodo, interval=intervalo, prepost=extendido, auto_adjust=False)
    if velas.empty:
        raise ValueError("Yahoo no dio precios. Revisa cómo se escribe la clave")
    meta = y.history_metadata or {}
    claves = ("longName", "shortName", "fullExchangeName", "currency", "regularMarketPrice", "previousClose", "chartPreviousClose")
    return velas[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"]), {k: meta.get(k) for k in claves}


def resumen(ticker: str) -> dict:
    """El último precio, el cierre anterior y, si lo hay, el precio fuera de horario."""
    dia, meta = baja(ticker, "1d", "1m")
    precio = meta["regularMarketPrice"] or float(dia["Close"].iloc[-1])
    r = {"nombre": meta["longName"] or meta["shortName"] or ticker, "bolsa": meta["fullExchangeName"] or "", "moneda": meta["currency"] or "",
         "precio": precio, "antes": meta["previousClose"] or meta["chartPreviousClose"], "hora": dia.index[-1], "fuera": None}
    try:
        largo, _ = baja(ticker, "1d", "1m", True)
        despues = largo[largo.index > dia.index[-1]]
        if len(despues):
            r["fuera"] = (float(despues["Close"].iloc[-1]), despues.index[-1])
    except Exception:
        pass   # hay mercados sin horario extendido; lo demás sí se muestra
    return r


def en_grupos(velas: pd.DataFrame, antes: float | None) -> pd.DataFrame:
    """El color compara con el cierre de la vela anterior; el relleno, con la apertura de la misma vela."""
    previo = velas["Close"].shift(1).fillna(antes if antes else velas["Open"].iloc[0])
    return velas.assign(sube=velas["Close"] >= previo, hueca=velas["Close"] >= velas["Open"])


def etiqueta(t: pd.Timestamp, intervalo: str) -> str:
    fecha = f"{t.day} {MESES[t.month - 1]}"
    return f"{fecha} {t:%H:%M}" if intervalo[-1] in "mh" else f"{fecha} {t.year}"


# ---------------------------------------------------------------- pantalla

def dibuja(velas: pd.DataFrame, base: float, en_pct: bool, intervalo: str, alto: int) -> go.Figure:
    x = [etiqueta(t, intervalo) for t in velas.index]
    eje = (lambda s: s / base - 1) if en_pct else (lambda s: s)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.82, 0.18], vertical_spacing=0.03)
    detalle = [f"<b>{e}</b><br>Abrió {v.Open:,.2f}<br>Máximo {v.High:,.2f}<br>Mínimo {v.Low:,.2f}<br>Cerró {v.Close:,.2f} ({v.Close / base - 1:+.2%})<br>Volumen {v.Volume:,.0f}"
               for e, v in zip(x, velas.itertuples())]
    for sube in (True, False):
        for hueca in (True, False):
            cual = ((velas["sube"] == sube) & (velas["hueca"] == hueca)).to_numpy()
            if not cual.any():
                continue
            g, color = velas[cual], VERDE if sube else ROJO
            estilo = dict(line=dict(color=color, width=1.2), fillcolor="rgba(0,0,0,0)" if hueca else color)
            fig.add_trace(go.Candlestick(
                x=[e for e, c in zip(x, cual) if c], open=eje(g["Open"]), high=eje(g["High"]), low=eje(g["Low"]), close=eje(g["Close"]),
                increasing=estilo, decreasing=estilo, showlegend=False, hoverinfo="text", text=[d for d, c in zip(detalle, cual) if c]), row=1, col=1)
    fig.add_trace(go.Bar(x=x, y=velas["Volume"], marker=dict(color=[VERDE if s else ROJO for s in velas["sube"]], line_width=0), opacity=0.6,
                         showlegend=False, hovertemplate="%{x}: %{y:,.0f}<extra>Volumen</extra>"), row=2, col=1)
    ultimo = float(eje(velas["Close"].iloc[-1]))
    color = VERDE if velas["Close"].iloc[-1] >= base else ROJO
    fig.add_hline(y=ultimo, line=dict(color=color, width=1, dash="dash"), row=1, col=1)
    fig.add_annotation(x=1, xref="paper", xanchor="left", y=ultimo, yref="y", text=f"{ultimo:+.2%}" if en_pct else f"{ultimo:,.2f}", showarrow=False,
                       font=dict(color="white", size=12), bgcolor="#08791a" if color == VERDE else "#b83a3b", borderpad=3)
    # categorías en lugar de fechas: así no quedan huecos de noche, fines de semana ni festivos
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=x, nticks=8, tickangle=0, showgrid=False, rangeslider_visible=False,
                     showspikes=True, spikemode="across", spikethickness=1, spikecolor=GRIS, spikedash="dot")
    fig.update_yaxes(side="right", tickformat="+.1%" if en_pct else ",.2f", gridcolor="rgba(138,138,138,.25)", zeroline=en_pct, zerolinecolor=GRIS, row=1, col=1)
    fig.update_yaxes(side="right", tickformat=".2s", nticks=3, showgrid=False, row=2, col=1)
    fig.update_layout(height=alto, margin=dict(l=0, r=70, t=10, b=0), bargap=0.25, dragmode="zoom")
    return fig


def tarjeta(ticker: str, periodo: str, intervalo: str, en_pct: bool, alto: int) -> None:
    try:
        r = resumen(ticker)
        velas, meta = baja(ticker, PERIODOS[periodo][0], intervalo)
    except Exception as e:
        st.error(f"{ticker}: {e}")
        return
    st.subheader(f"{r['nombre']} ({ticker})", anchor=False)
    izquierda, derecha = st.columns(2)
    cambio = f"{r['precio'] - r['antes']:+,.2f} ({r['precio'] / r['antes'] - 1:+.2%})" if r["antes"] else None
    izquierda.metric(f"Último, {etiqueta(r['hora'], '1m')}", f"{r['precio']:,.2f}", cambio)
    if r["fuera"]:
        fuera, hora = r["fuera"]
        derecha.metric(f"Fuera de horario, {etiqueta(hora, '1m')}", f"{fuera:,.2f}", f"{fuera - r['precio']:+,.2f} ({fuera / r['precio'] - 1:+.2%})")
    # el 0%: el cierre anterior al periodo; si Yahoo no lo da (en «Todo»), la primera apertura
    antes = r["antes"] if periodo == "1D" else meta["chartPreviousClose"]
    base = float(antes or velas["Open"].iloc[0])
    st.plotly_chart(dibuja(en_grupos(velas, antes), base, en_pct, intervalo, alto), width="stretch", key=f"velas-{ticker}",
                    config={"displaylogo": False})
    st.caption(f"{r['bolsa']}, en {r['moneda']}, hora de {velas.index[-1].tzname() or 'la bolsa'}. En el periodo: {float(velas['Close'].iloc[-1]) / base - 1:+.2%}. El 0% es {base:,.2f}.")


def principal() -> None:
    st.set_page_config(page_title="Velas", page_icon="🕯️", layout="wide")
    escrito = st.text_input("Acciones, separadas por comas", ", ".join(sys.argv[1:]) or "^GSPC", help="La clave de Yahoo. Las mexicanas llevan .MX, como WALMEX.MX")
    tickers = list(dict.fromkeys(t.upper() for t in re.split(r"[,\s]+", escrito) if t))[:6]
    a, b, c, d = st.columns([5, 2, 2, 2], vertical_alignment="bottom")
    periodo = a.segmented_control("Periodo", list(PERIODOS), default="1D") or "1D"
    intervalo = b.selectbox("Cada vela es de", PERIODOS[periodo][1], format_func=INTERVALOS.get, key=f"intervalo-{periodo}")
    en_pct = c.segmented_control("Escala", ["%", "Precio"], default="%") != "Precio"
    vivo = d.toggle("Actualizar cada minuto", value=False)

    @st.fragment(run_every=60 if vivo else None)
    def graficas() -> None:
        columnas = st.columns(min(len(tickers), 2), gap="large") if tickers else []
        for i, t in enumerate(tickers):
            with columnas[i % 2 if len(tickers) > 1 else 0]:
                tarjeta(t, periodo, intervalo, en_pct, 620 if len(tickers) == 1 else 420)

    graficas()
    st.caption("Vela hueca: cerró arriba de donde abrió. Vela llena: cerró abajo. Verde o rojo: contra el cierre de la vela anterior. "
               "Arrastra para acercarte y da doble clic para regresar. Los datos de Yahoo pueden venir con retraso.")


if __name__ == "__main__":
    principal()
