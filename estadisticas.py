"""
estadisticas.py
---------------
Cálculos sobre historial_global.csv (módulo de Análisis de Datos):
  - número total de consultas
  - ciudad más consultada
  - temperatura promedio global
  - (extra) temperatura máxima y mínima, y consultas por ciudad
"""

from clima import leer_historial, COLUMNAS_HISTORIAL
from config import ARCHIVO_HISTORIAL


def calcular_estadisticas():
    """Recorre el historial y devuelve un diccionario con las estadísticas (o None si está vacío)."""
    filas = leer_historial()
    if len(filas) == 0:
        return None

    consultas_por_ciudad = {}   # ej: {"Buenos Aires": 4, "Córdoba": 2}
    suma_temperaturas = 0
    cantidad_temperaturas = 0
    temp_maxima = None
    temp_minima = None

    for fila in filas:
        # Contamos cuántas veces aparece cada ciudad (como CONTAR.SI en Excel)
        ciudad = fila["ciudad"]
        if ciudad in consultas_por_ciudad:
            consultas_por_ciudad[ciudad] += 1
        else:
            consultas_por_ciudad[ciudad] = 1

        # Sumamos temperaturas para el promedio. Si una fila está dañada, la salteamos.
        try:
            temperatura = float(fila["temperatura_c"])
        except (ValueError, TypeError):
            continue

        suma_temperaturas += temperatura
        cantidad_temperaturas += 1
        if temp_maxima is None or temperatura > temp_maxima:
            temp_maxima = temperatura
        if temp_minima is None or temperatura < temp_minima:
            temp_minima = temperatura

    # Buscamos la ciudad con más consultas (como MAX en Excel)
    ciudad_top = ""
    max_consultas = 0
    for ciudad in consultas_por_ciudad:
        if consultas_por_ciudad[ciudad] > max_consultas:
            ciudad_top = ciudad
            max_consultas = consultas_por_ciudad[ciudad]

    promedio = None
    if cantidad_temperaturas > 0:
        promedio = round(suma_temperaturas / cantidad_temperaturas, 1)

    return {
        "total_consultas": len(filas),
        "ciudad_mas_consultada": ciudad_top,
        "veces_ciudad_top": max_consultas,
        "temperatura_promedio": promedio,
        "temperatura_maxima": temp_maxima,
        "temperatura_minima": temp_minima,
        "consultas_por_ciudad": consultas_por_ciudad,
    }


def mostrar_estadisticas():
    """Muestra las estadísticas globales y explica cómo armar los gráficos en Excel."""
    print("\n========== ESTADÍSTICAS GLOBALES ==========")
    stats = calcular_estadisticas()
    if stats is None:
        print("ℹ️  Todavía no hay consultas en el historial. ¡Consultá el clima primero!")
        return

    print(f"📊 Total de consultas:          {stats['total_consultas']}")
    print(f"🏙️  Ciudad más consultada:       {stats['ciudad_mas_consultada']} "
          f"({stats['veces_ciudad_top']} consultas)")
    if stats["temperatura_promedio"] is not None:
        print(f"🌡️  Temperatura promedio global: {stats['temperatura_promedio']} °C")
        print(f"🔺 Temperatura máxima:          {stats['temperatura_maxima']} °C")
        print(f"🔻 Temperatura mínima:          {stats['temperatura_minima']} °C")

    print("\nConsultas por ciudad:")
    for ciudad in stats["consultas_por_ciudad"]:
        cantidad = stats["consultas_por_ciudad"][ciudad]
        barra = "█" * cantidad   # mini gráfico de barras en la consola
        print(f"   {ciudad:<20} {barra} {cantidad}")

    print(f"\n📁 Los datos para los gráficos están en '{ARCHIVO_HISTORIAL}'")
    print(f"   (columnas: {', '.join(COLUMNAS_HISTORIAL)}).")
    print("   Para Excel: Datos > Obtener datos > Desde texto/CSV, delimitador 'Coma'.")
    print("   • Barras: consultas por ciudad (tabla dinámica: ciudad en Filas, cuenta en Valores).")
    print("   • Línea:  temperatura_c a lo largo de fecha/hora para una ciudad.")
    print("   • Torta:  distribución de 'condicion' (soleado, nublado, lluvia...).")
