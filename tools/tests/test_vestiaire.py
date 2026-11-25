"""B3 « Le vestiaire » (mission 38, jalon 6) : un lieu nouveau (MOU-15, SANS tuile neuve), JOUE A PIED depuis le parvis du college.

  Le chemin : le parvis (MOU-05) -> la grille (MOU-06) -> la cour (MOU-07) -> la porte du milieu du batiment, sous la plaque « EPS »
  (colonnes 10-11) -> le vestiaire (MOU-15). Aucune teleportation entre les ecrans (le test depart du parvis, comme test_acces_bourg).
  La mission : Malo (cour) propose (Oui / Plus tard) -> Malo (vestiaire) : trois reponses, toutes bonnes -> un banc : poser son sac -> Malo :
  l'autocollant « le gymnase » (donne AVANT l'ecran de fin) -> mission finie, coffre, compteur.
  L'aiguillage de Malo : le foot d'abord, puis le vestiaire, puis la visite / le Malo ordinaire, et le tour recommence (« Plus tard » ne cache rien).
Meme pilote que test_lieux1.py. On attend des ETATS du jeu, jamais un nombre d'images au juge ; les numeros sont LUS dans les sources.
Controle « on retire le changement, le test echoue » : voir tools/orchestration/pr/VESTIAIRE.md. Captures : docs/archive/captures-vestiaire/ (a regarder).
"""
import os
import shutil

from outils import RACINE
import test_acces_bourg as tab
import test_college as tc
import test_donner_objet as tdo
import test_lieux1 as tl
import test_missions as tm
import test_paquet_a as pa
import test_quatre_coin_recre as tq
import test_visite as tv

tc.E.update({n: tm.numero_ecran(n) for n in ("MOU_05", "MOU_06", "MOU_07", "MOU_15")})
FINIE, BAS, HAUT = pa.FINIE, pa.BAS, pa.HAUT
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-vestiaire")
OBJET = tdo.OBJETS["OBJET_EL_GYMNASE"]
FLAGS = ("vest_pris", "vest_plus_tard", "vest_choisi", "vest_sac", "vest_fini")
MALO_COUR, MALO_VEST = (6, 6), (9, 7)
BANC = tc.pos(5, 10)                       # sous le banc (colonnes 4 a 6, ligne 9), face au haut
PORTE = tc.pos(10, 5)                      # devant la porte « EPS » (colonnes 10-11, ligne 4)


def photo(jeu, nom):
    jeu.attendre(3)
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


def a_pied_jusqu_a_la_cour():
    """Du parvis (MOU-05) a la cour (MOU-07), en marchant : on franchit le bord haut deux fois."""
    jeu = tab.au_parvis()
    assert tab.franchir(jeu, HAUT, "MOU_06")
    assert tab.franchir(jeu, HAUT, "MOU_07")
    return jeu


def au_vestiaire(jeu):
    tc.par_la_porte(jeu, PORTE, HAUT, "MOU_15")
    assert jeu.lire("wEcranNum") == tc.E["MOU_15"]


def drapeaux(jeu):
    return tuple(tc.drapeau(jeu, n) for n in FLAGS)


def parcours_jusqu_a_la_cour_foot_fini():
    jeu = a_pied_jusqu_a_la_cour()
    tq.visite_finie(jeu)
    tc.fixer(jeu, "foot_fini")                       # Malo propose le vestiaire tout de suite
    return jeu


# ---------------------------------------------------------------------------------------------------------------- les sources
def test_la_porte_se_voit_une_plaque_eps_au_dessus_d_une_porte(v):
    """La porte n'est pas muette : trois lettres (E, P, S) de la plaque, puis les quatre blocs d'une porte, et la plaque SELF a cote reste lisible."""
    with open(os.path.join(RACINE, "donnees", "ecrans", "mou-07.txt"), encoding="utf-8") as f:
        g = f.read().split("\ngrille\n")[1].split("\nfin\n")[0].split("\n")
    v.verifier("la plaque : E, P, S (p_e, p_p, p_s) en ligne 2, colonnes 9 a 11", g[2][9:12], "àДé")
    v.verifier("la porte : 1 2 en ligne 3, 3 4 en ligne 4, colonnes 10 et 11", (g[3][10:12], g[4][10:12]), ("12", "34"))
    v.verifier("une case de mur sépare la plaque EPS de l'enseigne SELF (colonne 12)", g[2][12], "Õ")
    texte = open(os.path.join(RACINE, "donnees", "ecrans", "mou-07.txt"), encoding="utf-8").read()
    v.verifier("deux cases de porte, vers MOU-15", ("porte 10 4 vers MOU-15 9 15" in texte, "porte 11 4 vers MOU-15 10 15" in texte), (True, True))


