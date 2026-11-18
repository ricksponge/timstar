#!/usr/bin/env python3
"""Module « dessins » : les images PNG de donnees/ deviennent des donnees assembleur.

Ce que l'outil lit (les formats sont decrits dans l'en-tete de chaque fichier) :
  donnees/palettes.txt          palettes a role fixe (decor et personnages)
  donnees/tuiles/<zone>.png     planche de tuiles de la zone (grille de 8x8)
  donnees/tuiles/<zone>.txt     blocs de la zone : lettre, nom, tuile, palette, collision
  donnees/persos/<perso>.png    planche de morceaux 8x8 d'un personnage ou vehicule
  donnees/persos/<perso>.txt    palette de chaque morceau et, si le personnage se tourne,
                                ses poses (lignes « pose » : 4 directions x N images)

Ce qu'il ecrit dans le dossier de sortie (jamais suivi par git) :
  constantes.inc    constantes communes (types de collision, premiere tuile des personnages)
  zone_<zone>.inc   les tuiles de la zone et sa table de blocs
  persos.inc        les tuiles des personnages, les constantes GEND_T00, GEND_P00... et,
                    pour un personnage a poses, la table GEND_POSES (voir asm_persos)
  planche_<zone>.png   image de controle de la planche, palettes appliquees
  poses_<perso>.png    image de controle des poses d'un personnage (toutes, agrandies)

Il REFUSE (message clair, code de sortie 1) : une tuile a plus de 4 couleurs
(3 + transparent pour un personnage), une couleur absente de sa palette, une
zone de plus de 192 tuiles, plus de 8 palettes, un bloc qui cite une tuile
qui n'existe pas, et quelques erreurs d'ecriture des fichiers texte.

Couleur transparente (personnages) et case vide (planche de zone) : #FF00FF.
Les fichiers texte se commentent avec « ; ».
"""
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

TRANSPARENT = (0xFF, 0x00, 0xFF)
TUILES_MAX = 192             # tuiles d'une zone en memoire video
BLOCS_MAX = 256              # blocs d'une zone
NB_PALETTES = 8              # palettes de decor, et palettes de personnages
PAL_ACCENT = 6               # palette de decor choisie par la zone
PAL_INTERFACE = 7            # palette de decor reservee a l'interface
PERSOS_PREMIERE_TUILE = TUILES_MAX   # les personnages suivent les tuiles de zone
PERSOS_TUILES_MAX = 256 - PERSOS_PREMIERE_TUILE

# T23 : OU sont rangees les tuiles dans la cartouche (doc 07, section 2). La banque 0 est trop petite pour les
# dessins : elle ne garde que ce que le code lit en permanence (les blocs, les poses, les tables).
# Banque 3 : police et personnages (jamais changes). Banques 4 et 5 : les tuiles des zones, une zone entiere
# dans une banque. Le moteur lit la banque de chaque zone dans TableBanquesZones (ecrans.inc).
BANQUE_TUILES_FIXES = 3
BANQUE_ZONES_PREMIERE, BANQUE_ZONES_DERNIERE = 4, 5
BANQUE_TAILLE = 0x4000

# type de collision d'un bloc : nom dans blocs.txt -> numero ecrit dans la table
TYPES = {"libre": 0, "solide": 1, "porte": 2, "eau": 3, "bas": 4}
# types qui bloquent le gendarme dans la carte de collision
# (T31 : « bas » est libre pour Rouxy seul ; pour les outils, qui jugent un ecran vu par un humain, il bloque)
TYPES_BLOQUANTS = ("solide", "eau", "bas")

# directions d'un personnage a poses : l'ordre des numeros DIR_BAS, DIR_HAUT, DIR_GAUCHE,
# DIR_DROITE de src/materiel.inc (le moteur s'en sert comme numero de ligne de la table)
DIRECTIONS = ("bas", "haut", "gauche", "droite")
IMAGES_MAX = 4               # images par direction (0 = immobile, 1 et 2 = marche...)
ATTR_MIROIR = 0x20           # bit « retourner horizontalement » de l'attribut d'un objet

NOM_VALIDE = re.compile(r"^[a-z][a-z0-9_]*$")


class ErreurDessin(Exception):
    """Une donnee est fausse : le message dit laquelle, en francais."""


# ------------------------------------------------------------ petits outils
def hexa(couleur):
    return "#%02X%02X%02X" % couleur


def rgb555(c):
    r, g, b = c
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


def lignes_utiles(chemin):
    """(numero, texte) des lignes qui ne sont ni vides ni des commentaires (« ; »)."""
    with open(chemin, encoding="utf-8") as f:
        for n, ligne in enumerate(f, 1):
            ligne = ligne.split(";")[0].strip()
            if ligne:
                yield n, ligne


class Source:
    """Un fichier de donnees : sert a ecrire « fichier ligne N : ... » dans les erreurs."""

    def __init__(self, chemin, racine):
        self.chemin = chemin
        self.court = os.path.relpath(chemin, racine) if racine else chemin

    def erreur(self, n, message):
        endroit = f"{self.court} ligne {n}" if n else self.court
        return ErreurDessin(f"{endroit} : {message}")


def lire_couleur(texte, src, n):
    t = texte.lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", t):
        raise src.erreur(n, f"« {texte} » n'est pas une couleur (6 chiffres hexadécimaux, par exemple 7CC66F)")
    return (int(t[0:2], 16), int(t[2:4], 16), int(t[4:6], 16))


def lire_nom(texte, src, n, quoi):
    if not NOM_VALIDE.match(texte):
        raise src.erreur(n, f"{quoi} « {texte} » : lettres minuscules sans accent, chiffres et _ seulement, "
                            "en commençant par une lettre")
    return texte


def lire_entier(texte, src, n, quoi, mini=0, maxi=None):
    if not re.fullmatch(r"\d+", texte):
        raise src.erreur(n, f"{quoi} : « {texte} » n'est pas un nombre")
    v = int(texte)
    if v < mini or (maxi is not None and v > maxi):
        raise src.erreur(n, f"{quoi} : {v} hors limites ({mini} à {maxi})")
    return v


# ----------------------------------------------------------------- palettes
class Palettes:
    def __init__(self):
        self.decor = [None] * NB_PALETTES     # (nom, [couleurs]) ; None pour l'accent
        self.accents = {}                     # nom -> [4 couleurs]
        self.persos = [None] * NB_PALETTES    # (nom, [3 couleurs])
        self.rechange = {}                    # nom -> [3 couleurs]

    def role_perso(self, nom):
        for i, p in enumerate(self.persos):
            if p[0] == nom:
                return i
        return None


