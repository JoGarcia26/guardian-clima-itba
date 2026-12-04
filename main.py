"""
GuardianClima ITBA - Challenge final de Tecnología
==================================================
Programa principal: muestra los menús y llama a las funciones de cada módulo.

Para ejecutarlo:  python main.py
"""

from usuarios import registrar_usuario, iniciar_sesion
from clima import consultar_clima, mostrar_clima, guardar_en_historial, \
    ver_historial_personal, leer_historial
from estadisticas import mostrar_estadisticas
from ia import pedir_consejo, mostrar_consejo


# ---------------------------------------------------------------------------
# Funciones de ayuda para la interfaz
# ---------------------------------------------------------------------------

def leer_opcion(minimo, maximo):
    """Pide un número entre minimo y maximo. Repite hasta que el usuario escriba uno válido."""
    while True:
        texto = input("👉 Elegí una opción: ").strip()
        try:
            opcion = int(texto)
        except ValueError:
            print(f"❌ '{texto}' no es un número. Escribí un número del {minimo} al {maximo}.")
            continue
        if minimo <= opcion <= maximo:
            return opcion
        print(f"❌ La opción tiene que estar entre {minimo} y {maximo}.")


def pausa():
    """Espera a que el usuario presione ENTER, para que pueda leer el resultado."""
    input("\n(Presioná ENTER para volver al menú)")


# ---------------------------------------------------------------------------
# Opciones del menú principal
# ---------------------------------------------------------------------------

def opcion_consultar_clima(usuario):
    """Pide una ciudad, muestra su clima y lo guarda en el historial.

    Devuelve el clima consultado (para poder usarlo después en el consejo de IA).
    """
    print("\n========== CONSULTAR CLIMA ==========")
    ciudad = input("Ciudad (ej: Buenos Aires, Córdoba,AR, Madrid): ").strip()
    if ciudad == "":
        print("❌ No escribiste ninguna ciudad.")
        return None

    clima = consultar_clima(ciudad)
    if clima is not None:
        mostrar_clima(clima)
        guardar_en_historial(usuario, clima)
    return clima


def ultimo_clima_del_historial(usuario):
    """Busca la última consulta guardada de este usuario en el historial (o None)."""
    ultima = None
    for fila in leer_historial():
        if fila["usuario"] == usuario:
            ultima = fila   # al final del for queda la más reciente
    if ultima is None:
        return None

    # Pasamos los números de texto (así vienen del CSV) a float/int
    try:
        return {
            "ciudad": ultima["ciudad"],
            "temperatura_c": float(ultima["temperatura_c"]),
            "sensacion_termica_c": float(ultima["sensacion_termica_c"]),
            "humedad_pct": int(ultima["humedad_pct"]),
            "viento_kmh": float(ultima["viento_kmh"]),
            "condicion": ultima["condicion"],
        }
    except (ValueError, KeyError):
        print("⚠️  La última consulta del historial tiene datos dañados.")
        return None


def opcion_consejo_ia(usuario, ultimo_clima):
    """Pide un consejo de vestimenta a la IA. El usuario elige de dónde sacar el clima."""
    print("\n========== CONSEJO DE VESTIMENTA CON IA ==========")
    print("¿Con qué datos del clima querés el consejo?")
    print("  1. La última ciudad que consulté en esta sesión")
    print("  2. Mi última consulta guardada en el historial")
    print("  3. Consultar una ciudad nueva ahora")
    print("  0. Volver")
    opcion = leer_opcion(0, 3)

    clima = None
    if opcion == 0:
        return ultimo_clima
    elif opcion == 1:
        clima = ultimo_clima
        if clima is None:
            print("ℹ️  Todavía no consultaste ninguna ciudad en esta sesión.")
    elif opcion == 2:
        clima = ultimo_clima_del_historial(usuario)
        if clima is None:
            print("ℹ️  No tenés consultas guardadas en el historial.")
    elif opcion == 3:
        clima = opcion_consultar_clima(usuario)
        if clima is not None:
            ultimo_clima = clima

    if clima is not None:
        consejo = pedir_consejo(clima)
        if consejo is not None:
            mostrar_consejo(clima, consejo)
    return ultimo_clima


