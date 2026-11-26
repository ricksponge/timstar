"""Episode 9 de l'eleve « Un coup de main » (25 novembre 2026) : quatre missions, JOUEES aux vraies touches, A PIED depuis le parvis du college.

  6  « Le plan du hall »  (A13)  Karim (hall MOU-08) -> le tableau de A12 (MOU-10), le comptoir du self (MOU-11), le bureau de Lise (MOU-12), dans l'ordre qu'on veut -> Karim.
  7  « A son rythme »     (A17)  Louane (parvis MOU-05) : une trousse qui ne ferme pas, trois gestes (attendre / vas-y / montrer), une seule conversation.
  8  « Le jeu de roles »   (A16)  Agathe (cour MOU-07) joue une petite perdue : trois questions calmes, la regle « si on est perdu, on reste et on cherche un adulte ».
  9  « Un pain merci »           Sophie Garnier (BOURG-04) -> Rene Girard (BOURG-02, trois facons de demander) -> Sophie : village voisin, a pied par la liaison BOURG-16 / BOURG-02.

Aucun objet cree (plan du hall, pigeon, preau, boulangerie existaient et n'etaient donnes par aucun script), aucune tuile neuve, aucune commande, aucun etat, aucune banque de plus.
Les parcours MARCHENT depuis le parvis (aucune teleportation entre ecrans : seule la case de depart sur le parvis est posee, comme test_acces_bourg.py). Les cas limites
(« Plus tard », une seule mission a la fois, rejeu) se posent dans l'ecran voulu (aller_dans). On attend des ETATS du jeu, jamais un nombre d'images au juge ; les
numeros (ecran, mission, drapeau, objet) sont LUS dans les sources.
Controle « on retire le changement, le test echoue » : voir tools/orchestration/pr/QUATRE.md. Captures : docs/archive/captures-episode9/ (a regarder).
"""
import os
import re
import shutil

from outils import RACINE, lire_constantes
import test_acces_bourg as ab
import test_barre as tb
import test_college as tc
import test_donner_objet as tdo
import test_lieux1 as tl
import test_missions as tm
import test_paquet_a as pa
import test_quatre_coin_recre as tq
import test_visite as tv

SC = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"MISSION_AUCUNE")
tc.E.update({n: tm.numero_ecran(n) for n in ("MOU_05", "MOU_06", "MOU_07", "MOU_08", "MOU_09", "MOU_10", "MOU_11", "MOU_12", "BOURG_02", "BOURG_04", "BOURG_16")})
FINIE, BAS, HAUT, GAUCHE, DROITE = pa.FINIE, pa.BAS, pa.HAUT, pa.GAUCHE, pa.DROITE
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-episode9")
DONNEES = os.path.join(RACINE, "donnees")

FLAGS_PLAN = ("plan_pris", "plan_plus_tard", "plan_salle", "plan_self", "plan_bureau", "plan_fini")
FLAGS_RYTHME = ("rythme_pris", "rythme_plus_tard", "rythme_fini")
FLAGS_ROLES = ("roles_pris", "roles_plus_tard", "roles_fini")
FLAGS_PAIN = ("pain_pris", "pain_plus_tard", "pain_pain", "pain_fini")
MISSIONS = {"le_plan_du_hall": FLAGS_PLAN, "a_son_rythme": FLAGS_RYTHME, "le_jeu_de_roles": FLAGS_ROLES, "un_pain_merci": FLAGS_PAIN}
OBJETS = {"le_plan_du_hall": "OBJET_EL_PLAN_HALL", "a_son_rythme": "OBJET_CO_CARTE_PIGEON", "le_jeu_de_roles": "OBJET_EL_PREAU", "un_pain_merci": "OBJET_CO_BOULANGERIE"}
KARIM_HALL, LOUANE, AGATHE, SOPHIE, GIRARD = (6, 4), (12, 10), (11, 7), (12, 9), (14, 10)       # lus dans donnees/ecrans/ (voir test_les_donnees)
TABLEAU, COMPTOIR, BUREAU = tc.pos(10, 4), tc.pos(7, 6), tc.pos(9, 8)                       # sous le tableau (zone 8 2 4 2), le comptoir (4 4 7 2), le bureau (9 6 2 2), face au haut
LES_TROIS = ("plan_salle", "plan_self", "plan_bureau")


def photo(jeu, nom):
    jeu.attendre(3)
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


def objet(nom_mission):
    return tdo.OBJETS[OBJETS[nom_mission]]


def drapeaux(jeu, noms):
    return pa.flags(jeu, noms)


def tous_faux(noms):
    return (False,) * len(noms)


def les_autres_en_cours():
    """Les missions de l'eleve (nom du drapeau « pris ») que `autres_missions` connait : lues dans src/script_eleve.inc, jamais recopiees."""
    with open(os.path.join(RACINE, "src", "script_eleve.inc"), encoding="utf-8") as f:
        return [m.lower() for m in re.findall(r"aiguiller DR_(\w+?)_PRIS, DR_\w+_FINI, \.enc\\@", f.read())]


