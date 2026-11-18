"""T71 : « Effacer » un personnage ne touche QUE sa moitie de drapeaux (la moitie propre, SVP_DRAPEAUX).
La moitie commune (SVC_DRAPEAUX, 256 drapeaux : jalon 1, moteur, evenements, coffres) ne bouge jamais.

On ecrit une valeur reconnaissable dans TOUS les drapeaux (communs : 0xC3 ; propres de chaque personnage : 0xD0 + son
numero), on efface chaque personnage a son tour (le personnage joue, puis les trois autres), et on relit les DEUX copies de
la sauvegarde octet par octet : sa moitie propre est a zero, tout le reste est comme avant.
Aucun numero recopie : tailles, octets et personnages sont lus dans sauvegarde.inc et heros.asm.
"""
from outils import Jeu
from test_carnet_personnages import (SV, HEROS, COPIE_A, COPIE_B, OPT, demarrer, ouvrir_page, toucher, _vers_effacer,
                                     lu, bloc_perso)

COMMUN = 0xC3
JOUE = HEROS["HEROS_GENDARME"]
TOUS = sorted(HEROS[n] for n in ("HEROS_GENDARME", "HEROS_EDUCATRICE", "HEROS_ELEVE", "HEROS_ROUXY"))


def _propre(num):
    return 0xD0 + num


def _depart():
    """Une cartouche ou chaque drapeau (commun, et propre de chacun des quatre) porte une valeur reconnaissable."""
    jeu = Jeu()
    jeu.attendre(200)
    m = jeu.pb.memory
    drap = jeu.adresse("wDrapeaux")
    for i in range(SV["SVC_DRAPEAUX_NB"]):
        m[drap + i] = COMMUN
    perso = jeu.adresse("wSauvePerso") + SV["SVP_DRAPEAUX"]
    for i in range(32):
        m[perso + i] = _propre(JOUE)
    ouvrir_page(jeu)
    toucher(jeu, "A")                       # Garder
    ram = bytearray(jeu.eteindre())
    for copie in (COPIE_A, COPIE_B):
        for num in TOUS:
            if num == JOUE:
                continue
            debut = copie + SV["SVC_TAILLE"] + num * SV["SVP_TAILLE"]
            ram[debut:debut + SV["SVP_TAILLE"]] = bytes([0x30 + num]) * SV["SVP_TAILLE"]
            ram[debut + SV["SVP_DRAPEAUX"]:debut + SV["SVP_DRAPEAUX"] + 32] = bytes([_propre(num)]) * 32
    return bytes(ram)


def _drap_commun(ram, copie):
    d = copie + SV["SVC_DRAPEAUX"]
    return bytes(ram[d:d + SV["SVC_DRAPEAUX_NB"]])


def _drap_propre(ram, copie, num):
    d = copie + SV["SVC_TAILLE"] + num * SV["SVP_TAILLE"] + SV["SVP_DRAPEAUX"]
    return bytes(ram[d:d + 32])


def _effacer(v, cible):
    avant = _depart()
    for nom, copie in (("A", COPIE_A), ("B", COPIE_B)):     # le depart est bien marque (sinon le test ne prouverait rien)
        v.verifier(f"depart copie {nom} : drapeaux communs marques", _drap_commun(avant, copie) == bytes([COMMUN]) * 32, True)
        for num in TOUS:
            v.verifier(f"depart copie {nom} : drapeaux propres de {num} marques", _drap_propre(avant, copie, num) == bytes([_propre(num)]) * 32,
                       True)
    jeu = demarrer(ram=avant)
    _vers_effacer(jeu, cible)
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    v.verifier(f"efface {cible} : retour au menu", lu(jeu, "wP6Mode"), OPT["P6_MENU"])
    apres = jeu.eteindre()
    for nom, copie in (("A", COPIE_A), ("B", COPIE_B)):
        # octet par octet : la moitie commune
        c0, c1 = _drap_commun(avant, copie), _drap_commun(apres, copie)
        for i in range(len(c0)):
            if c0[i] != c1[i]:
                v.verifier(f"efface {cible}, copie {nom} : drapeau commun, octet {i}", c1[i], c0[i])
        v.verifier(f"efface {cible}, copie {nom} : la moitie commune est intacte", c1 == c0, True)
        # la moitie propre de chaque personnage
        for num in TOUS:
            p0, p1 = _drap_propre(avant, copie, num), _drap_propre(apres, copie, num)
            attendu = bytes(32) if num == cible else p0
            for i in range(32):
                if p1[i] != attendu[i]:
                    v.verifier(f"efface {cible}, copie {nom} : propre de {num}, octet {i}", p1[i], attendu[i])
            v.verifier(f"efface {cible}, copie {nom} : propres de {num} {'a zero' if num == cible else 'intacts'}",
                       p1 == attendu, True)
            if num != cible:
                v.verifier(f"efface {cible}, copie {nom} : le bloc entier de {num} est intact",
                           bloc_perso(apres, copie, num) == bloc_perso(avant, copie, num), True)


def test_effacer_le_personnage_joue_ne_touche_que_ses_drapeaux_propres(v):
    _effacer(v, JOUE)


def test_effacer_un_autre_personnage_ne_touche_que_ses_drapeaux_propres(v):
    for cible in TOUS:
        if cible != JOUE:
            _effacer(v, cible)