def charger_palettes(chemin, racine=None):
    src = Source(chemin, racine)
    pal = Palettes()
    section = None
    for n, ligne in lignes_utiles(chemin):
        m = re.fullmatch(r"\[(\w+)\]", ligne)
        if m:
            section = m.group(1)
            if section not in ("decor", "accents", "persos", "rechange"):
                raise src.erreur(n, f"section [{section}] inconnue (decor, accents, persos, rechange)")
            continue
        if section is None:
            raise src.erreur(n, "ligne avant la première section ([decor], [accents], [persos] ou [rechange])")
        mots = ligne.split()
        if section in ("decor", "persos"):
            quoi = "palette de décor" if section == "decor" else "palette de personnage"
            numero = lire_entier(mots[0], src, n, f"numéro de {quoi}")
            if numero >= NB_PALETTES:
                raise src.erreur(n, f"{quoi} n°{numero} : la console n'a que {NB_PALETTES} palettes "
                                    f"de ce genre (numéros 0 à {NB_PALETTES - 1})")
            table = pal.decor if section == "decor" else pal.persos
            if table[numero] is not None:
                raise src.erreur(n, f"{quoi} n°{numero} définie deux fois")
            if len(mots) < 2:
                raise src.erreur(n, f"{quoi} n°{numero} : il manque le nom")
            nom = lire_nom(mots[1], src, n, "nom de palette")
            couleurs = [lire_couleur(c, src, n) for c in mots[2:]]
            if section == "decor" and numero == PAL_ACCENT:
                if couleurs:
                    raise src.erreur(n, f"la palette de décor {PAL_ACCENT} est choisie par la zone "
                                        "(ligne « accent » du fichier de la zone) : pas de couleurs ici")
                table[numero] = (nom, None)
                continue
            attendu = 4 if section == "decor" else 3
            if len(couleurs) != attendu:
                raise src.erreur(n, f"{quoi} n°{numero} « {nom} » : {len(couleurs)} couleurs, il en faut {attendu}")
            if len(set(couleurs)) != len(couleurs):
                raise src.erreur(n, f"{quoi} n°{numero} « {nom} » : deux couleurs identiques")
            table[numero] = (nom, couleurs)
        else:
            nom = lire_nom(mots[0], src, n, "nom de palette")
            couleurs = [lire_couleur(c, src, n) for c in mots[1:]]
            attendu = 4 if section == "accents" else 3
            if len(couleurs) != attendu:
                raise src.erreur(n, f"palette « {nom} » : {len(couleurs)} couleurs, il en faut {attendu}")
            if len(set(couleurs)) != len(couleurs):
                raise src.erreur(n, f"palette « {nom} » : deux couleurs identiques")
            cible = pal.accents if section == "accents" else pal.rechange
            if nom in cible:
                raise src.erreur(n, f"palette « {nom} » définie deux fois")
            cible[nom] = couleurs
    for table, quoi in ((pal.decor, "de décor"), (pal.persos, "de personnages")):
        manque = [i for i, p in enumerate(table) if p is None]
        if manque:
            raise ErreurDessin(f"{src.court} : palette(s) {quoi} {manque} absente(s) : il en faut {NB_PALETTES} "
                               f"(numéros 0 à {NB_PALETTES - 1})")
    noms = [p[0] for p in pal.persos]
    if len(set(noms)) != len(noms):
        raise ErreurDessin(f"{src.court} : deux palettes de personnages portent le même nom")
    return pal


# ------------------------------------------------------------- les planches
def charger_planche(chemin, racine=None):
    """Rend (colonnes, lignes, [tuiles]) ; une tuile = 8 lignes de 8 pixels (r, g, b).
    Les pixels transparents (alpha < 255) deviennent TRANSPARENT."""
    src = Source(chemin, racine)
    if not os.path.exists(chemin):
        raise ErreurDessin(f"{src.court} : image absente")
    try:
        img = Image.open(chemin).convert("RGBA")
    except Exception as e:                       # image illisible
        raise ErreurDessin(f"{src.court} : image illisible ({e})")
    w, h = img.size
    if w % 8 or h % 8 or w == 0 or h == 0:
        raise ErreurDessin(f"{src.court} : l'image fait {w}×{h} pixels ; "
                           "la largeur et la hauteur doivent être des multiples de 8")
    px = img.load()
    cols, lignes = w // 8, h // 8
    tuiles = []
    for ty in range(lignes):
        for tx in range(cols):
            t = []
            for y in range(8):
                row = []
                for x in range(8):
                    r, g, b, a = px[tx * 8 + x, ty * 8 + y]
                    row.append((r, g, b) if a == 255 else TRANSPARENT)
                t.append(tuple(row))
            tuiles.append(tuple(t))
    return cols, lignes, tuiles


def couleurs_tuile(t):
    """Couleurs opaques de la tuile, dans l'ordre de lecture."""
    vues = []
    for row in t:
        for p in row:
            if p != TRANSPARENT and p not in vues:
                vues.append(p)
    return vues


def tuile_vide(t):
    return all(p == TRANSPARENT for row in t for p in row)


def explique_couleurs(couleurs):
    return ", ".join(hexa(c) for c in couleurs)


# -------------------------------------------------------------------- zones
class Bloc:
    def __init__(self, lettre, nom, tuile, palette, collision, ligne):
        self.lettre, self.nom = lettre, nom
        self.tuile, self.palette, self.collision = tuile, palette, collision
        self.ligne = ligne
        self.tuile_video = None      # numero de la tuile en memoire video (rempli plus tard)


class Zone:
    def __init__(self):
        self.nom = None
        self.planche = None          # chemin de l'image
        self.accent = None           # nom de l'accent (palette 6)
        self.blocs = []
        self.cols = self.lignes = 0
        self.tuiles_planche = []     # toutes les tuiles de la planche (lecture ligne par ligne)
        self.tuiles_video = []       # motifs uniques (8 chaines de 8 chiffres), numeros = positions


def motif_indices(t, palette, transparent_possible):
    """Les 8 lignes de la tuile, un chiffre par pixel : numero dans la palette.
    Decor : 0 a 3. Personnage : 0 = transparent, 1 a 3 = couleurs de la palette."""
    if transparent_possible:
        return tuple("".join("0" if p == TRANSPARENT else str(palette.index(p) + 1) for p in row) for row in t)
    return tuple("".join(str(palette.index(p)) for p in row) for row in t)


ACCENTS_ECRAN_MAX = 15       # T58 : un ecran peut choisir parmi 15 accents (4 bits dans l'octet de zone)


def verifier_accent(mot, palettes, src, n):
    """T58 : le mot apres « accent » (fichier de zone ou d'ecran) doit etre le NOM d'un accent de
    palettes.txt. Un numero de palette est refuse avec la raison : seule la palette 6 change."""
    if mot.isdigit():
        p = int(mot)
        if p == PAL_INTERFACE:
            raise src.erreur(n, f"palette {p} : réservée à l'interface (boîte de dialogue, menus), "
                                f"un accent ne peut pas la prendre ; on écrit le NOM d'un accent")
        if p == PAL_ACCENT:
            raise src.erreur(n, f"« accent {p} » : on écrit le NOM de l'accent, pas le numéro de la palette "
                                f"(connus : {', '.join(sorted(palettes.accents))})")
        raise src.erreur(n, f"palette {p} : seule la palette {PAL_ACCENT} change selon l'écran ou la zone "
                            f"(connus : {', '.join(sorted(palettes.accents))})")
    if mot not in palettes.accents:
        raise src.erreur(n, f"accent « {mot} » inconnu dans palettes.txt "
                            f"(connus : {', '.join(sorted(palettes.accents))})")


