# Radio Negra 🎵

Proyecto de extracción, limpieza, organización e importación automatizada de canciones guardadas en Spotify (*Liked Songs*), utilizando Python, Pandas y Spotify Web API.

## 1. Obtención de los datos

Para extraer las canciones guardadas en la biblioteca de Spotify se utilizó **[Exportify](https://exportify.app/)**, una herramienta gratuita y de código abierto que permite exportar playlists y canciones favoritas de Spotify a archivos CSV.

### Procedimiento

1. Acceder a [Exportify](https://exportify.app/).
2. Conectar la cuenta de Spotify mediante la autorización correspondiente.
3. Localizar la colección *Liked Songs*.
4. Exportar las canciones en formato CSV.
5. Guardar el archivo para su posterior procesamiento con Python.

El archivo exportado contiene información como identificadores URI, nombres de canciones, artistas, álbumes, fechas de lanzamiento, duración, popularidad y fecha de incorporación a favoritos.

## 2. Aplicación de Spotify Developer

Para automatizar la creación de playlists y la incorporación masiva de canciones se utilizó **Spotify Web API**.

Es necesario registrar una aplicación en el portal oficial de desarrolladores:

[Spotify Developer Dashboard](https://developer.spotify.com/dashboard/)

### Creación de la aplicación

1. Iniciar sesión con la cuenta de Spotify que utilizará la integración.
2. Seleccionar la opción para crear una nueva aplicación (*Create app*).
3. Configurar los siguientes campos:

| Campo | Configuración |
|---|---|
| App name | Radio Negra |
| App description | Automatización de creación y gestión de listas de reproducción personales mediante Spotify Web API. |
| Website | Opcional |
| Redirect URI | `http://127.0.0.1:8888/callback` |
| API/SDK | Web API |

4. Aceptar los términos y condiciones de Spotify Developer.
5. Guardar la aplicación.

### Credenciales

Una vez creada la aplicación, Spotify proporciona dos credenciales necesarias para la conexión:

- **Client ID:** identificador de la aplicación.
- **Client Secret:** clave privada de autenticación.

Estas credenciales se almacenan en el archivo `.env` y no deben publicarse ni compartirse.

```env
CLIENT_ID=tu_client_id
CLIENT_SECRET=tu_client_secret
```

Se proporciona un archivo `.env.example` como plantilla de configuración, sin credenciales reales.

### Restricciones de Development Mode

Las aplicaciones nuevas se crean inicialmente en *Development Mode*. Para utilizar la API bajo esta modalidad se deben considerar las siguientes restricciones:

- El propietario de la aplicación debe contar con una suscripción Spotify Premium activa.
- Se permite un máximo de cinco usuarios autorizados por aplicación.
- Los usuarios adicionales deben incluirse en la lista de usuarios permitidos (*User Management*).
- El acceso a la API está sujeto a las restricciones y cuotas establecidas por Spotify.

Para este proyecto, la aplicación se utiliza en modalidad de desarrollo y con una cuenta personal.

## 3. Conexión y autenticación con Spotify

La conexión con Spotify se implementa utilizando **[Spotipy](https://spotipy.readthedocs.io/)**, una biblioteca de Python que facilita la autenticación OAuth 2.0 y la interacción con Spotify Web API.

### Dependencias

Instalar las librerías necesarias:

```bash
pip install -r requirements.txt
```

La autenticación utiliza el flujo OAuth 2.0 Authorization Code, mediante el cual el usuario autoriza explícitamente a la aplicación para gestionar sus playlists.

Se configura el siguiente permiso (*scope*):

```python
SCOPE = "playlist-modify-private"
```

Este permiso permite crear y modificar playlists privadas de la cuenta autenticada.

La URI de redirección configurada en Spotipy debe coincidir exactamente con la registrada en Spotify Developer Dashboard:

```python
REDIRECT_URI = "http://127.0.0.1:8888/callback"
```

Una vez completada la autorización, Spotipy administra los tokens de acceso y renovación para mantener la sesión.

El archivo de caché de autenticación `.spotify_token_cache` se mantiene localmente y está excluido del control de versiones.

## 4. Automatización mediante Spotify Web API

La importación de canciones se realiza directamente mediante solicitudes HTTP a los endpoints oficiales de Spotify Web API.

Se utilizan principalmente dos operaciones:

### 4.1. Creación de la playlist

**Endpoint:**

```http
POST https://api.spotify.com/v1/me/playlists
```

Permite crear una playlist en la cuenta del usuario autenticado.

Se envían los siguientes parámetros:

```json
{
    "name": "Radio Negra | Colección completa",
    "description": "Colección musical importada desde Spotify Liked Songs. Organizada alfabéticamente por artista.",
    "public": false,
    "collaborative": false
}
```

La respuesta proporciona el identificador de la playlist (`playlist_id`), necesario para incorporar las canciones posteriormente.

### 4.2. Incorporación masiva de canciones

**Endpoint:**

```http
POST https://api.spotify.com/v1/playlists/{playlist_id}/items
```

Este endpoint permite agregar canciones mediante sus identificadores URI de Spotify.

La API admite un máximo de 100 elementos por solicitud, por lo que se implementa un mecanismo de procesamiento por lotes (*batch processing*).

Ejemplo del cuerpo de la solicitud:

```json
{
    "uris": [
        "spotify:track:2x7MyWybabEz6Y6wvHuwGE",
        "spotify:track:otra_cancion"
    ]
}
```

Para una colección de aproximadamente 5.000 canciones se requieren alrededor de 50 solicitudes.

Las canciones se envían respetando el orden alfabético previamente establecido en el DataFrame, manteniendo la secuencia de los lotes durante la importación.

### 4.3. Manejo de errores

Durante la comunicación con Spotify se contemplan situaciones como:

- Límites de solicitudes (*HTTP 429*).
- Errores temporales del servidor.
- Problemas de autenticación.
- Fallos durante la incorporación de determinados lotes.

Se implementan mecanismos de espera y reintentos para mejorar la estabilidad del proceso.

## 5. Documentación oficial y herramientas

| Herramienta | Propósito | Enlace |
|---|---|---|
| Exportify | Extracción de canciones favoritas | https://exportify.app/ |
| Spotify Developer | Registro y configuración de aplicaciones | https://developer.spotify.com/dashboard/ |
| Spotify Web API | Documentación de la API | https://developer.spotify.com/documentation/web-api |
| Spotipy | Biblioteca Python para Spotify | https://spotipy.readthedocs.io/ |
| Pandas | Procesamiento y transformación de datos | https://pandas.pydata.org/docs/ |

Documentación específica de los endpoints utilizados:

- [Create Playlist](https://developer.spotify.com/documentation/web-api/reference/create-playlist)
- [Add Items to Playlist](https://developer.spotify.com/documentation/web-api/reference/add-items-to-playlist)
- [OAuth Authorization Code Flow](https://developer.spotify.com/documentation/web-api/tutorials/code-flow)

---

**Nota de seguridad:** No compartir ni subir al repositorio las credenciales de Spotify, los tokens de autenticación o los archivos de caché. El acceso a la cuenta se realiza mediante autorización OAuth y debe mantenerse bajo control del propietario de la cuenta.
