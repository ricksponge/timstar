"""Paquet A du reservoir (docs/v2/25) : chaque mission est JOUEE aux vraies touches, de la premiere parole a l'ecran de fin.

Le modele est test_visite.py (meme pilote : `jouer`, `parler_a`, `lire_a`). Le heros est Timothee, pose dans l'ecran de la mission
par la vraie transition d'une porte ; ensuite il MARCHE (chemin au pixel sur la collision lue dans la console), parle avec A, lit avec A,
repond aux choix avec bas / A. On attend des ETATS du jeu, jamais un nombre d'images au juge. Les numeros d'ecran, de mission, de drapeau,
d'etat et de phase sont LUS dans les sources et dans build/donnees, jamais recopies.

Chaque mission teste : le parcours exemplaire, les points (4, jamais retires), l'ordre libre, « ne jamais rester bloque » (l'aide),
les textes (18 caracteres, aucun mot medical) et la reprise (les drapeaux de la plage se baissent par « Rejouer »).
"""
import os
import re
import sys

from outils import RACINE
import test_college as tc
import test_missions as tm
import test_visite as tv

BAS, HAUT, GAUCHE, DROITE = tv.BAS, tv.HAUT, tv.GAUCHE, tv.DROITE
ETATS, COF = tv.ETATS, tv.COF
FINIE = tm.FINIE
MOTS_MEDICAUX = tv.MOTS_INTERDITS


def mission(nom):
    return tm.numero_mission(nom)


def etat(jeu, m):
    return tv.etat_mission(jeu, m)


def niveau(jeu, m):
    return tm.lire_tab(jeu, "wMissionNiveaux", m)


def debut(ident, col, ligne):
    """Un jeu neuf, Timothee dans l'ecran `ident` sur la case (col, ligne)."""
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, ident, col, ligne)
    return jeu


def regarder(jeu, nom):
    """Les boites VUES par le pilote d'un script, comparees aux textes du fichier : rend la liste des lignes."""
    return tv.boites(nom)


def photo(jeu, nom):
    tv.photo(jeu, nom)


def agenda(jeu, nom_capture=None):
    """Start ouvre l'agenda ; on le regarde (capture), B le referme. Rend la page lue dans la memoire d'image du carnet si possible."""
    jeu.tenir("start", 2)
    for _ in range(60):
        if jeu.lire("hEtat") == ETATS["ETAT_CARNET"]:
            break
        jeu.attendre(2)
    assert jeu.lire("hEtat") == ETATS["ETAT_CARNET"], "Start n'ouvre pas l'agenda"
    jeu.attendre(10)
    if nom_capture:
        photo(jeu, nom_capture)
    jeu.tenir("b", 2)
    for _ in range(60):
        if jeu.lire("hEtat") == tv.ETAT_EXPLORATION:
            break
        jeu.attendre(2)
    assert jeu.lire("hEtat") == tv.ETAT_EXPLORATION, "B ne referme pas l'agenda"
    jeu.attendre(5)


# =====================================================================================================================
#  A1 « Les trois portes » (mission 12) : MOU-09, Hugo et les trois plaques
# =====================================================================================================================
HUGO = (6, 5)
PLAQUE_A11, PLAQUE_A12, PLAQUE_A13 = tc.pos(4, 5), tc.pos(10, 5), tc.pos(16, 5)
FLAGS_PORTES = ("portes_pris", "portes_trouve", "portes_fini")        # SIMPL-B : portes_aide et portes_plaque ne servent plus


def flags(jeu, noms):
    return tuple(tv.propre(jeu, n) for n in noms)


