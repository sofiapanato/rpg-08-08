import pygame
import random

# Configuración del Tetris simplificado
ANCHO_GRILLA = 8
ALTO_GRILLA = 16
TAMANO_BLOQUE = 25

# Únicamente 4 tipos de bloques para facilitar el juego
FORMAS = [
    # Cuadrado (O)
    [[1, 1],
     [1, 1]],
    # Línea (I)
    [[1, 1, 1, 1]],
    # T (T)
    [[0, 1, 0],
     [1, 1, 1]],
    # L (L)
    [[1, 0],
     [1, 0],
     [1, 1]]
]

COLORES = [
    (0, 255, 255),  # Cyan
    (255, 255, 0),  # Amarillo
    (128, 0, 128),  # Morado
    (255, 165, 0)   # Naranja
]

def crear_mision_tetris(ancho, alto):
    return {
        "grilla": [[0 for _ in range(ANCHO_GRILLA)] for _ in range(ALTO_GRILLA)],
        "pieza_actual": nueva_pieza(),
        "siguiente_pieza": nueva_pieza(),
        "x": ANCHO_GRILLA // 2 - 2,
        "y": 0,
        "tiempo_caida": 0,
        "velocidad_caida": 600,
        "lineas_completadas": 0,
        "lineas_objetivo": 3,
        "listo_para_salir": False,
        "ancho_pantalla": ancho,
        "alto_pantalla": alto
    }

def nueva_pieza():
    idx = random.randint(0, len(FORMAS) - 1)
    return {"forma": FORMAS[idx], "color": COLORES[idx]}

def validar_posicion(grilla, pieza, x_pos, y_pos):
    for r, fila in enumerate(pieza):
        for c, valor in enumerate(fila):
            if valor:
                nx = x_pos + c
                ny = y_pos + r
                if nx < 0 or nx >= ANCHO_GRILLA or ny >= ALTO_GRILLA:
                    return False
                if ny >= 0 and grilla[ny][nx] != 0:
                    return False
    return True

def fijar_pieza(mision):
    pieza = mision["pieza_actual"]["forma"]
    color_pieza = mision["pieza_actual"]["color"]
    
    for r, fila in enumerate(pieza):
        for c, valor in enumerate(fila):
            if valor:
                ny = mision["y"] + r
                nx = mision["x"] + c
                if 0 <= ny < ALTO_GRILLA and 0 <= nx < ANCHO_GRILLA:
                    mision["grilla"][ny][nx] = color_pieza
    
    # Revisar y limpiar líneas completadas
    grilla = mision["grilla"]
    nuevas_filas = [fila for fila in grilla if any(c == 0 for c in fila)]
    lineas_hechas = ALTO_GRILLA - len(nuevas_filas)
    
    if lineas_hechas > 0:
        mision["lineas_completadas"] += lineas_hechas
        for _ in range(lineas_hechas):
            nuevas_filas.insert(0, [0 for _ in range(ANCHO_GRILLA)])
        mision["grilla"] = nuevas_filas

    # Pasar al siguiente bloque (ya no sale automáticamente al cumplir el objetivo)
    mision["pieza_actual"] = mision["siguiente_pieza"]
    mision["siguiente_pieza"] = nueva_pieza()
    mision["x"] = ANCHO_GRILLA // 2 - 2
    mision["y"] = 0

    if not validar_posicion(mision["grilla"], mision["pieza_actual"]["forma"], mision["x"], mision["y"]):
        mision["grilla"] = [[0 for _ in range(ANCHO_GRILLA)] for _ in range(ALTO_GRILLA)]

def manejar_eventos_tetris(mision, evento):
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_LEFT:
            if validar_posicion(mision["grilla"], mision["pieza_actual"]["forma"], mision["x"] - 1, mision["y"]):
                mision["x"] -= 1
        elif evento.key == pygame.K_RIGHT:
            if validar_posicion(mision["grilla"], mision["pieza_actual"]["forma"], mision["x"] + 1, mision["y"]):
                mision["x"] += 1
        elif evento.key == pygame.K_DOWN:
            if validar_posicion(mision["grilla"], mision["pieza_actual"]["forma"], mision["x"], mision["y"] + 1):
                mision["y"] += 1
        elif evento.key == pygame.K_UP or evento.key == pygame.K_SPACE:
            forma_actual = mision["pieza_actual"]["forma"]
            forma_rotada = [list(fila) for fila in zip(*forma_actual[::-1])]
            if validar_posicion(mision["grilla"], forma_rotada, mision["x"], mision["y"]):
                mision["pieza_actual"]["forma"] = forma_rotada
        elif evento.key == pygame.K_ESCAPE:
            # Solo permite salir con ESC si ya completó las 3 líneas
            if mision["lineas_completadas"] >= mision["lineas_objetivo"]:
                mision["listo_para_salir"] = True

def actualizar_tetris(mision):
    tiempo_actual = pygame.time.get_ticks()
    if tiempo_actual - mision["tiempo_caida"] > mision["velocidad_caida"]:
        mision["tiempo_caida"] = tiempo_actual
        if validar_posicion(mision["grilla"], mision["pieza_actual"]["forma"], mision["x"], mision["y"] + 1):
            mision["y"] += 1
        else:
            fijar_pieza(mision)

