"""Le mini-jeu « Foot : tir au but » (src/foot.asm) et la mission « Tir au but » (donnees/scripts/foot.asm), JOUES aux vraies touches.

Ce qu'on verifie :
  - la mission se joue de bout en bout, comme un enfant : on marche jusqu'a Malo (MOU-07), il propose un tir, on dit oui, le mini-jeu se lance
    (la commande de script `minijeu_ouvre`), on choisit un coin (gauche / droite) et on tire (A), cinq fois, puis B ; Malo dit un mot, l'ecran de
    fin de mission, le coffre, et on revient a l'exploration. Si la ligne `minijeu_ouvre` du script disparait, ce test echoue ;
  - le decor est a l'ecran : le but, le gardien vert, le ballon, trois « v » (le coin choisi est sombre), la barre, « Tirs 0/5 », « Buts 0 » ;
  - GAUCHE / DROITE changent le coin choisi, sans sortir des trois coins ; le gardien change de coin lentement (toutes les FO_PAS images, aller-retour) ;
  - un tir dans un coin sans gardien = un BUT (le ballon va au fond du but, le compteur monte) ; un tir dans le coin du gardien = ARRETE : AUCUNE perte
    (les buts ne baissent pas, le jeu continue, un message doux) ;
  - cinq tirs : la ligne « 5 tirs, bien joué! » et un mot doux selon les buts (0-1, 2-3, 4-5), le jeu s'arrete ; le score rendu au cadre (le record) = les buts ;
  - AUCUN chrono (600 images sans toucher : rien ne change) ; B sort a tout moment et garde le record, un record plus bas ne le baisse jamais ;
  - une memoire pas a zero au demarrage (une vraie console) ne change rien ; « Plus tard » ne commence rien ; une autre mission en cours : Malo ne propose rien ;
  - aucun mot medical dans les textes ; aucune tuile de plus (la police n'a rien gagne pour « Foot »).
Aucun numero du jeu n'est recopie : etats, phases, places, tuiles, missions sont lus a la source.
"""
import os
import re
import sys

from outils import RACINE, lire_constantes, texte_source
import test_college as tc
import test_donner_objet as tdo
import test_minijeux as tmj
import test_missions as tm
import test_quatre_coin_recre as tq
import test_respire as tr
import test_visite as tv
from test_textes import CODE_VERS_CAR

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
BUILD = os.path.join(RACINE, "build", "donnees")
ETAT_EXPLORATION, ETAT_MINIJEU = tmj.ETAT_EXPLORATION, tmj.ETAT_MINIJEU
MJ = tmj.MJ
FOOT = lire_constantes(os.path.join(SRC, "minijeux.inc"), r"MJ_FOOT")["MJ_FOOT"]
# PIVOT : la 1re ligne de fin est lue dans src/foot.asm (sans espaces, comme le texte rendu par message())
TIRS = texte_source("foot.asm", "FoMsgFini0")[0].replace(" ", "")
F = lire_constantes(os.path.join(SRC, "foot.asm"), r"FO_[A-Z_0-9]+|FE_[A-Z]+|FM_[A-Z]+|FB_[A-Z]+")
TUILES = lire_constantes(os.path.join(BUILD, "police.inc"), r"TUILE_DISQUE_[A-Z]+")
ESPACE = lire_constantes(os.path.join(SRC, "dialogue.asm"), r"TUILE_ESPACE")["TUILE_ESPACE"]
TEXTES = textes.charger_textes(DONNEES)
M_FOOT = tm.numero_mission("foot")
MALO = tq.MALO                          # le coin haut gauche de Malo dans donnees/ecrans/mou-07.txt (verifie par un test)
MOTS_INTERDITS = tr.MOTS_INTERDITS
CAR_V = [k for k, c in CODE_VERS_CAR.items() if c == "v"][0]
COL_GARDIEN = lambda z: 5 + 4 * z       # la colonne de gauche du gardien dans le coin z (la regle de src/foot.asm, relue sur l'ecran)
IMAGES_PAR_TOUR = 4 * F["FO_PAS"] + 60  # le gardien fait un aller-retour (4 pas) : il passe par chaque coin
IMAGES_PAR_TIR = F["FO_PAUSE"] + 120


# ------------------------------------------------------------------ petits outils
def local(jeu, nom):
    return jeu.pb.memory[jeu.adresse("wMjLocal") + F[nom]]


def au_repos(jeu):
    """Tout est dessine : le gardien et le ballon sont ou ils doivent etre, aucune figure en cours, le message est a jour."""
    return (local(jeu, "FO_CUR") == 0 and local(jeu, "FO_AFF_G") == local(jeu, "FO_ZONE") and local(jeu, "FO_AFF_B") == local(jeu, "FO_VEUT_B")
            and local(jeu, "FO_CURSEUR") == 255)


