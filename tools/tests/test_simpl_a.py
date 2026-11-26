"""SIMPL-A (26 novembre 2026) : « Passer la grille » et « Le vestiaire » tiennent en TROIS etapes au plus, vues du joueur.

Decision de l'auteur (un cadeau pour un enfant de 10 ans, pas un casse-tete) : parler a la personne LANCE la mission (plus de question
« Oui / Plus tard » avant), aucun echec, aucun blocage ; si le joueur revient 3 fois de suite sans avancer, la commande `relance` donne un indice
court qui dit OU aller, puis la phrase normale.

Ce qu'on verifie, pour chaque mission :
  - les DONNEES : au plus trois `etape`, chacune de 18 caracteres au plus ;
  - le PARCOURS joue aux vraies touches : aucune question ni offre avant la mission, les etapes vues (agenda) sont au plus trois, la mission finit ;
  - l'INDICE : a la 3e relance (et non avant), l'indice puis la phrase normale ; le compteur `wRelance` ne depasse pas le seuil.
Les numeros (missions, etapes, seuil) sont lus dans les sources ; les textes sont lus dans donnees/textes.
"""
import os
import re

from outils import RACINE, lire_constantes
import test_college as tc
import test_missions as tm
import test_paquet_a as pa
import test_quatre_coin_recre as tq
import test_vestiaire as tvest
import test_visite as tv

DONNEES = os.path.join(RACINE, "donnees")
RELANCE = lire_constantes(os.path.join(RACINE, "src", "relance.asm"), r"RELANCE_SEUIL")["RELANCE_SEUIL"]
FINIE, BAS, HAUT = tm.FINIE, pa.BAS, pa.HAUT
M_GRILLE, M_VEST = tm.numero_mission("derriere_la_grille"), pa.mission("le_vestiaire")


def etapes_du_fichier(fichier, mission):
    with open(os.path.join(DONNEES, "missions", fichier), encoding="utf-8") as f:
        bloc = f.read().split("[" + mission + "]")[1].split("\n[")[0]
    return re.findall(r"^etape (\d+) (.*)$", bloc, re.M)


def wrelance(jeu):
    return jeu.lire("wRelance")


def au_parvis_foot_et_vestiaire_faits():
    """Un jeu neuf, Timothee sur le parvis ; « Tir au but » et « Le vestiaire » faits (Malo n'en parle pas : ces tests parlent de la visite)."""
    jeu = tv.eleve_chez_maman()
    tc.fixer(jeu, "foot_fini")
    tc.fixer(jeu, "vest_fini")
    tc.aller_dans(jeu, "MOU_05", 9, 14)
    return jeu


# ---------------------------------------------------------------------------------------------------------------- Passer la grille
def test_les_donnees_des_deux_missions_ont_trois_etapes_au_plus_de_18_caracteres(v):
    for fichier, mission in (("visite.txt", "derriere_la_grille"), ("le_vestiaire.txt", "le_vestiaire")):
        etapes = etapes_du_fichier(fichier, mission)
        v.verifier(f"{mission} : trois `etape` au plus", len(etapes) <= 3, True)
        v.verifier(f"{mission} : les etapes sont numerotees 1, 2, 3 sans trou", [int(n) for n, _ in etapes], list(range(1, len(etapes) + 1)))
        for n, titre in etapes:
            v.verifier(f"{mission}, etape {n} « {titre} » : 18 caracteres au plus", len(titre) <= 18, True)


def test_la_grille_se_joue_en_trois_etapes_au_plus_sans_aucune_question_avant(v):
    """Louane (parvis) -> Samia (grille) -> Malo (cour) : trois personnes, trois conversations, et la mission finit."""
    jeu = au_parvis_foot_et_vestiaire_faits()
    vues = []
    j = tv.parler_a(jeu, tv.LOUANE)
    v.verifier("Louane : la mission est lancee SANS offre ni question", (tv.commence_par(j, "visite_louane_debut"), j.offres, j.choix, j.changements), ([], 0, 0, 0))
    vues.append(tv.etat_mission(jeu, M_GRILLE))
    tc.par_le_bord(jeu, HAUT, 68, "MOU_06")
    j = tv.parler_a(jeu, tv.SAMIA)
    v.verifier("Samia : accueil et « va voir Malo », sans offre ni question", (tv.commence_par(j, "visite_samia", "visite_samia_malo"), j.offres, j.choix), ([], 0, 0))
    vues.append(tv.etat_mission(jeu, M_GRILLE))
    tc.par_le_bord(jeu, HAUT, 68, "MOU_07")
    j = tv.parler_a(jeu, tv.MALO, reponses=[0])
    v.verifier("Malo : une seule boite de reponses (toutes bonnes), puis la fin", (j.choix, j.offres, "fin_mission" in j.evenements), (1, 0, True))
    vues.append(tv.etat_mission(jeu, M_GRILLE))
    v.verifier("les etapes vues : 2 (Samia) puis 3 (Malo) puis la fin ; au plus trois", (vues, len(set(vues) - {FINIE}) <= 3), ([2, 3, FINIE], True))
    v.verifier("niveau 3, trois points donnes en avancant", (tm.lire_tab(jeu, "wMissionNiveaux", M_GRILLE), jeu.lire("wPointsMission")), (3, 3))
    jeu.fin()