def dibujar_tetris(mision, pantalla):
    pantalla.fill((10, 10, 25))
    fuente = pygame.font.Font(None, 24)
    fuente_grande = pygame.font.Font(None, 28)
    
    # Centrar la grilla
    offset_x = (mision["ancho_pantalla"] - (ANCHO_GRILLA * TAMANO_BLOQUE)) // 2
    offset_y = (mision["alto_pantalla"] - (ALTO_GRILLA * TAMANO_BLOQUE)) // 2 + 15

    # Marco de la grilla
    rect_grilla = pygame.Rect(offset_x - 2, offset_y - 2, ANCHO_GRILLA * TAMANO_BLOQUE + 4, ALTO_GRILLA * TAMANO_BLOQUE + 4)
    pygame.draw.rect(pantalla, (0, 255, 200), rect_grilla, 2)

    # Dibujar grilla
    for r, fila in enumerate(mision["grilla"]):
        for c, color in enumerate(fila):
            if color:
                pygame.draw.rect(pantalla, color, (offset_x + c * TAMANO_BLOQUE, offset_y + r * TAMANO_BLOQUE, TAMANO_BLOQUE - 1, TAMANO_BLOQUE - 1))

    # Dibujar pieza actual
    pieza = mision["pieza_actual"]["forma"]
    color_pieza = mision["pieza_actual"]["color"]
    for r, fila in enumerate(pieza):
        for c, valor in enumerate(fila):
            if valor:
                px = offset_x + (mision["x"] + c) * TAMANO_BLOQUE
                py = offset_y + (mision["y"] + r) * TAMANO_BLOQUE
                pygame.draw.rect(pantalla, color_pieza, (px, py, TAMANO_BLOQUE - 1, TAMANO_BLOQUE - 1))

    # --- PANEL LATERAL: SIGUIENTE BLOQUE Y CÓDIGO ---
    panel_x = offset_x + (ANCHO_GRILLA * TAMANO_BLOQUE) + 20
    panel_y = offset_y

    # Caja de Siguiente Pieza
    rect_siguiente = pygame.Rect(panel_x, panel_y, 110, 90)
    pygame.draw.rect(pantalla, (20, 20, 45), rect_siguiente, border_radius=5)
    pygame.draw.rect(pantalla, (0, 255, 200), rect_siguiente, 1, border_radius=5)
    
    txt_sig_titulo = fuente.render("Siguiente:", True, (200, 200, 200))
    pantalla.blit(txt_sig_titulo, (panel_x + 10, panel_y + 8))

    # Dibujar miniatura de la siguiente pieza
    sig_forma = mision["siguiente_pieza"]["forma"]
    sig_color = mision["siguiente_pieza"]["color"]
    mini_tam = 15
    for r, fila in enumerate(sig_forma):
        for c, valor in enumerate(fila):
            if valor:
                mx = panel_x + 25 + c * mini_tam
                my = panel_y + 35 + r * mini_tam
                pygame.draw.rect(pantalla, sig_color, (mx, my, mini_tam - 1, mini_tam - 1))

    # Revelar código progresivamente según las líneas completadas (4829)
    lc = mision["lineas_completadas"]
    if lc == 0:
        codigo_mostrado = "_ _ _ _"
    elif lc == 1:
        codigo_mostrado = "4 _ _ _"
    elif lc == 2:
        codigo_mostrado = "4 8 _ _"
    else:
        codigo_mostrado = "4 8 2 9"

    # Caja de Código Revelado
    rect_codigo = pygame.Rect(panel_x, panel_y + 110, 110, 80)
    pygame.draw.rect(pantalla, (20, 20, 45), rect_codigo, border_radius=5)
    pygame.draw.rect(pantalla, (255, 255, 0), rect_codigo, 1, border_radius=5)

    txt_cod_titulo = fuente.render("Código B:", True, (200, 200, 200))
    txt_cod_val = fuente.render(codigo_mostrado, True, (255, 255, 0))
    pantalla.blit(txt_cod_titulo, (panel_x + 15, panel_y + 120))
    pantalla.blit(txt_cod_val, (panel_x + 15, panel_y + 150))

    # Textos superiores e inferiores de la interfaz
    txt_titulo = fuente_grande.render("ACERTIJO TETRIS", True, (255, 255, 255))
    
    if mision["lineas_completadas"] >= mision["lineas_objetivo"]:
        txt_progreso = fuente.render("¡Completado! Presiona ESC para salir", True, (0, 255, 100))
        txt_ayuda = fuente.render("ESC: Salir | Seguir jugando permitido", True, (255, 255, 0))
    else:
        txt_progreso = fuente.render(f"Líneas: {mision['lineas_completadas']} / {mision['lineas_objetivo']}", True, (0, 255, 100))
        txt_ayuda = fuente.render("Flechas: Mover/Rotar | 'K': Saltar misión", True, (180, 180, 180))

    pantalla.blit(txt_titulo, (mision["ancho_pantalla"] // 2 - txt_titulo.get_width() // 2, 10))
    pantalla.blit(txt_progreso, (mision["ancho_pantalla"] // 2 - txt_progreso.get_width() // 2, 35))
    pantalla.blit(txt_ayuda, (mision["ancho_pantalla"] // 2 - txt_ayuda.get_width() // 2, mision["alto_pantalla"] - 25))