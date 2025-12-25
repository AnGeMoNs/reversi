# =============================================================================
# REVERSI / OTHELLO - Juego de Mesa Digital
# Taller 3 - Matrices
# =============================================================================
# Librerias utilizadas:
# - pygame:para la interfaz grafica, manejo de eventos y audio del juego
#           permite crear ventanas, dibujar figuras y detectar clicks del mouse
# - sys: para terminar el programa completamente cuando el usuario cierra la ventana
#        garantiza que Python salga del bucle principal y libere todos los recursos
# - random: para la seleccion aleatoria de movimientos de la CPU
# - math: para calculos de animaciones (funcion seno para efecto de pulso)
# - datetime: para registrar fecha/hora en el guardado de partidas
# - os: para crear carpetas y manejar rutas de archivos
# =============================================================================

import pygame
import sys
import random
import math
from datetime import datetime
import os

# Configuracion de dimensiones
ANCHO_VENTANA = 640
ALTO_VENTANA = 780
FILAS = 8
COLUMNAS = 8
TAMANO_CELDA = ANCHO_VENTANA // COLUMNAS

# Configuracion de colores
VERDE_FELPA = (0, 100, 0)
VERDE_LINEA = (0, 120, 0)
MADERA = (101, 67, 33)
MADERA_CLARA = (139, 69, 19)
NEGRO_FICHA = (20, 20, 20)
BLANCO_FICHA = (240, 240, 240)
DORADO = (218, 165, 32)
AZUL_BOTON = (70, 130, 180)
GRIS_OSCURO = (30, 30, 30)
COLOR_TEXTO = (255, 255, 255)
VERDE_ACCION = (34, 139, 34)
ROJO_SALIR = (150, 50, 50)

# Estados del juego
ESTADO_MENU = "MENU"
ESTADO_JUGANDO = "JUGANDO"
ESTADO_PAUSA = "PAUSA"
ESTADO_FIN = "FIN"
ESTADO_SELECCION_TURNO = "SELECCION_TURNO"
ESTADO_REGLAS = "REGLAS"

# Modos de juego
MODO_CPU = 1
MODO_PVP = 2

# Directorio para guardar partidas
DIRECTORIO_PARTIDAS = "partidas_reversi"

# Inicializacion de pygame
pygame.init()
pygame.mixer.init()

# Cargar archivos de audio
try:
    sonido_ficha = pygame.mixer.Sound("audioficha.wav")
    sonido_victoria = pygame.mixer.Sound("victoria.wav")
    sonido_ficha.set_volume(0.7)
    sonido_victoria.set_volume(0.8)
    audio_disponible = True
    print("Audio cargado correctamente")
except:
    audio_disponible = False
    print("No se pudo cargar el audio")

# Configuracion de pantalla y fuentes
pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
pygame.display.set_caption("Reversi / Othello")
reloj = pygame.time.Clock()

fuente_titulo = pygame.font.SysFont("Arial", 48, bold=True)
fuente_grande = pygame.font.SysFont("Arial", 36, bold=True)
fuente_media = pygame.font.SysFont("Arial", 28, bold=True)
fuente_pequena = pygame.font.SysFont("Arial", 20)
fuente_mini = pygame.font.SysFont("Arial", 16)

# Funciones para gestion de archivos
def crear_directorio_partidas():
    # Crea la carpeta para guardar partidas si no existe
    # No recibe parametros, no retorna nada
    if not os.path.exists(DIRECTORIO_PARTIDAS):
        os.makedirs(DIRECTORIO_PARTIDAS)

