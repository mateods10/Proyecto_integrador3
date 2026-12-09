# BATTLE COLOR 1V1

## Descripción del proyecto

BATTLE COLOR 1V1 es un videojuego local para dos jugadores que compiten simultáneamente por pintar la mayor cantidad de casillas antes de que termine el tiempo.

El proyecto integra **Python y Pygame** para la interfaz y las mecánicas del juego, y **C++** para validar el historial, acumular estadísticas y ordenar el ranking. Los resultados se conservan en un archivo CSV para mantener las puntuaciones después de cerrar el programa.

Proyecto académico de la **Universidad Internacional del Ecuador (UIDE)**, carrera de **Ingeniería en Inteligencia Artificial**.

## Integrantes — Equipo 3

- Matias Valle.
- Mateo Sanchez.
- Raul Granada.

## Características

- Partidas simultáneas de dos jugadores en una misma computadora.
- Tablero de **12 filas por 16 columnas** y partidas de **45 segundos**.
- Cuatro mapas seleccionables, definidos en archivos JSON, con vistas previas y obstáculos.
- Nombres personalizados mediante el botón **CAMBIAR JUGADORES**.
- Cuenta regresiva de **5 a 1**, con los nombres y controles de los participantes.
- Colisiones entre jugadores y con los obstáculos de la arena.
- Skins para los jugadores, fondos de pantalla y menú animado con GIF cuando el recurso está disponible.
- Pantalla de resultado con ganador o empate.
- Opción de volver a jugar conservando los nombres y seleccionando un mapa.
- Historial persistente y pantalla **SCORE** con barra de desplazamiento y rueda del ratón.

## Controles y objetivo

| Jugador | Mantener pulsada | Al soltar |
| --- | --- | --- |
| Rojo o nombre personalizado | **Espacio** para avanzar | Gira y cambia el sentido de giro |
| Azul o nombre personalizado | **Enter** para avanzar | Gira y cambia el sentido de giro |

Los jugadores participan al mismo tiempo; no hay turnos. Gana quien tenga más casillas pintadas al terminar la partida. Si ambos tienen el mismo puntaje, se registra **EMPATE**.

En la pantalla SCORE, la rueda del ratón o la barra permiten recorrer la clasificación. **ESC** y **VOLVER** permiten regresar a la pantalla anterior.

## Tecnologías utilizadas

| Tecnología | Uso |
| --- | --- |
| Python 3.13 | Lógica del juego e integración con C++ |
| Pygame | Ventana, eventos, controles, dibujos y colisiones |
| Pillow | Lectura de fotogramas y duraciones de GIF |
| C++20 | Lectura, validación y procesamiento del historial |
| CSV | Persistencia de las partidas |
| JSON | Configuración de los mapas |
| CMake, CLion y MinGW | Compilación del módulo de C++ |
| Git y GitHub | Control de versiones y publicación del proyecto |

## Requisitos

La integración actual está configurada para **Windows**. Antes de comenzar, instala:

- **Python 3.13**, utilizado para ejecutar el juego.
- **CLion**, con CMake y una herramienta de compilación configurados.
- **MinGW con soporte para C++20**, utilizado para compilar el módulo de ranking.

Pygame y Pillow se instalan en el paso 2. Los demás módulos de Python utilizados pertenecen a su biblioteca estándar.

## Compilación y ejecución

### 1. Descargar y abrir el proyecto

Descarga el repositorio completo o clónalo con Git. Si descargas un ZIP, extráelo antes de continuar.

La **raíz del proyecto** es la carpeta que contiene `CMakeLists.txt`, `python_juego`, `assets` y `mapas`. Abre una terminal de PowerShell en esa carpeta. Todos los comandos siguientes se ejecutan desde allí.

Conserva los archivos de recursos y las rutas indicadas en los mapas JSON. El juego necesita las imágenes, celdas, tipografías y configuraciones incluidas en el proyecto.

### 2. Instalar las dependencias de Python

Comprueba que Python 3.13 esté instalado:

```powershell
py -3.13 --version
```

Instala las bibliotecas en esa misma versión de Python:

```powershell
py -3.13 -m pip install pygame Pillow
```

### 3. Configurar y compilar C++ en CLion

