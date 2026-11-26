"""SIMPL (26 novembre 2026) : le MELANGE des quatre branches SIMPL-A (visite, vestiaire), SIMPL-B (Karim, Samia, quatre adultes, retard),
SIMPL-C (Lise : sac, respire, CDI) et SIMPL-D (Lea, Sophie). Chaque branche passait seule ; ici on enchaine ce qu'elles se partagent a l'execution :

  - MALO (A + CINQ-LIEUX + foot + recreation) : une recreation en cours passe avant les cinq lieux ; les cinq lieux passent avant le foot et le vestiaire ;
  - SAMIA (A + B) : la visite se lance sans report, puis `proposer_reporte` de B (quatre adultes, retard) ;
  - LISE (B + C) : « Quatre adultes » en cours -> Lise dit son mot d'adulte (pas « Je respire ») ; la mission finie, Lise LANCE « Je respire » sans question ;
  - une mission de C en cours : Samia et Karim ne lancent rien d'autre (la garde « On change de mission ? »).
Aucun numero recopie : drapeaux par nom, missions lues a la source.
"""
import test_college as tc
import test_missions as tm
import test_paquet_a as pa
import test_quatre_coin_recre as qc
import test_visite as tv

SAMIA, KARIM_HALL, LISE, CHARTIER = qc.SAMIA, qc.KARIM_HALL, qc.LISE, qc.CHARTIER
FINIE = pa.FINIE


def test_malo_une_recreation_en_cours_passe_avant_les_cinq_lieux(v):
    """Grille finie, cinq lieux pas commences, mais « La recreation » en cours : Malo parle de la recreation, ne propose rien d'autre."""
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    tv.etat_apres_la_mission_1(jeu)
    tc.fixer(jeu, "recre_pris")
    j = tv.parler_a(jeu, tv.MALO)
    v.verifier("recreation en cours : aucune offre des cinq lieux, rien de commence", (j.offres, tv.propre(jeu, "visite_lieux_pris"), tv.propre(jeu, "vest_pris"), tv.propre(jeu, "foot_pris")),
               (0, False, False, False))
    jeu.fin()


def test_samia_la_visite_puis_quatre_adultes_puis_le_retard_sans_aucune_question(v):
    """Samia lance dans l'ordre : la visite (A), puis, la visite finie, « Quatre adultes » (B), puis, celle-ci finie, « Le mot de retard » (B)."""
    jeu = pa.debut("MOU_06", 9, 15)
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("1re : la visite, sans question", (j.offres, j.choix, tv.propre(jeu, "visite_grille_pris"), tv.propre(jeu, "quatre_pris")), (0, 0, True, False))
    jeu.fin()
    jeu = qc.debut("MOU_06", 9, 15)
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("visite finie : « Quatre adultes », sans question", (j.offres, j.choix, tv.propre(jeu, "quatre_pris"), tv.propre(jeu, "retard_pris")), (0, 0, True, False))
    jeu.fin()
    jeu = qc.debut("MOU_06", 9, 15)
    tc.fixer(jeu, "quatre_fini")
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("quatre adultes finie : « Le mot de retard », sans question", (j.offres, j.choix, tv.propre(jeu, "retard_pris")), (0, 0, True))
    jeu.fin()


def test_lise_quatre_adultes_en_cours_puis_je_respire_se_lance_sans_question(v):
    """B + C chez Lise : pendant « Quatre adultes », Lise est un des quatre adultes ; apres, parler a Lise lance « Je respire »."""
    M4 = pa.mission("quatre_adultes")
    jeu = qc.debut("MOU_06", 9, 15)
    tv.parler_a(jeu, SAMIA)
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    j = tv.parler_a(jeu, LISE)
    v.verifier("pendant « Quatre adultes » : Lise dit son nom d'adulte (quatre_lise), « Je respire » ne commence pas",
               (tv.commence_par(j, "quatre_lise", "objet_recu"), tv.propre(jeu, "respire_pris"), tv.propre(jeu, "quatre_lise")), ([], False, True))
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    tv.parler_a(jeu, KARIM_HALL)
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    tv.parler_a(jeu, CHARTIER)
    v.verifier("« Quatre adultes » finie", pa.etat(jeu, M4), FINIE)
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    tv.aborder(jeu, *LISE)
    jeu.attendre(90)
    v.verifier("la mission finie : Lise lance « Je respire » (pris leve), sans aucune question",
               (tv.propre(jeu, "respire_pris"), jeu.lire("wMissionEnCours")), (True, tm.numero_mission("je_respire")))
    jeu.fin()


def test_une_mission_de_lise_en_cours_samia_et_karim_ne_lancent_rien_d_autre(v):
    """C en cours (« Je respire » pris, pas fini) : Samia (visite faite) et Karim passent par « On change de mission ? » : « Non » ne lance rien."""
    jeu = qc.debut("MOU_06", 9, 15)
    tc.fixer(jeu, "respire_pris")
    j = tv.parler_a(jeu, SAMIA, reponses=[1])
    v.verifier("Samia : la garde demande (une question), « Non » : rien de commence", (tv.boites("changer_mission")[0] in j.boites_brutes, tv.propre(jeu, "quatre_pris"), tv.propre(jeu, "retard_pris")), (True, False, False))
    jeu.fin()
    jeu = pa.debut("MOU_08", 9, 15)
    tc.fixer(jeu, "respire_pris")
    j = tv.parler_a(jeu, KARIM_HALL, reponses=[1])
    v.verifier("Karim : la garde demande, « Non » : rien de commence", (tv.boites("changer_mission")[0] in j.boites_brutes, tv.propre(jeu, "oser_pris"), tv.propre(jeu, "parler_pris"), tv.propre(jeu, "plan_pris")),
               (True, False, False, False))
    jeu.fin()
