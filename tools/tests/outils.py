"""Outils communs des tests : tout ce qui parle a l'emulateur PyBoy.

Les variables du jeu se lisent par leur NOM, grace au fichier de symboles
produit par rgblink (build/gendarme.sym). Aucune adresse n'est ecrite en dur.
"""
import io
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROM = os.path.join(RACINE, "gendarme.gbc")
SYM = os.path.join(RACINE, "build", "gendarme.sym")
SORTIE = os.path.join(RACINE, "build", "tests")


def lire_symboles(chemin=SYM):
    """Rend {nom: (banque, adresse)} d'apres le fichier .sym."""
    symboles = {}
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.split(";")[0].strip()
            if not ligne:
                continue
            lieu, nom = ligne.split(None, 1)
            banque, adresse = lieu.split(":")
            symboles[nom.strip()] = (int(banque, 16), int(adresse, 16))
    return symboles


def lire_constantes(chemin, motif):
    """Rend {nom: valeur} des lignes « DEF NOM EQU n » d'un fichier d'assembleur dont le nom suit le motif.
    Les tests lisent ainsi les numeros d'etat (src/materiel.inc), de commande de script (src/script.inc) et de phase
    (src/fin_mission.asm) a la source : si un ticket decale un numero, les tests suivent."""
    out = {}
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"\s*DEF\s+(%s)\s+EQU\s+(\d+|\$[0-9A-Fa-f]+)" % motif, ligne)
            if m:
                n = m.group(2)
                out[m.group(1)] = int(n[1:], 16) if n.startswith("$") else int(n)
    return out


def texte_source(fichier, etiquette):
    """PIVOT : rend les chaines entre guillemets de la ligne `etiquette: db "..."` ou `message2 etiquette, "..", ".."`
    du fichier src/<fichier>. Un test lit ainsi un texte du jeu a la source au lieu d'en garder une copie."""
    chemin = os.path.join(RACINE, "src", fichier)
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"\s*(?:message\d\s+)?%s\b:?(.*)$" % re.escape(etiquette), ligne)
            if m:
                return re.findall(r'"([^"]*)"', m.group(1))
    raise AssertionError(f"{etiquette} introuvable dans src/{fichier}")


def ecrans_libres():
    """Numeros d'ecran QUE PERSONNE N'UTILISE, lus dans build/donnees/ecrans.inc (jamais ecrits en dur : le jour ou on
    dessine l'ecran qu'un test croyait inexistant, ce test ne doit pas tomber). Rend (dans, hors) :
    `dans` = le plus petit numero sans ecran (une entree de TableEcrans a banque 0) ; `hors` = un numero libre
    au-dela de tout ce qui existe et de la table."""
    chemin = os.path.join(RACINE, "build", "donnees", "ecrans.inc")
    pris = {v for k, v in lire_constantes(chemin, r"E_[A-Z0-9_]+").items() if k != "E_AUCUN"}
    nb = lire_constantes(chemin, r"NB_ECRANS_TABLE")["NB_ECRANS_TABLE"]
    dans = next(n for n in range(0xFF) if n not in pris)
    hors = next(n for n in range(max(pris | {nb - 1}) + 1, 0xFF) if n not in pris)
    return dans, hors


def motif_memoire(reglage, taille):
    """T97 : `reglage` est le texte d'une variable d'environnement. Rend les `taille` octets a poser en memoire
    de travail avant le demarrage, ou None (variable absente ou vide : passage normal, rien ne change).
      "A5" ou "FF"  : tous les octets valent cette valeur (hexadecimal) ;
      "alea"        : octets au hasard, toujours les memes (graine 1) ;
      "alea:7"      : idem avec la graine 7 (pour rejouer un echec).
    Pourquoi : PyBoy met la memoire a zero, la vraie console et mGBA non. Une variable jamais ecrite
    passe donc les tests et plante sur le materiel (page 6 du carnet, T96)."""
    reglage = (reglage or "").strip()
    if not reglage:
        return None
    if reglage.lower().startswith("alea"):
        import random
        graine = int(reglage.split(":")[1]) if ":" in reglage else 1
        return random.Random(graine).randbytes(taille)
    return bytes([int(reglage, 16)]) * taille


