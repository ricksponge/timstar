#!/usr/bin/env python3
"""Lance tous les tests (fonctions test_* des fichiers test_*.py de ce dossier).

Code de sortie : 0 si tout passe, 1 sinon.
"""
import glob
import importlib
import os
import re
import sys
import traceback

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)

from outils import Verificateur  # noqa: E402


def lire_exclusions():
    """T102 : tools/tests/ancien_jeu.txt = les tests de l'ANCIEN jeu (missions, rencontres, coffres...) qui ne parlent plus du jeu d'aujourd'hui
    (le compteur et le menu ont change). Un nom par ligne : `module.test_nom : la raison`. Les lignes vides et celles qui commencent par # sont
    ignorees. Ces tests ne sont ni reecrits ni supprimes : l'etape 3 du chantier (le menage de l'ancien code) les retirera avec lui."""
    chemin = os.path.join(ICI, "ancien_jeu.txt")
    exclus = {}
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if not ligne or ligne.startswith("#"):
                    continue
                nom, _, raison = ligne.partition(":")
                exclus[nom.strip()] = raison.strip()
    return exclus


def main():
    nb_tests = 0
    exclus = lire_exclusions()
    nb_exclus = 0
    vus = set()
    tests_en_echec = []
    # T97 : des mots en arguments = seulement les modules dont le nom les contient (sans argument : tous)
    mots = sys.argv[1:]
    for chemin in sorted(glob.glob(os.path.join(ICI, "test_*.py"))):
        if mots and not any(m in os.path.basename(chemin) for m in mots):
            continue
        nom_module = os.path.basename(chemin)[:-3]
        if f"{nom_module}.*" in exclus:
            # T102 : un module entier de l'ancien jeu : on ne l'importe meme pas (son import lit des choses qui n'existent plus)
            nb_def = len(re.findall(r"^def (test_\w+)\(", open(chemin, encoding="utf-8").read(), re.M))
            nb_exclus += nb_def
            vus.add(f"{nom_module}.*")
            continue
        try:
            module = importlib.import_module(nom_module)
        except Exception:
            traceback.print_exc()
            tests_en_echec.append(f"{nom_module} (import impossible)")
            continue
        for nom in sorted(dir(module)):
            if not nom.startswith("test_"):
                continue
            fonction = getattr(module, nom)
            if not callable(fonction):
                continue
            nom_complet = f"{module.__name__}.{nom}"
            vus.add(nom_complet)
            if nom_complet in exclus:
                nb_exclus += 1
                continue
            nb_tests += 1
            print(f"== {module.__name__}.{nom}")
            v = Verificateur()
            try:
                fonction(v)
            except Exception:
                traceback.print_exc()
                tests_en_echec.append(f"{module.__name__}.{nom} (erreur)")
                continue
            if v.echecs:
                tests_en_echec.append(f"{module.__name__}.{nom} ({v.echecs} verification(s) en echec)")
    print()
    print(f"{nb_tests} test(s) lances, {len(tests_en_echec)} en echec, {nb_exclus} exclu(s) (tools/tests/ancien_jeu.txt)")
    if not mots:
        perdus = sorted(n for n in exclus if n not in vus)
        for n in perdus:
            print(f"  ATTENTION : {n} est dans ancien_jeu.txt mais n'existe plus")
    for t in tests_en_echec:
        print(f"  ECHEC : {t}")
    print("TOUT EST BON" if not tests_en_echec else "IL Y A DES ECHECS")
    return 1 if tests_en_echec else 0


if __name__ == "__main__":
    sys.exit(main())