def test_samia_lance_la_visite_en_parlant_sans_question(v):
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_06", 9, 15)
    j = tv.parler_a(jeu, tv.SAMIA)
    v.verifier("Samia, croisee la premiere : la visite commence (carton), accueil, « va voir Malo » ; ni offre ni question",
               ("carton" in j.evenements, tv.commence_par(j, "visite_samia", "visite_samia_malo"), j.offres, j.choix), (True, [], 0, 0))
    v.verifier("etape 3 (Malo), deux points : Louane (1) et Samia (1)", (tv.etat_mission(jeu, M_GRILLE), jeu.lire("wPointsMission")), (3, 2))
    jeu.fin()


def test_la_grille_donne_un_indice_a_la_3e_relance_chez_louane(v):
    jeu = au_parvis_foot_et_vestiaire_faits()
    tv.parler_a(jeu, tv.LOUANE)
    v.verifier("la mission vient de commencer : compteur a zero", wrelance(jeu), 0)
    j = tv.parler_a(jeu, tv.LOUANE)
    v.verifier("1re relance : « va voir Samia » seul", tv.commence_par(j, "visite_louane_grille"), [])
    j = tv.parler_a(jeu, tv.LOUANE)
    v.verifier("2e relance : « va voir Samia » seul", (tv.commence_par(j, "visite_louane_grille"), wrelance(jeu)), ([], 2))
    j = tv.parler_a(jeu, tv.LOUANE)
    v.verifier("3e relance : l'indice (OU aller), PUIS la phrase normale", (tv.commence_par(j, "visite_indice_samia", "visite_louane_grille"), wrelance(jeu)), ([], RELANCE))
    j = tv.parler_a(jeu, tv.LOUANE)
    v.verifier("4e : l'indice reste donne, le compteur ne deborde pas", (tv.commence_par(j, "visite_indice_samia", "visite_louane_grille"), wrelance(jeu)), ([], RELANCE))
    v.verifier("rien n'a avance : etape 2, un point", (tv.etat_mission(jeu, M_GRILLE), jeu.lire("wPointsMission")), (2, 1))
    tc.par_le_bord(jeu, HAUT, 68, "MOU_06")
    j = tv.parler_a(jeu, tv.SAMIA)
    v.verifier("on avance (Samia) : etape 3, et le compteur repart de zero", (tv.etat_mission(jeu, M_GRILLE), wrelance(jeu)), (3, 0))
    jeu.fin()


def test_la_grille_donne_un_indice_a_la_3e_relance_chez_samia_et_chez_malo(v):
    jeu = au_parvis_foot_et_vestiaire_faits()
    tv.parler_a(jeu, tv.LOUANE)
    tc.par_le_bord(jeu, HAUT, 68, "MOU_06")
    tv.parler_a(jeu, tv.SAMIA)
    for i in (1, 2):
        j = tv.parler_a(jeu, tv.SAMIA)
        v.verifier(f"Samia, {i}re/e relance : « va voir Malo » seul", tv.commence_par(j, "visite_samia_malo"), [])
    j = tv.parler_a(jeu, tv.SAMIA)
    v.verifier("Samia, 3e relance : l'indice, puis « va voir Malo »", tv.commence_par(j, "visite_indice_malo", "visite_samia_malo"), [])
    jeu.fin()
    # Malo croise AVANT Samia : lui aussi dit OU aller au 3e passage (sa conversation d'ouverture compte : passage 1)
    jeu = tv.eleve_chez_maman()
    tc.fixer(jeu, "foot_fini")
    tc.fixer(jeu, "vest_fini")
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    j = tv.parler_a(jeu, tv.MALO)
    v.verifier("Malo, lance la visite : « va voir Samia », sans question", (tv.commence_par(j, "visite_malo_manque_samia"), j.offres, j.choix), ([], 0, 0))
    j = tv.parler_a(jeu, tv.MALO)
    v.verifier("Malo, 2e passage : « va voir Samia » seul", tv.commence_par(j, "visite_malo_manque_samia"), [])
    j = tv.parler_a(jeu, tv.MALO)
    v.verifier("Malo, 3e passage : l'indice (Samia est en bas), puis la phrase normale", tv.commence_par(j, "visite_indice_samia_malo", "visite_malo_manque_samia"), [])
    jeu.fin()


# ---------------------------------------------------------------------------------------------------------------- Le vestiaire
def vestiaire_pret():
    """A pied du parvis a la cour ; la visite et « Tir au but » sont faits : Malo lance le vestiaire."""
    jeu = tvest.a_pied_jusqu_a_la_cour()
    tq.visite_finie(jeu)
    tc.fixer(jeu, "foot_fini")
    return jeu


