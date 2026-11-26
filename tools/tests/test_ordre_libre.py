"""M2 (25 novembre 2026) : le CONTENU est libre. Decision de l'auteur : aucune mission n'en demande une autre.

  1. La visite des lieux est une mission comme les autres : plus de garde « visite finie » dans donnees/scripts/, ni de `presence=` sur ses
     drapeaux dans les ecrans. Seul l'ordre INTERNE de la visite reste (« Derriere la grille », puis « Cinq lieux »).
  2. Un personnage qui a plusieurs missions a proposer (Karim : Oser demander, A qui parler ?, Karate ; Samia : Quatre adultes,
     Le mot de retard ; Louane : Aider Louane) DEMANDE « Tu as un moment ? » (SIMPL-A : la VISITE, elle, se lance en parlant, sans question). « Plus tard » passe a la suivante : aucune mission
     n'est cachee derriere une autre, et quand toutes sont reportees le tour recommence.
  3. Quand une mission est en cours, personne n'en propose une autre. La liste de TOUTES les missions de l'eleve est a un seul endroit
     (`autres_missions`, src/script_eleve.inc) et ce test la compare aux donnees.

Les parties jouees le sont aux vraies touches (pilote de test_visite.jouer et test_respire.pilote : le heros marche, parle avec A, repond avec
bas / A). Les numeros viennent des sources et de build/donnees, jamais recopies.
"""
import glob
import os
import re

from outils import RACINE
import test_college as tc
import test_karate as tk
import test_missions as tm
import test_paquet_a as pa
import test_quatre_coin_recre as qc
import test_respire as tr
import test_visite as tv

DONNEES = os.path.join(RACINE, "donnees")
HUGO, CHARTIER, OCTAVE = pa.HUGO, pa.CHARTIER, (12, 8)
KARIM, SAMIA, LOUANE, MALO, LILA = tv.KARIM, tv.SAMIA, tv.LOUANE, tv.MALO, tv.LILA


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return f.read()


HORS_EPISODE = ("foot",)    # les missions de l'eleve qu'AUCUN episode ne range (decision : « Tir au but » est libre) ; la garde les connait quand meme


def missions_de_l_eleve(avec_hors_episode=False):
    """{nom de mission: (drapeau premier, drapeau dernier)} pour les missions rangees dans les episodes de l'eleve (donnees/episodes/aventures.txt),
    et, si `avec_hors_episode`, celles de HORS_EPISODE."""
    noms = list(HORS_EPISODE) if avec_hors_episode else []
    for bloc in re.split(r"^\[", lire(os.path.join(DONNEES, "episodes", "aventures.txt")), flags=re.M):
        if re.search(r"^heros eleve$", bloc, re.M):
            m = re.search(r"^missions (.*)$", bloc, re.M)
            noms += [n.strip() for n in m[1].split(",")]
    plages = {}
    for chemin in glob.glob(os.path.join(DONNEES, "missions", "*.txt")):
        for bloc in re.split(r"^\[", lire(chemin), flags=re.M)[1:]:
            nom = bloc.split("]")[0]
            m = re.search(r"^drapeaux (\S+) (\S+)$", bloc, re.M)
            if m:
                plages[nom] = (m[1], m[2])
    return {n: plages[n] for n in noms}


def en_cours(jeu, mission_sans):
    """Les missions de l'eleve commencees (etat != 0), sauf `mission_sans` : doit rester vide quand rien ne doit commencer."""
    return [n for n in missions_de_l_eleve(True) if n != mission_sans and tv.etat_mission(jeu, tm.numero_mission(n)) != 0]


def dire_plus_tard(jeu, perso, fois):
    """Parle `fois` fois au personnage en refusant son offre (« Plus tard ») : chaque refus finit la conversation (« Pas de souci »)."""
    for _ in range(fois):
        j = tv.parler_a(jeu, perso, refus=1)
        assert j.offres == 1, "une seule offre par conversation"


def dire_plus_tard_a_karim(jeu, fois):
    for _ in range(fois):
        tv.aborder(jeu, *KARIM)
        tr.pilote(jeu, refus=1)