def charger_zone(chemin_txt, palettes, racine=None):
    src = Source(chemin_txt, racine)
    z = Zone()
    dans_blocs = False
    for n, ligne in lignes_utiles(chemin_txt):
        if not dans_blocs:
            mots = ligne.split()
            mot = mots[0]
            if mot == "blocs":
                dans_blocs = True
            elif mot in ("zone", "planche", "accent"):
                if len(mots) != 2:
                    raise src.erreur(n, f"« {mot} » attend un seul mot")
                if mot == "zone":
                    z.nom = lire_nom(mots[1], src, n, "nom de zone")
                elif mot == "planche":
                    z.planche = os.path.join(os.path.dirname(chemin_txt), mots[1])
                else:
                    verifier_accent(mots[1], palettes, src, n)
                    z.accent = mots[1]
            else:
                raise src.erreur(n, f"« {mot} » inconnu avant la ligne « blocs » "
                                    "(zone, planche, accent, blocs)")
            continue
        mots = ligne.split()
        if len(mots) != 5:
            raise src.erreur(n, "un bloc s'écrit : lettre nom tuile palette collision "
                                f"(5 mots, il y en a {len(mots)})")
        lettre, nom, tuile, pal, coll = mots
        if len(lettre) != 1:
            raise src.erreur(n, f"la lettre du bloc doit tenir en un seul caractère (« {lettre} »)")
        lire_nom(nom, src, n, "nom de bloc")
        tuile = lire_entier(tuile, src, n, "numéro de tuile")
        pal = lire_entier(pal, src, n, "numéro de palette", 0, NB_PALETTES - 1)
        if coll not in TYPES:
            raise src.erreur(n, f"type de collision « {coll} » inconnu ({', '.join(TYPES)})")
        for b in z.blocs:
            if b.lettre == lettre:
                raise src.erreur(n, f"la lettre « {lettre} » est déjà celle du bloc « {b.nom} » (ligne {b.ligne})")
            if b.nom == nom:
                raise src.erreur(n, f"le nom « {nom} » est déjà celui du bloc de la ligne {b.ligne}")
        z.blocs.append(Bloc(lettre, nom, tuile, pal, coll, n))
    if z.nom is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « zone <nom> »")
    if z.planche is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « planche <fichier.png> »")
    if z.accent is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « accent <nom> » (palette de décor {PAL_ACCENT})")
    if not dans_blocs or not z.blocs:
        raise ErreurDessin(f"{src.court} : la zone n'a aucun bloc (ligne « blocs » puis un bloc par ligne)")
    if len(z.blocs) > BLOCS_MAX:
        raise ErreurDessin(f"{src.court} : zone « {z.nom} » : {len(z.blocs)} blocs ({BLOCS_MAX} au plus)")

    # la planche : couleurs de chaque tuile, nombre de tuiles
    planche = Source(z.planche, racine)
    z.cols, z.lignes, z.tuiles_planche = charger_planche(z.planche, racine)
    nb = 0
    for i, t in enumerate(z.tuiles_planche):
        if tuile_vide(t):
            continue
        nb += 1
        if any(p == TRANSPARENT for row in t for p in row):
            raise ErreurDessin(f"{planche.court} : tuile n°{i} : elle contient du transparent ({hexa(TRANSPARENT)}) ; "
                               "le décor est toujours plein (le transparent sert aux cases vides et aux personnages)")
        cs = couleurs_tuile(t)
        if len(cs) > 4:
            raise ErreurDessin(f"{planche.court} : tuile n°{i} (colonne {i % z.cols}, ligne {i // z.cols}) : "
                               f"{len(cs)} couleurs ({explique_couleurs(cs)}) ; une tuile de décor en a 4 au plus")
    if nb > TUILES_MAX:
        raise ErreurDessin(f"{planche.court} : zone « {z.nom} » : {nb} tuiles dessinées ; "
                           f"une zone en a {TUILES_MAX} au plus (mémoire vidéo)")

    # les blocs : tuile qui existe, palette permise, couleurs dans la palette
    couleurs_palette = {}
    for p in range(NB_PALETTES):
        if p == PAL_ACCENT:
            couleurs_palette[p] = palettes.accents[z.accent]
        else:
            couleurs_palette[p] = palettes.decor[p][1]
    for b in z.blocs:
        if b.tuile >= len(z.tuiles_planche):
            raise src.erreur(b.ligne, f"le bloc « {b.nom} » cite la tuile n°{b.tuile}, qui n'existe pas "
                                      f"(la planche en a {len(z.tuiles_planche)}, numérotées de 0 à "
                                      f"{len(z.tuiles_planche) - 1})")
        t = z.tuiles_planche[b.tuile]
        if tuile_vide(t):
            raise src.erreur(b.ligne, f"le bloc « {b.nom} » cite la tuile n°{b.tuile}, qui est une case vide "
                                      "de la planche")
        if b.palette == PAL_INTERFACE:
            raise src.erreur(b.ligne, f"le bloc « {b.nom} » utilise la palette {PAL_INTERFACE}, "
                                      "réservée à l'interface (boîte de dialogue, menus)")
        pal = couleurs_palette[b.palette]
        nom_pal = palettes.decor[b.palette][0] if b.palette != PAL_ACCENT else f"accent {z.accent}"
        absentes = [c for c in couleurs_tuile(t) if c not in pal]
        if absentes:
            raise src.erreur(b.ligne, f"le bloc « {b.nom} » (tuile n°{b.tuile}) utilise {explique_couleurs(absentes)}, "
                                      f"couleur absente de la palette {b.palette} « {nom_pal} » "
                                      f"({explique_couleurs(pal)})")
    # les motifs reellement envoyes a la console (palette appliquee)
    for b in z.blocs:
        m = motif_indices(z.tuiles_planche[b.tuile], couleurs_palette[b.palette], False)
        if m not in z.tuiles_video:
            z.tuiles_video.append(m)
        b.tuile_video = z.tuiles_video.index(m)
    if len(z.tuiles_video) > TUILES_MAX:
        raise ErreurDessin(f"{src.court} : zone « {z.nom} » : {len(z.tuiles_video)} tuiles en mémoire vidéo une fois "
                           f"les palettes appliquées ; une zone en a {TUILES_MAX} au plus")
    return z


# ------------------------------------------------------------ personnages
class Perso:
    def __init__(self):
        self.nom = None
        self.code = None
        self.planche = None
        self.remplace = {}       # emplacement de palette -> nom de palette de rechange
        self.jeu = "base"        # T13 : « jeu » de tuiles charge ensemble ; « base » = toujours en memoire
        self.heros = False       # T30 : un des heros jouables ; ses tuiles se chargent a HEROS_TUILE
        self.symetrie = False    # T13 : un morceau retourne d'un autre est range une seule fois (poses seulement)
        self.grille = []         # lignes de noms de palettes ('-' = pas de morceau)
        self.cols = self.lignes = 0
        self.morceaux = {}       # (ligne, colonne) -> (numero de tuile, emplacement de palette)
        self.poses_decl = {}     # (direction, image) -> (ligne du fichier, ("bloc", l, c) ou ("miroir", d, i))
        self.nb_images = 0       # 0 = pas de poses ; sinon images par direction
        self.implicite = False   # T12 : poses fabriquees d'office (une image, meme dessin dans les 4 directions)
        self.poses = {}          # (direction, image) -> 4 x (numero de tuile, attribut), rempli par Persos


def lire_pose(mots, p, src, n):
    """Ligne « pose <direction> <image> <ligne> <colonne> » : la pose est le bloc de 2x2 morceaux
    dont le coin haut-gauche est le morceau (ligne, colonne) de la planche.
    Ou « pose <direction> <image> miroir <direction> <image> » : le retournement horizontal
    d'une autre pose (fait par la console, rien a dessiner)."""
    if len(mots) not in (5, 6):
        raise src.erreur(n, "« pose » s'écrit : pose <direction> <image> <ligne> <colonne>  "
                            "ou  pose <direction> <image> miroir <direction> <image>")

    def direction(t):
        if t not in DIRECTIONS:
            raise src.erreur(n, f"direction « {t} » inconnue ({', '.join(DIRECTIONS)})")
        return t

    cle = (direction(mots[1]), lire_entier(mots[2], src, n, "numéro d'image", 0, IMAGES_MAX - 1))
    if cle in p.poses_decl:
        raise src.erreur(n, f"la pose {cle[0]} {cle[1]} est déjà décrite (ligne {p.poses_decl[cle][0]})")
    if mots[3] == "miroir":
        if len(mots) != 6:
            raise src.erreur(n, "« miroir » s'écrit : pose <direction> <image> miroir <direction> <image>")
        modele = (direction(mots[4]), lire_entier(mots[5], src, n, "numéro d'image", 0, IMAGES_MAX - 1))
        p.poses_decl[cle] = (n, ("miroir",) + modele)
    else:
        if len(mots) != 5:
            raise src.erreur(n, "« pose » s'écrit : pose <direction> <image> <ligne> <colonne>")
        p.poses_decl[cle] = (n, ("bloc", lire_entier(mots[3], src, n, "ligne de morceaux"),
                                 lire_entier(mots[4], src, n, "colonne de morceaux")))


