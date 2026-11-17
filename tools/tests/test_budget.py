"""T23 : l'alarme de place. La banque 0 (16 Ko, toujours visible) est le premier mur du jeu : le 17 novembre 2026
elle n'avait plus que 52 octets libres. Ces controles lisent build/gendarme.map (celui que rgblink vient d'ecrire)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import budget  # noqa: E402
from outils import RACINE, lire_constantes  # noqa: E402

# les banques des tuiles : lues a la source (build/donnees/constantes.inc, fabrique par tools/dessins.py)
BANQUES = lire_constantes(os.path.join(RACINE, "build", "donnees", "constantes.inc"), r"BANQUE_[A-Z_]+")

# Place libre minimale en banque 0, en octets. Mesure : un ticket de moteur ajoute en moyenne 400 octets de code en
# banque 0 (17 tickets : 6 972 octets), le plus gros 881 (le carnet, T20). 2 048 octets = deux gros tickets ou
# cinq tickets moyens : assez pour finir ce qu'on est en train de faire, trop peu pour qu'on l'oublie.
# Sous ce seuil le test echoue : il faut alors deplacer du code ou des donnees vers une autre banque
# (docs/10-mesures-jalon-1.md, section 2), pas baisser le seuil.
ROM0_LIBRE_MIN = 2048


def test_budget_banque0(v):
    c = budget.Carte()
    v.verifier(f"banque 0 : au moins {ROM0_LIBRE_MIN} octets libres (libres : {c.rom0_libre()})",
               c.rom0_libre() >= ROM0_LIBRE_MIN, True)


def test_budget_les_dessins_ne_sont_pas_en_banque0(v):
    """doc 07, section 2 : la banque 0 garde ce que le code lit en permanence ; les dessins (copies une fois en
    memoire video) vont dans les banques 3 a 5."""
    c = budget.Carte()
    v.verifier("aucune tuile en banque 0", c.dans_banque0("tuiles"), 0)
    premiere, derniere = BANQUES["BANQUE_TUILES_FIXES"], BANQUES["BANQUE_ZONES_DERNIERE"]
    for nom, banque, _ in c.sections:
        if budget.type_de(nom) == "tuiles":
            v.verifier(f"{nom} : banque {premiere} a {derniere} (banque {banque})", premiere <= banque <= derniere, True)


def test_budget_lecture_du_map(v):
    """Le lecteur de .map est juste : ses sommes sont celles de rgblink."""
    c = budget.Carte()
    v.verifier("ROM0 utilise = somme des sections", c.utilise(0), c.resume["ROM0"][0])
    v.verifier("ROM0 libre = ligne SUMMARY", c.rom0_libre(), c.resume["ROM0"][1])
    v.verifier("aucune section sans type (ajouter son nom a TYPES de tools/budget.py)", c.sections_inconnues(), [])