# ------------------------------------------------------------------ 1. les sources
def test_la_garde_couvre_toutes_les_missions_de_l_eleve(v):
    """`autres_missions` (src/script_eleve.inc) nomme les drapeaux « pris » et « fini » de CHAQUE mission de l'eleve, ni plus, ni moins."""
    macro = re.search(r"MACRO autres_missions(.*?)ENDM", lire(os.path.join(RACINE, "src", "script_eleve.inc")), re.S)[1]
    gardes = re.findall(r"aiguiller DR_(\w+?)_PRIS, DR_(\w+?)_FINI, \.enc\\@", macro)
    lues = sorted((p.lower() + "_pris", f.lower() + "_fini") for p, f in gardes)
    voulues = sorted((re.sub(r"_(pris|bis)$", "", premier) + "_pris", dernier) for premier, dernier in missions_de_l_eleve(True).values())
    v.verifier("au moins 19 missions dans les episodes de l'eleve (la visite en compte deux ; le jalon 6 en ajoute 3, un autre lot en ajoute d'autres) ; « Tir au but » n'est dans aucun",
               (len(missions_de_l_eleve()) >= 19, len(missions_de_l_eleve(True)) - len(missions_de_l_eleve()), set(HORS_EPISODE) & set(missions_de_l_eleve())), (True, len(HORS_EPISODE), set()))
    v.verifier("la garde nomme exactement les drapeaux « pris » et « fini » de ces missions et des missions hors episode (aucune oubliee, aucune en trop)", lues, voulues)
    v.verifier("aucune mission nommee deux fois", len(gardes), len(set(gardes)))


def test_plus_aucune_garde_visite_finie_dans_les_scripts_ni_les_ecrans(v):
    """Aucun script de donnees/scripts/ ne teste « la visite est finie » (si / sinon sur visite_..._fini) pour laisser passer ou bloquer une
    autre mission, et aucun ecran ne rend un personnage visible par un drapeau de la visite."""
    for chemin in sorted(glob.glob(os.path.join(DONNEES, "scripts", "*.asm"))):
        code = [(i + 1, l.split(";")[0]) for i, l in enumerate(lire(chemin).split("\n"))]
        # (les lignes `sinon DR_..._FINI, .nouveau_tour` des aiguillages ne sont pas des gardes : elles disent « une mission reste a proposer » ;
        #  SIMPL-A : la ligne `sinon DR_VISITE_GRILLE_FINI, .hors_visite` de Malo non plus : c'est une PRIORITE (les cinq lieux d'abord), qui ne
        #  ferme rien : « Plus tard » ou une mission en cours la laisse passer)
        bloquantes = [i for i, l in code if re.match(r"\s*(si|sinon)\s+DR_VISITE_(GRILLE|LIEUX)_FINI\b", l) and ".nouveau_tour" not in l and ".hors_visite" not in l]
        v.verifier(f"{os.path.basename(chemin)} : aucune ligne « si / sinon visite finie »", bloquantes, [])
    for chemin in sorted(glob.glob(os.path.join(DONNEES, "ecrans", "*.txt"))):
        presences = [l for l in lire(chemin).split("\n") if re.search(r"presence=visite_", l) and not l.lstrip().startswith(";")]
        v.verifier(f"{os.path.basename(chemin)} : aucun personnage ne depend d'un drapeau de la visite", presences, [])


# ------------------------------------------------------------------ 2. sans la visite, aux vraies touches
def test_une_mission_du_college_se_joue_sans_avoir_fait_la_visite(v):
    """Un jeu neuf : on va droit chez Octave (la salle A12) puis chez Hugo. « Un coin calme » et « Les trois portes » commencent, la
    visite n'a pas ete commencee, et aucune autre mission non plus."""
    jeu = pa.debut("MOU_10", 9, 15)
    j = tv.parler_a(jeu, OCTAVE, reponses=[0])
    v.verifier("Octave propose « Un coin calme » : il parle, on dit oui", tv.commence_par(j, "coin_octave_debut", "coin_octave_oui"), [])
    v.verifier("la mission est commencee, etape 2 : le hall", (tv.propre(jeu, "coin_pris"), tv.etat_mission(jeu, tm.numero_mission("un_coin_calme"))), (True, 2))
    v.verifier("... sans la visite : ni commencee ni finie", (tv.propre(jeu, "visite_grille_pris"), tv.propre(jeu, "visite_lieux_fini")), (False, False))
    v.verifier("... et aucune autre mission n'a bouge", en_cours(jeu, "un_coin_calme"), [])
    jeu.fin()
    jeu = pa.debut("MOU_09", 9, 15)
    j = tv.parler_a(jeu, HUGO)
    v.verifier("Hugo : « Les trois portes » commence, sans la visite", (tv.propre(jeu, "portes_pris"), tv.propre(jeu, "visite_grille_pris")), (True, False))
    jeu.fin()


