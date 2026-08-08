import pygame

def crearsistemadialogos(ancho_pantalla, alto_pantalla):
    return {
        "ancho": ancho_pantalla,
        "alto": alto_pantalla,
        "fuente": pygame.font.Font(None, 28),
        "activo": False,
        "lineas": [],
        "indice_linea": 0,
        "nombre_hablante": ""
    }

def iniciardialogo(dialogos, nombre, lista_lineas):
    dialogos["nombre_hablante"] = nombre
    dialogos["lineas"] = lista_lineas
    dialogos["indice_linea"] = 0
    dialogos["activo"] = True

def siguientelinea(dialogos):
    if dialogos["activo"]:
        dialogos["indice_linea"] += 1
        if dialogos["indice_linea"] >= len(dialogos["lineas"]):
            dialogos["activo"] = False

def dibujardialogo(dialogos, superficie):
    if not dialogos["activo"]:
        return

    #cuadro de dialogo
    ancho = dialogos["ancho"]
    alto = dialogos["alto"]
    caja_rect = pygame.Rect(40, alto - 140, ancho - 80, 110)
    
    pygame.draw.rect(superficie, (15, 15, 30), caja_rect, border_radius=8)
    pygame.draw.rect(superficie, (0, 255, 200), caja_rect, 2, border_radius=8)

    #hablante
    texto_nombre = dialogos["fuente"].render(f"[{dialogos['nombre_hablante']}]", True, (0, 255, 200))
    superficie.blit(texto_nombre, (60, alto - 130))

    #linea actual
    linea_actual = dialogos["lineas"][dialogos["indice_linea"]]
    texto_contenido = dialogos["fuente"].render(linea_actual, True, (255, 255, 255))
    superficie.blit(texto_contenido, (60, alto - 95))

    # espacio para continuar
    texto_continuar = dialogos["fuente"].render("presione [ESPACIO] ", True, (150, 150, 150))
    superficie.blit(texto_continuar, (ancho - 240, alto - 55))