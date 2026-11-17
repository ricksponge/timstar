"""T20 : le carnet (src/carnet.asm), page Missions.

On verifie : Start ouvre le carnet depuis l'exploration (et pas pendant un dialogue ni une transition) ;
B ou Start le ferme ; le gendarme ne bouge pas carnet ouvert ; l'image redevient identique pixel pour
pixel a la fermeture ; le texte affiche suit la mission (sans mission, avec 2 notes, avec 4 notes) ;
les personnages sont caches carnet ouvert ; captures dans docs/captures/.
La mission est celle d'ESSAI de carnet.asm (choisie par wEssaiMission) : a rebrancher sur T19.
"""
import os
import shutil
import sys

import numpy as np

from outils import Jeu, RACINE
import test_scripts as ts
import test_transition as tt

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police  # noqa: E402

CAPTURES = os.path.join(RACINE, "docs", "captures")
ETAT_EXPLORATION, ETAT_TRANSITION, ETAT_SCRIPT, ETAT_CARNET = 0, 2, 3, 4
FENETRE = 0x9C00
CODES = police.charger_police(os.path.join(RACINE, "donnees")).codes
DECODE = {c: ch for ch, c in CODES.items()}


def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    return jeu


def image(jeu):
    return np.array(jeu.pb.screen.ndarray)


def etat(jeu):
    return jeu.lire("hEtat")


def start(jeu, images=3):
    jeu.tenir("start", images)


def ouvrir(jeu):
    start(jeu)
    jeu.attendre(40)        # le dessin prend ~12 images


def rangee(jeu, r):
    """Le texte de la rangee r de la fenetre (cases 0 a 19)."""
    m = jeu.pb.memory
    return "".join(DECODE.get(m[FENETRE + r * 32 + c], "#") if m[FENETRE + r * 32 + c] >= 0x20 else "#"
                   for c in range(20))


def texte(jeu, r, col=3):
    """La rangee a partir de la colonne `col` (3 = le contenu), sans le bord droit ni les espaces de fin."""
    return rangee(jeu, r)[col:19].rstrip()


def choisir(jeu, n):
    jeu.pb.memory[jeu.adresse("wEssaiMission")] = n


def copier_capture(jeu, nom):
    jeu.photo(nom)
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(CAPTURES, nom + ".png"))