def mostrar_acerca_de():
    """Explica qué hace la app, cómo se usa y por qué la simulación de usuarios es insegura."""
    print("""
================== ACERCA DE GUARDIANCLIMA ITBA ==================

📌 ¿QUÉ ES?
   Una app de consola que consulta el clima actual de cualquier ciudad,
   guarda un historial de consultas, calcula estadísticas y usa
   Inteligencia Artificial (Google Gemini) para recomendarte cómo vestirte.

📌 ¿CÓMO SE USA?
   1. Registrate (usuario + contraseña segura) o iniciá sesión.
   2. Consultá el clima de una ciudad: se guarda en historial_global.csv.
   3. Mirá tu historial por ciudad o las estadísticas globales.
   4. Pedile a la IA un consejo de vestimenta según el clima.
   5. Con historial_global.csv se arman los gráficos en Excel.

📌 MÓDULOS DEL CURSO QUE INTEGRA
   • Programación: variables, entrada de datos, menús, ciclos, funciones,
     módulos y archivos.
   • Análisis de Datos: historial en CSV, estadísticas y gráficos.
   • Inteligencia Artificial: consejo generado con Gemini (prompt engineering).
   • Ciberseguridad: validación de contraseñas, límite de intentos de login
     y API keys fuera del código.
   • Cloud y Conectividad: APIs en la nube (OpenWeatherMap y Gemini) por
     HTTP con la librería requests; código en GitHub y ejecutable en Colab.

⚠️  AVISO DE SEGURIDAD: ESTO ES UNA SIMULACIÓN
   Los usuarios y contraseñas se guardan en TEXTO PLANO en
   usuarios_simulados.csv. Esto es INSEGURO y se hizo solo con fines
   educativos: cualquiera que abra el archivo ve todas las contraseñas.
   Y como mucha gente reutiliza contraseñas, una filtración de este
   archivo pondría en riesgo también sus otras cuentas.

   En una aplicación real:
   • Nunca se guarda la contraseña, sino su HASH: el resultado de una
     función matemática de un solo sentido (por ejemplo bcrypt o Argon2).
     Al iniciar sesión se calcula el hash de lo que escribiste y se
     compara con el guardado. Si roban la base, no ven las contraseñas.
   • Se agrega una "sal" (salt) aleatoria a cada contraseña, para que
     dos contraseñas iguales tengan hashes distintos y no sirvan las
     tablas precalculadas.
   • Se usan funciones de hash LENTAS a propósito (bcrypt, Argon2) para
     que un ataque de fuerza bruta tarde muchísimo.
   • Se suma MFA (segundo factor), HTTPS y bloqueo tras intentos fallidos.

📌 Desarrollado para el Challenge final de Tecnología - ITBA, 2026.
===================================================================""")


# ---------------------------------------------------------------------------
# Menús
# ---------------------------------------------------------------------------

def menu_principal(usuario):
    """Menú que ve el usuario después de iniciar sesión. Sale al cerrar sesión."""
    ultimo_clima = None  # guardamos la última consulta para el consejo de IA

    while True:
        print(f"\n================ MENÚ PRINCIPAL ({usuario}) ================")
        print("  1. Consultar clima actual de una ciudad")
        print("  2. Ver mi historial por ciudad")
        print("  3. Estadísticas globales y datos para gráficos")
        print("  4. Consejo de vestimenta con IA 🤖")
        print("  5. Acerca de GuardianClima")
        print("  6. Cerrar sesión")
        opcion = leer_opcion(1, 6)

        if opcion == 1:
            clima = opcion_consultar_clima(usuario)
            if clima is not None:
                ultimo_clima = clima
        elif opcion == 2:
            ver_historial_personal(usuario)
        elif opcion == 3:
            mostrar_estadisticas()
        elif opcion == 4:
            ultimo_clima = opcion_consejo_ia(usuario, ultimo_clima)
        elif opcion == 5:
            mostrar_acerca_de()
        elif opcion == 6:
            print(f"👋 Sesión cerrada. ¡Hasta luego, {usuario}!")
            return
        pausa()


def menu_acceso():
    """Primer menú de la app: registrarse, iniciar sesión o salir."""
    while True:
        print("\n============ 🌦️  GUARDIANCLIMA ITBA 🌦️  ============")
        print("  1. Iniciar sesión")
        print("  2. Registrarme")
        print("  3. Acerca de GuardianClima")
        print("  4. Salir")
        opcion = leer_opcion(1, 4)

        if opcion == 1:
            usuario = iniciar_sesion()
            if usuario is not None:
                menu_principal(usuario)
        elif opcion == 2:
            usuario = registrar_usuario()
            if usuario is not None:
                # Después de registrarse entra directo al menú principal
                menu_principal(usuario)
        elif opcion == 3:
            mostrar_acerca_de()
        elif opcion == 4:
            print("¡Gracias por usar GuardianClima! 👋")
            return


# El programa arranca acá
if __name__ == "__main__":
    try:
        menu_acceso()
    except (KeyboardInterrupt, EOFError):
        # Si el usuario corta con Ctrl+C, salimos sin mostrar un error feo
        print("\n\nPrograma interrumpido. ¡Hasta luego! 👋")
