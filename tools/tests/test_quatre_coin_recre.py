"""Paquet A du reservoir (docs/v2/25), A8 « Quatre adultes » (mission 28), A11 « Un coin calme » (mission 29) et A12 « La recreation »
(mission 30), JOUES aux vraies touches.

Meme pilote que test_paquet_a.py / test_sac_chemin.py : le heros est Timothee, pose dans l'ecran par la vraie transition d'une porte ; il MARCHE
(chemin au pixel sur la collision lue dans la console), parle avec A, lit une zone avec A, repond aux choix avec bas / A. On attend des ETATS du
jeu, jamais un nombre d'images au juge. Les numeros d'ecran, de mission, de drapeau, d'etat sont LUS dans les sources et dans build/donnees.
« La visite » est posee FINIE sans etre jouee (drapeaux + mission finie) : ces trois missions viennent apres elle.

Controle « on retire la ligne cle, le test echoue » (mesure a la main, avant et apres : voir tools/orchestration/pr/A8-A12.md) :
  - A8 : la ligne `poser DR_QUATRE_FINI` de Script_QuatreSuite (sans elle, la mission ne finit pas) ;
  - A11 : la ligne `poser DR_COIN_BUREAU` de Script_CoinOctaveHall (sans elle, Octave n'arrive jamais au bureau de Lise) ;
  - A12 : la ligne `poser DR_RECRE_FINI` de Script_RecreFin (sans elle, la mission ne finit pas).
"""
import os

from outils import RACINE
import test_college as tc
import test_donner_objet as tdo
import test_paquet_a as pa
import test_visite as tv

FINIE = pa.FINIE
BAS, HAUT, GAUCHE, DROITE = pa.BAS, pa.HAUT, pa.GAUCHE, pa.DROITE
FLAGS_QUATRE = ("quatre_pris", "quatre_samia", "quatre_karim", "quatre_lise", "quatre_chartier", "quatre_fini")
FLAGS_COIN = ("coin_pris", "coin_hall", "coin_bureau", "coin_assis", "coin_fini")
FLAGS_RECRE = ("recre_pris", "recre_fini")
SAMIA, KARIM_HALL, LISE, CHARTIER, OCTAVE_CLASSE = (13, 10), (6, 4), (12, 7), (7, 4), (12, 8)
OCTAVE_HALL, OCTAVE_BUREAU = (13, 5), (7, 8)
KARIM_COUR, AGATHE, MALO = (17, 10), (11, 7), (6, 6)
BANC = tc.pos(2, 8)                                # sous le banc de gauche (declencheur 2 7 2 1), face au haut
PRIS_ET_FINI = (("oser_pris", "oser_fini"), ("cahier_pris", "cahier_fini"), ("plateau_pris", "plateau_fini"),
                ("portes_pris", "portes_fini"), ("respire_pris", "respire_fini"), ("sac_pris", "sac_fini"),
                ("quatre_pris", "quatre_fini"), ("coin_pris", "coin_fini"), ("recre_pris", "recre_fini"),
                ("retard_pris", "retard_fini"), ("parler_pris", "parler_fini"), ("sport_pris", "sport_fini"), ("chemin_pris", "chemin_fini"),
                ("karate_pris", "karate_fini"), ("foot_pris", "foot_fini"), ("carnet_pris", "carnet_fini"), ("affiche_pris", "affiche_fini"),
                ("aider_pris", "aider_fini"), ("visite_grille_pris", "visite_grille_fini"),
                ("visite_lieux_pris", "visite_lieux_fini"),
                ("plan_pris", "plan_fini"), ("rythme_pris", "rythme_fini"), ("roles_pris", "roles_fini"), ("pain_pris", "pain_fini"))   # + l'episode 9 (25 nov. 2026)   # + A3, A9, A6, A7 (fusion jalon 4), « Karate » (33), « Tir au but » (34), B3 (25, 31, 32), la visite (M2 : une mission comme les autres)


