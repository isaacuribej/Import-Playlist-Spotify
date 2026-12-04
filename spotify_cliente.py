"""Cliente de la API de Spotify y utilidades para preparar las canciones."""
import time

import requests
from spotipy.oauth2 import SpotifyOAuth

from config import (
    MAX_INTENTOS,
    PATRON_TRACK_URI,
    PAUSA_ENTRE_LOTES_SEG,
    SPOTIFY_API_URL,
    SPOTIFY_REDIRECT_URI,
    SPOTIFY_SCOPE,
    SPOTIFY_TOKEN_CACHE,
    TAMANO_LOTE,
    TIMEOUT_SEG,
)


def crear_auth_manager(client_id, client_secret):
    return SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=SPOTIFY_REDIRECT_URI,
        scope=SPOTIFY_SCOPE,
        cache_path=str(SPOTIFY_TOKEN_CACHE),
        open_browser=True,
    )


def extraer_uris_validos(df):
    """Devuelve los URIs de canciones válidos, únicos y en el orden del DataFrame."""
    uris = df["track_uri"].dropna().astype(str).str.strip()
    uris = uris[uris.str.match(PATRON_TRACK_URI)]
    return uris.drop_duplicates().tolist()


class ClienteSpotify:
    """Pequeño cliente de la API de Spotify con reintentos y envío por lotes."""

    def __init__(self, auth_manager):
        self.auth_manager = auth_manager

    def solicitar(self, metodo, endpoint, **kwargs):
        """Hace una petición a la API y devuelve el JSON (o {} si no hay cuerpo)."""
        url = f"{SPOTIFY_API_URL}/{endpoint}"

        for intento in range(MAX_INTENTOS):
            respuesta = requests.request(
                metodo, url, headers=self._cabeceras(), timeout=TIMEOUT_SEG, **kwargs
            )

            if respuesta.status_code == 429:
                espera = int(respuesta.headers.get("Retry-After", 5))
                print(f"Límite de uso alcanzado. Esperando {espera} segundos...")
                time.sleep(espera)
                continue

            if respuesta.status_code in (500, 502, 503, 504):
                time.sleep(2 ** intento)
                continue

            respuesta.raise_for_status()
            return respuesta.json() if respuesta.content else {}

        raise RuntimeError("Se agotaron los intentos de conexión con Spotify.")

    def _cabeceras(self):
        token = self.auth_manager.get_access_token(as_dict=False)  # Renueva si expiró
        return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    def obtener_usuario(self):
        return self.solicitar("GET", "me")

    def crear_playlist(self, nombre, descripcion, publica=False):
        datos = {
            "name": nombre,
            "description": descripcion,
            "public": publica,
            "collaborative": False,
        }
        return self.solicitar("POST", "me/playlists", json=datos)

    def agregar_canciones(self, playlist_id, uris, tamano_lote=TAMANO_LOTE):
        """Agrega las canciones por lotes. Devuelve la lista de lotes que fallaron."""
        total = len(uris)
        errores = []

        for inicio in range(0, total, tamano_lote):
            lote = uris[inicio:inicio + tamano_lote]

            try:
                self.solicitar("POST", f"playlists/{playlist_id}/items", json={"uris": lote})
                print(f"Progreso: {inicio + len(lote):,} / {total:,}")
            except Exception as error:
                errores.append({"inicio": inicio, "uris": lote, "error": str(error)})
                print(f"Error en el lote {inicio // tamano_lote + 1}: {error}")

            time.sleep(PAUSA_ENTRE_LOTES_SEG)

        return errores

    def obtener_items(self, playlist_id, limite=1):
        return self.solicitar("GET", f"playlists/{playlist_id}/items", params={"limit": limite})