import os

import requests


URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
NOMBRE_MODELO = "deepseek/deepseek-chat"


def es_texto_espanol(texto: str) -> bool:
    en_minusculas = f" {texto.lower()} "
    acentos = any(caracter in en_minusculas for caracter in "áéíóúñ¿¡")
    palabras_comunes = sum(
        1
        for palabra in (" de ", " la ", " el ", " y ", " que ", " en ", " por ", " con ")
        if palabra in en_minusculas
    )
    return acentos or palabras_comunes >= 2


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


def translate_article(articulo: dict) -> dict:
    """Translate title and description of an article to Spanish if needed."""
    titulo = articulo.get("title", "")
    descripcion = articulo.get("description", "")

    # If title is already in Spanish, return as-is
    if not titulo.strip() or (es_texto_espanol(titulo) and es_texto_espanol(descripcion or "")):
        return articulo

    instruccion = (
        "Traduce al español el siguiente titular y descripción de noticia. "
        "Responde en formato JSON con las claves 'title' y 'description'. "
        "No agregues explicaciones ni texto adicional."
    )

    texto_a_traducir = f"Título: {titulo}\nDescripción: {descripcion or '(sin descripción)'}"

    traducido = llamar_openrouter(
        [
            {"role": "system", "content": instruccion},
            {"role": "user", "content": texto_a_traducir},
        ]
    )

    if not traducido:
        return articulo

    # Try to parse JSON response, fall back to raw text
    import json

    try:
        datos = json.loads(traducido)
        articulo["title"] = datos.get("title", titulo)
        articulo["description"] = datos.get("description", descripcion)
    except (json.JSONDecodeError, TypeError):
        # If JSON parsing fails, use the raw translated text as title
        articulo["title"] = traducido

    return articulo
