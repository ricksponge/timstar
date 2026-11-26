"""T20, T39 et CARNET3 : le carnet (src/carnet.asm) et ses TROIS pages (Decouvertes, Carte, Reglages).

T39 : la charpente. Gauche et droite tournent la page dans les deux sens et bouclent ; chaque page sait afficher son titre ; le bas
rappelle « B Fermer » et « n/3 ». CARNET3 (26 nov. 2026) : le carnet passe de six pages a trois ; les pages En cours, A moi, Collection
et Episodes sont retirees (leurs tests aussi : voir tools/orchestration/pr/CARNET3.md). Le contenu de la page Decouvertes est dans
test_carnet_decouvertes.py, celui de la Carte dans test_carnet_carte.py, celui des Reglages dans test_carnet_personnages.py.

On verifie : Start ouvre le carnet depuis l'exploration (et pas pendant un dialogue ni une transition) ;
B ou Start le ferme ; le gendarme ne bouge pas carnet ouvert ; l'image redevient identique pixel pour
pixel a la fermeture ; les personnages sont caches carnet ouvert ; le carnet a trois pages qui tournent et bouclent.
"""
import os
import re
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
ETAT_EXPLORATION, ETAT_TRANSITION, ETAT_SCRIPT, ETAT_CARNET, ETAT_MINIJEU = (
    _ETATS[n] for n in ("ETAT_EXPLORATION", "ETAT_TRANSITION", "ETAT_SCRIPT", "ETAT_CARNET", "ETAT_MINIJEU"))
# le nombre de pages et leurs numeros viennent de src/carnet.asm, jamais d'ici
_CARNET = lire_constantes(os.path.join(RACINE, "src", "carnet.asm"), r"CARNET_[A-Z_]+")
NB_PAGES = _CARNET["CARNET_NB_PAGES"]
NUMEROS_DE_PAGE = {n: val for n, val in _CARNET.items() if n.startswith("CARNET_PAGE_")}
MISSION = lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_]+")["M_PANNEAU_ECOLE"]
AUCUNE = 0xFF       # MISSION_AUCUNE (src/script.inc)
FENETRE = 0x9C00
CODES = police.charger_police(os.path.join(RACINE, "donnees")).codes
DECODE = {c: ch for ch, c in CODES.items()}


# Le fichier et l'etiquette du titre de chaque page (jamais recopie dans le test : le titre est lu dans la source).
TITRES_DES_PAGES = {
    "CARNET_PAGE_DECOUVERTES": ("decouvertes.asm", "DecTxtTitre"),
    "CARNET_PAGE_CARTE": ("page3.asm", "TxtTitrePage3"),
    "CARNET_PAGE_REGLAGES": ("page6.asm", "TxtTitrePage6"),
}


def titre_de(nom_de_page):
    """Le titre de l'onglet de la page (son nom CARNET_PAGE_...), lu dans son fichier de src/carnet/."""
    fichier, etiquette = TITRES_DES_PAGES[nom_de_page]
    chemin = os.path.join(RACINE, "src", "carnet", fichier)
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r'\s*%s:\s*db\s*"([^"]*)"' % etiquette, ligne)
            if m:
                return m.group(1)
    raise AssertionError("pas de %s dans %s" % (etiquette, chemin))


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


def onglet(jeu):
    """Le titre de l'onglet : rangee 0 a partir de la colonne 1, sans la suite du bord du haut."""
    return rangee(jeu, 0)[1:19].rstrip("#")


def bas(jeu):
    """Le rappel « n/3 » du bord du bas (colonnes 12 a 18)."""
    return rangee(jeu, 17)[12:19]


def tourner(jeu, touche):
    """Une pression sur gauche ou droite, puis le temps du redessin (360 cases, 32 par image)."""
    jeu.tenir(touche, 3)
    jeu.attendre(40)


def une_case_vide():
    """Le premier numero de mission qu'aucune mission des donnees n'utilise (lu dans build/donnees/missions.inc, jamais recopie)."""
    pris = set(lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_0-9]+").values())
    maximum = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
    return min(n for n in range(maximum) if n not in pris)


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
    jeu.attendre(40)        # droite puis gauche : la page est partie et revenue
    v.verifier("carnet ouvert : le gendarme ne bouge pas", jeu.position(), pos)
    v.verifier("droite puis gauche : de retour sur la premiere page", jeu.lire("wCarnetPage"), 0)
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


