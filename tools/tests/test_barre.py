"""T90 puis CARNET3 : la barre et le compteur de la page DECOUVERTES du carnet (src/carnet/barre.asm).

CARNET3 (26 nov. 2026) : la barre est en haut de la page Decouvertes (premiere page) ; elle dit « n sur N » puis « choses apprises »
(maquette validee par l'auteur : le total apparait) ; elle n'a plus de titre « VERS LE TRESOR » ; elle garde un repere « l'etoile » sous
la case ou elle passe FIN_POURCENT (70 %). Ce qui reste vrai de T90 (ticket #204) : la barre ne descend JAMAIS (elle montre ce qui est
gagne), et elle vit dans le carnet.

On verifie :
  - les trois moments (partie neuve, une mission faite, aventure finie) : le compte, les pixels, les tuiles de la rangee de la barre, le
    texte « n sur N », « choses apprises », l'etoile au bout. Captures docs/captures/T90-*.png (a regarder) ;
  - le calcul des pixels pour beaucoup de totaux : jamais plus de 120, 120 seulement quand tout est fait, au moins 1 des qu'une chose
    est faite, et jamais de recul quand le nombre de choses faites monte ;
  - une mission REJOUEE (elle repasse a l'etape 1, garde son appreciation) ne fait pas reculer le compte ; une mission pas encore
    finie ne compte pas ;
  - la barre ne deborde jamais : toutes les missions finies, ou plus de missions finies que d'episodes n'en comptent : le compte
    s'arrete au total, rien n'est ecrit au-dela de l'etoile, les textes restent dans leurs cases ;
  - le nombre en chiffres (0, 1, 9, 10, 99, 100, 128, 255) ;
  - une mission de plus dans un episode (une DONNEE, aucune ligne de code) : le nombre de choses faites ne bouge pas, la barre
    recule (60 -> 80 pixels sur 120 : 2 sur 3), et le texte dit « 2 sur 3 » ;
  - le repere des 70 % est a la bonne case (voir test_carnet_decouvertes.py).

Aucun numero du jeu n'est recopie : tuiles lues dans donnees/interface/police.txt, constantes de src/, missions et episodes lus
par les outils. Le total attendu est recalcule depuis donnees/episodes.
"""
import os
import re
import shutil
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes
from test_ecran import appeler
import test_carnet as tc
import test_episodes as te
from test_fin_jeu import fabriquer_une_copie_avec_une_mission_a_l_episode_2

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police  # noqa: E402

SRC = os.path.join(RACINE, "src")
CAPTURES = os.path.join(RACINE, "docs", "captures")
P = police.charger_police(os.path.join(RACINE, "donnees"))
BARRE = [P.noms["barre_%d" % k] for k in range(9)]
DEBUT = P.noms["barre_debut"]
ETOILE = P.symboles["pict_etoile"]
ESPACE = tc.CODES[" "]
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
BARRE_ASM = lire_constantes(os.path.join(SRC, "carnet", "barre.asm"), r"BARRE_[A-Z_]+")
LARGEUR, CELLULES = BARRE_ASM["BARRE_LARGEUR"], BARRE_ASM["BARRE_CELLULES"]
R_NOMBRE, R_LIBELLE, R_BARRE, R_MARQUE = (BARRE_ASM[n] for n in ("BARRE_RANGEE_NOMBRE", "BARRE_RANGEE_LIBELLE", "BARRE_RANGEE", "BARRE_RANGEE_MARQUE"))
COL_TITRE = BARRE_ASM["BARRE_COL_TITRE"]
MISSION_FINIE = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSION_FINIE")["MISSION_FINIE"]
MISSIONS_MAX = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
BANQUE_CARNET = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_CARNET")["BANQUE_CARNET"]
PAGE = tc.NUMEROS_DE_PAGE["CARNET_PAGE_DECOUVERTES"]


def texte_du_fichier(nom):
    """Un texte de src/carnet/barre.asm (jamais recopie ici)."""
    with open(os.path.join(SRC, "carnet", "barre.asm"), encoding="utf-8") as f:
        m = re.search(r'^%s:\s*db\s*"([^"]*)"' % nom, f.read(), re.M)
    assert m, "pas de texte %s dans barre.asm" % nom
    return m.group(1)


SUR, LIBELLE = texte_du_fichier("BarreTxtSur"), texte_du_fichier("BarreTxtLibelle")

# les missions de l'aventure de l'eleve, lues dans donnees/episodes (un episode avec un titre et au moins une mission)
MISSIONS_ELEVE = [n for e in te.TOUS if e.heros == "eleve" and e.missions for _, n in e.missions]
TOTAL = len(MISSIONS_ELEVE)


