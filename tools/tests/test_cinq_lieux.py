"""CINQ-LIEUX (25 novembre 2026) : « Les cinq lieux » est facile, et AUCUNE mission commencee ne peut bloquer les autres.

Cause mesuree du blocage : Malo donnait « Les cinq lieux » sans rien demander ; toute mission commencee et pas finie fermait toutes les autres
(la garde `autres_missions`, « une seule mission a la fois », et le jeu ne savait pas laisser une mission). Maintenant :
  1. Malo DEMANDE (« Oui / Plus tard ») ; le plan du hall se lit sans question ; trois etapes ; la mission finit sur place, au dernier lieu.
  2. Parler a un personnage qui propose une mission pendant qu'une autre est en cours pose « On change de mission ? ». Non : comme avant.
     Oui : le personnage propose la sienne ; si une mission commence, l'ancienne est LAISSEE (AbandonnerMission : ses drapeaux sont baisses,
     son etape revient a 0 ; son donneur la repropose). Les numeros viennent des sources et des donnees, jamais recopies.
"""
import os
import re

from outils import RACINE
import test_college as tc
import test_missions as tm
import test_ordre_libre as ol
import test_paquet_a as pa
import test_visite as tv
from test_ecran import appeler

DONNEES = os.path.join(RACINE, "donnees")