def guardar_partida(tablero, modo, ganador, puntos_negras, puntos_blancas, movimientos=0, duracion=0):
    # Guarda la partida finalizada en un archivo .txt
    # Parametros: tablero (matriz), modo (int), ganador (str), puntos de cada color, movs y duracion
    # Retorna: tupla (exito: bool, nombre_archivo: str o None)
    crear_directorio_partidas()
    timestamp = datetime.now()
    nombre_archivo = timestamp.strftime("partida_%Y%m%d_%H%M%S.txt")
    ruta = os.path.join(DIRECTORIO_PARTIDAS, nombre_archivo)
    modo_texto = "Jugador vs CPU" if modo == MODO_CPU else "Jugador vs Jugador"
    diferencia = abs(puntos_negras - puntos_blancas)
    total = puntos_negras + puntos_blancas
    minutos = duracion // 60
    segundos = duracion % 60
    
    try:
        with open(ruta, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("         REVERSI / OTHELLO - REGISTRO DE PARTIDA\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Fecha: {timestamp.strftime('%d/%m/%Y')}\n")
            f.write(f"Hora: {timestamp.strftime('%H:%M:%S')}\n")
            f.write(f"Duracion: {minutos:02d}:{segundos:02d}\n")
            f.write(f"Modo: {modo_texto}\n")
            f.write(f"Movimientos: {movimientos}\n\n")
            f.write("-" * 60 + "\n")
            f.write("                    RESULTADO FINAL\n")
            f.write("-" * 60 + "\n\n")
            
            if ganador == "NEGRAS":
                f.write("GANADOR: JUGADOR 1 (FICHAS NEGRAS)\n")
            elif ganador == "BLANCAS":
                if modo == MODO_CPU:
                    f.write("GANADOR: CPU (FICHAS BLANCAS)\n")
                else:
                    f.write("GANADOR: JUGADOR 2 (FICHAS BLANCAS)\n")
            else:
                f.write("RESULTADO: EMPATE\n")
            
            f.write(f"\nFichas Negras: {puntos_negras}\n")
            f.write(f"Fichas Blancas: {puntos_blancas}\n")
            f.write(f"Diferencia: {diferencia}\n")
            f.write(f"Total fichas: {total}\n\n")
            f.write("-" * 60 + "\n")
            f.write("              TABLERO FINAL (8x8)\n")
            f.write("-" * 60 + "\n\n")
            f.write("    A  B  C  D  E  F  G  H\n")
            f.write("  +" + "--+" * 8 + "\n")
            
            for fila_idx, fila in enumerate(tablero):
                f.write(f"{fila_idx + 1} |")
                for celda in fila:
                    if celda == "N": f.write(" N|")
                    elif celda == "B": f.write(" B|")
                    else: f.write("  |")
                f.write("\n")
                f.write("  +" + "--+" * 8 + "\n")
            
            f.write("\nN = Negras  |  B = Blancas\n\n")
            f.write("=" * 60 + "\n")
        return True, nombre_archivo
    except Exception as e:
        print(f"Error al guardar: {e}")
        return False, None

# Funciones para logica del juego
def crear_tablero():
    # Crea la matriz 8x8 del tablero con las 4 fichas iniciales en el centro
    # No recibe parametros
    # Retorna: lista de listas (matriz) con las fichas iniciales
    tablero = [["." for _ in range(COLUMNAS)] for _ in range(FILAS)]
    centro_f = FILAS // 2
    centro_c = COLUMNAS // 2
    # Posicion inicial: 2 blancas y 2 negras en el centro
    tablero[centro_f - 1][centro_c - 1] = "B"
    tablero[centro_f][centro_c] = "B"
    tablero[centro_f - 1][centro_c] = "N"
    tablero[centro_f][centro_c - 1] = "N"
    return tablero

def es_movimiento_valido(tablero, fila, col, jugador):
    # Verifica si un movimiento es valido segun las reglas de Reversi
    # Parametros: tablero (matriz), fila y col (int), jugador ("N" o "B")
    # Retorna: lista de fichas a voltear si es valido, False si no lo es
    if tablero[fila][col] != ".":
        return False
    rival = "B" if jugador == "N" else "N"
    fichas_voltear = []
    # Las 8 direcciones posibles: arriba, abajo, izq, der y las 4 diagonales
    direcciones = [(0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)]
    
    for df, dc in direcciones:
        f, c = fila + df, col + dc
        camino = []
        while 0 <= f < FILAS and 0 <= c < COLUMNAS and tablero[f][c] == rival:
            camino.append((f, c))
            f += df
            c += dc
        if camino and 0 <= f < FILAS and 0 <= c < COLUMNAS and tablero[f][c] == jugador:
            fichas_voltear.extend(camino)
    
    return fichas_voltear if fichas_voltear else False

def obtener_movimientos_validos(tablero, jugador):
    # Busca todos los movimientos posibles para un jugador
    # Parametros: tablero (matriz), jugador ("N" o "B")
    # Retorna: diccionario {(fila,col): [fichas_a_voltear]}
    movimientos = {}
    for f in range(FILAS):
        for c in range(COLUMNAS):
            resultado = es_movimiento_valido(tablero, f, c, jugador)
            if resultado:
                movimientos[(f, c)] = resultado
    return movimientos

def aplicar_movimiento(tablero, fila, col, jugador, fichas_voltear):
    # Coloca la ficha y voltea las fichas capturadas
    # Parametros: tablero, posicion (fila,col), jugador y lista de fichas a voltear
    # Retorna: el tablero actualizado
    tablero[fila][col] = jugador
    for f, c in fichas_voltear:
        tablero[f][c] = jugador
    if audio_disponible:
        sonido_ficha.play(maxtime=1000)
    return tablero

def contar_puntos(tablero):
    # Cuenta cuantas fichas tiene cada jugador
    # Parametros: tablero (matriz)
    # Retorna: tupla (fichas_negras, fichas_blancas)
    negras = sum(fila.count("N") for fila in tablero)
    blancas = sum(fila.count("B") for fila in tablero)
    return negras, blancas

def jugada_cpu(tablero, jugador, movimientos_validos):
    # Calcula el mejor movimiento para la CPU usando estrategia basica
    # Parametros: tablero, jugador y diccionario de movimientos validos
    # Retorna: tupla (fila,col) del mejor movimiento o None si no hay
    if not movimientos_validos:
        return None
    # Posiciones estrategicas del tablero
    esquinas = [(0, 0), (0, 7), (7, 0), (7, 7)]
    peligrosas = [(0,1),(1,0),(1,1),(0,6),(1,6),(1,7),(6,0),(6,1),(7,1),(6,6),(6,7),(7,6)]
    bordes = []
    for f in range(FILAS):
        for c in range(COLUMNAS):
            if (f == 0 or f == 7 or c == 0 or c == 7) and (f,c) not in esquinas and (f,c) not in peligrosas:
                bordes.append((f, c))
    
    # Prioridad 1: esquinas
    mov_esquina = [m for m in movimientos_validos.keys() if m in esquinas]
    if mov_esquina:
        return random.choice(mov_esquina)
    
    # Prioridad 2: evitar posiciones peligrosas
    mov_seguros = [m for m in movimientos_validos.keys() if m not in peligrosas]
    if not mov_seguros:
        mov_seguros = list(movimientos_validos.keys())
    
    # Prioridad 3: evaluar mejor movimiento
    mejor_mov = None
    max_punt = -float('inf')
    rival = "B" if jugador == "N" else "N"
    
    for mov in mov_seguros:
        tablero_copia = [fila[:] for fila in tablero]
        aplicar_movimiento(tablero_copia, mov[0], mov[1], jugador, movimientos_validos[mov])
        capturas = len(movimientos_validos[mov])
        mov_rival = obtener_movimientos_validos(tablero_copia, rival)
        punt = capturas - (len(mov_rival) * 0.5)
        if mov in bordes:
            punt += 5
        if punt > max_punt:
            max_punt = punt
            mejor_mov = mov
    
    return mejor_mov

# Funciones graficas
def dibujar_texto_centrado(texto, fuente, color, y):
    # Dibuja un texto centrado horizontalmente en la pantalla
    # Parametros: texto (str), fuente, color (RGB) y posicion vertical y
    # No retorna nada, dibuja directamente en pantalla
    superficie = fuente.render(texto, True, color)
    rect = superficie.get_rect(center=(ANCHO_VENTANA // 2, y))
    pantalla.blit(superficie, rect)

def dibujar_ficha_3d(x, y, color, escala=1.0):
    # Dibuja una ficha con efecto 3D (sombra y brillo)
    # Parametros: posicion x,y, color RGB y escala (para animacion)
    # No retorna nada, dibuja directamente en pantalla
    radio = int((TAMANO_CELDA // 2 - 6) * escala)
    if radio <= 0:
        return
    # Sombra, ficha y punto de brillo
    pygame.draw.circle(pantalla, (0, 0, 0), (x + 3, y + 3), radio)
    pygame.draw.circle(pantalla, color, (x, y), radio)
    brillo = (255, 255, 255) if color == BLANCO_FICHA else (80, 80, 80)
    pygame.draw.circle(pantalla, brillo, (x - radio//3, y - radio//3), max(1, radio // 4))

def dibujar_menu():
    # Dibuja el menu principal del juego con los botones
    # No recibe parametros
    # Retorna: tupla con los rectangulos de los botones (turno, reglas)
    pantalla.fill(GRIS_OSCURO)
    sombra = fuente_titulo.render("REVERSI / OTHELLO", True, (50, 50, 50))
    pantalla.blit(sombra, (ANCHO_VENTANA//2 - sombra.get_width()//2 + 3, 73))
    dibujar_texto_centrado("REVERSI / OTHELLO", fuente_titulo, DORADO, 70)
    dibujar_texto_centrado("Selecciona un modo de juego:", fuente_media, COLOR_TEXTO, 150)
    
    pygame.draw.rect(pantalla, AZUL_BOTON, (100, 190, ANCHO_VENTANA - 200, 60), border_radius=15)
    dibujar_texto_centrado("Presiona 1: Jugador vs CPU", fuente_media, COLOR_TEXTO, 220)
    
    pygame.draw.rect(pantalla, MADERA_CLARA, (100, 270, ANCHO_VENTANA - 200, 60), border_radius=15)
    dibujar_texto_centrado("Presiona 2: Jugador vs Jugador", fuente_media, COLOR_TEXTO, 300)
    
    btn_turno = pygame.Rect(80, 360, ANCHO_VENTANA - 160, 40)
    pygame.draw.rect(pantalla, (60, 60, 60), btn_turno, border_radius=8)
    pygame.draw.rect(pantalla, DORADO, btn_turno, 2, border_radius=8)
    dibujar_texto_centrado("Clic aqui para elegir quien inicia", fuente_pequena, DORADO, 380)
    
    btn_reglas = pygame.Rect(80, 420, ANCHO_VENTANA - 160, 40)
    pygame.draw.rect(pantalla, VERDE_ACCION, btn_reglas, border_radius=8)
    dibujar_texto_centrado("[?] REGLAS DEL JUEGO", fuente_pequena, COLOR_TEXTO, 440)
    
    instrucciones = ["-> Encierra fichas rivales para capturarlas",
                     "-> Presiona ESC durante el juego para pausar",
                     "-> Gana quien tenga mas fichas al final"]
    y = 500
    for linea in instrucciones:
        dibujar_texto_centrado(linea, fuente_mini, (150, 150, 150), y)
        y += 28
    
    return btn_turno, btn_reglas

def dibujar_menu_seleccion_turno(turno_inicial):
    # Dibuja la pantalla para elegir quien empieza (negras o blancas)
    # Parametros: turno_inicial ("N" o "B") para mostrar cual esta seleccionado
    # Retorna: tupla con los 3 rectangulos de botones
    pantalla.fill(GRIS_OSCURO)
    dibujar_texto_centrado("QUIEN INICIA EL JUEGO?", fuente_titulo, DORADO, 100)
    dibujar_texto_centrado("Selecciona el color que movera primero:", fuente_media, COLOR_TEXTO, 180)
    
    btn_negras = pygame.Rect(100, 250, ANCHO_VENTANA - 200, 100)
    color_n = (50, 50, 50) if turno_inicial == "N" else (30, 30, 30)
    pygame.draw.rect(pantalla, color_n, btn_negras, border_radius=15)
    if turno_inicial == "N":
        pygame.draw.rect(pantalla, DORADO, btn_negras, 3, border_radius=15)
    pygame.draw.circle(pantalla, NEGRO_FICHA, (150, 300), 30)
    dibujar_texto_centrado("NEGRAS INICIAN", fuente_grande, COLOR_TEXTO, 300)
    if turno_inicial == "N":
        dibujar_texto_centrado(">>> Seleccionado <<<", fuente_pequena, DORADO, 330)
    
    btn_blancas = pygame.Rect(100, 380, ANCHO_VENTANA - 200, 100)
    color_b = (70, 70, 70) if turno_inicial == "B" else (40, 40, 40)
    pygame.draw.rect(pantalla, color_b, btn_blancas, border_radius=15)
    if turno_inicial == "B":
        pygame.draw.rect(pantalla, DORADO, btn_blancas, 3, border_radius=15)
    pygame.draw.circle(pantalla, BLANCO_FICHA, (150, 430), 30)
    dibujar_texto_centrado("BLANCAS INICIAN", fuente_grande, (200, 200, 200), 430)
    if turno_inicial == "B":
        dibujar_texto_centrado(">>> Seleccionado <<<", fuente_pequena, DORADO, 460)
    
    btn_confirmar = pygame.Rect(120, 530, ANCHO_VENTANA - 240, 60)
    pygame.draw.rect(pantalla, VERDE_ACCION, btn_confirmar, border_radius=12)
    dibujar_texto_centrado("CONFIRMAR Y VOLVER", fuente_media, COLOR_TEXTO, 560)
    dibujar_texto_centrado("Haz clic en una opcion para seleccionar", fuente_mini, (150, 150, 150), 630)
    
    return btn_negras, btn_blancas, btn_confirmar

def dibujar_reglas(pagina=0):
    # Muestra la pantalla con las reglas del juego (2 paginas)
    # Parametros: pagina (0 o 1) indica que pagina mostrar
    # Retorna: tupla con los botones de navegacion y volver
    pantalla.fill(GRIS_OSCURO)
    dibujar_texto_centrado("REGLAS DE REVERSI / OTHELLO", fuente_grande, DORADO, 40)
    pygame.draw.line(pantalla, DORADO, (50, 65), (ANCHO_VENTANA - 50, 65), 2)
    
    if pagina == 0:
        reglas = [
            ("OBJETIVO DEL JUEGO:", DORADO, fuente_media),
            ("Tener mas fichas de tu color que el oponente", (200, 200, 200), fuente_pequena),
            ("cuando termine la partida.", (200, 200, 200), fuente_pequena),
            ("", None, None),
            ("CONFIGURACION INICIAL:", DORADO, fuente_media),
            ("- Tablero de 8x8 casillas", (200, 200, 200), fuente_pequena),
            ("- 4 fichas en el centro: 2 blancas y 2 negras", (200, 200, 200), fuente_pequena),
            ("- Las negras mueven primero (configurable)", (200, 200, 200), fuente_pequena),
            ("", None, None),
            ("COMO MOVER:", DORADO, fuente_media),
            ("- Coloca fichas donde captures al menos una rival", (200, 200, 200), fuente_pequena),
            ("- Encierra fichas del rival entre tu nueva ficha", (200, 200, 200), fuente_pequena),
            ("  y otra tuya para capturarlas", (200, 200, 200), fuente_pequena),
            ("- Puedes capturar en 8 direcciones", (200, 200, 200), fuente_pequena),
        ]
    else:
        reglas = [
            ("VOLTEAR FICHAS:", DORADO, fuente_media),
            ("- Las fichas capturadas cambian a tu color", (200, 200, 200), fuente_pequena),
            ("- Se voltean TODAS las fichas encerradas", (200, 200, 200), fuente_pequena),
            ("", None, None),
            ("PASAR TURNO:", DORADO, fuente_media),
            ("- Si no tienes movimientos validos,", (200, 200, 200), fuente_pequena),
            ("  el turno pasa automaticamente al rival", (200, 200, 200), fuente_pequena),
            ("", None, None),
            ("FIN DEL JUEGO:", DORADO, fuente_media),
            ("- El juego termina cuando el tablero esta lleno", (200, 200, 200), fuente_pequena),
            ("  o ningun jugador puede mover", (200, 200, 200), fuente_pequena),
            ("- Gana quien tenga MAS fichas de su color", (200, 200, 200), fuente_pequena),
            ("", None, None),
            ("CONSEJOS:", DORADO, fuente_media),
            ("- Las ESQUINAS son muy valiosas", (200, 200, 200), fuente_pequena),
            ("- Evita casillas junto a esquinas vacias", (200, 200, 200), fuente_pequena),
        ]
    
    y = 95
    for texto, color, fuente in reglas:
        if texto == "":
            y += 10
        else:
            superficie = fuente.render(texto, True, color)
            pantalla.blit(superficie, (40, y))
            y += 28
    
    dibujar_texto_centrado(f"Pagina {pagina + 1} de 2", fuente_mini, (150, 150, 150), 600)
    
    btn_ant = None
    btn_sig = None
    
    if pagina > 0:
        btn_ant = pygame.Rect(50, 630, 150, 40)
        pygame.draw.rect(pantalla, AZUL_BOTON, btn_ant, border_radius=8)
        txt = fuente_pequena.render("<< Anterior", True, COLOR_TEXTO)
        pantalla.blit(txt, (btn_ant.centerx - txt.get_width()//2, 640))
    
    if pagina < 1:
        btn_sig = pygame.Rect(ANCHO_VENTANA - 200, 630, 150, 40)
        pygame.draw.rect(pantalla, AZUL_BOTON, btn_sig, border_radius=8)
        txt = fuente_pequena.render("Siguiente >>", True, COLOR_TEXTO)
        pantalla.blit(txt, (btn_sig.centerx - txt.get_width()//2, 640))
    
    btn_volver = pygame.Rect(ANCHO_VENTANA//2 - 100, 690, 200, 45)
    pygame.draw.rect(pantalla, VERDE_ACCION, btn_volver, border_radius=10)
    dibujar_texto_centrado("VOLVER AL MENU", fuente_pequena, COLOR_TEXTO, 712)
    
    return btn_volver, btn_ant, btn_sig

def dibujar_menu_pausa(tablero, turno, modo, tiempo=0):
    # Dibuja el menu de pausa con el tablero de fondo oscurecido
    # Parametros: tablero, turno actual, modo de juego y tiempo transcurrido
    # No retorna nada, muestra opciones de continuar/reiniciar/salir
    dibujar_tablero_y_panel(tablero, {}, turno, modo, None, tiempo)
    overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    pantalla.blit(overlay, (0, 0))
    
    dibujar_texto_centrado("JUEGO PAUSADO", fuente_titulo, DORADO, 150)
    negras, blancas = contar_puntos(tablero)
    dibujar_texto_centrado("Puntuacion Actual:", fuente_media, COLOR_TEXTO, 230)
    dibujar_texto_centrado(f"Negras: {negras}  -  Blancas: {blancas}", fuente_media, (200, 200, 200), 270)
    
    pygame.draw.rect(pantalla, VERDE_ACCION, (120, 340, ANCHO_VENTANA - 240, 55), border_radius=12)
    dibujar_texto_centrado("Presiona C para CONTINUAR", fuente_media, COLOR_TEXTO, 367)
    
    pygame.draw.rect(pantalla, AZUL_BOTON, (120, 420, ANCHO_VENTANA - 240, 55), border_radius=12)
    dibujar_texto_centrado("Presiona R para REINICIAR", fuente_media, COLOR_TEXTO, 447)
    
    pygame.draw.rect(pantalla, MADERA_CLARA, (120, 500, ANCHO_VENTANA - 240, 55), border_radius=12)
    dibujar_texto_centrado("Presiona M para MENU", fuente_media, COLOR_TEXTO, 527)
    
    pygame.draw.rect(pantalla, ROJO_SALIR, (120, 580, ANCHO_VENTANA - 240, 55), border_radius=12)
    dibujar_texto_centrado("Presiona ESC para SALIR", fuente_media, COLOR_TEXTO, 607)

def dibujar_tablero_y_panel(tablero, movimientos, turno, modo, animadas=None, tiempo=0):
    # Dibuja el tablero completo con las fichas y el panel de informacion
    # Parametros: tablero (matriz), movimientos validos, turno, modo, animaciones y tiempo
    # No retorna nada, dibuja el tablero, fichas, indicadores y puntuacion
    pygame.draw.rect(pantalla, GRIS_OSCURO, (0, ANCHO_VENTANA, ANCHO_VENTANA, ALTO_VENTANA - ANCHO_VENTANA))
    pygame.draw.rect(pantalla, VERDE_FELPA, (0, 0, ANCHO_VENTANA, ANCHO_VENTANA))
    
    # Cuadricula
    for i in range(FILAS + 1):
        pygame.draw.line(pantalla, VERDE_LINEA, (0, i * TAMANO_CELDA), (ANCHO_VENTANA, i * TAMANO_CELDA), 2)
        pygame.draw.line(pantalla, VERDE_LINEA, (i * TAMANO_CELDA, 0), (i * TAMANO_CELDA, ANCHO_VENTANA), 2)
    
    # Puntos decorativos
    for pf, pc in [(2, 2), (2, 6), (6, 2), (6, 6)]:
        pygame.draw.circle(pantalla, (0, 0, 0), (pc * TAMANO_CELDA, pf * TAMANO_CELDA), 4)
    
    # Fichas
    for f in range(FILAS):
        for c in range(COLUMNAS):
            x = c * TAMANO_CELDA + TAMANO_CELDA // 2
            y = f * TAMANO_CELDA + TAMANO_CELDA // 2
            escala = 1.0
            if animadas and (f, c) in animadas:
                escala = 0.3 + (0.7 * animadas[(f, c)])
            if tablero[f][c] == "N":
                dibujar_ficha_3d(x, y, NEGRO_FICHA, escala)
            elif tablero[f][c] == "B":
                dibujar_ficha_3d(x, y, BLANCO_FICHA, escala)
    
    # Indicadores de movimientos validos
    es_humano = (turno == "N") or (turno == "B" and modo == MODO_PVP)
    if es_humano and movimientos:
        for (f, c) in movimientos.keys():
            x = c * TAMANO_CELDA + TAMANO_CELDA // 2
            y = f * TAMANO_CELDA + TAMANO_CELDA // 2
            superficie = pygame.Surface((TAMANO_CELDA, TAMANO_CELDA), pygame.SRCALPHA)
            radio = 12 + int(3 * math.sin(pygame.time.get_ticks() * 0.005))
            pygame.draw.circle(superficie, (255, 255, 0, 100), (TAMANO_CELDA//2, TAMANO_CELDA//2), radio)
            pygame.draw.circle(superficie, (255, 255, 0, 150), (TAMANO_CELDA//2, TAMANO_CELDA//2), radio, 2)
            pantalla.blit(superficie, (c * TAMANO_CELDA, f * TAMANO_CELDA))
    
    # Panel de informacion
    negras, blancas = contar_puntos(tablero)
    dibujar_texto_centrado("INFORMACION DEL JUEGO", fuente_pequena, DORADO, ANCHO_VENTANA + 15)
    pygame.draw.line(pantalla, DORADO, (50, ANCHO_VENTANA + 30), (ANCHO_VENTANA - 50, ANCHO_VENTANA + 30), 2)
    
    y_punt = ANCHO_VENTANA + 55
    pygame.draw.circle(pantalla, NEGRO_FICHA, (80, y_punt), 18)
    pantalla.blit(fuente_media.render(f"Negras: {negras}", True, COLOR_TEXTO), (120, y_punt - 18))
    pygame.draw.circle(pantalla, BLANCO_FICHA, (380, y_punt), 18)
    pantalla.blit(fuente_media.render(f"Blancas: {blancas}", True, COLOR_TEXTO), (420, y_punt - 18))
    
    # Cronometro
    minutos = tiempo // 60
    segundos = tiempo % 60
    txt_tiempo = fuente_media.render(f"{minutos:02d}:{segundos:02d}", True, DORADO)
    pantalla.blit(txt_tiempo, (ANCHO_VENTANA // 2 - txt_tiempo.get_width() // 2, y_punt - 18))
    
    # Turno actual
    y_turno = ANCHO_VENTANA + 100
    if turno == "N":
        nombre = "JUGADOR 1 (Negras)"
        color = NEGRO_FICHA
    else:
        nombre = "CPU (Blancas)" if modo == MODO_CPU else "JUGADOR 2 (Blancas)"
        color = BLANCO_FICHA
    
    pantalla.blit(fuente_media.render("Turno actual:", True, (180, 180, 180)), (50, y_turno))
    escala = 1.0 + 0.15 * math.sin(pygame.time.get_ticks() * 0.003)
    pygame.draw.circle(pantalla, color, (250, y_turno + 15), int(20 * escala))
    pantalla.blit(fuente_media.render(nombre, True, DORADO), (290, y_turno))

def mostrar_pantalla_final(tablero, modo, movimientos, info_guardado):
    # Muestra la pantalla de fin de juego con el ganador y estadisticas
    # Parametros: tablero, modo de juego, total de movimientos e info del guardado
    # No retorna nada, muestra resultado y opciones de menu/salir
    overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 220))
    pantalla.blit(overlay, (0, 0))
    
    negras, blancas = contar_puntos(tablero)
    if negras > blancas:
        txt_ganador = "GANAN LAS NEGRAS!"
    elif blancas > negras:
        txt_ganador = "GANAN LAS BLANCAS!"
    else:
        txt_ganador = "EMPATE!"
    
    dibujar_texto_centrado("FIN DEL JUEGO", fuente_titulo, DORADO, 220)
    sombra = fuente_grande.render(txt_ganador, True, (50, 50, 50))
    pantalla.blit(sombra, sombra.get_rect(center=(ANCHO_VENTANA//2 + 3, 303)))
    dibujar_texto_centrado(txt_ganador, fuente_grande, DORADO, 300)
    dibujar_texto_centrado(f"Negras: {negras}  -  Blancas: {blancas}", fuente_media, (200, 200, 200), 370)
    
    diferencia = abs(negras - blancas)
    if diferencia > 0:
        dibujar_texto_centrado(f"Diferencia: {diferencia} fichas", fuente_pequena, (150, 150, 150), 410)
    
    exito, archivo = info_guardado
    if exito:
        dibujar_texto_centrado(f"Partida guardada: {archivo}", fuente_mini, (100, 255, 100), 450)
    
    pygame.draw.rect(pantalla, AZUL_BOTON, (120, 490, ANCHO_VENTANA - 240, 50), border_radius=10)
    dibujar_texto_centrado("Presiona M para volver al Menu", fuente_pequena, COLOR_TEXTO, 515)
    
    pygame.draw.rect(pantalla, ROJO_SALIR, (120, 560, ANCHO_VENTANA - 240, 50), border_radius=10)
    dibujar_texto_centrado("Presiona ESC para Salir", fuente_pequena, COLOR_TEXTO, 585)

# Funcion principal
def main():
    # Funcion principal que ejecuta el bucle del juego
    # Maneja todos los estados: menu, jugando, pausa, fin
    # No recibe parametros ni retorna nada
    
    # Variables de estado
    estado = ESTADO_MENU
    tablero = None
    turno = "N"
    turno_inicial = "N"
    modo_juego = MODO_CPU
    movimientos_totales = 0
    
    # Variables de animacion
    fichas_animadas = {}
    tiempo_animacion = 300
    
    # Variables de CPU
    tiempo_ultimo_mov_cpu = 0
    RETRASO_CPU = 800
    cpu_ya_jugo = False
    
    # Variables de guardado
    partida_guardada = False
    info_guardado = (False, None)
    
    # Variables de interfaz
    btn_turno = None
    btn_reglas = None
    pagina_reglas = 0
    
    # Variables de tiempo
    tiempo_inicio = 0
    duracion = 0
    
    # Control de sonido
    sonido_victoria_reproducido = False
    
    # Bucle principal
    while True:
        tiempo_actual = pygame.time.get_ticks()
        
        # Procesamiento de eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Eventos en menu principal
            if estado == ESTADO_MENU:
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_1:
                        modo_juego = MODO_CPU
                        tablero = crear_tablero()
                        turno = turno_inicial
                        fichas_animadas = {}
                        movimientos_totales = 0
                        cpu_ya_jugo = False
                        partida_guardada = False
                        sonido_victoria_reproducido = False
                        tiempo_inicio = tiempo_actual
                        estado = ESTADO_JUGANDO
                        tiempo_ultimo_mov_cpu = tiempo_actual
                    elif evento.key == pygame.K_2:
                        modo_juego = MODO_PVP
                        tablero = crear_tablero()
                        turno = turno_inicial
                        fichas_animadas = {}
                        movimientos_totales = 0
                        partida_guardada = False
                        sonido_victoria_reproducido = False
                        tiempo_inicio = tiempo_actual
                        estado = ESTADO_JUGANDO
                
                if evento.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    if btn_turno and btn_turno.collidepoint(mx, my):
                        estado = ESTADO_SELECCION_TURNO
                    elif btn_reglas and btn_reglas.collidepoint(mx, my):
                        estado = ESTADO_REGLAS
                        pagina_reglas = 0
            
            # Eventos en seleccion de turno
            elif estado == ESTADO_SELECCION_TURNO:
                if evento.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    btn_negras = pygame.Rect(100, 250, ANCHO_VENTANA - 200, 100)
                    btn_blancas = pygame.Rect(100, 380, ANCHO_VENTANA - 200, 100)
                    btn_confirmar = pygame.Rect(120, 530, ANCHO_VENTANA - 240, 60)
                    
                    if btn_negras.collidepoint(mx, my):
                        turno_inicial = "N"
                    elif btn_blancas.collidepoint(mx, my):
                        turno_inicial = "B"
                    elif btn_confirmar.collidepoint(mx, my):
                        estado = ESTADO_MENU
                
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    estado = ESTADO_MENU
            
            # Eventos en reglas
            elif estado == ESTADO_REGLAS:
                if evento.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    btn_volver, btn_ant, btn_sig = dibujar_reglas(pagina_reglas)
                    if btn_volver.collidepoint(mx, my):
                        estado = ESTADO_MENU
                    elif btn_ant and btn_ant.collidepoint(mx, my):
                        pagina_reglas = max(0, pagina_reglas - 1)
                    elif btn_sig and btn_sig.collidepoint(mx, my):
                        pagina_reglas = min(1, pagina_reglas + 1)
                
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        estado = ESTADO_MENU
                    elif evento.key == pygame.K_LEFT:
                        pagina_reglas = max(0, pagina_reglas - 1)
                    elif evento.key == pygame.K_RIGHT:
                        pagina_reglas = min(1, pagina_reglas + 1)
            
            # Eventos durante el juego
            elif estado == ESTADO_JUGANDO:
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    estado = ESTADO_PAUSA
                    continue
                
                movimientos = obtener_movimientos_validos(tablero, turno)
                es_humano = (turno == "N") or (turno == "B" and modo_juego == MODO_PVP)
                
                if es_humano and evento.type == pygame.MOUSEBUTTONDOWN:
                    if movimientos and not fichas_animadas:
                        mx, my = pygame.mouse.get_pos()
                        if my < ANCHO_VENTANA:
                            col = mx // TAMANO_CELDA
                            fila = my // TAMANO_CELDA
                            if (fila, col) in movimientos:
                                tablero = aplicar_movimiento(tablero, fila, col, turno, movimientos[(fila, col)])
                                fichas_animadas[(fila, col)] = 0.0
                                movimientos_totales += 1
                                turno = "B" if turno == "N" else "N"
                                tiempo_ultimo_mov_cpu = tiempo_actual
                                cpu_ya_jugo = False
            
            # Eventos en pausa
            elif estado == ESTADO_PAUSA:
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_c:
                        estado = ESTADO_JUGANDO
                        tiempo_ultimo_mov_cpu = tiempo_actual
                    elif evento.key == pygame.K_r:
                        tablero = crear_tablero()
                        turno = turno_inicial
                        fichas_animadas = {}
                        movimientos_totales = 0
                        cpu_ya_jugo = False
                        partida_guardada = False
                        sonido_victoria_reproducido = False
                        tiempo_inicio = tiempo_actual
                        estado = ESTADO_JUGANDO
                        tiempo_ultimo_mov_cpu = tiempo_actual
                    elif evento.key == pygame.K_m:
                        estado = ESTADO_MENU
                    elif evento.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            
            # Eventos en pantalla final
            elif estado == ESTADO_FIN:
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_m:
                        estado = ESTADO_MENU
                    elif evento.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
        
        # Actualizacion de animaciones
        completadas = []
        for pos, progreso in fichas_animadas.items():
            nuevo = progreso + (1.0 / tiempo_animacion) * (1000 / 60)
            if nuevo >= 1.0:
                completadas.append(pos)
            else:
                fichas_animadas[pos] = nuevo
        for pos in completadas:
            del fichas_animadas[pos]
        
        # Renderizado segun estado
        if estado == ESTADO_MENU:
            btn_turno, btn_reglas = dibujar_menu()
        
        elif estado == ESTADO_SELECCION_TURNO:
            dibujar_menu_seleccion_turno(turno_inicial)
        
        elif estado == ESTADO_REGLAS:
            dibujar_reglas(pagina_reglas)
        
        elif estado == ESTADO_JUGANDO:
            movimientos = obtener_movimientos_validos(tablero, turno)
            duracion = (tiempo_actual - tiempo_inicio) // 1000
            dibujar_tablero_y_panel(tablero, movimientos, turno, modo_juego, fichas_animadas, duracion)
            
            # Logica de CPU
            if (modo_juego == MODO_CPU and turno == "B" and 
                not fichas_animadas and not cpu_ya_jugo and
                tiempo_actual - tiempo_ultimo_mov_cpu > RETRASO_CPU):
                
                if movimientos:
                    mov = jugada_cpu(tablero, "B", movimientos)
                    if mov:
                        tablero = aplicar_movimiento(tablero, mov[0], mov[1], "B", movimientos[mov])
                        fichas_animadas[mov] = 0.0
                        movimientos_totales += 1
                        turno = "N"
                        cpu_ya_jugo = True
                        tiempo_ultimo_mov_cpu = tiempo_actual
                else:
                    mov_rival = obtener_movimientos_validos(tablero, "N")
                    if mov_rival:
                        turno = "N"
                        cpu_ya_jugo = True
                    else:
                        estado = ESTADO_FIN
            
            # Verificar fin de juego
            if not movimientos and not fichas_animadas and estado == ESTADO_JUGANDO:
                rival = "B" if turno == "N" else "N"
                mov_rival = obtener_movimientos_validos(tablero, rival)
                if mov_rival:
                    turno = rival
                    tiempo_ultimo_mov_cpu = tiempo_actual
                    cpu_ya_jugo = False
                else:
                    estado = ESTADO_FIN
        
        elif estado == ESTADO_PAUSA:
            duracion = (tiempo_actual - tiempo_inicio) // 1000
            dibujar_menu_pausa(tablero, turno, modo_juego, duracion)
        
        elif estado == ESTADO_FIN:
            if audio_disponible and not sonido_victoria_reproducido:
                sonido_victoria.play()
                sonido_victoria_reproducido = True
            
            if not partida_guardada:
                duracion = (tiempo_actual - tiempo_inicio) // 1000
                negras, blancas = contar_puntos(tablero)
                if negras > blancas:
                    ganador = "NEGRAS"
                elif blancas > negras:
                    ganador = "BLANCAS"
                else:
                    ganador = "EMPATE"
                info_guardado = guardar_partida(tablero, modo_juego, ganador, negras, blancas, movimientos_totales, duracion)
                partida_guardada = True
            
            dibujar_tablero_y_panel(tablero, {}, turno, modo_juego, None, duracion)
            mostrar_pantalla_final(tablero, modo_juego, movimientos_totales, info_guardado)
        
        pygame.display.flip()
        reloj.tick(60)

if __name__ == "__main__":
    main()
