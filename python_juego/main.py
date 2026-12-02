# ===== IMPORTACIONES =====
import csv
import math
import os
import subprocess
import sys
import json
from datetime import datetime
from pathlib import Path
import pygame

# ===== CONFIGURACION DEL JUEGO =====
pygame.init()

# Ventana y fuentes
pygame.display.set_caption("Color Battle")
screen = pygame.display.set_mode((1040, 880))
clock = pygame.time.Clock()
fuente = pygame.font.SysFont("Arial", 32)
fuenteG = pygame.font.SysFont("Arial", 100)

fuente_titulo = pygame.font.SysFont("Arial", 86, bold=True)
texto_ganador = fuenteG.render("", True, (255, 255, 255))

# Tablero y margenes
celdas = 60
filas = 12
columnas = 16
margen = 40
altura_hud = 120
origen_x = margen
origen_y = altura_hud

# Colores
fondo = (35, 40, 50)
grid = (90, 95, 105)
color_obstaculo = (35, 200, 50)

# Configuración de jugadores
radio = 25
rojo = (255, 60, 60)
azul = (60, 120, 255)
celda_rojo = (255, 100, 100)
celda_azul = (100, 150, 255)
nombre_jugador1 = "Rojo"
nombre_jugador2 = "Azul"

# Movimiento y duracion
velocidad = 400
velocidad_giro1 = 300
velocidad_giro2 = 300
duracion = 5
tiempo_restante = duracion
terminado = False
cuenta_regresiva = 0

# Menu inicial
en_menu = True
boton_jugar = pygame.Rect(370, 405, 300, 70)
boton_score_menu = pygame.Rect(370, 500, 300, 70)

# Menu de mapas
elegir_mapa = True
boton_mapa1 = pygame.Rect(370, 300, 300, 70)
boton_mapa2 = pygame.Rect(370, 400, 300, 70)
boton_mapa3 = pygame.Rect(370, 500, 300, 70)
boton_mapa4 = pygame.Rect(370, 600, 300, 70)

# Botones de la pantalla final
boton_reiniciar = pygame.Rect(370, 540, 300, 70)
boton_score = pygame.Rect(370, 630, 300, 70)
boton_volver = pygame.Rect(800, 780, 200, 70)
mostrando_score = False
datos_score =[]
error_score = ""
# Desplazamiento del ranking
scroll_score = 0
filas_score_visibles = 6

carril_score = pygame.Rect(925, 330, 12, 330)
arrastrando_score = False
desfase_score = 0

fuente_score = pygame.font.SysFont("Arial",26)
# ===== MAPA Y OBSTACULOS =====

# ===== CARGAR FONDOS =====
def cargar_fondo(nombre_archivo):
    ruta = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "fondos"
            / nombre_archivo
    )

    imagen = pygame.image.load(str(ruta)).convert()

    ancho, alto = screen.get_size()

    escala = max(
        ancho / imagen.get_width(),
        alto / imagen.get_height()
    )

    imagen = pygame.transform.smoothscale(
        imagen,
        (
            math.ceil(imagen.get_width() * escala),
            math.ceil(imagen.get_height() * escala)
        )
    )

    fondo_ajustado = pygame.Surface((ancho, alto)).convert()

    x = (ancho - imagen.get_width()) // 2
    y = (alto - imagen.get_height()) // 2

    fondo_ajustado.blit(imagen, (x, y))

    return fondo_ajustado


# Cargar las cinco imagenes una sola vez.
fondos = {
    "inicio": cargar_fondo("menu_principal.png"),
    "nombres": cargar_fondo("nombres_de_jugadores.png"),
    "mapas": cargar_fondo("seleccion_de_mapas.png"),
    "score": cargar_fondo("ranking.png"),
    "final": cargar_fondo("final_de_partida.png")
}

# Capa transparente para oscurecer las imagenes.
capa_oscura = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
capa_oscura.fill((8, 12, 24, 100))


def dibujar_fondo_menu(pantalla):
    screen.blit(fondos[pantalla], (0, 0))
    screen.blit(capa_oscura, (0, 0))
