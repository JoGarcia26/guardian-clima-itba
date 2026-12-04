# 🌦️ GuardianClima ITBA

Aplicación de consola en Python que consulta el clima actual de cualquier ciudad, guarda un historial de consultas, calcula estadísticas y usa Inteligencia Artificial (Google Gemini) para dar consejos de vestimenta.

Challenge final de Tecnología, ITBA 2026.

> **Equipo:** Thiago Galván, Joaquín García, Sofía Jana Moreyra y Vicente Rodríguez Rapetti

---

## ✨ Funcionalidades

| Menú | Opción | Qué hace |
|---|---|---|
| Acceso | Iniciar sesión | Verifica usuario y contraseña contra `usuarios_simulados.csv`. Máximo 3 intentos. |
| Acceso | Registrarme | Crea un usuario nuevo (verifica que no exista y que la contraseña sea segura). Después entra directo al menú principal. |
| Acceso / Principal | Acerca de | Explica la app y por qué la simulación de contraseñas es insegura. |
| Principal | Consultar clima | Pide el clima a OpenWeatherMap y lo guarda en `historial_global.csv`. |
| Principal | Mi historial por ciudad | Muestra tus consultas de una ciudad, de la más nueva a la más vieja. |
| Principal | Estadísticas globales | Total de consultas, ciudad más consultada, temperatura promedio, máxima y mínima. |
| Principal | Consejo de vestimenta con IA | Gemini recomienda qué ponerse según el clima (última consulta, historial o ciudad nueva). |

## 🧩 Cómo integra los 5 módulos

1. **Programación:** variables, entrada de datos (`input`), menús con `while` e `if/elif`, funciones y varios archivos (módulos).
2. **Análisis de Datos:** cada consulta se guarda en `historial_global.csv`; la app calcula estadísticas y el CSV está listo para hacer gráficos en Excel.
3. **Inteligencia Artificial:** prompt diseñado con instrucción, contexto, datos de entrada, formato de salida y prompt negativo, enviado a Google Gemini.
4. **Ciberseguridad:** validación de contraseñas (5 reglas con feedback y sugerencias), límite de intentos de login y API keys fuera del código.
5. **Cloud y Conectividad:** consume dos APIs en la nube por HTTP con `requests`, el código está en GitHub y se puede ejecutar en Google Colab.

## 📁 Estructura del proyecto

```
guardian-clima-itba/
├── main.py                  # Programa principal: menús (consola)
├── gui.py                   # Versión con ventanas y botones (tkinter)
├── usuarios.py              # Registro, login y validación de contraseñas
├── clima.py                 # API de OpenWeatherMap e historial CSV
├── estadisticas.py          # Estadísticas globales
├── ia.py                    # API de Google Gemini (consejo de vestimenta)
├── config.py                # Lectura de API keys y nombres de archivos
├── requirements.txt         # Librerías necesarias
├── DECISIONES_TECNICAS.md   # Por qué el código está hecho así
├── .env.example             # Plantilla para las API keys
├── .gitignore               # Archivos que NO se suben a GitHub (.env, etc.)
├── GuardianClima_Colab.ipynb# Para ejecutar en Google Colab
├── historial_global.csv     # Se crea solo al hacer la primera consulta
└── usuarios_simulados.csv   # Se crea solo al registrar el primer usuario
```

## ⚙️ Instalación y ejecución (en tu computadora)

Requisitos: Python 3.9 o superior. No hay que "compilar" nada: Python lee el código tal cual, así que **el mismo código anda en Windows, macOS y Linux**. Lo único que cambia son algunos comandos de la terminal.

La app tiene **dos versiones** que usan exactamente las mismas funciones:

- `main.py`: versión de **consola** (menús con números).
- `gui.py`: versión con **ventanas y botones** (hecha con `tkinter`, que ya viene con Python).

### 🍎 macOS / 🐧 Linux (app Terminal)

```bash
# 1. Entrar a la carpeta del proyecto
cd guardian-clima-itba

# 2. Crear un entorno virtual (una "caja" para las librerías) e instalar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Crear el archivo de claves y completarlo (ver la sección siguiente)
cp .env.example .env

# 4. Ejecutar
python main.py      # versión consola
python gui.py       # versión con ventanas
```

> **Ojo en Mac:** el Python que viene con macOS (`/usr/bin/python3`) trae una versión vieja de la librería de ventanas y `gui.py` puede no dejarte escribir. Si te pasa, instalá Python desde python.org o con Homebrew (`brew install python-tk@3.13`) y creá el entorno con ese: `python3.13 -m venv .venv`.

### 🪟 Windows (PowerShell)

En Windows el comando suele ser `python` (o `py`) en vez de `python3`. Al instalar Python desde python.org, tildá **"Add python.exe to PATH"**.