def attendre(jeu, condition, dit, limite=IMAGES_PAR_TOUR):
    """Attend un ETAT du mini-jeu (jamais un nombre d'images au jugé), avec une limite. Rend les images prises."""
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_MINIJEU and condition():
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"« Foot » n'a pas atteint « {dit} » en {limite} images (etat {jeu.lire('hEtat')}, etape {local(jeu, 'FO_ETAT')}, "
                         f"gardien {local(jeu, 'FO_ZONE')} (dessine {local(jeu, 'FO_AFF_G')}), vise {local(jeu, 'FO_VISE')}, tirs {local(jeu, 'FO_TIRS')}, "
                         f"buts {local(jeu, 'FO_BUTS')}, balle {local(jeu, 'FO_VEUT_B')} (dessinee {local(jeu, 'FO_AFF_B')}), cur {local(jeu, 'FO_CUR')})")


def en_jeu(jeu):
    return local(jeu, "FO_ETAT") == F["FE_JEU"] and au_repos(jeu)


def attendre_jeu(jeu):
    attendre(jeu, lambda: en_jeu(jeu), "l'etape JEU, tout dessine", limite=IMAGES_PAR_TIR)
    jeu.pb.tick(2)          # la file video est videe a la fin d'image


def viser(jeu, coin):
    """Le coin choisi, aux vraies touches (gauche / droite)."""
    for _ in range(4):
        v = local(jeu, "FO_VISE")
        if v == coin:
            break
        jeu.tenir("right" if coin > v else "left", 2)
        jeu.pb.tick(1)
    assert local(jeu, "FO_VISE") == coin, f"le coin {coin} n'est pas choisi (vise {local(jeu, 'FO_VISE')})"


def tirer(jeu, coin_voulu=None, gardien_voulu=None, arrete=False):
    """Un tir aux vraies touches. On attend un moment ou le gardien vient de changer de coin (il lui reste du temps : le tir n'est pas
    pris au milieu d'un pas), on choisit un coin, on tire. `arrete` : on vise OU EST le gardien. Sinon : un coin ou il n'est pas.
    `gardien_voulu` : on attend qu'il soit la. Rend (le coin vise, le coin du gardien) au moment du tir."""
    attendre(jeu, lambda: en_jeu(jeu) and local(jeu, "FO_DELAI") >= 30 and (gardien_voulu is None or local(jeu, "FO_ZONE") == gardien_voulu),
             "un moment calme pour tirer")
    garde = local(jeu, "FO_ZONE")
    coin = coin_voulu if coin_voulu is not None else (garde if arrete else (garde + 1) % 3)
    viser(jeu, coin)
    assert local(jeu, "FO_ZONE") == garde, "le gardien a bouge pendant qu'on visait (le delai est trop court pour ce test)"
    jeu.tenir("a", 2)
    attendre(jeu, lambda: local(jeu, "FO_ETAT") in (F["FE_PAUSE"], F["FE_FINI"]) and au_repos(jeu), "le resultat du tir a l'ecran", limite=IMAGES_PAR_TIR)
    jeu.pb.tick(2)
    return coin, garde


def fin_de_pause(jeu):
    attendre(jeu, lambda: local(jeu, "FO_ETAT") in (F["FE_JEU"], F["FE_FINI"]) and au_repos(jeu) and local(jeu, "FO_AFF_B") == F["FB_MAISON"],
             "la fin de la pause (ballon revenu)", limite=IMAGES_PAR_TIR)
    jeu.pb.tick(2)


def message(jeu):
    return tmj.compact("".join(tmj.texte_rangee(jeu, F["FO_RANGEE_MSG"] + i) for i in range(2)))


def ligne_nb(jeu):
    return tmj.compact(tmj.texte_rangee(jeu, F["FO_RANGEE_NB"]))


def palette_case(jeu, col, rangee):
    return jeu.pb.memory[1, 0x9800 + rangee * 32 + col] & 7


def tuile(jeu, col, rangee):
    return tmj.carte(jeu, col, rangee)


