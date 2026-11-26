"""Le mini-jeu « Karate » (src/karate.asm) et la mission « Karate » (donnees/scripts/karate.asm), JOUES aux vraies touches.

Ce qu'on verifie :
  - la mission se joue de bout en bout, comme un enfant : on marche jusqu'a Karim (MOU-08), il propose un coup, on dit oui, le mini-jeu se lance
    (la commande de script `minijeu_ouvre`), on tape A quand le trait est dans le vert, cinq fois, puis B ; Karim parle, l'ecran de fin de mission, le
    coffre, et on revient a l'exploration. Si la ligne `minijeu_ouvre` du script disparait, ce test echoue (il attend l'etat « mini-jeu » lance) ;
  - la barre est a l'ecran : une zone verte au milieu, un trait sombre qui va et vient, lentement ; le compteur monte ;
  - AUCUN echec : un coup rate ne retire rien (le compteur garde ses coups, la barre repart), aucun chrono (600 images sans toucher : rien ne change) ;
  - cinq coups reussis : « Ceinture jaune ! » ; le score rendu au cadre (le record) est le nombre de coups ; B sort a tout moment et le record est garde ;
  - une memoire pas a zero au demarrage (une vraie console) ne change rien : le mini-jeu met ses variables a zero a l'arrivee ;
  - « Plus tard » ne commence rien (Karim redemande, plus court) ; une autre mission en cours : Karim ne propose rien ;
  - aucun mot medical dans les textes ; aucune tuile de plus (la police n'a rien gagne pour « Karate »).
Aucun numero du jeu n'est recopie : etats, phases, etapes, places, tuiles, missions sont lus a la source.
"""
import os
import re
import sys

from outils import RACINE, lire_constantes
from test_ecran import appeler
import test_college as tc
import test_donner_objet as tdo
import test_minijeux as tmj
import test_missions as tm
import test_quatre_coin_recre as tq
import test_respire as tr
import test_visite as tv

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
BUILD = os.path.join(RACINE, "build", "donnees")
ETAT_EXPLORATION, ETAT_MINIJEU = tmj.ETAT_EXPLORATION, tmj.ETAT_MINIJEU
MJ = tmj.MJ
KARATE = lire_constantes(os.path.join(SRC, "minijeux.inc"), r"MJ_KARATE")["MJ_KARATE"]
K = lire_constantes(os.path.join(SRC, "karate.asm"), r"KA_[A-Z_0-9]+|KE_[A-Z]+|KM_[A-Z]+")
TUILES = lire_constantes(os.path.join(BUILD, "police.inc"), r"TUILE_DISQUE_[A-Z]+")
TEXTES = textes.charger_textes(DONNEES)
M_KARATE = tm.numero_mission("karate")
KARIM = tv.KARIM                        # le coin haut gauche de Karim dans donnees/ecrans/mou-08.txt (verifie par un test)
MOTS_INTERDITS = tr.MOTS_INTERDITS
CASE_BARRE = lambda i: (K["KA_COL_BARRE"] + i, K["KA_RANGEE_BARRE"])        # (colonne, rangee) de la case i de la barre
MILIEU = K["KA_ZONE0"] + 1              # une case dans le vert, pas au bord : le trait y reste KA_PAS images au moins
DEHORS = 2                              # une case hors du vert
IMAGES_PAR_COUP = 2 * K["KA_CASES"] * K["KA_PAS"] + K["KA_PAUSE"] + 60       # le trait fait un aller-retour, plus la pause, plus une marge


# ------------------------------------------------------------------ petits outils
def local(jeu, nom):
    return jeu.pb.memory[jeu.adresse("wMjLocal") + K[nom]]


def attendre(jeu, condition, dit, limite=IMAGES_PAR_COUP):
    """Attend un ETAT du mini-jeu (jamais un nombre d'images au jugé), avec une limite. Rend les images prises."""
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_MINIJEU and condition():
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"« Karate » n'a pas atteint « {dit} » en {limite} images (etat {jeu.lire('hEtat')}, etape {local(jeu, 'KA_ETAT')}, "
                         f"case {local(jeu, 'KA_POS')}, dessinee {local(jeu, 'KA_DESSIN')}, coups {local(jeu, 'KA_COUPS')})")