def verifier_poses(p, src):
    """Les poses sont-elles completes et possibles ? Fixe p.nb_images.
    T12 : un personnage de 2x2 morceaux sans aucune ligne « pose » (l'habitant) a d'office une seule image
    par direction, la meme dans les 4 : il passe ainsi par la meme routine d'affichage que le heros."""
    if not p.poses_decl:
        if p.cols == 2 and p.lignes == 2:
            for d in DIRECTIONS:
                p.poses_decl[(d, 0)] = (0, ("bloc", 0, 0))
            p.implicite = True
        else:
            return
    p.nb_images = max(i for _, i in p.poses_decl) + 1
    for d in DIRECTIONS:
        for i in range(p.nb_images):
            if (d, i) not in p.poses_decl:
                raise ErreurDessin(f"{src.court} : il manque la pose « pose {d} {i} ... » : un personnage à poses "
                                   f"en a une par direction ({', '.join(DIRECTIONS)}) et par image "
                                   f"(0 à {p.nb_images - 1})")
    for (d, i), (n, desc) in p.poses_decl.items():
        if desc[0] == "bloc":
            _, l, c = desc
            if l + 1 >= p.lignes or c + 1 >= p.cols:
                raise src.erreur(n, f"la pose {d} {i} : le bloc de 2×2 morceaux en ligne {l}, colonne {c} sort de "
                                    f"l'image ({p.cols} colonnes × {p.lignes} lignes de morceaux)")
        else:
            modele = (desc[1], desc[2])
            if modele not in p.poses_decl:
                raise src.erreur(n, f"la pose {d} {i} est le miroir de « {modele[0]} {modele[1]} », qui n'existe pas")
            if p.poses_decl[modele][1][0] == "miroir":
                raise src.erreur(n, f"la pose {d} {i} est le miroir d'un miroir : copier plutôt la pose d'origine")


def charger_perso(chemin_txt, palettes, racine=None):
    src = Source(chemin_txt, racine)
    p = Perso()
    dans_grille = False
    for n, ligne in lignes_utiles(chemin_txt):
        mots = ligne.split()
        if dans_grille:
            p.grille.append((n, mots))
            continue
        mot = mots[0]
        if mot == "grille":
            dans_grille = True
        elif mot in ("perso", "code", "planche", "jeu", "symetrie", "heros"):
            if len(mots) != 2:
                raise src.erreur(n, f"« {mot} » attend un seul mot")
            if mot == "heros":
                if mots[1] not in ("oui", "non"):
                    raise src.erreur(n, "« heros » s'écrit : heros oui  (ou non)")
                p.heros = mots[1] == "oui"
            elif mot == "jeu":
                p.jeu = lire_nom(mots[1], src, n, "nom de jeu de tuiles")
            elif mot == "symetrie":
                if mots[1] not in ("oui", "non"):
                    raise src.erreur(n, "« symetrie » s'écrit : symetrie oui  (ou non)")
                p.symetrie = mots[1] == "oui"
            elif mot == "perso":
                p.nom = lire_nom(mots[1], src, n, "nom de personnage")
            elif mot == "code":
                if not re.fullmatch(r"[A-Z][A-Z0-9]*", mots[1]):
                    raise src.erreur(n, f"code « {mots[1]} » : majuscules et chiffres seulement (GEND, HAB...)")
                p.code = mots[1]
            else:
                p.planche = os.path.join(os.path.dirname(chemin_txt), mots[1])
        elif mot == "pose":
            lire_pose(mots, p, src, n)
        elif mot == "remplace":
            if len(mots) != 3:
                raise src.erreur(n, "« remplace » s'écrit : remplace <emplacement 0 à 7> <palette de rechange>")
            slot = lire_entier(mots[1], src, n, "emplacement de palette de personnage", 0, NB_PALETTES - 1)
            if mots[2] not in palettes.rechange:
                raise src.erreur(n, f"palette de rechange « {mots[2]} » inconnue dans palettes.txt "
                                    f"(connues : {', '.join(sorted(palettes.rechange))})")
            if slot in p.remplace:
                raise src.erreur(n, f"l'emplacement {slot} est déjà remplacé")
            p.remplace[slot] = mots[2]
        else:
            raise src.erreur(n, f"« {mot} » inconnu avant la ligne « grille » (perso, code, planche, jeu, heros, "
                                "symetrie, remplace, pose, grille)")
    for quoi, v in (("perso <nom>", p.nom), ("code <MAJUSCULES>", p.code), ("planche <fichier.png>", p.planche)):
        if v is None:
            raise ErreurDessin(f"{src.court} : il manque la ligne « {quoi} »")
    if not p.grille:
        raise ErreurDessin(f"{src.court} : il manque la ligne « grille » puis une ligne de palettes par ligne de morceaux")

    planche = Source(p.planche, racine)
    p.cols, p.lignes, tuiles = charger_planche(p.planche, racine)
    if len(p.grille) != p.lignes or any(len(mots) != p.cols for _, mots in p.grille):
        raise ErreurDessin(f"{src.court} : la grille de palettes ne correspond pas à l'image {planche.court} "
                           f"({p.cols} colonnes × {p.lignes} lignes de morceaux de 8×8)")
    # emplacement de chaque nom de palette
    emplacement = {}
    for i, (nom, _) in enumerate(palettes.persos):
        emplacement[nom] = i
    couleurs_slot = {i: palettes.persos[i][1] for i in range(NB_PALETTES)}
    for slot, nom in p.remplace.items():
        emplacement[nom] = slot
        couleurs_slot[slot] = palettes.rechange[nom]
    for r in range(p.lignes):
        n, mots = p.grille[r]
        for c in range(p.cols):
            t = tuiles[r * p.cols + c]
            nom_pal = mots[c]
            lieu = f"morceau ligne {r}, colonne {c} de {planche.court}"
            if tuile_vide(t):
                if nom_pal != "-":
                    raise src.erreur(n, f"{lieu} est vide : écrire « - » à sa place dans la grille")
                continue
            cs = couleurs_tuile(t)
            if len(cs) > 3:
                raise ErreurDessin(f"{planche.court} : {lieu} : {len(cs)} couleurs ({explique_couleurs(cs)}) ; "
                                   "un personnage en a 3 au plus, plus le transparent")
            if nom_pal == "-":
                raise src.erreur(n, f"{lieu} n'est pas vide : il faut le nom de sa palette")
            if nom_pal not in emplacement:
                raise src.erreur(n, f"palette « {nom_pal} » inconnue (rôles de palettes.txt ou palette de "
                                    "rechange déclarée par « remplace »)")
            slot = emplacement[nom_pal]
            pal = couleurs_slot[slot]
            absentes = [x for x in cs if x not in pal]
            if absentes:
                raise ErreurDessin(f"{planche.court} : {lieu} : {explique_couleurs(absentes)} est absente de la palette "
                                   f"« {nom_pal} » ({explique_couleurs(pal)})")
            p.morceaux[(r, c)] = (motif_indices(t, pal, True), slot)
    verifier_poses(p, src)
    if p.heros:
        if p.jeu != "base":
            raise ErreurDessin(f"{src.court} : « heros oui » et « jeu {p.jeu} » ne vont pas ensemble : les tuiles "
                               "d'un héros se chargent avec le héros, pas avec l'écran")
        if not p.nb_images or p.implicite:
            raise ErreurDessin(f"{src.court} : un héros se tourne et marche : il lui faut ses lignes « pose » "
                               f"(une par direction {', '.join(DIRECTIONS)} et par image)")
    return p


