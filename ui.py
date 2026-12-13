import pygame 

VIOLET_FONCE = (108, 74, 182)    # #6C4AB6
VIOLET = (141, 114, 225)         # #8D72E1
BLEU_VIOLET = (141, 158, 255)    # #8D9EFF
BLEU_CLAIR = (185, 229, 255)     # #B9E5FF
NUIT = (45, 27, 90)              # violet très sombre (contours, ombres)
BLANC = (255, 255, 255)

CHEMIN_POLICE = "assets/polices/PressStart2P-Regular.ttf"
_polices = {}


def police(taille):
    """Retourne la police pixel (gardée en mémoire pour ne pas la recharger)."""
    if taille not in _polices:
        try:
            _polices[taille] = pygame.font.Font(CHEMIN_POLICE, taille)
        except (FileNotFoundError, OSError):
            _polices[taille] = pygame.font.SysFont("arial", taille, bold=True)
    return _polices[taille]


def texte_pixel(surface, texte, taille, couleur, centre, ombre=NUIT, decalage=4):
    """Écrit un texte centré, avec une ombre décalée (effet arcade)."""
    fonte = police(taille)
    image = fonte.render(texte, False, couleur)  
    rect = image.get_rect(center=centre)
    if ombre:
        surface.blit(fonte.render(texte, False, ombre), rect.move(decalage, decalage))
    surface.blit(image, rect)
    return rect


def rect_pixel(surface, rect, couleur, p):
    """Rectangle aux coins « coupés » (look pixel art)."""
    x, y, w, h = rect
    pygame.draw.rect(surface, couleur, (x + p, y, w - 2 * p, h))
    pygame.draw.rect(surface, couleur, (x, y + p, w, h - 2 * p))


class Bouton:
    P = 6   

    def __init__(self, texte, x, y, largeur, hauteur, taille_texte=24):
        self.texte = texte
        self.rect = pygame.Rect(x, y, largeur, hauteur)
        self.taille_texte = taille_texte

    def dessiner(self, surface, pos_souris):
        p = self.P
        survol = self.rect.collidepoint(pos_souris)
        appui = survol and pygame.mouse.get_pressed()[0]

        fond = BLEU_VIOLET if survol else VIOLET
        reflet = BLEU_CLAIR if survol else BLEU_VIOLET
        r = self.rect.move(0, p if appui else 0)   

        if not appui:
            rect_pixel(surface, self.rect.move(0, p), NUIT, p)   
        rect_pixel(surface, r, NUIT, p)                          
        corps = r.inflate(-2 * p, -2 * p)
        rect_pixel(surface, corps, fond, p)                      
        pygame.draw.rect(surface, reflet, (corps.x + p, corps.y, corps.w - 2 * p, p))
        pygame.draw.rect(surface, VIOLET_FONCE, (corps.x + p, corps.bottom - p, corps.w - 2 * p, p))
        texte_pixel(surface, self.texte, self.taille_texte, BLANC, corps.center, NUIT, 3)

    def est_clique(self, evenement):
        return (evenement.type == pygame.MOUSEBUTTONDOWN
                and evenement.button == 1
                and self.rect.collidepoint(evenement.pos))


_BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
_PALETTE_DEGRADE = [VIOLET_FONCE, VIOLET, BLEU_VIOLET, BLEU_CLAIR]
_degrades = {}


def fond_degrade_pixel(taille, bloc=10):
    """Dégradé vertical fait de gros pixels, avec un effet « tramé » entre les couleurs."""
    if taille not in _degrades:
        largeur, hauteur = taille
        lp, hp = largeur // bloc, hauteur // bloc
        petit = pygame.Surface((lp, hp))
        segments = len(_PALETTE_DEGRADE) - 1
        for y in range(hp):
            t = y / (hp - 1) * segments
            i = min(int(t), segments - 1)
            frac = t - i
            for x in range(lp):
                seuil = (_BAYER[y % 4][x % 4] + 0.5) / 16
                indice = i + 1 if frac > seuil else i
                petit.set_at((x, y), _PALETTE_DEGRADE[indice])
        _degrades[taille] = pygame.transform.scale(petit, (lp * bloc, hp * bloc))
    return _degrades[taille]


class Curseur:
    """Barre de réglage (0.0 à 1.0) qu'on fait glisser à la souris."""

    def __init__(self, x, y, largeur, valeur=0.5):
        self.rect = pygame.Rect(x, y, largeur, 24)
        self.valeur = valeur
        self.glisse = False

    def gerer(self, evenement):
        zone = self.rect.inflate(40, 60)   
        if evenement.type == pygame.MOUSEBUTTONDOWN and evenement.button == 1:
            if zone.collidepoint(evenement.pos):
                self.glisse = True
                self._suivre(evenement.pos[0])
        elif evenement.type == pygame.MOUSEBUTTONUP and evenement.button == 1:
            self.glisse = False
        elif evenement.type == pygame.MOUSEMOTION and self.glisse:
            self._suivre(evenement.pos[0])

    def _suivre(self, x):
        self.valeur = max(0.0, min(1.0, (x - self.rect.x) / self.rect.w))

    def dessiner(self, surface):
        p = 6
        rect_pixel(surface, self.rect.inflate(2 * p, 2 * p), NUIT, p)
        rect_pixel(surface, self.rect, VIOLET_FONCE, p)
        largeur_plein = int(self.rect.w * self.valeur)
        if largeur_plein >= 2 * p:
            rect_pixel(surface, pygame.Rect(self.rect.x, self.rect.y, largeur_plein, self.rect.h),
                       BLEU_VIOLET, p)
        poignee = pygame.Rect(0, 0, 36, 56)
        poignee.center = (self.rect.x + largeur_plein, self.rect.centery)
        rect_pixel(surface, poignee, NUIT, p)
        rect_pixel(surface, poignee.inflate(-2 * p, -2 * p), BLEU_CLAIR, p // 2)