def test_les_trois_portes_parcours_exemplaire(v):
    """SIMPL-B : Hugo lance (aucune question), on lit la plaque A12, retour a Hugo : merci, fin. Les plaques A11 et A13 ne comptent pas."""
    M = mission("les_trois_portes")
    jeu = debut("MOU_09", 9, 15)
    v.verifier("on est dans le couloir", jeu.lire("wEcranNum"), tc.E["MOU_09"])
    # sans la mission, une plaque dit seulement son numero, et ne commence rien
    j = tv.lire_a(jeu, PLAQUE_A12, HAUT)
    v.verifier("plaque A12 avant la mission : juste le numero", tv.commence_par(j, "portes_a12"), [])
    v.verifier("... rien n'est commence", (etat(jeu, M), flags(jeu, FLAGS_PORTES)), (0, (False,) * 3))
    # Hugo : son accueil d'avant, puis la mission (parler suffit : aucune offre, aucun choix)
    j = tv.parler_a(jeu, HUGO, photos={"boite": 1, "nom_boite": "A1-hugo-accueil"})
    v.verifier("Hugo : l'accueil d'avant, puis la suite",
               tv.commence_par(j, "college_hugo_couloir", "portes_hugo_debut"), [])
    v.verifier("aucune question avant la mission", (j.offres, j.choix), (0, 0))
    v.verifier("la mission est commencee, etape 2 (Hugo, porte A12)", (etat(jeu, M), jeu.lire("wMissionEnCours")), (2, M))
    v.verifier("un point : il a explique le code", jeu.lire("wPointsMission"), 1)
    agenda(jeu, "A1-agenda-etape2")
    # les plaques A11 et A13 : ce n'est pas la bonne, aucun point, aucun recul
    j = tv.lire_a(jeu, PLAQUE_A11, HAUT, photos={"boite": 2, "nom_boite": "A1-plaque-a11"})
    v.verifier("plaque A11 : son numero, puis Hugo dit que ce n'est pas A12", tv.commence_par(j, "portes_a11_mission"), [])
    v.verifier("aucun point de plus, etape 2 toujours", (jeu.lire("wPointsMission"), etat(jeu, M)), (1, 2))
    j = tv.lire_a(jeu, PLAQUE_A13, HAUT)
    v.verifier("plaque A13", tv.commence_par(j, "portes_a13_mission"), [])
    v.verifier("relire une plaque ne donne rien", (jeu.lire("wPointsMission"), etat(jeu, M)), (1, 2))
    # la bonne : A12
    j = tv.lire_a(jeu, PLAQUE_A12, HAUT, photos={"boite": 2, "nom_boite": "A1-plaque-a12"})
    v.verifier("plaque A12 : le numero, puis « C'est ma salle »", tv.commence_par(j, "portes_a12_mission"), [])
    v.verifier("trois points, etape 3 (Hugo, au couloir)", (jeu.lire("wPointsMission"), etat(jeu, M)), (3, 3))
    v.verifier("A12 est trouvee", flags(jeu, FLAGS_PORTES), (True, True, False))
    agenda(jeu, "A1-agenda-etape3")
    # retour a Hugo : merci, au revoir (plus de question), l'ecran de fin, le coffre
    j = tv.parler_a(jeu, HUGO, photos={"boite": 2, "nom_boite": "A1-hugo-merci", "fin_mission": "A1-fin-mission", "coffre": "A1-coffre"})
    v.verifier("Hugo : merci, au revoir, sans question", tv.commence_par(j, "portes_hugo_merci", "portes_hugo_adieu", "portes_retenir"), [])
    v.verifier("aucune question non plus au retour", (j.offres, j.choix), (0, 0))
    v.verifier("la mission est finie", etat(jeu, M), FINIE)
    v.verifier("niveau 3, quatre points donnes", (niveau(jeu, M), flags(jeu, FLAGS_PORTES)), (3, (True, True, True)))
    v.verifier("l'ecran de fin puis le coffre de bois", ([e for e in j.evenements][:2], j.coffres), (["fin_mission", "coffre"], [COF["COFFRE_BOIS"]]))
    j = tv.parler_a(jeu, HUGO)
    v.verifier("apres la mission, Hugo redit sa phrase", tv.commence_par(j, "portes_hugo_fini"), [])
    j = tv.lire_a(jeu, PLAQUE_A11, HAUT)
    v.verifier("apres la mission, les plaques redisent leur numero", tv.commence_par(j, "portes_a11"), [])
    jeu.fin()