class Jeu:
    """Une cartouche lancee dans PyBoy, sans fenetre."""

    def __init__(self, rom=ROM, sym=SYM, ram=None, depart="exploration", son=False):
        """`ram` : contenu (8192 octets) de la memoire de sauvegarde de la cartouche au demarrage (T21).
        Par defaut elle est VIDE (que des zeros) : jamais de fichier .ram oublie a cote de la cartouche.

        `depart` (T32) : depuis l'ecran titre, le jeu commence par ETAT_TITRE. Les tests qui jouent
        en exploration gardent `depart="exploration"` (valeur par defaut) : la premiere attente laisse
        le demarrage se faire, puis pose ETAT_EXPLORATION pendant que l'ecran titre est encore dans sa
        phase d'attente, avant tout dessin. Le jeu est alors exactement celui du jalon 1.
        `depart="titre"` laisse l'ecran titre se derouler (tools/tests/test_titre.py).
        `son` (T61) : True = le son est emule (PyBoy(sound_emulated=True)) : seul mode ou les 4 bits bas de NR52
        disent quelles voies sonnent vraiment. Sans lui, NR52 ne rend que ce que le jeu y a ecrit ($80)."""
        from pyboy import PyBoy
        for chemin in (rom, sym):
            assert os.path.exists(chemin), f"fichier absent : {chemin} (lancer make d'abord)"
        self.symboles = lire_symboles(sym)
        if ram is None:
            ram = bytes(8192)
        assert len(ram) == 8192, "la memoire de sauvegarde fait 8192 octets"
        self.arrete = False
        reglages = {"sound_emulated": True} if son else {}     # (sans `son`, on ne touche pas au reglage par defaut)
        self.pb = PyBoy(rom, window="null", cgb=True, ram_file=io.BytesIO(bytes(ram)), **reglages)
        # T97 : memoire de travail (WRAM $C000-$DFFF) et memoire rapide (HRAM $FF80-$FFFE) pre-remplies
        # AVANT la premiere image, comme sur une vraie console. Variables TIMSTAR_WRAM et TIMSTAR_HRAM
        # (voir motif_memoire). Absentes : on ne touche a rien, le passage normal ne change pas.
        remplissage = motif_memoire(os.environ.get("TIMSTAR_WRAM"), 0x2000)
        if remplissage is not None:
            self.pb.memory[0xC000:0xE000] = remplissage
        remplissage = motif_memoire(os.environ.get("TIMSTAR_HRAM"), 0x7F)
        if remplissage is not None:
            self.pb.memory[0xFF80:0xFFFF] = remplissage
        os.makedirs(SORTIE, exist_ok=True)
        self.depart = depart
        self.demarre = (depart != "exploration")

    def adresse(self, nom):
        assert nom in self.symboles, f"symbole inconnu dans le fichier .sym : {nom}"
        return self.symboles[nom][1]

    def lire(self, nom):
        return self.pb.memory[self.adresse(nom)]

    def fermer_les_portes(self):
        """T10 : l'ecran courant n'a plus aucune porte (en memoire seulement). Les tests de marche s'appuient sur
        la porte de la brigade comme sur un mur : sans cela, la croix poussee contre elle ouvrirait l'accueil.
        La liste des portes finit par un octet FIN juste avant celle des personnages : on la fait pointer dessus."""
        m = self.pb.memory
        pers = self.adresse("wEcranPersos")
        fin = (m[pers] | (m[pers + 1] << 8)) - 1
        portes = self.adresse("wEcranPortes")
        m[portes], m[portes + 1] = fin & 255, fin >> 8

    def position(self):
        return self.lire("hJoueurX"), self.lire("hJoueurY")

    def attendre(self, images):
        images -= self.laisser_demarrer(images)
        if images > 0:
            self.pb.tick(images)

    def laisser_demarrer(self, images):
        """T32 : laisse le demarrage aller jusqu'a l'ecran titre, puis pose ETAT_EXPLORATION.
        Au plus `images` images (le reste de l'attente se fera a l'attente suivante, comme avant T32).
        Rend le nombre d'images consommees ; ne fait rien si `depart` n'est pas « exploration »."""
        if self.demarre:
            return 0
        etats = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
        hEtat = self.adresse("hEtat")
        for n in range(1, images + 1):
            self.pb.tick(1, False)      # sans dessiner l'image : le demarrage n'a rien a montrer
            if self.pb.memory[hEtat] == etats["ETAT_TITRE"]:
                self.pb.memory[hEtat] = etats["ETAT_EXPLORATION"]
                self.pb.memory[self.adresse("hPalettes")] = 1   # FIX-BOOT : le demarrage a voile la console de blanc ; on rend les couleurs de l'ecran
                self.demarre = True
                return n
        return images

    def tenir(self, touche, images):
        """Tient la touche pendant `images` images, la relache, laisse 2 images."""
        if not self.demarre:
            self.laisser_demarrer(240)
        self.pb.button_press(touche)
        self.pb.tick(images)
        self.pb.button_release(touche)
        self.pb.tick(2)

    def photo(self, nom):
        """Capture agrandie x3 dans build/tests/<nom>.png."""
        chemin = os.path.join(SORTIE, f"{nom}.png")
        self.pb.screen.image.convert("RGB").resize((480, 432), 0).save(chemin)
        return chemin

    def fin(self):
        if not self.arrete:
            self.arrete = True
            self.pb.stop(save=False)

    def eteindre(self):
        """Eteint la console et rend le contenu de la memoire de sauvegarde (8192 octets), comme le
        fichier .ram d'une vraie cartouche a pile. A rallumer avec Jeu(ram=...)."""
        sortie = io.BytesIO()
        self.arrete = True
        self.pb.stop(save=True, ram_file=sortie)
        return sortie.getvalue()