class Persos:
    """Tous les personnages ensemble : tuiles uniques et palettes d'objets.

    T13 : un personnage peut declarer « jeu <nom> ». Les tuiles du jeu « base » (celui par defaut)
    sont toujours en memoire video, a partir de PERSOS_PREMIERE_TUILE. Celles d'un autre jeu
    sont numerotees a la suite de la base et se CHARGENT PAR ECRAN : deux jeux differents se
    recouvrent et ne doivent pas etre charges ensemble. Chaque jeu, avec la base, tient dans
    PERSOS_TUILES_MAX tuiles.

    T30 : un personnage peut declarer « heros oui ». Les quatre heros jouables se RECOUVRENT tous a
    HEROS_TUILE (juste apres la base) : on ne charge que celui qu'on joue (src/heros.asm). Les jeux
    d'ecran viennent apres eux, a JEUX_TUILE. Les trois etages ensemble tiennent dans PERSOS_TUILES_MAX."""

    def __init__(self, liste, palettes):
        self.liste = liste
        self.tuiles = []                     # motifs uniques du jeu « base »
        self.heros = {}                      # T30 : nom de heros -> motifs uniques (tous a HEROS_TUILE)
        self.heros_tuile = PERSOS_PREMIERE_TUILE   # fixe quand la base est finie
        self.jeux_tuile = PERSOS_PREMIERE_TUILE    # fixe quand les heros sont finis
        self.jeux = {}                       # nom de jeu -> motifs uniques (hors base)
        self.numeros = {}                    # (perso, ligne, colonne) -> (numero de tuile video, attribut)
        self.palettes = [list(palettes.persos[i][1]) for i in range(NB_PALETTES)]
        self.roles = [list(palettes.persos[i][1]) for i in range(NB_PALETTES)]   # sans les palettes de rechange
        self.rechange = palettes.rechange
        pris = {}                            # emplacement -> (nom de la palette, perso)
        for p in liste:
            for slot, nom in p.remplace.items():
                if slot in pris and pris[slot][0] != nom:
                    raise ErreurDessin(f"emplacement de palette de personnage n°{slot} : « {pris[slot][0]} » "
                                       f"({pris[slot][1]}) et « {nom} » ({p.nom}) se le disputent")
                pris[slot] = (nom, p.nom)
                self.palettes[slot] = list(palettes.rechange[nom])
        # trois etages, dans l'ordre : la base, puis les heros (ils se recouvrent), puis les jeux d'ecran
        etages = ([p for p in liste if p.jeu == "base" and not p.heros],
                  [p for p in liste if p.heros],
                  [p for p in liste if p.jeu != "base"])
        for i, etage in enumerate(etages):
            if i == 1:
                self.heros_tuile = PERSOS_PREMIERE_TUILE + len(self.tuiles)
            if i == 2:
                self.jeux_tuile = self.heros_tuile + max([len(m) for m in self.heros.values()] or [0])
            for p in etage:
                self.placer(p)
            for p in etage:
                self.construire_poses(p)
        assert self.heros_tuile == PERSOS_PREMIERE_TUILE + len(self.tuiles), "la base a grandi apres les héros"
        # les trois etages ensemble (base + le plus gros heros + le plus gros jeu d'ecran) tiennent dans 64 tuiles
        gros_heros = max(self.heros, key=lambda n: len(self.heros[n]), default=None)
        place_heros = len(self.heros[gros_heros]) if gros_heros else 0
        if len(self.tuiles) + place_heros > PERSOS_TUILES_MAX:
            if len(self.tuiles) >= place_heros:
                raise ErreurDessin(f"personnages : {len(self.tuiles)} tuiles dans le jeu « base », plus {place_heros} "
                                   f"pour le héros le plus gros ; il n'y a de la place que pour {PERSOS_TUILES_MAX} "
                                   f"(numéros {PERSOS_PREMIERE_TUILE} à 255)")
            raise ErreurDessin(f"héros « {gros_heros} » : {place_heros} tuiles, plus {len(self.tuiles)} du jeu "
                               f"« base » ; il n'y a de la place que pour {PERSOS_TUILES_MAX} "
                               f"(numéros {PERSOS_PREMIERE_TUILE} à 255)")
        for nom, motifs in self.jeux.items():
            total = len(self.tuiles) + place_heros + len(motifs)
            if total > PERSOS_TUILES_MAX:
                raise ErreurDessin(f"jeu de personnages « {nom} » : {len(motifs)} tuiles, plus {len(self.tuiles)} de la "
                                   f"base et {place_heros} de héros = {total} ; il n'y a de la place que pour "
                                   f"{PERSOS_TUILES_MAX} (numéros {PERSOS_PREMIERE_TUILE} à 255)")

    def pool(self, p):
        """(liste de motifs, numero de la premiere tuile) de l'etage de p : base, heros ou jeu d'ecran."""
        if p.heros:
            return self.heros.setdefault(p.nom, []), self.heros_tuile
        if p.jeu == "base":
            return self.tuiles, PERSOS_PREMIERE_TUILE
        return self.jeux.setdefault(p.jeu, []), self.jeux_tuile

    def placer(self, p):
        motifs, debut = self.pool(p)
        for (r, c), (motif, slot) in sorted(p.morceaux.items()):
            attr = slot
            if motif not in motifs:
                miroir = tuple(ligne[::-1] for ligne in motif)
                if p.symetrie and miroir in motifs:      # le morceau est le retourne d'un autre
                    motif, attr = miroir, slot | ATTR_MIROIR
                else:
                    motifs.append(motif)
            self.numeros[(p.nom, r, c)] = (debut + motifs.index(motif), attr)

    def palette_de(self, p, slot):
        """Les 3 couleurs que prend l'emplacement de palette « slot » pour le personnage p
        (la palette de son role, ou celle de rechange qu'il declare par « remplace »)."""
        return self.rechange[p.remplace[slot]] if slot in p.remplace else self.roles[slot]

    def motif(self, p, tuile):
        motifs, debut = self.pool(p)
        return motifs[tuile - debut]

    def morceau(self, p, r, c):
        """(numero de tuile video, attribut) d'un morceau ; un morceau vide
        devient une tuile transparente (ajoutee une fois pour tout le jeu)."""
        if (p.nom, r, c) in self.numeros:
            return self.numeros[(p.nom, r, c)]
        motifs, debut = self.pool(p)
        vide = tuple("0" * 8 for _ in range(8))
        if vide not in motifs:
            motifs.append(vide)
        return debut + motifs.index(vide), 0

    def construire_poses(self, p):
        """p.poses[(direction, image)] = 4 x (tuile, attribut), dans l'ordre haut-gauche,
        haut-droite, bas-gauche, bas-droite. Un miroir echange gauche et droite
        et inverse le bit de retournement."""
        for (d, i), (_, desc) in p.poses_decl.items():
            if desc[0] == "bloc":
                _, l, c = desc
                p.poses[(d, i)] = [self.morceau(p, l + dl, c + dc) for dl in (0, 1) for dc in (0, 1)]
        for (d, i), (_, desc) in p.poses_decl.items():
            if desc[0] == "miroir":
                m = p.poses[(desc[1], desc[2])]
                p.poses[(d, i)] = [(m[1][0], m[1][1] ^ ATTR_MIROIR), (m[0][0], m[0][1] ^ ATTR_MIROIR),
                                   (m[3][0], m[3][1] ^ ATTR_MIROIR), (m[2][0], m[2][1] ^ ATTR_MIROIR)]


# ---------------------------------------------------------------- chargement
def charger_tout(donnees):
    """Lit tout donnees/ et rend (palettes, {nom de zone: Zone}, Persos)."""
    racine = os.path.dirname(os.path.abspath(donnees))
    chemin_pal = os.path.join(donnees, "palettes.txt")
    if not os.path.exists(chemin_pal):
        raise ErreurDessin(f"{os.path.relpath(chemin_pal, racine)} : fichier absent")
    palettes = charger_palettes(chemin_pal, racine)
    zones = {}
    dossier = os.path.join(donnees, "tuiles")
    for f in sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []:
        if f.endswith(".txt"):
            z = charger_zone(os.path.join(dossier, f), palettes, racine)
            if z.nom in zones:
                raise ErreurDessin(f"la zone « {z.nom} » est décrite deux fois")
            zones[z.nom] = z
    liste = []
    dossier = os.path.join(donnees, "persos")
    for f in sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []:
        if f.endswith(".txt"):
            liste.append(charger_perso(os.path.join(dossier, f), palettes, racine))
    codes = [p.code for p in liste]
    if len(set(codes)) != len(codes):
        raise ErreurDessin("deux personnages ont le même code")
    return palettes, zones, Persos(liste, palettes)


