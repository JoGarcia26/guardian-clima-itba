# GuardianClima

Challenge final de Tecnología - ITBA 2026
Thiago Galván, Joaquín García, Sofía Jana Moreyra y Vicente Rodríguez Rapetti

Programa en Python para consultar el clima de cualquier ciudad. Te registrás o iniciás sesión y después podés consultar el clima (usamos la API de OpenWeatherMap), ver tu historial por ciudad, ver estadísticas de todas las consultas y pedirle a Gemini un consejo de qué ponerte según el clima que hace.

Las consultas se van guardando en historial_global.csv y con eso hicimos los gráficos en Excel (están en graficos_guardianclima.xlsx y en la carpeta graficos_png).

Está la versión de consola (main.py) y también hicimos una con ventanas usando tkinter (gui.py). Las dos hacen lo mismo.

## Cómo usarlo

Hace falta Python 3.9 o más nuevo y dos API keys gratis: una de OpenWeatherMap (openweathermap.org, en "My API keys", ojo que puede tardar un par de horas en activarse) y una de Gemini (aistudio.google.com, "Get API key").

Copiá el archivo .env.example, renombralo a .env y poné tus claves ahí. Ese archivo no se sube a GitHub.

En Mac:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

En Windows es igual pero con `python -m venv .venv` y para activar `.venv\Scripts\activate`.

Para abrir la versión con ventanas se usa `python gui.py` en vez de main.py. En Mac, si la ventana no te deja escribir, es por el Python que viene con la compu (tiene un tkinter viejo). Instalando Python desde python.org se soluciona.

También se puede correr en Google Colab con el notebook GuardianClima_Colab.ipynb. Ahí las claves se ponen en Secretos en vez de en el .env.

## Aclaración

Las contraseñas se guardan en texto plano en usuarios_simulados.csv porque es una simulación para el trabajo. En una app real eso no se hace, se guarda un hash de la contraseña. Por eso ese archivo (y el historial) no están en el repo.

En DECISIONES_TECNICAS.md explicamos un poco más por qué hicimos el código así.