def attendre_case(jeu, case):
    """Le trait est sur `case` (etape JEU) ET dessine la : l'ecran est a jour."""
    images = attendre(jeu, lambda: local(jeu, "KA_ETAT") == K["KE_JEU"] and local(jeu, "KA_POS") == case and local(jeu, "KA_DESSIN") == case,
                       f"le trait sur la case {case}")
    jeu.pb.tick(2)          # la file video est videe a la fin d'image (le trait est vraiment a l'ecran ; il reste KA_PAS images sur la meme case)
    return images


def attendre_jeu(jeu):
    """Une partie en attente d'un coup : etape JEU, trait au bord gauche ou plus loin, message a jour."""
    return attendre(jeu, lambda: local(jeu, "KA_ETAT") == K["KE_JEU"] and local(jeu, "KA_SALE") == 0, "l'etape JEU, ecran a jour")


def attendre_pause_finie(jeu):
    attendre(jeu, lambda: local(jeu, "KA_ETAT") in (K["KE_JEU"], K["KE_FINI"]) and local(jeu, "KA_SALE") == 0 and local(jeu, "KA_BRAS") == local(jeu, "KA_VEUT"),
             "la fin de la pause (ecran a jour, bras rentre ou fini)")
    jeu.pb.tick(2)          # la file video est videe a la fin d'image


def coup(jeu, case):
    """Un coup aux vraies touches : on attend que le trait soit sur `case`, on tape A, on attend que le resultat soit a l'ecran."""
    attendre_case(jeu, case)
    jeu.tenir("a", 2)
    attendre(jeu, lambda: local(jeu, "KA_ETAT") != K["KE_JEU"] and local(jeu, "KA_SALE") == 0 and local(jeu, "KA_BRAS") == local(jeu, "KA_VEUT"),
             "le resultat du coup a l'ecran")
    jeu.pb.tick(2)


def coup_reussi(jeu):
    coup(jeu, MILIEU)


def coup_rate(jeu):
    coup(jeu, DEHORS)


def message(jeu):
    return tmj.compact("".join(tmj.texte_rangee(jeu, K["KA_RANGEE_MSG"] + i) for i in range(3)))


def compteur(jeu):
    return tmj.compact(tmj.texte_rangee(jeu, K["KA_RANGEE_NB"]))


def palette_case(jeu, col, rangee):
    return jeu.pb.memory[1, 0x9800 + rangee * 32 + col] & 7


def tuile(jeu, col, rangee):
    return tmj.carte(jeu, col, rangee)


def lancer_et_attendre(jeu):
    tmj.ouvrir_le_jeu(jeu, KARATE)
    assert tmj.lancer(jeu, KARATE) is False, "« Karate » refuse de se lancer"
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_jeu(jeu)


def au_hall(visite=True):
    """Timothee dans le hall (MOU-08), « Oser demander » et « A qui parler ? » finies : Karim propose « Karate » tout de suite (M2 : sans
    avoir fait la visite, et il ne demande rien d'autre que le karate)."""
    jeu = tq.debut("MOU_08", 9, 15, visite=visite)
    for n in ("oser_pris", "oser_fini", "parler_pris", "parler_fini", "plan_fini"):       # (25 nov. 2026 : « Le plan du hall » passe APRES le karate ; il se joue dans test_episode9.py)
        tc.fixer(jeu, n)
    return jeu


def karim_parle(jeu):
    tv.aborder(jeu, *KARIM)


def jouer_cinq(jeu):
    """Cinq coups reussis, puis B quand « Ceinture jaune » est a l'ecran."""
    for _ in range(K["KA_COUPS_MAX"]):
        coup_reussi(jeu)
        attendre_pause_finie(jeu)
    jeu.tenir("b", 2)


