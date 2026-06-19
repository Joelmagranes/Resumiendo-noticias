import os

import requests


URL_GNEWS = "https://gnews.io/api/v4/search"
# Topic keywords for GNews queries — kept in Spanish because we use lang=es.
TEMA_A_QUERY = {
    "Política": "política",
    "Deportes": "deportes",
    "Economía": "economía",
    "Tecnología": "tecnología",
    "Ciencia": "ciencia",
    "Cultura": "cultura",
}

TEMAS_VALIDOS = list(TEMA_A_QUERY.keys())


def fetch_news(pais: str, tema: str, max_resultados: int = 10) -> list[dict]:
    """
    Fetch news from GNews API by searching for a country + topic (in English).

    Args:
        pais: Country name in Spanish (e.g. 'Argentina', 'México').
              Proper nouns like these are understood by GNews as-is.
        tema: News topic in Spanish (e.g. 'Deportes', 'Política').
        max_resultados: Maximum number of articles to return (max 100).

    Returns:
        List of article dicts with keys:
        title, description, url, publishedAt, source_name.
        Returns empty list on any error or if no results.
    """
    clave_api = os.getenv("GNEWS_APIKEY")
    if not clave_api:
        return []

    keyword = TEMA_A_QUERY.get(tema, "")
    if not keyword:
        return []

    # Query format: "Argentina política" — proper noun + Spanish keyword
    query = f"{pais} {keyword}"

    params = {
        "q": query,
        "lang": "es",
        "max": max_resultados,
        "sortby": "publishedAt",
        "apikey": clave_api,
    }

    try:
        respuesta = requests.get(URL_GNEWS, params=params, timeout=15)
        respuesta.raise_for_status()
        datos = respuesta.json()
    except (requests.RequestException, ValueError):
        return []

    articulos = datos.get("articles", [])
    if not articulos:
        return []

    resultados: list[dict] = []
    for art in articulos:
        resultados.append(
            {
                "title": art.get("title", ""),
                "description": art.get("description", ""),
                "url": art.get("url", ""),
                "publishedAt": art.get("publishedAt", ""),
                "source_name": (art.get("source") or {}).get("name", ""),
            }
        )

    return resultados
