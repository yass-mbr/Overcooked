import pygame
import cv2
from partie import lancer_partie
from ecrans import ecran_parametres
from ui import Bouton, texte_pixel, BLEU_CLAIR, VIOLET_FONCE

pygame.init()

LARGEUR, HAUTEUR = 1600, 900
TITRE = "Let's Cook !"

ecran = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption(TITRE)
horloge = pygame.time.Clock()

CHEMIN_MUSIQUE = "assets/sons/musique.mp3"
musique_ok = False
try:
    pygame.mixer.music.load(CHEMIN_MUSIQUE)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)          
    musique_ok = True
except (FileNotFoundError, pygame.error):
    print("Musique introuvable :", CHEMIN_MUSIQUE)


def relancer_musique():
    """Redémarre la musique depuis le début."""
    if musique_ok:
        pygame.mixer.music.play(-1)


class FondVideo:
    def __init__(self, chemin, taille):
        self.taille = taille
        self.capture = cv2.VideoCapture(chemin)
        self.ok = self.capture.isOpened()
        self.fps = self.capture.get(cv2.CAP_PROP_FPS) or 30
        self.delai = 1000 / self.fps
        self.dernier = 0
        self.image = None

    def image_suivante(self):
        if not self.ok:
            return None
        maintenant = pygame.time.get_ticks()
        if self.image is None or maintenant - self.dernier >= self.delai:
            reussi, frame = self.capture.read()
            if not reussi:
                self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                reussi, frame = self.capture.read()
                if not reussi:
                    return self.image
            if (frame.shape[1], frame.shape[0]) != self.taille:
                frame = cv2.resize(frame, self.taille)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.image = pygame.image.frombuffer(frame, self.taille, "RGB")
            self.dernier = maintenant
        return self.image

    def fermer(self):
        self.capture.release()


fond_video = FondVideo("assets/images/background.mp4", (LARGEUR, HAUTEUR))

bx = LARGEUR // 2 - 180

# Accueil
btn_jouer = Bouton("Jouer", bx, 420, 360, 80)
btn_param = Bouton("Paramètres", bx, 530, 360, 80)
btn_quitter = Bouton("Quitter", bx, 640, 360, 80)

btn_solo = Bouton("Solo", bx, 380, 360, 80)
btn_multi = Bouton("Multijoueur", bx, 490, 360, 80)
btn_retour = Bouton("Retour", bx, 600, 360, 80)

etat = "ACCUEIL"

en_cours = True
while en_cours:
    pos_souris = pygame.mouse.get_pos()

    for evenement in pygame.event.get():
        if evenement.type == pygame.QUIT:
            en_cours = False

        if evenement.type == pygame.KEYDOWN:
            if evenement.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif evenement.key == pygame.K_ESCAPE and etat == "CHOIX_MODE":
                etat = "ACCUEIL"

        if etat == "ACCUEIL":
            if btn_jouer.est_clique(evenement):
                etat = "CHOIX_MODE"
            elif btn_param.est_clique(evenement):
                if ecran_parametres(ecran) == "QUITTER":
                    en_cours = False
            elif btn_quitter.est_clique(evenement):
                en_cours = False

        elif etat == "CHOIX_MODE":
            mode_choisi = None
            if btn_solo.est_clique(evenement):
                mode_choisi = "SOLO"
            elif btn_multi.est_clique(evenement):
                mode_choisi = "MULTI"
            elif btn_retour.est_clique(evenement):
                etat = "ACCUEIL"

            if mode_choisi:
                relancer_musique()
                if lancer_partie(ecran, mode_choisi) == "QUITTER":
                    en_cours = False
                etat = "ACCUEIL"

    if etat in ("ACCUEIL", "CHOIX_MODE"):
        image_fond = fond_video.image_suivante()
        if image_fond:
            ecran.blit(image_fond, (0, 0))
        else:
            ecran.fill((40, 40, 60))
        texte_pixel(ecran, TITRE, 72, BLEU_CLAIR, (LARGEUR // 2, 220), VIOLET_FONCE, 6)

        boutons = (btn_jouer, btn_param, btn_quitter) if etat == "ACCUEIL" else (btn_solo, btn_multi, btn_retour)
        for bouton in boutons:
            bouton.dessiner(ecran, pos_souris)

    pygame.display.flip()
    horloge.tick(60)

fond_video.fermer()
pygame.quit()