def montrer_la_banque(jeu):
    """La banque du carnet visible, pour que `appeler` puisse lancer une routine de la page : le registre ET hBanque (le jeu remet
    la banque que hBanque annonce)."""
    jeu.pb.memory[jeu.adresse("hBanque")] = BANQUE_CARNET
    jeu.pb.memory[0x2000] = BANQUE_CARNET


def pose(jeu, nom, valeur, index=0):
    jeu.pb.memory[jeu.adresse(nom) + index] = valeur


def ouvrir_page(jeu, finies=(), rejouees=(), commencees=(), heros="HEROS_ELEVE"):
    """L'eleve ouvre son carnet (la page Decouvertes, la premiere). `finies` : etape finie + appreciation ; `rejouees` : appreciation gardee mais etape 1
    (une mission qu'on refait) ; `commencees` : etape 3, sans appreciation (jamais finie)."""
    pose(jeu, "wHerosJoue", HEROS[heros])
    for m in finies:
        pose(jeu, "wMissionEtapes", MISSION_FINIE, m)
        pose(jeu, "wMissionNiveaux", 3, m)
    for m in rejouees:
        pose(jeu, "wMissionEtapes", 1, m)
        pose(jeu, "wMissionNiveaux", 2, m)
    for m in commencees:
        pose(jeu, "wMissionEtapes", 3, m)
    tc.ouvrir(jeu)
    for _ in range(PAGE):
        tc.tourner(jeu, "right")


def tuile(jeu, r, c):
    return jeu.pb.memory[tc.FENETRE + r * 32 + c]


def la_barre(jeu):
    """(bord, [15 cases], etoile, [ce qu'il y a de colonne 18 a 19]) de la rangee de la barre."""
    return (tuile(jeu, R_BARRE, 1), [tuile(jeu, R_BARRE, 2 + i) for i in range(CELLULES)], tuile(jeu, R_BARRE, 2 + CELLULES),
            [tuile(jeu, R_BARRE, c) for c in (18,)])


def cases_pour(pixels):
    """Les 15 tuiles attendues pour ce nombre de pixels : des pleines, une partielle, des vides."""
    out = []
    for i in range(CELLULES):
        out.append(BARRE[max(0, min(8, pixels - 8 * i))])
    return out


