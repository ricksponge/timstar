"""Tests de l'outil de dessin (tools/dessins.py) : les refus. Pas besoin de l'emulateur.

Chaque test fabrique une petite copie de donnees/ avec UNE erreur, et verifie
que l'outil la refuse avec un message qui dit laquelle. Un dernier test verifie
que les vraies donnees passent.
"""
import os
import shutil
import sys
import tempfile

from PIL import Image

from outils import RACINE

sys.path.insert(0, os.path.join(RACINE, "tools"))
import dessins  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
MAG = dessins.TRANSPARENT


class Copie:
    """Une copie jetable de donnees/ que le test peut abimer."""

    def __enter__(self):
        self.tmp = tempfile.mkdtemp(prefix="t05-")
        self.donnees = os.path.join(self.tmp, "donnees")
        shutil.copytree(DONNEES, self.donnees)
        return self

    def __exit__(self, *_):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def chemin(self, *p):
        return os.path.join(self.donnees, *p)

    def lire(self, *p):
        with open(self.chemin(*p), encoding="utf-8") as f:
            return f.read()

    def ecrire(self, texte, *p):
        with open(self.chemin(*p), "w", encoding="utf-8") as f:
            f.write(texte)

    def remplacer(self, avant, apres, *p):
        t = self.lire(*p)
        assert avant in t, f"le test attendait « {avant} » dans {p}"
        self.ecrire(t.replace(avant, apres, 1), *p)

    def charger(self):
        return dessins.charger_tout(self.donnees)


def refus(v, nom, copie, morceaux):
    """Verifie que le chargement est refuse et que le message contient chaque morceau."""
    try:
        copie.charger()
    except ErreurDessin as e:
        msg = str(e)
        v.verifier(f"{nom} : refusé", True, True)
        for m in morceaux:
            v.verifier(f"{nom} : le message dit « {m} »", m in msg, True)
        return msg
    v.verifier(f"{nom} : refusé", False, True)
    return ""


def pixels(chemin):
    img = Image.open(chemin).convert("RGB")
    return img, img.load()


# ---------- les vraies donnees ----------

def test_les_vraies_donnees_passent(v):
    palettes, zones, persos = dessins.charger_tout(DONNEES)
    z = zones["bourg"]
    v.verifier("la zone bourg existe", "bourg" in zones, True)
    v.verifier("la zone bourg tient dans 192 tuiles", len(z.tuiles_video) <= 192, True)
    v.verifier("la planche contient les 14 groupes de l'écran",
               all(any(b.nom.startswith(g) for b in z.blocs) for g in
                   ("herbe", "route", "chemin", "toit", "mur", "enseigne", "fenetre", "porte",
                    "mat", "drapeau", "arbre", "buisson")), True)
    v.verifier("8 palettes de décor et 8 de personnages", (len(palettes.decor), len(palettes.persos)), (8, 8))
    v.verifier("la palette 7 est l'interface", palettes.decor[7][0], "interface")
    # La liste se LIT dans donnees/persos : la figer faisait echouer ce test a chaque personnage ajoute,
    # sans qu'aucun defaut n'existe (regle de CLAUDE.md : les tests lisent les numeros a la source).
    sur_disque = sorted(f[:-4] for f in os.listdir(os.path.join(RACINE, "donnees", "persos")) if f.endswith(".txt"))
    v.verifier("une planche par fichier de donnees/persos", sorted(p.nom for p in persos.liste), sur_disque)
    with Copie() as c:
        sortie = os.path.join(c.tmp, "sortie")
        dessins.fabriquer(c.donnees, sortie)
        ecrits = sorted(os.listdir(sortie))
        # T13 : une image de poses par personnage a poses, et la photo de groupe
        # T45 : la zone « coffre » (les tuiles de la scene du coffre) s'ajoute aux zones du monde
        # La liste des personnages et celle des zones se LISENT dans les donnees : les figer ici faisait echouer
        # ce test a chaque personnage ou chaque zone ajoutes, sans qu'aucun defaut n'existe (regle de CLAUDE.md).
        # On lit dans les donnees quels personnages ont une image de poses et quelles zones existent : figer ces
        # listes faisait echouer le test a chaque ajout, sans qu'aucun defaut n'existe (regle de CLAUDE.md).
        # La condition est celle de dessins.fabriquer : une image de poses pour un perso anime et non implicite.
        _pal, _zones, _persos = dessins.charger_tout(c.donnees)
        avec_poses = sorted(p.nom for p in _persos.liste if p.nb_images and not p.implicite)
        zones = sorted(_zones)
        attendus = ["charmap.inc", "constantes.inc", "persos.inc", "planche_police.png",
                    "police.inc", "photo_personnages.png"] + \
                   [f"planche_{z}.png" for z in zones] + [f"zone_{z}.inc" for z in zones] + \
                   [f"poses_{n}.png" for n in avec_poses]
        v.verifier("fichiers écrits", ecrits, sorted(attendus))