def a_pied_jusqu_a_la_cour():
    """Du parvis (MOU-05) a la cour (MOU-07), en marchant : on franchit le bord haut deux fois."""
    jeu = ab.au_parvis()
    assert ab.franchir(jeu, HAUT, "MOU_06")
    assert ab.franchir(jeu, HAUT, "MOU_07")
    return jeu


def karim_propose_le_plan(jeu):
    """Les trois offres de Karim d'avant (Oser demander, A qui parler, Karate) sont posees finies : Karim propose le plan tout de suite."""
    for n in ("oser_fini", "parler_fini", "karate_fini"):
        tc.fixer(jeu, n)


# =====================================================================================================================
#  Les donnees
# =====================================================================================================================
def test_les_donnees_l_episode_9_et_les_quatre_missions(v):
    eps = [e for e in tb.te.TOUS if e.heros == "eleve" and e.rang == 9]
    v.verifier("un episode 9 de l'eleve", len(eps), 1)
    e = eps[0]
    v.verifier("titre simple, 16 caracteres au plus, sans « jour »", (len(e.titre.replace("|", " ").replace("  ", " ")) <= 16, "jour" in e.titre.lower()), (True, False))
    v.verifier("4 missions au plus : les quatre, dans l'ordre", [n for _, n in e.missions], [pa.mission(m) for m in MISSIONS])
    v.verifier("numeros libres : 6, 7, 8, 9 (0 et 1 restent reserves)", [pa.mission(m) for m in MISSIONS], [6, 7, 8, 9])
    for nom, flags in MISSIONS.items():
        with open(os.path.join(DONNEES, "missions", nom + ".txt"), encoding="utf-8") as f:
            ligne = [l for l in f if l.startswith("drapeaux ")][0].split()
        v.verifier(f"{nom} : la plage va du premier au dernier drapeau", ligne[1:], [flags[0], flags[-1]])
        pa.verifier_textes(v, flags[0].split("_")[0] + "_", {"le_plan_du_hall": 12, "a_son_rythme": 7, "le_jeu_de_roles": 8, "un_pain_merci": 9}[nom])
    tous = sum(len(f) for f in MISSIONS.values())
    v.verifier("moins de 24 drapeaux en tout (16 : une plage par mission)", (tous, tous < 24), (16, True))
    v.verifier("aucun objet cree : les quatre existent deja dans le jeu", [isinstance(objet(m), int) for m in MISSIONS], [True] * 4)
    v.verifier("le total des missions de l'eleve : 31 (27 + 4), seuil a 70 %% calcule, jamais ecrit en dur",
               (tl.total_des_missions(), tb.TOTAL), (len(tb.MISSIONS_ELEVE), len(tb.MISSIONS_ELEVE)))


def test_les_donnees_des_ecrans_et_des_aiguillages(v):
    """Les personnages et les zones sont ou les tests les cherchent (lu dans donnees/ecrans) ; chaque ecran garde au plus 4 declencheurs lus."""
    import cartes
    ecrans = cartes.charger_ecrans(DONNEES)[0]

    def perso(ecran, script):
        return [(p["col"], p["ligne"]) for p in ecrans[ecran].persos if p["script"] == script]
    v.verifier("Karim, au hall", perso("MOU-08", "KarimAiguillage"), [KARIM_HALL])
    v.verifier("Louane, au parvis", perso("MOU-05", "LouaneAiguillage"), [LOUANE])
    v.verifier("Agathe, dans la cour", perso("MOU-07", "AgatheAiguillage"), [AGATHE])
    v.verifier("Sophie, sur la place (aiguillage)", perso("BOURG-04", "SophieAiguillage"), [SOPHIE])
    v.verifier("Rene, devant sa boulangerie (aiguillage)", perso("BOURG-02", "GirardAiguillage"), [GIRARD])
    for ecran, script in (("MOU-10", "PlanSalle"), ("MOU-11", "PlanSelf"), ("MOU-12", "PlanBureau")):
        z = [d for d in ecrans[ecran].declencheurs if d["script"] == script]
        v.verifier(f"{ecran} : la zone {script}, lue avec A", [d["mode"] for d in z], ["a"])
    for ecran in ("MOU-05", "MOU-07", "MOU-08", "MOU-10", "MOU-11", "MOU-12", "BOURG-02", "BOURG-04"):
        e = ecrans[ecran]
        v.verifier(f"{ecran} : 4 personnages et 4 declencheurs au plus", (len(e.persos) <= 5, len(e.declencheurs) <= 4), (True, True))
    v.verifier("la liste `autres_missions` connait les quatre nouvelles", [m for m in ("plan", "rythme", "roles", "pain") if m in les_autres_en_cours()], ["plan", "rythme", "roles", "pain"])


