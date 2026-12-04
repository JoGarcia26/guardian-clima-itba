"""
clima.py
--------
Consulta el clima con la API de OpenWeatherMap (librería requests)
y guarda / lee el historial de consultas en historial_global.csv.
"""

import csv
import os
from datetime import datetime

import requests

from config import ARCHIVO_HISTORIAL, obtener_api_key

URL_OPENWEATHER = "https://api.openweathermap.org/data/2.5/weather"
TIEMPO_ESPERA = 10  # segundos máximos esperando la respuesta del servidor

# Columnas del historial. Fecha y hora van separadas para que en Excel
# sea fácil armar el gráfico de línea (temperatura a lo largo del tiempo).
COLUMNAS_HISTORIAL = [
    "usuario", "ciudad", "fecha", "hora",
    "temperatura_c", "sensacion_termica_c", "humedad_pct",
    "viento_kmh", "condicion",
]


# ---------------------------------------------------------------------------
# Consulta a la API
# ---------------------------------------------------------------------------

def consultar_clima(ciudad):
    """Pide el clima actual de una ciudad a OpenWeatherMap.

    Devuelve un diccionario con los datos, o None si hubo un error
    (en ese caso ya se le mostró un mensaje claro al usuario).
    """
    api_key = obtener_api_key("OPENWEATHER_API_KEY")
    if not api_key:
        print("⚠️  Falta configurar la API key de OpenWeatherMap (OPENWEATHER_API_KEY).")
        print("    Mirá el README.md para ver cómo hacerlo.")
        return None

    # Parámetros que viajan en la URL: ciudad, clave, °C y respuestas en español
    parametros = {
        "q": ciudad,
        "appid": api_key,
        "units": "metric",
        "lang": "es",
    }

    try:
        respuesta = requests.get(URL_OPENWEATHER, params=parametros, timeout=TIEMPO_ESPERA)
    except requests.exceptions.ConnectionError:
        print("❌ No hay conexión a internet (o no se pudo llegar a OpenWeatherMap).")
        return None
    except requests.exceptions.Timeout:
        print("❌ OpenWeatherMap tardó demasiado en responder. Probá de nuevo en un rato.")
        return None
    except requests.exceptions.RequestException as error:
        print(f"❌ Error inesperado al conectarse: {error}")
        return None

    # Revisamos el código de estado HTTP que devolvió el servidor
    if respuesta.status_code == 401:
        print("❌ La API key de OpenWeatherMap no es válida (o todavía no se activó;")
        print("   las claves nuevas pueden tardar hasta 2 horas en funcionar).")
        return None
    if respuesta.status_code == 404:
        print(f"❌ No se encontró la ciudad '{ciudad}'. Revisá cómo está escrita.")
        print("   Tip: podés agregar el país, por ejemplo 'Rosario,AR'.")
        return None
    if respuesta.status_code == 429:
        print("❌ Se hicieron demasiadas consultas seguidas. Esperá un minuto.")
        return None
    if respuesta.status_code != 200:
        print(f"❌ OpenWeatherMap respondió con un error (código {respuesta.status_code}).")
        return None

    # Si llegamos acá, la respuesta fue exitosa: leemos el JSON
    try:
        datos = respuesta.json()
        clima = {
            "ciudad": datos["name"],
            "temperatura_c": round(datos["main"]["temp"], 1),
            "sensacion_termica_c": round(datos["main"]["feels_like"], 1),
            "humedad_pct": datos["main"]["humidity"],
            # La API da el viento en metros/segundo; lo pasamos a km/h (x 3.6)
            "viento_kmh": round(datos["wind"]["speed"] * 3.6, 1),
            "condicion": datos["weather"][0]["description"].capitalize(),
        }
    except (ValueError, KeyError, IndexError):
        print("❌ La respuesta de OpenWeatherMap llegó incompleta o con un formato raro.")
        return None

    return clima


