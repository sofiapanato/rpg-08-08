import pygame

def crear_mision_pelea_final(ancho=800, alto=600, corazones_jugador=6):
    """
    Estado de la pelea final sin usar Sprite/POO.
    """
    try:
        fondo = pygame.image.load('assets/backgrounds/spaceinvaders.png').convert()
        fondo = pygame.transform.scale(fondo, (ancho, alto))
    except Exception:
        fondo = None

    try:
        img_jugador = pygame.image.load('assets/sprites/cientifica.png').convert_alpha()
        img_jugador = pygame.transform.scale(img_jugador, (40, 50))
    except Exception:
        img_jugador = pygame.Surface((40, 50))
        img_jugador.fill((0, 200, 255))

    try:
        img_jefe = pygame.image.load('assets/sprites/jefe_omega.png').convert_alpha()
        img_jefe = pygame.transform.scale(img_jefe, (80, 80))
    except Exception:
        img_jefe = pygame.Surface((80, 80))
        img_jefe.fill((255, 0, 100))

    return {
        "ancho": ancho,
        "alto": alto,
        "corazones": corazones_jugador,
        "fondo": fondo,
        "img_jugador": img_jugador,
        "rect_jugador": img_jugador.get_rect(center=(ancho // 2, alto - 80)),
        "vel_jugador": 5,
        "img_jefe": img_jefe,
        "rect_jefe": img_jefe.get_rect(center=(ancho // 2, 100)),
        "vel_jefe_x": 4,
        "vida_jefe": 30,
        "vida_jefe_max": 30,
        "balas_jugador": [],
        "balas_jefe": [],
        "completado": False,
        "derrotado": False,
        "timer_disparo_jefe": 0,
        "fuente": pygame.font.Font(None, 32)
    }


def actualizar_pelea_final(estado, teclas):
    if estado["completado"] or estado["derrotado"]:
        return

    # --- MOVIMIENTO JUGADOR ---
    if (teclas[pygame.K_a] or teclas[pygame.K_LEFT]) and estado["rect_jugador"].left > 0:
        estado["rect_jugador"].x -= estado["vel_jugador"]
    if (teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) and estado["rect_jugador"].right < estado["ancho"]:
        estado["rect_jugador"].x += estado["vel_jugador"]
    if (teclas[pygame.K_w] or teclas[pygame.K_UP]) and estado["rect_jugador"].top > 300:
        estado["rect_jugador"].y -= estado["vel_jugador"]
    if (teclas[pygame.K_s] or teclas[pygame.K_DOWN]) and estado["rect_jugador"].bottom < estado["alto"]:
        estado["rect_jugador"].y += estado["vel_jugador"]

    # --- MOVIMIENTO JEFE ---
    estado["rect_jefe"].x += estado["vel_jefe_x"]
    if estado["rect_jefe"].right >= estado["ancho"] - 20 or estado["rect_jefe"].left <= 20:
        estado["vel_jefe_x"] *= -1

    # --- ATAQUE CONTINUO DEL JEFE ---
    estado["timer_disparo_jefe"] += 1
    if estado["timer_disparo_jefe"] >= 40:
        estado["timer_disparo_jefe"] = 0
        bala_b = {
            "rect": pygame.Rect(estado["rect_jefe"].centerx - 3, estado["rect_jefe"].bottom, 6, 14),
            "vel_y": 6
        }
        estado["balas_jefe"].append(bala_b)

    # --- MOVER DISPAROS ---
    balas_j_vivas = []
    for b in estado["balas_jugador"]:
        b["rect"].y -= 9
        if b["rect"].bottom > 0:
            balas_j_vivas.append(b)
    estado["balas_jugador"] = balas_j_vivas

    balas_b_vivas = []
    for b in estado["balas_jefe"]:
        b["rect"].y += b["vel_y"]
        if b["rect"].top < estado["alto"]:
            balas_b_vivas.append(b)
    estado["balas_jefe"] = balas_b_vivas

    # --- COLISIONES: JUGADOR IMPACTA AL JEFE ---
    for b in estado["balas_jugador"][:]:
        if estado["rect_jefe"].colliderect(b["rect"]):
            estado["vida_jefe"] -= 1
            estado["balas_jugador"].remove(b)
            if estado["vida_jefe"] <= 0:
                estado["completado"] = True

    # --- COLISIONES: JEFE IMPACTA A LA JUGADORA ---
    for b in estado["balas_jefe"][:]:
        if estado["rect_jugador"].colliderect(b["rect"]):
            estado["corazones"] -= 1
            estado["balas_jefe"].remove(b)
            if estado["corazones"] <= 0:
                estado["derrotado"] = True


def manejar_eventos_pelea_final(estado, evento):
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_SPACE and not estado["completado"] and not estado["derrotado"]:
            bala = {
                "rect": pygame.Rect(estado["rect_jugador"].centerx - 3, estado["rect_jugador"].top, 6, 14)
            }
            estado["balas_jugador"].append(bala)

        elif evento.key == pygame.K_r and estado["derrotado"]:
            nuevo_estado = crear_mision_pelea_final(estado["ancho"], estado["alto"], 6)
            estado.update(nuevo_estado)


def dibujar_pelea_final(estado, superficie):
    if estado["fondo"]:
        superficie.blit(estado["fondo"], (0, 0))
    else:
        superficie.fill((15, 10, 30))

    superficie.blit(estado["img_jugador"], estado["rect_jugador"])
    superficie.blit(estado["img_jefe"], estado["rect_jefe"])

    for b in estado["balas_jugador"]:
        pygame.draw.rect(superficie, (0, 255, 255), b["rect"])

    for b in estado["balas_jefe"]:
        pygame.draw.rect(superficie, (255, 50, 50), b["rect"])

    # UI: Vidas
    txt_vida = estado["fuente"].render(f"❤️ Vidas: {estado['corazones']}", True, (255, 100, 100))
    superficie.blit(txt_vida, (20, 20))

    # UI: Barra de Vida del Jefe
    pygame.draw.rect(superficie, (100, 0, 0), (250, 20, 300, 20))
    ancho_barra = int((estado["vida_jefe"] / estado["vida_jefe_max"]) * 300)
    if ancho_barra > 0:
        pygame.draw.rect(superficie, (255, 0, 80), (250, 20, ancho_barra, 20))

    txt_boss = estado["fuente"].render("ROOTKIT OMEGA", True, (255, 255, 255))
    superficie.blit(txt_boss, (320, 45))

    if estado["completado"]:
        txt_win = estado["fuente"].render("¡AMENAZA ELIMINADA! SISTEMA RESTAURADO", True, (0, 255, 150))
        superficie.blit(txt_win, txt_win.get_rect(center=(estado["ancho"] // 2, estado["alto"] // 2)))
    elif estado["derrotado"]:
        txt_fail = estado["fuente"].render("SISTEMA CORRUPTO. Presiona R para reintentar", True, (255, 50, 50))
        superficie.blit(txt_fail, txt_fail.get_rect(center=(estado["ancho"] // 2, estado["alto"] // 2)))