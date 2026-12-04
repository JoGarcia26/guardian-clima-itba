"""
usuarios.py
-----------
Registro, validación de contraseñas e inicio de sesión.

AVISO DE SEGURIDAD: esto es una SIMULACIÓN con fines educativos.
Las contraseñas se guardan en texto plano en usuarios_simulados.csv,
algo que NUNCA se debe hacer en una aplicación real. En la vida real se
guarda solo un "hash" de la contraseña (ver la opción "Acerca de" de la app).
"""

import csv
import os

from config import ARCHIVO_USUARIOS

LARGO_MINIMO = 8
MAX_INTENTOS = 3
CARACTERES_ESPECIALES = "!@#$%^&*()-_=+[]{};:,.<>?/|~"


# ---------------------------------------------------------------------------
# Lectura y escritura del CSV de usuarios
# ---------------------------------------------------------------------------

def cargar_usuarios():
    """Lee usuarios_simulados.csv y devuelve un diccionario {usuario: contraseña}."""
    usuarios = {}
    if not os.path.exists(ARCHIVO_USUARIOS):
        return usuarios  # todavía no se registró nadie

    try:
        with open(ARCHIVO_USUARIOS, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                usuarios[fila["usuario"]] = fila["contrasena"]
    except (OSError, KeyError, csv.Error) as error:
        print(f"⚠️  No se pudo leer el archivo de usuarios: {error}")
    return usuarios


def guardar_usuario(usuario, contrasena):
    """Agrega un usuario nuevo al final del CSV. Devuelve True si se guardó bien."""
    archivo_nuevo = not os.path.exists(ARCHIVO_USUARIOS)
    try:
        with open(ARCHIVO_USUARIOS, "a", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            if archivo_nuevo:
                escritor.writerow(["usuario", "contrasena"])  # encabezado
            escritor.writerow([usuario, contrasena])
        return True
    except OSError as error:
        print(f"⚠️  No se pudo guardar el usuario: {error}")
        return False


# ---------------------------------------------------------------------------
# Validación de contraseñas (módulo de Ciberseguridad)
# ---------------------------------------------------------------------------

def validar_contrasena(contrasena):
    """Revisa 5 criterios de seguridad.

    Devuelve una lista con los mensajes de las reglas que NO se cumplen.
    Si la lista está vacía, la contraseña es válida.
    """
    errores = []

    # Variables "bandera": arrancan en False y pasan a True
    # cuando encontramos al menos un carácter de ese tipo.
    tiene_mayuscula = False
    tiene_minuscula = False
    tiene_numero = False
    tiene_especial = False

    # Recorremos la contraseña letra por letra
    for letra in contrasena:
        if letra.isupper():
            tiene_mayuscula = True
        elif letra.islower():
            tiene_minuscula = True
        elif letra.isdigit():
            tiene_numero = True
        elif letra in CARACTERES_ESPECIALES:
            tiene_especial = True

    if len(contrasena) < LARGO_MINIMO:
        errores.append(f"Tiene que tener al menos {LARGO_MINIMO} caracteres "
                       f"(la tuya tiene {len(contrasena)}).")
    if not tiene_mayuscula:
        errores.append("Tiene que tener al menos una letra MAYÚSCULA.")
    if not tiene_minuscula:
        errores.append("Tiene que tener al menos una letra minúscula.")
    if not tiene_numero:
        errores.append("Tiene que tener al menos un número.")
    if not tiene_especial:
        errores.append(f"Tiene que tener al menos un carácter especial ({CARACTERES_ESPECIALES}).")
    if " " in contrasena:
        errores.append("No puede tener espacios.")

    return errores


def mostrar_sugerencias():
    """Consejos para armar una contraseña robusta (vistos en el módulo de Ciberseguridad)."""
    print("\n💡 Sugerencias para una contraseña robusta:")
    print("   • Lo más importante es la LONGITUD: mejor 12 caracteres o más.")
    print("   • Usá una frase de contraseña: varias palabras al azar unidas,")
    print("     por ejemplo: 'Mate-Lluvia-Tren-42!' (¡no uses este ejemplo!).")
    print("   • No uses datos personales (nombre, cumpleaños, DNI, mascota).")
    print("   • Evitá secuencias obvias como 123456 o qwerty.")
    print("   • No la reutilices en otros sitios y, si podés, usá un gestor de contraseñas.")


# ---------------------------------------------------------------------------
# Registro e inicio de sesión
# ---------------------------------------------------------------------------

def pedir_nombre_usuario():
    """Pide un nombre de usuario válido (no vacío, sin comas ni espacios)."""
    while True:
        usuario = input("Nombre de usuario (o ENTER vacío para volver): ").strip()
        if usuario == "":
            return None
        if "," in usuario or " " in usuario:
            print("❌ El usuario no puede tener comas ni espacios. Probá de nuevo.")
        elif len(usuario) < 3:
            print("❌ El usuario tiene que tener al menos 3 caracteres.")
        else:
            return usuario


def registrar_usuario():
    """Registra un usuario nuevo. Devuelve el nombre de usuario si salió bien, o None."""
    print("\n========== REGISTRO DE USUARIO ==========")
    usuarios = cargar_usuarios()

    usuario = pedir_nombre_usuario()
    if usuario is None:
        return None

    # Verificamos que el usuario no exista
    if usuario in usuarios:
        print(f"❌ El usuario '{usuario}' ya existe. Elegí otro o iniciá sesión.")
        return None

    # Pedimos la contraseña hasta que cumpla todos los criterios
    while True:
        contrasena = input("Contraseña: ")
        errores = validar_contrasena(contrasena)

        if errores:
            print("\n❌ La contraseña no es segura. Le falta:")
            for error in errores:
                print(f"   - {error}")
            mostrar_sugerencias()
            otra_vez = input("\n¿Querés intentar con otra contraseña? (s/n): ").strip().lower()
            if otra_vez != "s":
                return None
            continue

        confirmacion = input("Repetí la contraseña: ")
        if confirmacion != contrasena:
            print("❌ Las contraseñas no coinciden. Probá de nuevo.")
            continue
        break

    if guardar_usuario(usuario, contrasena):
        print(f"\n✅ ¡Usuario '{usuario}' registrado con éxito!")
        return usuario
    return None


def iniciar_sesion():
    """Pide usuario y contraseña y los compara con usuarios_simulados.csv.

    Da MAX_INTENTOS intentos. Devuelve el nombre de usuario si entra, o None.
    """
    print("\n========== INICIAR SESIÓN ==========")
    usuarios = cargar_usuarios()

    if not usuarios:
        print("ℹ️  Todavía no hay usuarios registrados. Primero registrate.")
        return None

    intentos = 0
    while intentos < MAX_INTENTOS:
        usuario = input("Usuario: ").strip()
        contrasena = input("Contraseña: ")

        # Mismo mensaje para usuario inexistente o contraseña incorrecta:
        # así no le damos pistas a un atacante sobre qué usuarios existen.
        if usuario in usuarios and usuarios[usuario] == contrasena:
            print(f"\n✅ ¡Bienvenido/a, {usuario}!")
            return usuario

        intentos += 1
        restantes = MAX_INTENTOS - intentos
        print("❌ Usuario o contraseña incorrectos.")
        if restantes > 0:
            print(f"   Te quedan {restantes} intento(s).")

    print("🔒 Demasiados intentos fallidos. Volvés al menú de acceso.")
    return None
