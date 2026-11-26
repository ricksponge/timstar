"""Paquet A du reservoir (docs/v2/25), A6 « Le sac de sport » (mission 26) et A7 « Le bon chemin » (mission 27), JOUES aux vraies touches.
(A5 « Le sac de demain » n'est pas ecrite : c'est un doublon de « Mon sac », mission 19. Voir tools/orchestration/pr/A5-A7.md.)

Meme pilote que test_paquet_a.py : le heros est Timothee, pose dans l'ecran par la vraie transition d'une porte ; il MARCHE (chemin au pixel
sur la collision lue dans la console), parle avec A, lit une zone avec A, repond aux choix avec bas / A. On attend des ETATS du jeu, jamais un
nombre d'images au juge. Les numeros d'ecran, de mission, de drapeau, d'etat sont LUS dans les sources et dans build/donnees.

Controle « on retire la ligne cle, le test echoue » (mesure a la main, avant et apres : voir tools/orchestration/pr/A5-A7.md) :
  - A6 : la ligne `poser DR_SPORT_PRIS` de Script_SportBureau (sans elle, papa n'entre jamais et la mission ne se suit plus) ;
  - A7 : la ligne `poser DR_CHEMIN_FINI` de Script_ChemGrille (sans elle, la mission ne finit pas).
"""
import os

from outils import RACINE
import test_college as tc
import test_paquet_a as pa
import test_visite as tv

FINIE = pa.FINIE
PAPA = (12, 8)                                     # Maximilien en civil (donnees/ecrans/int-11.txt)
BUREAU, SAC = tc.pos(5, 6), tc.pos(5, 8)
FLAGS_SPORT = ("sport_pris", "sport_dit", "sport_maman", "sport_fini")
FLAGS_CHEMIN = ("chemin_pris", "chemin_passage", "chemin_panneau", "chemin_fini")
AUTRES_PRIS = (("oser_pris", "oser_fini"), ("cahier_pris", "cahier_fini"), ("plateau_pris", "plateau_fini"),
               ("portes_pris", "portes_fini"), ("visite_lieux_pris", "visite_lieux_fini"), ("respire_pris", "respire_fini"),
               ("sac_pris", "sac_fini"))


def en_cours(jeu, pris):
    """Une AUTRE mission est en cours : son drapeau « pris » est leve, son drapeau « fini » ne l'est pas."""
    tc.fixer(jeu, pris)


# =====================================================================================================================
#  A6 « Le sac de sport » (mission 26) : INT-11, la chambre chez papa
# =====================================================================================================================
def chez_papa():
    return pa.debut("INT_11", 9, 15)


