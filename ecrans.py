import pygame 
from ui import (Bouton, Curseur, texte_pixel, fond_degrade_pixel,
                BLEU_CLAIR, BLANC, NUIT, VIOLET_FONCE)


def ecran_parametres(ecran, depuis_partie=False):
    """Écran des paramètres (volume).
    Retourne "RETOUR", "ACCUEIL" (seulement si on vient d'une partie) ou "QUITTER"."""
    largeur, hauteur = ecran.get_size()
    fond = fond_degrade_pixel((largeur, hauteur))
    horloge = pygame.time.Clock()

    curseur = Curseur(largeur // 2 - 300, 400, 600, pygame.mixer.music.get_volume())
    bx = largeur // 2 - 180
    btn_retour = Bouton("Retour", bx, 560, 360, 80)
    btn_accueil = Bouton("Accueil", bx, 670, 360, 80)

    while True:
        pos_souris = pygame.mouse.get_pos()

        for evenement in pygame.event.get():
            if evenement.type == pygame.QUIT:
                return "QUITTER"
            if evenement.type == pygame.KEYDOWN:
                if evenement.key == pygame.K_ESCAPE:
                    return "RETOUR"
                if evenement.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                if evenement.key == pygame.K_LEFT:
                    curseur.valeur = max(0.0, curseur.valeur - 0.05)
                if evenement.key == pygame.K_RIGHT:
                    curseur.valeur = min(1.0, curseur.valeur + 0.05)

            curseur.gerer(evenement)

            if btn_retour.est_clique(evenement):
                return "RETOUR"
            if depuis_partie and btn_accueil.est_clique(evenement):
                return "ACCUEIL"

        pygame.mixer.music.set_volume(curseur.valeur)   

        ecran.blit(fond, (0, 0))
        texte_pixel(ecran, "Paramètres", 72, BLEU_CLAIR, (largeur // 2, 150), NUIT, 6)
        texte_pixel(ecran, "Volume", 32, BLANC, (largeur // 2, 330), NUIT, 4)
        curseur.dessiner(ecran)
        texte_pixel(ecran, f"{round(curseur.valeur * 100)} %", 28, BLANC, (largeur // 2, 485), NUIT, 4)
        btn_retour.dessiner(ecran, pos_souris)
        if depuis_partie:
            btn_accueil.dessiner(ecran, pos_souris)

        pygame.display.flip()
        horloge.tick(60)


def menu_pause(ecran):
    """Menu pause (ouvert avec Échap pendant une partie).
    Retourne "REPRENDRE", "ACCUEIL" ou "QUITTER"."""
    largeur, hauteur = ecran.get_size()
    fond = fond_degrade_pixel((largeur, hauteur))
    horloge = pygame.time.Clock()

    bx = largeur // 2 - 180
    btn_reprendre = Bouton("Reprendre", bx, 330, 360, 80)
    btn_param = Bouton("Paramètres", bx, 440, 360, 80)
    btn_accueil = Bouton("Accueil", bx, 550, 360, 80)

    while True:
        pos_souris = pygame.mouse.get_pos()

        for evenement in pygame.event.get():
            if evenement.type == pygame.QUIT:
                return "QUITTER"
            if evenement.type == pygame.KEYDOWN:
                if evenement.key == pygame.K_ESCAPE:
                    return "REPRENDRE"
                if evenement.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()

            if btn_reprendre.est_clique(evenement):
                return "REPRENDRE"
            if btn_param.est_clique(evenement):
                suite = ecran_parametres(ecran, depuis_partie=True)
                if suite != "RETOUR":
                    return suite         
            if btn_accueil.est_clique(evenement):
                return "ACCUEIL"

        ecran.blit(fond, (0, 0))
        texte_pixel(ecran, "Pause", 96, BLEU_CLAIR, (largeur // 2, 170), NUIT, 8)
        for bouton in (btn_reprendre, btn_param, btn_accueil):
            bouton.dessiner(ecran, pos_souris)

        pygame.display.flip()
        horloge.tick(60)
