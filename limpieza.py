"""Funciones puras de limpieza de texto (sin pandas)."""
import re

# Detalles internos de esta limpieza: por eso viven aquí y no en config.py
MARCAS_MOJIBAKE = ["Ã", "Â", "â€", "ðŸ"]
CARACTERES_INVISIBLES = ["\ufeff", "\u200b"]


def corregir_encoding(texto):
    """Repara casos comunes de mojibake. Ejemplo: 'canciÃ³n' -> 'canción'."""
    if not isinstance(texto, str):
        return texto

    for _ in range(2):  # Hay textos con doble codificación errónea
        if not any(marca in texto for marca in MARCAS_MOJIBAKE):
            break

        corregido = _reinterpretar_como_utf8(texto)
        if corregido is None:
            break
        texto = corregido

    return texto


def _reinterpretar_como_utf8(texto):
    """Devuelve el texto reinterpretado como UTF-8, o None si no se pudo."""
    for encoding in ("latin1", "cp1252"):
        try:
            candidato = texto.encode(encoding).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
        if candidato != texto:
            return candidato
    return None


def limpiar_texto(texto):
    """Corrige el encoding, elimina caracteres invisibles y normaliza espacios."""
    if not isinstance(texto, str):
        return texto

    texto = corregir_encoding(texto)

    for caracter in CARACTERES_INVISIBLES:
        texto = texto.replace(caracter, "")

    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def limpiar_url(valor):
    """Extrae la URL de un enlace Markdown; si no lo es, devuelve el valor limpio."""
    if not isinstance(valor, str) or not valor:
        return None

    coincidencia = re.match(r"\[(.*?)\]\((https?://.*?)\)", valor)
    if coincidencia:
        return coincidencia.group(2)

    return valor.strip()