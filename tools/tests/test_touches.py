"""Test de la manette : les 8 touches, tenues et nouvellement enfoncees."""
import os

from outils import RACINE, Jeu, lire_constantes

# touche PyBoy -> bit dans hTouches (voir TOUCHE_... de src/materiel.inc)
BITS = {
    "right": 0, "left": 1, "up": 2, "down": 3,
    "a": 4, "b": 5, "select": 6, "start": 7,
}


def test_touches(v):
    jeu = Jeu()
    jeu.attendre(180)
    v.verifier("rien d'enfonce : tenues", jeu.lire("hTouches"), 0)
    v.verifier("rien d'enfonce : nouvelles", jeu.lire("hTouchesNouvelles"), 0)
    v.verifier("etat du jeu : exploration", jeu.lire("hEtat"), 0)

    # T20 : Start ouvre le carnet en exploration (et le dessin dure ~12 images, sans lire la manette).
    # Pour ne mesurer que la lecture des touches, on essaie Start dans l'etat « carnet » (hCarnet = 0 :
    # rien n'est dessine), qui lit la manette a chaque image et revient a l'exploration.
    ETAT_CARNET = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_CARNET")["ETAT_CARNET"]
    jeu.pb.memory[jeu.adresse("hJoueurX")] += 40       # T53 : A sur le point de retour (le depart) fait se reposer : on s'en eloigne
    for touche, bit in BITS.items():
        attendu = 1 << bit
        if touche == "start":
            jeu.pb.memory[jeu.adresse("hEtat")] = ETAT_CARNET
        jeu.pb.button_press(touche)
        tenues, nouvelles = [], []
        for _ in range(6):
            jeu.attendre(1)
            tenues.append(jeu.lire("hTouches"))
            nouvelles.append(jeu.lire("hTouchesNouvelles"))
        # (PyBoy ignore les touches pendant ses premieres images : on attend 180 images au depart)
        # la touche est tenue des qu'elle est vue, et seule (pas de fantome)
        v.verifier(f"{touche} : tenue a la fin", tenues[-1], attendu)
        v.verifier(f"{touche} : toujours tenue", set(tenues) <= {0, attendu}, True)
        # elle n'est « nouvelle » qu'a UNE image
        v.verifier(f"{touche} : nouvelle une seule fois", nouvelles.count(attendu), 1)
        v.verifier(f"{touche} : aucune autre valeur", set(nouvelles) <= {0, attendu}, True)
        jeu.pb.button_release(touche)
        jeu.attendre(4)
        v.verifier(f"{touche} : relachee", jeu.lire("hTouches"), 0)
        v.verifier(f"{touche} : plus nouvelle", jeu.lire("hTouchesNouvelles"), 0)

    # toutes ensemble
    jeu.pb.memory[jeu.adresse("hEtat")] = ETAT_CARNET     # voir plus haut : Start y est sans effet de dessin
    for touche in BITS:
        jeu.pb.button_press(touche)
    jeu.attendre(6)
    v.verifier("les 8 touches tenues ensemble", jeu.lire("hTouches"), 0xFF)
    for touche in BITS:
        jeu.pb.button_release(touche)
    jeu.attendre(4)
    v.verifier("toutes relachees", jeu.lire("hTouches"), 0)
    jeu.fin()


def test_table_fantome(v):
    """La table des personnages en $FE00 est la copie de la table fantome."""
    jeu = Jeu()
    jeu.attendre(180)
    jeu.pb.button_press("left")
    jeu.attendre(20)
    jeu.pb.button_release("left")
    jeu.attendre(4)  # le temps d'une copie a la fin d'image
    base = jeu.adresse("wOAM")
    v.verifier("wOAM sur une adresse ronde ($xx00)", base & 0xFF, 0)
    fantome = [jeu.pb.memory[base + i] for i in range(160)]
    vraie = [jeu.pb.memory[0xFE00 + i] for i in range(160)]
    v.verifier("$FE00 = copie de wOAM (160 octets)", vraie, fantome)
    x, y = jeu.position()
    v.verifier("gendarme dans la table : Y", fantome[0], y + 16)
    v.verifier("gendarme dans la table : X", fantome[1], x + 8)
    v.verifier("habitant present (personnage 4)", fantome[16] != 0 or fantome[17] != 0, True)
    jeu.fin()
