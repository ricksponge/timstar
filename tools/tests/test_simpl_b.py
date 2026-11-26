"""SIMPL-B : cinq missions simplifiees pour un enfant de 10 ans (decision de l'auteur, 26 novembre 2026).

Les cinq missions : « Les trois portes » (Hugo), « Le bon chemin » (les deux departs, le passage, la grille), « Quatre adultes » (Samia,
puis Karim, Lise, Mme Chartier), « Le mot de retard » (Samia, Karim, Mme Chartier), « Le plan du hall » (Karim, le bureau de Lise, Karim).

Pour chacune, deux choses :
  1. « parcours en 3 etapes au plus » : le carnet (donnees/missions/*.txt) n'a pas plus de 3 lignes `etape`, la mission JOUEE aux vraies touches
     ne passe que par 3 etapes au plus, ne pose AUCUNE question (ni offre « Oui / Plus tard », ni choix de reponses), et finit toujours ;
  2. « indice a la 3e relance » : on revient 3 fois de suite voir la meme personne sans avancer : au 3e retour (et aux suivants) la commande
     `relance` donne un indice court qui dit OU aller ; les deux premiers retours ne donnent rien ; la mission se finit quand meme apres l'indice.

Aucun numero du jeu n'est recopie : missions, drapeaux, textes et etats sont lus (test_paquet_a, test_visite), le seuil de la relance est lu dans
src/relance.asm. Jamais d'attente au juge : on attend des etats du jeu.
"""
import os

from outils import RACINE, lire_constantes
import test_college as tc
import test_episode9 as te
import test_paquet_a as pa
import test_paquet_a3_a9 as p39
import test_quatre_coin_recre as tq
import test_sac_chemin as sc
import test_visite as tv

FINIE = pa.FINIE
HAUT, BAS = pa.HAUT, pa.BAS
SEUIL = lire_constantes(os.path.join(RACINE, "src", "relance.asm"), r"RELANCE_SEUIL")["RELANCE_SEUIL"]
ETAPES_MAX = 3


def lignes_etape(fichier):
    """Les lignes `etape N ...` du carnet d'une mission (donnees/missions/<fichier>.txt)."""
    with open(os.path.join(RACINE, "donnees", "missions", fichier + ".txt"), encoding="utf-8") as f:
        return [l for l in f if l.startswith("etape ")]


