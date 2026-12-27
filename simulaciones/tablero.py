"""Las simulaciones de migración, en pantalla. Las empresas y todos sus datos son inventados.

    python -m pip install streamlit plotly
    python -m streamlit run tablero.py

No necesita COBOL, BASIC ni Node: compara contra lo que dejaron los programas originales en cada grabado.json.
"""
import pantalla_banco
import pantalla_refacciones
import streamlit as st
from piezas import pesos


def inicio() -> None:
    st.title("Sacar una empresa de su sistema viejo", anchor=False)
    st.write("Dos empresas inventadas, con programas viejos que sí corren. Cada una se pasó a un lenguaje moderno **sin que cambiara un byte**, y después se buscó qué errores traía el programa original.")
    e = pantalla_refacciones.datos()["empresas"]["0"]
    fichas = [
        (banco, "🏦 Banco del Cerro", "COBOL → Python", "Depósitos, retiros, traspasos, intereses y comisiones de 300 cuentas.", "32 de 32", len(pantalla_banco.banco.REGLAS),
         pesos(sum(pantalla_banco.perdido(0, pantalla_banco.TODAS))), "desaparece al mes en traspasos fallidos"),
        (refacciones, "🔧 Refacciones El Pino", "BASIC → TypeScript", "Ventas, entradas, costos y pedidos de 60 productos, en ocho semanas.", "8 de 8", len(pantalla_refacciones.FICHAS),
         pantalla_refacciones.efecto(e, "descuento_pegado")[0], "regalado en ocho semanas de descuentos pegados"),
    ]
    for col, (pagina, nombre, lenguajes, que, iguales, reglas, cifra, significa) in zip(st.columns(2), fichas):
        with col.container(border=True, height="stretch"):
            st.subheader(nombre, anchor=False)
            st.badge(lenguajes, color="blue")
            st.write(que)
            a, b = st.columns(2)
            a.metric("Archivos idénticos", iguales)
            b.metric("Reglas heredadas", reglas)
            st.metric(significa.capitalize(), cifra)
            st.page_link(pagina, label="Abrir", icon=":material/arrow_forward:")
    st.subheader("El método", anchor=False)
    pasos = [("1. Copiar igual", "La versión nueva repite hasta los errores. Si se corrige y se migra a la vez, nadie sabe si una diferencia es mejora o falla."),
             ("2. Comparar todo", "Los dos programas procesan los mismos datos y se compara cada byte de lo que escriben, también en casos de frontera."),
             ("3. Ponerle nombre", "Cada rareza del programa viejo se vuelve una regla que se puede quitar, con su costo a la vista."),
             ("4. Preguntar", "Qué se corrige y cuándo lo decide el cliente. Quien migra lleva la evidencia y una recomendación.")]
    for col, (titulo, texto) in zip(st.columns(4), pasos):
        with col.container(border=True, height="stretch"):
            st.markdown(f"**{titulo}**")
            st.caption(texto)
    st.caption("Las cifras dependen de datos inventados: sirven para ordenar los problemas, no para estimar los de una empresa real.")


st.set_page_config(page_title="Migraciones", page_icon="🗄️", layout="wide")
banco = st.Page(pantalla_banco.pantalla, title="Banco: COBOL a Python", icon="🏦", url_path="banco")
refacciones = st.Page(pantalla_refacciones.pantalla, title="Refacciones: BASIC a TypeScript", icon="🔧", url_path="refacciones")
st.navigation([st.Page(inicio, title="Inicio", icon="🏠", default=True), banco, refacciones], position="top").run()
