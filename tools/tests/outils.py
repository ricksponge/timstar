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


class Jeu:
    """Une cartouche lancee dans PyBoy, sans fenetre."""

    def __init__(self, rom=ROM, sym=SYM, ram=None):
        """`ram` : contenu (8192 octets) de la memoire de sauvegarde de la cartouche au demarrage (T21).
        Par defaut elle est VIDE (que des zeros) : jamais de fichier .ram oublie a cote de la cartouche."""
        from pyboy import PyBoy
        for chemin in (rom, sym):
            assert os.path.exists(chemin), f"fichier absent : {chemin} (lancer make d'abord)"
        self.symboles = lire_symboles(sym)
        if ram is None:
            ram = bytes(8192)
        assert len(ram) == 8192, "la memoire de sauvegarde fait 8192 octets"
        self.arrete = False
        self.pb = PyBoy(rom, window="null", cgb=True, ram_file=io.BytesIO(bytes(ram)))
        os.makedirs(SORTIE, exist_ok=True)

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
        self.pb.tick(images)

    def tenir(self, touche, images):
        """Tient la touche pendant `images` images, la relache, laisse 2 images."""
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
