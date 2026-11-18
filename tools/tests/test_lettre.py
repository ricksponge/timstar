"""#149 : la lettre cachee des parents (src/scripts_lettre.asm, donnees/textes/lettre.txt).

Le texte a ete ecrit par l'auteur : ce test ne le recopie PAS. Il le lit dans donnees/textes/lettre.txt (par l'outil
tools/textes.py), joue les six boites dans le jeu (LancerLettre) et verifie, boite par boite, que les trois lignes
affichees sont celles du fichier. Il verifie aussi : six boites en tout, pas de nom en haut, rien d'autre que le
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


def test_les_six_boites_se_jouent_et_disent_le_texte_du_fichier(v):
    from test_habitants import appeler as appeler_rom
    boites = boites_du_fichier()
    _, o = objet()
    jeu = demarrer()
    v.verifier("avant : l'objet n'est pas obtenu", a_l_objet(jeu, o.numero), False)
    appeler_rom(jeu, "LancerLettre")
    jeu.attendre(2)
    v.verifier("le script a la main", jeu.lire("hEtat") in (ETAT_SCRIPT, _ETATS["ETAT_DIALOGUE"]), True)
    v.verifier("l'objet est donne", a_l_objet(jeu, o.numero), True)

    for i, lignes in enumerate(boites):
        voulu = lignes + [""] * (3 - len(lignes))
        # On attend l'ETAT : la boite est pleine ET elle montre les lignes voulues (limite : 400 images).
        # (Juste apres un A, la boite d'avant est encore la : « boite pleine » seul ne suffit pas.)
        lus = None
        for _ in range(400):
            if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1:
                lus = [ligne_boite(jeu, k).rstrip() for k in range(3)]
                if lus == voulu:
                    break
            jeu.pb.tick(1)
        jeu.pb.tick(2)
        v.verifier(f"boite {i + 1} : les lignes sont celles du fichier", lus, voulu)
        v.verifier(f"boite {i + 1} : pas de nom en haut", rangee0(jeu)[1:19], [TUILE["H"]] * 18)
        jeu.pb.screen.image.convert("RGB").resize((480, 432), 0).save(
            os.path.join(CAPTURES, f"T149-lettre-{i + 1}.png"))
        appuyer_a(jeu)

    assert attendre_etat(jeu, ETAT_EXPLORATION, 300), "la lettre ne rend pas la main"
    v.verifier("fin : exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("fin : boite fermee", jeu.lire("hBoite"), 0)
    v.verifier("l'objet est toujours la", a_l_objet(jeu, o.numero), True)
    jeu.fin()

