"""Parc (jalon 6) : trois missions courtes de l'eleve dans les lieux du bourg, JOUEES aux vraies touches, A PIED depuis le parvis du college.
  3 « A l'etang » (BOURG-14)   : papy Pierre au bout du ponton, les canards, papy Pierre ; la carte du canard (co_carte_canard).
  4 « Aux jardins » (BOURG-16) : papi Jacques sur sa parcelle, les pousses, papi Jacques ; des graines de capucine (co_gr_capucine).
  5 « Avec Rouxy » (BOURG-13)  : Rouxy au parc, le banc (la balle), Rouxy ; l'autocollant « Le parc » (co_parc).
Aucun objet cree, aucune tuile neuve, aucun personnage dessine : Pierre et Jacques etaient deja sur leur ecran, Rouxy est le dessin `croise_rouxy`.
Chaque test de parcours MARCHE depuis le parvis (MOU-05) : la station du T10, la Grande Rue, la Grand'Place, puis le parc, l'etang ou le bois
(pas de teleportation entre ecrans ; seule la case de depart sur le parvis est posee, comme test_acces_bourg). Les tests « Plus tard » et
« une seule mission a la fois » se posent dans l'ecran voulu (aller_dans) : ce ne sont pas des parcours.
On attend des ETATS du jeu, jamais un nombre d'images au juge. Les numeros d'ecran, de mission, de drapeau, d'objet sont LUS dans les sources.
Controle « on retire le changement, le test echoue » : voir tools/orchestration/pr/PARC.md. Captures : docs/archive/captures-missions-parc/.
"""
import os
import shutil

from outils import RACINE
import test_acces_bourg as ab
import test_barre as tb
import test_college as tc
import test_donner_objet as tdo
import test_paquet_a as pa
import test_visite as tv

BAS, HAUT, GAUCHE, DROITE = ab.BAS, ab.HAUT, ab.GAUCHE, ab.DROITE
FINIE = pa.FINIE
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-missions-parc")
OBJETS = tdo.OBJETS
CANARD, CAPUCINE, PARC = OBJETS["OBJET_CO_CARTE_CANARD"], OBJETS["OBJET_CO_GR_CAPUCINE"], OBJETS["OBJET_CO_PARC"]
FLAGS_ETANG = ("etang_pris", "etang_plus_tard", "etang_canards", "etang_fini")
FLAGS_JARDINS = ("jardins_pris", "jardins_plus_tard", "jardins_pousses", "jardins_fini")
FLAGS_PARC = ("parc_pris", "parc_plus_tard", "parc_balle", "parc_fini")
PIERRE, JACQUES, ROUXY = (9, 3), (2, 10), (7, 9)          # le coin haut gauche de chacun (lu dans donnees/ecrans/bourg-14, -16, -13)
CANARDS = tc.pos(10, 6)                                    # sur le ponton, face a l'eau a droite (declencheur 11 5 1 4)
POUSSES = tc.pos(4, 10)                                    # dans le labour, sous la rangee du haut (declencheur 4 9 3 1)
BANC = tc.pos(6, 7)                                        # sous le banc en haut a gauche du parc (declencheur 6 6 2 1)
AUTRES_BANCS = ((tc.pos(12, 7), HAUT), (tc.pos(6, 12), BAS))   # sous le banc de droite ; au-dessus du banc du bas
PRIS_ET_FINI = (("lea_pris", "lea_fini"), ("oser_pris", "oser_fini"), ("cahier_pris", "cahier_fini"), ("portes_pris", "portes_fini"),
                ("coin_pris", "coin_fini"), ("recre_pris", "recre_fini"), ("karate_pris", "karate_fini"),
                ("sac_pris", "sac_fini"), ("aider_pris", "aider_fini"), ("livre_pris", "livre_fini"), ("foot_pris", "foot_fini"))
# une mission du parc en cours en bloque une autre : on pose « pris » de chacune des deux autres
AUTRES = {"etang": ("jardins_pris", "parc_pris"), "jardins": ("etang_pris", "parc_pris"), "parc": ("etang_pris", "jardins_pris")}


def photo(jeu, nom):
    jeu.attendre(3)
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


def ecran(jeu):
    return jeu.lire("wEcranNum")


