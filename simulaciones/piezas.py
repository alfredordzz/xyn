"""Lo que comparten las pantallas de las simulaciones."""
import json
import re
from datetime import date
from pathlib import Path
from textwrap import dedent

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

AQUI = Path(__file__).parent
AZUL, NARANJA, GRIS, VERDE, ROJO = "#338ced", "#e76624", "#8a8a8a", "#0aac23", "#eb6263"
OPCIONES = ["Conservar", "Corregir al migrar", "Corregir después"]
dinero = lambda **k: st.column_config.NumberColumn(format="dollar", **k)


def pesos(x: float) -> str:
    return f"{'-' if x < 0 else ''}${abs(x):,.2f}"


def dibuja(fig: go.Figure, nombre: str, alto: int = 320, **mas) -> None:
    fig.update_layout(**{**dict(height=alto, margin=dict(l=0, r=10, t=10, b=0), separators=".,", hovermode="x unified", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0)), **mas})
    st.plotly_chart(fig, width="stretch", key=nombre, config={"displayModeBar": False})


def lineas(*archivos: Path) -> int:
    """Líneas con algo escrito."""
    return sum(bool(x.strip()) for a in archivos for x in a.read_text(encoding="latin-1").splitlines())


def saca(texto: str, pistas: list[str]) -> str:
    """Las líneas del código real que tienen cada pista, en orden. Si una ya no está, truena: la pantalla no debe enseñar código que no existe."""
    todas = texto.splitlines()
    return dedent("\n".join(next(x.rstrip() for x in todas if p in x) for p in pistas))


def cambia(texto: str, viejo: str, nuevo: str) -> str:
    """Resume una línea real. Truena si la línea ya cambió."""
    if viejo not in texto:
        raise ValueError(f"el código ya no dice «{viejo}»")
    return texto.replace(viejo, nuevo)


def portada(frase: str, cifras: list[tuple[str, str]], viejo: str, nuevo: str, diferencias: list[tuple[str, str, str, str]]) -> None:
    """Tres números y las diferencias principales. Cada diferencia es (título, qué cambia, código viejo, código nuevo)."""
    st.markdown(f"#### {frase}")
    for col, (cifra, que) in zip(st.columns(len(cifras)), cifras):
        col.metric(que, cifra)
    st.space("small")
    a, b = st.columns(2)
    a.caption(viejo)
    b.caption(f"{nuevo}, ya corregido")
    for titulo, que, antes, ahora in diferencias:
        st.markdown(f"**{titulo}**  \n:gray[{que}]".replace("$", "\\$"))
        a, b = st.columns(2)
        a.code(antes, language=viejo.lower(), wrap_lines=True)
        b.code(ahora, language=nuevo.lower(), wrap_lines=True)


def codigo(regla: str, viejo: tuple, nuevo: tuple) -> None:
    """Las líneas que causan la regla y, aparte, el código completo. Cada lado es (título, lenguaje, código, pistas)."""
    for col, (titulo, lenguaje, texto, pistas) in zip(st.columns(2), (viejo, nuevo)):
        with col:
            st.caption(titulo)
            clave = [linea for linea in texto.splitlines() if any(p in linea for p in pistas)]
            st.code(dedent("\n".join(clave)), language=lenguaje, wrap_lines=True)
            with st.expander("Ver completo"):
                st.code(texto, language=lenguaje, wrap_lines=True)


def pedazo(texto: str, desde: str, hasta: str) -> str:
    return re.search(rf"^{desde}.*?(?=^(?:{hasta})|\Z)", texto, re.S | re.M)[0].rstrip()


def decisiones(clave: str, empresa: str, reglas: dict[str, tuple[str, str, str]]) -> None:
    """Lo que hay que preguntarle al cliente. Se guarda en mis_decisiones_*.json, que Git ignora."""
    archivo = AQUI / f"mis_decisiones_{clave}.json"
    try:
        guardado = json.loads(archivo.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        guardado = {}
    st.write("Lo que el cliente tiene que decidir antes de apagar el sistema viejo. Escribe tu recomendación con tus palabras: **se guarda sola** en tu computadora.")
    for r, (nombre, que, quien) in reglas.items():
        antes = guardado.get(r, {})
        with st.container(border=True):
            a, b = st.columns([2, 3])
            a.markdown(f"**{nombre}**")
            a.caption(f"{que}. Decide: {quien}.")
            eleccion = b.segmented_control("Tu recomendación", OPCIONES, default=antes.get("eleccion") if antes.get("eleccion") in OPCIONES else None, key=f"{clave}-{r}-que")
            razon = b.text_area("Por qué", antes.get("razon", ""), key=f"{clave}-{r}-razon", height=68, placeholder="¿A quién afecta? ¿Qué pasa si no se hace?")
        guardado[r] = {"eleccion": eleccion, "razon": razon.strip()}
    archivo.write_text(json.dumps(guardado, ensure_ascii=False, indent=1), encoding="utf-8")
    listas = [r for r in reglas if guardado[r]["eleccion"] and guardado[r]["razon"]]
    st.progress(len(listas) / len(reglas), f"{len(listas)} de {len(reglas)} con recomendación y razón")
    carta = [f"# {empresa}: decisiones antes de migrar", "", f"{date.today():%d/%m/%Y}", ""]
    for r in listas:
        carta += [f"## {reglas[r][0]}", "", f"**Qué pasa hoy.** {reglas[r][1]}.", "", f"**Recomendación: {guardado[r]['eleccion'].lower()}.** {guardado[r]['razon']}", "", f"Decide: {reglas[r][2]}.", ""]
    faltan = [reglas[r][0] for r in reglas if r not in listas]
    if faltan:
        carta += ["## Falta por decidir", ""] + [f"- {n}" for n in faltan]
    st.download_button("Descargar la carta para el cliente", "\n".join(carta), f"decisiones_{clave}.md", "text/markdown", disabled=not listas)


def tabla(filas: list[dict], **columnas) -> None:
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch", column_config=columnas)