# --------------------------------------------------------------- assembleur
ENTETE = ("; Fichier fabrique par tools/dessins.py - ne pas modifier a la main.\n"
          "; Chaque chiffre est un pixel : numero de couleur dans la palette.\n")


def motif_asm(i, motif):
    return [f"; tuile {i}"] + [f"    dw `{row}" for row in motif]


# T75 : la zone « coffre » n'est jamais chargee par ChargerEcran : src/coffre.asm lit ses blocs par leur nom (CoffreBloc), depuis
# la banque BANQUE_COFFRES ou il vit lui-meme. Ses blocs y sont donc, et non pas dans la banque de ses tuiles.
ZONES_BLOCS_A_PART = ("coffre",)


def zones_a_blocs_en_banque(zones):
    return [nom for nom in sorted(zones) if nom not in ZONES_BLOCS_A_PART]


def asm_constantes(zones):
    o = [ENTETE, "; types de collision d'un bloc"]
    for nom, v in TYPES.items():
        o.append(f"DEF TYPE_{nom.upper()} EQU {v}")
    o += ["", "; les tuiles de zone vont de 0 a 191 en memoire video ; celles des personnages suivent",
          f"DEF ZONE_TUILES_MAX EQU {TUILES_MAX}",
          f"DEF PERSOS_PREMIERE_TUILE EQU {PERSOS_PREMIERE_TUILE}", "",
          "; T23 : les banques des tuiles (police et personnages ; premiere et derniere banque des zones)",
          f"DEF BANQUE_TUILES_FIXES EQU {BANQUE_TUILES_FIXES}",
          f"DEF BANQUE_ZONES_PREMIERE EQU {BANQUE_ZONES_PREMIERE}",
          f"DEF BANQUE_ZONES_DERNIERE EQU {BANQUE_ZONES_DERNIERE}", "",
          "; T75 : la table des blocs d'une zone vit dans la banque de ses tuiles ; ChargerEcran (src/ecran.asm) en recopie",
          "; ZONES_BLOCS_MAX octets (la plus grande table, 3 octets par bloc) dans wBlocsCopie, en memoire vive.",
          f"DEF ZONES_BLOCS_MAX EQU {max([3 * len(zones[n].blocs) for n in zones_a_blocs_en_banque(zones)] or [3])}", ""]
    return "\n".join(o)


def banques_des_zones(zones):
    """{nom de zone: banque} : les zones, dans l'ordre alphabetique (celui de TableZones), rangees l'une apres
    l'autre dans les banques BANQUE_ZONES_PREMIERE a BANQUE_ZONES_DERNIERE. Une zone n'est jamais coupee."""
    banque, reste, out = BANQUE_ZONES_PREMIERE, BANQUE_TAILLE, {}
    for nom in sorted(zones):
        taille = 16 * len(zones[nom].tuiles_video) + (0 if nom in ZONES_BLOCS_A_PART else 3 * len(zones[nom].blocs))  # T75 : + ses blocs
        if taille > reste:
            banque, reste = banque + 1, BANQUE_TAILLE
        if banque > BANQUE_ZONES_DERNIERE:
            raise ErreurDessin(f"les tuiles des zones ne tiennent pas dans les banques {BANQUE_ZONES_PREMIERE} a "
                               f"{BANQUE_ZONES_DERNIERE} (la zone « {nom} » est la derniere qui ne rentre plus)")
        out[nom] = banque
        reste -= taille
    return out


def asm_zone(z, banque):
    nom, maj, cap = z.nom, z.nom.upper(), z.nom.capitalize()
    o = [ENTETE, f"; Zone {nom} : {len(z.tuiles_video)} tuiles, {len(z.blocs)} blocs.", "",
         f"DEF ZONE_{maj}_NB_TUILES EQU {len(z.tuiles_video)}",
         f"DEF ZONE_{maj}_NB_BLOCS EQU {len(z.blocs)}"]
    for i, b in enumerate(z.blocs):
        o.append(f"DEF BLOC_{b.nom.upper()} EQU {i}")
    lignes_blocs = [f"    db {b.tuile_video}, {b.palette}, TYPE_{b.collision.upper()}   ; {i} '{b.lettre}' {b.nom}"
                    for i, b in enumerate(z.blocs)]
    if nom in ZONES_BLOCS_A_PART:
        o += ["", f"; T23 : les dessins sont en banque {banque} (copies une fois en memoire video) ;",
              "; T75 : les blocs sont en banque BANQUE_COFFRES, avec le code de CoffreBloc (src/coffre.asm), qui les lit par leur nom.",
              f'SECTION "Zone{cap}", ROMX, BANK[{banque}]', "", f"Tuiles_{cap}:"]
        for i, m in enumerate(z.tuiles_video):
            o += motif_asm(i, m)
        o += [f"Tuiles_{cap}Fin:", "", f'SECTION "Blocs{cap}", ROMX, BANK[BANQUE_COFFRES]', "",
              "; table des blocs de la zone : numero de tuile, palette, type de collision (3 octets chacun)",
              f"Blocs_{cap}:"] + lignes_blocs + [f"Blocs_{cap}Fin:", ""]
        return "\n".join(o)
    # T75 : les blocs d'abord, puis les tuiles, dans la MEME section de banque : ChargerEcran recopie ZONES_BLOCS_MAX octets
    # depuis Blocs_<Zone> (la table la plus courte en lit un peu plus que la sienne : ce sont les premieres tuiles).
    o += ["", f"; T23 : les dessins sont en banque {banque} (copies une fois en memoire video) ;",
          "; T75 : les blocs sont dans la meme banque, juste avant les tuiles ; le moteur les recopie en memoire vive.",
          f'SECTION "Zone{cap}", ROMX, BANK[{banque}]', "",
          "; table des blocs de la zone : numero de tuile, palette, type de collision (3 octets chacun)",
          f"Blocs_{cap}:"] + lignes_blocs + [f"Blocs_{cap}Fin:", "", f"Tuiles_{cap}:"]
    for i, m in enumerate(z.tuiles_video):
        o += motif_asm(i, m)
    o += [f"Tuiles_{cap}Fin:", "", f"ASSERT Tuiles_{cap}Fin - Blocs_{cap} >= ZONES_BLOCS_MAX", ""]
    return "\n".join(o)