def au_bourg_a_pied(jeu):
    """Du parvis (MOU-05) a la Grand'Place (BOURG-10), a pied : le banc de l'arret, la station, la Grande Rue, la Grand'Place."""
    ab.du_parvis_a_la_station(jeu)
    tc.par_le_bord(jeu, DROITE, ab.RUE, "BOURG_09")
    tc.par_le_bord(jeu, DROITE, ab.RUE, "BOURG_10")
    assert ecran(jeu) == tc.E["BOURG_10"]


def au_parc_a_pied(jeu):
    au_bourg_a_pied(jeu)
    assert ab.franchir(jeu, BAS, "BOURG_13"), "pas de chemin de la Grand'Place au parc"
    assert ecran(jeu) == tc.E["BOURG_13"]


def a_l_etang_a_pied(jeu):
    au_parc_a_pied(jeu)
    assert ab.franchir(jeu, DROITE, "BOURG_14"), "pas de chemin du parc a l'etang"
    assert ecran(jeu) == tc.E["BOURG_14"]


def aux_jardins_a_pied(jeu):
    au_parc_a_pied(jeu)
    assert ab.franchir(jeu, BAS, "BOURG_16"), "pas de chemin du parc au bois"
    assert ecran(jeu) == tc.E["BOURG_16"]


def depart(ident, col, ligne):
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, ident, col, ligne)
    return jeu


def compteur(jeu):
    tb.ouvrir_page_2(jeu)
    faites, total, _ = tb.lire_compte(jeu)
    jeu.tenir("b", 2)
    for _ in range(60):
        if jeu.lire("hEtat") == tv.ETAT_EXPLORATION:
            break
        jeu.attendre(2)
    return faites, total


