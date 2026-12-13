import glob
import os
import pygame

DIRECTIONS = {
    (0, -1): "north",
    (1, -1): "north-east",
    (1, 0): "east",
    (1, 1): "south-east",
    (0, 1): "south",
    (-1, 1): "south-west",
    (-1, 0): "west",
    (-1, -1): "north-west",
}


def charger_image(chemin, taille):
    image = pygame.image.load(chemin).convert_alpha()
    return pygame.transform.scale(image, taille)   


def charger_frames(dossier, taille):
    chemins = sorted(glob.glob(os.path.join(dossier, "*.png")))
    return [charger_image(c, taille) for c in chemins]


class Joueur:
    def __init__(self, x, y, dossier, controles, vitesse=5, taille=(48, 48)):
        largeur_pieds = taille[0] // 3
        hauteur_pieds = taille[1] // 6
        self.rect = pygame.Rect(x, y, largeur_pieds, hauteur_pieds)
        self.marge_bas = taille[1] // 8  
        self.controles = controles
        self.vitesse = vitesse
        self.main = None

        base = os.path.join(dossier, "Idle")
        noms = DIRECTIONS.values()
        self.immobile = {n: charger_image(f"{base}/rotations/{n}.png", taille) for n in noms}
        self.course = {n: charger_frames(f"{base}/animations/Running/{n}", taille) for n in noms}

        self.direction = "south"
        self.index_frame = 0.0
        self.vitesse_anim = 0.2
        self.en_mouvement = False

    def deplacer(self, touches, obstacles):
        dx = dy = 0
        if touches[self.controles["gauche"]]:
            dx -= self.vitesse
        if touches[self.controles["droite"]]:
            dx += self.vitesse
        if touches[self.controles["haut"]]:
            dy -= self.vitesse
        if touches[self.controles["bas"]]:
            dy += self.vitesse

        sx = (dx > 0) - (dx < 0)
        sy = (dy > 0) - (dy < 0)
        if (sx, sy) != (0, 0):
            self.direction = DIRECTIONS[(sx, sy)]
            self.en_mouvement = True
            nb_frames = len(self.course[self.direction])
            self.index_frame = (self.index_frame + self.vitesse_anim) % nb_frames
        else:
            self.en_mouvement = False
            self.index_frame = 0.0

        self.rect.x += dx
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle):
                if dx > 0:
                    self.rect.right = obstacle.left
                if dx < 0:
                    self.rect.left = obstacle.right

        self.rect.y += dy
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle):
                if dy > 0:
                    self.rect.bottom = obstacle.top
                if dy < 0:
                    self.rect.top = obstacle.bottom

    def dessiner(self, ecran, images):
        if self.en_mouvement:
            image = self.course[self.direction][int(self.index_frame)]
        else:
            image = self.immobile[self.direction]

        pos = image.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + self.marge_bas))
        ecran.blit(image, pos)

        if self.main is not None:
            img = images[self.main]
            ecran.blit(img, (self.rect.centerx - img.get_width() // 2,
                             pos.top - img.get_height() + 12))