def test_le_carnet_a_trois_pages_qui_tournent_dans_les_deux_sens(v):
    """CARNET3 : le carnet a TROIS pages (Decouvertes, Carte, Reglages), dans cet ordre ; droite et gauche les enchainent et bouclent
    (de la derniere on revient a la premiere, et de la premiere on passe a la derniere). Le nombre et les numeros viennent de
    src/carnet.asm."""
    v.verifier("le carnet a trois pages", NB_PAGES, 3)
    v.verifier("autant de numeros de page que de pages", len(NUMEROS_DE_PAGE), NB_PAGES)
    v.verifier("les numeros de page vont de 0 a NB_PAGES - 1",
               sorted(NUMEROS_DE_PAGE.values()), list(range(NB_PAGES)))
    v.verifier("l'ordre : Decouvertes, Carte, Reglages",
               [n for n, _ in sorted(NUMEROS_DE_PAGE.items(), key=lambda kv: kv[1])],
               ["CARNET_PAGE_DECOUVERTES", "CARNET_PAGE_CARTE", "CARNET_PAGE_REGLAGES"])
    v.verifier("un titre par page", sorted(TITRES_DES_PAGES), sorted(NUMEROS_DE_PAGE))
    titres = [titre_de(n) for n, _ in sorted(NUMEROS_DE_PAGE.items(), key=lambda kv: kv[1])]
    v.verifier("trois titres differents et non vides", len(set(titres)) == NB_PAGES and all(titres), True)
    v.verifier("les pages retirees n'ont plus de fichier",
               [os.path.exists(os.path.join(RACINE, "src", "carnet", f)) for f in ("page1.asm", "page2.asm", "page5.asm")],
               [False, False, False])

    jeu = demarrer()
    avant = image(jeu)
    pos = jeu.position()
    ouvrir(jeu)
    v.verifier("ouverture : la premiere page", jeu.lire("wCarnetPage"), 0)
    # --- droite : les trois pages a la suite, puis retour a la premiere
    for i in range(NB_PAGES):
        v.verifier("droite, page %d : le numero" % (i + 1), jeu.lire("wCarnetPage"), i)
        v.verifier("droite, page %d : l'onglet" % (i + 1), onglet(jeu), titres[i])
        v.verifier("droite, page %d : le rappel du bas" % (i + 1), bas(jeu), "« %d/%d »" % (i + 1, NB_PAGES))
        v.verifier("droite, page %d : toujours le carnet" % (i + 1), (etat(jeu), jeu.lire("hCarnet")), (ETAT_CARNET, 1))
        v.verifier("droite, page %d : la file est videe" % (i + 1), jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
        tourner(jeu, "right")
    v.verifier("apres la derniere page : retour a la premiere", (jeu.lire("wCarnetPage"), onglet(jeu)), (0, titres[0]))
    # --- gauche : le meme chemin a l'envers (de la premiere on passe a la derniere)
    for i in range(NB_PAGES):
        attendu = NB_PAGES - 1 - i
        tourner(jeu, "left")
        v.verifier("gauche : page %d" % (attendu + 1), (jeu.lire("wCarnetPage"), onglet(jeu)), (attendu, titres[attendu]))
    v.verifier("trois fois a gauche : revenu a la premiere", jeu.lire("wCarnetPage"), 0)
    # --- tourner les pages n'a touche ni le decor ni le gendarme
    jeu.tenir("b", 3)
    jeu.attendre(5)
    v.verifier("B : retour a l'exploration", (etat(jeu), jeu.lire("hCarnet")), (ETAT_EXPLORATION, 0))
    v.verifier("apres trois pages : image identique pixel pour pixel", bool((image(jeu) == avant).all()), True)
    v.verifier("apres trois pages : le gendarme est ou il etait", jeu.position(), pos)
    # --- on rouvre toujours sur la premiere page
    ouvrir(jeu)
    v.verifier("reouverture : la premiere page", (jeu.lire("wCarnetPage"), onglet(jeu)), (0, titres[0]))
    jeu.fin()


def test_le_carnet_ne_s_ouvre_pas_pendant_un_minijeu(v):
    """Seul l'etat exploration propose Start (EssayerCarnet). L'etat mini-jeu est encore vide (T55) :
    on le pose a la main et on verifie que Start n'ouvre rien."""
    jeu = demarrer()
    jeu.pb.memory[jeu.adresse("hEtat")] = ETAT_MINIJEU
    jeu.attendre(3)
    v.verifier("mini-jeu en cours", etat(jeu), ETAT_MINIJEU)
    start(jeu)
    jeu.attendre(40)
    v.verifier("Start pendant un mini-jeu : pas de carnet", (etat(jeu), jeu.lire("hCarnet")), (ETAT_MINIJEU, 0))
    jeu.fin()
