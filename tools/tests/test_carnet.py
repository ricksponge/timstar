"""T20 : le carnet (src/carnet.asm), page Missions.

On verifie : Start ouvre le carnet depuis l'exploration (et pas pendant un dialogue ni une transition) ;
B ou Start le ferme ; le gendarme ne bouge pas carnet ouvert ; l'image redevient identique pixel pour
pixel a la fermeture ; le texte affiche suit la mission (sans mission, avec 2 notes, avec 4 notes) ;
les personnages sont caches carnet ouvert ; captures dans docs/captures/.
Le carnet lit la VRAIE mission en cours (T19 : wMissionEnCours, wMissionEtape, wMissionNotes) : les tests posent ces
variables en memoire puis ouvrent le carnet ; la mission est « Le panneau tombe » de donnees/missions/essai.txt.
"""
import os
import shutil
import sys

import numpy as np

from outils import Jeu, RACINE, lire_constantes
from test_ecran import appeler
import test_scripts as ts
import test_transition as tt

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police  # noqa: E402

CAPTURES = os.path.join(RACINE, "docs", "captures")
# les numeros d'etat et de mission viennent des sources (src/materiel.inc, build/donnees/missions.inc), pas d'ici
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_TRANSITION, ETAT_SCRIPT, ETAT_CARNET = (
    _ETATS[n] for n in ("ETAT_EXPLORATION", "ETAT_TRANSITION", "ETAT_SCRIPT", "ETAT_CARNET"))
MISSION = lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_]+")["M_PANNEAU_ECOLE"]
AUCUNE = 0xFF       # MISSION_AUCUNE (src/script.inc)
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