def intro_attend(jeu):
    """INTRO-MUSIQUE : vrai quand l'intro de la partie neuve est a l'ecran ET attend une touche (phase IN_ATTENTE, touches de nouveau
    prises en compte). Les numeros sont lus dans src/choix.asm (CH_INTRO) et src/intro.asm (IN_ATTENTE), jamais recopies."""
    ch = lire_constantes(os.path.join(RACINE, "src", "choix.asm"), r"CH_INTRO")["CH_INTRO"]
    attente = lire_constantes(os.path.join(RACINE, "src", "intro.asm"), r"IN_ATTENTE")["IN_ATTENTE"]
    etats = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_CHOIX")
    return (jeu.lire("hEtat") == etats["ETAT_CHOIX"] and jeu.lire("wChPhase") == ch
            and jeu.lire("wInPhase") == attente and jeu.lire("wInGarde") == 0)


def jusqu_a_l_exploration(jeu, limite=1200, passer_l_intro=True):
    """INTRO-MUSIQUE : attend ETAT_EXPLORATION (apres le titre). Si l'intro de la partie neuve passe par la, la saute avec B
    (passer_l_intro) ; sinon elle reste a l'ecran. Rend le nombre d'images attendues, ou None si l'exploration ne vient pas."""
    exploration = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_EXPLORATION")["ETAT_EXPLORATION"]
    for n in range(limite):
        if jeu.lire("hEtat") == exploration:
            return n
        if passer_l_intro and intro_attend(jeu):
            jeu.tenir("b", 3)
        else:
            jeu.attendre(1)
    return None


class Verificateur:
    """Compte les verifications et affiche OK / ECHEC pour chacune."""

    def __init__(self):
        self.total = 0
        self.echecs = 0

    def verifier(self, nom, obtenu, attendu):
        self.total += 1
        bon = obtenu == attendu
        if not bon:
            self.echecs += 1
        print(f"{'OK   ' if bon else 'ECHEC'} {nom}: obtenu {obtenu}, attendu {attendu}")
        return bon


def taper_si_coffre(jeu):
    """T46 : chaque mission finie ouvre un coffre. Si la scene du coffre est la et attend le joueur, tape A.
    A mettre dans les boucles qui attendent « la suite » d'une fin de mission. Rend True si l'etat est le coffre."""
    etats = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
    if jeu.lire("hEtat") != etats["ETAT_COFFRE"]:
        return False
    cof = lire_constantes(os.path.join(RACINE, "src", "coffre.asm"), r"COF_[A-Z_0-9]+")
    if jeu.lire("wCoffrePhase") in (cof["COF_ATTENDRE"], cof["COF_FIN"]) and jeu.lire("wCoffreGardeA") == 0:
        jeu.tenir("a", 2)
    return True