def asm_persos(pe):
    o = [ENTETE, f"; Personnages : {len(pe.tuiles)} tuiles de base (a partir de la tuile {PERSOS_PREMIERE_TUILE}), "
         f"les heros a partir de {pe.heros_tuile}, les jeux d'ecran a partir de {pe.jeux_tuile}.", ""]
    for p in pe.liste:
        for (r, c) in sorted(p.morceaux):
            n, slot = pe.numeros[(p.nom, r, c)]
            o.append(f"DEF {p.code}_T{r}{c} EQU {n}")
            o.append(f"DEF {p.code}_P{r}{c} EQU {slot}")
    for p in pe.liste:
        if p.nb_images:
            o.append(f"DEF {p.code}_NB_IMAGES EQU {p.nb_images}   ; images par direction (0 = immobile)")
    o += ["", f"; T23 : les dessins sont en banque BANQUE_TUILES_FIXES (copies en memoire video, jamais lus ensuite).",
          "; Toutes les tuiles de cette section sont dans la meme banque : BANK(Tuiles_Persos) vaut pour les jeux aussi.",
          f'SECTION "TuilesPersos", ROMX, BANK[{BANQUE_TUILES_FIXES}]', "", "Tuiles_Persos:"]
    for i, m in enumerate(pe.tuiles):
        o += motif_asm(i, m)
    o += ["Tuiles_PersosFin:", ""]
    # T30 : les heros jouables. Tous commencent a la MEME tuile : on ne charge que celui qu'on joue
    # (src/heros.asm, TableTuilesHeros, qui les range dans l'ordre des constantes HEROS_...).
    o += [f"; Heros jouables : chacun a charger a la tuile {pe.heros_tuile} (ils se recouvrent).",
          f"DEF HEROS_TUILE EQU {pe.heros_tuile}",
          f"DEF HEROS_NB_TUILES_MAX EQU {max([len(m) for m in pe.heros.values()] or [0])}"]
    for p in pe.liste:
        if p.heros:
            o.append(f"DEF {p.code}_NB_TUILES EQU {len(pe.heros[p.nom])}")
    o.append("")
    for p in pe.liste:
        if not p.heros:
            continue
        motifs = pe.heros[p.nom]
        o += [f"; Heros « {p.nom} » : {len(motifs)} tuiles.", f"EXPORT Tuiles_Heros_{p.nom}, Tuiles_Heros_{p.nom}Fin",
              f"Tuiles_Heros_{p.nom}:"]
        for i, m in enumerate(motifs):
            o += motif_asm(i, m)
        o += [f"Tuiles_Heros_{p.nom}Fin:", ""]
    for nom, motifs in pe.jeux.items():
        n = nom.upper()
        o += [f"; Jeu de personnages « {nom} » : {len(motifs)} tuiles, a charger a la tuile {pe.jeux_tuile}",
              "; (apres celles de la base et la place des heros) quand l'ecran en a besoin. Deux jeux se recouvrent.",
              f"DEF JEU_{n}_TUILE EQU {pe.jeux_tuile}",
              f"DEF JEU_{n}_NB EQU {len(motifs)}", f"Tuiles_Jeu_{nom}:"]
        for i, m in enumerate(motifs):
            o += motif_asm(i, m)
        o += [f"Tuiles_Jeu_{nom}Fin:", ""]
    # T22 : de quoi charger le jeu d'un ecran (src/jeux_persos.asm). Les jeux sont numerotes a partir de 1 dans
    # l'ordre ou ils sont declares ; 0 = personnage de la base (toujours en memoire video).
    numero_jeu = {nom: i + 1 for i, nom in enumerate(pe.jeux)}
    o += ['SECTION "DessinsPersos", ROM0', "",
          "; T22 : les jeux de personnages, pour les charger ecran par ecran. Tous commencent a la meme tuile.",
          f"DEF JEUX_TUILE EQU {pe.jeux_tuile}",
          f"DEF NB_JEUX EQU {len(pe.jeux)}",
          "; TableJeux : 4 octets par jeu (jeu 1 en premier) : adresse des tuiles (dw), taille en octets (dw).",
          "EXPORT TableJeux, TablePersoJeu", "TableJeux:"]
    for nom in pe.jeux:
        o.append(f"    dw Tuiles_Jeu_{nom}, Tuiles_Jeu_{nom}Fin - Tuiles_Jeu_{nom}   ; jeu {numero_jeu[nom]} : {nom}")
    o += ["", "; TablePersoJeu : un octet par personnage (ordre des numeros P_<NOM>) : son jeu (1, 2...) ou 0 = la base.",
          "TablePersoJeu:"]
    for p in pe.liste:
        quoi = " (heros : ses tuiles se chargent avec le heros)" if p.heros else ""
        o.append(f"    db {0 if p.jeu == 'base' else numero_jeu[p.jeu]}   ; {p.nom}{quoi}")
    o.append("")
    for p in pe.liste:
        if not p.nb_images:
            continue
        o += [f"; Poses de {p.nom} : une ligne de 8 octets par pose, dans l'ordre des numeros",
              f"; (direction x {p.nb_images} + image) ; directions : {', '.join(DIRECTIONS)} (DIR_... de materiel.inc).",
              "; Les 4 morceaux : haut-gauche, haut-droite, bas-gauche, bas-droite, chacun = tuile, attribut",
              "; (palette + bit 5 = retourne). A copier tel quel dans la table des personnages.",
              f"{p.code}_POSES:"]
        for d in DIRECTIONS:
            for i in range(p.nb_images):
                ent = ", ".join(f"{t}, ${a:02X}" for t, a in p.poses[(d, i)])
                o.append(f"    db {ent}   ; {d} {i}")
        o += [f"{p.code}_POSESFin:", ""]
    # T12 : la table des poses, indexee par le numero de personnage (P_<NOM>, meme ordre que les fichiers).
    o += ["; Table des poses : PERSO_POSES_TAILLE octets par personnage, dans l'ordre des numeros P_<NOM> :",
          "; adresse de la table de poses (dw), nombre d'images par direction (db), un octet reserve.",
          "; Adresse 0 et 0 image : pas de poses (la voiture), le personnage se dessine par ses morceaux fixes.",
          "DEF PERSO_POSES_TAILLE EQU 4", "EXPORT TablePoses", "TablePoses:"]
    for p in pe.liste:
        if p.nb_images:
            o.append(f"    dw {p.code}_POSES\n    db {p.code}_NB_IMAGES, 0   ; {p.nom}")
        else:
            o.append(f"    dw 0\n    db 0, 0   ; {p.nom} : sans poses")
    o.append("")
    return "\n".join(o)


def couleurs_bg(palettes, zone, accent=None):
    """Les 8 palettes de decor d'une zone : 6 = accent de la zone, ou `accent` (nom) si un ecran en choisit un (T58)."""
    out = []
    for i in range(NB_PALETTES):
        out.append(palettes.accents[accent or zone.accent] if i == PAL_ACCENT else palettes.decor[i][1])
    return out


def asm_palettes(nom, pals, transparent):
    """8 lignes de 4 couleurs 15 bits. Personnages : la couleur 0 (transparente) vaut $0000."""
    o = [f"{nom}:"]
    for p in pals:
        cols = ([None] if transparent else []) + list(p)
        vals = [0 if c is None else rgb555(c) for c in cols]
        o.append("    dw " + ",".join(f"${v:04X}" for v in vals))
    return o


# ---------------------------------------------------------- image de controle
def rgb_console(c):
    """La couleur telle que la console la montre (5 bits par composante)."""
    return tuple(((v >> 3) << 3) | (v >> 5) for v in c)


