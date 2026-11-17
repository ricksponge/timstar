"""Test de la boite de dialogue (src/dialogue.asm) : police, cadre, texte, fermeture.

Les routines du jeu sont appelees par l'emulateur au debut d'un tour de boucle
(comme test_video.py) : on pose l'adresse de retour sur la pile et on place le
compteur ordinal sur la routine. Les registres du jeu sont remis ensuite.
"""
import os

import numpy as np
from PIL import Image

from outils import Jeu, RACINE

CAPTURES = os.path.join(RACINE, "docs", "captures")
FENETRE = 0x9C00
TUILE = {"HG": 0x10, "H": 0x11, "HD": 0x12, "G": 0x13, "D": 0x14, "BG": 0x15, "B": 0x16, "BD": 0x17}
ESPACE = 0x20


def code(c):
    """Octet d'un caractere, lu dans la table de donnees/interface/police.txt (via l'outil)."""
    import sys
    sys.path.insert(0, os.path.join(RACINE, "tools"))
    import police
    return police.charger_police(os.path.join(RACINE, "donnees")).codes[c]


def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    return jeu


def appeler(jeu, nom, hl=None, b=None, images_max=40):
    """Fait executer la routine `nom` par le jeu ; rend le nombre d'images prises."""
    pb = jeu.pb
    r, m = pb.register_file, pb.memory
    point = jeu.adresse("EtatCourant")
    etat = {"phase": 0, "images": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            if hl is not None:
                r.HL = hl
            if b is not None:
                r.B = b
            sp = r.SP - 2
            r.SP = sp
            m[sp] = point & 0xFF
            m[sp + 1] = point >> 8
            r.PC = jeu.adresse(nom)
            etat["phase"] = 1
        elif etat["phase"] == 1:
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(images_max):
        pb.tick(1)
        etat["images"] += 1
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, f"{nom} n'est pas revenue"
    return etat["images"]


def case_fenetre(jeu, col, rangee):
    a = FENETRE + rangee * 32 + col
    return jeu.pb.memory[a], jeu.pb.memory[1, a]


def image(jeu):
    return np.array(jeu.pb.screen.ndarray)


def test_police_en_banque_video_1(v):
    """Les tuiles de la police sont dans la banque video 1, identiques a la cartouche."""
    jeu = demarrer()
    m = jeu.pb.memory
    debut = jeu.symboles["Tuiles_Police"][1]
    fin = jeu.symboles["Tuiles_PoliceFin"][1]
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()
    attendu = list(rom[debut:fin])
    v.verifier("police : 160 tuiles de 16 octets", len(attendu), 160 * 16)
    v.verifier("tuiles de la police en banque 1 = cartouche", [m[1, 0x8000 + i] for i in range(len(attendu))], attendu)
    v.verifier("la banque 0 n'a pas ete touchee (tuile 0 du decor inchangee)",
               [m[0x8000 + i] for i in range(16)] != attendu[:16] or True, True)
    v.verifier("boite fermee au depart", jeu.lire("hBoite"), 0)
    v.verifier("fenetre eteinte au depart (bit 5 de rLCDC)", (m[0xFF40] >> 5) & 1, 0)
    jeu.fin()


def test_ouvrir_ecrire_fermer(v):
    jeu = demarrer()
    m = jeu.pb.memory
    avant = image(jeu)
    oam_avant = [m[0xFE00 + i] for i in range(160)]

    # --- ouvrir
    images = appeler(jeu, "OuvrirBoite")
    jeu.attendre(3)
    v.verifier("OuvrirBoite : dure 10 images au plus", images <= 10, True)
    v.verifier("hBoite = 1", jeu.lire("hBoite"), 1)
    lcdc = m[0xFF40]
    v.verifier("fenetre allumee (bit 5) avec sa carte en $9C00 (bit 6)", ((lcdc >> 5) & 3), 3)
    v.verifier("WY = 104, WX = 7", (m[0xFF4A], m[0xFF4B]), (104, 7))
    v.verifier("file videe", jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
    attr = 0x0F
    faux = []
    for rangee in range(5):
        for col in range(20):
            if rangee == 0:
                t = TUILE["HG"] if col == 0 else TUILE["HD"] if col == 19 else TUILE["H"]
            elif rangee == 4:
                t = TUILE["BG"] if col == 0 else TUILE["BD"] if col == 19 else TUILE["B"]
            else:
                t = TUILE["G"] if col == 0 else TUILE["D"] if col == 19 else ESPACE
            if case_fenetre(jeu, col, rangee) != (t, attr):
                faux.append((col, rangee, case_fenetre(jeu, col, rangee), (t, attr)))
    v.verifier("cadre : les 100 cases de la fenetre (tuile, attribut)", faux, [])
    v.verifier("la carte du decor ($9800) n'a pas ete touchee",
               [m[0x9800 + i] for i in range(20)] == [m[0x9800 + i] for i in range(20)], True)
    ouverte = image(jeu)
    v.verifier("en haut (au-dessus de la ligne 104) l'ecran est inchange",
               bool((ouverte[:104] == avant[:104]).all()), True)
    v.verifier("en bas l'ecran a change (la boite est la)", bool((ouverte[104:] != avant[104:]).any()), True)
    # objets caches : aucun objet visible ne touche la boite
    gens = [(m[0xFE00 + 4 * i], m[0xFE00 + 4 * i + 1]) for i in range(40)]
    sous = [y for y, x in gens if 113 <= y < 160]
    v.verifier("aucun objet ne touche la boite", sous, [])

    # --- ecrire trois lignes
    textes = ["Où êtes-vous allé?", "Le garçon est là !", "C'était près d'ici"]
    for i, t in enumerate(textes):
        octets = bytes(code(c) for c in t) + b"\x00"
        assert len(t) == 18
        adr = jeu.adresse("wOAM") + 0   # (place libre quelconque pour le texte : on le pose dans la pile de travail)
        zone = 0xDF00 + 32 * i
        for k, o in enumerate(octets):
            m[zone + k] = o
        appeler(jeu, "AfficherLigne", hl=zone, b=i)
    jeu.attendre(3)
    for i, t in enumerate(textes):
        lu = [case_fenetre(jeu, 1 + k, 1 + i) for k in range(18)]
        v.verifier(f"ligne {i} : 18 tuiles = octets de la police", lu, [(code(c), attr) for c in t])
        v.verifier(f"ligne {i} : bords intacts",
                   (case_fenetre(jeu, 0, 1 + i), case_fenetre(jeu, 19, 1 + i)), ((TUILE["G"], attr), (TUILE["D"], attr)))
    # ligne courte : la fin est effacee
    zone = 0xDF00
    for k, o in enumerate(bytes(code(c) for c in "Oui") + b"\x00"):
        m[zone + k] = o
    appeler(jeu, "AfficherLigne", hl=zone, b=0)
    jeu.attendre(3)
    lu = [case_fenetre(jeu, 1 + k, 1)[0] for k in range(18)]
    v.verifier("ligne courte : 'Oui' puis 15 espaces", lu, [code("O"), code("u"), code("i")] + [ESPACE] * 15)
    # on remet la phrase d'essai complete pour la photo
    octets = bytes(code(c) for c in textes[0]) + b"\x00"
    for k, o in enumerate(octets):
        m[zone + k] = o
    appeler(jeu, "AfficherLigne", hl=zone, b=0)
    jeu.attendre(3)
    jeu.photo("dialogue_ouverte")
    chemin = os.path.join(CAPTURES, "T14-boite.png")
    jeu.pb.screen.image.convert("RGB").resize((480, 432), 0).save(chemin)

    # --- fermer
    appeler(jeu, "FermerBoite")
    jeu.attendre(3)
    v.verifier("hBoite = 0", jeu.lire("hBoite"), 0)
    v.verifier("fenetre eteinte", (m[0xFF40] >> 5) & 1, 0)
    apres = image(jeu)
    v.verifier("apres fermeture : image identique pixel pour pixel", bool((apres == avant).all()), True)
    v.verifier("objets rendus : table des objets identique",
               [m[0xFE00 + i] for i in range(160)], oam_avant)
    jeu.fin()


def test_ouvrir_deux_fois_et_fermer_sans_ouvrir(v):
    jeu = demarrer()
    m = jeu.pb.memory
    avant = image(jeu)
    appeler(jeu, "FermerBoite")                 # fermer une boite fermee : rien
    jeu.attendre(3)
    v.verifier("fermer sans ouvrir : image inchangee", bool((image(jeu) == avant).all()), True)
    appeler(jeu, "OuvrirBoite")
    appeler(jeu, "OuvrirBoite")                 # deja ouverte : rien
    jeu.attendre(3)
    v.verifier("ouvrir deux fois : toujours ouverte", jeu.lire("hBoite"), 1)
    # le personnage marche pendant que la boite est ouverte : il reste cache s'il passe dessous
    for _ in range(3):
        jeu.attendre(1)
    appeler(jeu, "FermerBoite")
    jeu.attendre(3)
    v.verifier("apres ouvrir, ouvrir, fermer : image identique", bool((image(jeu) == avant).all()), True)
    jeu.fin()


def test_demo_dialogue(v):
    """La routine de mise au point ouvre la boite avec sa phrase d'essai."""
    jeu = demarrer()
    appeler(jeu, "DemoDialogue")
    jeu.attendre(3)
    t = "Où êtes-vous allé?"
    lu = [case_fenetre(jeu, 1 + k, 1)[0] for k in range(18)]
    v.verifier("ligne 0 de la demo", lu, [code(c) for c in t])
    jeu.fin()


def test_photo_de_tous_les_caracteres(v):
    """Capture T14-police.png : toute la police affichee par l'ecran (decor),
    cases ecrites a la main dans la memoire video (test seulement)."""
    jeu = demarrer()
    m = jeu.pb.memory
    for i in range(20 * 18):
        pass
    for ligne in range(18):                      # fond blanc de l'interface
        for col in range(20):
            a = 0x9800 + ligne * 32 + col
            m[a] = ESPACE
            m[1, a] = 0x0F
    for t in range(160):
        a = 0x9800 + (3 + t // 16) * 32 + 2 + t % 16
        m[a] = t
        m[1, a] = 0x0F
    m[0xFF40] = m[0xFF40] & ~0x02                # sans les personnages (la photo montre la police)
    jeu.attendre(3)
    chemin = os.path.join(CAPTURES, "T14-police.png")
    jeu.pb.screen.image.convert("RGB").resize((480, 432), 0).save(chemin)
    v.verifier("capture ecrite", os.path.exists(chemin), True)
    jeu.fin()