def pixels_attendus(faites, total):
    """La regle, ecrite a part du jeu : faites * largeur / total (entier inferieur), au moins 1 si une chose est faite."""
    if total == 0 or faites == 0:
        return 0
    return max(1, min(LARGEUR, faites * LARGEUR // total))


def lire_compte(jeu):
    return jeu.lire("wBarreFaites"), jeu.lire("wBarreTotal"), jeu.lire("wBarrePixels")


def verifier_page(v, jeu, nom, faites, total):
    px = pixels_attendus(faites, total)
    v.verifier(nom + " : le compte (faites, total, pixels)", lire_compte(jeu), (faites, total, px))
    bord, cases, etoile, apres = la_barre(jeu)
    v.verifier(nom + " : le bord, les 15 cases, l'etoile au bout", (bord, cases, etoile), (DEBUT, cases_pour(px), ETOILE))
    v.verifier(nom + " : rien apres l'etoile (colonne 18)", apres, [ESPACE])
    attendu = "%d%s%d" % (faites, SUR, total)
    v.verifier(nom + " : le compteur « n sur N »", tc.rangee(jeu, R_NOMBRE)[COL_TITRE:COL_TITRE + len(attendu)], attendu)
    v.verifier(nom + " : « choses apprises »", tc.rangee(jeu, R_LIBELLE)[COL_TITRE:COL_TITRE + len(LIBELLE)], LIBELLE)
    v.verifier(nom + " : le compteur tient dans sa rangee (colonne 19 = le cadre)", tuile(jeu, R_NOMBRE, 19) in (ESPACE, P.noms["cadre_d"]), True)
    mot_interdit = [m for m in ("reste", "manque", "encore", "mission", "reussi", "echec", "échec", "réussi") if m in (tc.rangee(jeu, R_NOMBRE) + tc.rangee(jeu, R_LIBELLE)).lower()]
    v.verifier(nom + " : jamais ce qui manque, jamais « mission », aucun mot de reussite ni d'echec", mot_interdit, [])


def capture(jeu, nom):
    jeu.photo(nom)
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(CAPTURES, nom + ".png"))


def test_les_trois_moments(v):
    v.verifier("l'aventure de l'eleve a des missions (sinon la barre n'a rien a compter)", TOTAL >= 2, True)
    for nom, finies in (("T90-1-partie-neuve", ()), ("T90-2-une-mission", MISSIONS_ELEVE[:1]), ("T90-3-aventure-finie", MISSIONS_ELEVE)):
        jeu = tc.demarrer()
        ouvrir_page(jeu, finies=finies)
        verifier_page(v, jeu, nom, len(finies), TOTAL)
        v.verifier(nom + " : le carnet est bien sur la page Decouvertes", jeu.lire("wCarnetPage"), PAGE)
        capture(jeu, nom)
        jeu.fin()


def test_la_barre_n_est_que_sur_la_page_decouvertes_et_vide_pour_les_autres(v):
    jeu = tc.demarrer()
    ouvrir_page(jeu, finies=MISSIONS_ELEVE[:1])
    v.verifier("page Decouvertes : la barre est la", [tuile(jeu, R_BARRE, c) for c in range(1, 19)].count(DEBUT), 1)
    for nom in ("CARNET_PAGE_CARTE", "CARNET_PAGE_REGLAGES"):
        tc.tourner(jeu, "right")
        v.verifier("page %s : pas de barre" % nom, [tuile(jeu, R_BARRE, c) for c in range(1, 19)].count(DEBUT), 0)
    jeu.fin()
    for heros in ("HEROS_GENDARME", "HEROS_EDUCATRICE", "HEROS_ROUXY"):
        # la page lit les episodes du heros joue : son total est celui des missions de SES episodes (donnees/episodes), rien de fini
        total = len([n for e in te.TOUS if e.heros == heros[len("HEROS_"):].lower() and e.missions for _, n in e.missions])
        jeu = tc.demarrer()
        ouvrir_page(jeu, heros=heros)
        attendu = "0%s%d" % (SUR, total)
        v.verifier(heros + " : « 0 sur N », N = les missions de SES episodes",
                   (lire_compte(jeu)[:2], tc.rangee(jeu, R_NOMBRE)[COL_TITRE:COL_TITRE + len(attendu)]), ((0, total), attendu))
        v.verifier(heros + " : barre vide", la_barre(jeu)[1], [BARRE[0]] * CELLULES)
        jeu.fin()


def test_le_calcul_des_pixels(v):
    jeu = tc.demarrer()
    montrer_la_banque(jeu)
    faux, vus = [], 0
    for total in (1, 2, 3, 4, 7, 10, 13, 40, 99, 127, 128):
        avant = -1
        for faites in range(0, total + 1):
            pose(jeu, "wBarreTotal", total)
            pose(jeu, "wBarreFaites", faites)
            pose(jeu, "wBarrePixels", 255)
            appeler(jeu, "BarrePixelsCalculer")
            px = jeu.lire("wBarrePixels")
            vus += 1
            if px != pixels_attendus(faites, total):
                faux.append(("pixels", faites, total, px))
            if px < avant:
                faux.append(("recul", faites, total, px))
            if px > LARGEUR or (px == LARGEUR and faites != total) or (faites > 0 and px == 0):
                faux.append(("borne", faites, total, px))
            avant = px
    v.verifier("%d couples (faites, total) : pixels exacts, jamais de recul, jamais plus de %d, plein seulement a la fin" % (vus, LARGEUR), faux, [])
    # trop de choses faites pour le total (ne doit pas arriver, mais la barre ne deborde pas)
    pose(jeu, "wBarreTotal", 5)
    pose(jeu, "wBarreFaites", 9)
    appeler(jeu, "BarrePixelsCalculer")
    v.verifier("plus de choses faites que de choses a faire : la barre s'arrete a pleine", jeu.lire("wBarrePixels"), LARGEUR)
    pose(jeu, "wBarreTotal", 0)
    pose(jeu, "wBarreFaites", 0)
    appeler(jeu, "BarrePixelsCalculer")
    v.verifier("aucune mission : barre vide, pas de division par zero", jeu.lire("wBarrePixels"), 0)
    jeu.fin()


def test_une_mission_rejouee_ne_fait_pas_reculer(v):
    premiere, seconde = MISSIONS_ELEVE[0], MISSIONS_ELEVE[1]
    jeu = tc.demarrer()
    ouvrir_page(jeu, finies=[premiere, seconde])
    avant = lire_compte(jeu)
    jeu.tenir("b", 3)
    jeu.attendre(10)
    # le joueur rejoue la premiere : la mission repasse a l'etape 1 (CmdMission), son appreciation reste
    pose(jeu, "wMissionEtapes", 1, premiere)
    pose(jeu, "wMissionEnCours", premiere)
    pose(jeu, "wMissionEtape", 1)
    tc.ouvrir(jeu)
    apres = lire_compte(jeu)
    v.verifier("une mission rejouee reste comptee (faites, total, pixels inchanges)", apres, avant)
    v.verifier("le texte n'a pas reculé non plus", tc.texte(jeu, R_NOMBRE, COL_TITRE), "%d%s%d" % (avant[0], SUR, avant[1]))
    jeu.fin()
    # une mission commencee et jamais finie ne compte pas
    jeu = tc.demarrer()
    ouvrir_page(jeu, finies=[premiere], commencees=[seconde])
    v.verifier("une mission commencee, pas finie : pas comptee", lire_compte(jeu)[0], 1)
    jeu.fin()


def test_la_barre_ne_deborde_jamais(v):
    jeu = tc.demarrer()
    ouvrir_page(jeu, finies=range(MISSIONS_MAX))     # TOUTES les missions possibles finies : bien plus que celles des episodes
    faites, total, px = lire_compte(jeu)
    v.verifier("tout fini : le compte s'arrete au total des episodes", (faites, total, px), (TOTAL, TOTAL, LARGEUR))
    bord, cases, etoile, apres = la_barre(jeu)
    v.verifier("tout fini : 15 cases pleines, l'etoile, rien apres", (cases, etoile, apres), ([BARRE[8]] * CELLULES, ETOILE, [ESPACE]))
    # les rangees voisines ne sont pas mordues : le bord gauche (colonne 0) et droit (colonne 19) sont ceux du cadre
    cadre = {P.noms["cadre_g"], P.noms["cadre_d"]}
    v.verifier("tout fini : le cadre est intact", [tuile(jeu, r, c) in cadre for r in (R_NOMBRE, R_LIBELLE, R_BARRE, R_MARQUE) for c in (0, 19)], [True] * 8)
    v.verifier("tout fini : la rangee 16 (sous le texte) est vide", {tuile(jeu, 16, c) for c in range(1, 19)}, {ESPACE})
    capture(jeu, "T90-4-tout-fini-au-maximum")
    jeu.fin()
    jeu = tc.demarrer()
    ouvrir_page(jeu)
    bord, cases, etoile, apres = la_barre(jeu)
    v.verifier("rien fini : 15 cases vides, l'etoile, rien apres", (cases, etoile, apres), ([BARRE[0]] * CELLULES, ETOILE, [ESPACE]))
    jeu.fin()


def test_le_nombre_en_chiffres(v):
    jeu = tc.demarrer()
    montrer_la_banque(jeu)
    tampon = jeu.adresse("wBarreTexte")
    for n in (0, 1, 9, 10, 11, 99, 100, 101, 128, 200, 255):
        for i in range(20):
            jeu.pb.memory[tampon + i] = 0xEE
        appeler(jeu, "BarreNombre", A=n, HL=tampon)
        lu = []
        for i in range(20):
            o = jeu.pb.memory[tampon + i]
            if o == 0xEE:
                break
            lu.append(tc.DECODE.get(o, "?"))
        v.verifier("BarreNombre(%d)" % n, "".join(lu), str(n))
    jeu.fin()


def test_une_mission_de_plus_fait_reculer_la_barre_pas_le_nombre(v):
    with tempfile.TemporaryDirectory(prefix="t90_") as dossier:
        rom, sym = fabriquer_une_copie_avec_une_mission_a_l_episode_2(dossier)
        jeu = Jeu(rom=rom, sym=sym)
        jeu.attendre(180)
        ouvrir_page(jeu, finies=MISSIONS_ELEVE)
        faites, total, px = lire_compte(jeu)
        v.verifier("la copie a UNE mission de plus (une donnee, aucune ligne de code)", total, TOTAL + 1)
        v.verifier("le nombre de choses faites n'a pas bouge", faites, TOTAL)
        v.verifier("la barre a RECULE : elle n'est plus pleine", px, pixels_attendus(TOTAL, TOTAL + 1))
        v.verifier("la barre a recule d'au moins une case", px < LARGEUR, True)
        verifier_page(v, jeu, "copie avec une mission de plus", TOTAL, TOTAL + 1)
        v.verifier("le texte dit toujours le meme nombre, sur un total plus grand", tc.rangee(jeu, R_NOMBRE)[COL_TITRE:COL_TITRE + len(str(TOTAL)) + len(SUR) + len(str(TOTAL + 1))], "%d%s%d" % (TOTAL, SUR, TOTAL + 1))
        capture(jeu, "T90-5-une-mission-de-plus")
        jeu.fin()
