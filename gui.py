"""
gui.py
------
Versión con VENTANAS (interfaz gráfica) de GuardianClima, hecha con tkinter,
la librería de ventanas que ya viene incluida con Python.

Es una opción EXTRA: la app de consola (main.py) sigue funcionando igual.
Esta ventana NO repite la lógica: usa las mismas funciones de usuarios.py,
clima.py, estadisticas.py e ia.py. Lo único nuevo es la parte visual.

Para ejecutarla:  python gui.py
"""

import io
import contextlib
import tkinter as tk
from tkinter import messagebox

from usuarios import cargar_usuarios, guardar_usuario, validar_contrasena, \
    mostrar_sugerencias, MAX_INTENTOS
from clima import consultar_clima, mostrar_clima, guardar_en_historial, leer_historial
from estadisticas import mostrar_estadisticas
from ia import pedir_consejo, mostrar_consejo
from main import ultimo_clima_del_historial, mostrar_acerca_de


# ---------------------------------------------------------------------------
# Funciones de ayuda
# ---------------------------------------------------------------------------

def ejecutar_y_capturar(funcion, *argumentos):
    """Ejecuta una función de los otros módulos y "atrapa" lo que imprime con print().

    Así reutilizamos las mismas funciones de la versión de consola: en vez de
    mostrar el texto en la terminal, lo mostramos dentro de la ventana.
    Devuelve (lo que devolvió la función, el texto que imprimió).
    """
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        resultado = funcion(*argumentos)
    return resultado, salida.getvalue()


def limpiar_texto(texto):
    """Saca los emojis que la ventana no puede dibujar (en algunas Mac da error)."""
    limpio = ""
    for letra in texto:
        # Los emojis tienen códigos muy altos; U+FE0F es un "modificador" de emoji
        if ord(letra) <= 0xFFFF and letra != "️":
            limpio += letra
    return limpio


# ---------------------------------------------------------------------------
# La aplicación
# ---------------------------------------------------------------------------