# ---------- les refus de tuiles et de couleurs ----------

def test_refuse_une_tuile_a_5_couleurs(v):
    with Copie() as c:
        img, px = pixels(c.chemin("tuiles", "bourg.png"))
        # la tuile 0 (herbe pure) recoit 4 nouvelles couleurs : 5 avec l'herbe
        for i, col in enumerate([(1, 2, 3), (4, 5, 6), (7, 8, 9), (10, 11, 12)]):
            px[i, 0] = col
        img.save(c.chemin("tuiles", "bourg.png"))
        refus(v, "tuile à 5 couleurs", c, ["tuile n°0", "5 couleurs", "bourg.png"])


def test_refuse_une_couleur_absente_de_la_palette(v):
    with Copie() as c:
        img, px = pixels(c.chemin("tuiles", "bourg.png"))
        px[3, 3] = (0x12, 0x34, 0x56)               # une 2e couleur dans l'herbe : 3 couleurs, palette 0 ne l'a pas
        img.save(c.chemin("tuiles", "bourg.png"))
        refus(v, "couleur absente", c, ["#123456", "absente de la palette 0", "vegetation", "herbe"])


def test_refuse_un_bloc_avec_la_mauvaise_palette(v):
    with Copie() as c:
        c.remplacer("herbe        0   0  libre", "herbe        0   1  libre", "tuiles", "bourg.txt")
        refus(v, "mauvaise palette", c, ["absente de la palette 1", "route"])


def test_refuse_un_personnage_a_4_couleurs(v):
    with Copie() as c:
        img, px = pixels(c.chemin("persos", "gendarme.png"))
        # la tete (morceau 0,0) a deja 3 couleurs : on en ajoute une 4e
        px[0, 0] = (0x01, 0x02, 0x03)
        img.save(c.chemin("persos", "gendarme.png"))
        refus(v, "personnage à 4 couleurs", c, ["4 couleurs", "3 au plus", "transparent"])


def test_refuse_une_couleur_absente_pour_un_personnage(v):
    with Copie() as c:
        c.remplacer("tete_kepi  tete_kepi", "tete_brune  tete_kepi", "persos", "gendarme.txt")
        refus(v, "personnage hors palette", c, ["absente de la palette", "tete_brune"])


# ---------- les refus de taille ----------

