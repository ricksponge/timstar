"""Paquet A du reservoir (docs/v2/25), suite : A3 « Le mot de retard » (mission 14) et A9 « A qui parler ? » (mission 16).

Meme pilote que test_paquet_a.py et test_aiguillage.py : le heros est pose dans l'ecran par la vraie transition d'une porte, puis il MARCHE,
parle avec A et repond avec bas / A. On attend des ETATS du jeu, jamais un nombre d'images au juge. Les numeros d'ecran, de mission, de
drapeau et d'etat sont LUS dans les sources et dans build/donnees.

Karim sert maintenant « Cinq lieux », A3, A2 et A9 : on le montre dans la meme partie. Samia (A3) et Mme Chartier (A3, A4) ont leur aiguillage ;
Samia et Lise viennent dans le hall pour A9 (presence=parler_la).
Controle « on retire la ligne cle, le test echoue » : tools/orchestration/pr/A3-A9.md (mesure faite a la main, avant et apres).
"""
import os
import re

from outils import RACINE
import test_college as tc
import test_missions as tm
import test_paquet_a as pa
import test_visite as tv

FINIE = tm.FINIE
SAMIA, KARIM, CHARTIER_A12 = tv.SAMIA, tv.KARIM, pa.CHARTIER
LISE_HALL, SAMIA_HALL = (15, 10), (3, 10)        # les cases de mou-08.txt (perso lise / perso samia)
FLAGS_RETARD = ("retard_pris", "retard_mot", "retard_fini")
FLAGS_PARLER = ("parler_pris", "parler_la", "parler_s1", "parler_s2", "parler_fini")
FLAGS_AUTRES = ("oser_pris", "oser_fini", "cahier_pris", "cahier_fini", "portes_pris", "portes_fini")


def flags(jeu, noms):
    return pa.flags(jeu, noms)


def visite_finie(jeu):
    """La visite (« Derriere la grille » puis « Cinq lieux ») est finie : les drapeaux qu'elle laisse."""
    for n in ("visite_grille_pris", "visite_grille_fini", "visite_lieux_pris", "visite_lieux_fini"):
        tc.fixer(jeu, n)
    # Fusion jalon 4 : Samia propose d'abord « Quatre adultes » (A8, perso_samia.asm), puis « Le mot de retard » : ici A8 est deja finie.
    tc.fixer(jeu, "quatre_fini")


def debut(ident, col=9, ligne=15):
    jeu = pa.debut(ident, col, ligne)
    visite_finie(jeu)
    return jeu


def presents(jeu):
    return jeu.lire("wNbPresents")


def interdit_chrono(v, prefixe):
    plat = [" ".join(b.lignes) for n in tv.TEXTES.par_nom if n.startswith(prefixe) for b in tv.TEXTES.par_nom[n].boites]
    v.verifier(f"{prefixe} : aucun mot de chrono ni de punition",
               [t for t in plat if re.search(r"\bvite\b|d[ée]p[êe]che|chrono|secondes|puni|faute|perdu les points", t, re.I)], [])