# ===== ESTILO DE LOS BOTONES =====
def dibujar_boton(rectangulo, texto):
    encima = rectangulo.collidepoint(pygame.mouse.get_pos())

    if encima:
        color_fondo = (35, 65, 45)
        color_borde = (180, 255, 130)
    else:
        color_fondo = (20, 30, 40)
        color_borde = (100, 190, 80)

    # Sombra
    sombra = rectangulo.move(0, 5)
    pygame.draw.rect(
        screen, (8, 12, 18), sombra, border_radius=15
    )

    # Fondo del boton
    pygame.draw.rect(
        screen, color_fondo, rectangulo, border_radius=15
    )

    # Borde
    pygame.draw.rect(
        screen,
        color_borde,
        rectangulo,
        width=2,
        border_radius=15
    )

    # Texto centrado
    imagen_texto = fuente.render(
        texto, True, (240, 255, 235)
    )

    screen.blit(
        imagen_texto,
        imagen_texto.get_rect(center=rectangulo.center)
    )
# ===== GENERAR MAPA =====

def cargar_mapa(nombre_archivo):
    carpeta_proyecto = Path(__file__).resolve().parent.parent
    ruta = carpeta_proyecto / "mapas" / nombre_archivo

    with open(ruta, "r", encoding="utf-8") as archivo:
        datos_mapa = json.load(archivo)

    mapa = datos_mapa["tablero"]

    tablero = []

    for fila in mapa:
        nueva_fila = []

        for celda in fila:
            nueva_fila.append(int(celda))

        tablero.append(nueva_fila)

    obstaculos = []

    for obstaculo in datos_mapa["obstaculos"]:
        puntos = []

        for punto in obstaculo["vertices"]:
            puntos.append(tuple(punto))

        obstaculos.append(puntos)

    return datos_mapa, mapa, tablero, obstaculos


# ===== COLISIONES ENTRE JUGADORES =====
def detectar_colision_jugadores(x1, y1, x2, y2, radio):
    dx = x2 - x1
    dy = y2 - y1
    distancia = math.hypot(dx, dy)

    if distancia < 2 * radio and distancia != 0:
        nx = dx / distancia
        ny = dy / distancia
        profundidad = 2 * radio - distancia
        return nx, ny, profundidad

    return None

def resolver_colision_jugadores(x1, y1, x2, y2, radio):
    colision = detectar_colision_jugadores(x1, y1, x2, y2, radio)

    if colision is not None:
        nx, ny, profundidad = colision
        correccion = profundidad / 2
        x1 -= nx * correccion
        y1 -= ny * correccion
        x2 += nx * correccion
        y2 += ny * correccion

    return x1, y1, x2, y2


# ===== COLISIONES CON OBSTACULOS =====
def detectar_colision_obstaculos(px1, py1, a, b, radio):
    ax, ay = a
    bx, by = b
    vx = bx - ax
    vy = by - ay
    x = px1 - ax
    y = py1 - ay

    t = (x * vx + y * vy) / (vx ** 2 + vy ** 2)
    t = max(0, min(1, t))
    cx = ax + t * vx
    cy = ay + t * vy

    dx = px1 - cx
    dy = py1 - cy
    distancia = math.hypot(dx, dy)

    if distancia < radio and distancia != 0:
        nx = dx / distancia
        ny = dy / distancia
        profundidad = radio - distancia
        return nx, ny, profundidad

    return None

def resolver_colision_obstaculos(px1, py1, a, b, radio):
    colision = detectar_colision_obstaculos(px1, py1, a, b, radio)

    if colision is not None:
        nx, ny, profundidad = colision
        px1 += nx * profundidad
        py1 += ny * profundidad

    return px1, py1


