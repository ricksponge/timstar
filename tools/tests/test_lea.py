"""« Le doudou perdu » (mission 2), version de TIMOTHEE (25 nov. 2026), JOUEE aux vraies touches, A PIED depuis le parvis du college.
SIMPL-D : TROIS etapes : Lea (BOURG-04) lance sans question, Pompon dans l'herbe (BOURG-01), Lea : la grosse bille (co_bille, objet existant).
Sophie (BOURG-04) et Rene Girard (BOURG-02) bavardent librement ; un indice a la 3e relance de Lea.
Aucune tuile neuve, aucun objet cree. Remplace test_doudou.py (la mission du gendarme, T22) : les fonctions de marche y sont restees.
Le parcours MARCHE depuis le parvis (MOU-05) : la station, la Grande Rue, la liaison BOURG-16 -> BOURG-02, puis la place (pas de
teleportation entre ecrans ; seule la case de depart sur le parvis est posee). Les tests « Plus tard », « une seule mission a la fois »
et les cas limites se posent dans l'ecran voulu (aller_dans). Les numeros (ecran, mission, drapeau, objet) sont LUS dans les sources.
Controle « on retire le changement, le test echoue » : voir tools/orchestration/pr/LEA.md. Captures : docs/archive/captures-lea/.
"""
import os
import shutil

from outils import RACINE
import test_acces_bourg as ab
import test_barre as tb
import test_college as tc
import test_donner_objet as tdo
import test_doudou as dd
import test_paquet_a as pa
import test_visite as tv

BAS, HAUT, GAUCHE, DROITE = ab.BAS, ab.HAUT, ab.GAUCHE, ab.DROITE
FINIE = pa.FINIE
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-lea")
BILLE = tdo.OBJETS["OBJET_CO_BILLE"]
FLAGS = ("lea_pris", "lea_plus_tard", "lea_sophie", "lea_girard", "lea_au_sol", "lea_trouve", "lea_fini")
LEA, SOPHIE, GIRARD, DOUDOU = dd.LEA, dd.SOPHIE, dd.GIRARD, dd.DOUDOU      # lus dans les fichiers d'ecran (voir test_les_donnees)
PRIS_ET_FINI = (("oser_pris", "oser_fini"), ("cahier_pris", "cahier_fini"), ("portes_pris", "portes_fini"),
                ("coin_pris", "coin_fini"), ("recre_pris", "recre_fini"), ("karate_pris", "karate_fini"),
                ("sac_pris", "sac_fini"), ("aider_pris", "aider_fini"), ("livre_pris", "livre_fini"), ("foot_pris", "foot_fini"),
                ("etang_pris", "etang_fini"), ("jardins_pris", "jardins_fini"), ("parc_pris", "parc_fini"),
                ("plan_pris", "plan_fini"), ("rythme_pris", "rythme_fini"), ("roles_pris", "roles_fini"), ("pain_pris", "pain_fini"))   # + l'episode 9 (25 nov. 2026)
M = pa.mission("doudou_perdu")


def photo(jeu, nom):
    jeu.attendre(3)
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


def depart(ident, col, ligne):
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, ident, col, ligne)
    return jeu


def a_pied_sur_la_place(jeu):
    """Du parvis (MOU-05) a la place de la Mairie (BOURG-04), uniquement par les bords et la rame (aucune teleportation)."""
    ab.du_parvis_a_la_station(jeu)
    vus = ab.suivre(jeu, ab.route(ab.tous_les_voisins(), "BOURG_12", "BOURG_04"))
    assert vus[-1] == "BOURG_04" and "BOURG_16" in vus and "BOURG_02" in vus, vus


def parler_au_doudou(jeu, reponses=(), photos=None):
    dd.parler(jeu, *DOUDOU, taille=1)
    return tv.jouer(jeu, reponses, photos)


def compteur(jeu):
    tb.ouvrir_page_2(jeu)
    faites, total, _ = tb.lire_compte(jeu)
    jeu.tenir("b", 2)
    for _ in range(60):
        if jeu.lire("hEtat") == tv.ETAT_EXPLORATION:
            break
        jeu.attendre(2)
    return faites, total