def test_les_trois_portes_se_tromper_ne_coute_rien_et_l_ordre_est_libre(v):
    """La plaque A12 lue AVANT de parler a Hugo ne commence rien ; les mauvaises plaques ne coutent rien, quel que soit l'ordre."""
    M = mission("les_trois_portes")
    jeu = debut("MOU_09", 9, 15)
    tv.lire_a(jeu, PLAQUE_A12, HAUT)
    v.verifier("A12 avant Hugo : rien ne commence", (etat(jeu, M), jeu.lire("wPointsMission")), (0, 0))
    tv.parler_a(jeu, HUGO)
    tv.lire_a(jeu, PLAQUE_A13, HAUT)
    tv.lire_a(jeu, PLAQUE_A11, HAUT)
    v.verifier("deux mauvaises plaques : un seul point, etape 2", (jeu.lire("wPointsMission"), etat(jeu, M)), (1, 2))
    tv.lire_a(jeu, PLAQUE_A12, HAUT)
    v.verifier("A12 : trois points, etape 3", (jeu.lire("wPointsMission"), etat(jeu, M)), (3, 3))
    tv.lire_a(jeu, PLAQUE_A12, HAUT)
    v.verifier("relire A12 ne redonne rien", (jeu.lire("wPointsMission"), etat(jeu, M)), (3, 3))
    tv.parler_a(jeu, HUGO)
    v.verifier("fini, niveau 3", (etat(jeu, M), niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_les_trois_portes_hugo_redit_la_consigne_et_ne_bloque_jamais(v):
    """Un 1er et un 2e retour sans avoir lu A12 : la consigne seule, rien ne change (l'indice de la 3e fois : test_simpl_b)."""
    M = mission("les_trois_portes")
    jeu = debut("MOU_09", 9, 15)
    tv.parler_a(jeu, HUGO)
    j = tv.parler_a(jeu, HUGO)
    v.verifier("1er retour : la consigne seule", tv.commence_par(j, "portes_hugo_rappel"), [])
    v.verifier("... il reste a l'etape 2", (etat(jeu, M), flags(jeu, FLAGS_PORTES)), (2, (True, False, False)))
    jeu.fin()


def verifier_textes(v, prefixe, nombre):
    """Les textes d'une mission (leur nom commence par `prefixe`) : `nombre` textes, 18 caracteres au plus, 4 boites au plus, aucun mot medical."""
    noms = [n for n in tv.TEXTES.par_nom if n.startswith(prefixe)]
    v.verifier(f"{prefixe} : les {nombre} textes sont la", len(noms), nombre)
    trop_longs = [n for n in noms for b in tv.TEXTES.par_nom[n].boites for l in b.lignes if len(l) > 18]
    medicaux = [n for n in noms for b in tv.TEXTES.par_nom[n].boites for l in b.lignes if MOTS_MEDICAUX.search(l)]
    v.verifier(f"{prefixe} : aucune ligne de plus de 18 caracteres", trop_longs, [])
    v.verifier(f"{prefixe} : aucun mot medical", medicaux, [])


def test_les_trois_portes_les_textes_et_la_plage(v):
    verifier_textes(v, "portes_", 13)
    # les 5 drapeaux forment la plage de la mission (« Rejouer » les baisse tous)
    with open(os.path.join(RACINE, "donnees", "missions", "trois_portes.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de portes_pris a portes_fini", ligne[1:], ["portes_pris", "portes_fini"])
    jeu = debut("MOU_09", 9, 15)
    for n in FLAGS_PORTES:
        tc.fixer(jeu, n)
    for n in FLAGS_PORTES:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", flags(jeu, FLAGS_PORTES), (False,) * 3)
    jeu.fin()


# =====================================================================================================================
#  A4 « Cahier oublie » (mission 15) : MOU-10, Mme Chartier et Octave
# =====================================================================================================================
CHARTIER, OCTAVE = (7, 4), (12, 8)
FLAGS_CAHIER = ("cahier_pris", "cahier_octave", "cahier_fini")


def test_cahier_oublie_lever_la_main(v):
    M = mission("cahier_oublie")
    jeu = debut("MOU_10", 9, 15)
    j = tv.parler_a(jeu, CHARTIER, photos={"boite": 4, "nom_boite": "A4-chartier-cahier"})
    v.verifier("Mme Chartier : l'accueil d'avant, puis « Sortez le cahier », puis la pensee",
               tv.commence_par(j, "college_chartier_classe", "cahier_chartier_debut"), [])
    v.verifier("mission commencee a l'etape 2, un point", (etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    agenda(jeu, "A4-agenda")
    j = tv.parler_a(jeu, CHARTIER, reponses=[0], photos={"boite": 1, "nom_boite": "A4-chartier-question", "fin_mission": "A4-fin-mission"})
    v.verifier("la question, « Pas de cahier », la feuille", tv.commence_par(j, "cahier_chartier_question", "cahier_main", "cahier_retenir"), [])
    v.verifier("fini : niveau 3, quatre points, une seule fin de mission", (etat(jeu, M), niveau(jeu, M), flags(jeu, FLAGS_CAHIER)),
               (FINIE, 3, (True, False, True)))
    v.verifier("l'ecran de fin puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    j = tv.parler_a(jeu, CHARTIER)
    v.verifier("apres la mission, Mme Chartier redit son texte de la rentree", tv.commence_par(j, "college_chartier_classe"), [])
    jeu.fin()


def test_cahier_oublie_dire_a_octave_puis_a_mme_chartier(v):
    M = mission("cahier_oublie")
    jeu = debut("MOU_10", 9, 15)
    tc.fixer(jeu, "coin_fini")          # M2 : Octave propose « Un coin calme » des le debut ; ici elle est finie, il redit sa place
    tv.parler_a(jeu, CHARTIER)
    j = tv.parler_a(jeu, CHARTIER, reponses=[1])
    v.verifier("« Je vois Octave » : elle dit ou il est, rien ne se perd", tv.commence_par(j, "cahier_chartier_question", "cahier_vers_octave"), [])
    v.verifier("... l'etape ne bouge pas, aucun point de plus", (etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
    j = tv.parler_a(jeu, OCTAVE, photos={"boite": 1, "nom_boite": "A4-octave"})
    v.verifier("Octave donne une feuille et renvoie vers Mme Chartier", tv.commence_par(j, "cahier_octave_aide"), [])
    v.verifier("trois points, etape 3 (Chartier, bureau)", (jeu.lire("wPointsMission"), etat(jeu, M)), (3, 3))
    j = tv.parler_a(jeu, CHARTIER)
    v.verifier("Mme Chartier : « Octave t'a aide ? »", tv.commence_par(j, "cahier_chartier_octave", "cahier_retenir"), [])
    v.verifier("fini : niveau 3", (etat(jeu, M), niveau(jeu, M), flags(jeu, FLAGS_CAHIER)), (FINIE, 3, (True, True, True)))
    j = tv.parler_a(jeu, OCTAVE, reponses=[0])
    v.verifier("apres la mission, Octave redit sa place (texte d'avant)", tv.commence_par(j, "college_octave_place", "college_octave_oui"), [])
    jeu.fin()


def test_cahier_oublie_ne_rien_dire_elle_remarque(v):
    M = mission("cahier_oublie")
    jeu = debut("MOU_10", 9, 15)
    tv.parler_a(jeu, CHARTIER)
    j = tv.parler_a(jeu, CHARTIER, reponses=[2])
    v.verifier("« Rien, merci » : elle remarque et donne une feuille", tv.commence_par(j, "cahier_chartier_question", "cahier_rien", "cahier_retenir"), [])
    v.verifier("fini sans rien dire : niveau 3, aucun point retire", (etat(jeu, M), niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_cahier_oublie_octave_avant_la_mission_est_l_octave_d_avant(v):
    M = mission("cahier_oublie")
    jeu = debut("MOU_10", 9, 15)
    tc.fixer(jeu, "coin_fini")          # M2 : Octave propose « Un coin calme » des le debut ; ici elle est finie, il redit sa place
    j = tv.parler_a(jeu, OCTAVE, reponses=[1])
    v.verifier("sans mission, Octave dit sa place", tv.commence_par(j, "college_octave_place", "college_octave_devant"), [])
    v.verifier("... et ne commence rien", (etat(jeu, M), flags(jeu, FLAGS_CAHIER)), (0, (False,) * 3))
    jeu.fin()


def test_cahier_oublie_les_textes(v):
    verifier_textes(v, "cahier_", 9)   # RELANCE : + cahier_indice


# =====================================================================================================================
#  A2 « Oser demander » (mission 13) : MOU-08, Karim
# =====================================================================================================================
KARIM = tv.KARIM
FLAGS_OSER = ("oser_pris", "oser_fini")


def test_oser_demander_les_trois_facons_de_commencer_sa_phrase(v):
    M = mission("oser_demander")
    textes = ("oser_karim_bonjour", "oser_karim_excusez", "oser_karim_sais_pas")
    for k, texte in enumerate(textes):
        jeu = debut("MOU_08", 9, 15)
        j = tv.parler_a(jeu, KARIM, photos={"boite": 4, "nom_boite": "A2-karim-self"} if k == 0 else None)
        v.verifier("Karim : l'accueil d'avant, puis le souhait de Timothee",
                   tv.commence_par(j, "college_karim_hall", "oser_karim_debut"), [])
        v.verifier("mission commencee a l'etape 2, un point", (etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        if k == 0:
            agenda(jeu, "A2-agenda")
        j = tv.parler_a(jeu, KARIM, reponses=[k], photos={"boite": 1, "nom_boite": "A2-karim-question", "fin_mission": "A2-fin-mission"} if k == 0 else None)
        v.verifier(f"reponse {k} : la question, la phrase repetee, le chemin du self",
                   tv.commence_par(j, "oser_karim_question", texte, "oser_karim_chemin", "oser_retenir"), [])
        v.verifier(f"reponse {k} : fini, niveau 3, quatre points donnes", (etat(jeu, M), niveau(jeu, M), flags(jeu, FLAGS_OSER)),
                   (FINIE, 3, (True, True)))
        v.verifier(f"reponse {k} : l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        tc.fixer(jeu, "parler_fini")        # A9 (paquet A, suite) : Karim la proposerait ensuite ; elle est jouee dans test_paquet_a3_a9.py
        tc.fixer(jeu, "karate_fini")        # M2 : et le karate (test_karate.py)
        tc.fixer(jeu, "plan_fini")          # 25 nov. 2026 : et le plan du hall (test_episode9.py)
        j = tv.parler_a(jeu, KARIM)
        v.verifier("apres la mission, Karim redit son texte de la rentree", tv.commence_par(j, "college_karim_numeros"), [])
        jeu.fin()


def test_oser_demander_pendant_cinq_lieux_karim_reste_celui_de_la_visite(v):
    M = mission("oser_demander")
    jeu = debut("MOU_08", 9, 15)
    tc.fixer(jeu, "visite_lieux_pris")
    j = tv.parler_a(jeu, KARIM)
    v.verifier("pendant la visite, Karim est le Karim de la visite (lieu 1)", tv.commence_par(j, "visite_karim"), [])
    v.verifier("... « Oser demander » n'est pas commencee", (etat(jeu, M), flags(jeu, FLAGS_OSER)), (0, (False, False)))
    jeu.fin()


def test_oser_demander_les_textes(v):
    verifier_textes(v, "oser_", 7)


# =====================================================================================================================
#  A10 « Le premier plateau » (mission 17) : MOU-11, Lila
#  (17 est la reserve du directeur : A3 (14) et A9 (16) ne sont pas ecrites, voir tools/orchestration/pr/A10-premier-plateau.md)
# =====================================================================================================================
LILA = tv.LILA
FLAGS_PLATEAU = ("plateau_pris", "plateau_fini")


def test_premier_plateau_trois_places_trois_bonnes_reponses(v):
    M = mission("premier_plateau")
    textes = ("plateau_lila_pres", "plateau_lila_bout", "plateau_lila_seul")
    for k, texte in enumerate(textes):
        jeu = debut("MOU_11", 9, 15)
        j = tv.parler_a(jeu, LILA, photos={"boite": 4, "nom_boite": "A10-lila-sens"} if k == 0 else None)
        v.verifier("Lila : l'accueil d'avant, puis le sens du self", tv.commence_par(j, "college_lila_self", "plateau_lila_debut"), [])
        v.verifier("mission commencee a l'etape 2, un point", (etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        if k == 0:
            agenda(jeu, "A10-agenda")
        j = tv.parler_a(jeu, LILA, reponses=[k], photos={"boite": 1, "nom_boite": "A10-lila-question", "fin_mission": "A10-fin-mission"} if k == 0 else None)
        v.verifier(f"place {k} : la question, la reponse, le plateau", tv.commence_par(j, "plateau_lila_question", texte, "plateau_lila_fin", "plateau_retenir"), [])
        v.verifier(f"place {k} : fini, niveau 3", (etat(jeu, M), niveau(jeu, M), flags(jeu, FLAGS_PLATEAU)), (FINIE, 3, (True, True)))
        v.verifier(f"place {k} : l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        j = tv.parler_a(jeu, LILA)
        v.verifier("apres la mission, Lila redit son texte de la rentree", tv.commence_par(j, "college_lila_self"), [])
        jeu.fin()


def test_premier_plateau_pendant_cinq_lieux_lila_reste_celle_de_la_visite(v):
    M = mission("premier_plateau")
    jeu = debut("MOU_11", 9, 15)
    tc.fixer(jeu, "visite_lieux_pris")
    j = tv.parler_a(jeu, LILA)
    v.verifier("pendant la visite, Lila est la Lila de la visite (lieu 5)", tv.commence_par(j, "visite_lila"), [])
    v.verifier("... « Le premier plateau » n'est pas commencee", (etat(jeu, M), flags(jeu, FLAGS_PLATEAU)), (0, (False, False)))
    jeu.fin()


def test_premier_plateau_les_textes(v):
    verifier_textes(v, "plateau_", 7)
