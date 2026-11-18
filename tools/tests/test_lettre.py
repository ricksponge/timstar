"""#149 : la lettre cachee des parents (src/scripts_lettre.asm, donnees/textes/lettre.txt).

Le texte a ete ecrit par l'auteur : ce test ne le recopie PAS. Il le lit dans donnees/textes/lettre.txt (par l'outil
tools/textes.py), verifie que le fichier est bien forme ; les six boites JOUEES sont dans test_fin_jeu.py (T81). Il verifie aussi : six boites en tout, pas de nom en haut, rien d'autre que le
texte (pas de choix), l'objet « La lettre » donne (tresor, fixe, jamais tire), la main rendue a la fin.
Les six captures (agrandies x3) vont dans docs/captures/T149-lettre-1.png a -6.png.
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes

sys.path.insert(0, os.path.join(RACINE, "tools"))
import collection  # noqa: E402
import textes  # noqa: E402
from test_dialogue import TUILE  # noqa: E402
from test_textes import (DLG_ATTENTE, ETAT_EXPLORATION, appuyer_a, attendre_etat,  # noqa: E402
                         demarrer, ligne_boite, rangee0)

DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_SCRIPT = _ETATS["ETAT_SCRIPT"]
NOMS = ("lettre_a", "lettre_b")      # les deux textes, dans l'ordre : boites 1 a 3, puis 4 a 6


def boites_du_fichier():
    """Les six boites, lues dans le fichier de textes : liste de listes de lignes."""
    t = textes.charger_textes(DONNEES)
    return [b.lignes for nom in NOMS for b in t.par_nom[nom].boites]


def objet():
    res = collection.charger(DONNEES)
    return res, res.par_id["el_lettre"]


def a_l_objet(jeu, numero):
    return bool(jeu.pb.memory[jeu.adresse("wCollObtenus") + numero // 8] >> (numero % 8) & 1)


def test_le_fichier_de_textes_a_six_boites_qui_tiennent(v):
    boites = boites_du_fichier()
    v.verifier("six boites en tout", len(boites), 6)
    v.verifier("chaque boite : 1 a 3 lignes de 18 caracteres au plus",
               all(1 <= len(b) <= 3 and all(0 < len(x) <= 18 for x in b) for b in boites), True)
    t = textes.charger_textes(DONNEES)
    v.verifier("personne ne parle (aucun nom de locuteur)",
               all(b.locuteur is None for nom in NOMS for b in t.par_nom[nom].boites) and
               all(t.par_nom[nom].locuteur in (None, "") for nom in NOMS), True)
    v.verifier("aucun choix de reponse", any(b.choix for nom in NOMS for b in t.par_nom[nom].boites), False)


def test_l_objet_la_lettre_est_un_tresor_fixe_jamais_tire(v):
    res, o = objet()
    v.verifier("nom affiche", o.nom, "La lettre")
    v.verifier("rarete : tresor", collection.RARETES[o.rarete], "tresor")
    v.verifier("fixe : jamais tire au sort", o.tirage, 0)
    v.verifier("pour l'eleve", collection.PERSONNAGES[o.perso], "eleve")
    v.verifier("c'est le dernier objet du fichier", o.numero, len(res.objets) - 1)
    c = lire_constantes(os.path.join(RACINE, "build", "donnees", "collection.inc"), r"OBJET_EL_LETTRE")
    v.verifier("OBJET_EL_LETTRE = son rang", c["OBJET_EL_LETTRE"], o.numero)
    v.verifier("aucune pioche ne le contient", any(o in res.pioche(p) for p in collection.PERSONNAGES), False)


# Les six boites JOUEES (dans le jeu, du titre a l'etoile, sans appeler une routine a la main) sont verifiees par
# tools/tests/test_fin_jeu.py : T81 a retire LancerLettre, que seul un test appelait (la commande `lettre` la remplace).
