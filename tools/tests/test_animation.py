"""T11 : le gendarme se tourne, marche (images alternees), va vite avec B, et les collisions restent justes.

Les numeros de tuiles attendus viennent de l'outil de dessin (tools/dessins.py), pas du jeu :
le test compare donc ce que le jeu met dans la table fantome wOAM a ce que dit la planche.
"""
import os
import re
import sys

from outils import RACINE, Jeu, Verificateur

sys.path.insert(0, os.path.join(RACINE, "tools"))
import dessins  # noqa: E402

DIRS = ("bas", "haut", "gauche", "droite")
TOUCHE = {"bas": "down", "haut": "up", "gauche": "left", "droite": "right"}


def numeros_de_direction():
    """DIR_BAS, DIR_HAUT... lus dans src/materiel.inc (la source de verite du jeu)."""
    texte = open(os.path.join(RACINE, "src", "materiel.inc"), encoding="utf-8").read()
    res = {}
    for nom in DIRS:
        m = re.search(rf"DEF DIR_{nom.upper()}\s+EQU\s+(\d+)", texte)
        assert m, f"DIR_{nom.upper()} absent de materiel.inc"
        res[nom] = int(m.group(1))
    return res


def poses_attendues():
    _, _, persos = dessins.charger_tout(os.path.join(RACINE, "donnees"))
    gend = [p for p in persos.liste if p.nom == "gendarme"][0]
    return gend.poses, gend.nb_images


class Banc:
    """Un jeu lance + de quoi lire le regard, l'image et la table fantome."""

    def __init__(self):
        self.jeu = Jeu()
        self.jeu.attendre(180)
        self.num = numeros_de_direction()

    def regard(self):
        n = self.jeu.lire("hDirection")
        return {v: k for k, v in self.num.items()}.get(n, f"?{n}")

    def image(self):
        return self.jeu.lire("hImage")

    def oam(self):
        """Les 4 morceaux du gendarme : [(y, x, tuile, attribut)]."""
        base = self.jeu.adresse("wOAM")
        mem = self.jeu.pb.memory
        return [tuple(mem[base + 4 * k + j] for j in range(4)) for k in range(4)]

    def tuiles(self):
        return [(t, a) for _, _, t, a in self.oam()]

    def tuiles_affichees(self):
        """Les 4 premiers objets de la VRAIE table ($FE00), celle que la console montre.
        On l'utilise pendant la marche : a la fin d'une image, la capture tombe pendant que
        le jeu ecrit wOAM, qui peut alors etre a moitie a jour ; $FE00, elle, est toujours entiere."""
        mem = self.jeu.pb.memory
        return [(mem[0xFE00 + 4 * k + 2], mem[0xFE00 + 4 * k + 3]) for k in range(4)]

    def tenir(self, touche, images, avec_b=False):
        pb = self.jeu.pb
        pb.button_press(touche)
        if avec_b:
            pb.button_press("b")
        pb.tick(images)
        pb.button_release(touche)
        if avec_b:
            pb.button_release("b")
        pb.tick(2)

    def pos(self):
        return self.jeu.position()

    def fin(self):
        self.jeu.fin()


def test_table_des_poses_dans_la_cartouche(v):
    """Les octets de GEND_POSES dans la ROM sont ceux que l'outil a calcules."""
    poses, nb = poses_attendues()
    b = Banc()
    base = b.jeu.adresse("GEND_POSES")
    lu = [b.jeu.pb.memory[base + k] for k in range(len(DIRS) * nb * 8)]
    attendu = []
    for d in DIRS:
        for i in range(nb):
            for t, a in poses[(d, i)]:
                attendu += [t, a]
    v.verifier("GEND_POSES : %d octets conformes a l'outil" % len(attendu), lu, attendu)
    v.verifier("3 images par direction", nb, 3)
    b.fin()


