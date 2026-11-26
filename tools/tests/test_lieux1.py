"""Lieux 1 (jalon 6) : trois missions de l'eleve, chacune dans un LIEU NOUVEAU (un ecran), JOUEES aux vraies touches.
  B1 « Le CDI » (35)         : MOU-13, a l'etage, par la porte A11 de MOU-09 ; Lise, une etagere, Lise ; objet « le CDI ».
  B5 « Ma permanence » (36)  : MOU-14, a l'etage, par la porte « PERM » du CDI ; Karim, une table, Karim ; objet « etiquette prenom ».
  B6 « Un livre court » (37) : INT-14, la mediatheque, par la porte de BOURG-10 ; mamie Myriam, un rayon, mamie Myriam ; la carte de la mediatheque.
Meme pilote que test_quatre_coin_recre.py : le heros est Timothee, il MARCHE jusqu'a la porte et la pousse, parle avec A, lit une zone
avec A, repond aux choix avec bas / A. On attend des ETATS du jeu, jamais un nombre d'images au juge. Les numeros d'ecran, de mission, de
drapeau, d'objet sont LUS dans les sources et dans build/donnees.
Controle « on retire la ligne cle, le test echoue » : voir tools/orchestration/pr/LIEUX1.md.
Captures : docs/archive/captures-lieux1/ (a regarder).
"""
import os
import re
import shutil

from outils import RACINE
import test_barre as tb
import test_college as tc
import test_donner_objet as tdo
import test_missions as tm
import test_paquet_a as pa
import test_visite as tv

tc.E.update({n: tm.numero_ecran(n) for n in ("MOU_13", "MOU_14", "INT_14", "BOURG_10")})
FINIE = pa.FINIE
BAS, HAUT = pa.BAS, pa.HAUT
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-lieux1")
OBJETS = tdo.OBJETS
CDI_OBJET, ETIQUETTE, CARTE = OBJETS["OBJET_EL_CDI"], OBJETS["OBJET_EL_ACC_ETIQUETTE"], OBJETS["OBJET_CO_CARTE_MEDIATHEQUE"]
FLAGS_CDI = ("cdi_pris", "cdi_plus_tard", "cdi_livre", "cdi_fini")
FLAGS_PERM = ("perm_pris", "perm_plus_tard", "perm_place", "perm_fini")
FLAGS_LIVRE = ("livre_pris", "livre_plus_tard", "livre_choisi", "livre_fini")
LISE_CDI, KARIM_PERM, MYRIAM = (12, 6), (12, 4), (12, 6)
ETAGERE_CDI = tc.pos(5, 6)             # sous l'etagere (4..5, 4..5), face au haut
TABLE_PERM = tc.pos(5, 5)              # au-dessus de la double table (4..5, 6), face au bas
RAYON = tc.pos(4, 6)                   # sous les etageres du fond (2..5, 4..5), face au haut
PRIS_ET_FINI = (("oser_pris", "oser_fini"), ("cahier_pris", "cahier_fini"), ("portes_pris", "portes_fini"),
                       ("coin_pris", "coin_fini"), ("recre_pris", "recre_fini"), ("karate_pris", "karate_fini"),
                       ("sac_pris", "sac_fini"), ("aider_pris", "aider_fini"))


def photo(jeu, nom):
    jeu.attendre(3)
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


def au_cdi(jeu):
    """Du couloir de l'etage (MOU-09) a la salle du CDI : on marche jusqu'a la case devant la porte A11 et on la pousse."""
    tc.aller_dans(jeu, "MOU_09", 3, 6)
    tc.par_la_porte(jeu, tc.pos(3, 4), HAUT, "MOU_13")
    assert jeu.lire("wEcranNum") == tc.E["MOU_13"]


def a_la_permanence(jeu):
    """Du CDI a la permanence : la porte du fond, sous la plaque « PERM »."""
    tc.par_la_porte(jeu, tc.pos(9, 4), HAUT, "MOU_14")
    assert jeu.lire("wEcranNum") == tc.E["MOU_14"]


def a_la_mediatheque(jeu):
    """De la Grand'Place (BOURG-10) a la mediatheque : la porte, sous le livre ouvert."""
    tc.aller_dans(jeu, "BOURG_10", 12, 9)
    tc.par_la_porte(jeu, tc.pos(12, 7), HAUT, "INT_14")
    assert jeu.lire("wEcranNum") == tc.E["INT_14"]