1. Abre en CLion la raíz del proyecto y carga su archivo `CMakeLists.txt`.
2. En **Settings > Build, Execution, Deployment > Toolchains**, selecciona o configura la herramienta **MinGW** y comprueba que el compilador y CMake estén detectados.
3. En **Settings > Build, Execution, Deployment > CMake**, utiliza un perfil **Debug** cuya carpeta de compilación sea `cmake-build-debug`.
4. Recarga la configuración de CMake y espera a que termine sin errores.
5. Selecciona el objetivo **Proyecto_integrador** y compílalo con la acción **Build** de CLion.

El resultado esperado es este archivo, dentro de la raíz del proyecto:

```text
cmake-build-debug/Proyecto_integrador.exe
```

Para volver a compilar desde una terminal con CMake disponible, después de configurar el proyecto en CLion, también puedes utilizar:

```powershell
cmake --build cmake-build-debug --target Proyecto_integrador
```

Este comando reutiliza la configuración de CMake ya generada. Si `cmake` no se reconoce en PowerShell, utiliza la acción Build de CLion.

### 4. Revisar la conexión con el ejecutable

En `python_juego/main.py`, busca la función `ejecutar_ranking()` y verifica:

- **Ejecutable:** la ruta debe coincidir con `cmake-build-debug/Proyecto_integrador.exe`.
- **carpeta_mingw:** debe apuntar a la carpeta `bin` de la instalación de MinGW de tu equipo, donde se encuentran el compilador y sus bibliotecas de ejecución. La ruta configurada en el código puede corresponder a otra versión de CLion.

Si tu perfil de compilación genera el ejecutable en otro lugar, ajusta su ruta en `ejecutar_ranking()` antes de abrir SCORE.

### 5. Ejecutar el juego

Desde la raíz del proyecto:

```powershell
py -3.13 python_juego/main.py
```

Debe aparecer el menú principal de BATTLE COLOR 1V1. Python abre la interfaz; el ejecutable de C++ se utiliza cuando se consulta SCORE.

### 6. Comenzar una partida y comprobar el ranking

1. Usa **CAMBIAR JUGADORES** para escribir los nombres. Si no los cambias, se utilizan Rojo y Azul.
2. Pulsa **JUGAR** y selecciona una arena.
3. Lee los controles durante la cuenta regresiva.
4. Termina una partida para que se agregue su resultado a `data/historial.csv`.
5. Abre **SCORE** y comprueba que se muestren las estadísticas de los jugadores.

El historial se crea al guardar resultados si todavía no existe. Para conservar las puntuaciones entre sesiones, mantén el archivo `data/historial.csv`.

### Solución de problemas frecuentes

| Problema | Qué revisar |
| --- | --- |
| No se encuentra `Proyecto_integrador.exe` | Compila el objetivo de C++ y comprueba la carpeta y el nombre del ejecutable. |
| C++ no se puede ejecutar o faltan DLL de MinGW | Revisa `carpeta_mingw` y utiliza la instalación de MinGW con la que compilaste. |
| `ModuleNotFoundError` para Pygame o PIL | Instala las dependencias con `py -3.13 -m pip install pygame Pillow` y ejecuta con `py -3.13`. |
| No se encuentra una imagen, fuente o mapa | Comprueba que descargaste el repositorio completo y que las rutas coincidan con las usadas en el código y los JSON. |
| `PermissionError` al guardar el CSV | Cierra el historial si está abierto en Excel u otra aplicación y comprueba los permisos de escritura de la carpeta. |

## Integración entre Python y C++

1. Python guarda el resultado en `data/historial.csv` sin borrar las partidas anteriores.
2. Al abrir SCORE, Python ejecuta el programa de C++ mediante `subprocess.run`, utilizando la raíz del proyecto como directorio de trabajo.
3. C++ lee y valida las partidas, construye las listas enlazadas, acumula los resultados por jugador y ordena la clasificación.
4. Python interpreta la salida estándar y muestra el ranking dentro del juego.

Cada consulta reconstruye las listas a partir del CSV. La persistencia depende del archivo; los nodos de C++ se liberan al finalizar el procesamiento.

## Historial y ranking

