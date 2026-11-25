"""T11 : le gendarme se tourne, marche (images alternees), va vite avec B, et les collisions restent justes.

Les numeros de tuiles attendus viennent de l'outil de dessin (tools/dessins.py), pas du jeu :
le test compare donc ce que le jeu met dans la table fantome wOAM a ce que dit la planche.
"""
import os
import re
import sys

from outils import RACINE, Jeu, Verificateur

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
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


class Terrain:
    """La carte de collision de BOURG-01 CALCULEE depuis les donnees (tools/cartes.py), et un petit
    « oracle » qui refait le deplacement pixel par pixel comme le jeu (4 coins des pieds : x+4 a x+11,
    y+8 a y+15). Les positions attendues ne sont donc pas ecrites en dur : si on redessine la brigade,
    elles suivent ; chaque test dit en commentaire quel obstacle arrete le gendarme."""

    X_MAX, Y_MAX = 160 - 16, 144 - 16
    PAS = {"gauche": (-1, 0), "droite": (1, 0), "haut": (0, -1), "bas": (0, 1)}

    def __init__(self):
        ecrans, _, _, persos = cartes.charger_ecrans(os.path.join(RACINE, "donnees"))
        self.coll = cartes.collision(ecrans["BOURG-01"], persos)

    def libre(self, x, y):
        return all(not self.coll[(y + dy) // 8][(x + dx) // 8] for dx, dy in ((4, 8), (11, 8), (4, 15), (11, 15)))

    def vers(self, pos, direction, pixels=10 ** 6):
        """Position apres avoir pousse `pixels` pixels vers `direction` (il s'arrete contre le premier obstacle)."""
        x, y = pos
        dx, dy = self.PAS[direction]
        for _ in range(pixels):
            nx, ny = x + dx, y + dy
            if not (0 <= nx <= self.X_MAX and 0 <= ny <= self.Y_MAX) or not self.libre(nx, ny):
                break
            x, y = nx, ny
        return (x, y)

    def distance(self, pos, direction):
        a = self.vers(pos, direction)
        return abs(a[0] - pos[0]) + abs(a[1] - pos[1])


class Banc:
    """Un jeu lance + de quoi lire le regard, l'image et la table fantome."""

    def __init__(self):
        self.jeu = Jeu()
        self.jeu.attendre(180)
        self.jeu.fermer_les_portes()    # T10 : ces tests se servent de la porte de la brigade comme d'un mur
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
    # On part de la route (lignes 12-15) : depuis la case de depart, la voiture (colonnes 12-15, lignes 9-11)
    # arreterait le gendarme a x = 84, trop tot pour mesurer 10 + 20 pixels vers la droite.
    b.tenir("down", 10)
    x0, y0 = b.pos()
    t = Terrain()
    v.verifier("il y a de la place : 30 pixels a droite, 20 a gauche de ce point, 30 vers le bas",
               (t.distance((x0, y0), "droite") >= 30, t.distance((x0 + 30, y0), "gauche") >= 20,
                t.distance((x0 + 10, y0), "bas") >= 30), (True, True, True))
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
        if d == "droite":
            # Depuis la case de depart, la voiture (colonnes 12-15, lignes 9-11) arrete le gendarme a x = 84,
            # apres 12 pixels : trop court pour voir plusieurs pas. On descend sur la route (lignes 12-15),
            # libre jusqu'au bord droit de l'ecran (la route est ouverte a l'est).
            b.tenir("down", 20)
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
    t = Terrain()
    b = Banc()
    b.tenir("up", 60)
    v.verifier("contre la porte de la brigade", b.pos(), (72, 64))
    v.verifier("regarde vers le haut", b.regard(), "haut")
    v.verifier("pose du dos immobile", b.tuiles(), poses[("haut", 0)])
    # il continue d'appuyer sur le mur : il ne bouge pas, reste en pose immobile
    suite = suite_des_images(b, "up", 20, False)
    v.verifier("appui contre le mur : toujours immobile (image 0)", {s[0] for s in suite}, {0})
    v.verifier("appui contre le mur : position inchangee", b.pos(), (72, 64))
    # Contre le bas de l'ecran. Depuis T08 le bas n'est plus ouvert : la haie de la ligne 17 le ferme, donc
    # le gendarme s'arrete a y = 120 (ses pieds occupent alors la ligne 16, libre sous lui), pas a y = 128.
    b.tenir("down", 100)
    v.verifier("contre la haie du bas : y = 120 (pas 128, la haie occupe la ligne 17)", b.pos(), t.vers((72, 64), "bas"))
    v.verifier("... et c'est bien 120", b.pos()[1], 120)
    suite = suite_des_images(b, "down", 20, True)
    v.verifier("contre la haie du bas avec B : regarde vers le bas", b.regard(), "bas")
    v.verifier("contre la haie du bas : image 0 pendant tout l'appui", {s[0] for s in suite}, {0})
    v.verifier("contre la haie du bas : position inchangee", b.pos(), (72, 120))
    # Contre le bord gauche. Il faut le chercher sur la route (lignes 12-15), seul endroit ou le bord gauche
    # est ouvert : plus bas, la ligne 16 a un banc (colonnes 5-6) qui arrete le gendarme a x = 52, et plus haut
    # la haie de la colonne 0 le ferme.
    b.tenir("up", 16)
    b.tenir("left", 400)
    x, y = b.pos()
    v.verifier("route ouverte a l'ouest : il va jusqu'au bord gauche de l'ecran", (x, y), (0, 104))
    v.verifier("... c'est bien ce que disent les donnees", (x, y), t.vers((72, 104), "gauche"))
    suite = suite_des_images(b, "left", 10, False)
    v.verifier("contre le bord gauche : regarde vers la gauche", b.regard(), "gauche")
    v.verifier("contre le bord gauche : pose de profil gauche immobile", b.tuiles(), poses[("gauche", 0)])
    v.verifier("contre le bord gauche : position inchangee", b.pos(), (0, 104))
    # Contre la haie du bord gauche (colonne 0, ligne 16) : en descendant sur le bord, il s'arrete avant elle
    b.tenir("down", 40, avec_b=True)
    v.verifier("bloque par la haie du bord gauche (colonne 0, ligne 16) : y = 112",
               b.pos(), t.vers((0, 104), "bas"))
    v.verifier("... c'est bien (0, 112)", b.pos(), (0, 112))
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

    # --- la haie du bas, le buisson, la voiture, le bord gauche, le bord droit ---
    t = Terrain()
    b = Banc()
    b.tenir("down", 3)                       # y = 81 : il reste 39 pixels (impair) jusqu'a la haie du bas
    v.verifier("39 pixels (impair) jusqu'au bas", t.distance(b.pos(), "bas"), 39)
    b.tenir("down", 100, avec_b=True)
    # Depuis T08 : la haie de la ligne 17 ferme le bas (avant : le bord de l'ecran, y = 128)
    v.verifier("B vers le bas : colle a la haie du bas (120), pas 119", b.pos()[1], 120)
    b.tenir("right", 1)
    b.tenir("right", 300, avec_b=True)
    # Depuis T08 : sur la ligne 16, le buisson des colonnes 12-13 arrete le gendarme a x = 84
    # (avant : buisson de la ligne 17, a x = 124). 84 - 73 = 11 pixels, impair.
    v.verifier("B vers la droite : colle au buisson (colonne 12, ligne 16)", b.pos(), (84, 120))
    v.verifier("... meme chose que ce que disent les donnees", b.pos(), t.vers((73, 120), "droite"))
    b.tenir("up", 9)                         # y = 111 : on remonte sur la route, libre sous la voiture
    b.tenir("right", 16)                     # x = 100 : les pieds sont sous la colonne 13 de la voiture
    v.verifier("sous la voiture, il reste 23 pixels (impair) a monter", t.distance(b.pos(), "haut"), 23)
    b.tenir("up", 100, avec_b=True)
    # La voiture (colonnes 12-15, lignes 9-11) est sur sa place dalle, plus haut qu'avant : elle arrete le
    # gendarme sous elle, a y = 88 (pieds a la ligne 12).
    v.verifier("B vers le haut : colle sous la voiture (88)", b.pos(), (100, 88))
    b.tenir("down", 20, avec_b=True)
    # Il redescend jusqu'au buisson de la colonne 13 (ligne 16) : y = 112, ses pieds sur la ligne 15
    v.verifier("B vers le bas : colle au buisson (ligne 16), y = 112", b.pos(), (100, 112))
    b.tenir("left", 1)
    b.tenir("left", 400, avec_b=True)
    # Sur la route (ligne 15), le bord gauche est ouvert : il va jusqu'a x = 0. 99 pixels, impair.
    v.verifier("B vers la gauche : bord de l'ecran (0), route ouverte", b.pos(), (0, 112))
    b.tenir("up", 1)
    b.tenir("up", 200, avec_b=True)
    # Au bord gauche, la haie de la colonne 0 (ligne 11) arrete le gendarme : x ne bouge pas, y = 88
    v.verifier("B vers le haut au bord gauche : x inchange, colle a la haie (ligne 11)", b.pos(), (0, 88))
    b.fin()

    # --- le bord droit, depuis un point impair, sur la route. On traverse BOURG-01 puis BOURG-02 (la route est ouverte a l'est).
    #     Depuis la liaison avec BOURG-16 (25 nov. 2026), un buisson ferme les lignes 12 et 13 de la colonne 19 de BOURG-02 : la
    #     course s'arrete CONTRE lui, a x = 140 (pieds sur la colonne 18), et non plus a x = 144 ; la distance reste impaire. ---
    b = Banc()
    b.tenir("down", 21)                      # y = 99 : sur la route (pieds sur les lignes 13 et 14), x = 72
    b.tenir("right", 1)
    b.tenir("right", 300, avec_b=True)
    v.verifier("B vers la droite sur la route : colle au buisson de la liaison (140), pas 139", b.pos()[0], 140)
    b.fin()