def compteur(jeu):
    """(missions finies, total) comme la barre du carnet les compte."""
    tb.ouvrir_page_2(jeu)
    faites, total, _ = tb.lire_compte(jeu)
    jeu.tenir("b", 2)
    for _ in range(60):
        if jeu.lire("hEtat") == tv.ETAT_EXPLORATION:
            break
        jeu.attendre(2)
    return faites, total


def total_des_missions():
    return len(tb.MISSIONS_ELEVE)


# =====================================================================================================================
#  B1 « Le CDI » (mission 35)
# =====================================================================================================================
def test_le_cdi_parcours_exemplaire_aux_vraies_touches(v):
    M = pa.mission("le_cdi")
    jeu = tv.eleve_chez_maman()
    au_cdi(jeu)
    photo(jeu, "lieux1-cdi-entree")
    v.verifier("avant : rien dans la collection, aucun drapeau", (tdo.a_l_objet(jeu, CDI_OBJET), pa.flags(jeu, FLAGS_CDI)), (False, (False,) * 4))
    # une etagere avant la mission : seulement des livres
    j = tv.lire_a(jeu, ETAGERE_CDI, HAUT)
    v.verifier("etagere avant la mission : des livres rangés", tv.commence_par(j, "cdi_etagere_simple"), [])
    v.verifier("... rien n'a commence", pa.etat(jeu, M), 0)
    # Lise : parler lance la mission (SIMPL-C : ni offre, ni sujet)
    j = tv.parler_a(jeu, LISE_CDI, photos={"boite": 1, "nom_boite": "lieux1-cdi-lise"})
    v.verifier("Lise : bienvenue, va sur une etagere (aucune question)", (tv.commence_par(j, "cdi_debut"), j.offres), ([], 0))
    v.verifier("mission commencee, etape 2 (l'etagere), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    v.verifier("drapeaux : pris", pa.flags(jeu, FLAGS_CDI), (True, False, False, False))
    pa.agenda(jeu, "lieux1-cdi-agenda")
    j = tv.parler_a(jeu, LISE_CDI)
    v.verifier("Lise, en cours : le rappel, sans point de plus", (tv.commence_par(j, "cdi_rappel"), jeu.lire("wPointsMission")), ([], 1))
    # l'etagere : trois livres, tous conviennent
    j = tv.lire_a(jeu, ETAGERE_CDI, HAUT, reponses=[2], photos={"boite": 1, "nom_boite": "lieux1-cdi-etagere"})
    v.verifier("etagere : le choix, la reponse", tv.commence_par(j, "cdi_etagere", "cdi_etagere_c", "cdi_etagere_ok"), [])
    v.verifier("deux points, etape 3 (Lise), livre choisi", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_CDI)), (2, 3, (True, False, True, False)))
    j = tv.lire_a(jeu, ETAGERE_CDI, HAUT)
    v.verifier("etagere, une 2e fois : « j'ai mon livre », aucun point de plus", (tv.commence_par(j, "cdi_etagere_deja"), jeu.lire("wPointsMission")), ([], 2))
    # Lise tamponne : l'objet, avant l'ecran de fin
    j = tv.parler_a(jeu, LISE_CDI, photos={"boite": 1, "nom_boite": "lieux1-cdi-emprunt", "fin_mission": "lieux1-cdi-fin"})
    v.verifier("Lise : l'emprunt, puis « Tu as recu un objet »", tv.commence_par(j, "cdi_emprunt", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_CDI)), (FINIE, 3, (True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("l'autocollant « le CDI » est dans la collection (donne une seule fois)", tdo.a_l_objet(jeu, CDI_OBJET), True)
    v.verifier("le compteur : une mission finie sur le total des missions de l'eleve", compteur(jeu), (1, total_des_missions()))
    j = tv.parler_a(jeu, LISE_CDI)
    v.verifier("apres : Lise ne propose plus rien, elle redit que le CDI est ouvert", tv.commence_par(j, "cdi_ordinaire"), [])
    jeu.fin()


def test_le_cdi_parcours_en_trois_etapes_au_plus(v):
    """SIMPL-C : Lise (parler), une etagere (A), Lise (parler) : trois etapes au plus, chacune de 18 caracteres au plus dans le carnet."""
    M = pa.mission("le_cdi")
    with open(os.path.join(RACINE, "donnees", "missions", "le_cdi.txt"), encoding="utf-8") as f:
        etapes = re.findall(r"^etape (\d+) (.*)$", f.read(), re.M)
    v.verifier("le carnet : 3 etapes au plus, 18 caracteres au plus chacune", (0 < len(etapes) <= 3, all(len(t) <= 18 for _, t in etapes)), (True, True))
    jeu = tv.eleve_chez_maman()
    au_cdi(jeu)
    tv.parler_a(jeu, LISE_CDI)                                    # etape 1 : Lise
    v.verifier("apres Lise : la mission est commencee (etape 2)", pa.etat(jeu, M), 2)
    tv.lire_a(jeu, ETAGERE_CDI, HAUT, reponses=[0])               # etape 2 : une etagere
    v.verifier("apres l'etagere : etape 3 (retour a Lise)", pa.etat(jeu, M), 3)
    tv.parler_a(jeu, LISE_CDI)                                    # etape 3 : Lise
    v.verifier("apres Lise : mission finie en trois temps, rien d'autre a faire", pa.etat(jeu, M), FINIE)
    jeu.fin()


def test_le_cdi_a_la_3e_relance_un_indice_qui_dit_ou_aller(v):
    """Lise, mission commencee : on revient lui parler 3 fois sans prendre de livre. Les retours 1 et 2 : le rappel seul ; le 3e : l'indice
    (les etageres), puis le rappel ; et on peut encore prendre un livre ensuite (jamais de blocage)."""
    M = pa.mission("le_cdi")
    jeu = tv.eleve_chez_maman()
    au_cdi(jeu)
    tv.parler_a(jeu, LISE_CDI)                                    # la mission commence (le compteur est remis a zero)
    v.verifier("la mission vient de commencer : compteur a zero", jeu.lire("wRelance"), 0)
    j = tv.parler_a(jeu, LISE_CDI)
    v.verifier("1er retour : le rappel, pas d'indice", tv.commence_par(j, "cdi_rappel"), [])
    j = tv.parler_a(jeu, LISE_CDI)
    v.verifier("2e retour : le rappel, pas d'indice", tv.commence_par(j, "cdi_rappel"), [])
    j = tv.parler_a(jeu, LISE_CDI, photos={"boite": 1, "nom_boite": "simplc-cdi-indice"})
    v.verifier("3e retour : l'indice (ou aller), PUIS le rappel", tv.commence_par(j, "cdi_indice", "cdi_rappel"), [])
    j = tv.parler_a(jeu, LISE_CDI)
    v.verifier("4e retour : l'indice reste donne", tv.commence_par(j, "cdi_indice", "cdi_rappel"), [])
    v.verifier("rien n'a avance : toujours l'etape 2, un seul point", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
    tv.lire_a(jeu, ETAGERE_CDI, HAUT, reponses=[1])
    v.verifier("apres l'indice, on prend un livre : etape 3, et le compteur est remis a zero", (pa.etat(jeu, M), jeu.lire("wRelance")), (3, 0))
    jeu.fin()


    # une AUTRE mission en cours : Lise ne propose rien
    for pris, _ in PRIS_ET_FINI:
        jeu = tv.eleve_chez_maman()
        tc.fixer(jeu, pris)
        au_cdi(jeu)
        j = tv.parler_a(jeu, LISE_CDI)
        v.verifier(f"{pris} en cours : Lise redit son texte ordinaire", tv.commence_par(j, "cdi_ordinaire"), [])
        v.verifier("... « Le CDI » n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_CDI)), (0, (False,) * 4))
        jeu.fin()


def test_le_cdi_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "cdi_", 12)
    with open(os.path.join(RACINE, "donnees", "missions", "le_cdi.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de cdi_pris a cdi_fini", ligne[1:], ["cdi_pris", "cdi_fini"])


# =====================================================================================================================
#  B5 « Ma permanence » (mission 36)
# =====================================================================================================================
def test_ma_permanence_parcours_exemplaire_aux_vraies_touches(v):
    M = pa.mission("ma_permanence")
    jeu = tv.eleve_chez_maman()
    au_cdi(jeu)
    a_la_permanence(jeu)
    photo(jeu, "lieux1-perm-entree")
    v.verifier("avant : l'etiquette n'est pas la", tdo.a_l_objet(jeu, ETIQUETTE), False)
    j = tv.lire_a(jeu, TABLE_PERM, BAS)
    v.verifier("table avant la mission : une table calme", tv.commence_par(j, "perm_table_simple"), [])
    j = tv.parler_a(jeu, KARIM_PERM, reponses=[0], photos={"boite": 1, "nom_boite": "lieux1-perm-karim"})
    v.verifier("Karim : l'offre, « ce n'est pas une punition », la consigne", tv.commence_par(j, "perm_offre", "perm_debut"), [])
    v.verifier("mission commencee, etape 2 (une table), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    j = tv.parler_a(jeu, KARIM_PERM)
    v.verifier("Karim, en cours : le rappel", (tv.commence_par(j, "perm_rappel"), jeu.lire("wPointsMission")), ([], 1))
    j = tv.lire_a(jeu, TABLE_PERM, BAS, reponses=[1], photos={"boite": 1, "nom_boite": "lieux1-perm-table"})
    v.verifier("table : s'installer, lire", tv.commence_par(j, "perm_table", "perm_lis", "perm_table_fin"), [])
    v.verifier("trois points, etape 3 (Karim), place choisie", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_PERM)), (3, 3, (True, False, True, False)))
    j = tv.lire_a(jeu, TABLE_PERM, BAS)
    v.verifier("table, une 2e fois : « tu es bien installe », aucun point de plus", (tv.commence_par(j, "perm_table_deja"), jeu.lire("wPointsMission")), ([], 3))
    j = tv.parler_a(jeu, KARIM_PERM, reponses=[1], photos={"boite": 1, "nom_boite": "lieux1-perm-fin", "fin_mission": "lieux1-perm-ecran-fin"})
    v.verifier("Karim : « une question ? », sa reponse, le mot de la fin, l'objet", tv.commence_par(j, "perm_karim_fin", "perm_karim_question", "perm_fin", "perm_retenir", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_PERM)), (FINIE, 3, (True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("l'etiquette de sac est dans la collection", tdo.a_l_objet(jeu, ETIQUETTE), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, total_des_missions()))
    j = tv.parler_a(jeu, KARIM_PERM)
    v.verifier("apres : Karim redit que la permanence est calme", tv.commence_par(j, "perm_ordinaire"), [])
    jeu.fin()


def test_ma_permanence_travailler_ou_demander_conviennent_aussi_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("ma_permanence")
    for k, suite in enumerate(("perm_travaille", "perm_lis", "perm_demande")):
        jeu = tv.eleve_chez_maman()
        au_cdi(jeu)
        a_la_permanence(jeu)
        tv.parler_a(jeu, KARIM_PERM, reponses=[0])
        j = tv.lire_a(jeu, TABLE_PERM, BAS, reponses=[k])
        v.verifier(f"reponse {k} : sa suite, trois points", (tv.commence_par(j, "perm_table", suite, "perm_table_fin"), jeu.lire("wPointsMission")), ([], 3))
        j = tv.parler_a(jeu, KARIM_PERM, reponses=[0])
        v.verifier("Karim : « ca va », le mot de la fin", tv.commence_par(j, "perm_karim_fin", "perm_karim_oui", "perm_fin", "perm_retenir", "objet_recu"), [])
        v.verifier("mission finie, niveau 3", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
        jeu.fin()
    jeu = tv.eleve_chez_maman()
    au_cdi(jeu)
    a_la_permanence(jeu)
    tv.parler_a(jeu, KARIM_PERM, reponses=[1])
    j = tv.parler_a(jeu, KARIM_PERM, reponses=[0])
    v.verifier("« Plus tard », puis oui a la conversation d'apres", (pa.etat(jeu, M), tv.commence_par(j, "perm_offre", "perm_debut")), (2, []))
    jeu.fin()
    for pris, _ in PRIS_ET_FINI:
        jeu = tv.eleve_chez_maman()
        tc.fixer(jeu, pris)
        au_cdi(jeu)
        a_la_permanence(jeu)
        j = tv.parler_a(jeu, KARIM_PERM)
        v.verifier(f"{pris} en cours : Karim redit son texte ordinaire", (tv.commence_par(j, "perm_ordinaire"), pa.etat(jeu, M)), ([], 0))
        jeu.fin()


def test_ma_permanence_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "perm_", 17)
    with open(os.path.join(RACINE, "donnees", "missions", "ma_permanence.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de perm_pris a perm_fini", ligne[1:], ["perm_pris", "perm_fini"])


# =====================================================================================================================
#  B6 « Un livre court » (mission 37)
# =====================================================================================================================
def test_un_livre_court_parcours_exemplaire_aux_vraies_touches(v):
    M = pa.mission("un_livre_court")
    jeu = tv.eleve_chez_maman()
    a_la_mediatheque(jeu)
    photo(jeu, "lieux1-livre-entree")
    j = tv.lire_a(jeu, RAYON, HAUT)
    v.verifier("rayon avant la mission : des livres de toutes tailles", tv.commence_par(j, "livre_rayon_simple"), [])
    j = tv.parler_a(jeu, MYRIAM, reponses=[0], photos={"boite": 1, "nom_boite": "lieux1-livre-myriam"})
    v.verifier("mamie : l'offre, l'expose, le rayon du fond", tv.commence_par(j, "livre_offre", "livre_debut"), [])
    v.verifier("mission commencee, etape 2 (le rayon), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    j = tv.parler_a(jeu, MYRIAM)
    v.verifier("mamie, en cours : le rappel", (tv.commence_par(j, "livre_rappel"), jeu.lire("wPointsMission")), ([], 1))
    j = tv.lire_a(jeu, RAYON, HAUT, reponses=[2], photos={"boite": 1, "nom_boite": "lieux1-livre-rayon"})
    v.verifier("rayon : trois livres courts, un choix", tv.commence_par(j, "livre_rayon", "livre_rayon_ok"), [])
    v.verifier("deux points, etape 3 (mamie)", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS_LIVRE)), (2, 3, (True, False, True, False)))
    j = tv.parler_a(jeu, MYRIAM, photos={"boite": 1, "nom_boite": "lieux1-livre-fin", "fin_mission": "lieux1-livre-ecran-fin"})
    v.verifier("mamie : la carte, puis « Tu as recu un objet »", tv.commence_par(j, "livre_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_LIVRE)), (FINIE, 3, (True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("la carte de la mediatheque (objet deja dans le jeu) est dans la collection", tdo.a_l_objet(jeu, CARTE), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, total_des_missions()))
    j = tv.parler_a(jeu, MYRIAM)
    v.verifier("apres : mamie redit « ici on lit tout bas »", tv.commence_par(j, "livre_ordinaire"), [])
    jeu.fin()


def test_un_livre_court_plus_tard_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("un_livre_court")
    jeu = tv.eleve_chez_maman()
    a_la_mediatheque(jeu)
    tv.parler_a(jeu, MYRIAM, reponses=[1])
    v.verifier("« Plus tard » : rien n'est commence", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_LIVRE)), (0, (False, True, False, False)))
    j = tv.parler_a(jeu, MYRIAM, reponses=[0])
    v.verifier("la conversation d'apres : elle redemande, on accepte", (tv.commence_par(j, "livre_offre", "livre_debut"), pa.etat(jeu, M)), ([], 2))
    jeu.fin()
    for pris, _ in PRIS_ET_FINI:
        jeu = tv.eleve_chez_maman()
        tc.fixer(jeu, pris)
        a_la_mediatheque(jeu)
        j = tv.parler_a(jeu, MYRIAM)
        v.verifier(f"{pris} en cours : mamie redit son texte ordinaire", (tv.commence_par(j, "livre_ordinaire"), pa.etat(jeu, M)), ([], 0))
        jeu.fin()


def test_un_livre_court_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "livre_", 10)
    with open(os.path.join(RACINE, "donnees", "missions", "un_livre_court.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de livre_pris a livre_fini", ligne[1:], ["livre_pris", "livre_fini"])


# =====================================================================================================================
#  Les trois ensemble : l'episode 7, la collection, la banque
# =====================================================================================================================
def test_l_episode_7_range_les_trois_missions_et_aucun_objet_n_est_cree(v):
    noms = [n for e in tb.te.TOUS if e.heros == "eleve" and e.rang == 7 for _, n in e.missions]
    v.verifier("l'episode 7 de l'eleve range quatre missions (les trois lieux, puis « Le vestiaire », test_vestiaire.py)", len(noms), 4)
    v.verifier("les trois premieres sont les numeros 35, 36 et 37, que le directeur a reserves", noms[:3], [pa.mission(n) for n in ("le_cdi", "ma_permanence", "un_livre_court")])
    v.verifier("... et ces numeros sont bien 35, 36, 37 (le 38 est le vestiaire)", noms, [35, 36, 37, 38])
    v.verifier("les trois objets existent deja dans le jeu (aucun objet cree)", all(isinstance(o, int) for o in (CDI_OBJET, ETIQUETTE, CARTE)), True)
