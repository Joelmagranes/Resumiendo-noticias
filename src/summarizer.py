import os

import requests


URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
NOMBRE_MODELO = "deepseek/deepseek-chat"


def llamar_openrouter(mensajes: list[dict[str, str]]) -> str:
    clave_api = os.getenv("OPENROUTER_APIKEY")
    if not clave_api:
        return ""

    cabeceras = {
        "Authorization": f"Bearer {clave_api}",
        "Content-Type": "application/json",
    }
    carga_util = {
        "model": NOMBRE_MODELO,
        "messages": mensajes,
        "temperature": 0.2,
    }

    try:
        respuesta = requests.post(
            URL_OPENROUTER, headers=cabeceras, json=carga_util, timeout=30
        )
        respuesta.raise_for_status()
        datos = respuesta.json()
        return datos["choices"][0]["message"]["content"].strip()
    except (requests.RequestException, KeyError, IndexError):
        return ""


def select_top_three(articulos: list[dict]) -> list[dict]:
    """
    Select the top 3 most recently published articles.
    Articles are assumed to already be sorted by publishedAt descending
    from the GNews API (sortby=publishedAt).
    """
    # Filter out articles without a title
    validos = [a for a in articulos if a.get("title", "").strip()]
    return validos[:3]


def summarize_top_three(articulos: list[dict]) -> str:
    """
    Generates a neutral summary of the top 3 news articles.
    Expects articles to be dicts with 'title', 'description', and 'source_name'.
    """
    if not articulos:
        return "No hay artículos para resumir."

    if not os.getenv("OPENROUTER_APIKEY"):
        return (
            "Configurá OPENROUTER_APIKEY en tu archivo .env "
            "para generar el resumen neutral."
        )

    top3 = select_top_three(articulos)

    if not top3:
        return "No se encontraron artículos con contenido para resumir."

    # Build a structured prompt with the 3 articles
    lineas = []
    for i, art in enumerate(top3, start=1):
        titulo = art.get("title", "Sin título")
        descripcion = art.get("description", "")
        fuente = art.get("source_name", "Desconocida")
        url = art.get("url", "")
        lineas.append(
            f"**Noticia {i}**\n"
            f"- Título: {titulo}\n"
            f"- Descripción: {descripcion}\n"
            f"- Fuente: {fuente}\n"
            f"- URL: {url}\n"
        )

    texto_articulos = "\n".join(lineas)

    instruccion = (
        "Eres un periodista neutral. A continuación se presentan las 3 noticias "
        "más relevantes del día. Genera un resumen claro, breve y objetivo que "
        "cubra las 3 noticias. Para cada una, escribe un párrafo corto con la "
        "información clave. No agregues opiniones, no inventes datos y no uses "
        "lenguaje sensacionalista. Estructura la respuesta así:\n\n"
        "**Resumen de las 3 noticias más relevantes:**\n\n"
        "1. [Título noticia 1] - [fuente]\n   [Resumen 1]\n\n"
        "2. [Título noticia 2] - [fuente]\n   [Resumen 2]\n\n"
        "3. [Título noticia 3] - [fuente]\n   [Resumen 3]"
    )

    resumen = llamar_openrouter(
        [
            {"role": "system", "content": instruccion},
            {"role": "user", "content": texto_articulos},
        ]
    )

    return resumen or "No se pudo generar el resumen."
