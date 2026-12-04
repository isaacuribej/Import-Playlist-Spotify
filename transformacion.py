"""Carga del CSV y transformación de datos con pandas."""
import pandas as pd

from config import (
    COLUMNAS_NUMERICAS,
    COLUMNAS_URL,
    ENCODINGS_CSV,
    ORDEN_COLUMNAS,
    RENOMBRAR_COLUMNAS,
)
from limpieza import limpiar_texto, limpiar_url


def cargar_csv(ruta, encodings=ENCODINGS_CSV):
    """Lee el CSV probando cada encoding hasta que uno no falle."""
    for encoding in encodings:
        try:
            return pd.read_csv(ruta, encoding=encoding, sep=",", quotechar='"', low_memory=False)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"No se pudo leer {ruta} con los encodings: {encodings}")


def limpiar_dataframe(df):
    """Devuelve una copia con nombres de columnas y textos limpios."""
    df = df.copy()
    df.columns = [limpiar_texto(columna) for columna in df.columns]

    columnas_texto = df.select_dtypes(include=["object", "string"]).columns
    for columna in columnas_texto:
        df[columna] = df[columna].apply(limpiar_texto)

    return df


def renombrar_columnas(df):
    return df.rename(columns=RENOMBRAR_COLUMNAS)


def limpiar_columnas_url(df):
    df = df.copy()
    for columna in COLUMNAS_URL:
        df[columna] = df[columna].apply(limpiar_url)
    return df


def convertir_tipos(df):
    """Convierte columnas a su tipo correcto (números, booleano y fechas)."""
    df = df.copy()

    for columna in COLUMNAS_NUMERICAS:
        df[columna] = pd.to_numeric(df[columna], errors="coerce")

    df["explicit"] = (
        df["explicit"]
        .astype(str)
        .str.lower()
        .map({"true": True, "false": False})
        .astype("boolean")
    )

    # format="mixed": Spotify entrega fechas parciales ("2018", "2018-05") junto a completas
    df["album_release_date"] = pd.to_datetime(
        df["album_release_date"], format="mixed", errors="coerce"
    )
    df["added_at"] = pd.to_datetime(df["added_at"], errors="coerce", utc=True)

    return df


def agregar_columnas_derivadas(df):
    """Agrega año de lanzamiento y duración en segundos y minutos."""
    df = df.copy()
    df["release_year"] = df["album_release_date"].dt.year.astype("Int64")
    df["duration_seconds"] = (df["duration_ms"] / 1000).round(0).astype("Int64")
    df["duration_minutes"] = (df["duration_ms"] / 60_000).round(2)
    return df


def seleccionar_y_ordenar_columnas(df):
    """Conserva solo las columnas de ORDEN_COLUMNAS que existan en el DataFrame."""
    columnas = [col for col in ORDEN_COLUMNAS if col in df.columns]
    return df[columnas].copy()


def ordenar_por_fecha_agregado(df):
    """Ordena de la canción más reciente a la más antigua."""
    return df.sort_values(by="added_at", ascending=False, na_position="last").reset_index(drop=True)


def _clave_sin_mayusculas(columna):
    """Clave de ordenamiento: textos en minúscula (casefold), el resto sin cambios."""
    if pd.api.types.is_string_dtype(columna):
        return columna.str.casefold()
    return columna


def ordenar_alfabeticamente(df):
    """Ordena por artista y canción, sin distinguir mayúsculas."""
    return df.sort_values(
        by=["artist_name", "track_name"],
        ascending=[True, True],
        key=_clave_sin_mayusculas,
        na_position="last",
    ).reset_index(drop=True)