# =====================================================================================================================
#  3 « A l'etang »
# =====================================================================================================================
def test_a_l_etang_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("a_l_etang")
    jeu = ab.au_parvis()
    a_l_etang_a_pied(jeu)
    photo(jeu, "parc-etang-entree")
    v.verifier("avant : rien dans la collection, aucun drapeau", (tdo.a_l_objet(jeu, CANARD), pa.flags(jeu, FLAGS_ETANG)), (False, (False,) * 4))
    j = tv.lire_a(jeu, CANARDS, DROITE)
    v.verifier("l'eau avant la mission : seulement de l'eau calme", (tv.commence_par(j, "etang_simple"), pa.etat(jeu, M)), ([], 0))
    j = tv.parler_a(jeu, PIERRE, reponses=[0], photos={"boite": 1, "nom_boite": "parc-etang-pierre"})
    v.verifier("papy Pierre : l'offre, la consigne", tv.commence_par(j, "etang_offre", "etang_debut"), [])
    v.verifier("mission commencee, etape 2 (les canards), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    v.verifier("drapeaux : pris", pa.flags(jeu, FLAGS_ETANG), (True, False, False, False))
    pa.agenda(jeu, "parc-etang-agenda")
    j = tv.parler_a(jeu, PIERRE)
    v.verifier("papy Pierre, en cours : le rappel, sans point de plus", (tv.commence_par(j, "etang_rappel"), jeu.lire("wPointsMission")), ([], 1))
    j = tv.lire_a(jeu, CANARDS, DROITE, reponses=[1], photos={"boite": 1, "nom_boite": "parc-etang-canards"})
    v.verifier("les canards : le choix, la reponse, « va voir papy Pierre »", tv.commence_par(j, "etang_canards", "etang_canards_b", "etang_canards_fin"), [])
    v.verifier("deux points, etape 3 (papy Pierre)", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_ETANG)), (2, 3, (True, False, True, False)))
    j = tv.lire_a(jeu, CANARDS, DROITE)
    v.verifier("les canards, une 2e fois : « retourne voir papy Pierre », aucun point de plus", (tv.commence_par(j, "etang_deja"), jeu.lire("wPointsMission")), ([], 2))
    j = tv.parler_a(jeu, PIERRE, photos={"boite": 1, "nom_boite": "parc-etang-fin", "fin_mission": "parc-etang-ecran-fin"})
    v.verifier("papy Pierre : la carte, puis « Tu as recu un objet »", tv.commence_par(j, "etang_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_ETANG)), (FINIE, 3, (True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("la carte du canard (objet deja dans le jeu) est dans la collection", tdo.a_l_objet(jeu, CANARD), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, len(tb.MISSIONS_ELEVE)))
    j = tv.parler_a(jeu, PIERRE)
    v.verifier("apres : papy Pierre ne propose plus rien", tv.commence_par(j, "etang_ordinaire"), [])
    jeu.fin()


def test_a_l_etang_plus_tard_puis_oui_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("a_l_etang")
    jeu = depart("BOURG_14", 9, 8)
    j = tv.parler_a(jeu, PIERRE, reponses=[1])
    v.verifier("« Plus tard » : l'offre, la reponse, rien n'est commence", (tv.commence_par(j, "etang_offre", "etang_offre_non"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_ETANG)),
               ([], 0, (False, True, False, False)))
    j = tv.parler_a(jeu, PIERRE, reponses=[0])
    v.verifier("la conversation d'apres : il redemande, on accepte, la mission est commencee", (tv.commence_par(j, "etang_offre", "etang_debut"), pa.etat(jeu, M)), ([], 2))
    jeu.fin()
    for pris in [p for p, _ in PRIS_ET_FINI] + list(AUTRES["etang"]):
        jeu = depart("BOURG_14", 9, 8)
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, PIERRE)
        v.verifier(f"{pris} en cours : papy Pierre redit son texte ordinaire", (tv.commence_par(j, "etang_ordinaire"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_ETANG)), ([], 0, (False,) * 4))
        jeu.fin()


def test_a_l_etang_les_trois_reponses_conviennent(v):
    M = pa.mission("a_l_etang")
    for k, suite in enumerate(("etang_canards_a", "etang_canards_b", "etang_canards_c")):
        jeu = depart("BOURG_14", 9, 8)
        tv.parler_a(jeu, PIERRE, reponses=[0])
        j = tv.lire_a(jeu, CANARDS, DROITE, reponses=[k])
        v.verifier(f"reponse {k} : sa suite, deux points, etape 3", (tv.commence_par(j, "etang_canards", suite, "etang_canards_fin"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 2, 3))
        jeu.fin()


def test_a_l_etang_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "etang_", 13)
    with open(os.path.join(RACINE, "donnees", "missions", "a_l_etang.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de etang_pris a etang_fini", ligne[1:], ["etang_pris", "etang_fini"])


# =====================================================================================================================
#  4 « Aux jardins »
# =====================================================================================================================
def test_aux_jardins_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("aux_jardins")
    jeu = ab.au_parvis()
    aux_jardins_a_pied(jeu)
    photo(jeu, "parc-jardins-entree")
    v.verifier("avant : rien dans la collection, aucun drapeau", (tdo.a_l_objet(jeu, CAPUCINE), pa.flags(jeu, FLAGS_JARDINS)), (False, (False,) * 4))
    j = tv.lire_a(jeu, POUSSES, HAUT)
    v.verifier("les pousses avant la mission : de la terre et des pousses", (tv.commence_par(j, "jardins_simple"), pa.etat(jeu, M)), ([], 0))
    j = tv.parler_a(jeu, JACQUES, reponses=[0], photos={"boite": 1, "nom_boite": "parc-jardins-jacques"})
    v.verifier("papi Jacques : l'offre, la consigne", tv.commence_par(j, "jardins_offre", "jardins_debut"), [])
    v.verifier("mission commencee, etape 2 (les pousses), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    pa.agenda(jeu, "parc-jardins-agenda")
    j = tv.parler_a(jeu, JACQUES)
    v.verifier("papi Jacques, en cours : le rappel, sans point de plus", (tv.commence_par(j, "jardins_rappel"), jeu.lire("wPointsMission")), ([], 1))
    j = tv.lire_a(jeu, POUSSES, HAUT, reponses=[0], photos={"boite": 1, "nom_boite": "parc-jardins-pousses"})
    v.verifier("les pousses : le choix, la reponse, « va voir papi Jacques »", tv.commence_par(j, "jardins_pousses", "jardins_pousses_a", "jardins_pousses_fin"), [])
    v.verifier("deux points, etape 3 (papi Jacques)", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_JARDINS)), (2, 3, (True, False, True, False)))
    j = tv.lire_a(jeu, POUSSES, HAUT)
    v.verifier("les pousses, une 2e fois : aucun point de plus", (tv.commence_par(j, "jardins_deja"), jeu.lire("wPointsMission")), ([], 2))
    j = tv.parler_a(jeu, JACQUES, photos={"boite": 1, "nom_boite": "parc-jardins-fin", "fin_mission": "parc-jardins-ecran-fin"})
    v.verifier("papi Jacques : merci, les graines, puis « Tu as recu un objet »", tv.commence_par(j, "jardins_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_JARDINS)), (FINIE, 3, (True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("les graines de capucine (objet deja dans le jeu) sont dans la collection", tdo.a_l_objet(jeu, CAPUCINE), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, len(tb.MISSIONS_ELEVE)))
    j = tv.parler_a(jeu, JACQUES)
    v.verifier("apres : papi Jacques ne propose plus rien", tv.commence_par(j, "jardins_ordinaire"), [])
    jeu.fin()


def test_aux_jardins_plus_tard_puis_oui_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("aux_jardins")
    jeu = depart("BOURG_16", 5, 10)
    j = tv.parler_a(jeu, JACQUES, reponses=[1])
    v.verifier("« Plus tard » : rien n'est commence", (tv.commence_par(j, "jardins_offre", "jardins_offre_non"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_JARDINS)),
               ([], 0, (False, True, False, False)))
    j = tv.parler_a(jeu, JACQUES, reponses=[0])
    v.verifier("la conversation d'apres : il redemande, on accepte", (tv.commence_par(j, "jardins_offre", "jardins_debut"), pa.etat(jeu, M)), ([], 2))
    jeu.fin()
    for pris in [p for p, _ in PRIS_ET_FINI] + list(AUTRES["jardins"]):
        jeu = depart("BOURG_16", 5, 10)
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, JACQUES)
        v.verifier(f"{pris} en cours : papi Jacques redit son texte ordinaire", (tv.commence_par(j, "jardins_ordinaire"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_JARDINS)), ([], 0, (False,) * 4))
        jeu.fin()


def test_aux_jardins_les_trois_reponses_et_la_rangee_du_bas(v):
    M = pa.mission("aux_jardins")
    for k, suite in enumerate(("jardins_pousses_a", "jardins_pousses_b", "jardins_pousses_c")):
        jeu = depart("BOURG_16", 5, 10)
        tv.parler_a(jeu, JACQUES, reponses=[0])
        if k == 1:      # la rangee du bas (ligne 12) vaut celle du haut
            j = tv.lire_a(jeu, tc.pos(4, 11), BAS, reponses=[k])
        else:
            j = tv.lire_a(jeu, POUSSES, HAUT, reponses=[k])
        v.verifier(f"reponse {k} : sa suite, deux points, etape 3", (tv.commence_par(j, "jardins_pousses", suite, "jardins_pousses_fin"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 2, 3))
        jeu.fin()


def test_aux_jardins_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "jardins_", 13)
    with open(os.path.join(RACINE, "donnees", "missions", "aux_jardins.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de jardins_pris a jardins_fini", ligne[1:], ["jardins_pris", "jardins_fini"])


# =====================================================================================================================
#  5 « Avec Rouxy »
# =====================================================================================================================
def test_avec_rouxy_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("avec_rouxy")
    jeu = ab.au_parvis()
    au_parc_a_pied(jeu)
    photo(jeu, "parc-rouxy-entree")
    v.verifier("avant : rien dans la collection, aucun drapeau", (tdo.a_l_objet(jeu, PARC), pa.flags(jeu, FLAGS_PARC)), (False, (False,) * 4))
    j = tv.lire_a(jeu, BANC, HAUT)
    v.verifier("le banc avant la mission : seulement un banc", (tv.commence_par(j, "parc_banc_simple"), pa.etat(jeu, M)), ([], 0))
    j = tv.parler_a(jeu, ROUXY, reponses=[0], photos={"boite": 1, "nom_boite": "parc-rouxy-rouxy"})
    v.verifier("Rouxy : l'offre, la balle perdue, le banc", tv.commence_par(j, "parc_offre", "parc_debut"), [])
    v.verifier("mission commencee, etape 2 (le banc), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    pa.agenda(jeu, "parc-rouxy-agenda")
    j = tv.parler_a(jeu, ROUXY)
    v.verifier("Rouxy, en cours : le rappel, sans point de plus", (tv.commence_par(j, "parc_rappel"), jeu.lire("wPointsMission")), ([], 1))
    for autre, regard in AUTRES_BANCS:
        j = tv.lire_a(jeu, autre, regard)
        v.verifier("un autre banc : seulement un banc, rien ne change", (tv.commence_par(j, "parc_banc_simple"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 1, 2))
    j = tv.lire_a(jeu, BANC, HAUT, photos={"boite": 1, "nom_boite": "parc-rouxy-banc"})
    v.verifier("le banc : la balle de Rouxy", tv.commence_par(j, "parc_banc"), [])
    v.verifier("deux points, etape 3 (Rouxy), balle trouvee", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_PARC)), (2, 3, (True, False, True, False)))
    j = tv.lire_a(jeu, BANC, HAUT)
    v.verifier("le banc, une 2e fois : « tu as la balle », aucun point de plus", (tv.commence_par(j, "parc_banc_deja"), jeu.lire("wPointsMission")), ([], 2))
    j = tv.parler_a(jeu, ROUXY, reponses=[1], photos={"boite": 1, "nom_boite": "parc-rouxy-fin", "fin_mission": "parc-rouxy-ecran-fin"})
    v.verifier("Rouxy : la balle rendue, le choix, la reponse, le mot de la fin, l'objet", tv.commence_par(j, "parc_retour", "parc_retour_b", "parc_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_PARC)), (FINIE, 3, (True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("l'autocollant « Le parc » (objet deja dans le jeu) est dans la collection", tdo.a_l_objet(jeu, PARC), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, len(tb.MISSIONS_ELEVE)))
    j = tv.parler_a(jeu, ROUXY)
    v.verifier("apres : Rouxy ne propose plus rien", tv.commence_par(j, "parc_ordinaire"), [])
    jeu.fin()


def test_avec_rouxy_plus_tard_puis_oui_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("avec_rouxy")
    jeu = depart("BOURG_13", 9, 12)
    j = tv.parler_a(jeu, ROUXY, reponses=[1])
    v.verifier("« Plus tard » : rien n'est commence", (tv.commence_par(j, "parc_offre", "parc_offre_non"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_PARC)),
               ([], 0, (False, True, False, False)))
    j = tv.parler_a(jeu, ROUXY, reponses=[0])
    v.verifier("la conversation d'apres : il redemande, on accepte", (tv.commence_par(j, "parc_offre", "parc_debut"), pa.etat(jeu, M)), ([], 2))
    jeu.fin()
    for pris in [p for p, _ in PRIS_ET_FINI] + list(AUTRES["parc"]):
        jeu = depart("BOURG_13", 9, 12)
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, ROUXY)
        v.verifier(f"{pris} en cours : Rouxy redit son texte ordinaire", (tv.commence_par(j, "parc_ordinaire"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_PARC)), ([], 0, (False,) * 4))
        jeu.fin()


def test_avec_rouxy_les_trois_reponses_conviennent(v):
    M = pa.mission("avec_rouxy")
    for k, suite in enumerate(("parc_retour_a", "parc_retour_b", "parc_retour_c")):
        jeu = depart("BOURG_13", 9, 12)
        tv.parler_a(jeu, ROUXY, reponses=[0])
        tv.lire_a(jeu, BANC, HAUT)
        j = tv.parler_a(jeu, ROUXY, reponses=[k])
        v.verifier(f"reponse {k} : sa suite, le mot de la fin", (tv.commence_par(j, "parc_retour", suite, "parc_fin", "objet_recu"), pa.etat(jeu, M)), ([], FINIE))
        jeu.fin()


def test_avec_rouxy_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "parc_", 13)
    with open(os.path.join(RACINE, "donnees", "missions", "avec_rouxy.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de parc_pris a parc_fini", ligne[1:], ["parc_pris", "parc_fini"])


# =====================================================================================================================
#  Les trois ensemble
# =====================================================================================================================
def test_l_episode_8_range_les_trois_missions_et_aucun_objet_n_est_cree(v):
    noms = [n for e in tb.te.TOUS if e.heros == "eleve" and e.rang == 8 for _, n in e.missions]
    v.verifier("l'episode 8 de l'eleve range les trois missions du parc (3, 4, 5, les numeros reserves) puis le doudou de Lea (2)", noms, [3, 4, 5, 2])
    v.verifier("... dans l'ordre : etang, jardins, parc, doudou", noms, [pa.mission(n) for n in ("a_l_etang", "aux_jardins", "avec_rouxy", "doudou_perdu")])
    v.verifier("les trois objets existent deja dans le jeu (aucun objet cree)", all(isinstance(o, int) for o in (CANARD, CAPUCINE, PARC)), True)
