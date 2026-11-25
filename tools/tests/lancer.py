#!/usr/bin/env python3
"""Lance tous les tests (fonctions test_* des fichiers test_*.py de ce dossier).

Code de sortie : 0 si tout passe, 1 sinon.
"""
import glob
import importlib
import os
import sys
import traceback

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)

from outils import Verificateur  # noqa: E402


def main():
    nb_tests = 0
    tests_en_echec = []
    # T97 : des mots en arguments = seulement les modules dont le nom les contient (sans argument : tous)
    mots = sys.argv[1:]
    for chemin in sorted(glob.glob(os.path.join(ICI, "test_*.py"))):
        if mots and not any(m in os.path.basename(chemin) for m in mots):
            continue
        module = importlib.import_module(os.path.basename(chemin)[:-3])
        for nom in sorted(dir(module)):
            if not nom.startswith("test_"):
                continue
            fonction = getattr(module, nom)
            if not callable(fonction):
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
    print(f"{nb_tests} test(s) lances, {len(tests_en_echec)} en echec")
    for t in tests_en_echec:
        print(f"  ECHEC : {t}")
    print("TOUT EST BON" if not tests_en_echec else "IL Y A DES ECHECS")
    return 1 if tests_en_echec else 0


if __name__ == "__main__":
    sys.exit(main())