def mostrar_clima(clima):
    """Muestra los datos del clima de forma prolija."""
    print("\n┌───────────────────────────────────────┐")
    print(f"   🌎 Clima actual en {clima['ciudad']}")
    print("└───────────────────────────────────────┘")
    print(f"   🌡️  Temperatura:       {clima['temperatura_c']} °C")
    print(f"   🤒 Sensación térmica: {clima['sensacion_termica_c']} °C")
    print(f"   💧 Humedad:           {clima['humedad_pct']} %")
    print(f"   🌬️  Viento:            {clima['viento_kmh']} km/h")
    print(f"   ☁️  Condición:         {clima['condicion']}")


# ---------------------------------------------------------------------------
# Historial (módulo de Análisis de Datos: guardar en CSV)
# ---------------------------------------------------------------------------

def guardar_en_historial(usuario, clima):
    """Agrega una fila con la consulta al final de historial_global.csv."""
    ahora = datetime.now()
    fila = {
        "usuario": usuario,
        "ciudad": clima["ciudad"],
        "fecha": ahora.strftime("%Y-%m-%d"),
        "hora": ahora.strftime("%H:%M:%S"),
        "temperatura_c": clima["temperatura_c"],
        "sensacion_termica_c": clima["sensacion_termica_c"],
        "humedad_pct": clima["humedad_pct"],
        "viento_kmh": clima["viento_kmh"],
        "condicion": clima["condicion"],
    }

    archivo_nuevo = not os.path.exists(ARCHIVO_HISTORIAL)
    try:
        # Modo "a" (append): agrega al final sin borrar lo anterior
        with open(ARCHIVO_HISTORIAL, "a", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_HISTORIAL)
            if archivo_nuevo:
                escritor.writeheader()
            escritor.writerow(fila)
        print("💾 Consulta guardada en el historial.")
    except OSError as error:
        print(f"⚠️  No se pudo guardar en el historial: {error}")


def leer_historial():
    """Lee todo historial_global.csv y devuelve una lista de diccionarios (una por fila)."""
    filas = []
    if not os.path.exists(ARCHIVO_HISTORIAL):
        return filas

    try:
        with open(ARCHIVO_HISTORIAL, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                filas.append(fila)
    except (OSError, csv.Error) as error:
        print(f"⚠️  No se pudo leer el historial: {error}")
    return filas


def ver_historial_personal(usuario):
    """Muestra las consultas del usuario para una ciudad, de la más nueva a la más vieja."""
    print("\n========== MI HISTORIAL POR CIUDAD ==========")
    ciudad = input("¿De qué ciudad querés ver tu historial? ").strip()
    if ciudad == "":
        print("❌ No escribiste ninguna ciudad.")
        return

    # Filtramos: solo filas de ESTE usuario y de ESA ciudad (sin importar mayúsculas)
    resultados = []
    for fila in leer_historial():
        if fila["usuario"] == usuario and fila["ciudad"].lower() == ciudad.lower():
            resultados.append(fila)

    if len(resultados) == 0:
        print(f"ℹ️  No tenés consultas guardadas para '{ciudad}'.")
        return

    # Las filas se van agregando al final del CSV, o sea que ya están en orden
    # cronológico. Invertimos la lista para ver primero la consulta más reciente.
    resultados.reverse()

    print(f"\nTus {len(resultados)} consulta(s) de {resultados[0]['ciudad']}:\n")
    print(f"{'Fecha':<12}{'Hora':<10}{'Temp.':>8}{'Humedad':>10}{'Viento':>12}   Condición")
    print("-" * 75)
    for fila in resultados:
        print(f"{fila['fecha']:<12}{fila['hora']:<10}"
              f"{fila['temperatura_c'] + ' °C':>8}"
              f"{fila['humedad_pct'] + ' %':>10}"
              f"{fila['viento_kmh'] + ' km/h':>12}   {fila['condicion']}")