def test_le_sac_de_sport_trois_reponses_trois_bonnes(v):
    M = pa.mission("le_sac_de_sport")
    suites = (("sport_papa_terre", "sport_sac_pret", False), ("sport_papa_armoire", "sport_sac_pret", False),
              ("sport_papa_maman", "sport_sac_maman", True))
    import test_donner_objet as tdo          # (import local : test_donner_objet importe ce module)
    GOURDE = tdo.objet("OBJET_EL_ACC_GOURDE")
    for k, (texte, sac, maman) in enumerate(suites):
        jeu = chez_papa()
        v.verifier("OBJETS2 : avant la mission, pas de gourde", tdo.a_l_objet(jeu, GOURDE), False)
        # avant la mission : le sac dit son texte d'avant, papa n'est pas dans la chambre
        j = tv.lire_a(jeu, SAC, tc.GAUCHE)
        v.verifier("avant la mission : le sac d'avant", tv.commence_par(j, "oubli_sac_sport"), [])
        v.verifier("... rien n'est commence", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_SPORT)), (0, (False,) * 4))
        # 1. l'agenda
        j = tv.lire_a(jeu, BUREAU, tc.HAUT, photos={"boite": 1, "nom_boite": "A6-agenda"} if k == 0 else None)
        v.verifier("le bureau : l'agenda, puis qui demander", tv.commence_par(j, "sport_bureau_agenda"), [])
        v.verifier("mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        v.verifier("papa est entre (drapeau sport_pris)", pa.flags(jeu, FLAGS_SPORT), (True, False, False, False))
        if k == 0:
            pa.agenda(jeu, "A6-agenda-etape2")
        # 2. papa : la question
        j = tv.parler_a(jeu, PAPA, reponses=[k], photos={"boite": 1, "nom_boite": "A6-papa-question"} if k == 0 else None)
        v.verifier(f"papa, reponse {k} : la question, puis sa reponse", tv.commence_par(j, "sport_papa_question", texte), [])
        v.verifier("OBJETS2 : papa ne donne rien", tdo.a_l_objet(jeu, GOURDE), False)
        v.verifier(f"reponse {k} : trois points, etape 3", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (3, 3))
        v.verifier(f"reponse {k} : le sac est chez maman ? {maman}", pa.flags(jeu, FLAGS_SPORT), (True, True, maman, False))
        j = tv.parler_a(jeu, PAPA)
        v.verifier("papa, en attendant : va voir le sac", tv.commence_par(j, "sport_papa_rappel"), [])
        # 3. le sac
        j = tv.lire_a(jeu, SAC, tc.GAUCHE, photos={"boite": 1, "nom_boite": "A6-sac", "fin_mission": "A6-fin-mission"} if k == 2 else None)
        v.verifier(f"le sac : {sac}, puis « Tu as recu un objet ! »", tv.commence_par(j, sac, "objet_recu"), [])
        v.verifier(f"OBJETS2 : reponse {k} : la gourde est dans la collection", tdo.a_l_objet(jeu, GOURDE), True)
        v.verifier(f"reponse {k} : fini, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_SPORT)),
                   (FINIE, 3, (True, True, maman, True)))
        v.verifier(f"reponse {k} : l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        # apres : papa dit bonne nuit, le bureau et le sac redisent leur mot
        j = tv.parler_a(jeu, PAPA)
        v.verifier("apres la mission : bonne nuit", tv.commence_par(j, "sport_papa_nuit"), [])
        j = tv.lire_a(jeu, BUREAU, tc.HAUT)
        v.verifier("apres la mission : le bureau", tv.commence_par(j, "sport_bureau_fini"), [])
        j = tv.lire_a(jeu, SAC, tc.GAUCHE)
        v.verifier("apres la mission : le sac", tv.commence_par(j, sac), [])
        jeu.fin()


def test_le_sac_de_sport_regarder_le_sac_trop_tot_ne_bloque_rien(v):
    M = pa.mission("le_sac_de_sport")
    jeu = chez_papa()
    tv.lire_a(jeu, BUREAU, tc.HAUT)
    j = tv.lire_a(jeu, SAC, tc.GAUCHE)
    v.verifier("le sac avant d'avoir parle a papa : il renvoie vers papa", tv.commence_par(j, "sport_sac_tot"), [])
    v.verifier("... la mission n'avance pas et rien n'est perdu", (pa.etat(jeu, M), jeu.lire("wPointsMission"), pa.flags(jeu, FLAGS_SPORT)),
               (2, 1, (True, False, False, False)))
    j = tv.lire_a(jeu, BUREAU, tc.HAUT)
    v.verifier("le bureau, mission commencee : le rappel", tv.commence_par(j, "sport_bureau_rappel"), [])
    j = tv.parler_a(jeu, PAPA, reponses=[0])
    v.verifier("papa : toujours possible", tv.commence_par(j, "sport_papa_question", "sport_papa_terre"), [])
    j = tv.lire_a(jeu, SAC, tc.GAUCHE)
    v.verifier("le sac : la mission finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_le_sac_de_sport_une_seule_mission_a_la_fois(v):
    M = pa.mission("le_sac_de_sport")
    for pris, _ in AUTRES_PRIS:
        jeu = chez_papa()
        en_cours(jeu, pris)
        j = tv.lire_a(jeu, BUREAU, tc.HAUT)
        v.verifier(f"{pris} en cours : le bureau ne commence rien", tv.commence_par(j, "sport_occupe"), [])
        v.verifier("... la mission n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_SPORT)), (0, (False,) * 4))
        jeu.fin()


def test_le_sac_de_sport_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "sport_", 13)
    with open(os.path.join(RACINE, "donnees", "missions", "sac_de_sport.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de sport_pris a sport_fini", ligne[1:], ["sport_pris", "sport_fini"])
    jeu = chez_papa()
    for n in FLAGS_SPORT:
        tc.fixer(jeu, n)
    for n in FLAGS_SPORT:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", pa.flags(jeu, FLAGS_SPORT), (False,) * 4)
    jeu.fin()


# =====================================================================================================================
#  A7 « Le bon chemin » (mission 27) : MOU-01 ou MOU-02, puis MOU-03, MOU-05, MOU-06
# =====================================================================================================================
DEPART_PAPA, DEPART_MAMAN = ("MOU_01", tc.pos(5, 8)), ("MOU_02", tc.pos(5, 9))
PASSAGE, PANNEAU, GRILLE = tc.pos(9, 4), tc.pos(9, 11), tc.pos(9, 9)


def partir(depart, jeu=None, photos=None):
    ecran, a_pied = depart
    jeu = jeu or pa.debut(ecran, 9, 9)
    return jeu, tv.lire_a(jeu, a_pied, tc.BAS, photos=photos)


def le_chemin(v, M, jeu, nom, photos=False):
    """Le reste du trajet, de MOU-03 a MOU-06, dans l'ordre. Rend le dernier journal."""
    tc.aller_dans(jeu, "MOU_03", 9, 5)
    j = tv.lire_a(jeu, PASSAGE, tc.HAUT, photos={"boite": 1, "nom_boite": "A7-passage"} if photos else None)
    v.verifier(f"{nom} : le passage pieton", tv.commence_par(j, "chemin_passage"), [])
    v.verifier(f"{nom} : deux points, etape 3 (la grille)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (2, 3))
    tc.aller_dans(jeu, "MOU_05", 9, 15)
    j = tv.lire_a(jeu, PANNEAU, tc.HAUT, photos={"boite": 1, "nom_boite": "A7-panneau"} if photos else None)
    v.verifier(f"{nom} : le panneau", tv.commence_par(j, "chemin_panneau"), [])
    v.verifier(f"{nom} : SIMPL-B, le panneau n'est plus une etape : rien ne change", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (2, 3))
    tc.aller_dans(jeu, "MOU_06", 9, 15)
    return tv.lire_a(jeu, GRILLE, tc.HAUT, photos={"boite": 1, "nom_boite": "A7-grille", "fin_mission": "A7-fin-mission"} if photos else None)


def test_le_bon_chemin_depuis_papa_et_depuis_maman_au_meme_carrefour(v):
    M = pa.mission("le_bon_chemin")
    for k, (depart, texte) in enumerate(((DEPART_PAPA, "chemin_papa_depart"), (DEPART_MAMAN, "chemin_maman_depart"))):
        jeu = pa.debut(depart[0], 9, 9)
        v.verifier("sans la mission, la zone de depart ne commence rien", pa.etat(jeu, M), 0)
        jeu, j = partir(depart, jeu, photos={"boite": 1, "nom_boite": f"A7-depart-{'papa' if k == 0 else 'maman'}"})
        v.verifier(f"depart {k} : le texte du depart", tv.commence_par(j, texte), [])
        v.verifier(f"depart {k} : mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        if k == 0:
            pa.agenda(jeu, "A7-agenda-etape2")
        j = tv.lire_a(jeu, depart[1], tc.BAS)
        v.verifier("redemander le depart : « je suis deja en route », aucun point de plus", (tv.commence_par(j, "chemin_depart_deja"), jeu.lire("wPointsMission")), ([], 1))
        j = le_chemin(v, M, jeu, f"depart {k}", photos=(k == 0))
        v.verifier("la grille : le mot de la fin", tv.commence_par(j, "chemin_grille", "objet_recu"), [])
        v.verifier("fini, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_CHEMIN)), (FINIE, 3, (True, True, False, True)))
        v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        j = tv.lire_a(jeu, GRILLE, tc.HAUT)
        v.verifier("apres la mission, la grille redit un mot simple", tv.commence_par(j, "chemin_grille_libre"), [])
        tc.aller_dans(jeu, depart[0], 9, 9)
        j = tv.lire_a(jeu, depart[1], tc.BAS)
        v.verifier("apres la mission, le depart redit un mot simple", tv.commence_par(j, "chemin_depart_fini"), [])
        jeu.fin()


def test_le_bon_chemin_rien_ne_se_perd_et_l_ordre_est_libre(v):
    M = pa.mission("le_bon_chemin")
    # avant la mission : les trois zones disent un mot simple et ne commencent rien
    jeu = pa.debut("MOU_03", 9, 5)
    j = tv.lire_a(jeu, PASSAGE, tc.HAUT)
    v.verifier("avant la mission : le passage dit un mot", tv.commence_par(j, "chemin_passage_libre"), [])
    v.verifier("... rien n'est commence", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_CHEMIN)), (0, (False,) * 4))
    jeu.fin()
    # le panneau ne compte plus ; le passage fait avancer vers la grille ; la grille donne le point du passage qui manque
    jeu, _ = partir(DEPART_PAPA)
    tc.aller_dans(jeu, "MOU_05", 9, 15)
    tv.lire_a(jeu, PANNEAU, tc.HAUT)
    v.verifier("le panneau d'abord : il ne compte pas (un point, etape 2)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (1, 2))
    tc.aller_dans(jeu, "MOU_03", 9, 5)
    tv.lire_a(jeu, PASSAGE, tc.HAUT)
    v.verifier("le passage ensuite : deux points, etape 3 (la grille)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (2, 3))
    # la grille sans le passage ni le panneau : tous les points sont donnes quand meme
    jeu2, _ = partir(DEPART_MAMAN)
    tc.aller_dans(jeu2, "MOU_06", 9, 15)
    j = tv.lire_a(jeu2, GRILLE, tc.HAUT)
    v.verifier("la grille tout droit : fini, quatre points, niveau 3", (pa.etat(jeu2, M), pa.niveau(jeu2, M), pa.flags(jeu2, FLAGS_CHEMIN)),
               (FINIE, 3, (True, False, False, True)))
    jeu2.fin()
    jeu.fin()


def test_le_bon_chemin_une_seule_mission_a_la_fois(v):
    M = pa.mission("le_bon_chemin")
    for pris, _ in AUTRES_PRIS + (("sport_pris", "sport_fini"),):
        jeu = pa.debut("MOU_01", 9, 9)
        en_cours(jeu, pris)
        j = tv.lire_a(jeu, DEPART_PAPA[1], tc.BAS)
        v.verifier(f"{pris} en cours : le depart ne commence rien", tv.commence_par(j, "chemin_occupe"), [])
        v.verifier("... la mission n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_CHEMIN)), (0, (False,) * 4))
        jeu.fin()


def test_le_bon_chemin_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "chemin_", 14)   # 13 textes de la mission (dont 2 indices, SIMPL-B) + chemin_carrefour (deux_maisons.txt)
    with open(os.path.join(RACINE, "donnees", "missions", "bon_chemin.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de chemin_pris a chemin_fini", ligne[1:], ["chemin_pris", "chemin_fini"])
    jeu = pa.debut("MOU_01", 9, 9)
    for n in FLAGS_CHEMIN:
        tc.fixer(jeu, n)
    for n in FLAGS_CHEMIN:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", pa.flags(jeu, FLAGS_CHEMIN), (False,) * 4)
    jeu.fin()
