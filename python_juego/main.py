# ===== IMPORTACIONES =====
import csv
import json
import math
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageSequence
import pygame


# ===== VENTANA Y FUENTES =====
pygame.init()
pygame.display.set_caption("Battle Color 1V1")
screen = pygame.display.set_mode((1040, 880))
clock = pygame.time.Clock()

# ===== TIPOGRAFIA PIXEL ART =====
ruta_fuente_pixel = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "fuentes"
        / "pixel.ttf"
)

fuente = pygame.font.Font(
    str(ruta_fuente_pixel), 32
)

fuenteG = pygame.font.Font(
    str(ruta_fuente_pixel), 100
)

fuente_titulo = pygame.font.Font(
    str(ruta_fuente_pixel), 64
)

fuente_ganador = pygame.font.Font(
    str(ruta_fuente_pixel), 64
)

fuente_score = pygame.font.Font(
    str(ruta_fuente_pixel), 50
)

fuente_objetivo = pygame.font.Font(
    str(ruta_fuente_pixel), 28
)


# ===== CONFIGURACION GENERAL =====
carpeta_proyecto = Path(__file__).resolve().parent.parent

celdas = 60
filas = 12
columnas = 16
origen_x = 40
origen_y = 120

fondo = (35, 40, 50)
grid = (90, 95, 105)
color_obstaculo = (35, 200, 50)
rojo = (255, 60, 60)
azul = (60, 120, 255)

nombre_jugador1 = "Rojo"
nombre_jugador2 = "Azul"

radio = 25
velocidad = 400
velocidad_giro1 = 300
velocidad_giro2 = 300

duracion = 45
tiempo_restante = duracion
cuenta_regresiva = 0

terminado = False
en_menu = True
elegir_mapa = True
mostrando_score = False

imagen_arena = None
hitboxes = False
mostrar_grid = False


# ===== BOTONES =====
boton_jugar = pygame.Rect(370, 405, 300, 70)
boton_score_menu = pygame.Rect(370, 500, 300, 70)

boton_mapa1 = pygame.Rect(175, 155, 300, 260)
boton_mapa2 = pygame.Rect(525, 155, 300, 260)
boton_mapa3 = pygame.Rect(175, 450, 300, 260)
boton_mapa4 = pygame.Rect(525, 450, 300, 260)

boton_reiniciar = pygame.Rect(370, 540, 300, 70)
boton_score = pygame.Rect(370, 630, 300, 70)
boton_volver = pygame.Rect(800, 780, 200, 70)
boton_jugadores = pygame.Rect(750, 710, 220, 120)