def test_start_ouvre_b_et_start_ferment_image_identique(v):
    jeu = demarrer()
    avant = image(jeu)
    pos = jeu.position()
    v.verifier("au depart : exploration, carnet ferme", (etat(jeu), jeu.lire("hCarnet")), (ETAT_EXPLORATION, 0))
    ouvrir(jeu)
    v.verifier("Start : l'etat est le carnet", etat(jeu), ETAT_CARNET)
    v.verifier("Start : hCarnet = 1", jeu.lire("hCarnet"), 1)
    m = jeu.pb.memory
    v.verifier("fenetre allumee, carte $9C00", (m[0xFF40] >> 5) & 3, 3)
    v.verifier("fenetre plein ecran (WY = 0, WX = 7)", (m[0xFF4A], m[0xFF4B]), (0, 7))
    v.verifier("la file video est videe", jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
    # les personnages sont caches : plus aucun objet n'a un Y visible
    oam = [m[0xFE00 + 4 * i] for i in range(40)]
    v.verifier("carnet ouvert : tous les objets cachees (Y = 0)", oam, [0] * 40)
    ouvert = image(jeu)
    v.verifier("le carnet change l'image", bool((ouvert != avant).any()), True)
    # le gendarme ne bouge pas, meme croix tenue
    for touche in ("right", "down", "left", "up"):
        jeu.pb.button_press(touche)
        jeu.attendre(20)
        jeu.pb.button_release(touche)
    jeu.attendre(3)
    v.verifier("carnet ouvert : le gendarme ne bouge pas", jeu.position(), pos)
    v.verifier("carnet ouvert : toujours le carnet apres la croix", etat(jeu), ETAT_CARNET)
    jeu.tenir("a", 3)
    v.verifier("A ne ferme pas le carnet", etat(jeu), ETAT_CARNET)
    # B ferme
    jeu.tenir("b", 3)
    jeu.attendre(5)
    v.verifier("B : retour a l'exploration", (etat(jeu), jeu.lire("hCarnet")), (ETAT_EXPLORATION, 0))
    v.verifier("B : fenetre eteinte", (m[0xFF40] >> 5) & 1, 0)
    v.verifier("B : image identique pixel pour pixel", bool((image(jeu) == avant).all()), True)
    v.verifier("B : le gendarme est ou il etait", jeu.position(), pos)
    # le gendarme remarche
    jeu.tenir("down", 3)
    v.verifier("apres B : le gendarme remarche", jeu.position()[1] > pos[1], True)
    jeu.tenir("up", 3)
    jeu.attendre(20)        # le gendarme reprend sa pose immobile
    avant2 = image(jeu)
    # Start ferme aussi
    ouvrir(jeu)
    v.verifier("deuxieme ouverture", etat(jeu), ETAT_CARNET)
    v.verifier("deuxieme ouverture : meme image qu'a la premiere", bool((image(jeu) == ouvert).all()), True)
    start(jeu)
    jeu.attendre(5)
    v.verifier("Start : ferme", (etat(jeu), jeu.lire("hCarnet")), (ETAT_EXPLORATION, 0))
    v.verifier("Start : image identique pixel pour pixel", bool((image(jeu) == avant2).all()), True)
    v.verifier("Start tenu : le carnet ne se rouvre pas tout seul", etat(jeu), ETAT_EXPLORATION)
    jeu.fin()


def test_start_tenu_ne_clignote_pas(v):
    jeu = demarrer()
    jeu.pb.button_press("start")
    jeu.attendre(120)
    v.verifier("Start tenu 2 s : le carnet est ouvert, une seule fois", etat(jeu), ETAT_CARNET)
    jeu.pb.button_release("start")
    jeu.attendre(3)
    v.verifier("relache : toujours ouvert", etat(jeu), ETAT_CARNET)
    jeu.fin()


def test_start_ne_marche_pas_pendant_un_dialogue(v):
    jeu = demarrer()
    ts.aller_contre_l_habitant(jeu)
    ts.appuyer_a(jeu)
    jeu.attendre(60)
    v.verifier("dialogue en cours", etat(jeu), ETAT_SCRIPT)
    start(jeu)
    jeu.attendre(30)
    v.verifier("Start pendant le dialogue : pas de carnet", (etat(jeu), jeu.lire("hCarnet")), (ETAT_SCRIPT, 0))
    ts.finir_script(jeu)
    v.verifier("apres le dialogue : exploration", etat(jeu), ETAT_EXPLORATION)
    start(jeu)
    jeu.attendre(40)
    v.verifier("apres le dialogue : Start ouvre", etat(jeu), ETAT_CARNET)
    jeu.fin()


def test_start_ne_marche_pas_pendant_une_transition(v):
    jeu = demarrer()
    tt.poser(jeu, 144, 78)
    jeu.pb.button_press("right")
    jeu.attendre(3)
    jeu.pb.button_release("right")
    vu = False
    for _ in range(100):
        if etat(jeu) == ETAT_TRANSITION:
            vu = True
            jeu.pb.button_press("start")
            jeu.attendre(1)
            jeu.pb.button_release("start")
            v.verifier("Start pendant le fondu : pas de carnet", jeu.lire("hCarnet"), 0)
        jeu.attendre(1)
        if vu and etat(jeu) != ETAT_TRANSITION:
            break
    v.verifier("une transition a bien eu lieu", vu, True)
    jeu.attendre(10)
    v.verifier("apres le fondu : exploration, carnet ferme", (etat(jeu), jeu.lire("hCarnet")), (ETAT_EXPLORATION, 0))
    jeu.fin()


def test_le_texte_suit_la_mission(v):
    jeu = demarrer()
    # --- sans mission
    choisir(jeu, 0)
    ouvrir(jeu)
    v.verifier("sans mission : onglet", rangee(jeu, 0)[1:11], " Missions ")
    v.verifier("sans mission : message", (texte(jeu, 4), texte(jeu, 5)), ("Aucune mission", "en cours."))
    v.verifier("sans mission : pas de titre de mission", "Mission en cours" in "".join(texte(jeu, r) for r in range(18)), False)
    copier_capture(jeu, "T20-carnet-sans-mission")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- mission d'essai A : 2 notes
    choisir(jeu, 1)
    ouvrir(jeu)
    v.verifier("A : onglet", rangee(jeu, 0)[1:11], " Missions ")
    v.verifier("A : titre", texte(jeu, 3), "Le tour du bourg")
    v.verifier("A : etape", texte(jeu, 6), "Aller à la place")
    v.verifier("A : note 1", (texte(jeu, 9, 2), texte(jeu, 10)), ("-Le boulanger a", "vu un livreur."))
    v.verifier("A : note 2", (texte(jeu, 11, 2), texte(jeu, 12)), ("-Rendez-vous", "devant l'école."))
    v.verifier("A : pas de 3e note", (texte(jeu, 13), texte(jeu, 14), texte(jeu, 15), texte(jeu, 16)), ("", "", "", ""))
    copier_capture(jeu, "T20-carnet-avec-mission")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- mission d'essai B : 4 notes (plein)
    choisir(jeu, 2)
    ouvrir(jeu)
    v.verifier("B : titre", texte(jeu, 3), "La porte forcée")
    v.verifier("B : etape", texte(jeu, 6), "Examine la porte")
    v.verifier("B : 4 notes, 8 lignes", [texte(jeu, r, 2 if r % 2 else 3) for r in range(9, 17)],
               ["-Vers 18 h, un", "bruit de verre.", "-Le voisin n'a", "rien entendu.",
                "-Une trace de", "boue au sol.", "-Le livreur est", "passé hier."])
    copier_capture(jeu, "T20-carnet-quatre-notes")
    # le cadre : les 4 coins
    m = jeu.pb.memory
    coins = [m[FENETRE + 0], m[FENETRE + 19], m[FENETRE + 17 * 32], m[FENETRE + 17 * 32 + 19]]
    v.verifier("les 4 coins du cadre", coins, [0x10, 0x12, 0x15, 0x17])
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- le carnet suit un changement de mission entre deux ouvertures
    choisir(jeu, 1)
    ouvrir(jeu)
    v.verifier("retour a A : titre", texte(jeu, 3), "Le tour du bourg")
    v.verifier("retour a A : plus de trace des notes de B", texte(jeu, 13), "")
    jeu.fin()