El CSV utiliza el siguiente encabezado:

```csv
id_partida,jugador1,puntaje1,jugador2,puntaje2,ganador,fecha
```

Ejemplo de una partida:

```csv
1,Mateo,35,Jose,28,Mateo,2026-12-09
```

Para cada nombre, el ranking acumula **partidas jugadas, victorias y puntos totales**. Las partidas empatadas suman puntos y partidas, pero no victorias.

El orden de clasificación es:

1. Mayor cantidad de puntos totales.
2. Mayor cantidad de victorias.
3. Nombre en orden ascendente.

La coincidencia de nombres en C++ distingue mayúsculas: `Mateo` y `mateo` se consideran jugadores diferentes. Para continuar acumulando en el mismo registro, utiliza el mismo nombre.

El lector omite filas con campos vacíos, datos numéricos inválidos, identificadores no positivos, puntajes fuera del rango permitido, una suma de puntajes superior a 192 o un ganador que no coincide con el resultado.

## Código fuente y recursos

| Archivo o carpeta | Contenido |
| --- | --- |
| `python_juego/main.py` | Interfaz, estados, controles, mapas y comunicación con C++ |
| `main.cpp` | Punto de entrada del módulo de C++ |
| `ranking.cpp` | Validación, acumulación, ordenamiento y liberación de nodos |
| `nodo.h` | Estructuras `Partida`, `Jugador` y sus nodos |
| `mapas/` | Archivos JSON con tableros, obstáculos y posiciones iniciales |
| `assets/` | Fondos, animaciones, skins, celdas y tipografías |
| `data/historial.csv` | Resultados persistentes de las partidas |

## Estructuras de datos

Se utilizan dos **listas simplemente enlazadas**: una para las partidas válidas y otra para los jugadores. El historial se amplía mediante un puntero al último nodo. Los jugadores se buscan por nombre y se actualizan o se agregan al comienzo de su lista.

El ranking se ordena mediante **inserción sobre la lista enlazada**, reutilizando los mismos nodos. La memoria dinámica se reserva con `new` y se libera mediante recorridos con `delete`.


## Declaración de autoría y uso de inteligencia artificial

El proyecto fue desarrollado como parte de las actividades académicas del equipo. Se reconocen las contribuciones de sus integrantes y los recursos externos utilizados.

Se utilizó **ChatGPT de OpenAI** como apoyo para explicar conceptos, revisar y depurar código, proponer implementaciones, preparar documentación y elaborar pruebas y análisis técnicos. También se utilizaron herramientas de inteligencia artificial como apoyo en la preparación de recursos visuales.

Los integrantes son responsables de revisar, comprender y validar el código, los resultados y el contenido presentado.

## Créditos y referencias

- [Documentación de Python](https://docs.python.org/3.13/).
- [Manual de CMake](https://cmake.org/cmake/help/latest/manual/cmake.1.html): compilación desde la terminal.
- [Tutorial de CMake en CLion](https://www.jetbrains.com/help/clion/quick-cmake-tutorial.html): configuración y compilación del proyecto.
- [Pygame](https://www.pygame.org/docs/): biblioteca para el desarrollo del videojuego.
- [Pillow](https://pillow.readthedocs.io/): procesamiento de imágenes y fotogramas de GIF.
- [Pixelify Sans](https://github.com/eifetx/Pixelify-Sans): tipografía de The Pixelify Sans Project Authors, distribuida bajo la [SIL Open Font License 1.1](https://raw.githubusercontent.com/google/fonts/main/ofl/pixelifysans/OFL.txt).

Los fondos, skins y animaciones fueron integrados por el equipo. Antes de publicar, deben incorporarse aquí los autores, enlaces y licencias de cualquier recurso visual de terceros que se haya utilizado, conservando los avisos de licencia correspondientes.

## Licencia

El código fuente del proyecto se distribuye bajo la **licencia MIT** y debe acompañarse de su texto en un archivo `LICENSE`. Las bibliotecas, tipografías y otros recursos externos conservan sus respectivas licencias.

## Finalidad académica

Proyecto elaborado con fines educativos para aplicar programación modular, integración entre lenguajes, persistencia de datos, estructuras dinámicas y diseño de interfaces.
