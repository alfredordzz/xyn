"""Pantalla de Clear to Build. Las reglas están en reglas.py.  streamlit run app.py"""

from datetime import date

import streamlit as st

from reglas import evaluar

ARCHIVOS = {
    "lista": "Lista de materiales",
    "inventario": "Inventario",
    "ordenes": "Órdenes",
    "llegadas": "Llegadas",
}
QUE_DICE = {
    "LISTA": "Se puede armar",
    "RECONTAR": "Alcanza si los conteos vencidos son ciertos",
    "ESPERA": "Alcanza si llega lo prometido",
    "FALTA": "No alcanza",
    "SIN_LISTA": "El producto no viene en la lista de materiales",
    "LISTA_DUDOSA": "Un renglón de su lista no entró: no se sabe qué lleva",
}

st.set_page_config(page_title="Clear to Build", layout="wide")
st.title("Clear to Build")
st.caption("Qué órdenes se pueden armar hoy con lo que hay contado.")

hoy = st.date_input("Hoy", value=date.today(), format="YYYY-MM-DD")
subidos = {}
for hueco, (nombre, titulo) in zip(st.columns(4), ARCHIVOS.items()):
    archivo = hueco.file_uploader(titulo, type=["csv", "xlsx"], key=nombre)
    if archivo is not None:
        subidos[nombre] = archivo.getvalue()

faltan = [ARCHIVOS[n] for n in ARCHIVOS if n not in subidos]
if faltan:
    st.info("Falta subir: " + ", ".join(faltan))
    st.stop()

informe = evaluar(hoy, subidos)

if informe.detenido:
    st.error("No hay resultado. " + informe.detenido)
if informe.rechazos:
    st.warning(f"No entraron {len(informe.rechazos)} renglones. Una orden que no entró no sale abajo.")
    st.dataframe(
        [{"Archivo": ARCHIVOS[r.archivo], "Renglón": r.renglon, "Por qué": r.motivo} for r in informe.rechazos],
        hide_index=True, width="stretch")
if informe.detenido:
    st.stop()

listas = sum(o.estado == "LISTA" for o in informe.ordenes)
st.subheader(f"{listas} de {len(informe.ordenes)} órdenes están listas")
st.dataframe(
    [{"Orden": o.orden, "Estado": o.estado, "Qué quiere decir": QUE_DICE[o.estado],
      "Faltan": ", ".join(f"{parte}: {piezas:,}" for parte, piezas in o.faltan.items())}
     for o in informe.ordenes],
    hide_index=True, width="stretch")
if not informe.rechazos:
    st.success("Entraron todos los renglones.")