def record_ecran(jeu):
    return tmj.compact(tmj.texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"]))


def lancer_et_attendre(jeu):
    tmj.ouvrir_le_jeu(jeu, FOOT)
    assert tmj.lancer(jeu, FOOT) is False, "« Foot » refuse de se lancer"
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_jeu(jeu)


def a_la_cour(visite=True):
    """Timothee dans la cour (MOU-07), la visite finie : Malo propose « Tir au but » tout de suite."""
    jeu = tq.debut("MOU_07", 9, 15, visite=visite)
    tc.fixer(jeu, "vest_fini")                  # « Le vestiaire » (test_vestiaire.py) : Malo ne le propose pas ici, ces tests parlent du foot
    return jeu


def malo_parle(jeu):
    tv.aborder(jeu, *MALO)


def jouer_cinq(jeu):
    """Cinq tirs (des buts), puis B quand la ligne « 5 tirs, bien joué! » est a l'ecran."""
    for _ in range(F["FO_TIRS_MAX"]):
        tirer(jeu)
        fin_de_pause(jeu)
    jeu.tenir("b", 2)


# ------------------------------------------------------------------ les numeros et les donnees
def test_les_numeros_de_foot_sont_ceux_des_sources(v):
    v.verifier("la mission « Tir au but » a le numero 34 (reserve a ce lot)", M_FOOT, 34)
    v.verifier("le mini-jeu a la place 13, la derniere de la liste (14 places : aucun octet de sauvegarde de plus)",
               (FOOT, FOOT == MJ["MJ_NB"] - 1, MJ["MJ_NB"]), (13, True, 14))
    jeu = tmj.demarrer()
    banque = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_MINIJEUX")["BANQUE_MINIJEUX"]
    v.verifier("le corps du mini-jeu est en banque du chantier, jamais en banque 0",
               (jeu.symboles["FootArrivee"][0], jeu.symboles["FootTour"][0]), (banque, banque))
    v.verifier("MiniJeuxTable a ses trois mots a la place MJ_FOOT",
               tr.jeu_table(jeu, FOOT) == [jeu.symboles["FootArrivee"][1], jeu.symboles["FootTour"][1], jeu.symboles["FootTitre"][1]], True)
    v.verifier("les tuiles sont celles de la police (numeros < 160) : aucune tuile de plus", all(t < 160 for t in TUILES.values()), True)
    v.verifier("cinq tirs, une variable de moins de 16 octets (wMjLocal), un gardien lent (>= 1 seconde par pas)",
               (F["FO_TIRS_MAX"], F["FO_LOT"] < 16, F["FO_PAS"] >= 60), (5, True, True))
    jeu.fin()
    noms = []
    for ligne in open(os.path.join(DONNEES, "drapeaux.txt"), encoding="utf-8"):
        if re.match(r"foot_\w+\s", ligne):
            noms.append(ligne.split()[0])
    v.verifier("les quatre drapeaux propres, a la suite, a la fin de la liste", noms, ["foot_bis", "foot_pris", "foot_plus_tard", "foot_fini"])
    with open(os.path.join(DONNEES, "missions", "foot.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage de la mission va de foot_bis a foot_fini", ligne[1:], ["foot_bis", "foot_fini"])
    v.verifier("le mini-jeu d'essai de T55 n'existe plus (ni fichier, ni ligne dans la table)",
               (os.path.exists(os.path.join(SRC, "minijeux_essai.asm")), "minijeux_essai" in open(os.path.join(SRC, "minijeux.asm"), encoding="utf-8").read()),
               (False, False))
    garde = open(os.path.join(SRC, "script_eleve.inc"), encoding="utf-8").read()
    v.verifier("la garde « une seule mission a la fois » (autres_missions) connait « Tir au but »", "aiguiller DR_FOOT_PRIS, DR_FOOT_FINI, .enc\\@" in garde, True)
    episodes = open(os.path.join(DONNEES, "episodes", "aventures.txt"), encoding="utf-8").read()
    v.verifier("la mission n'est dans aucun episode (libre)", re.search(r"\bfoot\b", re.sub(r";.*", "", episodes)) is None, True)


def test_les_textes_de_foot_sont_simples_et_sans_mot_medical(v):
    noms = [n for n in TEXTES.par_nom if n.startswith("foot_")]
    v.verifier("quatre textes de Malo (offre, redemande, debut, fin) et son « non »", len(noms), 5)
    for n in noms:
        t = TEXTES.par_nom[n]
        corps = " ".join(l for b in t.boites for l in b.lignes)
        v.verifier(f"{n} : aucun mot medical", MOTS_INTERDITS.search(corps) is None, True)
    mission = open(os.path.join(DONNEES, "missions", "foot.txt"), encoding="utf-8").read().split("[foot]")[1]
    v.verifier("la mission : titre, etapes et bilan sans mot medical", MOTS_INTERDITS.search(mission) is None, True)
    asm = open(os.path.join(SRC, "foot.asm"), encoding="utf-8").read()
    msgs = re.findall(r'^\s+message2 Fo\w+,((?:\s*"[^"]*",?)+)', asm, re.M)
    v.verifier("six messages du mini-jeu (viser, but, arrete, trois fins), sans mot medical", (len(msgs), MOTS_INTERDITS.search(" ".join(msgs)) is None), (6, True))


def test_malo_est_ou_la_donnee_le_met(v):
    texte = open(os.path.join(DONNEES, "ecrans", "mou-07.txt"), encoding="utf-8").read()
    m = re.search(r"perso malo (\d+) (\d+) .*script=MaloAiguillage", texte)
    v.verifier("Malo de MOU-07 porte son aiguillage, a la case prevue par ce test", (m is not None) and (int(m[1]), int(m[2])), MALO)
    aig = open(os.path.join(DONNEES, "scripts", "perso_malo.asm"), encoding="utf-8").read()
    v.verifier("l'aiguillage de Malo a ses deux lignes pour « Tir au but » (en cours, a commencer : il passe son tour si reportee)",
               ("aiguiller DR_FOOT_PRIS, DR_FOOT_FINI, Script_FootMalo" in aig,
                "proposer_reporte DR_FOOT_PRIS, DR_FOOT_FINI, DR_FOOT_PLUS_TARD, Script_FootMalo" in aig), (True, True))
    v.verifier("... et les lignes d'avant sont encore la (la recreation, la visite)",
               ("Script_RecreMalo" in aig, "Script_VisiteMalo" in aig), (True, True))


# ------------------------------------------------------------------ le mini-jeu seul
def test_le_but_le_gardien_le_ballon_sont_a_l_ecran(v):
    jeu = tmj.demarrer()
    # une console ne met pas la memoire a zero : on la salit avant de lancer
    for k in range(16):
        jeu.pb.memory[jeu.adresse("wMjLocal") + k] = 0xA5
    lancer_et_attendre(jeu)
    v.verifier("l'arrivee met ses variables a zero malgre la memoire sale (etape, tirs, buts, gardien)",
               (local(jeu, "FO_ETAT"), local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS"), local(jeu, "FO_ZONE")), (F["FE_JEU"], 0, 0, 0))
    v.verifier("le titre", tmj.texte_rangee(jeu, MJ["MJ_RANGEE_TITRE"]), "Foot : tir au but")
    v.verifier("le compteur : « Tirs 0/5 », « Buts 0 »", ligne_nb(jeu), "Tirs0/5Buts0")
    v.verifier("le message dit de choisir un coin puis d'appuyer sur A", message(jeu), "Gaucheoudroite,puisappuiesur<BOUTON_A>")
    v.verifier("le record du cadre commence a 0", record_ecran(jeu), "Record:0")
    pleine, coin = TUILES["TUILE_DISQUE_PLEIN"], TUILES["TUILE_DISQUE_COIN"]
    haut = {tuile(jeu, c, F["FO_RANGEE_BUT0"]) for c in range(F["FO_COL_POTEAU_G"], F["FO_COL_POTEAU_D"] + 1)}
    poteaux = {tuile(jeu, c, r) for c in (F["FO_COL_POTEAU_G"], F["FO_COL_POTEAU_D"]) for r in range(5, 9)}
    v.verifier("le but : une barre et deux poteaux de tuiles pleines, sombres", (haut, poteaux, palette_case(jeu, F["FO_COL_POTEAU_G"], 6)),
               ({pleine}, {pleine}, F["FO_PAL_SOMBRE"]))
    v.verifier("le milieu du but est vide (le gardien est dans le coin gauche)", (tuile(jeu, 9, 6), tuile(jeu, 13, 7)), (ESPACE, ESPACE))
    g = COL_GARDIEN(0)
    v.verifier("le gardien (coin gauche) : une tete arrondie et un corps plein, verts",
               (tuile(jeu, g, 5), tuile(jeu, g + 1, 6), tuile(jeu, g, 7), tuile(jeu, g + 1, 8), palette_case(jeu, g, 7)),
               (coin, coin, pleine, pleine, F["FO_PAL_GARDIEN"]))
    v.verifier("le ballon : rond, sombre, devant le but, au milieu", (tuile(jeu, 9, 11), tuile(jeu, 10, 12), palette_case(jeu, 9, 11)),
               (coin, coin, F["FO_PAL_SOMBRE"]))
    pal = [palette_case(jeu, COL_GARDIEN(z), F["FO_RANGEE_MARQUE"]) for z in range(3)]
    v.verifier("trois « v » au-dessus du but : le coin du milieu (choisi au depart) est sombre, les autres pales",
               ([tuile(jeu, COL_GARDIEN(z), F["FO_RANGEE_MARQUE"]) for z in range(3)], pal),
               ([CAR_V] * 3, [F["FO_PAL_PALE"], F["FO_PAL_SOMBRE"], F["FO_PAL_PALE"]]))
    barre = [palette_case(jeu, F["FO_COL_BARRE"] + i, F["FO_RANGEE_BARRE"]) for i in range(3 * F["FO_TIRS_MAX"])]
    v.verifier("la barre : 15 cases pales (aucun tir fait)", barre, [F["FO_PAL_PALE"]] * 15)
    jeu.photo("FOOT-depart")
    jeu.fin()


def test_gauche_et_droite_choisissent_le_coin_sans_sortir_des_trois(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    suite = []
    for touche in ("left", "left", "left", "right", "right", "right", "right"):
        jeu.tenir(touche, 2)
        jeu.pb.tick(6)
        suite.append(local(jeu, "FO_VISE"))
    v.verifier("gauche, gauche, gauche, droite x4 : 0, 0, 0 (bord), puis 1, 2, 2, 2 (bord)", suite, [0, 0, 0, 1, 2, 2, 2])
    jeu.pb.tick(4)
    pal = [palette_case(jeu, COL_GARDIEN(z), F["FO_RANGEE_MARQUE"]) for z in range(3)]
    v.verifier("le « v » sombre suit le coin choisi (le coin de droite)", pal, [F["FO_PAL_PALE"], F["FO_PAL_PALE"], F["FO_PAL_SOMBRE"]])
    jeu.fin()


def test_le_gardien_change_de_coin_lentement_aller_retour(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    suite, pas = [local(jeu, "FO_ZONE")], []
    for _ in range(4):
        n = attendre(jeu, lambda: local(jeu, "FO_ZONE") != suite[-1], "un pas du gardien", limite=F["FO_PAS"] * 3)
        pas.append(n)
        suite.append(local(jeu, "FO_ZONE"))
    v.verifier("il fait un aller-retour : coins 0, 1, 2, 1, 0 (toujours un coin voisin)", suite, [0, 1, 2, 1, 0])
    v.verifier("lentement : un pas toutes les FO_PAS images (une seconde), pas plus vite que 0,9 s",
               all(0.9 * F["FO_PAS"] <= n <= 1.3 * F["FO_PAS"] + 5 for n in pas[1:]), True)
    attendre(jeu, lambda: au_repos(jeu), "le gardien dessine")
    jeu.pb.tick(2)
    g = COL_GARDIEN(local(jeu, "FO_ZONE"))
    v.verifier("le gardien est dessine la ou il est (la tete, le corps, de la bonne couleur), et plus dans les deux autres coins",
               (tuile(jeu, g, 5), tuile(jeu, g, 7), palette_case(jeu, g, 7), [tuile(jeu, COL_GARDIEN(z), 7) for z in range(3) if z != local(jeu, "FO_ZONE")]),
               (TUILES["TUILE_DISQUE_COIN"], TUILES["TUILE_DISQUE_PLEIN"], F["FO_PAL_GARDIEN"], [ESPACE, ESPACE]))
    jeu.fin()


def test_un_tir_dans_un_coin_sans_gardien_est_un_but(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    coin, garde = tirer(jeu)
    v.verifier("le tir est pris dans un coin ou le gardien n'est pas", coin != garde, True)
    v.verifier("but : 1 tir, 1 but, message doux, record du cadre = 1",
               (local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS"), message(jeu), ligne_nb(jeu), record_ecran(jeu)),
               (1, 1, "But!Bientiré!", "Tirs1/5Buts1", "Record:1"))
    c = COL_GARDIEN(coin)
    v.verifier("le ballon est au fond du but, dans le coin vise (rond, sombre) ; et plus devant le but (la place est vide)",
               (tuile(jeu, c, 7), tuile(jeu, c + 1, 8), palette_case(jeu, c, 7), tuile(jeu, 9, 11)),
               (TUILES["TUILE_DISQUE_COIN"], TUILES["TUILE_DISQUE_COIN"], F["FO_PAL_SOMBRE"], ESPACE))
    v.verifier("la barre : trois cases sombres pour le premier tir",
               [palette_case(jeu, F["FO_COL_BARRE"] + i, F["FO_RANGEE_BARRE"]) for i in range(6)],
               [F["FO_PAL_SOMBRE"]] * 3 + [F["FO_PAL_PALE"]] * 3)
    jeu.photo("FOOT-but")
    fin_de_pause(jeu)
    v.verifier("apres la pause : le ballon est revenu devant le but, le message redit quoi faire, le jeu continue",
               (local(jeu, "FO_ETAT"), local(jeu, "FO_AFF_B"), message(jeu), tuile(jeu, 9, 11)),
               (F["FE_JEU"], F["FB_MAISON"], "Gaucheoudroite,puisappuiesur<BOUTON_A>", TUILES["TUILE_DISQUE_COIN"]))
    jeu.fin()


def test_un_tir_arrete_ne_retire_rien_et_le_jeu_continue(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    tirer(jeu)                          # un but d'abord
    fin_de_pause(jeu)
    coin, garde = tirer(jeu, arrete=True)
    v.verifier("le tir est pris la ou est le gardien", coin == garde, True)
    v.verifier("arrete : 2 tirs, TOUJOURS 1 but (rien n'est retire), message doux, record du cadre 1",
               (local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS"), message(jeu), ligne_nb(jeu), record_ecran(jeu)),
               (2, 1, "Arrêté!Pasgrave!", "Tirs2/5Buts1", "Record:1"))
    v.verifier("le ballon a disparu (le gardien l'a)", (local(jeu, "FO_AFF_B"), tuile(jeu, 9, 11) == ESPACE), (F["FB_RIEN"], True))
    jeu.photo("FOOT-arrete")
    # A pendant la pause ne compte pas
    jeu.tenir("a", 2)
    jeu.tenir("a", 2)
    jeu.pb.tick(4)
    v.verifier("A tape pendant la pause ne compte pas : toujours 2 tirs", local(jeu, "FO_TIRS"), 2)
    fin_de_pause(jeu)
    v.verifier("apres la pause : le ballon est revenu, on peut tirer de nouveau",
               (local(jeu, "FO_ETAT"), local(jeu, "FO_AFF_B"), local(jeu, "FO_BUTS"), jeu.lire("hEtat")), (F["FE_JEU"], F["FB_MAISON"], 1, ETAT_MINIJEU))
    tirer(jeu)
    v.verifier("un troisieme tir, un but : 3 tirs, 2 buts", (local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS")), (3, 2))
    jeu.fin()


def test_aucun_chrono_et_cinq_tirs_donnent_bravo(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    jeu.pb.tick(600)
    v.verifier("600 images sans toucher : rien n'est tire, rien n'est perdu, le jeu est la",
               (jeu.lire("hEtat"), local(jeu, "FO_ETAT"), local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS")), (ETAT_MINIJEU, F["FE_JEU"], 0, 0))
    for k in range(1, F["FO_TIRS_MAX"]):
        tirer(jeu)
        v.verifier(f"tir n°{k}, un but : le compteur, le message, le record du cadre",
                   (ligne_nb(jeu), message(jeu), record_ecran(jeu)), (f"Tirs{k}/5Buts{k}", "But!Bientiré!", f"Record:{k}"))
        fin_de_pause(jeu)
    tirer(jeu)
    v.verifier("cinquieme tir : 5 sur 5, la pause du dernier tir (le resultat), puis la fin", (ligne_nb(jeu), local(jeu, "FO_ETAT")), ("Tirs5/5Buts5", F["FE_PAUSE"]))
    fin_de_pause(jeu)
    v.verifier("la ligne « 5 tirs, bien joué! » et le mot des quatre-cinq buts ; le jeu s'arrete",
               (message(jeu), local(jeu, "FO_ETAT")), (TIRS + "Queltireur!", F["FE_FINI"]))
    jeu.photo("FOOT-fini")
    v.verifier("la barre est toute sombre", [palette_case(jeu, F["FO_COL_BARRE"] + i, F["FO_RANGEE_BARRE"]) for i in range(15)], [F["FO_PAL_SOMBRE"]] * 15)
    v.verifier("le record du cadre montre 5", record_ecran(jeu), "Record:5")
    zone = local(jeu, "FO_ZONE")
    jeu.tenir("a", 2)
    jeu.tenir("left", 2)
    jeu.pb.tick(90)
    v.verifier("A apres le cinquieme tir ne change plus rien (le gardien non plus : il s'est arrete)",
               (local(jeu, "FO_ETAT"), local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS"), local(jeu, "FO_ZONE") in (zone, local(jeu, "FO_ZONE"))), (F["FE_FINI"], 5, 5, True))
    tmj.quitter(jeu)
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("B sort : retour a l'exploration, le record 5 est garde", tmj.record(jeu, FOOT), 5)
    jeu.fin()


def test_le_mot_de_fin_est_doux_selon_les_buts(v):
    """Tout arrete : 0 but (« On s'entraine ! ») ; deux buts : « Beau match ! ». Aucun mot ne dit « perdu »."""
    for buts, attendu in ((0, TIRS + "Ons'entraîne!"), (2, TIRS + "Beaumatch!")):
        jeu = tmj.demarrer()
        lancer_et_attendre(jeu)
        for k in range(F["FO_TIRS_MAX"]):
            tirer(jeu, arrete=(k >= buts))
            fin_de_pause(jeu)
        v.verifier(f"{buts} but : tirs, buts, etape et mot de fin",
                   (local(jeu, "FO_TIRS"), local(jeu, "FO_BUTS"), local(jeu, "FO_ETAT"), message(jeu)), (5, buts, F["FE_FINI"], attendu))
        v.verifier(f"{buts} but : le record du cadre montre {buts}", record_ecran(jeu), f"Record:{buts}")
        if buts == 0:
            jeu.photo("FOOT-zero-but")
        tmj.quitter(jeu)
        tmj.attendre_etat(jeu, ETAT_EXPLORATION)
        v.verifier(f"{buts} but : B sort, le jeu est ouvert, record {buts}", (tmj.est_ouvert(jeu, FOOT), tmj.record(jeu, FOOT)), (True, buts))
        jeu.fin()


def test_b_sort_a_tout_moment_et_garde_ce_qui_est_fait(v):
    jeu = tmj.demarrer()
    tmj.ouvrir_le_jeu(jeu, FOOT)
    tmj.un_tour_de_jeu(jeu, FOOT)
    v.verifier("B tout de suite : retour a l'exploration, record 0", (jeu.lire("hEtat"), tmj.record(jeu, FOOT)), (ETAT_EXPLORATION, 0))
    v.verifier("on peut y rejouer", tmj.lancer(jeu, FOOT), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_jeu(jeu)
    v.verifier("la deuxieme partie repart de zero", (local(jeu, "FO_ETAT"), local(jeu, "FO_TIRS"), ligne_nb(jeu)), (F["FE_JEU"], 0, "Tirs0/5Buts0"))
    tirer(jeu)
    fin_de_pause(jeu)
    tirer(jeu)
    jeu.tenir("b", 2)           # B en pleine pause, apres deux buts
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("B apres deux buts : le record est 2", tmj.record(jeu, FOOT), 2)
    v.verifier("on peut rejouer", tmj.lancer(jeu, FOOT), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_jeu(jeu)
    tirer(jeu, arrete=True)         # un tir arrete : 0 but dans cette partie
    jeu.tenir("b", 2)
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("une partie plus basse ne baisse jamais le record : 2", tmj.record(jeu, FOOT), 2)
    jeu.fin()


# ------------------------------------------------------------------ la mission, aux vraies touches
def test_la_mission_se_joue_chez_malo_aux_vraies_touches(v):
    jeu = a_la_cour()
    v.verifier("on est dans la cour", jeu.lire("wEcranNum"), tc.E["MOU_07"])
    v.verifier("avant : ni mission, ni mini-jeu ouvert", (tc.drapeau(jeu, "foot_pris"), tc.drapeau(jeu, "foot_fini"), tmj.est_ouvert(jeu, FOOT)),
               (False, False, False))
    BALLON = tdo.objet("OBJET_CO_BALLON_FOOT")
    v.verifier("OBJETS2 : avant, pas de ballon de foot", tdo.a_l_objet(jeu, BALLON), False)
    malo_parle(jeu)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=jouer_cinq, jeu_attendu=FOOT)       # « Oui, d'accord » ; puis cinq tirs, puis B
    attendues = [tr.vues("foot_malo_offre"), tr.vues("foot_malo_debut"), tr.vues("foot_malo_fin"), tr.vues("objet_recu")]
    v.verifier("Malo a fait son offre, puis explique, puis dit son mot de la fin, puis « Tu as recu un objet ! » (les boites lues a l'ecran)", vu["boites"], [b for t in attendues for b in t])
    v.verifier("OBJETS2 : le ballon de foot est dans la collection", tdo.a_l_objet(jeu, BALLON), True)
    v.verifier("le mini-jeu s'est lance une fois", vu["minijeux"], 1)
    v.verifier("l'ecran de fin de mission est venu, puis le coffre", (vu["fin_mission"] >= 1, vu["coffres"] >= 1), (True, True))
    v.verifier("apres : mission commencee et finie, mini-jeu ouvert, record 5",
               (tc.drapeau(jeu, "foot_pris"), tc.drapeau(jeu, "foot_fini"), tmj.est_ouvert(jeu, FOOT), tmj.record(jeu, FOOT)), (True, True, True, 5))
    v.verifier("la mission est marquee finie", tm.lire_tab(jeu, "wMissionEtapes", M_FOOT), tm.FINIE)
    v.verifier("le jeu est revenu en exploration, dans la cour", (jeu.lire("hEtat"), jeu.lire("wEcranNum"), jeu.lire("wMjActif")),
               (ETAT_EXPLORATION, tc.E["MOU_07"], 0))
    jeu.fin()


def test_on_ne_perd_pas_et_on_ne_reste_pas_bloque_en_sortant_tout_de_suite(v):
    jeu = a_la_cour()
    malo_parle(jeu)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=lambda j: j.tenir("b", 2), jeu_attendu=FOOT)     # B des l'arrivee : aucun tir
    v.verifier("sans un tir, Malo dit la meme chose et la mission finit quand meme",
               (tc.drapeau(jeu, "foot_fini"), tm.lire_tab(jeu, "wMissionEtapes", M_FOOT), tmj.record(jeu, FOOT)), (True, tm.FINIE, 0))
    v.verifier("... les memes boites de fin, puis l'objet", vu["boites"][-len(tr.vues("foot_malo_fin") + tr.vues("objet_recu")):], tr.vues("foot_malo_fin") + tr.vues("objet_recu"))
    v.verifier("OBJETS2 : le ballon est donne meme sans un tir", tdo.a_l_objet(jeu, tdo.objet("OBJET_CO_BALLON_FOOT")), True)
    jeu.fin()


def test_plus_tard_ne_commence_rien_malo_redemande_un_tour_sur_deux(v):
    jeu = a_la_cour()
    malo_parle(jeu)
    vu = tr.pilote(jeu, reponses=(1,))          # « Plus tard »
    v.verifier("Malo dit « Pas de souci » ; aucun mini-jeu, aucune mission ; la premiere fois il a fait toute son offre",
               (vu["boites"], vu["minijeux"], tc.drapeau(jeu, "foot_pris"), tc.drapeau(jeu, "foot_bis"), tc.drapeau(jeu, "foot_plus_tard"), tmj.est_ouvert(jeu, FOOT)),
               ([b for t in (tr.vues("foot_malo_offre"), tr.vues("foot_malo_non")) for b in t], 0, False, True, True, False))
    j = tv.parler_a(jeu, MALO)
    v.verifier("la fois suivante Malo est comme avant (M2 : il ne redemande pas tout de suite) et baisse « plus tard »",
               (tv.commence_par(j, "college_malo_cour"), tc.drapeau(jeu, "foot_plus_tard"), tc.drapeau(jeu, "foot_pris")), ([], False, False))
    malo_parle(jeu)
    vu = tr.pilote(jeu, reponses=(1,))
    v.verifier("la fois d'apres il redemande, plus court (et « plus tard » est toujours permis)",
               (vu["boites"], vu["minijeux"]), ([b for t in (tr.vues("foot_malo_redemande"), tr.vues("foot_malo_non")) for b in t], 0))
    j = tv.parler_a(jeu, MALO)
    malo_parle(jeu)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=jouer_cinq, jeu_attendu=FOOT)
    v.verifier("puis on dit oui : le mini-jeu se lance et la mission finit", (vu["minijeux"], tc.drapeau(jeu, "foot_fini")), (1, True))
    jeu.fin()


def test_une_seule_mission_a_la_fois_malo_ne_propose_rien_pendant_une_autre(v):
    ignorees = ("recre_pris", "foot_pris", "visite_grille_pris", "visite_lieux_pris")       # celles que Malo porte lui-meme (la visite et la recreation)
    for pris, fini in tq.PRIS_ET_FINI:
        if pris in ignorees:
            continue
        jeu = a_la_cour()
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, MALO, reponses=(0, 0, 0))
        v.verifier(f"{pris} en cours : Malo reste le Malo ordinaire, sans proposer « Tir au but »",
                   (tv.commence_par(j, "college_malo_cour"), tc.drapeau(jeu, "foot_pris"), tmj.est_ouvert(jeu, FOOT)), ([], False, False))
        jeu.fin()


def test_malo_propose_le_foot_meme_avant_la_visite_et_la_visite_vient_ensuite(v):
    """Ordre libre : Malo propose « Tir au but » a qui n'a rien commence, meme la visite ; « Plus tard » : la fois suivante, il ouvre la visite."""
    jeu = tv.eleve_chez_maman()
    tc.fixer(jeu, "vest_fini")                  # « Le vestiaire » : idem
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    malo_parle(jeu)
    vu = tr.pilote(jeu, reponses=(1,))
    v.verifier("premiere rencontre : l'offre de foot, « Plus tard » ; la visite n'est pas commencee",
               (vu["boites"], tv.etat_mission(jeu, tv.M1), tc.drapeau(jeu, "foot_plus_tard")),
               ([b for t in (tr.vues("foot_malo_offre"), tr.vues("foot_malo_non")) for b in t], 0, True))
    j = tv.parler_a(jeu, MALO)
    v.verifier("la fois suivante : la visite s'ouvre (le carton), le foot n'est pas commence",
               ("carton" in j.evenements, tv.etat_mission(jeu, tv.M1), tc.drapeau(jeu, "foot_pris")), (True, 2, False))   # SIMPL-A : etape 2 (Samia) des le lancement
    jeu.fin()
