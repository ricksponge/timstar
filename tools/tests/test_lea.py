"""« Le doudou perdu » (mission 2), version de TIMOTHEE (25 nov. 2026), JOUEE aux vraies touches, A PIED depuis le parvis du college.
Lea (BOURG-04), Sophie (BOURG-04), Rene Girard (BOURG-02), Pompon dans l'herbe (BOURG-01), Lea : la grosse bille (co_bille, objet existant).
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
    v.verifier("4 points, 4 etapes, 4 notes", (m.points, sorted(m.etapes), sorted(m.notes)), (4, [1, 2, 3, 4], [1, 2, 3, 4]))
    with open(os.path.join(RACINE, "donnees", "missions", "doudou.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de lea_pris a lea_fini", ligne[1:], ["lea_pris", "lea_fini"])
    noms = [n for e in tb.te.TOUS if e.heros == "eleve" and e.rang == 8 for _, n in e.missions]
    v.verifier("l'episode 8 de l'eleve range le doudou en plus des 3 du parc", noms, [3, 4, 5, M])
    essai = [n for e in tb.te.TOUS if e.heros == "gendarme" and e.rang == 32 for _, n in e.missions]
    v.verifier("l'episode d'essai du gendarme n'a plus le doudou", M in essai, False)
    pa.verifier_textes(v, "lea_", 15)
    v.verifier("la grosse bille existe deja dans le jeu (aucun objet cree)", isinstance(BILLE, int), True)


def test_parcours_a_pied_depuis_le_parvis(v):
    jeu = ab.au_parvis()
    a_pied_sur_la_place(jeu)
    photo(jeu, "lea-place")
    tc.fixer(jeu, "pain_fini")          # 25 nov. 2026 (episode 9) : Sophie proposerait « Un pain merci » avant son texte d'avant ; elle se joue dans test_episode9.py
    v.verifier("avant : rien dans la collection, aucun drapeau", (tdo.a_l_objet(jeu, BILLE), pa.flags(jeu, FLAGS)), (False, (False,) * 7))
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("Sophie avant la mission : son texte d'avant", (tv.commence_par(j, "bourg04_sophie"), pa.etat(jeu, M)), ([], 0))
    j = tv.parler_a(jeu, LEA, reponses=[0], photos={"boite": 1, "nom_boite": "lea-offre"})
    v.verifier("Lea : l'offre, la consigne", tv.commence_par(j, "lea_offre", "lea_debut"), [])
    v.verifier("mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    pa.agenda(jeu, "lea-agenda")
    j = tv.parler_a(jeu, LEA)
    v.verifier("Lea, en cours : le rappel, sans point de plus", (tv.commence_par(j, "lea_rappel"), jeu.lire("wPointsMission")), ([], 1))
    j = tv.parler_a(jeu, SOPHIE, photos={"boite": 1, "nom_boite": "lea-sophie"})
    v.verifier("Sophie : elle a vu Lea, un point", (tv.commence_par(j, "lea_sophie"), jeu.lire("wPointsMission")), ([], 2))
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("Sophie, une 2e fois : pas de point de plus", (tv.commence_par(j, "lea_sophie_deja"), jeu.lire("wPointsMission")), ([], 2))
    ab.suivre(jeu, [(BAS, "BOURG_02")])
    v.verifier("a pied dans la rue : on y est", jeu.lire("wEcranNum"), tc.E["BOURG_02"])
    j = tv.parler_a(jeu, GIRARD, photos={"boite": 1, "nom_boite": "lea-girard"})
    v.verifier("Rene Girard : ou chercher, un point, le doudou apparait", (tv.commence_par(j, "lea_girard"), jeu.lire("wPointsMission"),
               pa.flags(jeu, FLAGS)), ([], 3, (True, False, True, True, True, False, False)))
    v.verifier("etape 3", pa.etat(jeu, M), 3)
    j = tv.parler_a(jeu, GIRARD)
    v.verifier("Rene Girard, une 2e fois : pas de point de plus", (tv.commence_par(j, "lea_girard_deja"), jeu.lire("wPointsMission")), ([], 3))
    ab.suivre(jeu, [(GAUCHE, "BOURG_01")])
    photo(jeu, "lea-herbe")
    j = parler_au_doudou(jeu, reponses=[0], photos={"boite": 1, "nom_boite": "lea-pompon"})
    v.verifier("Pompon : trouve, le choix, la reponse", tv.commence_par(j, "lea_trouve", "lea_trouve_a"), [])
    v.verifier("4 points, etape 4, Pompon n'est plus au sol", (jeu.lire("wPointsMission"), pa.etat(jeu, M), pa.flags(jeu, FLAGS)),
               (4, 4, (True, False, True, True, False, True, False)))
    ab.suivre(jeu, [(DROITE, "BOURG_02"), (HAUT, "BOURG_04")])
    v.verifier("retour a pied sur la place", jeu.lire("wEcranNum"), tc.E["BOURG_04"])
    j = tv.parler_a(jeu, LEA, photos={"boite": 1, "nom_boite": "lea-retrouve", "fin_mission": "lea-ecran-fin"})
    v.verifier("Lea : Pompon, la bille, puis « Tu as recu un objet »", tv.commence_par(j, "lea_retrouve", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS)),
               (FINIE, 3, (True, False, True, True, False, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("la grosse bille (objet deja dans le jeu) est dans la collection", tdo.a_l_objet(jeu, BILLE), True)
    v.verifier("le compteur : une mission finie", compteur(jeu), (1, len(tb.MISSIONS_ELEVE)))
    j = tv.parler_a(jeu, LEA)
    v.verifier("apres : Lea dit son dernier mot", tv.commence_par(j, "lea_fini"), [])
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("apres : Sophie reprend son texte d'avant", tv.commence_par(j, "bourg04_sophie"), [])
    jeu.fin()


def test_sans_sophie_et_la_deuxieme_reponse(v):
    """Sophie est facultative (Rene suffit), et la 2e reponse (« Je file chez Lea ») convient aussi : on ne peut pas se bloquer."""
    jeu = depart("BOURG_02", 8, 11)
    tc.fixer(jeu, "lea_pris")
    j = tv.parler_a(jeu, GIRARD)
    v.verifier("Rene seul : le doudou apparait", (tv.commence_par(j, "lea_girard"), pa.flags(jeu, FLAGS)), ([], (True, False, False, True, True, False, False)))
    jeu.fin()
    jeu = tv.eleve_chez_maman()
    tc.fixer(jeu, "lea_pris")
    tc.fixer(jeu, "lea_au_sol")            # avant d'entrer dans l'ecran : la liste des personnages se fait a l'arrivee
    tc.aller_dans(jeu, "BOURG_01", 14, 12)
    j = parler_au_doudou(jeu, reponses=[1])
    v.verifier("la 2e reponse : sa suite, les points, l'etape", (tv.commence_par(j, "lea_trouve", "lea_trouve_b"), pa.flags(jeu, FLAGS)[4:6]), ([], (False, True)))
    jeu.fin()


def test_lea_dit_ou_en_est_la_mission(v):
    jeu = depart("BOURG_04", 5, 11)
    tc.fixer(jeu, "lea_pris")
    tc.fixer(jeu, "lea_au_sol")
    j = tv.parler_a(jeu, LEA)
    v.verifier("Pompon est visible : Lea dit de chercher dans l'herbe", tv.commence_par(j, "lea_cherche"), [])
    jeu.fin()


def test_plus_tard_puis_oui_et_une_seule_mission_a_la_fois(v):
    jeu = depart("BOURG_04", 5, 11)
    j = tv.parler_a(jeu, LEA, reponses=[1])
    v.verifier("« Plus tard » : rien n'est commence", (tv.commence_par(j, "lea_offre", "lea_offre_non"), pa.etat(jeu, M), pa.flags(jeu, FLAGS)),
               ([], 0, (False, True, False, False, False, False, False)))
    j = tv.parler_a(jeu, LEA, reponses=[0])
    v.verifier("la conversation d'apres : elle redemande, on accepte", (tv.commence_par(j, "lea_offre", "lea_debut"), pa.etat(jeu, M)), ([], 2))
    jeu.fin()
    for pris in [p for p, _ in PRIS_ET_FINI]:
        jeu = depart("BOURG_04", 5, 11)
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, LEA)
        v.verifier(f"{pris} en cours : Lea redit son texte ordinaire, rien ne commence", (tv.commence_par(j, "lea_ordinaire"), pa.etat(jeu, M)), ([], 0))
        jeu.fin()


def test_les_autres_missions_ne_commencent_pas_pendant_le_doudou(v):
    """Le doudou en cours bloque les autres (la ligne de `autres_missions`) : papy Pierre ne propose plus rien."""
    jeu = depart("BOURG_14", 9, 8)
    tc.fixer(jeu, "lea_pris")
    j = tv.parler_a(jeu, (9, 3))
    v.verifier("papy Pierre redit son texte ordinaire", tv.commence_par(j, "etang_ordinaire"), [])
    jeu.fin()