def test_les_donnees(v):
    dd.verifier_les_donnees_de_position(v)
    m = dd.donnees_de_la_mission()
    v.verifier("numero 2 (le numero deja a Lea et au doudou)", m.numero, 2)
    v.verifier("SIMPL-D : 4 points, TROIS etapes, 4 notes", (m.points, sorted(m.etapes), sorted(m.notes)), (4, [1, 2, 3], [1, 2, 3, 4]))
    with open(os.path.join(RACINE, "donnees", "missions", "doudou.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de lea_pris a lea_fini", ligne[1:], ["lea_pris", "lea_fini"])
    noms = [n for e in tb.te.TOUS if e.heros == "eleve" and e.rang == 8 for _, n in e.missions]
    v.verifier("l'episode 8 de l'eleve range le doudou en plus des 3 du parc", noms, [3, 4, 5, M])
    essai = [n for e in tb.te.TOUS if e.heros == "gendarme" and e.rang == 32 for _, n in e.missions]
    v.verifier("l'episode d'essai du gendarme n'a plus le doudou", M in essai, False)
    pa.verifier_textes(v, "lea_", 11)
    v.verifier("la grosse bille existe deja dans le jeu (aucun objet cree)", isinstance(BILLE, int), True)


def test_parcours_en_trois_etapes_a_pied_depuis_le_parvis(v):
    """SIMPL-D : trois etapes, vues du joueur : Lea (elle lance, sans question), Pompon, Lea. Sophie et Rene ne sont pas necessaires."""
    jeu = ab.au_parvis()
    a_pied_sur_la_place(jeu)
    photo(jeu, "lea-place")
    tc.fixer(jeu, "pain_fini")          # 25 nov. 2026 (episode 9) : Sophie lancerait « Un pain merci » avant son texte d'avant ; elle se joue dans test_episode9.py
    v.verifier("avant : rien dans la collection, aucun drapeau", (tdo.a_l_objet(jeu, BILLE), pa.flags(jeu, FLAGS)), (False, (False,) * 7))
    j = tv.parler_a(jeu, LEA, photos={"boite": 1, "nom_boite": "lea-debut"})
    v.verifier("ETAPE 1 : Lea lance la mission toute seule, SANS question (aucune offre)", (tv.commence_par(j, "lea_debut"), j.offres, j.choix), ([], 0, 0))
    v.verifier("mission commencee, etape 2, un point, Pompon est dans l'herbe", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission"),
               pa.flags(jeu, FLAGS)), (2, M, 1, (True, False, False, False, True, False, False)))
    pa.agenda(jeu, "lea-agenda")
    ab.suivre(jeu, [(BAS, "BOURG_02"), (GAUCHE, "BOURG_01")])
    photo(jeu, "lea-herbe")
    j = parler_au_doudou(jeu, reponses=[0], photos={"boite": 1, "nom_boite": "lea-pompon"})
    v.verifier("ETAPE 2 : Pompon : trouve, le choix, la reponse", tv.commence_par(j, "lea_trouve", "lea_trouve_a"), [])
    v.verifier("deux points, etape 3, Pompon n'est plus au sol", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS)),
               (2, 3, (True, False, False, False, False, True, False)))
    ab.suivre(jeu, [(DROITE, "BOURG_02"), (HAUT, "BOURG_04")])
    v.verifier("retour a pied sur la place", jeu.lire("wEcranNum"), tc.E["BOURG_04"])
    j = tv.parler_a(jeu, LEA, photos={"boite": 1, "nom_boite": "lea-retrouve", "fin_mission": "lea-ecran-fin"})
    v.verifier("ETAPE 3 : Lea : Pompon, la bille, puis « Tu as recu un objet »", tv.commence_par(j, "lea_retrouve", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS)),
               (FINIE, 3, (True, False, False, False, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("la grosse bille (objet deja dans le jeu) est dans la collection", tdo.a_l_objet(jeu, BILLE), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, len(tb.MISSIONS_ELEVE)))
    j = tv.parler_a(jeu, LEA)
    v.verifier("apres : Lea dit son dernier mot", tv.commence_par(j, "lea_fini"), [])
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("apres : Sophie reprend son texte d'avant", tv.commence_par(j, "bourg04_sophie"), [])
    jeu.fin()


def test_sophie_et_rene_bavardent_sans_condition(v):
    """Sophie et Rene Girard ne sont plus des etapes : pendant la mission ils donnent un indice, sans point, sans drapeau, autant de fois qu'on veut."""
    jeu = depart("BOURG_04", 5, 11)
    tc.fixer(jeu, "pain_fini")
    tv.parler_a(jeu, LEA)
    avant = (pa.etat(jeu, M), jeu.lire("wPointsMission"), pa.flags(jeu, FLAGS))
    for _ in range(2):
        j = tv.parler_a(jeu, SOPHIE, photos={"boite": 1, "nom_boite": "lea-sophie"})
        v.verifier("Sophie : elle a vu Lea, rien ne bouge (ni etape, ni point, ni drapeau)", (tv.commence_par(j, "lea_sophie"), pa.etat(jeu, M),
                   jeu.lire("wPointsMission"), pa.flags(jeu, FLAGS)), ([], avant[0], avant[1], avant[2]))
    ab.suivre(jeu, [(BAS, "BOURG_02")])
    for _ in range(2):
        j = tv.parler_a(jeu, GIRARD, photos={"boite": 1, "nom_boite": "lea-girard"})
        v.verifier("Rene : il dit ou chercher, rien ne bouge", (tv.commence_par(j, "lea_girard"), pa.etat(jeu, M), jeu.lire("wPointsMission"),
                   pa.flags(jeu, FLAGS)), ([], avant[0], avant[1], avant[2]))
    jeu.fin()


def test_la_2e_reponse_et_on_ne_peut_pas_se_bloquer(v):
    """La 2e reponse (« Je file chez Lea ») convient aussi ; et une partie ou Lea a parle mais ou Pompon n'est pas au sol : Lea le remet."""
    jeu = depart("BOURG_04", 5, 11)
    tc.fixer(jeu, "pain_fini")
    tv.parler_a(jeu, LEA)                  # la vraie mission commence ; puis on marche jusqu'a l'herbe
    ab.suivre(jeu, [(BAS, "BOURG_02"), (GAUCHE, "BOURG_01")])
    j = parler_au_doudou(jeu, reponses=[1])
    v.verifier("la 2e reponse : sa suite, les points, l'etape", (tv.commence_par(j, "lea_trouve", "lea_trouve_b"), pa.flags(jeu, FLAGS)[4:6],
               pa.etat(jeu, M)), ([], (False, True), 3))
    jeu.fin()
    jeu = depart("BOURG_04", 5, 11)
    tc.fixer(jeu, "lea_pris")              # mission commencee, mais Pompon pas pose au sol (vieille partie) : Lea le remet
    tc.fixer(jeu, "pain_fini")
    tv.parler_a(jeu, LEA)
    v.verifier("Lea remet Pompon dans l'herbe", pa.flags(jeu, FLAGS)[4], True)
    jeu.fin()


def test_lea_rappelle_le_but_puis_donne_un_indice_a_la_3e_relance(v):
    """RELANCE : on parle a Lea sans avancer. 1re et 2e fois : le rappel. 3e fois : l'indice (OU aller), PUIS le rappel. Et ainsi de suite."""
    jeu = depart("BOURG_04", 5, 11)
    tc.fixer(jeu, "pain_fini")
    tv.parler_a(jeu, LEA)                  # le debut : ne compte pas
    for n in (1, 2):
        j = tv.parler_a(jeu, LEA)
        v.verifier(f"relance {n} : le rappel, pas d'indice", tv.commence_par(j, "lea_rappel"), [])
    for n in (3, 4):
        j = tv.parler_a(jeu, LEA)
        v.verifier(f"relance {n} : l'indice qui dit ou aller, puis le rappel", tv.commence_par(j, "lea_indice", "lea_rappel"), [])
    v.verifier("l'indice ne change rien a la mission", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
    jeu.fin()


def test_lea_avec_pompon_en_main_finit_toujours(v):
    jeu = depart("BOURG_04", 5, 11)
    tc.fixer(jeu, "pain_fini")
    tv.parler_a(jeu, LEA)                  # la vraie mission commence
    tc.fixer(jeu, "lea_trouve")            # Pompon est en main
    j = tv.parler_a(jeu, LEA)
    v.verifier("Lea finit la mission (la bille)", (tv.commence_par(j, "lea_retrouve", "objet_recu"), pa.etat(jeu, M), tdo.a_l_objet(jeu, BILLE)), ([], FINIE, True))
    jeu.fin()


def test_une_seule_mission_a_la_fois_lea_ne_demande_plus_oui_plus_tard(v):
    """Lea ne pose plus « Oui / Plus tard ». Si une autre mission est en cours, elle garde « On change de mission ? » (Non : son texte ordinaire)."""
    for pris in [p for p, _ in PRIS_ET_FINI]:
        jeu = depart("BOURG_04", 5, 11)
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, LEA)
        v.verifier(f"{pris} en cours : « On change de mission ? » Non : Lea redit son texte ordinaire, rien ne commence",
                   (j.changements, tv.commence_par(j, "lea_ordinaire"), pa.etat(jeu, M)), (1, [], 0))
        jeu.fin()


def test_les_autres_missions_ne_commencent_pas_pendant_le_doudou(v):
    """Le doudou en cours bloque les autres (la ligne de `autres_missions`) : papy Pierre ne propose plus rien."""
    jeu = depart("BOURG_14", 9, 8)
    tc.fixer(jeu, "lea_pris")
    j = tv.parler_a(jeu, (9, 3))
    v.verifier("papy Pierre redit son texte ordinaire", tv.commence_par(j, "etang_ordinaire"), [])
    jeu.fin()