def poser_mission(jeu, mission, etape=0, notes=0):
    """La mission en cours, comme si le script l'avait prise : mission (ou AUCUNE), etape, notes (bit 0 = note 1)."""
    m = jeu.pb.memory
    m[jeu.adresse("wMissionEnCours")] = mission
    m[jeu.adresse("wMissionEtape")] = etape
    m[jeu.adresse("wMissionNotes")] = notes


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
    # --- sans mission (le jeu vient de demarrer : aucune en cours)
    v.verifier("au demarrage : aucune mission en cours", jeu.lire("wMissionEnCours"), AUCUNE)
    ouvrir(jeu)
    v.verifier("sans mission : onglet", rangee(jeu, 0)[1:11], " Missions ")
    v.verifier("sans mission : message", (texte(jeu, 4), texte(jeu, 5)), ("Aucune mission", "en cours."))
    v.verifier("sans mission : pas de titre de mission", "Mission en cours" in "".join(texte(jeu, r) for r in range(18)), False)
    copier_capture(jeu, "T20-carnet-sans-mission")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- etape 1, aucune note : titre sur une ligne, etape sur une ligne
    poser_mission(jeu, MISSION, 1, 0)
    ouvrir(jeu)
    v.verifier("etape 1 : onglet", rangee(jeu, 0)[1:11], " Missions ")
    v.verifier("etape 1 : titre", (texte(jeu, 3), texte(jeu, 4)), ("Le panneau tombé", ""))
    v.verifier("etape 1 : etape", (texte(jeu, 6), texte(jeu, 7)), ("Écouter Nadia", ""))
    v.verifier("etape 1 : aucune note", texte(jeu, 9), "Rien encore.")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- etape 2 (17 caracteres : coupee sur deux lignes), deux notes dont une de 18 caracteres (coupee)
    poser_mission(jeu, MISSION, 2, 0b11)
    ouvrir(jeu)
    v.verifier("etape 2 : coupee au dernier espace", (texte(jeu, 6), texte(jeu, 7)), ("Aller voir", "Sophie"))
    v.verifier("note 1 (18 caracteres) : coupee", (texte(jeu, 9, 2), texte(jeu, 10)), ("-Panneau à terre", "8h"))
    v.verifier("note 2 : une ligne", (texte(jeu, 11, 2), texte(jeu, 12)), ("-Vent cette nuit", ""))
    v.verifier("pas de 3e note", [texte(jeu, r) for r in range(13, 17)], ["", "", "", ""])
    copier_capture(jeu, "T20-carnet-avec-mission")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- seule la note 2 recue : elle passe en premier (les notes se suivent dans l'ordre des numeros, sans trou)
    poser_mission(jeu, MISSION, 4, 0b10)
    ouvrir(jeu)
    v.verifier("etape 4", texte(jeu, 6), "Rendre compte")
    v.verifier("note 2 seule : en premiere place", (texte(jeu, 9, 2), texte(jeu, 11)), ("-Vent cette nuit", ""))
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- numeros absurdes : le carnet n'affiche rien de faux
    poser_mission(jeu, 3, 1, 0)     # une case vide de TableMissions
    ouvrir(jeu)
    v.verifier("mission sans donnees : comme aucune mission", texte(jeu, 4), "Aucune mission")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    poser_mission(jeu, MISSION, 9, 0xF0)    # etape hors limites, notes qui n'existent pas
    ouvrir(jeu)
    v.verifier("etape et notes hors limites : titre seul, rien d'invente",
               (texte(jeu, 3), texte(jeu, 6), texte(jeu, 9)), ("Le panneau tombé", "", "Rien encore."))
    jeu.tenir("b", 3)
    jeu.attendre(5)
    # --- retour a une mission : plus de trace de la precedente
    poser_mission(jeu, MISSION, 1, 0)
    ouvrir(jeu)
    v.verifier("retour a l'etape 1 : plus de trace de la note 1", (texte(jeu, 7), texte(jeu, 10)), ("", ""))
    # le cadre : les 4 coins
    m = jeu.pb.memory
    coins = [m[FENETRE + 0], m[FENETRE + 19], m[FENETRE + 17 * 32], m[FENETRE + 17 * 32 + 19]]
    v.verifier("les 4 coins du cadre", coins, [0x10, 0x12, 0x15, 0x17])
    jeu.fin()


def test_quatre_notes_remplissent_la_page(v):
    """La page sait afficher 4 notes de 2 lignes (la vraie mission d'essai n'en a que 2) : au moment de dessiner la
    page, on remplace les donnees lues par 4 notes pleines."""
    jeu = demarrer()
    poser_mission(jeu, MISSION, 1, 0)
    notes = ["Vers 18 h, un", "bruit de verre.", "Le voisin n'a", "rien entendu.",
             "Une trace de", "boue au sol.", "Le livreur est", "passé hier."]

    def remplir(_):
        base = jeu.adresse("wCarnetNotes")
        for k, ligne in enumerate(notes):
            octets = [CODES[c] for c in ligne] + [0] * (17 - len(ligne))
            for i, o in enumerate(octets):
                jeu.pb.memory[base + 17 * k + i] = o
        jeu.pb.memory[jeu.adresse("wCarnetNbNotes")] = 4

    jeu.pb.hook_register(*jeu.symboles["CarnetPageMissions"], remplir, None)
    ouvrir(jeu)
    v.verifier("4 notes, 8 lignes", [texte(jeu, r, 2 if r % 2 else 3) for r in range(9, 17)],
               ["-" + notes[0], notes[1], "-" + notes[2], notes[3], "-" + notes[4], notes[5], "-" + notes[6], notes[7]])
    copier_capture(jeu, "T20-carnet-quatre-notes")
    jeu.fin()


def test_la_coupure_des_textes(v):
    """CarnetCopierCoupe seule, sur des textes de toutes les longueurs (jusqu'a la limite de l'outil : 18)."""
    jeu = demarrer()
    m = jeu.pb.memory
    source = jeu.adresse("wCarnetImage") + 100
    dest = jeu.adresse("wCarnetNotes")

    def couper(texte_):
        for i in range(17 * 2):
            m[dest + i] = 0x7F          # du reste : la routine doit tout remettre a zero
        for i, c in enumerate(texte_):
            m[source + i] = CODES[c]
        m[source + len(texte_)] = 0
        appeler(jeu, "CarnetCopierCoupe", HL=source, D=dest >> 8, E=dest & 255)
        lignes = []
        for k in (0, 17):
            ligne = [m[dest + k + i] for i in range(17)]
            assert ligne[16] == 0, "la ligne ne finit pas par 0"
            lignes.append("".join(DECODE[o] for o in ligne if o))
        return tuple(lignes)

    v.verifier("vide", couper(""), ("", ""))
    v.verifier("16 caracteres : une ligne", couper("Le panneau tombé"), ("Le panneau tombé", ""))
    v.verifier("17 caracteres : coupe", couper("Aller voir Sophie"), ("Aller voir", "Sophie"))
    v.verifier("18 caracteres : coupe", couper("Panneau à terre 8h"), ("Panneau à terre", "8h"))
    v.verifier("18 caracteres, dernier espace tout au bout de la ligne 1", couper("Seize caracteres x"), ("Seize caracteres", "x"))
    v.verifier("17 caracteres sans espace : coupe a 16", couper("Anticonstitution!"), ("Anticonstitution", "!"))
    v.verifier("plusieurs espaces : le dernier qui tient", couper("a b c d e f g h i j"), ("a b c d e f g h", "i j"))
    jeu.fin()