def test_les_textes_la_plage_et_l_episode(v):
    pa.verifier_textes(v, "vest_", 15)
    with open(os.path.join(RACINE, "donnees", "missions", "le_vestiaire.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de vest_pris a vest_fini", ligne[1:], ["vest_pris", "vest_fini"])
    noms = [n for e in tl.tb.te.TOUS if e.heros == "eleve" and e.rang == 7 for _, n in e.missions]
    v.verifier("l'episode 7 de l'eleve range « Le vestiaire », numero 38 (reserve)", (noms[-1], pa.mission("le_vestiaire")), (38, 38))


# ---------------------------------------------------------------------------------------------------------------- la mission
def test_le_vestiaire_parcours_exemplaire_a_pied_depuis_le_parvis(v):
    M = pa.mission("le_vestiaire")
    jeu = a_pied_jusqu_a_la_cour()
    v.verifier("on est dans la cour (MOU-07), venu a pied", jeu.lire("wEcranNum"), tc.E["MOU_07"])
    photo(jeu, "vestiaire-1-la-cour-et-la-porte")
    tq.visite_finie(jeu)
    tc.fixer(jeu, "foot_fini")
    v.verifier("avant : l'autocollant n'est pas la, aucun drapeau", (tdo.a_l_objet(jeu, OBJET), drapeaux(jeu)), (False, (False,) * 5))
    j = tv.parler_a(jeu, MALO_COUR, reponses=[0], photos={"boite": 1, "nom_boite": "vestiaire-2-malo-offre"})
    v.verifier("Malo (cour) : l'offre, la porte EPS", tv.commence_par(j, "vest_offre", "vest_debut"), [])
    v.verifier("mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    j = tv.parler_a(jeu, MALO_COUR)
    v.verifier("Malo (cour), en cours : il redit la porte, sans point de plus", (tv.commence_par(j, "vest_rappel_cour"), jeu.lire("wPointsMission")), ([], 1))
    au_vestiaire(jeu)                                    # A PIED, jusqu'a la porte, puis on la pousse
    photo(jeu, "vestiaire-3-dedans")
    j = tv.lire_a(jeu, BANC, HAUT)
    v.verifier("banc avant que Malo ait parle : « parle a Malo », rien de plus", (tv.commence_par(j, "vest_banc_tot"), jeu.lire("wPointsMission")), ([], 1))
    j = tv.parler_a(jeu, MALO_VEST, reponses=[2], photos={"boite": 1, "nom_boite": "vestiaire-4-malo-choix"})
    v.verifier("Malo (vestiaire) : trois reponses, on prend « deja en tenue »", tv.commence_par(j, "vest_accueil", "vest_choix_c"), [])
    v.verifier("deux points, etape 3 (le banc)", (jeu.lire("wPointsMission"), pa.etat(jeu, M), drapeaux(jeu)), (2, 3, (True, False, True, False, False)))
    j = tv.parler_a(jeu, MALO_VEST)
    v.verifier("Malo : « pose ton sac », sans point de plus", (tv.commence_par(j, "vest_malo_sac"), jeu.lire("wPointsMission")), ([], 2))
    j = tv.lire_a(jeu, BANC, HAUT, photos={"boite": 1, "nom_boite": "vestiaire-5-banc"})
    v.verifier("banc : le sac est pose, trois points, etape 4", (tv.commence_par(j, "vest_banc"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 3, 4))
    j = tv.lire_a(jeu, BANC, HAUT)
    v.verifier("banc, une 2e fois : « ton sac est pose », aucun point de plus", (tv.commence_par(j, "vest_banc_deja"), jeu.lire("wPointsMission")), ([], 3))
    j = tv.parler_a(jeu, MALO_VEST, photos={"boite": 1, "nom_boite": "vestiaire-6-malo-fin", "fin_mission": "vestiaire-7-ecran-de-fin"})
    v.verifier("Malo : la conclusion, puis « Tu as recu un objet »", tv.commence_par(j, "vest_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, drapeaux", (pa.etat(jeu, M), pa.niveau(jeu, M), drapeaux(jeu)), (FINIE, 3, (True, False, True, True, True)))
    v.verifier("l'objet est donne AVANT l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("l'autocollant « le gymnase » est dans la collection", tdo.a_l_objet(jeu, OBJET), True)
    v.verifier("le compteur : trois missions finies (les deux de la visite + celle-ci) sur le total des missions de l'eleve", tl.compteur(jeu), (3, tl.total_des_missions()))
    j = tv.parler_a(jeu, MALO_VEST)
    v.verifier("apres : Malo, au vestiaire, redit son texte ordinaire", tv.commence_par(j, "vest_ordinaire"), [])
    jeu.fin()


def test_avant_la_mission_le_vestiaire_est_ouvert_et_calme(v):
    """On peut entrer sans avoir rien accepte : un banc, une armoire, pas de Malo ; aucune mission ne commence."""
    jeu = parcours_jusqu_a_la_cour_foot_fini()
    au_vestiaire(jeu)
    photo(jeu, "vestiaire-0-avant-la-mission")
    j = tv.lire_a(jeu, BANC, HAUT)
    v.verifier("banc avant la mission : un banc et un sac", (tv.commence_par(j, "vest_banc_simple"), drapeaux(jeu)), ([], (False,) * 5))
    v.verifier("aucune mission en cours", jeu.lire("wMissionEnCours"), 255)
    jeu.fin()


def test_la_sortie_ramene_devant_la_porte_eps(v):
    jeu = parcours_jusqu_a_la_cour_foot_fini()
    au_vestiaire(jeu)
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "MOU_07")
    x, y = jeu.position()
    v.verifier("on ressort dans la cour, devant la porte EPS (colonnes 9 a 12, ligne 5)", (9 <= (x + 4) // 8 <= 12, (y + 8) // 8), (True, 5))
    jeu.fin()


# ---------------------------------------------------------------------------------------------------------------- l'aiguillage de Malo
def test_malo_le_foot_d_abord_puis_le_vestiaire_puis_la_visite_et_le_tour_recommence(v):
    jeu = tq.debut("MOU_07", 9, 15)
    j = tv.parler_a(jeu, MALO_COUR, reponses=[1])
    v.verifier("1re conversation : le foot, « Plus tard »", tv.commence_par(j, "foot_malo_offre", "foot_malo_non"), [])
    j = tv.parler_a(jeu, MALO_COUR, reponses=[1])
    v.verifier("2e : le vestiaire, « Plus tard »", (tv.commence_par(j, "vest_offre", "vest_offre_non"), drapeaux(jeu)), ([], (False, True, False, False, False)))
    j = tv.parler_a(jeu, MALO_COUR)
    v.verifier("3e : Malo est comme avant, et il baisse les deux « plus tard »",
               (tv.commence_par(j, "college_malo_cour"), tc.drapeau(jeu, "foot_plus_tard"), tc.drapeau(jeu, "vest_plus_tard")), ([], False, False))
    j = tv.parler_a(jeu, MALO_COUR, reponses=[1])
    v.verifier("4e : le foot revient (plus court)", tv.commence_par(j, "foot_malo_redemande", "foot_malo_non"), [])
    j = tv.parler_a(jeu, MALO_COUR, reponses=[0])
    v.verifier("5e : le vestiaire, on dit oui : la mission commence", (tv.commence_par(j, "vest_offre", "vest_debut"), pa.etat(jeu, pa.mission("le_vestiaire"))), ([], 2))
    jeu.fin()


def test_foot_fini_malo_propose_le_vestiaire_puis_la_visite_et_l_inverse(v):
    jeu = parcours_jusqu_a_la_cour_foot_fini()
    j = tv.parler_a(jeu, MALO_COUR, reponses=[1])
    v.verifier("foot fini : 1re conversation = le vestiaire, « Plus tard »", tv.commence_par(j, "vest_offre", "vest_offre_non"), [])
    j = tv.parler_a(jeu, MALO_COUR)
    v.verifier("2e : Malo comme avant", (tv.commence_par(j, "college_malo_cour"), tc.drapeau(jeu, "vest_plus_tard")), ([], False))
    jeu.fin()
    jeu = parcours_jusqu_a_la_cour_foot_fini()
    tc.fixer(jeu, "vest_fini")
    j = tv.parler_a(jeu, MALO_COUR)
    v.verifier("foot fini ET vestiaire fini : toujours Malo comme avant, rien ne se propose", (tv.commence_par(j, "college_malo_cour"), drapeaux(jeu)[:2]), ([], (False, False)))
    jeu.fin()


def test_une_seule_mission_a_la_fois_malo_ne_propose_pas_le_vestiaire(v):
    ignorees = ("recre_pris", "foot_pris", "visite_grille_pris", "visite_lieux_pris")
    for pris, _ in tq.PRIS_ET_FINI:
        if pris in ignorees:
            continue
        jeu = parcours_jusqu_a_la_cour_foot_fini()
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, MALO_COUR)
        v.verifier(f"{pris} en cours : Malo reste ordinaire, le vestiaire n'est pas propose", (tv.commence_par(j, "college_malo_cour"), drapeaux(jeu)), ([], (False,) * 5))
        jeu.fin()