# ===== GUARDAR RESULTADOS EN CSV =====
def guardar_resultado(puntaje1, puntaje2):
    ruta = (
            Path(__file__).resolve().parent.parent / "data" / "historial.csv"
    )
    ruta.parent.mkdir(parents=True, exist_ok=True)

    encabezado = [
        "id_partida", "jugador1", "puntaje1", "jugador2",
        "puntaje2", "ganador", "fecha"
    ]

    if puntaje1 > puntaje2:
        ganador = nombre_jugador1
    elif puntaje2 > puntaje1:
        ganador = nombre_jugador2
    else:
        ganador = "EMPATE"

    # Obtener el ultimo identificador registrado
    ultimo_id = 0
    if ruta.exists():
        with ruta.open("r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                try:
                    id_actual = int(fila["id_partida"])
                    ultimo_id = max(ultimo_id, id_actual)
                except (ValueError, KeyError, TypeError):
                    continue

    nuevo_id = ultimo_id + 1
    fecha = datetime.now().strftime("%Y-%m-%d")
    archivo_nuevo = not ruta.exists() or ruta.stat().st_size == 0

    # Agregar la partida sin borrar las anteriores
    with ruta.open("a", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)

        if archivo_nuevo:
            escritor.writerow(encabezado)

        escritor.writerow([
            nuevo_id,
            nombre_jugador1,
            puntaje1,
            nombre_jugador2,
            puntaje2,
            ganador,
            fecha
        ])

    print(f"Partida {nuevo_id} guardada correctamente.")
    return nuevo_id

# ===== EJECUTAR RANKING DE C++ =====
def ejecutar_ranking():
    carpeta_proyecto = Path(__file__).resolve().parent.parent
    ejecutable = (
            carpeta_proyecto / "cmake-build-debug" / "Proyecto_integrador.exe"
    )
    carpeta_mingw = Path(
        r"C:\Program Files\JetBrains\CLion 2026.2.2\bin\mingw\bin"
    )

    if not ejecutable.is_file():
        print(f"No se encontro el ejecutable: {ejecutable}")
        print("Compila primero Proyecto_integrador en CLion.")
        return

    # Indicar donde estan las DLL de MinGW
    entorno = os.environ.copy()
    entorno["PATH"] = (
            str(carpeta_mingw) + os.pathsep + entorno.get("PATH", "")
    )

    try:
        resultado = subprocess.run(
            [str(ejecutable)],
            cwd=str(carpeta_proyecto),
            env=entorno,
            check=True,
            capture_output = True,
            text = True,
            errors = "replace"

        )
        print(resultado.stdout, end = "")
        return resultado.stdout
    except (OSError, subprocess.CalledProcessError) as error:
        print (f"No se pudo ejecutar el ranking: {error}")
        return None


# ===== EXTRAER DATOS DEL RANKING DE C++ =====

def extraer_ranking(salida):
    if salida is None:
        return[],"No se pudo ejecutar el ranking de C++"
    jugadores = []
    leyendo_ranking = False

    for linea in salida.splitlines():
        linea = linea.strip()

        if linea == "Ranking:":
            leyendo_ranking = True
            continue

        if not leyendo_ranking or not linea:
            continue

        partes = linea.split("|")

        if len(partes) != 4:
            return[], "El formato no es es el esperado"

        nombre = partes[0].strip()
        # Quitar una numeracion como "1. Rojo", si existe
        numero, separador, resto = nombre.partition (". ")
        if separador and numero.isdigit():
            nombre = resto

        try:
            partidas = int(partes[1].split(":", 1)[1].strip())
            victorias = int(partes[2].split(":", 1)[1].strip())
            puntos = int(partes[3].split(":", 1)[1].strip())
        except (ValueError, IndexError):
            return[], "No se pudieron interpretar los resultados"

        jugadores.append({
            "posicion": len(jugadores) + 1,
            "jugador": nombre,
            "partidas": partidas,
            "victorias": victorias,
            "puntos": puntos

        })
    if not jugadores:
        return[],"Todavia no hay resultados para mostrar"

    return jugadores, ""


# ===== CARGAR SCORE DESDE C++ =====
def abrir_score():
    salida = ejecutar_ranking()
    return extraer_ranking(salida)
# ===== CALCULAR LA BARRA DEL RANKING =====
def obtener_barra_score():
    total = len(datos_score)

    if total <= filas_score_visibles:
        return None

    alto = max(
        35,
        int(carril_score.height * filas_score_visibles / total)
    )

    limite = total - filas_score_visibles
    recorrido = carril_score.height - alto

    y = carril_score.y + round(
        scroll_score / limite * recorrido
    )

    return pygame.Rect(
        carril_score.x,
        y,
        carril_score.width,
        alto
    )

# ===== DIBUJAR PANTALLA SCORE =====
def dibujar_score():
    dibujar_fondo_menu("score")

    # Fondo del panel
    pygame.draw.rect(
        screen,
        (45, 50, 65),
        (80, 120, 880, 640),
        border_radius=20
    )

    # Titulo
    titulo = fuente.render("SCORE GENERAL", True, (255, 255, 255))
    screen.blit(titulo, titulo.get_rect(center=(520, 180)))

    if error_score:
        mensaje = fuente_score.render(
            error_score, True, (255, 180, 120)
        )
        screen.blit(mensaje, mensaje.get_rect(center=(520, 360)))

    else:
        # Posiciones horizontales de las cinco columnas
        columnas_x = (115, 235, 440, 600, 790)
        encabezados = (
            "Puesto", "Jugador", "Partidas", "Victorias", "Puntos"
        )

        for x, encabezado in zip(columnas_x, encabezados):
            texto = fuente_score.render(
                encabezado, True, (170, 195, 255)
            )
            screen.blit(texto, (x, 280))

        # Una fila por jugador
        visibles = datos_score[
            scroll_score:scroll_score + filas_score_visibles
        ]

        for i, jugador in enumerate(visibles):
            y = 340 + i * 55

            valores = (
                jugador["posicion"],
                jugador["jugador"],
                jugador["partidas"],
                jugador["victorias"],
                jugador["puntos"]
            )

            for x, valor in zip(columnas_x, valores):
                texto = fuente_score.render(
                    str(valor),
                    True,
                    (255, 255, 255)
                )

                screen.blit(texto, (x, y))
        # Dibujar la barra de desplazamiento
    barra = obtener_barra_score()

    if barra is not None:
        pygame.draw.rect(
            screen,
            (20, 30, 40),
            carril_score,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            (170, 185, 175),
            barra,
            border_radius=6
        )
    # Boton para regresar
    dibujar_boton(boton_volver, "VOLVER")

    pygame.display.update()

# ===== PEDIR NOMBRE DEL JUGADOR =====
def pedir_nombre(titulo, color, otro_nombre=""):
    nombre = ""
    mensaje = ""

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    nombre = nombre[:-1]
                    mensaje = ""

                elif event.key == pygame.K_RETURN:
                    nombre_limpio = nombre.strip()

                    if not nombre_limpio:
                        mensaje = "Escribe un nombre."

                    elif nombre_limpio.casefold() == "empate":
                        mensaje = "EMPATE esta reservado. Elige otro nombre."

                    elif nombre_limpio.casefold() == otro_nombre.casefold():
                        mensaje = "Los jugadores deben tener nombres diferentes."

                    else:
                        return nombre_limpio

                else:
                    caracter = event.unicode

                    if (
                            len(caracter) == 1
                            and (caracter.isalnum() or caracter in " _-")
                            and len(nombre) < 12
                    ):
                        nombre += caracter
                        mensaje = ""

        dibujar_fondo_menu("nombres")

        texto_titulo = fuente.render(titulo, True, color)
        screen.blit(
            texto_titulo,
            texto_titulo.get_rect(center=(520, 260))
        )

        pygame.draw.rect(
            screen,
            color,
            (270, 350, 500, 65),
            width=3,
            border_radius=10
        )

        texto_nombre = fuente.render(nombre, True, (255, 255, 255))
        screen.blit(texto_nombre, (285, 365))

        ayuda = fuente_score.render(
            "Escribe tu nombre y pulsa ENTER. Maximo 12 caracteres.",
            True,
            (220, 220, 220)
        )
        screen.blit(ayuda, ayuda.get_rect(center=(520, 460)))

        texto_error = fuente_score.render(
            mensaje, True, (255, 180, 120)
        )
        screen.blit(texto_error, texto_error.get_rect(center=(520, 510)))

        pygame.display.update()
        clock.tick(60)
# ===== BUCLE PRINCIPAL =====
while True:

    # Recoger los eventos una sola vez.
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

            # SCORE tiene prioridad sobre los otros menus.
        if mostrando_score:
            limite = max(0, len(datos_score) - filas_score_visibles)
            barra = obtener_barra_score()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    mostrando_score = False
                    arrastrando_score = False

            elif event.type == pygame.MOUSEWHEEL:
                scroll_score = max(
                    0, min(scroll_score - event.y, limite)
                )

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if boton_volver.collidepoint(event.pos):
                        mostrando_score = False
                        arrastrando_score = False

                    elif barra is not None:
                        if carril_score.collidepoint(event.pos):
                            arrastrando_score = True

                            if barra.collidepoint(event.pos):
                                desfase_score = event.pos[1] - barra.y
                            else:
                                desfase_score = barra.height // 2

                            recorrido = carril_score.height - barra.height
                            proporcion = (
                                                 event.pos[1] - carril_score.y - desfase_score
                                         ) / recorrido

                            scroll_score = max(
                                0, min(round(proporcion * limite), limite)
                            )

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    arrastrando_score = False

            elif event.type == pygame.MOUSEMOTION:
                if arrastrando_score and barra is not None:
                    recorrido = carril_score.height - barra.height
                    proporcion = (
                                         event.pos[1] - carril_score.y - desfase_score
                                 ) / recorrido

                    scroll_score = max(
                        0, min(round(proporcion * limite), limite)
                    )

            continue
        # MENU INICIAL
        if en_menu:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if boton_jugar.collidepoint(event.pos):
                        nombre_jugador1 = pedir_nombre(
                            "Nombre del jugador rojo", rojo
                        )

                        nombre_jugador2 = pedir_nombre(
                            "Nombre del jugador azul",
                            azul,
                            nombre_jugador1
                        )

                        clock.tick()
                        en_menu = False
                        elegir_mapa = True

                    elif boton_score_menu.collidepoint(event.pos):
                        datos_score, error_score = abrir_score()
                        mostrando_score = True
                        scroll_score = 0
                        arrastrando_score = False

            continue

        # SELECCION DE MAPAS
        if elegir_mapa:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    archivo_mapa = None

                    if boton_mapa1.collidepoint(event.pos):
                        archivo_mapa = "mapa1.json"

                    elif boton_mapa2.collidepoint(event.pos):
                        archivo_mapa = "mapa2.json"

                    elif boton_mapa3.collidepoint(event.pos):
                        archivo_mapa = "mapa3.json"

                    elif boton_mapa4.collidepoint(event.pos):
                        archivo_mapa = "mapa4.json"

                    if archivo_mapa is not None:
                        datos_mapa, mapa, tablero, obstaculos = (
                            cargar_mapa(archivo_mapa)
                        )

                        jugador1_x, jugador1_y = (
                            datos_mapa["jugador1_inicio"]
                        )
                        jugador2_x, jugador2_y = (
                            datos_mapa["jugador2_inicio"]
                        )

                        jugador1_angulo = datos_mapa["jugador1_angulo"]
                        jugador2_angulo = datos_mapa["jugador2_angulo"]

                        tiempo_restante = duracion
                        terminado = False
                        elegir_mapa = False
                        cuenta_regresiva = 3

            continue

        # CONTROLES DURANTE LA PARTIDA
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                velocidad_giro1 = -velocidad_giro1

            if event.key == pygame.K_RETURN:
                velocidad_giro2 = -velocidad_giro2

        # BOTONES AL TERMINAR LA PARTIDA
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and terminado:
                if boton_score.collidepoint(event.pos):
                    datos_score, error_score = abrir_score()
                    scroll_score = 0
                    arrastrando_score = False
                    mostrando_score = True

                elif boton_reiniciar.collidepoint(event.pos):
                    elegir_mapa = True

                elif boton_volver.collidepoint(event.pos):
                    en_menu = True
                    elegir_mapa = True

    # TIEMPO ENTRE ACTUALIZACIONES
    dt = clock.tick(60) / 1000
    if mostrando_score:
        dibujar_score()
        pygame.display.update()
        continue

    if en_menu:
        dibujar_fondo_menu("inicio")

        titulo_menu = fuente_titulo.render(
            "BATTLE COLOR 1V1",
            True,
            (180, 255, 130)
        )

        screen.blit(
            titulo_menu,
            titulo_menu.get_rect(center=(520, 250))
        )

        dibujar_boton(boton_jugar, "JUGAR")
        dibujar_boton(boton_score_menu, "SCORE")

        pygame.display.update()
        continue

    if elegir_mapa:
        dibujar_fondo_menu("mapas")

        dibujar_boton(boton_mapa1, "MAPA 1")
        dibujar_boton(boton_mapa2, "MAPA 2")
        dibujar_boton(boton_mapa3, "MAPA 3")
        dibujar_boton(boton_mapa4, "MAPA 4")

        pygame.display.update()
        continue

    # Cuenta regresiva
    if cuenta_regresiva > 0:
        cuenta_regresiva -= dt
        cuenta_regresiva = max(0, cuenta_regresiva)

    if not terminado and cuenta_regresiva <= 0:
        tiempo_restante -= dt
        tecla = pygame.key.get_pressed()

        # MOVIMIENTO DEL JUGADOR ROJO
        if tecla[pygame.K_SPACE]:
            vx1 = math.cos(math.radians(jugador1_angulo)) * velocidad
            vy1 = math.sin(math.radians(jugador1_angulo)) * velocidad
            jugador1_x += vx1 * dt
            jugador1_y += vy1 * dt
        else:
            jugador1_angulo = (jugador1_angulo + velocidad_giro1 * dt) % 360

        # MOVIMIENTO DEL JUGADOR AZUL
        if tecla[pygame.K_RETURN]:
            vx2 = math.cos(math.radians(jugador2_angulo)) * velocidad
            vy2 = math.sin(math.radians(jugador2_angulo)) * velocidad
            jugador2_x += vx2 * dt
            jugador2_y += vy2 * dt
        else:
            jugador2_angulo = (jugador2_angulo + velocidad_giro2 * dt) % 360

        # APLICAR COLISIONES
        jugador1_x, jugador1_y, jugador2_x, jugador2_y = (
            resolver_colision_jugadores(
                jugador1_x, jugador1_y, jugador2_x, jugador2_y, radio
            )
        )

        for obstaculo in obstaculos:
            for i in range(len(obstaculo)):
                a = obstaculo[i]
                b = obstaculo[(i + 1) % len(obstaculo)]
                jugador1_x, jugador1_y = resolver_colision_obstaculos(
                    jugador1_x, jugador1_y, a, b, radio
                )
                jugador2_x, jugador2_y = resolver_colision_obstaculos(
                    jugador2_x, jugador2_y, a, b, radio
                )

        # LIMITES DEL TABLERO
        jugador1_x = max(radio, min(jugador1_x, 960 - radio))
        jugador1_y = max(radio, min(jugador1_y, 720 - radio))
        jugador2_x = max(radio, min(jugador2_x, 960 - radio))
        jugador2_y = max(radio, min(jugador2_y, 720 - radio))

        # PINTAR CASILLAS
        columna1 = int(jugador1_x // celdas)
        fila1 = int(jugador1_y // celdas)
        if tablero[fila1][columna1] != 0:
            tablero[fila1][columna1] = 2

        columna2 = int(jugador2_x // celdas)
        fila2 = int(jugador2_y // celdas)
        if tablero[fila2][columna2] != 0:
            tablero[fila2][columna2] = 3

        # FINALIZAR PARTIDA: contar, guardar y ejecutar C++
        if tiempo_restante <= 0:
            tiempo_restante = 0
            terminado = True
            puntaje1_final = sum(
                celda == 2 for fila in tablero for celda in fila
            )
            puntaje2_final = sum(
                celda == 3 for fila in tablero for celda in fila
            )
            guardar_resultado(puntaje1_final, puntaje2_final)
            ejecutar_ranking()

    # ===== DIBUJADO DE LA PANTALLA =====
    screen.fill(fondo)

    # TABLERO Y CONTEO DE PUNTOS
    puntaje1 = 0
    puntaje2 = 0
    for row in range(filas):
        for col in range(columnas):
            x = col * celdas + origen_x
            y = row * celdas + origen_y

            if tablero[row][col] == 0:
                color = fondo
            elif tablero[row][col] == 1:
                color = grid
            elif tablero[row][col] == 2:
                color = celda_rojo
                puntaje1 += 1
            elif tablero[row][col] == 3:
                color = celda_azul
                puntaje2 += 1

            pygame.draw.rect(screen, color, (x, y, celdas, celdas))

            pygame.draw.rect(screen, grid, (x, y, celdas, celdas), 1)

    pygame.draw.rect(
        screen, grid,
        (origen_x, origen_y, columnas * celdas, filas * celdas),
        3
    )

    # MARCADORES
    texto = fuente.render(
        f"{nombre_jugador1}: {puntaje1}", True, rojo
    )
    screen.blit(texto, (20, 20))

    texto = fuente.render(
        f"{nombre_jugador2}: {puntaje2}", True, azul
    )
    screen.blit(texto, (400, 20))

    # OBSTACULOS
    for obstaculo in obstaculos:
        puntos_pantalla = []
        for x, y in obstaculo:
            puntos_pantalla.append((x + origen_x, y + origen_y))
        pygame.draw.polygon(screen, color_obstaculo, puntos_pantalla)

    # JUGADORES Y DIRECCIONES
    pygame.draw.circle(
        screen, rojo,
        (jugador1_x + origen_x, jugador1_y + origen_y), radio
    )
    pygame.draw.circle(
        screen, azul,
        (jugador2_x + origen_x, jugador2_y + origen_y), radio
    )

    punta1_x = jugador1_x + math.cos(math.radians(jugador1_angulo)) * 30
    punta1_y = jugador1_y + math.sin(math.radians(jugador1_angulo)) * 30
    pygame.draw.line(
        screen, (255, 255, 255),
        (jugador1_x + origen_x, jugador1_y + origen_y),
        (punta1_x + origen_x, punta1_y + origen_y), 4
    )

    punta2_x = jugador2_x + math.cos(math.radians(jugador2_angulo)) * 30
    punta2_y = jugador2_y + math.sin(math.radians(jugador2_angulo)) * 30
    pygame.draw.line(
        screen, (255, 255, 255),
        (jugador2_x + origen_x, jugador2_y + origen_y),
        (punta2_x + origen_x, punta2_y + origen_y), 4
    )

    # CUENTA REGRESIVA
    # Dibujar cuenta regresiva
    if cuenta_regresiva > 0:
        numero = math.ceil(cuenta_regresiva)

        texto_cuenta = fuenteG.render(
            str(numero),
            True,
            (255, 255, 255)
        )

        rect_cuenta = texto_cuenta.get_rect(
            center=screen.get_rect().center
        )

        screen.blit(texto_cuenta, rect_cuenta)

    # TIEMPO RESTANTE
    texto_tiempo = fuente.render(
        f"Tiempo: {math.ceil(tiempo_restante)}", True, grid
    )
    screen.blit(texto_tiempo, (540, 20))

    # PANTALLA FINAL: ganador y botones
    if terminado:
        dibujar_fondo_menu("final")
        if puntaje1 > puntaje2:
            texto_ganador = fuente.render(
                f"Ganador: {nombre_jugador1}",
                True,
                (255, 255, 255)
            )
        elif puntaje2 > puntaje1:
            texto_ganador = fuente.render(
                f"Ganador: {nombre_jugador2}",
                True,
                (255, 255, 255)
            )
        else:
            texto_ganador = fuenteG.render(
                "Empate", True, (255, 255, 255)
            )

        rect_texto = texto_ganador.get_rect(center=(520, 320))
        screen.blit(texto_ganador, rect_texto)

        # Boton VOLVER
        pygame.draw.rect(
            screen, (40, 30, 100), boton_volver, border_radius=15
        )
        texto_boton = fuente.render("VOLVER", True, (255, 255, 255))
        screen.blit(
            texto_boton,
            texto_boton.get_rect(center=boton_volver.center)
        )

        dibujar_boton(boton_volver, "VOLVER")
        dibujar_boton(boton_reiniciar, "JUGAR DE NUEVO")
        dibujar_boton(boton_score, "SCORE")

    pygame.display.update()