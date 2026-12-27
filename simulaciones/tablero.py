"""Dos migraciones, en pantalla. Las empresas y todos sus datos son inventados.

    python -m pip install streamlit plotly
    python -m streamlit run tablero.py

No necesita COBOL, BASIC ni Node: compara contra lo que dejaron los programas originales en cada grabado.json.
"""
import pantalla_banco
import pantalla_refacciones
import streamlit as st

EMPRESAS = {"Banco": (pantalla_banco, "Una cuenta"), "Refaccionaria": (pantalla_refacciones, "Un producto")}

st.set_page_config(page_title="Migraciones", page_icon="🗄️", layout="wide")
st.html("<style>.block-container{max-width:980px;padding-top:3rem}</style>")
empresa = st.segmented_control("Empresa", list(EMPRESAS), default="Banco", label_visibility="collapsed", key="empresa") or "Banco"
modulo, detalle = EMPRESAS[empresa]
modulo.principal()

st.divider()
cual = st.pills("Ver más", ["Los errores", detalle, "El código", "Decisiones"], key=f"mas-{empresa}")
if cual:
    modulo.mas(cual)
st.caption("Las empresas y sus datos son inventados. La versión nueva puede correr de las dos formas: igual que la vieja, con sus errores, o corregida. El código de esta página está resumido.")