class AppGuardianClima:
    """Ventana principal. Tiene dos pantallas: acceso (login) y menú principal."""

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("GuardianClima ITBA")
        self.ventana.geometry("760x560")

        self.usuario = None          # quién inició sesión
        self.ultimo_clima = None     # última ciudad consultada (para la IA)
        self.intentos_fallidos = 0   # para el límite de intentos de login

        self.marco = None            # contenedor de la pantalla actual
        self.mostrar_pantalla_acceso()

    def limpiar_pantalla(self):
        """Borra la pantalla actual para dibujar otra."""
        if self.marco is not None:
            self.marco.destroy()
        self.marco = tk.Frame(self.ventana, padx=20, pady=20)
        self.marco.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Pantalla 1: acceso (iniciar sesión / registrarse)
    # ------------------------------------------------------------------

    def mostrar_pantalla_acceso(self):
        self.limpiar_pantalla()

        tk.Label(self.marco, text="GuardianClima ITBA",
                 font=("Helvetica", 24, "bold")).pack(pady=(10, 4))
        tk.Label(self.marco, text="El clima, tu historial y consejos de la IA",
                 font=("Helvetica", 13)).pack(pady=(0, 20))

        formulario = tk.Frame(self.marco)
        formulario.pack()

        tk.Label(formulario, text="Usuario:").grid(row=0, column=0, sticky="e", pady=5)
        self.entrada_usuario = tk.Entry(formulario, width=28)
        self.entrada_usuario.grid(row=0, column=1, pady=5)

        tk.Label(formulario, text="Contraseña:").grid(row=1, column=0, sticky="e", pady=5)
        self.entrada_contrasena = tk.Entry(formulario, width=28, show="*")
        self.entrada_contrasena.grid(row=1, column=1, pady=5)

        tk.Label(formulario, text="Repetir contraseña:\n(solo para registrarse)",
                 justify="right").grid(row=2, column=0, sticky="e", pady=5)
        self.entrada_repetir = tk.Entry(formulario, width=28, show="*")
        self.entrada_repetir.grid(row=2, column=1, pady=5)

        botones = tk.Frame(self.marco)
        botones.pack(pady=20)
        tk.Button(botones, text="Iniciar sesión", width=16,
                  command=self.iniciar_sesion).grid(row=0, column=0, padx=6)
        tk.Button(botones, text="Registrarme", width=16,
                  command=self.registrarse).grid(row=0, column=1, padx=6)
        tk.Button(botones, text="Acerca de", width=16,
                  command=self.ver_acerca_de).grid(row=0, column=2, padx=6)

        self.entrada_usuario.focus()

    def iniciar_sesion(self):
        if self.intentos_fallidos >= MAX_INTENTOS:
            messagebox.showerror("Bloqueado", "Demasiados intentos fallidos.\n"
                                 "Cerrá y volvé a abrir la app para intentar de nuevo.")
            return

        usuario = self.entrada_usuario.get().strip()
        contrasena = self.entrada_contrasena.get()
        usuarios = cargar_usuarios()

        if not usuarios:
            messagebox.showinfo("Sin usuarios", "Todavía no hay usuarios registrados. "
                                "Primero registrate.")
            return

        # Mismo mensaje si el usuario no existe o la contraseña está mal (no damos pistas)
        if usuario in usuarios and usuarios[usuario] == contrasena:
            self.entrar(usuario)
            return

        self.intentos_fallidos += 1
        restantes = MAX_INTENTOS - self.intentos_fallidos
        if restantes > 0:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.\n"
                                 f"Te quedan {restantes} intento(s).")
        else:
            messagebox.showerror("Bloqueado", "Demasiados intentos fallidos.")

    def registrarse(self):
        usuario = self.entrada_usuario.get().strip()
        contrasena = self.entrada_contrasena.get()
        repetida = self.entrada_repetir.get()

        # Mismas reglas para el nombre que en la versión de consola
        if len(usuario) < 3 or "," in usuario or " " in usuario:
            messagebox.showerror("Usuario inválido", "El usuario tiene que tener al menos "
                                 "3 caracteres y no puede tener comas ni espacios.")
            return
        if usuario in cargar_usuarios():
            messagebox.showerror("Ya existe", f"El usuario '{usuario}' ya existe. "
                                 "Elegí otro o iniciá sesión.")
            return

        # Validamos la contraseña con la MISMA función de usuarios.py
        errores = validar_contrasena(contrasena)
        if errores:
            _, sugerencias = ejecutar_y_capturar(mostrar_sugerencias)
            texto = "La contraseña no es segura. Le falta:\n\n"
            for error in errores:
                texto += "- " + error + "\n"
            messagebox.showerror("Contraseña insegura", limpiar_texto(texto + sugerencias))
            return
        if contrasena != repetida:
            messagebox.showerror("Error", "Las contraseñas no coinciden.")
            return

        if guardar_usuario(usuario, contrasena):
            messagebox.showinfo("Listo", f"¡Usuario '{usuario}' registrado con éxito!")
            self.entrar(usuario)

    def entrar(self, usuario):
        self.usuario = usuario
        self.intentos_fallidos = 0
        self.ultimo_clima = None
        self.mostrar_pantalla_principal()

    def ver_acerca_de(self):
        _, texto = ejecutar_y_capturar(mostrar_acerca_de)
        ventana_texto = tk.Toplevel(self.ventana)
        ventana_texto.title("Acerca de GuardianClima")
        caja = tk.Text(ventana_texto, width=78, height=32, font=("Courier", 12), wrap="word")
        caja.pack(fill="both", expand=True)
        caja.insert("end", limpiar_texto(texto))
        caja.config(state="disabled")

    # ------------------------------------------------------------------
    # Pantalla 2: menú principal
    # ------------------------------------------------------------------

    def mostrar_pantalla_principal(self):
        self.limpiar_pantalla()

        arriba = tk.Frame(self.marco)
        arriba.pack(fill="x")
        tk.Label(arriba, text=f"Hola, {self.usuario}",
                 font=("Helvetica", 18, "bold")).pack(side="left")
        tk.Button(arriba, text="Cerrar sesión",
                  command=self.cerrar_sesion).pack(side="right")

        fila_ciudad = tk.Frame(self.marco)
        fila_ciudad.pack(fill="x", pady=12)
        tk.Label(fila_ciudad, text="Ciudad:").pack(side="left")
        self.entrada_ciudad = tk.Entry(fila_ciudad, width=30)
        self.entrada_ciudad.pack(side="left", padx=6)
        self.entrada_ciudad.bind("<Return>", lambda evento: self.consultar())
        tk.Label(fila_ciudad, text="(ej: Buenos Aires, Rosario,AR, Madrid)",
                 fg="gray").pack(side="left")

        botones = tk.Frame(self.marco)
        botones.pack(fill="x")
        acciones = [
            ("Consultar clima", self.consultar),
            ("Mi historial", self.ver_historial),
            ("Estadísticas", self.ver_estadisticas),
            ("Consejo con IA", self.consejo_ia),
            ("Acerca de", self.ver_acerca_de),
        ]
        for columna, (texto, funcion) in enumerate(acciones):
            tk.Button(botones, text=texto, width=14,
                      command=funcion).grid(row=0, column=columna, padx=3)

        # Caja grande donde mostramos todos los resultados
        self.caja_resultados = tk.Text(self.marco, font=("Courier", 12), wrap="word")
        self.caja_resultados.pack(fill="both", expand=True, pady=(12, 0))
        self.mostrar("Escribí una ciudad y tocá 'Consultar clima'.")
        self.entrada_ciudad.focus()

    def mostrar(self, texto):
        """Reemplaza lo que hay en la caja de resultados por un texto nuevo."""
        self.caja_resultados.config(state="normal")
        self.caja_resultados.delete("1.0", "end")
        self.caja_resultados.insert("end", limpiar_texto(texto).strip("\n"))
        self.caja_resultados.config(state="disabled")
        self.ventana.update_idletasks()  # que se vea ya, antes de seguir

    def leer_ciudad(self):
        ciudad = self.entrada_ciudad.get().strip()
        if ciudad == "":
            messagebox.showwarning("Falta la ciudad", "Escribí una ciudad primero.")
        return ciudad

    def consultar(self):
        ciudad = self.leer_ciudad()
        if ciudad == "":
            return
        self.mostrar(f"Consultando el clima de {ciudad}...")

        clima, texto = ejecutar_y_capturar(consultar_clima, ciudad)
        if clima is not None:
            _, texto_clima = ejecutar_y_capturar(mostrar_clima, clima)
            _, texto_guardado = ejecutar_y_capturar(guardar_en_historial, self.usuario, clima)
            texto += texto_clima + "\n" + texto_guardado
            self.ultimo_clima = clima
        self.mostrar(texto)

    def ver_historial(self):
        ciudad = self.leer_ciudad()
        if ciudad == "":
            return

        # Mismo filtro que en clima.py: solo este usuario y esa ciudad
        resultados = []
        for fila in leer_historial():
            if fila["usuario"] == self.usuario and fila["ciudad"].lower() == ciudad.lower():
                resultados.append(fila)
        if len(resultados) == 0:
            self.mostrar(f"No tenés consultas guardadas para '{ciudad}'.")
            return
        resultados.reverse()  # la más nueva primero

        texto = f"Tus {len(resultados)} consulta(s) de {resultados[0]['ciudad']}:\n\n"
        texto += f"{'Fecha':<12}{'Hora':<10}{'Temp.':>9}{'Humedad':>9}{'Viento':>12}   Condición\n"
        texto += "-" * 75 + "\n"
        for fila in resultados:
            texto += (f"{fila['fecha']:<12}{fila['hora']:<10}"
                      f"{fila['temperatura_c'] + ' °C':>9}"
                      f"{fila['humedad_pct'] + ' %':>9}"
                      f"{fila['viento_kmh'] + ' km/h':>12}   {fila['condicion']}\n")
        self.mostrar(texto)

    def ver_estadisticas(self):
        _, texto = ejecutar_y_capturar(mostrar_estadisticas)
        self.mostrar(texto)

    def consejo_ia(self):
        # Usamos la última ciudad consultada; si no hay, la última del historial
        clima = self.ultimo_clima
        if clima is None:
            clima, _ = ejecutar_y_capturar(ultimo_clima_del_historial, self.usuario)
        if clima is None:
            messagebox.showinfo("Falta el clima", "Primero consultá el clima de una ciudad.")
            return

        self.mostrar(f"Consultando a la IA para {clima['ciudad']}... "
                     "(puede tardar unos segundos)")
        consejo, texto = ejecutar_y_capturar(pedir_consejo, clima)
        if consejo is not None:
            _, texto = ejecutar_y_capturar(mostrar_consejo, clima, consejo)
        else:
            texto = texto.replace("Consultando a la IA... (puede tardar unos segundos)", "")
        self.mostrar(texto)

    def cerrar_sesion(self):
        self.usuario = None
        self.mostrar_pantalla_acceso()


# El programa arranca acá
if __name__ == "__main__":
    ventana = tk.Tk()
    AppGuardianClima(ventana)
    ventana.mainloop()
