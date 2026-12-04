"""Configuración central: rutas, columnas, parámetros de Spotify y credenciales."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # Carga las variables del archivo .env en os.environ

# Archivos 
BASE_DIR = Path(__file__).resolve().parent
RUTA_CSV_ENTRADA = BASE_DIR / "liked.csv"
RUTA_CSV_SALIDA = BASE_DIR / "spotify_liked_songs_clean.csv"
RUTA_XLSX_SALIDA = BASE_DIR / "spotify_liked_songs_clean.xlsx"
ENCODINGS_CSV = ["utf-8-sig", "cp1252"]  # Se prueban en orden

#  Columnas 
RENOMBRAR_COLUMNAS = {
    "URI de la canción": "track_uri",
    "Nombre de la canción": "track_name",
    "URI(s) del artista": "artist_uri",
    "Nombre(s) del artista": "artist_name",
    "URI del álbum": "album_uri",
    "Nombre del álbum": "album_name",
    "URI(s) del artista del álbum": "album_artist_uri",
    "Nombre(s) del artista del álbum": "album_artist_name",
    "Fecha de lanzamiento del álbum": "album_release_date",
    "URL de la imagen del álbum": "album_image_url",
    "Número de disco": "disc_number",
    "Número de la canción": "track_number",
    "Duración de la canción (ms)": "duration_ms",
    "URL de vista previa de la canción": "preview_url",
    "Explícito": "explicit",
    "Popularidad": "popularity",
    "ISRC": "isrc",
    "Añadido por": "added_by",
    "Añadido en": "added_at",
}

COLUMNAS_URL = ["album_image_url", "preview_url"]
COLUMNAS_NUMERICAS = ["disc_number", "track_number", "duration_ms", "popularity"]

ORDEN_COLUMNAS = [
    "track_uri", "track_name", "artist_uri", "artist_name",
    "album_uri", "album_name", "album_artist_uri", "album_artist_name",
    "album_release_date", "release_year",
    "disc_number", "track_number",
    "duration_ms", "duration_seconds", "duration_minutes",
    "explicit", "popularity", "isrc",
    "album_image_url", "preview_url",
    "added_by", "added_at",
]

# Spotify 
SPOTIFY_API_URL = "https://api.spotify.com/v1"
SPOTIFY_REDIRECT_URI = "http://127.0.0.1:8888/callback"
SPOTIFY_SCOPE = "playlist-modify-private"
SPOTIFY_TOKEN_CACHE = BASE_DIR / ".spotify_token_cache"
PATRON_TRACK_URI = r"^spotify:track:[A-Za-z0-9]+$"

TAMANO_LOTE = 100  # Máximo de canciones por petición permitido por Spotify
PAUSA_ENTRE_LOTES_SEG = 0.2
MAX_INTENTOS = 6
TIMEOUT_SEG = 30

PLAYLIST_NOMBRE = "Radio Negra | Colección completa"
PLAYLIST_DESCRIPCION = (
    "Colección musical importada desde Spotify. "
    "Organizada alfabéticamente por artista."
)


# Credenciales (vienen del .env, nunca escritas en el código) 
def obtener_credenciales():
    """Devuelve (client_id, client_secret) o falla con un mensaje claro."""
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise EnvironmentError(
            "Faltan SPOTIFY_CLIENT_ID y/o SPOTIFY_CLIENT_SECRET en el archivo .env"
        )
    return client_id, client_secret