### GuardianClima

Challenge final de Tecnología - ITBA 2026
Thiago Galván, Joaquín García, Sofía Jana Moreyra y Vicente Rodríguez Rapetti

GuardianClima es un programa en Python para consultar el clima de cualquier ciudad. Primero te registrás o iniciás sesión, y después podés consultar el clima actual (lo sacamos de la API de OpenWeatherMap), ver tu historial de consultas por ciudad, ver estadísticas generales y pedirle a la IA de Google (Gemini) un consejo sobre qué ponerte según el clima.

Cada consulta se guarda en historial_global.csv. Con esos datos armamos los gráficos en Excel, que están en graficos_guardianclima.xlsx y en la carpeta graficos_png: uno de barras con las consultas por ciudad, uno de torta con el porcentaje de cada ciudad y uno de línea con cómo cambió la temperatura en Buenos Aires.

Hay dos versiones: main.py, que funciona en la consola con menús, y gui.py, que hicimos con tkinter para tener ventanas y botones. Las dos usan las mismas funciones.

### Cómo lo usamos en el trabajo

En la parte de programación usamos variables, inputs, menús con while e if, funciones, y separamos el código en varios archivos. Para análisis de datos guardamos todo en un CSV, calculamos estadísticas y armamos los gráficos. Para la parte de IA escribimos un prompt con instrucción, contexto, los datos del clima, el formato que queríamos y lo que no tenía que hacer. En ciberseguridad pusimos reglas para las contraseñas, un límite de 3 intentos para entrar y dejamos las API keys fuera del código. Y por el lado de cloud, el programa se conecta a dos APIs en internet, el código está en GitHub y también se puede correr en Google Colab.

### Cómo correrlo

Hace falta Python 3.9 o más nuevo y dos API keys gratis: una de OpenWeatherMap (en openweathermap.org, sección "My API keys"; ojo que puede tardar un par de horas en activarse) y una de Gemini (en aistudio.google.com, "Get API key").

Copiá el archivo .env.example, renombralo a .env y poné tus claves ahí. Ese archivo no se sube a GitHub.

En Mac:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

En Windows es igual, pero el entorno se crea con `python -m venv .venv` y se activa con `.venv\Scripts\activate`.

Para abrir la versión con ventanas se usa `python gui.py` en vez de main.py. En Mac, si la ventana no te deja escribir, es por el Python que viene instalado en la compu, que tiene una versión vieja de tkinter. Se soluciona instalando Python desde python.org.

También se puede correr en Google Colab con el notebook GuardianClima_Colab.ipynb. Ahí las claves se cargan en Secretos en vez de en el .env.

### Aclaración sobre las contraseñas

Las contraseñas se guardan en texto plano en usuarios_simulados.csv porque es una simulación para el trabajo. En una app real eso no se hace: se guarda un hash de la contraseña para que nadie pueda leerla aunque abra el archivo. Por eso ni ese archivo ni el historial están subidos al repositorio.

En DECISIONES_TECNICAS.md explicamos con más detalle por qué hicimos el código de esta forma.
