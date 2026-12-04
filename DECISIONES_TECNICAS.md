# Decisiones técnicas de GuardianClima

Este documento explica **por qué** el código está hecho así. Sirve para justificar cada decisión en la entrega y para preparar una posible defensa oral.

## 1. Organización del código (Bloque 1.5: modularidad y funciones)

- **Un archivo por tema** (`usuarios.py`, `clima.py`, `estadisticas.py`, `ia.py`, `config.py`) y `main.py` solo con los menús. Así cada parte se entiende y se prueba por separado, y `main.py` se lee como un "índice" de la app.
- **Cada función hace una sola cosa** (por ejemplo `consultar_clima` trae los datos y `mostrar_clima` los imprime). Eso permite reutilizarlas: `opcion_consultar_clima` se usa tanto en la opción 1 como dentro del consejo de IA.
- `if __name__ == "__main__":` hace que el menú arranque solo cuando se ejecuta `main.py`, y no cuando otro archivo lo importa.

## 2. Conceptos de Python que se usan y dónde

| Concepto del curso | Dónde está en el código |
|---|---|
| Variables y tipos (str, int, float, bool) | `LARGO_MINIMO`, `MAX_INTENTOS`, las "banderas" `tiene_mayuscula`, etc. |
| Entrada de datos (`input`) y conversión (`int`, `float`) | `leer_opcion` en `main.py`, `ultimo_clima_del_historial` |
| Operaciones (aritméticas, comparación, `round`) | Viento de m/s a km/h (`* 3.6`), promedio de temperaturas |
| Estructuras de control (`if/elif/else`) | Menús, validación de contraseña, códigos de error HTTP |
| Ciclos (`while`, `for`) | `while True` de los menús, `while intentos < MAX_INTENTOS` del login, `for letra in contrasena` |
| Funciones con parámetros y `return` | Todas las funciones; por ejemplo `validar_contrasena(contrasena)` devuelve la lista de errores |
| Estructuras de datos: listas | Lista de errores de la contraseña, lista de filas del historial |
| Estructuras de datos: diccionarios | Cada consulta de clima es un dict; `consultas_por_ciudad` cuenta ciudades |
| Archivos (persistencia) | `open(..., "a")` para agregar sin borrar, `open(..., "r")` para leer, módulo `csv` |
| Manejo de errores (`try/except`) | Entradas inválidas, archivos, conexión, respuestas de las APIs |

## 3. Por qué el módulo `csv` y no pandas

El historial y los usuarios son tablas chicas. Con `csv.DictReader` y `csv.DictWriter` cada fila es un diccionario con nombres de columna, que es lo que vimos en el bloque 1.6, y no hace falta instalar nada. Los cálculos (contar, sumar, máximo) se hacen con un `for`, igual que lo haríamos con `CONTAR.SI`, `PROMEDIO` y `MAX` en Excel.

**Modo `"a"` (append):** cada consulta nueva se agrega al final del archivo sin borrar las anteriores. El encabezado se escribe solo la primera vez (cuando el archivo todavía no existe).

**Columnas separadas para `fecha` y `hora`, y números sin unidades:** así Excel reconoce las temperaturas como números y se pueden graficar sin limpieza manual.

## 4. Ciberseguridad

- **5 criterios de contraseña** (largo mínimo de 8, mayúscula, minúscula, número y carácter especial; además no puede tener espacios). La rúbrica pide al menos 3. Se muestran **todas** las reglas que fallan juntas, así el usuario no tiene que adivinar, y después se dan sugerencias basadas en el módulo (longitud, frases de contraseña, no reutilizar, gestor de contraseñas).
- **Confirmar la contraseña** dos veces para evitar errores de tipeo.
- **Máximo 3 intentos de login** para frenar ataques de fuerza bruta.
- **Mismo mensaje** si el usuario no existe o si la contraseña está mal: así un atacante no puede averiguar qué usuarios existen.
- **Contraseñas en texto plano = simulación insegura**, y se explica en "Acerca de" y en el README. En una app real se guarda solo el *hash* (función de un solo sentido) con *salt*, usando algoritmos lentos como bcrypt o Argon2.
- **API keys fuera del código:** se leen de variables de entorno, del archivo `.env` (que está en el `.gitignore`) o de los Secretos de Colab. Si estuvieran en el código, quedarían públicas al subirlo a GitHub.
- **La clave de Gemini viaja en un header** (`x-goog-api-key`) y no en la URL, para que no quede escrita en historiales ni logs.

## 5. Cloud y conectividad

- **Librería `requests`:** `requests.get` para OpenWeatherMap (pedimos datos) y `requests.post` para Gemini (le mandamos el prompt). Los parámetros se pasan con `params=` y `json=` para que `requests` arme la URL y el cuerpo correctamente.
- **`timeout`:** si el servidor no responde, la app no se queda colgada para siempre.
- **Códigos de estado HTTP:** 200 = OK, 401 = clave inválida, 404 = no encontrado (ciudad o modelo), 429 = demasiadas consultas, 5xx = falla del servidor. Cada uno tiene su mensaje claro.
- **GitHub** guarda el código y su historial de versiones; **Google Colab** lo ejecuta en la nube sin instalar nada (modelo SaaS/PaaS visto en el módulo de Cloud).

## 6. Inteligencia Artificial

- **IA generativa con un LLM (Gemini)**, consumido por API, como vimos con la API de Google Cloud Natural Language.
- **Diseño del prompt** con los 4 elementos del módulo: *instrucción* (recomendar ropa), *contexto* (estudiante en Argentina que pasa el día afuera), *datos de entrada* (temperatura, sensación térmica, humedad, viento y condición reales) e *indicador de resultado* (4 líneas fijas + una justificación). Además, un *prompt negativo*: no inventar datos y no pasar de 80 palabras.
- **Datos flexibles:** el consejo se puede pedir con la última consulta de la sesión, con la última del historial o con una ciudad nueva.
- **Aviso al usuario** de que la respuesta es generada por IA y puede equivocarse ("que genere algo no significa que sea correcto").
- **Respuesta vacía:** si Gemini bloquea la respuesta o la devuelve vacía, se avisa en lugar de mostrar nada.

## 7. Usabilidad

- `leer_opcion` repite la pregunta hasta que se escriba un número válido, así la app nunca se rompe por un error de tipeo.
- Después de cada opción hay una pausa ("Presioná ENTER") para poder leer el resultado.
- `Ctrl + C` cierra la app con un saludo en lugar de mostrar un error.
- Después de registrarse se entra directo al menú principal.

## 8. Limitaciones conocidas (para la sección "Desafíos" del documento)

- Las contraseñas se guardan en texto plano (es parte de la consigna de simulación).
- La búsqueda por nombre de ciudad de OpenWeatherMap está marcada como "deprecada" por el proveedor (sigue funcionando); la alternativa sería su API de Geocoding.
- Los nombres de los modelos de Gemini cambian seguido; por eso el modelo se puede cambiar con `GEMINI_MODEL` sin tocar el código.
- Si dos personas usan el mismo CSV a la vez desde distintas computadoras, no se sincroniza (habría que usar una base de datos en la nube).