def test_le_mot_de_retard_se_joue_sans_quatre_adultes(v):
    """Samia (la visite faite) propose « Quatre adultes », « Le mot de retard » : en disant « Plus tard » une fois, on commence la derniere,
    sans avoir fini (ni commence) la premiere. (SIMPL-A : la VISITE n'est plus proposee : parler a Samia la lance, sans question.)"""
    jeu = qc.debut("MOU_06", 9, 15)
    dire_plus_tard(jeu, SAMIA, 1)
    tv.parler_a(jeu, SAMIA)
    v.verifier("un « Plus tard », puis « Le mot de retard » commence", (tv.propre(jeu, "retard_pris"), tv.etat_mission(jeu, tm.numero_mission("mot_de_retard"))), (True, 2))
    v.verifier("... « Quatre adultes » n'a pas commence, son « plus tard » est leve",
               (tv.propre(jeu, "quatre_pris"), tv.propre(jeu, "quatre_plus_tard")), (False, True))
    v.verifier("... et rien d'autre n'a commence (la visite est la, posee finie)", en_cours(jeu, "mot_de_retard"), ["derriere_la_grille", "cinq_lieux"])
    jeu.fin()


# ------------------------------------------------------------------ 3. Karim : Karate sans Oser demander
def test_karim_propose_karate_sans_avoir_fait_oser_demander(v):
    jeu = pa.debut("MOU_08", 9, 15)
    dire_plus_tard_a_karim(jeu, 2)                      # Oser demander : plus tard ; A qui parler ? : plus tard
    v.verifier("deux fois « Plus tard » : Karim n'a rien commence, les deux sont reportees",
               (tv.propre(jeu, "oser_plus_tard"), tv.propre(jeu, "parler_plus_tard"), tv.propre(jeu, "oser_pris"), tv.propre(jeu, "parler_pris")),
               (True, True, False, False))
    tv.aborder(jeu, *KARIM)
    vu = tr.pilote(jeu, reponses=(0,), minijeu=lambda j: j.tenir("b", 2), jeu_attendu=tk.KARATE)      # le karate : « Oui, d'accord »
    attendues = [tr.vues(n) for n in ("karate_karim_offre", "karate_karim_debut")]
    v.verifier("la troisieme fois, Karim propose le karate (sa propre question, pas « Tu as un moment ? »), on dit oui",
               vu["boites"][:sum(len(t) for t in attendues)], [b for t in attendues for b in t])
    v.verifier("« Karate » est commencee et finie, sans « Oser demander » ni « A qui parler ? »",
               (tv.propre(jeu, "karate_pris"), tv.propre(jeu, "karate_fini"), tv.propre(jeu, "oser_pris"), tv.propre(jeu, "parler_pris")), (True, True, False, False))
    v.verifier("... rien d'autre n'a commence", en_cours(jeu, "karate"), [])
    jeu.fin()


def test_chaque_mission_d_un_personnage_a_plusieurs_missions_peut_commencer_la_premiere(v):
    """Pour chaque personnage a plusieurs missions : en disant « Plus tard » k fois, on commence la k+1-eme, sans en avoir fini aucune."""
    cas = [("MOU_08", (9, 15), KARIM, ("oser_pris", "parler_pris", "karate_pris")),
           ("MOU_06", (9, 15), SAMIA, ("quatre_pris", "retard_pris")),         # SIMPL-A : la visite n'est plus proposee (elle se lance en parlant), posee finie ici
           ("MOU_05", (9, 13), LOUANE, ("aider_pris",))]
    for ident, (c, l), perso, ordre in cas:
        for k, voulu in enumerate(ordre):
            jeu = pa.debut(ident, c, l) if perso == KARIM else qc.debut(ident, c, l)
            if perso == KARIM:
                dire_plus_tard_a_karim(jeu, k)
            else:
                dire_plus_tard(jeu, perso, k)
            if voulu == "karate_pris":
                tv.aborder(jeu, *perso)
                tr.pilote(jeu, reponses=(0,), minijeu=lambda j: j.tenir("b", 2), jeu_attendu=tk.KARATE)
            else:
                tv.parler_a(jeu, perso, reponses=(0, 0))          # (« Aider Louane » pose sa question tout de suite)
            v.verifier(f"{ident} : apres {k} « Plus tard », la mission {voulu[:-5]} commence",
                       [tv.propre(jeu, p) for p in ordre], [p == voulu for p in ordre])
            jeu.fin()