def faire_zone_de(c, nb_tuiles):
    """Remplace la zone bourg par une zone de nb_tuiles tuiles toutes differentes (palette 0)."""
    cols = 16
    lignes = (nb_tuiles + cols - 1) // cols
    img = Image.new("RGB", (cols * 8, lignes * 8), MAG)
    px = img.load()
    pal0 = [(0x7C, 0xC6, 0x6F), (0x5F, 0xAE, 0x55), (0x2F, 0x8A, 0x3A), (0x7A, 0x4A, 0x22)]
    for k in range(nb_tuiles):
        ox, oy = (k % cols) * 8, (k // cols) * 8
        for y in range(8):
            for x in range(8):
                px[ox + x, oy + y] = pal0[0]
        for x in range(8):                           # la premiere ligne code le numero k
            px[ox + x, oy] = pal0[(k >> (2 * x)) & 3]
    img.save(c.chemin("tuiles", "bourg.png"))
    texte = ["zone bourg", "planche bourg.png", "accent drapeau", "blocs"]
    texte += [f"{chr(0x100 + k)} b{k} {k} 0 libre" for k in range(nb_tuiles)]
    c.ecrire("\n".join(texte) + "\n", "tuiles", "bourg.txt")


def test_refuse_une_zone_de_193_tuiles(v):
    with Copie() as c:
        faire_zone_de(c, 193)
        refus(v, "zone de 193 tuiles", c, ["193 tuiles", "192 au plus"])


def test_accepte_une_zone_de_192_tuiles(v):
    with Copie() as c:
        faire_zone_de(c, 192)
        try:
            _, zones, _ = c.charger()
            v.verifier("zone de 192 tuiles acceptée", len(zones["bourg"].tuiles_video), 192)
        except ErreurDessin as e:
            v.verifier(f"zone de 192 tuiles acceptée ({e})", False, True)


def test_refuse_plus_de_8_palettes(v):
    with Copie() as c:
        c.remplacer("7 interface    FFFFFF 6FB3E8 26356E 111111",
                    "7 interface    FFFFFF 6FB3E8 26356E 111111\n8 neuvieme     FFFFFF 6FB3E8 26356E 111111",
                    "palettes.txt")
        refus(v, "9 palettes de décor", c, ["palette de décor n°8", "8 palettes"])
    with Copie() as c:
        c.remplacer("7 vehicule         2A48C8 FFFFFF 111111",
                    "7 vehicule         2A48C8 FFFFFF 111111\n8 neuvieme  2A48C8 FFFFFF 111111", "palettes.txt")
        refus(v, "9 palettes de personnages", c, ["palette de personnage n°8", "8 palettes"])
    with Copie() as c:
        c.remplacer("0 vegetation   7CC66F 5FAE55 2F8A3A 7A4A22", "0 vegetation   7CC66F 5FAE55 2F8A3A 7A4A22 FFFFFF",
                    "palettes.txt")
        refus(v, "palette de décor à 5 couleurs", c, ["5 couleurs", "il en faut 4"])


# ---------- les refus de blocs ----------

def test_refuse_un_bloc_qui_cite_une_tuile_inexistante(v):
    with Copie() as c:
        c.remplacer("herbe        0   0  libre", "herbe        999 0  libre", "tuiles", "bourg.txt")
        refus(v, "tuile inexistante", c, ["herbe", "tuile n°999", "n'existe pas"])
    with Copie() as c:
        # une case vide de la planche (apres les 59 tuiles)
        c.remplacer("herbe        0   0  libre", "herbe        63  0  libre", "tuiles", "bourg.txt")
        refus(v, "case vide", c, ["herbe", "case vide"])


def test_refuse_les_erreurs_de_blocs(v):
    with Copie() as c:
        c.remplacer("a  herbe_1", ".  herbe_1", "tuiles", "bourg.txt")
        refus(v, "lettre en double", c, ["lettre", "déjà"])
    with Copie() as c:
        c.remplacer("herbe        0   0  libre", "herbe        0   7  libre", "tuiles", "bourg.txt")
        refus(v, "palette 7", c, ["palette 7", "interface"])
    with Copie() as c:
        c.remplacer("herbe        0   0  libre", "herbe        0   0  mou", "tuiles", "bourg.txt")
        refus(v, "type inconnu", c, ["mou", "collision"])


def test_la_ligne_de_commande_rend_un_code_d_erreur(v):
    with Copie() as c:
        c.remplacer("herbe        0   0  libre", "herbe        999 0  libre", "tuiles", "bourg.txt")
        code = dessins.main(["dessins.py", c.donnees, os.path.join(c.tmp, "sortie")])
        v.verifier("code de sortie 1 (make s'arrête)", code, 1)
    with Copie() as c:
        code = dessins.main(["dessins.py", c.donnees, os.path.join(c.tmp, "sortie")])
        v.verifier("code de sortie 0 sur de bonnes données", code, 0)