def test_regard_apres_chaque_touche(v):
    poses, _ = poses_attendues()
    b = Banc()
    v.verifier("au depart : regarde vers le bas", b.regard(), "bas")
    v.verifier("au depart : pose de face immobile", b.tuiles(), poses[("bas", 0)])
    # on tourne dans les 4 directions ; chaque fois on s'arrete et on regarde la pose
    for d in ("droite", "haut", "gauche", "bas"):
        avant = b.pos()
        b.tenir(TOUCHE[d], 3)
        v.verifier(f"apres {TOUCHE[d]} : regarde vers {d}", b.regard(), d)
        v.verifier(f"apres {TOUCHE[d]} : image 0 (immobile)", b.image(), 0)
        v.verifier(f"apres {TOUCHE[d]} : pose {d} immobile dans wOAM", b.tuiles(), poses[(d, 0)])
        v.verifier(f"apres {TOUCHE[d]} : il a avance de 3 pixels",
                   (abs(b.pos()[0] - avant[0]) + abs(b.pos()[1] - avant[1])), 3)
    # le profil gauche est le profil droit retourne : attributs avec le bit 5, tuiles echangees
    droite, gauche = poses[("droite", 0)], poses[("gauche", 0)]
    v.verifier("profil gauche = profil droit retourne (gauche/droite echanges, bit 5)",
               gauche, [(droite[1][0], droite[1][1] | 0x20), (droite[0][0], droite[0][1] | 0x20),
                        (droite[3][0], droite[3][1] | 0x20), (droite[2][0], droite[2][1] | 0x20)])
    # la derniere touche gagne ; relacher la derniere rend le regard a celle qui reste tenue
    pb = b.jeu.pb
    pb.button_press("right")
    pb.tick(3)
    pb.button_press("up")
    pb.tick(3)
    v.verifier("droite puis haut tenus : regarde vers le haut", b.regard(), "haut")
    pb.button_release("up")
    pb.tick(3)
    v.verifier("haut relache, droite encore tenue : regarde vers la droite", b.regard(), "droite")
    pb.button_release("right")
    pb.tick(3)
    v.verifier("tout relache : garde le regard", b.regard(), "droite")
    b.fin()


def test_position_des_morceaux(v):
    b = Banc()
    b.tenir("right", 5)
    x, y = b.pos()
    v.verifier("les 4 morceaux sont bien places autour de la position",
               [(o[0], o[1]) for o in b.oam()],
               [(y + 16, x + 8), (y + 16, x + 16), (y + 24, x + 8), (y + 24, x + 16)])
    b.fin()


def test_vitesse_1_puis_2_avec_b(v):
    b = Banc()
    x0, y0 = b.pos()
    b.tenir("right", 10)
    v.verifier("sans B : 10 images = 10 pixels", b.pos(), (x0 + 10, y0))
    b.tenir("right", 10, avec_b=True)
    v.verifier("avec B : 10 images = 20 pixels", b.pos(), (x0 + 30, y0))
    b.tenir("left", 10, avec_b=True)
    v.verifier("avec B vers la gauche : 20 pixels", b.pos(), (x0 + 10, y0))
    b.tenir("down", 10, avec_b=True)
    v.verifier("avec B vers le bas : 20 pixels", b.pos(), (x0 + 10, y0 + 20))
    b.tenir("up", 10)
    v.verifier("B relache : retour a 1 pixel par image", b.pos(), (x0 + 10, y0 + 10))
    b.fin()


def suite_des_images(b, touche, images, avec_b):
    """Tient la touche et note, a chaque image, (hImage, tuiles dans wOAM)."""
    pb = b.jeu.pb
    pb.button_press(touche)
    if avec_b:
        pb.button_press("b")
    suite = []
    for _ in range(images):
        pb.tick(1)
        suite.append((b.image(), b.tuiles_affichees()))
    pb.button_release(touche)
    if avec_b:
        pb.button_release("b")
    pb.tick(2)
    return suite


def longueurs(valeurs):
    """Longueurs des series de valeurs egales : [(valeur, longueur)]."""
    res = []
    for x in valeurs:
        if res and res[-1][0] == x:
            res[-1][1] += 1
        else:
            res.append([x, 1])
    return res


def test_alternance_des_images_de_marche(v):
    poses, _ = poses_attendues()
    # regard vers la droite (profil) puis vers le haut (dos), a pied et en courant
    for touche, d, avec_b, duree_pas in (("right", "droite", False, 8), ("right", "droite", True, 4),
                                         ("up", "haut", False, 8)):
        b = Banc()
        if d == "haut":
            b.tenir("down", 20)             # de la place pour monter
        suite = suite_des_images(b, touche, 36, avec_b)[1:]   # 1re image : la console montre encore l'ancienne pose
        etiquette = f"{d}{' avec B' if avec_b else ''}"
        # Ce que la console montre = la table fantome wOAM (hImage peut avoir une image d'avance :
        # la capture tombe pendant le calcul de l'image suivante). On en deduit l'image affichee.
        affiche = []
        for _, t in suite:
            vus = [i for i in range(3) if t == poses[(d, i)]]
            affiche.append(vus[0] if len(vus) == 1 else None)
        v.verifier(f"{etiquette} : la table affichee contient toujours l'une des poses {d}", None not in affiche, True)
        v.verifier(f"{etiquette} : seules les images 1 et 2 apparaissent en marchant",
                   sorted(set(affiche) - {0}), [1, 2])
        series = [s for s in longueurs(affiche) if s[0] != 0]
        milieu = series[1:-1]
        v.verifier(f"{etiquette} : chaque image dure {duree_pas} images",
                   {l for _, l in milieu}, {duree_pas})
        v.verifier(f"{etiquette} : 1 et 2 alternent",
                   [x for x, _ in series], [1 + (k % 2) for k in range(len(series))])
        v.verifier(f"{etiquette} : a l'arret, retour a la pose immobile", (b.image(), b.tuiles()),
                   (0, poses[(d, 0)]))
        b.fin()
    # le bonus : les images 1 et 2 sont vraiment differentes de l'immobile et entre elles
    for d in DIRS:
        v.verifier(f"{d} : les 3 images sont differentes",
                   len({tuple(poses[(d, i)]) for i in range(3)}), 3)