def visite_finie(jeu):
    """Pose, sans la jouer, ce que « La visite » laisse derriere elle : ses drapeaux, ses deux missions finies."""
    for n in tv.DRAPEAUX_M1 + tv.DRAPEAUX_M2:
        tc.fixer(jeu, n)
    for m in (tv.M1, tv.M2):
        jeu.pb.memory[jeu.adresse("wMissionEtapes") + m] = FINIE


def debut(ident, col, ligne, visite=True):
    jeu = tv.eleve_chez_maman()
    if visite:
        visite_finie(jeu)               # AVANT d'entrer dans l'ecran : un personnage a presence= se charge avec l'ecran
    tc.aller_dans(jeu, ident, col, ligne)
    return jeu


def occupe(jeu, ce_qui_est_en_cours):
    """Une AUTRE mission est en cours : son drapeau « pris » est leve, son drapeau « fini » ne l'est pas."""
    tc.fixer(jeu, ce_qui_est_en_cours)


# =====================================================================================================================
#  A8 « Quatre adultes » (mission 28) : MOU-06, MOU-08, MOU-12, MOU-10
# =====================================================================================================================
def test_quatre_adultes_parcours_exemplaire(v):
    M = pa.mission("quatre_adultes")
    jeu = debut("MOU_06", 9, 15)
    CARTES = [tdo.objet(n) for n in ("OBJET_EL_CARTE_SAMIA", "OBJET_EL_CARTE_KARIM", "OBJET_ED_CARTE_CHEVALIER", "OBJET_EL_CARTE_CHARTIER")]   # Samia, Karim, Lise, Mme Chartier
    v.verifier("OBJETS2 : avant la mission, aucune des quatre cartes", [tdo.a_l_objet(jeu, o) for o in CARTES], [False] * 4)
    j = tv.parler_a(jeu, SAMIA, photos={"boite": 1, "nom_boite": "A8-samia"})
    v.verifier("Samia : son nom, une chose, qui voir ensuite, puis sa carte", tv.commence_par(j, "quatre_samia", "objet_recu"), [])
    v.verifier("OBJETS2 : la carte de Samia, et elle seule", [tdo.a_l_objet(jeu, o) for o in CARTES], [True, False, False, False])
    v.verifier("aucune question avant la mission", (j.offres, j.choix), (0, 0))
    v.verifier("mission commencee, etape 2 (les autres adultes), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    v.verifier("drapeaux : pris et Samia", pa.flags(jeu, FLAGS_QUATRE), (True, True, False, False, False, False))
    pa.agenda(jeu, "A8-agenda")
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("Samia, en cours : le rappel, sans point de plus", (tv.commence_par(j, "quatre_samia_rappel"), jeu.lire("wPointsMission")), ([], 1))
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    j = tv.parler_a(jeu, KARIM_HALL, photos={"boite": 1, "nom_boite": "A8-karim"})
    v.verifier("Karim : son nom, une chose, puis sa carte", tv.commence_par(j, "quatre_karim", "objet_recu"), [])
    v.verifier("deux points, etape 2 (les autres adultes)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (2, 2))
    v.verifier("OBJETS2 : la carte de Karim en plus", [tdo.a_l_objet(jeu, o) for o in CARTES], [True, True, False, False])
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    j = tv.parler_a(jeu, LISE)
    v.verifier("Lise : son nom, une chose, puis sa carte", tv.commence_par(j, "quatre_lise", "objet_recu"), [])
    v.verifier("trois points, etape 3 (le dernier adulte)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (3, 3))
    v.verifier("OBJETS2 : la carte de Lise en plus", [tdo.a_l_objet(jeu, o) for o in CARTES], [True, True, True, False])
    pa.agenda(jeu, "A8-agenda-etape3")
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    j = tv.parler_a(jeu, CHARTIER, photos={"boite": 1, "nom_boite": "A8-chartier", "fin_mission": "A8-fin-mission"})
    v.verifier("Mme Chartier : son nom, une chose, sa carte, puis le mot de la fin", tv.commence_par(j, "quatre_chartier", "objet_recu", "quatre_fin"), [])
    v.verifier("OBJETS2 : les quatre cartes sont dans la collection", [tdo.a_l_objet(jeu, o) for o in CARTES], [True] * 4)
    v.verifier("mission finie, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_QUATRE)),
               (FINIE, 3, (True, True, True, True, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    # apres : Mme Chartier est la Mme Chartier d'avant (« Cahier oublie » peut commencer, elle redit son accueil)
    j = tv.parler_a(jeu, CHARTIER)
    v.verifier("apres la mission : Mme Chartier reprend son accueil et « Cahier oublie » peut commencer", tv.commence_par(j, "college_chartier_classe", "cahier_chartier_debut"), [])
    tc.aller_dans(jeu, "MOU_06", 9, 15)
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("apres la mission : la Samia ordinaire", tv.commence_par(j, "college_samia_grille"), [])
    jeu.fin()


def test_quatre_adultes_dans_n_importe_quel_ordre_et_se_reparler_ne_donne_rien(v):
    M = pa.mission("quatre_adultes")
    jeu = debut("MOU_06", 9, 15)
    tv.parler_a(jeu, SAMIA)
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    tv.parler_a(jeu, LISE)
    v.verifier("Lise d'abord : deux points, etape 2 (les autres adultes)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (2, 2))
    j = tv.parler_a(jeu, LISE)
    v.verifier("Lise deux fois : le meme texte, aucun point de plus", (tv.commence_par(j, "quatre_lise"), jeu.lire("wPointsMission")), ([], 2))
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    tv.parler_a(jeu, KARIM_HALL)
    v.verifier("Karim ensuite : trois points, etape 3 (le dernier adulte)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (3, 3))
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    j = tv.parler_a(jeu, CHARTIER)
    v.verifier("Mme Chartier en dernier : la mission finit", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_quatre_adultes_ne_commence_ni_pendant_la_visite_ni_pendant_une_autre_mission(v):
    M = pa.mission("quatre_adultes")
    # avant la visite : Samia ouvre la visite (c'est elle, la grille), pas « Quatre adultes »
    jeu = debut("MOU_06", 9, 15, visite=False)
    tv.parler_a(jeu, SAMIA)
    v.verifier("avant la visite : la visite commence, pas « Quatre adultes »", (pa.etat(jeu, tv.M1) != 0, pa.etat(jeu, M), pa.flags(jeu, FLAGS_QUATRE)),
               (True, 0, (False,) * 6))
    jeu.fin()
    for pris, fini in PRIS_ET_FINI:
        if pris == "quatre_pris":
            continue
        jeu = debut("MOU_06", 9, 15, visite=not pris.startswith("visite_"))     # (la visite « en cours » : pas posee finie)
        occupe(jeu, pris)
        j = tv.parler_a(jeu, SAMIA)
        if pris.startswith("visite_"):                  # la visite est portee par Samia elle-meme : en cours, elle dit son texte de la visite
            v.verifier(f"{pris} en cours : « Quatre adultes » ne commence pas", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_QUATRE)), (0, (False,) * 6))
            jeu.fin()
            continue
        if pris == "retard_pris":                       # A3 est portee par Samia elle-meme : en cours, elle redit son objectif
            v.verifier("retard_pris en cours : Samia redit l'objectif de A3", tv.commence_par(j, "retard_samia_rappel"), [])
        else:
            v.verifier(f"{pris} en cours : Samia reste la Samia ordinaire", tv.commence_par(j, "college_samia_grille"), [])
        v.verifier("... « Quatre adultes » n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_QUATRE)), (0, (False,) * 6))
        jeu.fin()


def test_quatre_adultes_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "quatre_", 9)
    with open(os.path.join(RACINE, "donnees", "missions", "quatre_adultes.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de quatre_pris a quatre_fini", ligne[1:], ["quatre_pris", "quatre_fini"])
    jeu = debut("MOU_06", 9, 15)
    for n in FLAGS_QUATRE:
        tc.fixer(jeu, n)
    for n in FLAGS_QUATRE:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", pa.flags(jeu, FLAGS_QUATRE), (False,) * 6)
    jeu.fin()


# =====================================================================================================================
#  A11 « Un coin calme » (mission 29) : MOU-10, MOU-08, MOU-12
# =====================================================================================================================
def test_un_coin_calme_parcours_exemplaire_et_trois_reponses(v):
    M = pa.mission("un_coin_calme")
    for k, (debut_rep, texte_debut) in enumerate(((0, "coin_octave_oui"), (1, "coin_octave_lise"), (0, "coin_octave_oui"))):
        suite = ("coin_lise_livre_ok", "coin_lise_assis", "coin_lise_repartir")[k]
        jeu = debut("MOU_10", 9, 15)
        j = tv.parler_a(jeu, OCTAVE_CLASSE, reponses=[debut_rep], photos={"boite": 1, "nom_boite": "A11-octave"} if k == 0 else None)
        v.verifier("Octave : trop de bruit, un endroit calme, la reponse", tv.commence_par(j, "coin_octave_debut", texte_debut), [])
        v.verifier("mission commencee, etape 2 (Octave, au hall), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        v.verifier("drapeaux : pris, Octave attend au hall", pa.flags(jeu, FLAGS_COIN), (True, True, False, False, False))
        j = tv.parler_a(jeu, OCTAVE_CLASSE)
        v.verifier("Octave, en cours : il suit, va au hall", tv.commence_par(j, "coin_octave_rappel"), [])
        # le hall : Octave y est (presence=coin_hall)
        tc.aller_dans(jeu, "MOU_08", 9, 15)
        j = tv.parler_a(jeu, OCTAVE_HALL, photos={"boite": 1, "nom_boite": "A11-hall"} if k == 0 else None)
        v.verifier("Octave au hall : il hoche la tete, sans un mot", tv.commence_par(j, "coin_octave_hall"), [])
        v.verifier("deux points, etape 3 (Lise), Octave n'est plus au hall mais au bureau", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_COIN)),
                   (2, 3, (True, False, True, False, False)))
        pa.agenda(jeu, "A11-agenda-etape3") if k == 0 else None
        # le bureau de Lise : Octave y est (presence=coin_bureau)
        tc.aller_dans(jeu, "MOU_12", 9, 15)
        j = tv.parler_a(jeu, LISE, photos={"boite": 1, "nom_boite": "A11-lise-accueil"} if k == 0 else None)
        v.verifier("Lise : elle ouvre sans question", tv.commence_par(j, "coin_lise_accueil"), [])
        v.verifier("trois points, etape 4 (un livre)", (jeu.lire("wPointsMission"), pa.etat(jeu, M)), (3, 4))
        j = tv.parler_a(jeu, OCTAVE_BUREAU, photos={"boite": 1, "nom_boite": "A11-octave-bureau"} if k == 0 else None)
        v.verifier("Octave au bureau : il regarde un livre", tv.commence_par(j, "coin_octave_bureau"), [])
        j = tv.parler_a(jeu, LISE, reponses=[k], photos={"boite": 1, "nom_boite": "A11-lise-livre", "fin_mission": "A11-fin-mission"} if k == 0 else None)
        v.verifier(f"Lise, reponse {k} : la question, la reponse, « on repart quand on veut »", tv.commence_par(j, "coin_lise_livre", suite, "coin_lise_fin", "objet_recu"), [])
        v.verifier("mission finie, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_COIN)),
                   (FINIE, 3, (True, False, False, True, True)))
        v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        v.verifier("T100 : l'autocollant « le coin calme » est dans la collection", tdo.a_l_objet(jeu, tdo.COIN_CALME), True)
        # apres : Octave redevient l'Octave de la salle, Lise la Lise d'avant
        tc.fixer(jeu, "portes_pris")            # SIMPL-C : sans mission en cours, Lise lance « Je respire » (test_respire.py) ; avec une autre en cours (et « Non »), c'est la Lise d'avant
        j = tv.parler_a(jeu, LISE)
        v.verifier("apres la mission : la Lise d'avant (aiguillage), plus « Quatre adultes » ni « Un coin calme »", tv.commence_par(j, "college_lise_visite"), [])
        jeu.fin()


def test_un_coin_calme_chez_lise_sans_octave_rien_n_est_perdu_et_sans_la_visite_il_se_joue_aussi(v):
    M = pa.mission("un_coin_calme")
    jeu = debut("MOU_10", 9, 15)
    tv.parler_a(jeu, OCTAVE_CLASSE, reponses=[0])
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    j = tv.parler_a(jeu, LISE)
    v.verifier("Lise, Octave pas encore venu : « Octave peut venir avec toi »", tv.commence_par(j, "coin_lise_seul"), [])
    v.verifier("... rien n'avance, rien n'est perdu", (pa.etat(jeu, M), jeu.lire("wPointsMission"), pa.flags(jeu, FLAGS_COIN)), (2, 1, (True, True, False, False, False)))
    jeu.fin()
    # M2 : la visite n'est plus obligatoire. Sans l'avoir faite, Octave propose « Un coin calme » comme apres (cf. test_ordre_libre.py)
    jeu = debut("MOU_10", 9, 15, visite=False)
    j = tv.parler_a(jeu, OCTAVE_CLASSE, reponses=[0])
    v.verifier("sans la visite : Octave propose « Un coin calme »", tv.commence_par(j, "coin_octave_debut", "coin_octave_oui"), [])
    v.verifier("... la mission est commencee, la visite pas", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_COIN)[0], pa.etat(jeu, tv.M1)), (2, True, 0))
    jeu.fin()


def test_un_coin_calme_une_seule_mission_a_la_fois(v):
    M = pa.mission("un_coin_calme")
    for pris, _ in PRIS_ET_FINI:
        if pris == "coin_pris" or pris == "cahier_pris":
            continue
        jeu = debut("MOU_10", 9, 15, visite=not pris.startswith("visite_"))
        occupe(jeu, pris)
        j = tv.parler_a(jeu, OCTAVE_CLASSE, reponses=[0])
        v.verifier(f"{pris} en cours : Octave reste l'Octave d'avant", tv.commence_par(j, "college_octave_place", "college_octave_oui"), [])
        v.verifier("... « Un coin calme » n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_COIN)), (0, (False,) * 5))
        jeu.fin()


def test_un_coin_calme_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "coin_", 13)
    with open(os.path.join(RACINE, "donnees", "missions", "un_coin_calme.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de coin_pris a coin_fini", ligne[1:], ["coin_pris", "coin_fini"])
    jeu = debut("MOU_10", 9, 15)
    for n in FLAGS_COIN:
        tc.fixer(jeu, n)
    for n in FLAGS_COIN:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", pa.flags(jeu, FLAGS_COIN), (False,) * 5)
    jeu.fin()


# =====================================================================================================================
#  A12 « La recreation » (mission 30) : MOU-07
# =====================================================================================================================
def test_la_recreation_trois_places_trois_bonnes_reponses(v):
    M = pa.mission("la_recreation")
    suites = (("agathe", AGATHE, "recre_agathe"), ("malo", MALO, "recre_malo"), ("banc", None, "recre_banc"))
    for k, (nom, perso, texte) in enumerate(suites):
        jeu = debut("MOU_07", 9, 15)
        AGATHE_CARTE = tdo.objet("OBJET_ED_CARTE_LEFEVRE")        # OBJETS2 : la carte d'Agathe (ligne reutilisee en place dans objets.txt)
        v.verifier("OBJETS2 : avant la recre, pas de carte d'Agathe", tdo.a_l_objet(jeu, AGATHE_CARTE), False)
        j = tv.parler_a(jeu, KARIM_COUR, photos={"boite": 1, "nom_boite": "A12-karim"} if k == 0 else None)
        v.verifier("Karim surveille : « C'est la recre ! », trois places", tv.commence_par(j, "recre_karim_debut"), [])
        v.verifier("OBJETS2 : Karim ne donne rien", tdo.a_l_objet(jeu, AGATHE_CARTE), False)
        v.verifier("mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        if k == 0:
            pa.agenda(jeu, "A12-agenda")
        j = tv.parler_a(jeu, KARIM_COUR)
        v.verifier("Karim, en cours : le rappel", tv.commence_par(j, "recre_karim_rappel"), [])
        photos = {"boite": 1, "nom_boite": "A12-" + nom} if k < 2 else {"boite": 1, "nom_boite": "A12-banc", "fin_mission": "A12-fin-mission"}
        if perso:
            j = tv.parler_a(jeu, perso, photos=photos)
        else:
            j = tv.lire_a(jeu, BANC, HAUT, photos=photos)
        v.verifier(f"place {nom} : l'accueil, le mot de la fin, puis « Tu as recu un objet ! »", tv.commence_par(j, texte, "recre_fin", "objet_recu"), [])
        v.verifier(f"OBJETS2 : place {nom} : la carte d'Agathe est dans la collection", tdo.a_l_objet(jeu, AGATHE_CARTE), True)
        v.verifier("mission finie, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_RECRE)), (FINIE, 3, (True, True)))
        v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        # apres : chacun a repris son texte
        j = tv.parler_a(jeu, KARIM_COUR)
        v.verifier("apres la mission : Karim dit « Bonne recre ! »", tv.commence_par(j, "recre_karim_fini"), [])
        tc.fixer(jeu, "roles_fini")         # 25 nov. 2026 (episode 9) : Agathe proposerait ensuite « Le jeu de roles » (test_episode9.py)
        j = tv.parler_a(jeu, AGATHE)
        v.verifier("apres la mission : Agathe reprend son texte", tv.commence_par(j, "college_agathe_cour"), [])
        j = tv.lire_a(jeu, BANC, HAUT)
        v.verifier("apres la mission : le banc n'est qu'un banc", tv.commence_par(j, "recre_banc_simple"), [])
        jeu.fin()


def test_la_recreation_pas_avant_la_visite_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("la_recreation")
    # avant la visite : le banc n'est qu'un banc tant que la mission n'est pas commencee (M2 : Karim est dans la cour des le debut)
    jeu = debut("MOU_07", 9, 15, visite=False)
    j = tv.lire_a(jeu, BANC, HAUT)
    v.verifier("avant la visite : le banc n'est qu'un banc", tv.commence_par(j, "recre_banc_simple"), [])
    v.verifier("... rien n'est commence", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_RECRE)), (0, (False, False)))
    jeu.fin()
    for pris, _ in PRIS_ET_FINI:
        if pris == "recre_pris":
            continue
        jeu = debut("MOU_07", 9, 15, visite=not pris.startswith("visite_"))
        occupe(jeu, pris)
        j = tv.parler_a(jeu, KARIM_COUR)
        v.verifier(f"{pris} en cours : Karim dit seulement « Bonne recre ! »", tv.commence_par(j, "recre_karim_fini"), [])
        v.verifier("... « La recreation » n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_RECRE)), (0, (False, False)))
        jeu.fin()


def test_la_recreation_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "recre_", 8)
    with open(os.path.join(RACINE, "donnees", "missions", "recreation.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de recre_pris a recre_fini", ligne[1:], ["recre_pris", "recre_fini"])
    jeu = debut("MOU_07", 9, 15)
    for n in FLAGS_RECRE:
        tc.fixer(jeu, n)
    for n in FLAGS_RECRE:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", pa.flags(jeu, FLAGS_RECRE), (False, False))
    jeu.fin()
