import pygame

def crearjugadora(x, y):
    try:
        imagen = pygame.image.load('assets/sprites/cientifica.png').convert_alpha()
        imagen = pygame.transform.scale(imagen, (40, 50))
    except Exception:
        imagen = pygame.Surface((40, 50))
        imagen.fill((0, 200, 255)) # Respaldo en color azul

    rectangulo = imagen.get_rect(center=(x, y))
    
    return {
        "imagen": imagen,
        "rect": rectangulo,
        "velocidad": 4,
        "corazones": 6
    }

def moverjugadora(jugadora, teclas, ancho_pantalla, alto_pantalla):
   
    dx = 0
    dy = 0

    if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
        dx -= 1
    if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
        dx += 1
    if teclas[pygame.K_w] or teclas[pygame.K_UP]:
        dy -= 1
    if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
        dy += 1

    jugadora["rect"].x += dx * jugadora["velocidad"]
    jugadora["rect"].y += dy * jugadora["velocidad"]

    #bordes
    if jugadora["rect"].left < 0:
        jugadora["rect"].left = 0
    if jugadora["rect"].right > ancho_pantalla:
        jugadora["rect"].right = ancho_pantalla
    if jugadora["rect"].top < 0:
        jugadora["rect"].top = 0
    if jugadora["rect"].bottom > alto_pantalla:
        jugadora["rect"].bottom = alto_pantalla

def crearobjetomapa(x, y, ruta_sprite, ancho=50, alto=50):
    try:
        imagen = pygame.image.load(ruta_sprite).convert_alpha()
        imagen = pygame.transform.scale(imagen, (ancho, alto))
    except Exception:
        imagen = pygame.Surface((ancho, alto))
        imagen.fill((200, 200, 0)) # Respaldo en color amarillo

    rectangulo = imagen.get_rect(topleft=(x, y))

    return {
        "imagen": imagen,
        "rect": rectangulo
    }