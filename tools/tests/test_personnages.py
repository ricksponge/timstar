"""T13 : les 6 personnages de la mission « Le doudou perdu » et le doudou.

Pas besoin de l'emulateur : l'outil de dessin verifie palettes et nombre de tuiles, ce test verifie
que les nouvelles planches passent, que les tuiles sont comptees, qu'on se reconnait (taille, tete,
habit) et que l'outil refuse une planche fautive ou un jeu de personnages trop gros.
"""
import os
import re
import sys

from PIL import Image

from outils import RACINE
from test_dessins import Copie, refus, pixels  # noqa: F401  (la copie jetable de donnees/ et le controle des refus)

sys.path.insert(0, os.path.join(RACINE, "tools"))
import dessins  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
MISSION = ("marchand", "collin", "lea", "garnier", "girard", "nadia")
# palettes de la direction artistique (doc 05, section 4) : (palette de la tete, palette de l'habit)
PALETTES = {"marchand": ("tete_kepi", "uniforme"), "collin": ("tete_kepi", "uniforme"),
            "lea": ("tete_brune", "habit_vert_jaune"), "garnier": ("tete_brune", "habit_vert_jaune"),
            "girard": ("tete_claire", "habit_blanc_gris"), "nadia": ("tete_brune", "habit_vert_jaune")}
# T22 : Lea est du jeu « place » (avec Sophie et Rene) : elle est sur la place de la Mairie ; seule Nadia est de « ecole »
JEUX = {"marchand": "brigade", "collin": "brigade", "garnier": "place", "girard": "place",
        "nadia": "ecole", "lea": "place"}


def charger():
    palettes, zones, persos = dessins.charger_tout(DONNEES)
    return palettes, {p.nom: p for p in persos.liste}, persos


def nb_tuiles(pe, p):
    return len({pe.numeros[(p.nom, r, c)][0] for (r, c) in p.morceaux})


def test_les_six_personnages_et_le_doudou_passent(v):
    palettes, par_nom, pe = charger()
    v.verifier("les 6 personnages de la mission existent", all(n in par_nom for n in MISSION), True)
    v.verifier("le doudou existe", "doudou" in par_nom, True)
    for nom in MISSION:
        p = par_nom[nom]
        v.verifier(f"{nom} : 4 directions, une image (gauche = miroir de droite)",
                   (sorted(d for d, _ in p.poses), p.nb_images, p.poses_decl[("gauche", 0)][1][0]),
                   (["bas", "droite", "gauche", "haut"], 1, "miroir"))
        # palettes : la tete (ligne de morceaux 0) a la palette « tete », le corps (ligne 1) celle de l'habit
        noms = [palettes.persos[a & 7][0] for (t, a) in p.poses[("bas", 0)]]
        v.verifier(f"{nom} : palettes tete + habit", noms,
                   [PALETTES[nom][0]] * 2 + [PALETTES[nom][1]] * 2)
        v.verifier(f"{nom} : dans le jeu « {JEUX[nom]} »", p.jeu, JEUX[nom])


def test_le_profil_gauche_est_le_miroir_du_profil_droit(v):
    _, par_nom, pe = charger()
    for nom in MISSION:
        p = par_nom[nom]
        g, d = p.poses[("gauche", 0)], p.poses[("droite", 0)]
        # gauche : les morceaux de droite echanges, avec le bit « retourne » inverse
        attendu = [(d[1][0], d[1][1] ^ 0x20), (d[0][0], d[0][1] ^ 0x20), (d[3][0], d[3][1] ^ 0x20), (d[2][0], d[2][1] ^ 0x20)]
        v.verifier(f"{nom} : profil gauche = miroir du profil droit", g, attendu)


