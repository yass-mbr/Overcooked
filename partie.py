import pygame 
from joueur import Joueur
from ecrans import menu_pause


def charger_image(chemin, taille):
    image = pygame.image.load(chemin).convert_alpha()
    return pygame.transform.smoothscale(image, taille)


def joueur_le_plus_proche(joueurs, point):
    return min(joueurs, key=lambda j: (j.rect.centerx - point[0]) ** 2
                                      + (j.rect.centery - point[1]) ** 2)


def lancer_partie(ecran_total, mode):
    """Lance une partie. mode = "SOLO" (renard) ou "MULTI" (renard + panda).
    Retourne "ACCUEIL" ou "QUITTER"."""
    LARGEUR, HAUTEUR = 1200, 900
    screen = pygame.Surface((LARGEUR, HAUTEUR))
    DECALAGE_X = (ecran_total.get_width() - LARGEUR) // 2

    fond = pygame.image.load("assets/images/fond_cuisine.jpg")
    fond = pygame.transform.smoothscale(fond, (LARGEUR, HAUTEUR))

    petit = pygame.transform.smoothscale(fond, (40, 30))
    arriere_plan = pygame.transform.smoothscale(petit, ecran_total.get_size())

    CONTROLES_RENARD = {"gauche": pygame.K_LEFT, "droite": pygame.K_RIGHT,
                        "haut": pygame.K_UP, "bas": pygame.K_DOWN}
    CONTROLES_PANDA = {"gauche": pygame.K_q, "droite": pygame.K_d,
                       "haut": pygame.K_z, "bas": pygame.K_s}

    joueurs = [Joueur(600, 350, "assets/personnages/renard", CONTROLES_RENARD, taille=(96, 96))]
    if mode == "MULTI":
        try:
            joueurs.append(Joueur(700, 350, "assets/personnages/panda", CONTROLES_PANDA, taille=(96, 96)))
        except (FileNotFoundError, OSError, pygame.error) as erreur:
            print("Panda introuvable (assets/personnages/panda) :", erreur)

    murs_et_meubles = [
        pygame.Rect(0, 0, 1200, 180),
        pygame.Rect(0, 720, 1200, 180),
        pygame.Rect(950, 0, 220, 415),
        pygame.Rect(975, 505, 220, 150),
        pygame.Rect(0, 180, 145, 230),
        pygame.Rect(355, 180, 440, 145),
        pygame.Rect(675, 525, 225, 70),
        pygame.Rect(205, 660, 345, 65),
        pygame.Rect(780, 655, 390, 65),
        pygame.Rect(740, 410, 150, 100),
        pygame.Rect(475, 445, 140, 90),
        pygame.Rect(145, 180, 210, 230),
        pygame.Rect(0, 530, 315, 125),
        pygame.Rect(0, 0, 2, 900),
        pygame.Rect(1198, 0, 2, 900),
    ]

    ingredients = {
        "tomato":   {"pos": (640, 290)},
        "sauce":    {"pos": (590, 290)},
        "cabbage":  {"pos": (360, 290)},
        "steak":    {"pos": (470, 290)},
        "cheese":   {"pos": (405, 290)},
        "buns":     {"pos": (275, 525)},
        "baguette": {"pos": (255, 600)},
    }

    images = {
        "tomato":   charger_image("assets/images/tomato.png", (36, 36)),
        "sauce":    charger_image("assets/images/Sauce.png", (36, 36)),
        "cabbage":  charger_image("assets/images/Cabbage.png", (36, 36)),
        "steak":    charger_image("assets/images/Steak.png", (38, 38)),
        "cheese":   charger_image("assets/images/Cheese.png", (34, 34)),
        "buns":     charger_image("assets/images/Buns.png", (40, 40)),
        "baguette": charger_image("assets/images/Baguette.png", (50, 30)),
    }

    clock = pygame.time.Clock()
    mode_debug = True
    coin_debug = None

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUITTER"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    suite = menu_pause(ecran_total)
                    if suite != "REPRENDRE":
                        return suite            
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()

            if mode_debug and event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                if coin_debug is None:
                    coin_debug = (event.pos[0] - DECALAGE_X, event.pos[1])
                else:
                    x1, y1 = coin_debug
                    x2, y2 = event.pos[0] - DECALAGE_X, event.pos[1]
                    x, y = min(x1, x2), min(y1, y2)
                    largeur, hauteur = abs(x2 - x1), abs(y2 - y1)
                    print(f"pygame.Rect({x}, {y}, {largeur}, {hauteur}),")
                    coin_debug = None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                souris_x, souris_y = event.pos[0] - DECALAGE_X, event.pos[1]
                print(f"Clic souris : x={souris_x}, y={souris_y}")

                a_ramasse = False
                for nom, donnee in ingredients.items():
                    if donnee["pos"] is None:
                        continue
                    rect_item = images[nom].get_rect(topleft=donnee["pos"])
                    if rect_item.collidepoint(souris_x, souris_y):
                        libres = [j for j in joueurs
                                  if j.main is None
                                  and j.rect.inflate(120, 120).colliderect(rect_item)]
                        if libres:
                            joueur_qui_prend = joueur_le_plus_proche(libres, (souris_x, souris_y))
                            joueur_qui_prend.main = nom
                            donnee["pos"] = None
                            a_ramasse = True
                            break

                if not a_ramasse:
                    porteurs = [j for j in joueurs if j.main is not None]
                    if porteurs:
                        joueur_qui_pose = joueur_le_plus_proche(porteurs, (souris_x, souris_y))
                        img_actuelle = images[joueur_qui_pose.main]
                        ingredients[joueur_qui_pose.main]["pos"] = (
                            souris_x - img_actuelle.get_width() // 2,
                            souris_y - img_actuelle.get_height() // 2,
                        )
                        joueur_qui_pose.main = None

        touches = pygame.key.get_pressed()
        for joueur in joueurs:
            joueur.deplacer(touches, murs_et_meubles)

        screen.blit(fond, (0, 0))

        for nom, donnee in ingredients.items():
            if donnee["pos"] is not None:
                screen.blit(images[nom], donnee["pos"])

        for joueur in sorted(joueurs, key=lambda j: j.rect.bottom):
            joueur.dessiner(screen, images)

        if mode_debug:
            for obstacle in murs_et_meubles:
                pygame.draw.rect(screen, (255, 0, 0), obstacle, 2)
            for joueur in joueurs:
                pygame.draw.rect(screen, (0, 255, 0), joueur.rect, 2)

        ecran_total.blit(arriere_plan, (0, 0))
        ecran_total.blit(screen, (DECALAGE_X, 0))
        pygame.display.flip()