def test_le_vestiaire_se_joue_en_trois_etapes_au_plus_sans_aucune_question_avant(v):
    jeu = vestiaire_pret()
    vues = []
    j = tv.parler_a(jeu, tvest.MALO_COUR)
    v.verifier("Malo (cour) : la mission est lancee SANS offre ni question", (tv.commence_par(j, "vest_debut"), j.offres, j.choix, j.changements), ([], 0, 0, 0))
    vues.append(pa.etat(jeu, M_VEST))
    tvest.au_vestiaire(jeu)
    j = tv.parler_a(jeu, tvest.MALO_VEST, reponses=[0])
    v.verifier("Malo (vestiaire) : le sport (une boite, toutes bonnes), puis « pose ton sac »", (tv.commence_par(j, "vest_accueil", "vest_choix_a", "vest_malo_sac"), j.choix, j.offres), ([], 1, 0))
    vues.append(pa.etat(jeu, M_VEST))
    j = tv.lire_a(jeu, tvest.BANC, HAUT)
    v.verifier("le banc : le sac, Malo dit merci, l'objet, et la mission FINIT sur place (plus de retour chez Malo)",
               (tv.commence_par(j, "vest_banc", "vest_fin", "objet_recu"), "fin_mission" in j.evenements), ([], True))
    vues.append(pa.etat(jeu, M_VEST))
    v.verifier("les etapes vues : 2 (Malo, vestiaire) puis 3 (un banc) puis la fin ; au plus trois", (vues, len(set(vues) - {FINIE}) <= 3), ([2, 3, FINIE], True))
    v.verifier("niveau 3, quatre points", (pa.niveau(jeu, M_VEST), jeu.lire("wPointsMission")), (3, 4))
    jeu.fin()


def test_le_vestiaire_donne_un_indice_a_la_3e_relance_dans_la_cour_et_au_vestiaire(v):
    jeu = vestiaire_pret()
    tv.parler_a(jeu, tvest.MALO_COUR)
    for i in (1, 2):
        j = tv.parler_a(jeu, tvest.MALO_COUR)
        v.verifier(f"Malo (cour), relance {i} : la porte EPS seule", tv.commence_par(j, "vest_rappel_cour"), [])
    j = tv.parler_a(jeu, tvest.MALO_COUR)
    v.verifier("Malo (cour), 3e relance : l'indice (OU aller), PUIS la phrase normale", (tv.commence_par(j, "vest_indice_cour", "vest_rappel_cour"), wrelance(jeu)), ([], RELANCE))
    v.verifier("rien n'a avance : etape 2, un point", (pa.etat(jeu, M_VEST), jeu.lire("wPointsMission")), (2, 1))
    tvest.au_vestiaire(jeu)
    tv.parler_a(jeu, tvest.MALO_VEST, reponses=[1])
    for i in (1, 2):
        j = tv.parler_a(jeu, tvest.MALO_VEST)
        v.verifier(f"Malo (vestiaire), relance {i} : « pose ton sac » seul", tv.commence_par(j, "vest_malo_sac"), [])
    j = tv.parler_a(jeu, tvest.MALO_VEST)
    v.verifier("Malo (vestiaire), 3e relance : l'indice (les bancs), PUIS « pose ton sac »", (tv.commence_par(j, "vest_indice_banc", "vest_malo_sac"), wrelance(jeu)), ([], RELANCE))
    j = tv.lire_a(jeu, tvest.BANC, HAUT)
    v.verifier("apres l'indice, on peut finir : le banc finit la mission", (pa.etat(jeu, M_VEST), wrelance(jeu)), (FINIE, 0))
    jeu.fin()


def test_malo_lance_le_vestiaire_en_parlant_et_les_cinq_lieux_passent_avant(v):
    """Malo : la visite d'abord (grille finie, cinq lieux pas commences), puis le foot, puis le vestiaire lance sans question."""
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    tv.etat_apres_la_mission_1(jeu)
    tc.fixer(jeu, "vest_fini", leve=False)
    tc.fixer(jeu, "foot_fini", leve=False)
    j = tv.parler_a(jeu, tv.MALO, refus=1)
    v.verifier("grille finie : Malo propose d'abord les cinq lieux ; « Plus tard » ne commence rien", (j.offres, tv.propre(jeu, "visite_lieux_pris")), (1, False))
    j = tv.parler_a(jeu, tv.MALO, reponses=[1])
    v.verifier("ensuite le tir au but (sa propre question) : « Plus tard »", tv.commence_par(j, "foot_malo_offre", "foot_malo_non"), [])
    j = tv.parler_a(jeu, tv.MALO)
    v.verifier("puis le vestiaire : lance sans question, la mission commence",
               (tv.commence_par(j, "vest_debut"), j.offres, j.choix, pa.etat(jeu, M_VEST)), ([], 0, 0, 2))
    jeu.fin()