```powershell
# 1. Entrar a la carpeta del proyecto
cd guardian-clima-itba

# 2. Crear el entorno virtual e instalar
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Crear el archivo de claves y completarlo (ver la sección siguiente)
copy .env.example .env
notepad .env

# 4. Ejecutar
python main.py      # versión consola
python gui.py       # versión con ventanas
```

Si PowerShell no deja activar el entorno ("la ejecución de scripts está deshabilitada"), corré una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y probá de nuevo. En la terminal clásica (cmd) se activa con `.venv\Scripts\activate.bat`.

> Cada vez que abras una terminal nueva, activá el entorno (paso 2, la línea de *activate*) antes de ejecutar la app.

## 🔑 Gestión de API keys (¡importante!)

La app necesita dos claves gratuitas. **Nunca se escriben en el código ni se suben a GitHub**: si alguien las ve, puede usarlas a nuestro nombre y agotar el cupo (o generar costos).

### 1. Conseguir las claves

- **OpenWeatherMap:** creá una cuenta en https://openweathermap.org, entrá a *My API keys* y copiá la clave. Ojo: una clave nueva puede tardar hasta 2 horas en activarse (mientras tanto la app avisa "API key no válida").
- **Google Gemini:** entrá a https://aistudio.google.com con tu cuenta de Google, andá a *Get API key* y creá una.

### 2. Guardarlas

**Opción A: archivo `.env` (recomendada en la compu)**

1. Copiá `.env.example` y renombrá la copia a `.env`.
2. Pegá tus claves:
   ```
   OPENWEATHER_API_KEY=tu_clave_de_openweathermap
   GEMINI_API_KEY=tu_clave_de_gemini
   ```
3. Listo. El `.gitignore` evita que `.env` se suba a GitHub.

**Opción B: variables de entorno**

```bash
# macOS / Linux
export OPENWEATHER_API_KEY="tu_clave"
export GEMINI_API_KEY="tu_clave"

# Windows (PowerShell)
$env:OPENWEATHER_API_KEY="tu_clave"
$env:GEMINI_API_KEY="tu_clave"
```

**Opción C: Google Colab**

En el panel **🔑 Secretos** de Colab, agregá `OPENWEATHER_API_KEY` y `GEMINI_API_KEY` y activá *Acceso al notebook*. La app las lee sola.

### 3. (Opcional) Cambiar el modelo de Gemini

Por defecto se usa `gemini-3.5-flash-lite`. Si Google lo da de baja (la app muestra "el modelo no existe"), agregá en el `.env`:

```
GEMINI_MODEL=nombre-del-modelo-nuevo
```

## ☁️ Ejecutar en Google Colab

1. Abrí `GuardianClima_Colab.ipynb` en Colab (*Archivo > Abrir notebook > GitHub*).
2. Cargá las claves en **🔑 Secretos** (opción C).
3. Ejecutá las celdas en orden.

## 📊 Gráficos en Excel

`historial_global.csv` tiene una fila por consulta con estas columnas:

`usuario, ciudad, fecha, hora, temperatura_c, sensacion_termica_c, humedad_pct, viento_kmh, condicion`

Para abrirlo en Excel: **Datos > Obtener datos > Desde texto/CSV**, origen **UTF-8** y delimitador **Coma** (si lo abrís con doble clic, Excel en español puede juntar todo en una sola columna).

- **Barras:** consultas por ciudad → tabla dinámica con `ciudad` en Filas y Cuenta de `ciudad` en Valores.
- **Línea:** evolución de `temperatura_c` según `fecha` y `hora` (filtrando una ciudad).
- **Torta:** proporción de cada `condicion` (cielo claro, nubes, lluvia...) → tabla dinámica con `condicion` en Filas y su cuenta en Valores.

## ⚠️ Aviso de seguridad

Esta app es una **simulación educativa**: los usuarios y contraseñas se guardan **en texto plano** en `usuarios_simulados.csv`. Eso es inseguro: cualquiera que abra el archivo ve todas las contraseñas. En una aplicación real se guarda solo el **hash** de la contraseña (con *salt* y algoritmos lentos como bcrypt o Argon2), se usa HTTPS y se suma MFA. Por eso el archivo **no se sube al repositorio** (está en el `.gitignore`, igual que `historial_global.csv`): cada uno lo genera al registrarse. Igual, **usá únicamente usuarios y contraseñas de prueba**, nunca una contraseña real.

## 🛠️ Tecnologías

- Python 3
- [requests](https://requests.readthedocs.io/) para las llamadas HTTP
- [python-dotenv](https://pypi.org/project/python-dotenv/) para leer el archivo `.env`
- API de [OpenWeatherMap](https://openweathermap.org/current) (clima actual)
- API de [Google Gemini](https://ai.google.dev/) (IA generativa)
- GitHub y Google Colab