# =====================================================================================================================
#  A3 « Le mot de retard » (mission 14) : MOU-06 Samia -> MOU-08 Karim -> MOU-10 Mme Chartier
# =====================================================================================================================
def test_mot_de_retard_parcours_exemplaire_trois_ecrans_trois_adultes(v):
    M = pa.mission("mot_de_retard")
    jeu = debut("MOU_06")
    # 1. Samia, a la grille : « Ce n'est pas grave », elle envoie a la vie scolaire
    j = tv.parler_a(jeu, SAMIA, photos={"boite": 1, "nom_boite": "A3-samia-grille"})
    v.verifier("Samia : le retard n'est pas grave, la vie scolaire d'abord", tv.commence_par(j, "retard_samia_debut"), [])
    v.verifier("la mission est commencee, etape 2 (Karim, guichet), un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    v.verifier("drapeaux : pris leve, rien d'autre", flags(jeu, FLAGS_RETARD), (True, False, False))
    pa.agenda(jeu, "A3-agenda-etape2")
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("Samia, une 2e fois : elle redit ou aller (on ne reste pas bloque)", tv.commence_par(j, "retard_samia_rappel"), [])
    v.verifier("... rien ne change", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
    # 2. Karim, au guichet : le mot
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    j = tv.parler_a(jeu, KARIM, photos={"boite": 2, "nom_boite": "A3-karim-mot"})
    v.verifier("Karim : le mot de retard, la salle A12", tv.commence_par(j, "retard_karim_mot"), [])
    v.verifier("etape 3 (Mme Chartier, A12), deux points, le mot est donne", (pa.etat(jeu, M), jeu.lire("wPointsMission"), flags(jeu, FLAGS_RETARD)),
               (3, 2, (True, True, False)))
    pa.agenda(jeu, "A3-agenda-etape3")
    j = tv.parler_a(jeu, KARIM)
    v.verifier("Karim, une 2e fois : il redit ou aller", tv.commence_par(j, "retard_karim_rappel"), [])
    # 3. Mme Chartier, en A12 : on montre le mot, on s'assoit
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    j = tv.parler_a(jeu, CHARTIER_A12, photos={"boite": 1, "nom_boite": "A3-chartier-mot", "fin_mission": "A3-fin-mission"})
    v.verifier("Mme Chartier : elle voit le mot (SIMPL-B : plus de question), « Tu peux t'asseoir »",
               tv.commence_par(j, "retard_chartier_mot", "retard_chartier_assis", "retard_retenir"), [])
    v.verifier("aucune question dans toute la mission", (j.offres, j.choix), (0, 0))
    v.verifier("fini : niveau 3, quatre points donnes en avancant", (pa.etat(jeu, M), pa.niveau(jeu, M), flags(jeu, FLAGS_RETARD)), (FINIE, 3, (True, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    # 4. apres la mission : chacun redevient ordinaire
    tc.aller_dans(jeu, "MOU_06", 9, 15)
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("apres la mission, Samia est la Samia de la rentree (pas de 2e retard)", tv.commence_par(j, "college_samia_grille"), [])
    v.verifier("... la mission ne recommence pas", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_mot_de_retard_plus_aucune_question_et_rien_n_est_retire(v):
    """SIMPL-B : Samia lance sans offre, Mme Chartier ne pose plus de question (ses trois reponses etaient toutes bonnes)."""
    M = pa.mission("mot_de_retard")
    jeu = debut("MOU_06")
    j1 = tv.parler_a(jeu, SAMIA)
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    j2 = tv.parler_a(jeu, KARIM)
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    j3 = tv.parler_a(jeu, CHARTIER_A12)
    v.verifier("aucune offre, aucun choix de toute la mission", [(j.offres, j.choix) for j in (j1, j2, j3)], [(0, 0)] * 3)
    v.verifier("fini, niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_mot_de_retard_ordre_libre_on_ne_reste_jamais_bloque(v):
    M = pa.mission("mot_de_retard")
    jeu = debut("MOU_06")
    tv.parler_a(jeu, SAMIA)
    # Mme Chartier AVANT Karim : elle dit d'aller a la vie scolaire, sans point ni recul
    tc.aller_dans(jeu, "MOU_10", 9, 15)
    j = tv.parler_a(jeu, CHARTIER_A12)
    v.verifier("Mme Chartier sans mot : elle envoie a la vie scolaire", tv.commence_par(j, "retard_chartier_pas_mot"), [])
    v.verifier("... la mission est la, rien n'a bouge", (pa.etat(jeu, M), jeu.lire("wPointsMission"), flags(jeu, FLAGS_RETARD)), (2, 1, (True, False, False)))
    # Samia apres le mot : un mot gentil, pas de point de plus
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    tv.parler_a(jeu, KARIM)
    tc.aller_dans(jeu, "MOU_06", 9, 15)
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("Samia, une fois le mot donne : « va en A12 »", tv.commence_par(j, "retard_samia_mot"), [])
    v.verifier("... aucun point de plus", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (3, 2))
    jeu.fin()


def test_mot_de_retard_ne_commence_qu_apres_la_visite_et_jamais_pendant_une_autre_mission(v):
    M = pa.mission("mot_de_retard")
    # visite en cours : Samia reste le lieu de la visite
    jeu = pa.debut("MOU_06", 9, 15)
    for n in ("visite_grille_pris", "visite_grille_fini", "visite_lieux_pris"):
        tc.fixer(jeu, n)
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("pendant « Cinq lieux », Samia est celle de la visite", tv.commence_par(j, "visite_samia_apres"), [])
    v.verifier("... « Le mot de retard » n'est pas commencee", (pa.etat(jeu, M), flags(jeu, FLAGS_RETARD)), (0, (False,) * 3))
    jeu.fin()
    # une autre mission est en cours : une seule a la fois, Samia ne propose rien (une partie pour chaque mission, chacune posee a la main)
    for pris in ("portes_pris", "oser_pris", "cahier_pris", "plateau_pris", "parler_pris", "respire_pris", "sac_pris",
                 "sport_pris", "chemin_pris", "coin_pris", "recre_pris"):             # + A6, A7, A11, A12 (fusion jalon 4)
        jeu = debut("MOU_06")
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, SAMIA)
        v.verifier(f"{pris} en cours : Samia est la Samia ordinaire", tv.commence_par(j, "college_samia_grille"), [])
        v.verifier(f"{pris} en cours : le retard n'est pas commence", (pa.etat(jeu, M), flags(jeu, FLAGS_RETARD)), (0, (False,) * 3))
        jeu.fin()


def test_samia_propose_quatre_adultes_puis_le_mot_de_retard_jamais_les_deux(v):
    """Fusion jalon 4 : Samia (MOU-06) porte A8 « Quatre adultes » ET A3 « Le mot de retard » dans UN seul aiguillage (perso_samia.asm).
    Les deux commencent chez elle : A8 d'abord ; A3 seulement quand A8 est finie ; jamais les deux en meme temps."""
    MQ, MR = pa.mission("quatre_adultes"), pa.mission("mot_de_retard")
    jeu = pa.debut("MOU_06", 9, 15)
    for n in ("visite_grille_pris", "visite_grille_fini", "visite_lieux_pris", "visite_lieux_fini"):
        tc.fixer(jeu, n)                                # la visite est finie, rien d'autre
    tv.parler_a(jeu, SAMIA)
    v.verifier("visite finie : Samia commence « Quatre adultes » (pas le retard)", (pa.etat(jeu, MQ) != 0, pa.etat(jeu, MR), flags(jeu, FLAGS_RETARD)),
               (True, 0, (False,) * 3))
    j = tv.parler_a(jeu, SAMIA)
    v.verifier("« Quatre adultes » en cours : Samia redit son objectif (jamais le retard)", (tv.commence_par(j, "quatre_samia_rappel"), pa.etat(jeu, MR)), ([], 0))
    tc.fixer(jeu, "quatre_fini")
    jeu.pb.memory[jeu.adresse("wMissionEtapes") + MQ] = FINIE
    jeu.pb.memory[jeu.adresse("wMissionEnCours")] = tm.AUCUNE
    tv.parler_a(jeu, SAMIA)
    v.verifier("« Quatre adultes » finie : Samia commence « Le mot de retard »", (pa.etat(jeu, MR) != 0, jeu.lire("wMissionEnCours")), (True, MR))
    jeu.fin()


def test_karim_sert_quatre_missions_dans_la_meme_partie(v):
    """Cinq lieux, A3, A2, A9 : le meme Karim, l'aiguillage choisit. Une seule mission a la fois, l'ordre reste libre."""
    MR, MO, MP = pa.mission("mot_de_retard"), pa.mission("oser_demander"), pa.mission("a_qui_parler")
    jeu = debut("MOU_06")
    tv.parler_a(jeu, SAMIA)                             # A3 commence
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    j = tv.parler_a(jeu, KARIM)
    v.verifier("A3 en cours : Karim donne le mot (il ne propose ni Oser demander ni A qui parler)", tv.commence_par(j, "retard_karim_mot"), [])
    v.verifier("... les deux autres ne sont pas commencees", (pa.etat(jeu, MO), pa.etat(jeu, MP)), (0, 0))
    j = tv.parler_a(jeu, KARIM)
    v.verifier("A3 toujours en cours (Mme Chartier n'a pas vu le mot) : Karim redit ou aller", tv.commence_par(j, "retard_karim_rappel"), [])
    tc.fixer(jeu, "retard_fini")
    jeu.pb.memory[jeu.adresse("wMissionEtapes") + MR] = FINIE
    jeu.pb.memory[jeu.adresse("wMissionEnCours")] = tm.AUCUNE
    j = tv.parler_a(jeu, KARIM)
    v.verifier("A3 finie : Karim propose « Oser demander »", tv.commence_par(j, "college_karim_hall", "oser_karim_debut"), [])
    j = tv.parler_a(jeu, KARIM, reponses=[0])
    v.verifier("... elle se joue et finit", (tv.commence_par(j, "oser_karim_question", "oser_karim_bonjour", "oser_karim_chemin", "oser_retenir"), pa.etat(jeu, MO)), ([], FINIE))
    j = tv.parler_a(jeu, KARIM)
    v.verifier("« Oser demander » finie : Karim propose « A qui parler ? »", tv.commence_par(j, "parler_karim_debut", "parler_sit1"), [])
    v.verifier("... elle est commencee, etape 2, Lise et Samia sont la", (pa.etat(jeu, MP), jeu.lire("wMissionEnCours"), flags(jeu, FLAGS_PARLER)),
               (2, MP, (True, True, False, False, False)))
    jeu.fin()


def test_mot_de_retard_pas_d_aiguillage_casse_pour_cahier_oublie(v):
    """Mme Chartier sert maintenant A3 et A4 : « Cahier oublie » doit se jouer comme avant (test_paquet_a joue le detail)."""
    MC = pa.mission("cahier_oublie")
    jeu = debut("MOU_10")
    j = tv.parler_a(jeu, CHARTIER_A12)
    v.verifier("sans le retard : l'accueil d'avant, puis « Sortez le cahier »", tv.commence_par(j, "college_chartier_classe", "cahier_chartier_debut"), [])
    v.verifier("« Cahier oublie » est commencee, etape 2", (pa.etat(jeu, MC), flags(jeu, FLAGS_RETARD)), (2, (False,) * 3))
    jeu.fin()


def test_mot_de_retard_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "retard_", 11)
    interdit_chrono(v, "retard_")
    with open(os.path.join(RACINE, "donnees", "missions", "mot_de_retard.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de retard_pris a retard_fini", ligne[1:], ["retard_pris", "retard_fini"])
    jeu = debut("MOU_06")
    for n in FLAGS_RETARD:
        tc.fixer(jeu, n)
    for n in FLAGS_RETARD:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", flags(jeu, FLAGS_RETARD), (False,) * 3)
    jeu.fin()


# =====================================================================================================================
#  A9 « A qui parler ? » (mission 16) : MOU-08, Karim + Lise + Samia
# =====================================================================================================================
def debut_parler():
    """Le hall, « Oser demander » deja jouee : Karim propose d'abord celle-la (l'ordre de son aiguillage), puis « A qui parler ? »."""
    jeu = debut("MOU_08")
    tc.fixer(jeu, "oser_pris")
    tc.fixer(jeu, "oser_fini")
    tc.fixer(jeu, "college_karim_vu")       # « Oser demander » le pose (Karim s'est presente)
    return jeu


def commencer_parler(jeu, photos=None):
    j = tv.parler_a(jeu, KARIM, photos=photos)
    assert tv.commence_par(j, "parler_karim_debut", "parler_sit1") == []
    return j


def test_a_qui_parler_parcours_exemplaire_trois_adultes_visibles(v):
    M = pa.mission("a_qui_parler")
    jeu = debut_parler()
    v.verifier("avant la mission, Karim est seul dans le hall", presents(jeu), 1)
    j = commencer_parler(jeu, photos={"boite": 1, "nom_boite": "A9-karim-debut"})
    v.verifier("Karim explique, la situation 1 est posee", j.boites[:1] != [], True)
    v.verifier("la mission est commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    v.verifier("Lise et Samia sont arrivees : trois adultes", (presents(jeu), flags(jeu, FLAGS_PARLER)), (3, (True, True, False, False, False)))
    pa.photo(jeu, "A9-hall-trois-adultes")
    pa.agenda(jeu, "A9-agenda-situation-1")
    # situation 1 « je suis perdu » : on choisit Lise
    j = tv.parler_a(jeu, LISE_HALL, photos={"boite": 1, "nom_boite": "A9-lise-perdu"})
    v.verifier("Lise : sa reponse, puis la situation 2", tv.commence_par(j, "parler_lise_s1", "parler_sit2"), [])
    v.verifier("deux points, etape 3 (carnet)", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (3, 2))
    # situation 2 « mon carnet » : Samia
    j = tv.parler_a(jeu, SAMIA_HALL, photos={"boite": 1, "nom_boite": "A9-samia-carnet"})
    v.verifier("Samia : sa reponse, puis la situation 3", tv.commence_par(j, "parler_samia_s2", "parler_sit3"), [])
    v.verifier("trois points, etape 4 (coin calme)", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (4, 3))
    pa.agenda(jeu, "A9-agenda-situation-3")
    # situation 3 « un endroit calme » : Karim, qui reste la
    j = tv.parler_a(jeu, KARIM, photos={"boite": 1, "nom_boite": "A9-karim-calme", "fin_mission": "A9-fin-mission"})
    v.verifier("Karim : sa reponse, puis la fin", tv.commence_par(j, "parler_karim_s3", "parler_fin"), [])
    v.verifier("fini : niveau 3, quatre points", (pa.etat(jeu, M), pa.niveau(jeu, M), flags(jeu, FLAGS_PARLER)), (FINIE, 3, (True, False, True, True, True)))
    v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("Lise et Samia sont reparties : Karim est seul", presents(jeu), 1)
    tc.fixer(jeu, "karate_fini")          # M2 : Karim proposerait ensuite le karate (test_karate.py)
    tc.fixer(jeu, "plan_fini")            # 25 nov. 2026 : et le plan du hall (test_episode9.py)
    j = tv.parler_a(jeu, KARIM)
    v.verifier("apres la mission, Karim est le Karim ordinaire", tv.commence_par(j, "college_karim_numeros"), [])
    jeu.fin()


def test_a_qui_parler_chaque_adulte_repond_a_chaque_situation(v):
    """Les neuf reponses : un adulte (Karim, Lise ou Samia) repond aux trois situations, toutes bonnes, aucun point retire."""
    M = pa.mission("a_qui_parler")
    adultes = (("karim", KARIM), ("lise", LISE_HALL), ("samia", SAMIA_HALL))
    for nom, case in adultes:
        jeu = debut_parler()
        commencer_parler(jeu)
        for s, suite in ((1, "parler_sit2"), (2, "parler_sit3"), (3, "parler_fin")):
            j = tv.parler_a(jeu, case)
            v.verifier(f"{nom}, situation {s} : sa reponse, puis la suite", tv.commence_par(j, f"parler_{nom}_s{s}", suite), [])
        v.verifier(f"{nom} seul suffit : fini, niveau 3", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
        jeu.fin()


def test_a_qui_parler_ne_commence_pas_pendant_une_autre_mission(v):
    M = pa.mission("a_qui_parler")
    for pris in ("portes_pris", "cahier_pris", "plateau_pris", "respire_pris", "sac_pris", "retard_pris",
                 "sport_pris", "chemin_pris", "coin_pris", "recre_pris"):             # + A6, A7, A11, A12 (fusion jalon 4)
        jeu = debut_parler()
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, KARIM)
        if pris == "retard_pris":
            v.verifier("A3 en cours : Karim donne le mot", tv.commence_par(j, "retard_karim_mot"), [])
        else:
            v.verifier(f"{pris} en cours : Karim est ordinaire", tv.commence_par(j, "college_karim_numeros"), [])
        v.verifier(f"{pris} en cours : A qui parler ? ne commence pas, personne de plus dans le hall", (pa.etat(jeu, M), presents(jeu), flags(jeu, FLAGS_PARLER)),
                   (0, 1, (False,) * 5))
        jeu.fin()


def test_a_qui_parler_lise_et_mme_chartier_n_existent_pas_avant_la_mission(v):
    jeu = debut("MOU_08")
    v.verifier("le hall d'une partie neuve : Karim seul", presents(jeu), 1)
    jeu.fin()


def test_a_qui_parler_les_textes_et_la_plage(v):
    pa.verifier_textes(v, "parler_", 14)
    interdit_chrono(v, "parler_")
    with open(os.path.join(RACINE, "donnees", "missions", "a_qui_parler.txt"), encoding="utf-8") as f:
        ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
    v.verifier("la plage va de parler_pris a parler_fini", ligne[1:], ["parler_pris", "parler_fini"])
    jeu = debut("MOU_08")
    for n in FLAGS_PARLER:
        tc.fixer(jeu, n)
    for n in FLAGS_PARLER:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", flags(jeu, FLAGS_PARLER), (False,) * 5)
    jeu.fin()


# =====================================================================================================================
#  Les fichiers : numeros reserves, ecrans, lignes cles des aiguillages
# =====================================================================================================================
def lire(*chemin):
    with open(os.path.join(RACINE, *chemin), encoding="utf-8") as f:
        return f.read()


def test_les_numeros_sont_ceux_reserves_et_les_ecrans_nomment_les_aiguillages(v):
    reserve = re.search(r"\|\s*(\d+) à (\d+)\s*\|\s*Paquet A du réservoir", lire(".claude", "skills", "chantier-parallele", "ressources-partagees.md"))
    bas, haut = int(reserve.group(1)), int(reserve.group(2))
    v.verifier("A3 et A9 ont un numero du paquet A (reserve)", [bas <= pa.mission(n) <= haut for n in ("mot_de_retard", "a_qui_parler")], [True, True])
    v.verifier("... et deux numeros differents entre eux et des autres du paquet",
               len({pa.mission(n) for n in ("les_trois_portes", "oser_demander", "mot_de_retard", "cahier_oublie", "a_qui_parler", "premier_plateau")}), 6)
    v.verifier("Samia : l'ecran nomme son aiguillage", "perso samia 13 10 regard=gauche script=SamiaAiguillage" in lire("donnees", "ecrans", "mou-06.txt"), True)
    v.verifier("Mme Chartier : l'ecran nomme son aiguillage", "script=ChartierAiguillage" in lire("donnees", "ecrans", "mou-10.txt"), True)
    hall = lire("donnees", "ecrans", "mou-08.txt")
    v.verifier("le hall : Karim, Lise et Samia (les deux dernieres par presence=parler_la)",
               ("script=KarimAiguillage" in hall, "presence=parler_la script=ParlerLise" in hall, "presence=parler_la script=ParlerSamia" in hall), (True, True, True))
    persos = [l for l in hall.splitlines() if l.startswith("perso ")]
    v.verifier("le hall n'a pas plus de 4 personnages", len(persos) <= 4, True)


def test_les_aiguillages_gardent_leurs_lignes_cles(v):
    """Les lignes sans lesquelles A3 / A9 ne se joueraient pas (le controle « on retire la ligne, le test echoue » a ete fait a la main)."""
    def code(fichier):
        return [re.sub(r";.*", "", l).strip() for l in lire("donnees", "scripts", fichier).splitlines()]
    karim, samia, chartier = code("perso_karim.asm"), code("perso_samia.asm"), code("perso_chartier.asm")
    v.verifier("Karim : aiguiller A3", "aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardKarim" in karim, True)
    v.verifier("Karim : aiguiller et proposer A9 (SIMPL-B : il lance sans question, `proposer_reporte`)",
               ("aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_ParlerKarim" in karim,
                any(l.startswith("proposer_reporte DR_PARLER_PRIS, DR_PARLER_FINI, DR_PARLER_PLUS_TARD, Script_ParlerKarim") for l in karim)), (True, True))
    v.verifier("Samia : aiguiller et proposer A3 (SIMPL-B : `proposer_reporte`, sans question)",
               ("aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardSamia" in samia,
                any(l.startswith("proposer_reporte DR_RETARD_PRIS, DR_RETARD_FINI, DR_RETARD_PLUS_TARD, Script_RetardSamia") for l in samia)), (True, True))
    v.verifier("Mme Chartier : aiguiller A3", "aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardChartier" in chartier, True)
    v.verifier("A9 : Karim leve la presence de Lise et de Samia", "poser DR_PARLER_LA" in code("a_qui_parler.asm"), True)
    for fichier in ("mot_de_retard.asm", "a_qui_parler.asm"):
        autres = [l for l in code(fichier) if "aller Script_" in l and not re.search(r"Script_(Parler|Retard)", l)]
        v.verifier(f"{fichier} : ne parle d'aucune mission des autres", autres, [])
        v.verifier(f"{fichier} : ne commence pas d'autre mission que la sienne",
                   [l for l in code(fichier) if l.startswith("mission ") and not re.search(r"M_(MOT_DE_RETARD|A_QUI_PARLER)", l)], [])