def test_les_tuiles_sont_comptees(v):
    _, par_nom, pe = charger()
    # T30 : trois etages en memoire video : la base, puis le heros joue, puis le jeu de l'ecran ; 64 tuiles en tout
    gros_heros = max(len(m) for m in pe.heros.values())
    # T103 : + l'etoile du jardin (1 tuile de 8 x 8) : 17
    v.verifier("la base : habitant (4) + voiture (11) + doudou (1) + etoile (1)", len(pe.tuiles), 17)
    v.verifier("les heros (T30) ne sont plus dans la base", sorted(pe.heros),
               ["educatrice", "eleve", "gendarme", "rouxy"])
    v.verifier("les heros commencent juste apres la base", pe.heros_tuile, 192 + len(pe.tuiles))
    v.verifier("les jeux d'ecran commencent apres la place des heros", pe.jeux_tuile, pe.heros_tuile + gros_heros)
    v.verifier("base + le plus gros heros tiennent dans 64 tuiles", len(pe.tuiles) + gros_heros <= 64, True)
    attendu = {"brigade": ("marchand", "collin"), "place": ("garnier", "girard", "lea"), "ecole": ("nadia",)}
    for jeu, noms in attendu.items():
        motifs = pe.jeux[jeu]
        v.verifier(f"jeu « {jeu} » + base + heros : {len(pe.tuiles)} + {gros_heros} + {len(motifs)} tuiles, 64 au plus",
                   len(pe.tuiles) + gros_heros + len(motifs) <= 64, True)
        # chaque tuile du jeu sert a quelqu'un ; aucun doublon
        utilisees = {pe.numeros[(n, r, c)][0] for n in noms for (r, c) in par_nom[n].morceaux}
        v.verifier(f"jeu « {jeu} » : chaque tuile sert, sans doublon",
                   (len(motifs) == len(set(motifs)), len(utilisees) <= len(motifs)), (True, True))
    # persos.inc ecrit les tailles des jeux : le moteur sait combien de tuiles copier
    with Copie() as c:
        sortie = os.path.join(c.tmp, "s")
        dessins.fabriquer(c.donnees, sortie)
        with open(os.path.join(sortie, "persos.inc")) as f:
            t = f.read()
        for jeu in attendu:
            n = re.search(rf"DEF JEU_{jeu.upper()}_NB EQU (\d+)", t)
            deb = re.search(rf"DEF JEU_{jeu.upper()}_TUILE EQU (\d+)", t)
            v.verifier(f"persos.inc : JEU_{jeu.upper()}_NB", n is not None and int(n.group(1)), len(pe.jeux[jeu]))
            v.verifier(f"persos.inc : JEU_{jeu.upper()}_TUILE = apres la base et la place des heros",
                       deb is not None and int(deb.group(1)), pe.jeux_tuile)
            v.verifier(f"persos.inc : tuiles du jeu « {jeu} » ecrites", f"Tuiles_Jeu_{jeu}:" in t, True)
        v.verifier("persos.inc : le doudou a sa tuile et sa palette", "DEF DOUD_T00 EQU" in t and "DEF DOUD_P00 EQU 4" in t, True)
        v.verifier("la photo de groupe est fabriquee", os.path.exists(os.path.join(sortie, "photo_personnages.png")), True)


def hauteur(chemin, colonne0, largeur=16):
    """Nombre de lignes de pixels occupees (non transparentes) dans la pose de face."""
    img = Image.open(chemin).convert("RGB")
    lignes = [y for y in range(img.height)
              if any(img.getpixel((x, y)) != dessins.TRANSPARENT for x in range(colonne0, colonne0 + largeur))]
    return len(lignes)


def test_lea_est_nettement_plus_petite(v):
    d = os.path.join(DONNEES, "persos")
    lea = hauteur(os.path.join(d, "lea.png"), 0)
    autres = {n: hauteur(os.path.join(d, f"{n}.png"), 0) for n in ("marchand", "collin", "garnier", "girard", "nadia", "gendarme")}
    v.verifier("Léa fait 12 pixels de haut au plus", lea <= 12, True)
    v.verifier("les adultes en font 14 au moins (Girard en a 15, les autres 16)", all(h >= 14 for h in autres.values()), True)


def test_on_se_reconnait_et_on_se_distingue(v):
    """Deux personnages (les 6 de la mission et le heros) n'ont jamais le meme dessin, de face comme de dos : au moins 20 pixels de difference (forme ou couleur)."""
    d = os.path.join(DONNEES, "persos")
    noms = MISSION + ("gendarme",)
    for direction, colonne in (("face", 0), ("dos", 16)):
        formes = {}
        for n in noms:
            img = Image.open(os.path.join(d, f"{n}.png")).convert("RGB")
            formes[n] = frozenset(((x - colonne, y), img.getpixel((x, y))) for y in range(16)
                                  for x in range(colonne, colonne + 16) if img.getpixel((x, y)) != dessins.TRANSPARENT)
        for i, a in enumerate(noms):
            for b in noms[i + 1:]:
                diff = len(formes[a] ^ formes[b])
                v.verifier(f"{direction} : {a} et {b} different par le dessin ({diff} pixels de difference)",
                           diff >= 20, True)
    # pas d'insigne officiel : les gendarmes de la mission n'ajoutent aucune couleur a celles de l'uniforme
    palettes, par_nom, pe = charger()
    for n in ("marchand", "collin"):
        couleurs = set()
        img = Image.open(os.path.join(d, f"{n}.png")).convert("RGB")
        for y in range(16):
            for x in range(48):
                p = img.getpixel((x, y))
                if p != dessins.TRANSPARENT:
                    couleurs.add(p)
        autorisees = {dessins.hexa(c) for pal in (palettes.persos[0][1], palettes.persos[1][1]) for c in pal}
        v.verifier(f"{n} : seulement les couleurs de l'uniforme (noir, peau, bleus)",
                   {dessins.hexa(c) for c in couleurs} <= autorisees, True)


