# GuardianClima ITBA

Trabajo para el Challenge final de Tecnología (ITBA 2026).

Integrantes: Thiago Galván, Joaquín García, Sofía Jana Moreyra y Vicente Rodríguez Rapetti.

## Qué hace

Es un programa en Python que te muestra el clima actual de la ciudad que quieras. Para usarlo primero te tenés que registrar o iniciar sesión. Después podés:

- Consultar el clima de una ciudad (lo sacamos de la API de OpenWeatherMap). Cada consulta queda guardada en `historial_global.csv`.
- Ver tu historial de consultas de una ciudad, de la más nueva a la más vieja.
- Ver estadísticas de todas las consultas: cuántas hay, cuál es la ciudad más consultada y la temperatura promedio, máxima y mínima.
- Pedirle a la IA (Google Gemini) un consejo de qué ponerte según el clima.

Hay dos formas de usarlo: `main.py` es la versión de consola, con menús de números, y `gui.py` es una versión con ventanas y botones que hicimos con tkinter. Las dos usan las mismas funciones, solo cambia cómo se ve.

## Los 5 módulos del curso

- Programación: variables, inputs, menús con while e if, funciones y el código dividido en varios archivos.
- Análisis de datos: el historial se guarda en un CSV, calculamos estadísticas y con ese CSV armamos los gráficos en Excel.
- Inteligencia artificial: armamos el prompt con instrucción, contexto, datos de entrada, formato de salida y un prompt negativo, y se lo mandamos a Gemini.
- Ciberseguridad: la contraseña tiene que cumplir varias reglas (largo, mayúscula, minúscula, número, símbolo, sin espacios), hay un máximo de 3 intentos para entrar y las API keys no están en el código.
- Cloud y conectividad: usamos dos APIs en la nube con la librería requests, el código está en GitHub y también se puede correr en Google Colab.

## Archivos

- `main.py`: el programa principal (versión consola)
- `gui.py`: la versión con ventanas
- `usuarios.py`: registro, login y validación de contraseñas
- `clima.py`: consulta a OpenWeatherMap y manejo del historial
- `estadisticas.py`: cálculo de las estadísticas
- `ia.py`: consulta a Gemini para el consejo de ropa
- `config.py`: lee las API keys y los nombres de los archivos
- `DECISIONES_TECNICAS.md`: explicamos por qué hicimos algunas cosas de cierta forma
- `graficos_guardianclima.xlsx` y la carpeta `graficos_png`: los gráficos
- `GuardianClima_Colab.ipynb`: para correrlo en Colab

`usuarios_simulados.csv` e `historial_global.csv` se crean solos cuando usás el programa y no están subidos al repo.

## Cómo correrlo

Necesitás Python 3.9 o más nuevo. No hay que compilar nada, el mismo código anda en Windows y en Mac. Lo único que cambia son los comandos.

Primero descargá el proyecto:

```
git clone https://github.com/JoGarcia26/guardian-clima-itba.git
cd guardian-clima-itba
```

En Mac (desde la Terminal):

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Para la versión con ventanas, en vez de `python main.py` usá `python gui.py`.

Ojo en Mac: el Python que trae la Mac de fábrica tiene una versión vieja de tkinter y la ventana puede no dejarte escribir. A nosotros nos pasó. Se arregla instalando Python desde python.org o con Homebrew (`brew install python-tk@3.13`) y creando el entorno con `python3.13 -m venv .venv`.

En Windows (desde PowerShell). Cuando instalen Python, tilden la opción "Add python.exe to PATH":

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
notepad .env
python main.py
```

Si PowerShell no te deja activar el entorno, corré una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. Si usás cmd en vez de PowerShell, se activa con `.venv\Scripts\activate.bat`.

Cada vez que abras una terminal nueva hay que volver a activar el entorno antes de correr el programa.

## API keys

El programa necesita dos claves, las dos son gratis:

- OpenWeatherMap: te creás una cuenta en openweathermap.org y la copiás de "My API keys". Tené en cuenta que una clave nueva puede tardar hasta 2 horas en empezar a funcionar.
- Gemini: entrás a aistudio.google.com con tu cuenta de Google y vas a "Get API key".

Las claves van en el archivo `.env` (lo creás copiando `.env.example`):

```
OPENWEATHER_API_KEY=tu_clave
GEMINI_API_KEY=tu_clave
```

El `.env` está en el `.gitignore`, así que no se sube a GitHub. Las claves no tienen que estar nunca en el código, porque si alguien las ve las puede usar con nuestra cuenta.

En Colab no se usa el `.env`: las claves se cargan en la sección de Secretos (el ícono de la llave) con esos mismos nombres, y hay que activarles el acceso al notebook.

Si en algún momento Google saca el modelo de Gemini que usamos (`gemini-3.5-flash-lite`), se puede cambiar agregando `GEMINI_MODEL=otro-modelo` en el `.env`.

## Gráficos en Excel

Los gráficos salen de `historial_global.csv`. Para abrirlo en Excel conviene ir a Datos > Obtener datos > Desde texto/CSV y elegir UTF-8 y coma como delimitador, porque si lo abrís con doble clic a veces queda todo en una sola columna.

Hicimos tres gráficos:

- Barras: cuántas consultas tiene cada ciudad. Lo contamos con `CONTAR.SI`.
- Torta: qué porcentaje de las consultas es de cada ciudad, con la misma tabla.
- Línea: cómo fue cambiando la temperatura de Buenos Aires según la fecha y la hora de cada consulta.

## Sobre la seguridad

Las contraseñas se guardan tal cual en `usuarios_simulados.csv`, sin ningún tipo de protección. Lo hicimos así porque es una simulación para el trabajo, pero en una app de verdad esto está mal: cualquiera que abra el archivo ve todas las contraseñas. Lo correcto es guardar solo un hash de la contraseña (con salt y algo como bcrypt), usar HTTPS y agregar un segundo factor. Por eso ese archivo no está en el repo, y recomendamos usar solo contraseñas de prueba.