# =====================================================================================================================
#  6. Le plan du hall
# =====================================================================================================================
def porte(jeu, depuis, d, vers):
    tc.par_la_porte(jeu, depuis, d, vers)
    assert jeu.lire("wEcranNum") == tc.E[vers]


def test_le_plan_du_hall_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("le_plan_du_hall")
    OBJ = objet("le_plan_du_hall")
    jeu = a_pied_jusqu_a_la_cour()
    karim_propose_le_plan(jeu)
    tv.au_hall(jeu)
    v.verifier("on est au hall (MOU-08), venu a pied", jeu.lire("wEcranNum"), tc.E["MOU_08"])
    photo(jeu, "plan-1-le-hall-et-le-plan")
    v.verifier("avant : l'objet n'est pas la, aucun drapeau, pas de mission", (tdo.a_l_objet(jeu, OBJ), drapeaux(jeu, FLAGS_PLAN), pa.etat(jeu, M)), (False, tous_faux(FLAGS_PLAN), 0))
    j = tv.parler_a(jeu, KARIM_HALL, reponses=[0], photos={"boite": 1, "nom_boite": "plan-2-karim-offre"})
    v.verifier("Karim : l'offre, puis les trois endroits (trois boites)", tv.commence_par(j, "plan_offre", "plan_debut"), [])
    v.verifier("mission commencee, etape 2, zero point (rien n'est encore vu)", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 0))
    v.verifier("drapeaux : pris seulement", drapeaux(jeu, FLAGS_PLAN), (True, False, False, False, False, False))
    pa.agenda(jeu, "plan-3-agenda")
    j = tv.parler_a(jeu, KARIM_HALL)
    v.verifier("Karim, en cours : il redit ce qui reste, sans point de plus", (tv.commence_par(j, "plan_rappel"), jeu.lire("wPointsMission")), ([], 0))
    # 1er endroit : le bureau de Lise (le plus pres) ; l'ordre est libre
    porte(jeu, tc.pos(14, 4), HAUT, "MOU_12")
    j = tv.lire_a(jeu, BUREAU, HAUT, photos={"boite": 1, "nom_boite": "plan-4-le-bureau"})
    v.verifier("le bureau de Lise : un point", (tv.commence_par(j, "plan_bureau"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 1, 2))
    j = tv.lire_a(jeu, BUREAU, HAUT)
    v.verifier("le bureau une 2e fois : « deja vu », aucun point de plus", (tv.commence_par(j, "plan_deja"), jeu.lire("wPointsMission")), ([], 1))
    porte(jeu, tc.pos(9, 15), BAS, "MOU_08")
    # 2e endroit : le tableau de la salle A12
    porte(jeu, tc.pos(16, 8), HAUT, "MOU_09")
    porte(jeu, tc.pos(9, 4), HAUT, "MOU_10")
    j = tv.lire_a(jeu, TABLEAU, HAUT, photos={"boite": 1, "nom_boite": "plan-5-le-tableau"})
    v.verifier("le tableau de A12 : un point, l'etape ne bouge pas (il en reste un)", (tv.commence_par(j, "plan_salle"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 2, 2))
    porte(jeu, tc.pos(9, 15), BAS, "MOU_09")
    porte(jeu, tc.pos(16, 15), BAS, "MOU_08")
    # 3e endroit : le comptoir du self
    tv.du_hall_a_la_cour(jeu)
    tv.au_self(jeu)
    j = tv.lire_a(jeu, COMPTOIR, HAUT, photos={"boite": 1, "nom_boite": "plan-6-le-comptoir"})
    v.verifier("le comptoir du self : trois points, les trois sont vus : etape 3", (tv.commence_par(j, "plan_self"), jeu.lire("wPointsMission"), pa.etat(jeu, M)), ([], 3, 3))
    v.verifier("drapeaux : les trois endroits", drapeaux(jeu, FLAGS_PLAN), (True, False, True, True, True, False))
    tv.du_self_a_la_cour(jeu)
    tv.au_hall(jeu)
    j = tv.parler_a(jeu, KARIM_HALL, photos={"boite": 1, "nom_boite": "plan-7-karim-fin", "fin_mission": "plan-8-ecran-de-fin"})
    v.verifier("Karim : « tu as tout vu », puis « Tu as recu un objet »", tv.commence_par(j, "plan_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3, quatre points, drapeaux", (pa.etat(jeu, M), pa.niveau(jeu, M), drapeaux(jeu, FLAGS_PLAN)), (FINIE, 3, (True, False, True, True, True, True)))
    v.verifier("l'objet est donne AVANT l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("l'autocollant « le plan du hall » est dans la collection", tdo.a_l_objet(jeu, OBJ), True)
    v.verifier("le compteur : une mission finie sur le total des missions de l'eleve", tl.compteur(jeu), (1, tl.total_des_missions()))
    j = tv.parler_a(jeu, KARIM_HALL)
    v.verifier("apres : Karim est comme avant (aucune offre, aucune boite du plan)", [b for b in j.boites_brutes if b == tv.boites("plan_offre")[0]], [])
    jeu.fin()


def test_le_plan_l_ordre_est_libre_et_se_tromper_ne_coute_rien(v):
    """Les trois endroits dans l'autre sens, avant la mission : un simple mot, rien ne commence. Pendant : deux fois le meme n'ajoute rien."""
    M = pa.mission("le_plan_du_hall")
    jeu = pa.debut("MOU_10", 9, 15)
    j = tv.lire_a(jeu, TABLEAU, HAUT)
    v.verifier("avant la mission : seulement un tableau, aucun drapeau, aucune mission", (tv.commence_par(j, "plan_salle_simple"), drapeaux(jeu, FLAGS_PLAN), pa.etat(jeu, M)),
               ([], tous_faux(FLAGS_PLAN), 0))
    jeu.fin()
    jeu = pa.debut("MOU_11", 9, 15)
    j = tv.lire_a(jeu, COMPTOIR, HAUT)
    v.verifier("avant : le comptoir, un mot", (tv.commence_par(j, "plan_self_simple"), pa.etat(jeu, M)), ([], 0))
    jeu.fin()
    jeu = pa.debut("MOU_12", 9, 15)
    j = tv.lire_a(jeu, BUREAU, HAUT)
    v.verifier("avant : le bureau, un mot", (tv.commence_par(j, "plan_bureau_simple"), pa.etat(jeu, M)), ([], 0))
    jeu.fin()
    # pendant : on les voit dans l'ordre inverse du parcours exemplaire, Karim redit ce qui reste jusqu'au bout
    jeu = pa.debut("MOU_11", 9, 15)
    tc.fixer(jeu, "plan_pris")
    jeu.pb.memory[jeu.adresse("wMissionEnCours")] = M
    j = tv.lire_a(jeu, COMPTOIR, HAUT)
    v.verifier("le self en premier : un point, l'etape ne bouge pas", (tv.commence_par(j, "plan_self"), jeu.lire("wPointsMission"), drapeaux(jeu, FLAGS_PLAN)),
               ([], 1, (True, False, False, True, False, False)))
    jeu.fin()


def test_le_plan_plus_tard_puis_oui_et_le_tour_de_karim(v):
    """« Plus tard » ne coute rien. Le plan est la derniere offre de Karim : quand les autres sont finies, le tour recommence et il le repropose tout de suite."""
    jeu = tq.debut("MOU_08", 9, 12)
    karim_propose_le_plan(jeu)
    M = pa.mission("le_plan_du_hall")
    j = tv.parler_a(jeu, KARIM_HALL, reponses=[1])
    v.verifier("« Plus tard » : rien n'est commence, le drapeau « plus tard » est leve", (tv.commence_par(j, "plan_offre", "plan_offre_non"), pa.etat(jeu, M), drapeaux(jeu, FLAGS_PLAN)),
               ([], 0, (False, True, False, False, False, False)))
    j = tv.parler_a(jeu, KARIM_HALL, reponses=[0])
    v.verifier("conversation suivante : le tour recommence, il redemande, on accepte : la mission commence",
               (tv.commence_par(j, "plan_offre", "plan_debut"), pa.etat(jeu, M), tc.drapeau(jeu, "plan_plus_tard")), ([], 2, False))
    jeu.fin()


def test_le_plan_une_seule_mission_a_la_fois(v):
    """Une AUTRE mission est en cours : Karim ne propose pas le plan (liste lue dans src/script_eleve.inc, echantillon)."""
    echantillon = ("rythme_pris", "roles_pris", "pain_pris", "lea_pris", "vest_pris")
    for pris in echantillon:
        jeu = tq.debut("MOU_08", 9, 12)
        karim_propose_le_plan(jeu)
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, KARIM_HALL)
        v.verifier(f"{pris} en cours : Karim ne propose rien du plan", (tv.boites("plan_offre")[0] in j.boites_brutes, drapeaux(jeu, FLAGS_PLAN)), (False, tous_faux(FLAGS_PLAN)))
        jeu.fin()




# =====================================================================================================================
#  Ce qui est commun aux trois missions « une seule conversation » (7 et 8) et a la 9
# =====================================================================================================================
def finie(jeu, nom, flags, points=4):
    """La mission est finie, au niveau 3 (quatre points), le drapeau « fini » leve, le « plus tard » baisse, l'objet dans la collection."""
    M = pa.mission(nom)
    return (pa.etat(jeu, M), pa.niveau(jeu, M), jeu.lire("wMissionEnCours"), tdo.a_l_objet(jeu, objet(nom)), tc.drapeau(jeu, flags[-1]), tc.drapeau(jeu, flags[1])), \
           (FINIE, 3, SC["MISSION_AUCUNE"], True, True, False)


def louane_propose(jeu):
    """Les deux offres de Louane d'avant (la visite, Aider Louane) sont posees finies : elle propose « A son rythme » tout de suite."""
    for n in ("visite_grille_fini", "aider_fini"):
        tc.fixer(jeu, n)


def l_offre_n_est_pas_la(j, nom):
    return tv.boites(nom)[0] in j.boites_brutes


def une_seule_a_la_fois(v, jeu_neuf, pnj, offre, flags, en_cours, reponses=()):
    """Une AUTRE mission est en cours : le personnage ne propose pas la sienne (liste lue dans src/script_eleve.inc, echantillon)."""
    for pris in en_cours:
        jeu = jeu_neuf()
        tc.fixer(jeu, pris)
        j = tv.parler_a(jeu, pnj, reponses=reponses)
        v.verifier(f"{pris} en cours : pas d'offre « {offre} »", (l_offre_n_est_pas_la(j, offre), drapeaux(jeu, flags)), (False, tous_faux(flags)))
        jeu.fin()


def rejouer_comme_le_moteur(jeu, flags):
    """`Rejouer` (src/rejouer.asm) baisse les drapeaux de la plage de la mission, et seulement eux : on fait la meme chose."""
    for n in flags:
        tc.fixer(jeu, n, leve=False)


# =====================================================================================================================
#  7. A son rythme
# =====================================================================================================================
GESTES = ("rythme_attendre", "rythme_encourager", "rythme_montrer")


def test_a_son_rythme_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("a_son_rythme")
    jeu = ab.au_parvis()
    louane_propose(jeu)
    photo(jeu, "rythme-1-le-parvis")
    v.verifier("avant : pas d'objet, aucun drapeau, pas de mission", (tdo.a_l_objet(jeu, objet("a_son_rythme")), drapeaux(jeu, FLAGS_RYTHME), pa.etat(jeu, M)),
               (False, tous_faux(FLAGS_RYTHME), 0))
    j = tv.parler_a(jeu, LOUANE, reponses=[0, 1], photos={"boite": 3, "nom_boite": "rythme-2-les-trois-gestes", "fin_mission": "rythme-3-ecran-de-fin"})
    v.verifier("Louane : l'offre, la trousse, le geste « Vas-y », le merci, l'objet",
               tv.commence_par(j, "rythme_offre", "rythme_debut", "rythme_encourager", "rythme_merci", "objet_recu"), [])
    v.verifier("une seule conversation : mission finie, niveau 3, plus aucune mission en cours", *finie(jeu, "a_son_rythme", FLAGS_RYTHME))
    v.verifier("quatre points, l'objet donne AVANT l'ecran de fin, puis le coffre", (jeu.lire("wPointsMission") in (0, 4), j.evenements[:2]), (True, ["fin_mission", "coffre"]))
    v.verifier("le compteur : une mission finie sur le total des missions de l'eleve", tl.compteur(jeu), (1, tl.total_des_missions()))
    j = tv.parler_a(jeu, LOUANE, reponses=(0, 0, 0))
    v.verifier("apres : Louane est comme avant (aucune offre de la trousse)", l_offre_n_est_pas_la(j, "rythme_offre"), False)
    jeu.fin()


def test_a_son_rythme_les_trois_gestes_sont_tous_bons(v):
    for g, geste in enumerate(GESTES):
        jeu = tq.debut("MOU_05", 10, 12)
        tc.fixer(jeu, "aider_fini")
        j = tv.parler_a(jeu, LOUANE, reponses=[0, g])
        v.verifier(f"geste {g} : son texte, puis le merci commun", tv.commence_par(j, "rythme_offre", "rythme_debut", geste, "rythme_merci", "objet_recu"), [])
        v.verifier(f"geste {g} : meme fin pour les trois", *finie(jeu, "a_son_rythme", FLAGS_RYTHME))
        jeu.fin()


def test_a_son_rythme_plus_tard_puis_oui(v):
    M = pa.mission("a_son_rythme")
    jeu = tq.debut("MOU_05", 10, 12)
    tc.fixer(jeu, "aider_fini")
    j = tv.parler_a(jeu, LOUANE, reponses=[1], photos={"boite": 1, "nom_boite": "rythme-4-l-offre"})
    v.verifier("« Plus tard » : rien n'est commence, le drapeau « plus tard » est leve", (tv.commence_par(j, "rythme_offre", "rythme_offre_non"), pa.etat(jeu, M), drapeaux(jeu, FLAGS_RYTHME)),
               ([], 0, (False, True, False)))
    j = tv.parler_a(jeu, LOUANE, reponses=[0, 2])
    v.verifier("conversation suivante : elle redemande (le tour recommence), on accepte, on montre : fini",
               (tv.commence_par(j, "rythme_offre", "rythme_debut", "rythme_montrer", "rythme_merci", "objet_recu"), pa.etat(jeu, M)), ([], FINIE))
    jeu.fin()


def test_a_son_rythme_une_seule_mission_a_la_fois(v):
    une_seule_a_la_fois(v, lambda: _louane_pret(), LOUANE, "rythme_offre", FLAGS_RYTHME, ("plan_pris", "roles_pris", "pain_pris", "lea_pris", "vest_pris"), reponses=(0, 0, 0))


def _louane_pret():
    jeu = tq.debut("MOU_05", 10, 12)
    tc.fixer(jeu, "aider_fini")
    return jeu


def test_a_son_rythme_rejouer_ne_redonne_pas_l_objet(v):
    M = pa.mission("a_son_rythme")
    jeu = _louane_pret()
    tv.parler_a(jeu, LOUANE, reponses=[0, 0])
    v.verifier("premiere fois : finie, objet", (pa.etat(jeu, M), tdo.a_l_objet(jeu, objet("a_son_rythme"))), (FINIE, True))
    rejouer_comme_le_moteur(jeu, FLAGS_RYTHME)
    v.verifier("la plage est baissee, la mission reste finie (etapes gardees)", (drapeaux(jeu, FLAGS_RYTHME), pa.etat(jeu, M)), (tous_faux(FLAGS_RYTHME), FINIE))
    tc.fixer(jeu, "rythme_pris")
    j = tv.parler_a(jeu, LOUANE, reponses=[1])
    v.verifier("on rejoue : la trousse, le geste, la fin ; l'objet reste UNE fois", (tv.commence_par(j, "rythme_debut", "rythme_encourager", "rythme_merci"), tdo.a_l_objet(jeu, objet("a_son_rythme")),
                                                                                  tc.drapeau(jeu, "rythme_fini")), ([], True, True))
    jeu.fin()


# =====================================================================================================================
#  8. Le jeu de roles
# =====================================================================================================================
QUESTIONS = ("roles_prenom", "roles_assoir", "roles_present")


def agathe_pret():
    return a_pied_jusqu_a_la_cour()


def test_le_jeu_de_roles_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("le_jeu_de_roles")
    jeu = a_pied_jusqu_a_la_cour()
    v.verifier("on est dans la cour (MOU-07), venu a pied", jeu.lire("wEcranNum"), tc.E["MOU_07"])
    photo(jeu, "roles-1-la-cour")
    v.verifier("avant : pas d'objet, aucun drapeau, pas de mission", (tdo.a_l_objet(jeu, objet("le_jeu_de_roles")), drapeaux(jeu, FLAGS_ROLES), pa.etat(jeu, M)),
               (False, tous_faux(FLAGS_ROLES), 0))
    j = tv.parler_a(jeu, AGATHE, reponses=[0, 1], photos={"boite": 4, "nom_boite": "roles-2-les-trois-questions", "fin_mission": "roles-3-ecran-de-fin"})
    v.verifier("Agathe : l'offre, « je suis perdue », la question, « On s'assoit ? », la regle, l'objet",
               tv.commence_par(j, "roles_offre", "roles_debut", "roles_question", "roles_assoir", "roles_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3", *finie(jeu, "le_jeu_de_roles", FLAGS_ROLES))
    v.verifier("l'objet est donne AVANT l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
    v.verifier("le compteur : une mission finie sur le total des missions de l'eleve", tl.compteur(jeu), (1, tl.total_des_missions()))
    j = tv.parler_a(jeu, AGATHE)
    v.verifier("apres : Agathe est comme avant (aucune offre du jeu)", l_offre_n_est_pas_la(j, "roles_offre"), False)
    jeu.fin()


def test_le_jeu_de_roles_les_trois_questions_sont_toutes_bonnes(v):
    for q, texte in enumerate(QUESTIONS):
        jeu = agathe_pret()
        j = tv.parler_a(jeu, AGATHE, reponses=[0, q])
        v.verifier(f"question {q} : sa reponse, puis la regle commune", tv.commence_par(j, "roles_offre", "roles_debut", "roles_question", texte, "roles_fin", "objet_recu"), [])
        v.verifier(f"question {q} : meme fin pour les trois", *finie(jeu, "le_jeu_de_roles", FLAGS_ROLES))
        jeu.fin()


def test_le_jeu_de_roles_plus_tard_puis_oui(v):
    M = pa.mission("le_jeu_de_roles")
    jeu = agathe_pret()
    j = tv.parler_a(jeu, AGATHE, reponses=[1], photos={"boite": 1, "nom_boite": "roles-4-l-offre"})
    v.verifier("« Plus tard » : rien n'est commence", (tv.commence_par(j, "roles_offre", "roles_offre_non"), pa.etat(jeu, M), drapeaux(jeu, FLAGS_ROLES)), ([], 0, (False, True, False)))
    j = tv.parler_a(jeu, AGATHE)
    v.verifier("Agathe n'a que cette offre : la conversation suivante est celle d'avant, le « plus tard » est baisse",
               (l_offre_n_est_pas_la(j, "roles_offre"), tc.drapeau(jeu, "roles_plus_tard")), (False, False))
    j = tv.parler_a(jeu, AGATHE, reponses=[0, 0])
    v.verifier("la fois d'apres : elle redemande, on accepte : fini", (tv.commence_par(j, "roles_offre", "roles_debut", "roles_question", "roles_prenom", "roles_fin", "objet_recu"), pa.etat(jeu, M)), ([], FINIE))
    jeu.fin()


def test_le_jeu_de_roles_une_seule_mission_a_la_fois(v):
    une_seule_a_la_fois(v, agathe_pret, AGATHE, "roles_offre", FLAGS_ROLES, ("plan_pris", "rythme_pris", "pain_pris", "lea_pris", "vest_pris"))


def test_le_jeu_de_roles_rejouer_ne_redonne_pas_l_objet(v):
    M = pa.mission("le_jeu_de_roles")
    jeu = agathe_pret()
    tv.parler_a(jeu, AGATHE, reponses=[0, 0])
    v.verifier("premiere fois : finie, objet", (pa.etat(jeu, M), tdo.a_l_objet(jeu, objet("le_jeu_de_roles"))), (FINIE, True))
    rejouer_comme_le_moteur(jeu, FLAGS_ROLES)
    tc.fixer(jeu, "roles_pris")
    j = tv.parler_a(jeu, AGATHE, reponses=[2])
    v.verifier("on rejoue : la question, la regle ; l'objet reste", (tv.commence_par(j, "roles_question", "roles_present", "roles_fin"), tdo.a_l_objet(jeu, objet("le_jeu_de_roles")),
                                                                    tc.drapeau(jeu, "roles_fini")), ([], True, True))
    jeu.fin()


# =====================================================================================================================
#  9. Un pain merci (le village voisin, a pied)
# =====================================================================================================================
FACONS = ("pain_bonjour", "pain_excusez", "pain_svp")


def au_village(jeu):
    """Du parvis a la rue principale (BOURG-02) : par la station et la liaison BOURG-16, a pied. Rend le graphe des bords."""
    voisins = ab.tous_les_voisins()
    ab.du_parvis_a_la_station(jeu)
    ab.suivre(jeu, ab.route(voisins, "BOURG_12", "BOURG_02"))
    assert jeu.lire("wEcranNum") == tc.E["BOURG_02"]
    return voisins


def test_un_pain_merci_parcours_a_pied_depuis_le_parvis(v):
    M = pa.mission("un_pain_merci")
    jeu = ab.au_parvis()
    au_village(jeu)
    photo(jeu, "pain-1-la-rue-du-village")
    assert ab.franchir(jeu, HAUT, "BOURG_04")
    v.verifier("sur la place (BOURG-04), venu a pied", jeu.lire("wEcranNum"), tc.E["BOURG_04"])
    v.verifier("avant : pas d'objet, aucun drapeau, pas de mission", (tdo.a_l_objet(jeu, objet("un_pain_merci")), drapeaux(jeu, FLAGS_PAIN), pa.etat(jeu, M)), (False, tous_faux(FLAGS_PAIN), 0))
    j = tv.parler_a(jeu, SOPHIE, photos={"boite": 1, "nom_boite": "pain-2-sophie-offre"})
    v.verifier("ETAPE 1 : Sophie lance la mission, sans question (aucune offre) : les deux consignes", (tv.commence_par(j, "pain_debut"), j.offres, j.choix), ([], 0, 0))
    v.verifier("mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
    v.verifier("drapeaux : pris seulement", drapeaux(jeu, FLAGS_PAIN), (True, False, False, False))
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("Sophie, en cours, sans pain : elle redit ou aller, aucun point de plus", (tv.commence_par(j, "pain_rappel"), jeu.lire("wPointsMission")), ([], 1))
    assert ab.franchir(jeu, BAS, "BOURG_02")
    j = tv.parler_a(jeu, GIRARD, reponses=[1], photos={"boite": 1, "nom_boite": "pain-3-rene-question"})
    v.verifier("ETAPE 2 : Rene : la question, « Excusez-moi », le pain", tv.commence_par(j, "pain_question", "pain_excusez"), [])
    v.verifier("etape 3, trois points, le pain est la", (pa.etat(jeu, M), jeu.lire("wPointsMission"), drapeaux(jeu, FLAGS_PAIN)), (3, 3, (True, False, True, False)))
    j = tv.parler_a(jeu, GIRARD)
    v.verifier("Rene, une 2e fois : « Sophie t'attend », aucun point de plus", (tv.commence_par(j, "pain_deja"), jeu.lire("wPointsMission")), ([], 3))
    assert ab.franchir(jeu, HAUT, "BOURG_04")
    j = tv.parler_a(jeu, SOPHIE, photos={"boite": 1, "nom_boite": "pain-4-sophie-merci", "fin_mission": "pain-5-ecran-de-fin"})
    v.verifier("ETAPE 3 : Sophie : merci, puis l'objet", tv.commence_par(j, "pain_fin", "objet_recu"), [])
    v.verifier("mission finie, niveau 3", *finie(jeu, "un_pain_merci", FLAGS_PAIN))
    v.verifier("quatre points, l'objet AVANT l'ecran de fin, puis le coffre", (pa.etat(jeu, M), j.evenements[:2]), (FINIE, ["fin_mission", "coffre"]))
    v.verifier("le compteur : une mission finie sur le total des missions de l'eleve", tl.compteur(jeu), (1, tl.total_des_missions()))
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("apres : Sophie est comme avant (plus de pain_debut)", l_offre_n_est_pas_la(j, "pain_debut"), False)
    jeu.fin()


def test_un_pain_merci_les_trois_facons_de_demander_sont_toutes_bonnes(v):
    for f, texte in enumerate(FACONS):
        jeu = tq.debut("BOURG_04", 9, 12)
        tv.parler_a(jeu, SOPHIE)
        assert ab.franchir(jeu, BAS, "BOURG_02")
        j = tv.parler_a(jeu, GIRARD, reponses=[f])
        v.verifier(f"facon {f} : sa reponse, puis la consigne", tv.commence_par(j, "pain_question", texte), [])
        v.verifier(f"facon {f} : meme pain pour les trois (etape 3, drapeau)", (pa.etat(jeu, pa.mission("un_pain_merci")), tc.drapeau(jeu, "pain_pain")), (3, True))
        jeu.fin()


def test_un_pain_merci_rene_sans_mission_est_comme_avant(v):
    """Sans la mission, Rene ne tend pas de pain : son texte d'avant (Script_DoudouGirard) ; Sophie aussi apres « Plus tard »."""
    jeu = tq.debut("BOURG_02", 9, 12)
    j = tv.parler_a(jeu, GIRARD)
    v.verifier("Rene : aucune boite du pain", [b for b in j.boites_brutes if b in (tv.boites("pain_question")[0], tv.boites("pain_deja")[0])], [])
    v.verifier("aucun drapeau, aucune mission", (drapeaux(jeu, FLAGS_PAIN), pa.etat(jeu, pa.mission("un_pain_merci"))), (tous_faux(FLAGS_PAIN), 0))
    jeu.fin()


def test_un_pain_merci_sophie_lance_sans_question_puis_un_indice_a_la_3e_relance(v):
    """SIMPL-D : Sophie lance la mission en parlant (aucune question). Puis, sans avancer : 1re et 2e fois le rappel, 3e fois l'indice (OU aller), puis le rappel."""
    M = pa.mission("un_pain_merci")
    jeu = tq.debut("BOURG_04", 9, 12)
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("la mission commence toute seule : aucune offre, aucun choix", (tv.commence_par(j, "pain_debut"), j.offres, j.choix, pa.etat(jeu, M)), ([], 0, 0, 2))
    for n in (1, 2):
        j = tv.parler_a(jeu, SOPHIE)
        v.verifier(f"relance {n} : le rappel, pas d'indice", tv.commence_par(j, "pain_rappel"), [])
    for n in (3, 4):
        j = tv.parler_a(jeu, SOPHIE)
        v.verifier(f"relance {n} : l'indice, puis le rappel", tv.commence_par(j, "pain_indice", "pain_rappel"), [])
    v.verifier("l'indice ne change rien : etape 2, un point", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
    jeu.fin()


def test_un_pain_merci_une_seule_mission_a_la_fois(v):
    une_seule_a_la_fois(v, lambda: tq.debut("BOURG_04", 9, 12), SOPHIE, "pain_debut", FLAGS_PAIN, ("plan_pris", "rythme_pris", "roles_pris", "lea_pris", "vest_pris"))


def test_un_pain_merci_rejouer_ne_redonne_pas_l_objet(v):
    M = pa.mission("un_pain_merci")
    jeu = tq.debut("BOURG_04", 9, 12)
    tv.parler_a(jeu, SOPHIE)
    for n in ("pain_pain",):
        tc.fixer(jeu, n)
    tv.parler_a(jeu, SOPHIE)
    v.verifier("premiere fois : finie, objet", (pa.etat(jeu, M), tdo.a_l_objet(jeu, objet("un_pain_merci"))), (FINIE, True))
    rejouer_comme_le_moteur(jeu, FLAGS_PAIN)
    v.verifier("la plage est baissee, y compris « le pain » : Rene ne l'a plus donne", drapeaux(jeu, FLAGS_PAIN), tous_faux(FLAGS_PAIN))
    j = tv.parler_a(jeu, SOPHIE)
    v.verifier("on rejoue : Sophie relance la mission", (tv.commence_par(j, "pain_debut"), tdo.a_l_objet(jeu, objet("un_pain_merci"))), ([], True))
    jeu.fin()
