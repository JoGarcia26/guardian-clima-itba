"""
ia.py
-----
Herramienta de IA: pide a Google Gemini un consejo de vestimenta
según el clima (módulo de Inteligencia Artificial).

Usa la API REST de Gemini con la librería requests, igual que con el clima.
El prompt sigue los 4 elementos vistos en el módulo de IA:
instrucción, contexto, datos de entrada e indicador de resultado,
más un "prompt negativo" (qué NO tiene que hacer el modelo).
"""

import requests

from config import MODELO_GEMINI, obtener_api_key

URL_GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
TIEMPO_ESPERA = 30  # la IA puede tardar más que la API del clima


def armar_prompt(clima):
    """Arma el texto (prompt) que le mandamos a Gemini con los datos del clima."""
    prompt = (
        # 1) Instrucción: qué tiene que hacer
        "Recomendame cómo vestirme para salir hoy.\n\n"
        # 2) Contexto: para quién y para qué
        "Contexto: soy un estudiante universitario en Argentina que va a pasar el día "
        "afuera (viajar en transporte público, caminar y estar en clase).\n\n"
        # 3) Datos de entrada: el clima real que trajo OpenWeatherMap
        f"Clima actual en {clima['ciudad']}:\n"
        f"- Temperatura: {clima['temperatura_c']} °C\n"
        f"- Sensación térmica: {clima['sensacion_termica_c']} °C\n"
        f"- Humedad: {clima['humedad_pct']} %\n"
        f"- Viento: {clima['viento_kmh']} km/h\n"
        f"- Condición: {clima['condicion']}\n\n"
        # 4) Indicador de resultado: cómo queremos la respuesta
        "Formato de respuesta: en español rioplatense, en texto plano sin markdown, "
        "con estas 4 líneas:\n"
        "Parte de arriba: ...\n"
        "Parte de abajo: ...\n"
        "Calzado: ...\n"
        "Accesorios: ... (paraguas, abrigo extra, protector solar, etc. solo si hacen falta)\n"
        "Y al final una frase corta explicando por qué, basada en los datos.\n\n"
        # Prompt negativo: qué evitar
        "No inventes datos del clima que no estén arriba y no superes las 80 palabras."
    )
    return prompt


def pedir_consejo(clima):
    """Manda el prompt a Gemini y devuelve el consejo (texto), o None si hubo un error."""
    api_key = obtener_api_key("GEMINI_API_KEY")
    if not api_key:
        print("⚠️  Falta configurar la API key de Gemini (GEMINI_API_KEY).")
        print("    Mirá el README.md para ver cómo hacerlo.")
        return None

    url = URL_GEMINI.format(modelo=MODELO_GEMINI)
    # La clave va en un encabezado (header) y no en la URL, así no queda escrita en logs
    encabezados = {"x-goog-api-key": api_key, "Content-Type": "application/json"}
    cuerpo = {"contents": [{"parts": [{"text": armar_prompt(clima)}]}]}

    print("🤖 Consultando a la IA... (puede tardar unos segundos)")
    try:
        respuesta = requests.post(url, headers=encabezados, json=cuerpo, timeout=TIEMPO_ESPERA)
    except requests.exceptions.ConnectionError:
        print("❌ No hay conexión a internet (o no se pudo llegar a Gemini).")
        return None
    except requests.exceptions.Timeout:
        print("❌ Gemini tardó demasiado en responder. Probá de nuevo.")
        return None
    except requests.exceptions.RequestException as error:
        print(f"❌ Error inesperado al conectarse con Gemini: {error}")
        return None

    if respuesta.status_code in (400, 401, 403):
        print("❌ Gemini rechazó la consulta: revisá que la API key (GEMINI_API_KEY) sea correcta.")
        return None
    if respuesta.status_code == 404:
        print(f"❌ El modelo '{MODELO_GEMINI}' no existe o no está disponible para tu clave.")
        print("   Podés cambiarlo con la variable GEMINI_MODEL (ver README.md).")
        return None
    if respuesta.status_code == 429:
        print("❌ Se superó el límite de consultas gratuitas de Gemini. Esperá un rato.")
        return None
    if respuesta.status_code >= 500:
        print("❌ Los servidores de Gemini tienen problemas en este momento. Probá más tarde.")
        return None
    if respuesta.status_code != 200:
        print(f"❌ Gemini respondió con un error (código {respuesta.status_code}).")
        return None

    # Sacamos el texto de la respuesta. Puede venir vacía (por ejemplo,
    # si el filtro de seguridad de Gemini bloqueó la respuesta).
    try:
        datos = respuesta.json()
        partes = datos["candidates"][0]["content"]["parts"]
        texto = ""
        for parte in partes:
            texto += parte.get("text", "")
    except (ValueError, KeyError, IndexError, TypeError):
        print("❌ Gemini devolvió una respuesta vacía o con un formato inesperado.")
        return None

    if texto.strip() == "":
        print("❌ Gemini devolvió una respuesta vacía. Probá de nuevo.")
        return None
    return texto.strip()


def mostrar_consejo(clima, consejo):
    """Muestra el consejo de la IA en un recuadro."""
    print("\n╔═══════════════════════════════════════════════╗")
    print(f"   👕 Consejo de vestimenta para {clima['ciudad']}")
    print(f"   ({clima['temperatura_c']} °C, {clima['condicion']})")
    print("╚═══════════════════════════════════════════════╝")
    for linea in consejo.splitlines():
        print("   " + linea)
    print("\n   ⚠️  Consejo generado por IA: puede equivocarse, usalo como guía.")
