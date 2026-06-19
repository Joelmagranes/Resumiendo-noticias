import os

import streamlit as st
from dotenv import load_dotenv

from src.news_fetcher import TEMAS_VALIDOS, fetch_news
from src.summarizer import summarize_top_three

# Load .env file in local development.
# In Streamlit Cloud, set GNEWS_APIKEY in the app's Secrets instead.
load_dotenv()

# If running on Streamlit Cloud, fall back to st.secrets for the API key.
if not os.getenv("GNEWS_APIKEY"):
    try:
        os.environ["GNEWS_APIKEY"] = st.secrets["GNEWS_APIKEY"]
    except (KeyError, FileNotFoundError):
        pass

if not os.getenv("OPENROUTER_APIKEY"):
    try:
        os.environ["OPENROUTER_APIKEY"] = st.secrets["OPENROUTER_APIKEY"]
    except (KeyError, FileNotFoundError):
        pass


st.set_page_config(page_title="Resumiendo Noticias", page_icon="📰", layout="wide")

st.title("Resumiendo Noticias")
st.write(
    "Ingresá un país (en español) y elegí un tema para buscar las noticias "
    "más recientes."
)

with st.form("formulario_noticias"):
    col1, col2 = st.columns(2)
    with col1:
        pais = st.text_input(
            "País",
            value="Argentina",
            placeholder="Ej: Argentina, México, Francia...",
        ).strip()
    with col2:
        tema = st.selectbox("Tema", TEMAS_VALIDOS)

    enviado = st.form_submit_button("Buscar noticias")

if enviado:
    if not pais:
        st.warning("Por favor ingresá un nombre de país.")
    else:
        with st.spinner(f"Buscando noticias de {tema} en {pais}..."):
            articulos = fetch_news(pais, tema)

        if not articulos:
            st.info(
                f"No se encontraron noticias para «{tema}» en «{pais}». "
                "Probá con otro país o tema."
            )
        else:
            st.subheader(f"Resultados — {tema} en {pais} ({len(articulos)} noticias)")

            for art in articulos:
                titulo = art.get("title", "Sin título")
                url = art.get("url", "#")
                fuente = art.get("source_name", "Fuente desconocida")
                fecha_pub = art.get("publishedAt", "")[:10]
                descripcion = art.get("description", "")

                st.markdown(f"### [{titulo}]({url})")
                st.caption(f"{fuente} — {fecha_pub}")
                if descripcion:
                    st.write(descripcion)
                st.divider()

            st.subheader("📝 Resumen de las 3 noticias más importantes")
            with st.spinner("Generando resumen con IA..."):
                resumen = summarize_top_three(articulos)
            st.write(resumen)
 