# ------------------------------------------------------------------ les numeros et les donnees
def test_les_numeros_de_karate_sont_ceux_des_sources(v):
    v.verifier("la mission « Karate » a le numero 33 (reserve a ce lot)", M_KARATE, 33)
    v.verifier("le mini-jeu a la place 12 (reservee), dans la liste, et ce n'est pas celle de « Foot »", (KARATE, KARATE < MJ["MJ_NB"], KARATE != MJ["MJ_FOOT"]),
               (12, True, True))
    jeu = tmj.demarrer()
    banque = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_MINIJEUX")["BANQUE_MINIJEUX"]
    v.verifier("le corps du mini-jeu est en banque du chantier, jamais en banque 0",
               (jeu.symboles["KarateArrivee"][0], jeu.symboles["KarateTour"][0]), (banque, banque))
    v.verifier("MiniJeuxTable a ses trois mots a la place MJ_KARATE",
               tr.jeu_table(jeu, KARATE) == [jeu.symboles["KarateArrivee"][1], jeu.symboles["KarateTour"][1], jeu.symboles["KarateTitre"][1]], True)
    v.verifier("les tuiles sont celles de la police (numeros < 160) : aucune tuile de plus", all(t < 160 for t in TUILES.values()), True)
    v.verifier("cinq coups, une zone de quatre cases au milieu d'une barre de seize",
               (K["KA_COUPS_MAX"], K["KA_ZONE_N"], K["KA_CASES"], K["KA_ZONE0"] + K["KA_ZONE_N"] // 2), (5, 4, 16, K["KA_CASES"] // 2))
    jeu.fin()
    noms = []
    for ligne in open(os.path.join(DONNEES, "drapeaux.txt"), encoding="utf-8"):
        if re.match(r"karate_\w+\s", ligne):
            noms.append(ligne.split()[0])
    v.verifier("les quatre drapeaux propres (M2 : + karate_plus_tard), a la suite, a la fin de la liste", noms, ["karate_bis", "karate_pris", "karate_plus_tard", "karate_fini"])
    with open(os.path.join(DONNEES, "missions", "karate.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage de la mission va de karate_bis a karate_fini", ligne[1:], ["karate_bis", "karate_fini"])


def test_les_textes_de_karate_sont_simples_et_sans_mot_medical(v):
    noms = [n for n in TEXTES.par_nom if n.startswith("karate_")]
    v.verifier("cinq textes de Karim", len(noms), 8)
    for n in noms:
        t = TEXTES.par_nom[n]
        corps = " ".join(l for b in t.boites for l in b.lignes)
        v.verifier(f"{n} : aucun mot medical", MOTS_INTERDITS.search(corps) is None, True)
    mission = open(os.path.join(DONNEES, "missions", "karate.txt"), encoding="utf-8").read().split("[karate]")[1]
    v.verifier("la mission : titre, etapes et bilan sans mot medical", MOTS_INTERDITS.search(mission) is None, True)
    asm = open(os.path.join(SRC, "karate.asm"), encoding="utf-8").read()
    msgs = re.findall(r'^\s+message3 Ka\w+,((?:\s*"[^"]*",?)+)', asm, re.M)
    v.verifier("quatre messages du mini-jeu, sans mot medical", (len(msgs), MOTS_INTERDITS.search(" ".join(msgs)) is None), (4, True))


def test_karim_est_ou_la_donnee_le_met(v):
    texte = open(os.path.join(DONNEES, "ecrans", "mou-08.txt"), encoding="utf-8").read()
    m = re.search(r"perso karim (\d+) (\d+) .*script=KarimAiguillage", texte)
    v.verifier("Karim de MOU-08 porte son aiguillage, a la case prevue par ce test", (m is not None) and (int(m[1]), int(m[2])), KARIM)
    aig = open(os.path.join(DONNEES, "scripts", "perso_karim.asm"), encoding="utf-8").read()
    v.verifier("l'aiguillage de Karim a ses deux lignes pour « Karate » (en cours, a commencer ; M2 : « a commencer » passe son tour si reportee)",
               ("aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_KarateKarim" in aig,
                "proposer_reporte DR_KARATE_PRIS, DR_KARATE_FINI, DR_KARATE_PLUS_TARD, Script_KarateKarim" in aig),
               (True, True))


# ------------------------------------------------------------------ le mini-jeu seul
def test_la_barre_le_trait_et_le_vert_sont_a_l_ecran(v):
    jeu = tmj.demarrer()
    # une console ne met pas la memoire a zero : on la salit avant de lancer
    for k in range(16):
        jeu.pb.memory[jeu.adresse("wMjLocal") + k] = 0xA5
    lancer_et_attendre(jeu)
    v.verifier("l'arrivee met ses variables a zero malgre la memoire sale (etape, coups, bras)",
               (local(jeu, "KA_ETAT"), local(jeu, "KA_COUPS"), local(jeu, "KA_BRAS")), (K["KE_JEU"], 0, 0))
    v.verifier("le titre", tmj.texte_rangee(jeu, MJ["MJ_RANGEE_TITRE"]), "Karaté")
    v.verifier("le compteur commence a 0 sur 5", compteur(jeu), "Coups:0/5")
    v.verifier("le message dit d'appuyer sur A quand le trait est dans le vert", message(jeu), "Appuiesur<BOUTON_A>quandletraitestdanslevert.")
    zone = range(K["KA_ZONE0"], K["KA_ZONE0"] + K["KA_ZONE_N"])
    attendre_case(jeu, MILIEU)
    pal = [palette_case(jeu, *CASE_BARRE(i)) for i in range(K["KA_CASES"])]
    attendu = [K["KA_PAL_HEROS"] if i == MILIEU else K["KA_PAL_ZONE"] if i in zone else K["KA_PAL_PISTE"] for i in range(K["KA_CASES"])]
    v.verifier("la barre : pale, vert dans la zone (quatre cases), et la case du trait est sombre", pal, attendu)
    v.verifier("les cases de la barre sont des tuiles pleines de la police",
               {tuile(jeu, *CASE_BARRE(i)) for i in range(K["KA_CASES"])}, {TUILES["TUILE_DISQUE_PLEIN"]})
    # le heros et le prof sont la : une tete arrondie, un corps plein
    v.verifier("le heros : une tete arrondie et un corps plein", (tuile(jeu, 4, 6), tuile(jeu, 4, 8)), (TUILES["TUILE_DISQUE_COIN"], TUILES["TUILE_DISQUE_PLEIN"]))
    v.verifier("le prof : une tete arrondie et un corps plein, d'une autre couleur",
               (tuile(jeu, 13, 6), tuile(jeu, 13, 8), palette_case(jeu, 13, 8) != palette_case(jeu, 4, 8)),
               (TUILES["TUILE_DISQUE_COIN"], TUILES["TUILE_DISQUE_PLEIN"], True))
    os.makedirs(tmj.CAPTURES, exist_ok=True)
    jeu.photo("KARATE-depart")
    # le trait avance de case en case, lentement, et fait l'aller-retour
    vus = []
    for _ in range(2 * K["KA_CASES"]):
        vus.append(local(jeu, "KA_POS"))
        attendre(jeu, lambda: local(jeu, "KA_POS") != vus[-1], "un pas du trait", limite=K["KA_PAS"] * 3)
    v.verifier("le trait avance d'une case a la fois, jusqu'au bord, et revient", all(abs(b - a) == 1 for a, b in zip(vus, vus[1:])), True)
    v.verifier("il touche les deux bords de la barre", (min(vus), max(vus)), (0, K["KA_CASES"] - 1))
    jeu.fin()


def test_un_coup_rate_ne_retire_rien_et_la_barre_repart(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    coup_reussi(jeu)
    attendre_pause_finie(jeu)
    v.verifier("un coup reussi : 1 sur 5", (local(jeu, "KA_COUPS"), compteur(jeu)), (1, "Coups:1/5"))
    coup(jeu, DEHORS)           # hors du vert
    v.verifier("un coup rate : le message est gentil, le bras est parti, le compteur n'a pas bouge",
               (message(jeu).startswith("Pasgrave"), local(jeu, "KA_BRAS"), local(jeu, "KA_COUPS"), compteur(jeu)),
               (True, 2, 1, "Coups:1/5"))
    v.verifier("le bras est dessine : deux cases pleines a droite du corps",
               (tuile(jeu, K["KA_COL_BRAS"], K["KA_RANGEE_BRAS"]), tuile(jeu, K["KA_COL_BRAS"] + 1, K["KA_RANGEE_BRAS"])),
               (TUILES["TUILE_DISQUE_PLEIN"],) * 2)
    attendre_pause_finie(jeu)
    attendre_jeu(jeu)
    v.verifier("la barre repart du bord gauche, le bras est rentre, le message redit quoi faire",
               (local(jeu, "KA_ETAT"), local(jeu, "KA_BRAS"), message(jeu)), (K["KE_JEU"], 0, "Appuiesur<BOUTON_A>quandletraitestdanslevert."))
    v.verifier("... et le trait est reparti du bord gauche (case 0 ou 1)", local(jeu, "KA_POS") <= 1, True)
    v.verifier("rater ne coute rien : toujours 1 coup, et le jeu continue", (local(jeu, "KA_COUPS"), jeu.lire("hEtat")), (1, ETAT_MINIJEU))
    # A pendant la pause ne compte pas
    attendre_case(jeu, MILIEU)
    jeu.tenir("a", 2)
    jeu.tenir("a", 2)           # une seconde fois, tout de suite : la pause est en cours, ce coup ne compte pas
    attendre_pause_finie(jeu)
    v.verifier("A tape pendant la pause ne compte pas : 2 coups, pas 3", local(jeu, "KA_COUPS"), 2)
    jeu.fin()


def test_aucun_chrono_et_cinq_coups_donnent_la_ceinture_jaune(v):
    jeu = tmj.demarrer()
    lancer_et_attendre(jeu)
    # AUCUN chrono : 600 images sans toucher, rien n'est compte, le jeu est la
    jeu.pb.tick(600)
    v.verifier("600 images sans toucher : le trait va et vient, rien n'est perdu, rien n'est compte",
               (jeu.lire("hEtat"), local(jeu, "KA_ETAT"), local(jeu, "KA_COUPS")), (ETAT_MINIJEU, K["KE_JEU"], 0))
    for k in range(1, K["KA_COUPS_MAX"]):
        coup_reussi(jeu)
        v.verifier(f"coup reussi n°{k} : le compteur, le message « Bien joué », le record du cadre",
                   (compteur(jeu), message(jeu), tmj.compact(tmj.texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"]))),
                   (f"Coups:{k}/5", "Bienjoué!", f"Record:{k}"))
        if k == 2:
            jeu.photo("KARATE-coup")
        attendre_pause_finie(jeu)
    coup_reussi(jeu)
    v.verifier("cinq coups : « Ceinture jaune ! », le jeu s'arrete", (compteur(jeu), local(jeu, "KA_ETAT"), "Ceinturejaune!" in message(jeu)),
               ("Coups:5/5", K["KE_FINI"], True))
    jeu.photo("KARATE-fini")
    v.verifier("le record du cadre montre 5", tmj.compact(tmj.texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:5")
    pos = local(jeu, "KA_POS")
    jeu.tenir("a", 2)
    jeu.pb.tick(60)
    v.verifier("A apres le cinquieme coup ne change plus rien (le trait s'est arrete)",
               (local(jeu, "KA_ETAT"), local(jeu, "KA_COUPS"), local(jeu, "KA_POS")), (K["KE_FINI"], 5, pos))
    tmj.quitter(jeu)
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("B sort : retour a l'exploration, le record 5 est garde", tmj.record(jeu, KARATE), 5)
    jeu.fin()


def test_b_sort_a_tout_moment_et_garde_ce_qui_est_fait(v):
    jeu = tmj.demarrer()
    tmj.ouvrir_le_jeu(jeu, KARATE)
    tmj.un_tour_de_jeu(jeu, KARATE)
    v.verifier("B tout de suite : retour a l'exploration, record 0", (jeu.lire("hEtat"), tmj.record(jeu, KARATE)), (ETAT_EXPLORATION, 0))
    v.verifier("on peut y rejouer", tmj.lancer(jeu, KARATE), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_jeu(jeu)
    v.verifier("la deuxieme partie repart de zero", (local(jeu, "KA_ETAT"), local(jeu, "KA_COUPS"), compteur(jeu)), (K["KE_JEU"], 0, "Coups:0/5"))
    coup_reussi(jeu)
    attendre_pause_finie(jeu)
    coup_reussi(jeu)
    jeu.tenir("b", 2)           # B en pleine pause, apres deux coups
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("B apres deux coups : le record est 2", tmj.record(jeu, KARATE), 2)
    v.verifier("on peut rejouer : une nouvelle partie ne baisse pas le record", (tmj.lancer(jeu, KARATE), ), (False, ))
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    jeu.tenir("b", 2)
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("quitter sans coup ne le baisse pas : 2", tmj.record(jeu, KARATE), 2)
    jeu.fin()


# ------------------------------------------------------------------ la mission, aux vraies touches
def test_la_mission_se_joue_chez_karim_aux_vraies_touches(v):
    jeu = au_hall()
    v.verifier("on est dans le hall", jeu.lire("wEcranNum"), tc.E["MOU_08"])
    v.verifier("avant : ni mission, ni mini-jeu ouvert", (tc.drapeau(jeu, "karate_pris"), tc.drapeau(jeu, "karate_fini"), tmj.est_ouvert(jeu, KARATE)),
               (False, False, False))
    karim_parle(jeu)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=jouer_cinq, jeu_attendu=KARATE)       # « Oui, d'accord » ; puis cinq coups, puis B
    attendues = [tr.vues("karate_karim_offre"), tr.vues("karate_timo_oui"), tr.vues("karate_karim_debut"), tr.vues("karate_karim_fin"),
                tr.vues("karate_retenir"), tr.vues("objet_recu")]      # T100 : la ceinture donne la boite commune « Tu as recu un objet ! »
    v.verifier("Karim a fait son offre, puis explique, puis dit son mot de la fin (les boites lues a l'ecran)", vu["boites"], [b for t in attendues for b in t])
    v.verifier("le mini-jeu s'est lance une fois", vu["minijeux"], 1)
    v.verifier("l'ecran de fin de mission est venu, puis le coffre", (vu["fin_mission"] >= 1, vu["coffres"] >= 1), (True, True))
    v.verifier("apres : mission commencee et finie, mini-jeu ouvert, record 5",
               (tc.drapeau(jeu, "karate_pris"), tc.drapeau(jeu, "karate_fini"), tmj.est_ouvert(jeu, KARATE), tmj.record(jeu, KARATE)), (True, True, True, 5))
    v.verifier("la mission est marquee finie", tm.lire_tab(jeu, "wMissionEtapes", M_KARATE), tm.FINIE)
    v.verifier("T100 : la ceinture de karate est dans la collection", tdo.a_l_objet(jeu, tdo.OBJETS["OBJET_EL_CEINTURE_KARATE"]), True)
    v.verifier("le jeu est revenu en exploration, dans le hall", (jeu.lire("hEtat"), jeu.lire("wEcranNum"), jeu.lire("wMjActif")),
               (ETAT_EXPLORATION, tc.E["MOU_08"], 0))
    jeu.fin()


def test_on_ne_perd_pas_et_on_ne_reste_pas_bloque_en_sortant_tout_de_suite(v):
    jeu = au_hall()
    karim_parle(jeu)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=lambda j: j.tenir("b", 2), jeu_attendu=KARATE)     # B des l'arrivee : aucun coup
    v.verifier("sans un coup, Karim dit la meme chose et la mission finit quand meme",
               (tc.drapeau(jeu, "karate_fini"), tm.lire_tab(jeu, "wMissionEtapes", M_KARATE), tmj.record(jeu, KARATE)), (True, tm.FINIE, 0))
    v.verifier("... les memes boites de fin", vu["boites"][-len(tr.vues("karate_karim_fin")) - len(tr.vues("karate_retenir")) - 1:], tr.vues("karate_karim_fin") + tr.vues("karate_retenir") + tr.vues("objet_recu"))
    jeu.fin()


def test_plus_tard_ne_commence_rien_et_karim_redemande(v):
    jeu = au_hall()
    karim_parle(jeu)
    vu = tr.pilote(jeu, reponses=(1,))          # « Plus tard »
    v.verifier("Karim dit « Pas de souci » ; aucun mini-jeu, aucune mission ; la premiere fois il a fait toute son offre",
               (vu["boites"], vu["minijeux"], tc.drapeau(jeu, "karate_pris"), tc.drapeau(jeu, "karate_bis"), tmj.est_ouvert(jeu, KARATE)),
               ([b for t in (tr.vues("karate_karim_offre"), tr.vues("karate_timo_plus_tard"), tr.vues("karate_karim_non")) for b in t], 0, False, True, False))
    karim_parle(jeu)
    vu = tr.pilote(jeu, reponses=(1,))
    v.verifier("la fois suivante il redemande, plus court (et « plus tard » est toujours permis)",
               (vu["boites"], vu["minijeux"]), ([b for t in (tr.vues("karate_karim_redemande"), tr.vues("karate_timo_plus_tard"), tr.vues("karate_karim_non")) for b in t], 0))
    karim_parle(jeu)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=jouer_cinq, jeu_attendu=KARATE)
    v.verifier("puis on dit oui : le mini-jeu se lance et la mission finit", (vu["minijeux"], tc.drapeau(jeu, "karate_fini")), (1, True))
    jeu.fin()


def test_une_seule_mission_a_la_fois_karim_ne_propose_rien_pendant_une_autre(v):
    ignorees = ("oser_pris", "parler_pris", "quatre_pris", "retard_pris", "karate_pris", "plan_pris", "visite_lieux_pris")       # celles que Karim porte lui-meme (la visite : il est le lieu 1)
    for pris, fini in tq.PRIS_ET_FINI:
        if pris in ignorees:
            continue
        jeu = au_hall(visite=not pris.startswith("visite_"))
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, KARIM, reponses=(0, 0, 0))
        v.verifier(f"{pris} en cours : Karim reste le Karim ordinaire, sans proposer « Karate »",
                   (tv.commence_par(j, "college_karim_hall"), tc.drapeau(jeu, "karate_pris"), tmj.est_ouvert(jeu, KARATE)), ([], False, False))
        jeu.fin()
