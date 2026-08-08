import pygame
import sys
from settings import ANCHO, ALTO, FPS, DIALOGOS_GAME
from player import crearjugadora, moverjugadora, crearobjetomapa
from dialogos import crearsistemadialogos, iniciardialogo, siguientelinea, dibujardialogo

# Importar Misiones
from misiones.spaceinvaders import crearmisionspaceinvaders, actualizarspaceinvaders, teclasspaceinvaders, dibujosspaceinvaders
from misiones.acertijo import crear_mision_tetris, manejar_eventos_tetris, actualizar_tetris, dibujar_tetris
from misiones.peleafinal import crear_mision_pelea_final, actualizar_pelea_final, manejar_eventos_pelea_final, dibujar_pelea_final

# --- INICIALIZACIÓN ---
pygame.init()
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Cyber-Desinfección RPG")
reloj = pygame.time.Clock()
fuente_hud = pygame.font.Font(None, 24)

# --- INSTANCIAS ---
jugadora = crearjugadora(ANCHO // 2, ALTO // 2)
dialogos = crearsistemadialogos(ANCHO, ALTO)

npc_kernel = crearobjetomapa(350, 100, 'assets/sprites/kernel.png', 50, 50)
npc_archive = crearobjetomapa(150, 100, 'assets/sprites/archive_bit.png', 50, 50)
consola_mision1 = crearobjetomapa(650, 250, 'assets/sprites/terminal.png', 50, 50)
consola_mision2 = crearobjetomapa(650, 250, 'assets/sprites/terminal.png', 50, 50)
terminal_b = crearobjetomapa(400, 100, 'assets/sprites/terminal.png', 50, 50)
consola_jefe = crearobjetomapa(400, 100, 'assets/sprites/terminal.png', 50, 50)

mision1 = crearmisionspaceinvaders(ANCHO, ALTO)
mision2 = crear_mision_tetris(ANCHO, ALTO)
mision3 = None

estado_juego = "EXPLORACION"
sala_actual = 1
misiones_completadas = [False, False, False]
codigo_ingresado = ""
CODIGO_CORRECTO = "4829"

# --- BUCLE PRINCIPAL ---
ejecutando = True
while ejecutando:
    reloj.tick(FPS)
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        # --- DEBUG: SALTAR MISIONES CON 'K' ---
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_k:
            if estado_juego == "MISION_1":
                misiones_completadas[0] = True
                sala_actual = 2
                estado_juego = "EXPLORACION"
            elif estado_juego == "MISION_2":
                misiones_completadas[1] = True
                estado_juego = "EXPLORACION"
            elif estado_juego == "MISION_3":
                misiones_completadas[2] = True
                estado_juego = "VICTORIA"

        # --- INTERACCIÓN EN EXPLORACIÓN ---
        if estado_juego == "EXPLORACION":
            if evento.type == pygame.KEYDOWN:
                if dialogos["activo"]:
                    if evento.key == pygame.K_SPACE:
                        siguientelinea(dialogos)
                elif evento.key == pygame.K_SPACE:
                    if sala_actual == 1:
                        if jugadora["rect"].colliderect(npc_kernel["rect"]):
                            iniciardialogo(dialogos, "KERNEL-01", DIALOGOS_GAME["KERNEL_01"])
                        elif jugadora["rect"].colliderect(consola_mision1["rect"]) and not misiones_completadas[0]:
                            estado_juego = "MISION_1"
                    elif sala_actual == 2:
                        if jugadora["rect"].colliderect(npc_archive["rect"]):
                            iniciardialogo(dialogos, "ARCHIVE-BIT", DIALOGOS_GAME["ARCHIVE_BIT"])
                        elif jugadora["rect"].colliderect(consola_mision2["rect"]) and not misiones_completadas[1]:
                            estado_juego = "MISION_2"
                        elif jugadora["rect"].colliderect(terminal_b["rect"]):
                            estado_juego = "INGRESAR_CODIGO"
                            codigo_ingresado = ""
                    elif sala_actual == 3:
                        if jugadora["rect"].colliderect(consola_jefe["rect"]) and not misiones_completadas[2]:
                            mision3 = crear_mision_pelea_final(ANCHO, ALTO, jugadora["corazones"])
                            estado_juego = "MISION_3"

        elif estado_juego == "INGRESAR_CODIGO":
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    if codigo_ingresado == CODIGO_CORRECTO:
                        sala_actual = 3
                        estado_juego = "EXPLORACION"
                    codigo_ingresado = ""
                elif evento.key == pygame.K_BACKSPACE:
                    codigo_ingresado = codigo_ingresado[:-1]
                elif evento.key == pygame.K_ESCAPE:
                    estado_juego = "EXPLORACION"
                elif evento.unicode.isdigit() and len(codigo_ingresado) < 4:
                    codigo_ingresado += evento.unicode

        elif estado_juego == "VICTORIA":
            if evento.type == pygame.KEYDOWN and (evento.key == pygame.K_ESCAPE or evento.key == pygame.K_RETURN):
                ejecutando = False

        # --- EVENTOS DE MINIJUEGOS ---
        elif estado_juego == "MISION_1":
            teclasspaceinvaders(mision1, evento)
        elif estado_juego == "MISION_2":
            manejar_eventos_tetris(mision2, evento)
        elif estado_juego == "MISION_3" and mision3:
            manejar_eventos_pelea_final(mision3, evento)

    # --- LÓGICA Y ACTUALIZACIÓN ---
    if estado_juego == "EXPLORACION":
        if not dialogos["activo"]:
            moverjugadora(jugadora, pygame.key.get_pressed(), ANCHO, ALTO)

    elif estado_juego == "MISION_1":
        actualizarspaceinvaders(mision1, pygame.key.get_pressed())
        if mision1.get("listo_para_salir"):
            misiones_completadas[0] = True
            sala_actual = 2
            jugadora["rect"].x = 100
            jugadora["rect"].y = 300
            estado_juego = "EXPLORACION"

    elif estado_juego == "MISION_2":
        actualizar_tetris(mision2)
        if mision2.get("listo_para_salir"):
            misiones_completadas[1] = True
            estado_juego = "EXPLORACION"

    elif estado_juego == "MISION_3" and mision3:
        actualizar_pelea_final(mision3, pygame.key.get_pressed())
        if mision3.get("completado"):
            misiones_completadas[2] = True
            estado_juego = "VICTORIA"

    # --- DIBUJADO EN PANTALLA ---
    pantalla.fill((20, 20, 35))

    if estado_juego == "EXPLORACION":
        if sala_actual == 1:
            pantalla.blit(npc_kernel["imagen"], npc_kernel["rect"])
            pantalla.blit(consola_mision1["imagen"], consola_mision1["rect"])
        elif sala_actual == 2:
            pantalla.blit(npc_archive["imagen"], npc_archive["rect"])
            pantalla.blit(consola_mision2["imagen"], consola_mision2["rect"])
            pantalla.blit(terminal_b["imagen"], terminal_b["rect"])
        elif sala_actual == 3:
            pantalla.blit(consola_jefe["imagen"], consola_jefe["rect"])

        pantalla.blit(jugadora["imagen"], jugadora["rect"])
        dibujardialogo(dialogos, pantalla)

        # HUD (Sala y Corazones)
        txt_hud = fuente_hud.render(f"Sala: {sala_actual} | Corazones: {jugadora['corazones']}", True, (255, 255, 255))
        pantalla.blit(txt_hud, (10, 10))

    elif estado_juego == "INGRESAR_CODIGO":
        rect = pygame.Rect(200, 200, 400, 160)
        pygame.draw.rect(pantalla, (15, 15, 30), rect, border_radius=10)
        pygame.draw.rect(pantalla, (0, 255, 200), rect, 2, border_radius=10)
        
        txt_msg = fuente_hud.render("Ingresa el código (Terminal B):", True, (255, 255, 255))
        txt_code = fuente_hud.render(f"CÓDIGO: [ {codigo_ingresado} ]", True, (255, 255, 0))
        txt_esc = fuente_hud.render("(ESC para salir)", True, (150, 150, 150))
        
        pantalla.blit(txt_msg, (220, 230))
        pantalla.blit(txt_code, (260, 270))
        pantalla.blit(txt_esc, (260, 315))

    elif estado_juego == "VICTORIA":
        txt_vic = fuente_hud.render("¡VICTORIA! Has desinfectado el sistema con éxito.", True, (0, 255, 100))
        txt_salir = fuente_hud.render("Presiona ESC para salir", True, (255, 255, 255))
        pantalla.blit(txt_vic, (ANCHO // 2 - txt_vic.get_width() // 2, ALTO // 2 - 30))
        pantalla.blit(txt_salir, (ANCHO // 2 - txt_salir.get_width() // 2, ALTO // 2 + 20))

    elif estado_juego == "MISION_1":
        dibujosspaceinvaders(mision1, pantalla)
    elif estado_juego == "MISION_2":
        dibujar_tetris(mision2, pantalla)
    elif estado_juego == "MISION_3" and mision3:
        dibujar_pelea_final(mision3, pantalla)

    pygame.display.flip()

pygame.quit()
sys.exit()