# ===== VISTAS PREVIAS DE LOS MAPAS =====
def cargar_vista_previa(nombre_mapa):
    ruta_json = carpeta_proyecto / "mapas" / nombre_mapa

    with ruta_json.open("r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    ruta_imagen = carpeta_proyecto / datos["sprites"]["fondo"]

    imagen = pygame.image.load(str(ruta_imagen)).convert()

    return imagen


imagen_mapa1 = cargar_vista_previa("mapa1.json")
imagen_mapa2 = cargar_vista_previa("mapa2.json")
imagen_mapa3 = cargar_vista_previa("mapa3.json")
imagen_mapa4 = cargar_vista_previa("mapa4.json")

# ===== DATOS Y BARRA DE SCORE =====
datos_score = []
error_score = ""

scroll_score = 0
filas_score_visibles = 6

carril_score = pygame.Rect(925, 330, 12, 330)
arrastrando_score = False
desfase_score = 0


# ===== CELDAS =====
def cargar_celda(nombre):
    ruta = carpeta_proyecto / "assets" / "celdas" / nombre

    imagen = pygame.image.load(str(ruta)).convert_alpha()

    return pygame.transform.scale(
        imagen,
        (celdas, celdas)
    )


sprites_celdas = {
    1: cargar_celda("celda_apagada.png"),
    2: cargar_celda("celda_roja.png"),
    3: cargar_celda("celda_azul.png")
}

# La casilla neutral permite ver la arena debajo.
sprites_celdas[1].set_alpha(150)
sprites_celdas[2].set_alpha(200)
sprites_celdas[3].set_alpha(200)




# ===== SKINS =====
def cargar_skin(nombre):
    ruta = carpeta_proyecto / "assets" / "fondos" / nombre

    if not ruta.is_file():
        print(
            f"Skin no encontrada: {ruta}. "
            "Se usara el circulo original."
        )
        return None

    imagen = pygame.image.load(str(ruta)).convert_alpha()
    tamano = round(radio * 2.5)

    return pygame.transform.scale(
        imagen,
        (tamano, tamano)
    )


skin_rojo = cargar_skin("rojo.png")
skin_azul = cargar_skin("azul.png")


# ===== AJUSTAR FONDOS SIN DEFORMARLOS =====
def ajustar_fondo(imagen):
    ancho, alto = screen.get_size()

    escala = max(
        ancho / imagen.get_width(),
        alto / imagen.get_height()
    )

    imagen = pygame.transform.scale(
        imagen,
        (
            math.ceil(imagen.get_width() * escala),
            math.ceil(imagen.get_height() * escala)
        )
    )

    resultado = pygame.Surface((ancho, alto)).convert()

    x = (ancho - imagen.get_width()) // 2
    y = (alto - imagen.get_height()) // 2

    resultado.blit(imagen, (x, y))

    return resultado


# ===== FONDOS ESTATICOS Y GIF =====
def cargar_fondo(nombre):
    ruta = carpeta_proyecto / "assets" / "fondos" / nombre
    imagen = pygame.image.load(str(ruta)).convert()

    return ajustar_fondo(imagen)


def cargar_fondo_menu(preferido, alternativo):
    carpeta = carpeta_proyecto / "assets" / "fondos"

    if (carpeta / preferido).is_file():
        nombre = preferido
    else:
        nombre = alternativo

    return cargar_fondo(nombre)


def cargar_gif(nombre):
    ruta = carpeta_proyecto / "assets" / "fondos" / nombre

    fotogramas = []
    duraciones = []

    with Image.open(ruta) as gif:
        for fotograma in ImageSequence.Iterator(gif):
            duracion = fotograma.info.get("duration", 100) or 100
            rgba = fotograma.convert("RGBA")

            imagen = pygame.image.fromstring(
                rgba.tobytes(),
                rgba.size,
                "RGBA"
            ).convert_alpha()

            fotogramas.append(ajustar_fondo(imagen))
            duraciones.append(max(10, int(duracion)))

    return fotogramas, duraciones


fondos = {
    "inicio": cargar_fondo_menu(
        "menu_principal_gif.gif",
        "menu_principal.png"
    ),
    "nombres": cargar_fondo_menu(
        "nombres_de_jugadores_pixel.png",
        "nombres_de_jugadores.png"
    ),
    "mapas": cargar_fondo_menu(
        "seleccion_de_mapas_pixel.png",
        "seleccion_de_mapas.png"
    ),
    "score": cargar_fondo_menu(
        "ranking_pixel.png",
        "ranking.png"
    ),
    "final": cargar_fondo_menu(
        "final_de_partida_pixel.png",
        "final_de_partida.png"
    )
}

capa_oscura = pygame.Surface(
    screen.get_size(),
    pygame.SRCALPHA
)
capa_oscura.fill((8, 12, 24, 100))

ruta_gif_menu = (
        carpeta_proyecto
        / "assets"
        / "fondos"
        / "menu_principal_gif.gif"
)

if ruta_gif_menu.is_file():
    fotogramas_menu, duraciones_menu = cargar_gif(
        "menu_principal_gif.gif"
    )
else:
    fotogramas_menu = []
    duraciones_menu = []

duracion_total_menu = sum(duraciones_menu)
inicio_animacion_menu = pygame.time.get_ticks()


def dibujar_fondo_menu(pantalla):
    if pantalla == "inicio" and fotogramas_menu:
        tiempo = (
                         pygame.time.get_ticks() - inicio_animacion_menu
                 ) % duracion_total_menu

        for imagen, duracion in zip(
                fotogramas_menu,
                duraciones_menu
        ):
            if tiempo < duracion:
                screen.blit(imagen, (0, 0))
                break

            tiempo -= duracion

    else:
        screen.blit(fondos[pantalla], (0, 0))

    screen.blit(capa_oscura, (0, 0))


# ===== FONDO DE LA ARENA =====
def cargar_arena(datos_mapa):
    ruta_imagen = datos_mapa.get("sprites", {}).get("fondo")

    if not ruta_imagen:
        print("El JSON del mapa no contiene sprites.fondo.")
        return None

    ruta = carpeta_proyecto / ruta_imagen

    if not ruta.is_file():
        print(f"No se encontro la imagen de la arena: {ruta}")
        return None

    imagen = pygame.image.load(str(ruta)).convert()

    imagen = pygame.transform.scale(
        imagen,
        (columnas * celdas, filas * celdas)
    )

    print(f"Arena cargada: {ruta}")
    return imagen


# ===== BOTONES CON TEXTO DE VARIAS LINEAS =====
def dibujar_boton(rectangulo, texto):
    encima = rectangulo.collidepoint(
        pygame.mouse.get_pos()
    )

    if encima:
        color_fondo = (35, 65, 45)
        color_borde = (180, 255, 130)
    else:
        color_fondo = (20, 30, 40)
        color_borde = (100, 190, 80)

    pygame.draw.rect(
        screen,
        (8, 12, 18),
        rectangulo.move(0, 5),
        border_radius=15
    )

    pygame.draw.rect(
        screen,
        color_fondo,
        rectangulo,
        border_radius=15
    )

    pygame.draw.rect(
        screen,
        color_borde,
        rectangulo,
        width=2,
        border_radius=15
    )

    lineas = texto.split("\n")
    altura_linea = fuente.get_linesize()

    y = (
            rectangulo.centery
            - len(lineas) * altura_linea / 2
    )

    for linea in lineas:
        imagen_texto = fuente.render(
            linea,
            True,
            (240, 255, 235)
        )

        rect_texto = imagen_texto.get_rect(
            centerx=rectangulo.centerx,
            y=round(y)
        )

        screen.blit(imagen_texto, rect_texto)
        y += altura_linea

def dibujar_boton_mapas (rectangulo, texto, imagen):
    encima = rectangulo.collidepoint(
        pygame.mouse.get_pos()
    )

    if encima:
        color_fondo = (35, 65, 45)
        color_borde = (180, 255, 130)
    else:
        color_fondo = (20, 30, 40)
        color_borde = (100, 190, 80)

    pygame.draw.rect(
        screen,
        (8, 12, 18),
        rectangulo.move(0, 5),
        border_radius=15
    )

    pygame.draw.rect(
        screen,
        color_fondo,
        rectangulo,
        border_radius=15
    )

    pygame.draw.rect(
        screen,
        color_borde,
        rectangulo,
        width=2,
        border_radius=15
    )

    imagen_texto = fuente.render(
        texto,
    True,
(240, 255, 235)
    )

    rect_texto = imagen_texto.get_rect(
        centerx=rectangulo.centerx,
        top=rectangulo.top + 10
    )

    screen.blit(imagen_texto, rect_texto)

    imagen_pequena = pygame.transform.scale(
        imagen,
        (240, 180)
    )

    rect_imagen = imagen_pequena.get_rect(
        centerx=rectangulo.centerx,
        top=rectangulo.top + 55
    )

    screen.blit(imagen_pequena, rect_imagen)


# ===== DIBUJAR JUGADORES =====
def dibujar_jugador(skin, color, x, y, angulo):
    centro = (
        round(x + origen_x),
        round(y + origen_y)
    )

    if skin is not None:
        # Las skins originales miran hacia arriba.
        imagen = pygame.transform.rotate(
            skin,
            -angulo - 90
        )

        screen.blit(
            imagen,
            imagen.get_rect(center=centro)
        )

    else:
        pygame.draw.circle(
            screen,
            color,
            centro,
            radio
        )

        punta = (
            x + origen_x + math.cos(math.radians(angulo)) * 30,
            y + origen_y + math.sin(math.radians(angulo)) * 30
        )

        pygame.draw.line(
            screen,
            (255, 255, 255),
            centro,
            punta,
            4
        )


# ===== CARGAR MAPAS JSON =====
def cargar_mapa(nombre_archivo):
    ruta = carpeta_proyecto / "mapas" / nombre_archivo

    with ruta.open("r", encoding="utf-8") as archivo:
        datos_mapa = json.load(archivo)

    mapa = datos_mapa["tablero"]

    tablero = [
        [int(celda) for celda in fila]
        for fila in mapa
    ]

    obstaculos = []

    for obstaculo in datos_mapa["obstaculos"]:
        puntos = [
            tuple(punto)
            for punto in obstaculo["vertices"]
        ]
        obstaculos.append(puntos)

    return datos_mapa, mapa, tablero, obstaculos


# ===== COLISIONES ENTRE JUGADORES =====
def detectar_colision_jugadores(x1, y1, x2, y2, radio):
    dx = x2 - x1
    dy = y2 - y1
    distancia = math.hypot(dx, dy)

    if 0 < distancia < 2 * radio:
        return (
            dx / distancia,
            dy / distancia,
            2 * radio - distancia
        )

    return None


def resolver_colision_jugadores(x1, y1, x2, y2, radio):
    colision = detectar_colision_jugadores(
        x1, y1, x2, y2, radio
    )

    if colision is not None:
        nx, ny, profundidad = colision
        correccion = profundidad / 2

        x1 -= nx * correccion
        y1 -= ny * correccion
        x2 += nx * correccion
        y2 += ny * correccion

    return x1, y1, x2, y2


# ===== COLISIONES CON OBSTACULOS =====
def detectar_colision_obstaculos(px, py, a, b, radio):
    ax, ay = a
    bx, by = b
    vx = bx - ax
    vy = by - ay

    longitud_cuadrada = vx ** 2 + vy ** 2

    if longitud_cuadrada == 0:
        return None

    t = (
                (px - ax) * vx + (py - ay) * vy
        ) / longitud_cuadrada

    t = max(0, min(1, t))

    cx = ax + t * vx
    cy = ay + t * vy

    dx = px - cx
    dy = py - cy
    distancia = math.hypot(dx, dy)

    if 0 < distancia < radio:
        return (
            dx / distancia,
            dy / distancia,
            radio - distancia
        )

    return None


def resolver_colision_obstaculos(px, py, a, b, radio):
    colision = detectar_colision_obstaculos(
        px, py, a, b, radio
    )

    if colision is not None:
        nx, ny, profundidad = colision
        px += nx * profundidad
        py += ny * profundidad

    return px, py


# ===== GUARDAR PARTIDAS =====
def guardar_resultado(puntaje1, puntaje2):
    ruta = carpeta_proyecto / "data" / "historial.csv"
    ruta.parent.mkdir(parents=True, exist_ok=True)

    encabezado = [
        "id_partida",
        "jugador1",
        "puntaje1",
        "jugador2",
        "puntaje2",
        "ganador",
        "fecha"
    ]

    if puntaje1 > puntaje2:
        ganador = nombre_jugador1
    elif puntaje2 > puntaje1:
        ganador = nombre_jugador2
    else:
        ganador = "EMPATE"

    ultimo_id = 0

    if ruta.exists():
        with ruta.open(
                "r",
                newline="",
                encoding="utf-8"
        ) as archivo:
            for fila in csv.DictReader(archivo):
                try:
                    ultimo_id = max(
                        ultimo_id,
                        int(fila["id_partida"])
                    )
                except (ValueError, KeyError, TypeError):
                    continue

    nuevo_id = ultimo_id + 1
    fecha = datetime.now().strftime("%Y-%m-%d")

    archivo_nuevo = (
            not ruta.exists()
            or ruta.stat().st_size == 0
    )

    with ruta.open(
            "a",
            newline="",
            encoding="utf-8"
    ) as archivo:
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


# ===== EJECUTAR RANKING C++ =====
def ejecutar_ranking():
    ejecutable = (
            carpeta_proyecto
            / "cmake-build-debug"
            / "Proyecto_integrador.exe"
    )

    carpeta_mingw = Path(
        r"C:\Program Files\JetBrains\CLion 2026.2.2\bin\mingw\bin"
    )

    if not ejecutable.is_file():
        print(f"No se encontro el ejecutable: {ejecutable}")
        print("Compila primero Proyecto_integrador en CLion.")
        return None

    entorno = os.environ.copy()

    entorno["PATH"] = (
            str(carpeta_mingw)
            + os.pathsep
            + entorno.get("PATH", "")
    )

    try:
        resultado = subprocess.run(
            [str(ejecutable)],
            cwd=str(carpeta_proyecto),
            env=entorno,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        print(resultado.stdout, end="")
        return resultado.stdout

    except (OSError, subprocess.CalledProcessError) as error:
        print(f"No se pudo ejecutar el ranking: {error}")

        if getattr(error, "stderr", None):
            print(error.stderr)

        return None


# ===== INTERPRETAR EL RANKING =====
def extraer_ranking(salida):
    if salida is None:
        return [], "No se pudo ejecutar el ranking de C++."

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
            return [], "El formato del ranking no es el esperado."

        nombre = partes[0].strip()

        numero, separador, resto = nombre.partition(". ")

        if separador and numero.isdigit():
            nombre = resto

        try:
            partidas = int(
                partes[1].split(":", 1)[1].strip()
            )
            victorias = int(
                partes[2].split(":", 1)[1].strip()
            )
            puntos = int(
                partes[3].split(":", 1)[1].strip()
            )

        except (ValueError, IndexError):
            return [], "No se pudieron interpretar los resultados."

        jugadores.append({
            "posicion": len(jugadores) + 1,
            "jugador": nombre,
            "partidas": partidas,
            "victorias": victorias,
            "puntos": puntos
        })

    if not jugadores:
        return [], "Todavia no hay resultados para mostrar."

    return jugadores, ""


def abrir_score():
    return extraer_ranking(ejecutar_ranking())


# ===== BARRA DE SCORE =====
def obtener_barra_score():
    total = len(datos_score)

    if total <= filas_score_visibles:
        return None

    alto = max(
        35,
        int(
            carril_score.height
            * filas_score_visibles
            / total
        )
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


# ===== PANTALLA SCORE =====
def dibujar_score():
    dibujar_fondo_menu("score")

    pygame.draw.rect(
        screen,
        (45, 50, 65),
        (80, 120, 880, 640),
        border_radius=20
    )

    titulo = fuente.render(
        "SCORE GENERAL",
        True,
        (255, 255, 255)
    )

    screen.blit(
        titulo,
        titulo.get_rect(center=(520, 180))
    )

    if error_score:
        mensaje = fuente_score.render(
            error_score,
            True,
            (255, 180, 120)
        )

        screen.blit(
            mensaje,
            mensaje.get_rect(center=(520, 360))
        )

    else:
        columnas_x = (115, 235, 440, 600, 790)

        encabezados = (
            "Puesto",
            "Jugador",
            "Partidas",
            "Victorias",
            "Puntos"
        )

        for x, encabezado in zip(columnas_x, encabezados):
            texto = fuente_score.render(
                encabezado,
                True,
                (170, 195, 255)
            )
            screen.blit(texto, (x, 280))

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

    dibujar_boton(boton_volver, "VOLVER")


# ===== ENTRADA DE NOMBRES =====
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
                        mensaje = (
                            "EMPATE esta reservado. Elige otro nombre."
                        )

                    elif (
                            nombre_limpio.casefold()
                            == otro_nombre.casefold()
                    ):
                        mensaje = (
                            "Los jugadores deben tener nombres diferentes."
                        )

                    else:
                        return nombre_limpio

                else:
                    caracter = event.unicode

                    if (
                            len(caracter) == 1
                            and (
                            caracter.isalnum()
                            or caracter in " _-"
                    )
                            and len(nombre) < 12
                    ):
                        nombre += caracter
                        mensaje = ""

        dibujar_fondo_menu("nombres")

        texto_titulo = fuente.render(
            titulo,
            True,
            color
        )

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

        texto_nombre = fuente.render(
            nombre,
            True,
            (255, 255, 255)
        )
        screen.blit(texto_nombre, (285, 365))

        ayuda = fuente_objetivo.render(
            "Escribe tu nombre y pulsa ENTER. Maximo 12 caracteres.",
            True,
            (220, 220, 220)
        )

        screen.blit(
            ayuda,
            ayuda.get_rect(center=(520, 460))
        )

        texto_error = fuente_objetivo.render(
            mensaje,
            True,
            (255, 180, 120)
        )

        screen.blit(
            texto_error,
            texto_error.get_rect(center=(520, 510))
        )

        pygame.display.update()
        clock.tick(60)


# ===== BUCLE PRINCIPAL =====
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # SCORE tiene prioridad sobre los otros menus.
        if mostrando_score:
            limite = max(
                0,
                len(datos_score) - filas_score_visibles
            )

            barra = obtener_barra_score()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    mostrando_score = False
                    arrastrando_score = False

            elif event.type == pygame.MOUSEWHEEL:
                scroll_score = max(
                    0,
                    min(scroll_score - event.y, limite)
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

                            recorrido = (
                                    carril_score.height - barra.height
                            )

                            proporcion = (
                                                 event.pos[1]
                                                 - carril_score.y
                                                 - desfase_score
                                         ) / recorrido

                            scroll_score = max(
                                0,
                                min(
                                    round(proporcion * limite),
                                    limite
                                )
                            )

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    arrastrando_score = False

            elif event.type == pygame.MOUSEMOTION:
                if arrastrando_score and barra is not None:
                    recorrido = (
                            carril_score.height - barra.height
                    )

                    proporcion = (
                                         event.pos[1]
                                         - carril_score.y
                                         - desfase_score
                                 ) / recorrido

                    scroll_score = max(
                        0,
                        min(
                            round(proporcion * limite),
                            limite
                        )
                    )

            continue

        # Menu inicial.
        if en_menu:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if boton_jugar.collidepoint(event.pos):
                        clock.tick()
                        en_menu = False
                        elegir_mapa = True

                    elif boton_score_menu.collidepoint(event.pos):
                        datos_score, error_score = abrir_score()
                        scroll_score = 0
                        arrastrando_score = False
                        mostrando_score = True

                    elif boton_jugadores.collidepoint(event.pos):
                        nombre_jugador1 = pedir_nombre(
                            "Nombre del jugador rojo",
                            rojo
                        )

                        nombre_jugador2 = pedir_nombre(
                            "Nombre del jugador azul",
                            azul,
                            nombre_jugador1
                        )

                        clock.tick()

            continue

        # Elegir y preparar el mapa.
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

                        imagen_arena = cargar_arena(datos_mapa)

                        jugador1_x, jugador1_y = (
                            datos_mapa["jugador1_inicio"]
                        )
                        jugador2_x, jugador2_y = (
                            datos_mapa["jugador2_inicio"]
                        )

                        jugador1_angulo = (
                            datos_mapa["jugador1_angulo"]
                        )
                        jugador2_angulo = (
                            datos_mapa["jugador2_angulo"]
                        )

                        velocidad_giro1 = 300
                        velocidad_giro2 = 300
                        tiempo_restante = duracion
                        cuenta_regresiva = 5

                        terminado = False
                        elegir_mapa = False

            continue

        # Sentido de giro.
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                velocidad_giro1 = -velocidad_giro1

            if event.key == pygame.K_RETURN:
                velocidad_giro2 = -velocidad_giro2

        # Botones del resultado final.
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

    # ===== TIEMPO ENTRE ACTUALIZACIONES =====
    dt = clock.tick(60) / 1000

    # ===== DIBUJAR MENUS =====
    if mostrando_score:
        dibujar_score()
        pygame.display.update()
        continue

    if en_menu:
        dibujar_fondo_menu("inicio")

        dibujar_boton(boton_jugar, "JUGAR")
        dibujar_boton(boton_score_menu, "SCORE")
        dibujar_boton(
            boton_jugadores,
            "CAMBIAR\nJUGADORES"
        )

        pygame.display.update()
        continue

    if elegir_mapa:
        dibujar_fondo_menu("mapas")

        dibujar_boton_mapas(boton_mapa1, "MAPA 1", imagen_mapa1)
        dibujar_boton_mapas(boton_mapa2, "MAPA 2", imagen_mapa2)
        dibujar_boton_mapas(boton_mapa3, "MAPA 3", imagen_mapa3)
        dibujar_boton_mapas(boton_mapa4, "MAPA 4", imagen_mapa4)

        pygame.display.update()
        continue

    # ===== ACTUALIZAR LA PARTIDA =====
    if cuenta_regresiva > 0:
        cuenta_regresiva = max(
            0,
            cuenta_regresiva - dt
        )

    if not terminado and cuenta_regresiva <= 0:
        tiempo_restante -= dt
        tecla = pygame.key.get_pressed()

        if tecla[pygame.K_SPACE]:
            jugador1_x += (
                    math.cos(math.radians(jugador1_angulo))
                    * velocidad
                    * dt
            )
            jugador1_y += (
                    math.sin(math.radians(jugador1_angulo))
                    * velocidad
                    * dt
            )
        else:
            jugador1_angulo = (
                                      jugador1_angulo + velocidad_giro1 * dt
                              ) % 360

        if tecla[pygame.K_RETURN]:
            jugador2_x += (
                    math.cos(math.radians(jugador2_angulo))
                    * velocidad
                    * dt
            )
            jugador2_y += (
                    math.sin(math.radians(jugador2_angulo))
                    * velocidad
                    * dt
            )
        else:
            jugador2_angulo = (
                                      jugador2_angulo + velocidad_giro2 * dt
                              ) % 360

        jugador1_x, jugador1_y, jugador2_x, jugador2_y = (
            resolver_colision_jugadores(
                jugador1_x,
                jugador1_y,
                jugador2_x,
                jugador2_y,
                radio
            )
        )

        for obstaculo in obstaculos:
            for i in range(len(obstaculo)):
                a = obstaculo[i]
                b = obstaculo[(i + 1) % len(obstaculo)]

                jugador1_x, jugador1_y = (
                    resolver_colision_obstaculos(
                        jugador1_x,
                        jugador1_y,
                        a,
                        b,
                        radio
                    )
                )

                jugador2_x, jugador2_y = (
                    resolver_colision_obstaculos(
                        jugador2_x,
                        jugador2_y,
                        a,
                        b,
                        radio
                    )
                )

        jugador1_x = max(
            radio,
            min(jugador1_x, columnas * celdas - radio)
        )
        jugador1_y = max(
            radio,
            min(jugador1_y, filas * celdas - radio)
        )
        jugador2_x = max(
            radio,
            min(jugador2_x, columnas * celdas - radio)
        )
        jugador2_y = max(
            radio,
            min(jugador2_y, filas * celdas - radio)
        )

        columna1 = int(jugador1_x // celdas)
        fila1 = int(jugador1_y // celdas)
        columna2 = int(jugador2_x // celdas)
        fila2 = int(jugador2_y // celdas)

        if tablero[fila1][columna1] != 0:
            tablero[fila1][columna1] = 2

        if tablero[fila2][columna2] != 0:
            tablero[fila2][columna2] = 3

        # Guardar una sola vez al terminar.
        if tiempo_restante <= 0:
            tiempo_restante = 0
            terminado = True

            puntaje1_final = sum(
                celda == 2
                for fila in tablero
                for celda in fila
            )
            puntaje2_final = sum(
                celda == 3
                for fila in tablero
                for celda in fila
            )

            guardar_resultado(
                puntaje1_final,
                puntaje2_final
            )
            ejecutar_ranking()

    # ===== DIBUJAR ARENA Y CELDAS =====
    screen.fill(fondo)

    if imagen_arena is not None:
        screen.blit(
            imagen_arena,
            (origen_x, origen_y)
        )

    puntaje1 = 0
    puntaje2 = 0

    for row in range(filas):
        for col in range(columnas):
            x = col * celdas + origen_x
            y = row * celdas + origen_y
            valor = tablero[row][col]

            puntaje1 += valor == 2
            puntaje2 += valor == 3

            if valor in sprites_celdas:
                screen.blit(
                    sprites_celdas[valor],
                    (x, y)
                )

            if mostrar_grid:
                pygame.draw.rect(
                    screen,
                    grid,
                    (x, y, celdas, celdas),
                    1
                )

    pygame.draw.rect(
        screen,
        (0, 0, 0),
        (
            origen_x,
            origen_y,
            columnas * celdas,
            filas * celdas
        ),
        5
    )

    # ===== MARCADORES =====
    texto = fuente_score.render(
        f"{nombre_jugador1}: {puntaje1}",
        True,
        rojo
    )
    screen.blit(texto, (40, 30))

    texto = fuente_score.render(
        f"{nombre_jugador2}: {puntaje2}",
        True,
        azul
    )
    screen.blit(texto, (820, 30))

    # Las colisiones siguen activas aunque no se dibujen.
    if hitboxes or imagen_arena is None:
        for obstaculo in obstaculos:
            puntos = [
                (x + origen_x, y + origen_y)
                for x, y in obstaculo
            ]

            if hitboxes and imagen_arena is not None:
                pygame.draw.polygon(
                    screen,
                    (255, 0, 255),
                    puntos,
                    2
                )
            else:
                pygame.draw.polygon(
                    screen,
                    color_obstaculo,
                    puntos
                )

    # ===== JUGADORES =====
    dibujar_jugador(
        skin_rojo,
        rojo,
        jugador1_x,
        jugador1_y,
        jugador1_angulo
    )

    dibujar_jugador(
        skin_azul,
        azul,
        jugador2_x,
        jugador2_y,
        jugador2_angulo
    )

    # ===== CUENTA REGRESIVA Y CONTROLES =====
    if cuenta_regresiva > 0:
        # Panel para facilitar la lectura.
        pygame.draw.rect(
            screen,
            (15, 22, 32),
            (180, 210, 680, 500),
            border_radius=20
        )

        pygame.draw.rect(
            screen,
            (180, 255, 130),
            (180, 210, 680, 500),
            width=2,
            border_radius=20
        )

        titulo_cuenta = fuente.render(
            "LA PARTIDA COMIENZA EN",
            True,
            (240, 255, 235)
        )
        screen.blit(
            titulo_cuenta,
            titulo_cuenta.get_rect(center=(520, 265))
        )

        texto_cuenta = fuenteG.render(
            str(math.ceil(cuenta_regresiva)),
            True,
            (180, 255, 130)
        )
        screen.blit(
            texto_cuenta,
            texto_cuenta.get_rect(center=(520, 370))
        )

        control_rojo = fuente.render(
            f"{nombre_jugador1} — ESPACIO",
            True,
            rojo
        )
        screen.blit(
            control_rojo,
            control_rojo.get_rect(center=(520, 470))
        )

        control_azul = fuente.render(
            f"{nombre_jugador2} — ENTER",
            True,
            azul
        )
        screen.blit(
            control_azul,
            control_azul.get_rect(center=(520, 525))
        )

        ayuda_avanzar = fuente_objetivo.render(
            "Manten tu tecla para avanzar.",
            True,
            (230, 235, 240)
        )
        objetivo = fuente_objetivo.render(
            "Quien tenga mas cuadros pintados gana!!!",
            True,
            (230, 235, 240)
        )
        screen.blit(
            ayuda_avanzar,
            ayuda_avanzar.get_rect(center=(520, 605))
        )

        ayuda_girar = fuente_objetivo.render(
            "Suelta la tecla para girar.",
            True,
            (230, 235, 240)
        )
        screen.blit(
            ayuda_girar,
            ayuda_girar.get_rect(center=(520, 645))
        )
        screen.blit(
            objetivo,
            objetivo.get_rect(center=(520, 685))
        )

    # ===== TIEMPO RESTANTE =====
    texto_tiempo = fuente_score.render(
        f"Tiempo: {math.ceil(tiempo_restante)}",
        True,
        (220, 230, 240)
    )
    screen.blit(texto_tiempo, (380, 30))

    # ===== RESULTADO FINAL =====
    if terminado:
        dibujar_fondo_menu("final")

        if puntaje1 > puntaje2:
            mensaje_ganador = (
                f"Ganador: {nombre_jugador1}"
            )

        elif puntaje2 > puntaje1:
            mensaje_ganador = (
                f"Ganador: {nombre_jugador2}"
            )

        else:
            mensaje_ganador = "Empate"

        texto_ganador = fuente_ganador.render(
            mensaje_ganador,
            True,
            (255, 255, 255)
        )

        if texto_ganador.get_width() > 960:
            escala_texto = (
                    960 / texto_ganador.get_width()
            )

            texto_ganador = pygame.transform.smoothscale(
                texto_ganador,
                (
                    960,
                    max(
                        1,
                        round(
                            texto_ganador.get_height()
                            * escala_texto
                        )
                    )
                )
            )

        screen.blit(
            texto_ganador,
            texto_ganador.get_rect(
                center=(520, 320)
            )
        )

        dibujar_boton(
            boton_reiniciar,
            "JUGAR DE NUEVO"
        )
        dibujar_boton(boton_score, "SCORE")
        dibujar_boton(boton_volver, "VOLVER")

    pygame.display.update()