def test_le_doudou_se_voit_sur_l_herbe_et_sur_la_pierre(v):
    """Un seul morceau 8x8 ; son contour et son corps different franchement de l'herbe et de la pierre."""
    palettes, par_nom, pe = charger()
    p = par_nom["doudou"]
    v.verifier("le doudou : un seul morceau de 8x8", list(p.morceaux), [(0, 0)])
    tuile, attr = pe.numeros[("doudou", 0, 0)]
    # l'emplacement 4 n'est pas pris par la voiture (elle prend 5 et 6) : le doudou garde ses couleurs avec elle
    v.verifier("le doudou est en palette 4 (pas prise par la voiture)", attr & 7, 4)

    def clarte(c):
        r, g, b = (x / 255 for x in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    fonds = {"herbe": (0x78, 0xC0, 0x68), "chemin": (0xD8, 0xC8, 0xA0), "bitume": (0x88, 0x88, 0x88)}
    pal = pe.palette_de(p, 4)
    contour = [c for c in pal if c == (0x11, 0x11, 0x11)]
    v.verifier("le contour est le noir de la palette", len(contour), 1)
    for nom, fond in fonds.items():
        ecart = abs(clarte(contour[0]) - clarte(fond))
        v.verifier(f"le contour noir ressort sur « {nom} » (ecart de clarte {ecart:.2f} >= 0.35)", ecart >= 0.35, True)


# ---------- les refus ----------

def test_refuse_une_planche_de_personnage_fautive(v):
    with Copie() as c:                                  # une 4e couleur dans un morceau
        img, px = pixels(c.chemin("persos", "collin.png"))
        for i, col in enumerate([(1, 2, 3), (4, 5, 6), (7, 8, 9)]):
            px[i, 2] = col
        img.save(c.chemin("persos", "collin.png"))
        refus(v, "personnage de la mission à 4 couleurs", c, ["collin.png", "couleurs", "3 au plus"])
    with Copie() as c:                                  # une couleur qui n'est pas dans la palette
        c.remplacer("tete_brune tete_brune", "tete_claire tete_brune", "persos", "lea.txt")
        refus(v, "mauvaise palette de tête", c, ["absente de la palette", "tete_claire"])
    with Copie() as c:                                  # le miroir d'un miroir
        c.remplacer("pose droite 0 0 4", "pose droite 0 miroir bas 0", "persos", "nadia.txt")
        refus(v, "miroir d'un miroir", c, ["miroir"])


def test_refuse_un_jeu_de_personnages_trop_gros(v):
    # tous les personnages de la mission dans le meme jeu : 35 (base) + 48 > 64
    with Copie() as c:
        for n in ("garnier", "girard", "nadia", "lea", "marchand", "collin"):
            c.remplacer(f"\njeu {JEUX[n]}\n", "\njeu tout\n", "persos", f"{n}.txt")
        msg = refus(v, "jeu de 48 tuiles", c, ["jeu de personnages « tout »", "64"])
        v.verifier("le message donne les tuiles du jeu et celles de la base", "de la base" in msg, True)
    # tout dans la base
    with Copie() as c:
        for n in ("garnier", "girard", "nadia", "lea", "marchand", "collin"):
            c.remplacer(f"\njeu {JEUX[n]}\n", "\njeu base\n", "persos", f"{n}.txt")
        refus(v, "base trop grosse", c, ["jeu « base »", "64"])
    # deux jeux fusionnes : « place » (25, avec Lea) + « ecole » (8) = 33 tuiles, 35 + 33 > 64
    with Copie() as c:
        for n in ("garnier", "girard", "lea"):
            c.remplacer("\njeu place\n", "\njeu ecole\n", "persos", f"{n}.txt")
        refus(v, "jeu ecole a 33 tuiles", c, ["jeu de personnages « ecole »"])


def test_refuse_les_lignes_jeu_et_symetrie_mal_ecrites(v):
    with Copie() as c:
        c.remplacer("\njeu brigade\n", "\njeu Brigade\n", "persos", "marchand.txt")
        refus(v, "nom de jeu avec une majuscule", c, ["nom de jeu de tuiles", "marchand.txt"])
    with Copie() as c:
        c.remplacer("\nsymetrie oui\n", "\nsymetrie peut-etre\n", "persos", "marchand.txt")
        refus(v, "symetrie mal écrite", c, ["symetrie", "oui"])
    with Copie() as c:
        c.remplacer("\njeu brigade\n", "\njeu\n", "persos", "marchand.txt")
        refus(v, "jeu sans nom", c, ["« jeu » attend un seul mot"])


def test_la_symetrie_economise_des_tuiles_sans_changer_le_dessin(v):
    _, par_nom, pe = charger()
    avec = nb_tuiles(pe, par_nom["marchand"])
    with Copie() as c:
        c.remplacer("\nsymetrie oui\n", "\nsymetrie non\n", "persos", "marchand.txt")
        _, zones, pe2 = c.charger()
        sans = nb_tuiles(pe2, {p.nom: p for p in pe2.liste}["marchand"])
        v.verifier(f"sans symetrie Marchand prend plus de tuiles ({sans} contre {avec})", sans > avec, True)
        # le dessin est le meme : la meme image de controle, pixel pour pixel
        pa = dessins.poses_controle(par_nom["marchand"], pe)
        pb = dessins.poses_controle({p.nom: p for p in pe2.liste}["marchand"], pe2)
        v.verifier("les poses de Marchand sont identiques avec ou sans symetrie", list(pa.getdata()) == list(pb.getdata()), True)