def planche_controle(zone, palettes, echelle=5):
    """Image de la planche de la zone, palettes appliquees, agrandie.
    Sous chaque tuile : son numero, la palette et la lettre du premier bloc qui
    l'utilise. Une tuile qu'aucun bloc n'utilise est barree de rouge.
    En bas : les 8 palettes de decor de la zone."""
    police = ImageFont.load_default(size=11)
    pals = couleurs_bg(palettes, zone)
    premier = {}
    for b in zone.blocs:
        premier.setdefault(b.tuile, b)
    cote, bande, marge = 8 * echelle, 16, 6
    cell_w, cell_h = max(cote, 62) + marge, cote + bande + marge
    haut_pal = 2 * 38 + 8
    largeur = max(zone.cols * cell_w, 4 * 150) + marge
    img = Image.new("RGB", (largeur, zone.lignes * cell_h + haut_pal + marge), (0x20, 0x20, 0x28))
    d = ImageDraw.Draw(img)
    for i, t in enumerate(zone.tuiles_planche):
        x0, y0 = marge + (i % zone.cols) * cell_w, marge + (i // zone.cols) * cell_h
        if tuile_vide(t):
            d.rectangle([x0, y0, x0 + cote - 1, y0 + cote - 1], outline=(0x50, 0x50, 0x60))
            continue
        b = premier.get(i)
        for y in range(8):
            for x in range(8):
                c = t[y][x]
                if b is not None:
                    pal = pals[b.palette]
                    c = pal[pal.index(c)]      # numero dans la palette, puis couleur de la console
                d.rectangle([x0 + x * echelle, y0 + y * echelle,
                             x0 + x * echelle + echelle - 1, y0 + y * echelle + echelle - 1], fill=rgb_console(c))
        if b is None:
            d.line([x0, y0, x0 + cote - 1, y0 + cote - 1], fill=(255, 0, 0), width=2)
            d.line([x0, y0 + cote - 1, x0 + cote - 1, y0], fill=(255, 0, 0), width=2)
            d.text((x0, y0 + cote + 2), f"{i} sans bloc", fill=(0xFF, 0x90, 0x90), font=police)
        else:
            d.text((x0, y0 + cote + 2), f"{i} p{b.palette} {b.lettre}", fill=(0xE0, 0xE0, 0xE0), font=police)
    base = marge + zone.lignes * cell_h + 6
    for p in range(NB_PALETTES):
        x0, y0 = marge + (p % 4) * 150, base + (p // 4) * 38
        nom = f"accent {zone.accent}" if p == PAL_ACCENT else palettes.decor[p][0]
        d.text((x0, y0), f"palette {p} : {nom}", fill=(0xE0, 0xE0, 0xE0), font=police)
        for k, c in enumerate(pals[p]):
            d.rectangle([x0 + k * 22, y0 + 15, x0 + k * 22 + 19, y0 + 29], fill=rgb_console(c))
    return img


def poses_controle(p, pe, echelle=8):
    """Image de controle d'un personnage a poses : une ligne par direction, une colonne
    par image, telles que la console les montre (palettes appliquees, miroirs faits)."""
    police = ImageFont.load_default(size=12)
    marge, cote, bande = 10, 16 * echelle, 62
    larg = bande + marge + p.nb_images * (cote + marge)
    img = Image.new("RGB", (larg, 18 + 4 * (cote + marge + 16)), (0x7C, 0xC6, 0x6F))
    d = ImageDraw.Draw(img)
    d.text((marge, 2), f"{p.nom} : 0 = immobile, 1 et suivantes = marche", fill=(0x11, 0x11, 0x11), font=police)
    for ligne, direction in enumerate(DIRECTIONS):
        y0 = 18 + ligne * (cote + marge + 16)
        d.text((marge, y0 + cote // 2), direction, fill=(0x11, 0x11, 0x11), font=police)
        for i in range(p.nb_images):
            x0 = bande + marge + i * (cote + marge)
            for k, (tuile, attr) in enumerate(p.poses[(direction, i)]):
                motif = pe.motif(p, tuile)
                pal = pe.palette_de(p, attr & 7)
                for y in range(8):
                    for x in range(8):
                        v = int(motif[y][x])
                        if v == 0:
                            continue
                        xx = 7 - x if attr & ATTR_MIROIR else x
                        px, py = x0 + (k % 2) * 8 * echelle + xx * echelle, y0 + (k // 2) * 8 * echelle + y * echelle
                        d.rectangle([px, py, px + echelle - 1, py + echelle - 1], fill=rgb_console(pal[v - 1]))
            miroir = p.poses_decl[(direction, i)][1][0] == "miroir"
            d.text((x0, y0 + cote + 1), f"{direction} {i}" + (" (miroir)" if miroir else ""),
                   fill=(0x11, 0x11, 0x11), font=police)
    return img


def photo_groupe(pe, echelle=6):
    """T13 : la « photo de groupe » : tous les personnages a poses (et les objets d'un seul morceau)
    cote a cote, de face puis de dos et de profil, sur l'herbe et sur la pierre, comme la console
    les montre. Sert a verifier d'un coup d'oeil qu'on les reconnait et qu'on les distingue."""
    police = ImageFont.load_default(size=12)
    fonds = {"herbe": (0x7C, 0xC6, 0x6F), "pierre": (0xD9, 0xC9, 0xA3)}
    elements = [p for p in pe.liste if p.nb_images or len(p.morceaux) == 1]
    cote, marge = 16 * echelle, 12
    lignes = [("bas", "herbe"), ("bas", "pierre"), ("droite", "herbe"), ("haut", "pierre")]
    img = Image.new("RGB", (marge + len(elements) * (cote + marge), 20 + len(lignes) * (cote + marge)), (0xFF, 0xFF, 0xFF))
    d = ImageDraw.Draw(img)
    for k, (direction, fond) in enumerate(lignes):
        y0 = 20 + k * (cote + marge)
        d.rectangle([0, y0 - marge // 2, img.width, y0 + cote + marge // 2 - 1], fill=fonds[fond])
        for j, p in enumerate(elements):
            x0 = marge + j * (cote + marge)
            if k == 0:
                d.text((x0, 3), p.nom, fill=(0x11, 0x11, 0x11), font=police)
            if p.nb_images:
                morceaux = [(t, a, i % 2, i // 2) for i, (t, a) in enumerate(p.poses[(direction, 0)])]
            else:                                   # un objet : un seul morceau, pose au sol (bas du carre)
                (t, a), = [pe.numeros[(p.nom, 0, 0)]]
                morceaux = [(t, a, 0, 1)] if direction == "bas" else []
            for tuile, attr, cx, cy in morceaux:
                motif, pal = pe.motif(p, tuile), pe.palette_de(p, attr & 7)
                for y in range(8):
                    for x in range(8):
                        v = int(motif[y][x])
                        if v:
                            xx = 7 - x if attr & ATTR_MIROIR else x
                            px, py = x0 + (cx * 8 + xx) * echelle, y0 + (cy * 8 + y) * echelle
                            d.rectangle([px, py, px + echelle - 1, py + echelle - 1], fill=rgb_console(pal[v - 1]))
    return img


# ---------------------------------------------------------------- fabrication
def fabriquer(donnees, sortie):
    """Lit donnees/ et ecrit les .inc et les images de controle dans sortie/."""
    palettes, zones, persos = charger_tout(donnees)
    os.makedirs(sortie, exist_ok=True)

    def ecrire(nom, texte):
        with open(os.path.join(sortie, nom), "w") as f:
            f.write(texte)

    ecrire("constantes.inc", asm_constantes(zones))
    banques = banques_des_zones(zones)
    for nom, z in zones.items():
        ecrire(f"zone_{nom}.inc", asm_zone(z, banques[nom]))
        planche_controle(z, palettes).save(os.path.join(sortie, f"planche_{nom}.png"))
    ecrire("persos.inc", asm_persos(persos))
    for p in persos.liste:
        if p.nb_images and not p.implicite:
            poses_controle(p, persos).save(os.path.join(sortie, f"poses_{p.nom}.png"))
    photo_groupe(persos).save(os.path.join(sortie, "photo_personnages.png"))
    for nom, z in zones.items():
        print(f"zone {nom} : {len(z.tuiles_video)} tuiles sur {TUILES_MAX}, {len(z.blocs)} blocs")
    print(f"personnages : {len(persos.liste)} planches, {len(persos.tuiles)} tuiles de base sur {PERSOS_TUILES_MAX}")
    for nom, motifs in persos.heros.items():
        print(f"  heros « {nom} » : {len(motifs)} tuiles, a la tuile {persos.heros_tuile}")
    for nom, motifs in persos.jeux.items():
        print(f"  jeu « {nom} » : {len(motifs)} tuiles, a la tuile {persos.jeux_tuile}, "
              f"derniere tuile {persos.jeux_tuile + len(motifs) - 1} sur 255")
    import police                      # T14 : police et cadre de la boite de dialogue
    police.fabriquer(donnees, sortie)
    return palettes, zones, persos


def main(argv):
    if len(argv) != 3:
        print("usage : dessins.py <dossier donnees> <dossier de sortie>", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2])
    except ErreurDessin as e:
        print(f"ERREUR (dessins) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