def test_quand_tout_est_reporte_le_tour_recommence(v):
    """Karim : Plus tard (Oser demander), Plus tard (A qui parler ?), Plus tard (Karate) : tout est reporte. La fois suivante, le tour
    recommence par la premiere (les « plus tard » sont baisses) : on peut alors dire oui a « Oser demander »."""
    jeu = pa.debut("MOU_08", 9, 15)
    tc.fixer(jeu, "plan_fini")                           # (25 nov. 2026 : « Le plan du hall » est la 4e offre de Karim ; elle se joue dans test_episode9.py)
    dire_plus_tard_a_karim(jeu, 2)
    tv.parler_a(jeu, KARIM, reponses=[1])                # le karate pose sa propre question : « Plus tard » aussi
    v.verifier("tout est reporte : trois « plus tard » leves, rien n'est commence",
               [tv.propre(jeu, n) for n in ("oser_plus_tard", "parler_plus_tard", "karate_plus_tard", "oser_pris", "parler_pris", "karate_pris")],
               [True, True, True, False, False, False])
    tv.parler_a(jeu, KARIM)
    v.verifier("la fois suivante : le tour recommence, Karim propose « Oser demander » (accepte) ; les « plus tard » sont baisses",
               ([tv.propre(jeu, n) for n in ("oser_pris", "oser_plus_tard", "parler_plus_tard", "karate_plus_tard")]), [True, False, False, False])
    jeu.fin()


# ------------------------------------------------------------------ 4. une mission en cours : personne n'en propose une autre
def test_une_mission_en_cours_personne_ne_propose_ni_ne_commence_une_autre(v):
    cas = [("MOU_09", (9, 15), HUGO, "Hugo"), ("MOU_10", (9, 15), CHARTIER, "Mme Chartier"), ("MOU_11", (9, 15), LILA, "Lila"),
           ("MOU_07", (9, 14), MALO, "Malo"), ("MOU_08", (9, 15), KARIM, "Karim"), ("MOU_06", (9, 15), SAMIA, "Samia"),
           ("MOU_05", (9, 13), LOUANE, "Louane")]
    for ident, (c, l), perso, nom in cas:
        jeu = pa.debut(ident, c, l)
        tc.fixer(jeu, "carnet_pris")                  # une mission du chez-soi est en cours (aucun de ces personnages n'en fait partie)
        j = tv.parler_a(jeu, perso, reponses=(0, 0, 0))   # (la Louane et le Karim ordinaires peuvent poser une question de leur rentree)
        v.verifier(f"{nom} : une autre mission est en cours : aucune offre, aucune mission ne commence", (j.offres, en_cours(jeu, "carnet_de_liaison")), (0, []))
        v.verifier(f"{nom} : ... ni la visite", (tv.propre(jeu, "visite_grille_pris"), tv.propre(jeu, "visite_lieux_pris")), (False, False))
        jeu.fin()


def test_une_mission_en_cours_l_affiche_du_hall_ne_commence_pas_la_sienne(v):
    """L'affiche (mission 31) est un declencheur, pas un personnage : sa garde `autres_missions` se verifie a part (mutation : sans elle,
    lire l'affiche pendant « Un carnet a signer » ouvrait une 2e mission)."""
    jeu = qc.debut("MOU_08", 9, 15, visite=False)
    tc.fixer(jeu, "carnet_pris")
    tv.lire_a(jeu, tc.pos(10, 4), tv.HAUT)
    v.verifier("l'affiche, une autre mission en cours : « Lire le panneau » ne commence pas", (tv.propre(jeu, "affiche_pris"), en_cours(jeu, "carnet_de_liaison")), (False, []))
    jeu.fin()