def noms_des_drapeaux():
    """Les noms de drapeaux de donnees/drapeaux.txt, dans l'ordre du fichier (les plages de missions sont des suites de noms)."""
    noms = []
    with open(os.path.join(DONNEES, "drapeaux.txt"), encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.strip()
            if ligne and not ligne.startswith((";", "[")):
                noms.append(ligne.split()[0])
    return noms


def plage(premier, dernier):
    noms = noms_des_drapeaux()
    return noms[noms.index(premier):noms.index(dernier) + 1]


def commencer_a_la_main(jeu, mission):
    """Met `mission` « en cours » comme le jeu le fait : drapeau « pris » et un drapeau d'etape leves, etape 2, mission en cours."""
    premier, dernier = ol.missions_de_l_eleve(True)[mission]
    drapeaux = plage(premier, dernier)
    tc.fixer(jeu, premier)
    if len(drapeaux) > 3:
        tc.fixer(jeu, drapeaux[2])
    m = jeu.pb.memory
    n = tm.numero_mission(mission)
    m[jeu.adresse("wMissionEnCours")] = n
    m[jeu.adresse("wMissionEtapes") + n] = 2
    return drapeaux, n


def test_laisser_une_mission_la_remet_a_zero_pour_chaque_mission_de_l_eleve(v):
    """Pour CHAQUE mission des episodes (et « Tir au but ») : commencee, puis laissee (AbandonnerMission, appelee par `mission N`) :
    tous ses drapeaux sont baisses (son donneur la repropose), son etape revient a 0 ; une mission FINIE voisine ne bouge pas."""
    jeu = tv.eleve_chez_maman()
    for mission in ol.missions_de_l_eleve(True):
        drapeaux, n = commencer_a_la_main(jeu, mission)
        v.verifier(f"{mission} : commencee (drapeau « pris » leve, etape 2)", (tc.drapeau(jeu, drapeaux[0]), tv.etat_mission(jeu, n)), (True, 2))
        appeler(jeu, "AbandonnerMission", A=n)
        restes = [d for d in drapeaux if tc.drapeau(jeu, d)]
        v.verifier(f"{mission} : laissee : aucun de ses {len(drapeaux)} drapeaux ne reste, etape 0", (restes, tv.etat_mission(jeu, n)), ([], 0))
    jeu.fin()


def test_chaque_mission_est_proposee_pendant_qu_une_autre_est_en_cours_le_scenario_mesure(v):
    """Le scenario mesure : « Les cinq lieux » commencee (Malo), puis on veut « Les trois portes » (Hugo) : avant, 0 offre, 0 mission ;
    maintenant la question, Oui, la mission commence, l'ancienne est laissee ; puis on revient finir « Les cinq lieux ». Le compte de la fin
    a 70 % ne compte pas une mission laissee."""
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    tv.etat_apres_la_mission_1(jeu)
    tv.parler_a(jeu, tv.MALO)
    M2 = tm.numero_mission("cinq_lieux")
    v.verifier("« Les cinq lieux » est en cours", (tv.etat_mission(jeu, M2), jeu.lire("wMissionEnCours")), (1, M2))
    # Karim : un lieu trouve (un point), pour que laisser la mission ait quelque chose a remettre a zero
    tv.au_hall(jeu)
    tv.parler_a(jeu, tv.KARIM)
    v.verifier("un lieu trouve (la vie scolaire)", (tv.propre(jeu, "visite_vs"), jeu.lire("wPointsMission")), (True, 1))
    tv.du_hall_a_la_cour(jeu)
    tc.aller_dans(jeu, "MOU_09", 9, 15)
    # Non : comme avant, rien ne change
    j = tv.parler_a(jeu, pa.HUGO)
    v.verifier("Hugo, « Non, je continue » : la question est posee une fois, rien ne commence, « Les cinq lieux » reste en cours",
               (j.changements, tv.propre(jeu, "portes_pris"), tv.etat_mission(jeu, M2)), (1, False, 2))
    # Oui : la mission de Hugo commence, l'ancienne est laissee
    j = tv.parler_a(jeu, pa.HUGO, changer=True)
    v.verifier("Hugo, « Oui, changer » : « Les trois portes » commence", (j.changements, tv.propre(jeu, "portes_pris")), (1, True))
    v.verifier("... « Les cinq lieux » est laissee : etape 0, drapeaux baisses (lieu 1 compris)",
               (tv.etat_mission(jeu, M2), tv.propre(jeu, "visite_lieux_pris"), tv.propre(jeu, "visite_vs")), (0, False, False))
    v.verifier("... la mission en cours est « Les trois portes » (les points de « Les cinq lieux » ne sont pas gardes : 1 au plus, celui de Hugo)",
               (jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission") <= 1), (tm.numero_mission("les_trois_portes"), True))
    v.verifier("... aucune mission FINIE en plus (la fin a 70 % ne compte pas une mission laissee)",
               [n for n in ol.missions_de_l_eleve(True) if tv.etat_mission(jeu, tm.numero_mission(n)) == tv.FINIE], ["derriere_la_grille"])
    # on revient chez Malo : il redonne « Les cinq lieux » (Oui au changement, Oui a l'offre), et on la finit
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    j = tv.parler_a(jeu, tv.MALO, changer=True)
    v.verifier("Malo : la question du changement, puis son offre acceptee : « Les cinq lieux » recommence a zero",
               (j.changements, j.offres, tv.etat_mission(jeu, M2), tv.propre(jeu, "visite_vs"), tv.propre(jeu, "portes_pris"),
                tv.etat_mission(jeu, tm.numero_mission("les_trois_portes"))), (1, 1, 1, False, False, 0))
    tv.au_hall(jeu)
    tv.parler_a(jeu, tv.KARIM)
    tv.lire_a(jeu, tc.pos(12, 10), tv.HAUT)
    tv.du_hall_a_la_cour(jeu)
    tv.au_self(jeu)
    j = tv.parler_a(jeu, tv.LILA)
    v.verifier("la mission se finit au self, apres un detour par une autre mission",
               (tv.etat_mission(jeu, M2), tm.lire_tab(jeu, "wMissionNiveaux", M2), "fin_mission" in j.evenements), (tv.FINIE, 3, True))
    jeu.fin()


def test_les_cinq_lieux_ont_trois_etapes_chacune_avec_un_endroit_et_se_lisent_sans_question(v):
    with open(os.path.join(DONNEES, "missions", "visite.txt"), encoding="utf-8") as f:
        bloc = f.read().split("[cinq_lieux]")[1]
    etapes = re.findall(r"^etape (\d+) (.*)$", bloc, re.M)
    v.verifier("trois etapes au plus", len(etapes) <= 3, True)
    for _, titre in etapes:
        v.verifier(f"« {titre} » : au plus 18 caracteres, un endroit nomme (hall ou self)", (len(titre) <= 18, bool(re.search(r"hall|self", titre))), (True, True))
    v.verifier("les points et les seuils n'ont pas change (5 points, seuils 3 et 4)", (re.search(r"^points (\d+)", bloc, re.M)[1], re.search(r"^seuils (.*)$", bloc, re.M)[1]), ("5", "3 4"))
    with open(os.path.join(RACINE, "src", "scripts_visite.asm"), encoding="utf-8") as f:
        code = f.read()
    plan = code.split("Script_VisitePlan:")[1].split("Script_VisiteLila:")[0] if "Script_VisiteLila:" in code else ""
    v.verifier("le script du plan ne pose aucune question", "choix" in plan.split(";")[0] if False else bool(re.search(r"^\s*choix\b", plan, re.M)), False)