def test_bloque_contre_un_mur_il_se_tourne_sans_avancer(v):
    poses, _ = poses_attendues()
    b = Banc()
    b.tenir("up", 60)
    v.verifier("contre la porte de la brigade", b.pos(), (72, 64))
    v.verifier("regarde vers le haut", b.regard(), "haut")
    v.verifier("pose du dos immobile", b.tuiles(), poses[("haut", 0)])
    # il continue d'appuyer sur le mur : il ne bouge pas, reste en pose immobile
    suite = suite_des_images(b, "up", 20, False)
    v.verifier("appui contre le mur : toujours immobile (image 0)", {s[0] for s in suite}, {0})
    v.verifier("appui contre le mur : position inchangee", b.pos(), (72, 64))
    # contre le bord bas, puis contre le bord gauche : il se tourne sans bouger
    b.tenir("down", 100)
    b.tenir("left", 400)
    x, y = b.pos()
    v.verifier("contre le bord gauche", x, 0)
    suite = suite_des_images(b, "down", 20, True)
    v.verifier("contre le bord bas avec B : regarde vers le bas", b.regard(), "bas")
    v.verifier("contre le bord bas : image 0 pendant tout l'appui", {s[0] for s in suite}, {0})
    v.verifier("contre le bord bas : position inchangee", b.pos(), (x, 128))
    suite = suite_des_images(b, "left", 10, False)
    v.verifier("contre le bord gauche : regarde vers la gauche", b.regard(), "gauche")
    v.verifier("contre le bord gauche : pose de profil gauche immobile", b.tuiles(), poses[("gauche", 0)])
    b.fin()


def test_collisions_a_vitesse_2(v):
    """Avec B, a 1 pixel d'un obstacle : il vient se coller au mur, sans traverser ni rester a 1 pixel."""
    # --- la porte de la brigade (a 13 pixels : nombre impair) ---
    b = Banc()
    b.tenir("up", 13)
    v.verifier("a 1 pixel de la porte", b.pos(), (72, 65))
    b.tenir("up", 30, avec_b=True)
    v.verifier("B vers la porte : colle au mur (64), ni 63 ni 65", b.pos(), (72, 64))
    # --- l'habitant (a 35 pixels, impair) ---
    b.tenir("down", 10)
    b.tenir("left", 1)
    v.verifier("a 35 pixels de l'habitant", b.pos(), (71, 74))
    b.tenir("left", 100, avec_b=True)
    v.verifier("B vers l'habitant : colle a lui (36)", b.pos(), (36, 74))
    b.fin()

    # --- le bas de l'ecran, la voiture, le buisson, le bord gauche ---
    b = Banc()
    b.tenir("down", 3)                       # y = 81 : il reste 47 pixels (impair) jusqu'au bas
    b.tenir("down", 100, avec_b=True)
    v.verifier("B vers le bas : bord de l'ecran (128), pas 127", b.pos()[1], 128)
    b.tenir("right", 1)
    b.tenir("right", 300, avec_b=True)
    v.verifier("B vers la droite : colle au buisson", b.pos(), (124, 128))
    b.tenir("up", 1)
    b.tenir("up", 100, avec_b=True)
    v.verifier("B vers le haut : colle sous la voiture", b.pos(), (124, 120))
    b.tenir("down", 20, avec_b=True)
    b.tenir("left", 1)
    b.tenir("left", 400, avec_b=True)
    v.verifier("B vers la gauche : bord de l'ecran (0)", b.pos(), (0, 128))
    b.tenir("up", 1)
    b.tenir("up", 200, avec_b=True)
    # contre l'arbre ou le haut : on verifie surtout qu'on ne traverse rien (x ne bouge pas, y reste pose)
    v.verifier("B vers le haut au bord gauche : x inchange", b.pos()[0], 0)
    b.fin()

    # --- le bord haut a la verticale, depuis un point impair (colonne libre le long du bord droit) ---
    b = Banc()
    b.tenir("right", 300)
    v.verifier("bord droit (a pied)", b.pos()[0] <= 144, True)
    b.fin()