def verifier_trois_etapes(v, nom, fichier, M, jeu, vus, journaux):
    """`vus` : l'etat de la mission apres chaque geste du joueur ; `journaux` : ce que le pilote a vu a chaque geste."""
    v.verifier(f"{nom} : le carnet n'a que {ETAPES_MAX} etapes au plus", len(lignes_etape(fichier)) <= ETAPES_MAX, True)
    etapes = sorted({e for e in vus if e not in (0, FINIE)})
    v.verifier(f"{nom} : jouee, la mission passe par {ETAPES_MAX} etapes au plus (vues : {etapes})", len(etapes) <= ETAPES_MAX, True)
    v.verifier(f"{nom} : la mission est finie, niveau 3", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    v.verifier(f"{nom} : aucune question du debut a la fin (ni offre, ni choix)", sum(j.offres + j.choix for j in journaux), 0)


def le_seuil_est_trois(v):
    v.verifier("le seuil de la relance est 3", SEUIL, 3)


# =====================================================================================================================
#  Les trois portes
# =====================================================================================================================
def test_les_trois_portes_parcours_en_3_etapes_au_plus(v):
    M = pa.mission("les_trois_portes")
    jeu = pa.debut("MOU_09", 9, 15)
    vus, js = [], []
    for geste in (lambda: tv.parler_a(jeu, pa.HUGO), lambda: tv.lire_a(jeu, pa.PLAQUE_A12, HAUT), lambda: tv.parler_a(jeu, pa.HUGO)):
        js.append(geste())
        vus.append(pa.etat(jeu, M))
    v.verifier("3 gestes : Hugo, la plaque A12, Hugo", vus, [2, 3, FINIE])
    verifier_trois_etapes(v, "Les trois portes", "trois_portes", M, jeu, vus, js)
    jeu.fin()


def test_les_trois_portes_indice_a_la_3e_relance(v):
    le_seuil_est_trois(v)
    M = pa.mission("les_trois_portes")
    jeu = pa.debut("MOU_09", 9, 15)
    tv.parler_a(jeu, pa.HUGO)
    for k in (1, 2):
        j = tv.parler_a(jeu, pa.HUGO)
        v.verifier(f"Hugo, retour {k} : la consigne seule, pas d'indice", tv.commence_par(j, "portes_hugo_rappel"), [])
    for k in (3, 4):
        j = tv.parler_a(jeu, pa.HUGO)
        v.verifier(f"Hugo, retour {k} : l'indice (la porte du milieu), puis la consigne", tv.commence_par(j, "portes_hugo_indice", "portes_hugo_rappel"), [])
    v.verifier("rien n'a avance : etape 2", pa.etat(jeu, M), 2)
    tv.lire_a(jeu, pa.PLAQUE_A12, HAUT)
    tv.parler_a(jeu, pa.HUGO)
    v.verifier("apres l'indice, la mission se finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


# =====================================================================================================================
#  Le bon chemin
# =====================================================================================================================
def test_le_bon_chemin_parcours_en_3_etapes_au_plus(v):
    M = pa.mission("le_bon_chemin")
    for depart in (sc.DEPART_PAPA, sc.DEPART_MAMAN):
        jeu, j1 = sc.partir(depart)
        vus, js = [pa.etat(jeu, M)], [j1]
        tc.aller_dans(jeu, "MOU_03", 9, 5)
        js.append(tv.lire_a(jeu, sc.PASSAGE, HAUT))
        vus.append(pa.etat(jeu, M))
        tc.aller_dans(jeu, "MOU_05", 9, 15)
        js.append(tv.lire_a(jeu, sc.PANNEAU, HAUT))          # le panneau n'est plus une etape : il ne change rien
        v.verifier("le panneau ne change pas l'etape", pa.etat(jeu, M), vus[-1])
        tc.aller_dans(jeu, "MOU_06", 9, 15)
        js.append(tv.lire_a(jeu, sc.GRILLE, HAUT))
        vus.append(pa.etat(jeu, M))
        v.verifier("3 gestes : le depart, le passage, la grille", vus, [2, 3, FINIE])
        verifier_trois_etapes(v, "Le bon chemin", "bon_chemin", M, jeu, vus, js)
        jeu.fin()


def test_le_bon_chemin_indice_a_la_3e_relance(v):
    le_seuil_est_trois(v)
    M = pa.mission("le_bon_chemin")
    for depart, indice in ((sc.DEPART_PAPA, "chemin_papa_indice"), (sc.DEPART_MAMAN, "chemin_maman_indice")):
        jeu, _ = sc.partir(depart)
        for k in (1, 2):
            j = tv.lire_a(jeu, depart[1], BAS)
            v.verifier(f"{depart[0]}, retour {k} : « je suis deja en route » seul", tv.commence_par(j, "chemin_depart_deja"), [])
        for k in (3, 4):
            j = tv.lire_a(jeu, depart[1], BAS)
            v.verifier(f"{depart[0]}, retour {k} : l'indice (ou aller), puis le mot d'avant", tv.commence_par(j, indice, "chemin_depart_deja"), [])
        v.verifier("rien n'a avance : etape 2, un point", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
        sc.le_chemin(v, M, jeu, depart[0])
        v.verifier("apres l'indice, la mission se finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
        jeu.fin()


# =====================================================================================================================
#  Quatre adultes
# =====================================================================================================================
def test_quatre_adultes_parcours_en_3_etapes_au_plus(v):
    M = pa.mission("quatre_adultes")
    jeu = tq.debut("MOU_06", 9, 15)
    vus, js = [], []
    js.append(tv.parler_a(jeu, tq.SAMIA))
    vus.append(pa.etat(jeu, M))
    for ecran, perso in (("MOU_12", tq.LISE), ("MOU_10", tq.CHARTIER), ("MOU_08", tq.KARIM_HALL)):          # l'ordre est libre : Lise, Mme Chartier, Karim
        tc.aller_dans(jeu, ecran, 9, 15)
        js.append(tv.parler_a(jeu, perso))
        vus.append(pa.etat(jeu, M))
    v.verifier("Samia lance (etape 2), puis les trois autres adultes, sans retour chez Samia", vus, [2, 2, 3, FINIE])
    verifier_trois_etapes(v, "Quatre adultes", "quatre_adultes", M, jeu, vus, js)
    jeu.fin()


def test_quatre_adultes_indice_a_la_3e_relance(v):
    le_seuil_est_trois(v)
    M = pa.mission("quatre_adultes")
    jeu = tq.debut("MOU_06", 9, 15)
    tv.parler_a(jeu, tq.SAMIA)
    for k in (1, 2):
        j = tv.parler_a(jeu, tq.SAMIA)
        v.verifier(f"Samia, retour {k} : le rappel seul", tv.commence_par(j, "quatre_samia_rappel"), [])
    for k in (3, 4):
        j = tv.parler_a(jeu, tq.SAMIA)
        v.verifier(f"Samia, retour {k} : l'indice vers Karim (le premier adulte pas vu)", tv.commence_par(j, "quatre_indice_karim"), [])
    # un adulte deja vu : on lui reparle 3 fois de suite sans avancer, l'indice nomme le prochain adulte pas vu (ici Lise)
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    tv.parler_a(jeu, tq.KARIM_HALL)
    for k in (1, 2):
        j = tv.parler_a(jeu, tq.KARIM_HALL)
        v.verifier(f"Karim deja vu, retour {k} : son texte seul", tv.commence_par(j, "quatre_karim"), [])
    j = tv.parler_a(jeu, tq.KARIM_HALL)
    v.verifier("Karim deja vu, retour 3 : son texte, puis l'indice vers Lise", tv.commence_par(j, "quatre_karim", "quatre_indice_lise"), [])
    v.verifier("aucun point de plus, etape 2", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (2, 2))
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    tv.parler_a(jeu, tq.LISE)
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    tv.parler_a(jeu, tq.CHARTIER)
    v.verifier("apres les indices, la mission se finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


# =====================================================================================================================
#  Le mot de retard
# =====================================================================================================================
def test_le_mot_de_retard_parcours_en_3_etapes_au_plus(v):
    M = pa.mission("mot_de_retard")
    jeu = p39.debut("MOU_06")
    vus, js = [], []
    js.append(tv.parler_a(jeu, p39.SAMIA))
    vus.append(pa.etat(jeu, M))
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    js.append(tv.parler_a(jeu, p39.KARIM))
    vus.append(pa.etat(jeu, M))
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    js.append(tv.parler_a(jeu, p39.CHARTIER_A12))
    vus.append(pa.etat(jeu, M))
    v.verifier("3 gestes : Samia, Karim, Mme Chartier", vus, [2, 3, FINIE])
    verifier_trois_etapes(v, "Le mot de retard", "mot_de_retard", M, jeu, vus, js)
    jeu.fin()


def test_le_mot_de_retard_indice_a_la_3e_relance(v):
    le_seuil_est_trois(v)
    M = pa.mission("mot_de_retard")
    jeu = p39.debut("MOU_06")
    tv.parler_a(jeu, p39.SAMIA)
    for k in (1, 2):
        j = tv.parler_a(jeu, p39.SAMIA)
        v.verifier(f"Samia, retour {k} : le rappel seul", tv.commence_par(j, "retard_samia_rappel"), [])
    for k in (3, 4):
        j = tv.parler_a(jeu, p39.SAMIA)
        v.verifier(f"Samia, retour {k} : l'indice (ou est Karim), puis le rappel", tv.commence_par(j, "retard_samia_indice", "retard_samia_rappel"), [])
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    tv.parler_a(jeu, p39.KARIM)
    for k in (1, 2):
        j = tv.parler_a(jeu, p39.KARIM)
        v.verifier(f"Karim, retour {k} : le rappel seul", tv.commence_par(j, "retard_karim_rappel"), [])
    j = tv.parler_a(jeu, p39.KARIM)
    v.verifier("Karim, retour 3 : l'indice (A12, l'escalier), puis le rappel", tv.commence_par(j, "retard_karim_indice", "retard_karim_rappel"), [])
    v.verifier("rien n'a avance : etape 3", pa.etat(jeu, M), 3)
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    tv.parler_a(jeu, p39.CHARTIER_A12)
    v.verifier("apres les indices, la mission se finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


# =====================================================================================================================
#  Le plan du hall
# =====================================================================================================================
def _karim_pret():
    jeu = tq.debut("MOU_08", 9, 12)
    te.karim_propose_le_plan(jeu)
    return jeu


def test_le_plan_du_hall_parcours_en_3_etapes_au_plus(v):
    M = pa.mission("le_plan_du_hall")
    jeu = _karim_pret()
    vus, js = [], []
    js.append(tv.parler_a(jeu, te.KARIM_HALL))
    vus.append(pa.etat(jeu, M))
    te.porte(jeu, tc.pos(14, 4), HAUT, "MOU_12")
    js.append(tv.lire_a(jeu, te.BUREAU, HAUT))
    vus.append(pa.etat(jeu, M))
    te.porte(jeu, tc.pos(9, 15), BAS, "MOU_08")
    js.append(tv.parler_a(jeu, te.KARIM_HALL))
    vus.append(pa.etat(jeu, M))
    v.verifier("3 gestes : Karim, le bureau de Lise, Karim", vus, [2, 3, FINIE])
    verifier_trois_etapes(v, "Le plan du hall", "le_plan_du_hall", M, jeu, vus, js)
    jeu.fin()


def test_le_plan_du_hall_indice_a_la_3e_relance(v):
    le_seuil_est_trois(v)
    M = pa.mission("le_plan_du_hall")
    jeu = _karim_pret()
    tv.parler_a(jeu, te.KARIM_HALL)
    for k in (1, 2):
        j = tv.parler_a(jeu, te.KARIM_HALL)
        v.verifier(f"Karim, retour {k} : le rappel seul", tv.commence_par(j, "plan_rappel"), [])
    for k in (3, 4):
        j = tv.parler_a(jeu, te.KARIM_HALL)
        v.verifier(f"Karim, retour {k} : l'indice (la porte de Lise), puis le rappel", tv.commence_par(j, "plan_indice", "plan_rappel"), [])
    v.verifier("rien n'a avance : etape 2", pa.etat(jeu, M), 2)
    te.porte(jeu, tc.pos(14, 4), HAUT, "MOU_12")
    tv.lire_a(jeu, te.BUREAU, HAUT)
    te.porte(jeu, tc.pos(9, 15), BAS, "MOU_08")
    tv.parler_a(jeu, te.KARIM_HALL)
    v.verifier("apres l'indice, la mission se finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


# =====================================================================================================================
#  Les aiguillages de Samia et de Karim : plus aucune offre « Oui / Plus tard » pour ces missions, et la liste reste coherente
# =====================================================================================================================
def test_samia_et_karim_ne_posent_plus_aucune_offre(v):
    import re
    for fichier in ("perso_samia.asm", "perso_karim.asm"):
        with open(os.path.join(RACINE, "donnees", "scripts", fichier), encoding="utf-8") as f:
            code = [re.sub(r";.*", "", l).strip() for l in f]
        v.verifier(f"{fichier} : aucun `proposer_offre` (plus de question avant la mission)", [l for l in code if l.startswith("proposer_offre")], [])
        v.verifier(f"{fichier} : la garde « On change de mission ? » reste", any(l.startswith("autres_missions") for l in code), True)
