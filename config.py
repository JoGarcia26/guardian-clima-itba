"""
config.py
---------
Lee las API keys y los nombres de archivos que usa la app.

Las claves NUNCA se escriben en el código (si subimos el código a GitHub,
cualquiera las podría ver y usar). Se leen de "variables de entorno",
que cada uno configura en su propia computadora o en Google Colab.
"""

import os

# python-dotenv es opcional: si está instalado, carga las variables del
# archivo .env (que NO se sube a GitHub porque está en el .gitignore).
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Nombres de los archivos CSV que usa la app (se crean solos si no existen)
ARCHIVO_USUARIOS = "usuarios_simulados.csv"
ARCHIVO_HISTORIAL = "historial_global.csv"

# Modelo de Gemini a usar. Se puede cambiar con la variable GEMINI_MODEL
# sin tocar el código (por si Google cambia los nombres de los modelos).
MODELO_GEMINI = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def obtener_api_key(nombre):
    """Devuelve la API key guardada con ese nombre, o None si no está configurada.

    1) Primero la busca en las variables de entorno (o en el archivo .env).
    2) Si no está y estamos en Google Colab, la busca en los "Secretos" de Colab.
    """
    clave = os.getenv(nombre)
    if clave:
        return clave.strip()

    try:
        from google.colab import userdata  # solo existe dentro de Colab
        clave = userdata.get(nombre)
        if clave:
            return clave.strip()
    except Exception:
        # No estamos en Colab, o el secreto no existe / no tiene permiso
        pass

    return None
