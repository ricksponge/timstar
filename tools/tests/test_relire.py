"""T68 : relire un dialogue qu'on vient de lire (B remonte d'une boite, A redescend).

Ce qu'on verifie :
1. B remonte, A redescend, on VOIT qu'on relit (le coin bas gauche du cadre montre le symbole B), le texte
   revenu s'affiche d'un coup ; avant la premiere boite B ne fait rien.
2. REVENIR EN ARRIERE NE REJOUE AUCUNE CONSEQUENCE : un script dit un texte de 3 boites puis leve un drapeau,
   change l'etape de la mission et donne des points. On le joue d'une traite, puis avec des allers-retours ;
   drapeaux, mission et points sont identiques OCTET PAR OCTET, pendant le dialogue et a la fin.
3. Les choix : question et reponses ensemble (B remonte a la boite d'avant), question seule puis reponses
   (B revient a la question), et apres la reponse la boite est fermee : B ne remonte plus rien.
4. La pile garde assez de boites pour le texte le plus long que l'outil accepte.
Les numeros viennent des sources (dialogue.asm, materiel.inc, script.inc) : rien n'est ecrit en dur.
"""
import os
import shutil
import sys

from outils import RACINE, lire_constantes

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402
import test_scripts as ts  # noqa: E402
import test_habitants as th  # noqa: E402
import test_missions as tm  # noqa: E402
from test_textes import ligne_boite, case_fenetre, POLICE  # noqa: E402
from test_choix import presser, attendre_phase_s, attendre_choix, num  # noqa: E402

CAPTURES = os.path.join(RACINE, "docs", "captures")
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_SCRIPT = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_SCRIPT"]
_DLG = lire_constantes(os.path.join(RACINE, "src", "dialogue.asm"), r"DLG_[A-Z_]+")
DLG_ATTENTE, DLG_CHOIX, DLG_FINI, DLG_FINI_CHOIX = (_DLG[n] for n in ("DLG_ATTENTE", "DLG_CHOIX", "DLG_FINI", "DLG_FINI_CHOIX"))
DLG_HIST_NB = _DLG["DLG_HIST_NB"]
_SC = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"SC_[A-Z]+")
SC_FIN, SC_POSER, SC_ETAPE, SC_MISSION, SC_POINTS, SC_CHOIX = (
    _SC[n] for n in ("SC_FIN", "SC_POSER", "SC_ETAPE", "SC_MISSION", "SC_POINTS", "SC_CHOIX"))
MISSIONS_MAX = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
BORD_BAS = POLICE.noms["cadre_b"]
SYMBOLE_B = POLICE.symboles["bouton_b"]
ADR = ts.ADR_ESSAI
DRAPEAU = 5


def essai(octets):
    return ts.Essai([th.entree(th.P_HABITANT, 9, 12, script=ADR)], {ADR: octets})


def parler(jeu):
    """A devant l'habitant : le script commence."""
    ts.appuyer_a(jeu)


def coin(jeu):
    """La tuile du coin bas gauche du cadre (colonne 1, rangee 4)."""
    return case_fenetre(jeu, 1, 4)[0]


def pleine(jeu, ligne0, relit):
    """Attend la boite pleine, verifie sa premiere ligne et le repere ; rend rien."""
    assert attendre_phase_s(jeu, DLG_ATTENTE, 300), "la boite n'est jamais devenue pleine"
    jeu.pb.tick(3)
    return (ligne_boite(jeu, 0), jeu.lire("wDlgRelit"), coin(jeu) == (SYMBOLE_B if relit else BORD_BAS))


def snapshot(jeu):
    """Tout ce qu'une consequence peut toucher : drapeaux, mission en cours (etape, notes, tables), points."""
    m = jeu.pb.memory
    d = jeu.adresse("wDrapeaux")
    me = jeu.adresse("wMissionEnCours")
    fin = jeu.adresse("wMissionNiveaux") + MISSIONS_MAX
    assert jeu.adresse("wMissionNiveaux") == jeu.adresse("wMissionEtapes") + MISSIONS_MAX, "tables de mission plus contigues"
    return (bytes(m[d:d + 32]), bytes(m[me:fin]), jeu.lire("wPointsMission"))


def script_consequences():
    """Mission commencee, UN texte de 3 boites, puis des consequences qui ne se rejouent pas sans bruit :
    un drapeau, l'etape, des points (les points s'ADDITIONNENT : une consequence rejouee se verrait)."""
    return ([SC_MISSION, tm.M, ts.SC_DIRE] + num("essai_accueil")
            + [SC_POSER, DRAPEAU, SC_ETAPE, 3, SC_POINTS, 2, SC_FIN])


def test_b_remonte_a_redescend_et_on_le_voit(v):
    e = essai([ts.SC_DIRE] + num("essai_accueil") + [SC_FIN])
    jeu = e.jeu
    parler(jeu)
    v.verifier("boite 1, jamais lue : pas de repere", pleine(jeu, "Bonjour, je suis".ljust(18), False), ("Bonjour, je suis".ljust(18), 0, True))
    presser(jeu, "b")
    v.verifier("B avant la premiere boite : rien ne change", pleine(jeu, "", False)[0], "Bonjour, je suis".ljust(18))
    v.verifier("... et la pile reste vide", jeu.lire("wDlgHistN"), 0)
    presser(jeu, "a")
    v.verifier("A : boite 2", pleine(jeu, "", False)[0], "Où étiez-vous hier".ljust(18))
    v.verifier("la pile garde la boite 1", jeu.lire("wDlgHistN"), 1)
    presser(jeu, "b")
    ligne, relit, repere = pleine(jeu, "", True)
    v.verifier("B : la boite 1 est revenue", ligne, "Bonjour, je suis".ljust(18))
    v.verifier("... on VOIT qu'on relit (symbole B dans le coin du cadre)", (relit, repere), (1, True))
    v.verifier("... la boite est pleine d'un coup (3 lignes ecrites)", [ligne_boite(jeu, i).strip() for i in range(3)],
               ["Bonjour, je suis", "de la brigade de", "Saint-Aubin."])
    jeu.photo("T68-relire-b")
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(ts.RACINE, "build", "tests", "T68-relire-b.png"), os.path.join(CAPTURES, "T68-relire.png"))
    presser(jeu, "a")
    ligne, relit, repere = pleine(jeu, "", True)
    v.verifier("A : la boite 2 revient, relue (repere)", (ligne, relit, repere), ("Où étiez-vous hier".ljust(18), 1, True))
    presser(jeu, "a")
    ligne, relit, repere = pleine(jeu, "", False)
    v.verifier("A : la boite 3 est NOUVELLE : plus de repere", (ligne, relit, repere), ("Le garçon est là !".ljust(18), 0, True))
    presser(jeu, "a")
    ts.finir_script(jeu)
    v.verifier("fin : exploration, boite fermee", (jeu.lire("hEtat"), jeu.lire("hBoite")), (ETAT_EXPLORATION, 0))
    e.fin()


def jouer(allers_retours):
    """Joue le script de consequences ; `allers_retours` = touches tapees a chaque boite pleine, dans l'ordre.
    Rend (instantanes pris a chaque boite pleine, instantane final, wDlgResultat final)."""
    e = essai(script_consequences())
    jeu = e.jeu
    depart = snapshot(jeu)
    parler(jeu)
    pris = []
    for touches in allers_retours:
        assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
        jeu.pb.tick(3)
        pris.append(snapshot(jeu))
        for t in touches:
            presser(jeu, t)
            assert attendre_phase_s(jeu, DLG_ATTENTE, 300), f"apres {t} : plus de boite pleine"
            jeu.pb.tick(3)
            pris.append(snapshot(jeu))
    ts.finir_script(jeu)
    jeu.attendre(10)
    fin = (snapshot(jeu), jeu.lire("wDlgResultat"), jeu.lire("hEtat"))
    e.fin()
    return depart, pris, fin


def test_revenir_en_arriere_ne_rejoue_aucune_consequence(v):
    depart, pris_droit, fin_droit = jouer([[], ["a"], ["a"]])        # lu d'une traite : A, A, A (la derniere A ferme)
    # allers-retours : 1 A 2 B 1 A 2 B 1 B(rien) A 2 A 3 B 2 A 3 B 2 B 1 B(rien) A 2 A 3 A (ferme)
    depart2, pris_aller, fin_aller = jouer([["a", "b", "a", "b", "b", "a", "a", "b", "a", "b", "b", "b", "a", "a"]])
    v.verifier("meme depart", depart == depart2, True)
    debut = pris_droit[0]      # la mission est commencee, le texte s'affiche : c'est l'etat a ne pas changer
    v.verifier("(la mission est commencee au debut du texte)", debut != depart, True)
    v.verifier("DIALOGUE LU D'UNE TRAITE : rien ne bouge pendant le dialogue", all(s == debut for s in pris_droit), True)
    v.verifier("DIALOGUE AVEC ALLERS-RETOURS : rien ne bouge pendant le dialogue, a aucune des "
               f"{len(pris_aller)} boites pleines", all(s == debut for s in pris_aller), True)
    drap, miss, pts = fin_droit[0]
    v.verifier("d'une traite : le drapeau est leve une fois", (drap[DRAPEAU // 8] >> (DRAPEAU % 8)) & 1, 1)
    v.verifier("d'une traite : 2 points", pts, 2)
    v.verifier("d'une traite : l'etape de la mission est 3", miss[1], 3)
    v.verifier("OCTET PAR OCTET : drapeaux, mission, points a la fin identiques", fin_aller == fin_droit, True)
    v.verifier("(et le test sait voir une difference : un seul point de plus)",
               (fin_droit[0][0], fin_droit[0][1], fin_droit[0][2] + 1) == fin_aller[0], False)
    v.verifier("le texte est fini sans choix", (fin_aller[1], fin_aller[2]), (DLG_FINI, ETAT_EXPLORATION))


def test_choix_ensemble_b_remonte_a_la_boite_d_avant(v):
    """bourg02_habitant : 4 boites, la derniere = 1 ligne de question + 2 reponses, tout ensemble."""
    e = essai([SC_CHOIX] + num("bourg02_habitant") + [SC_FIN])
    jeu = e.jeu
    depart = snapshot(jeu)
    parler(jeu)
    for _ in range(3):
        assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
        jeu.pb.tick(3)
        presser(jeu, "a")
    attendre_choix(jeu)
    v.verifier("question et reponses ensemble", jeu.lire("wChoixLigne") > 0, True)
    question = ligne_boite(jeu, 0)
    presser(jeu, "b")
    v.verifier("B pendant le choix : on remonte a la boite d'avant (pas encore de reponse)",
               (attendre_phase_s(jeu, DLG_ATTENTE, 300), jeu.lire("wDlgResultat"), jeu.lire("hBoite")), (True, 0, 1))
    jeu.pb.tick(3)
    v.verifier("... la boite d'avant est relue, avec le repere", (ligne_boite(jeu, 0) != question, jeu.lire("wDlgRelit"), coin(jeu)), (True, 1, SYMBOLE_B))
    presser(jeu, "a")
    attendre_choix(jeu)
    v.verifier("A : la question revient avec ses reponses, curseur en haut", (ligne_boite(jeu, 0), jeu.lire("wChoixCurseur")), (question, 0))
    v.verifier("rien n'a bouge avant la reponse", snapshot(jeu) == depart, True)
    presser(jeu, "down")
    presser(jeu, "a")                                   # reponse 1
    jeu.attendre(5)
    v.verifier("reponse validee une seule fois", (jeu.lire("wDlgReponse"), jeu.lire("wDlgResultat")), (1, DLG_FINI_CHOIX))
    for _ in range(3):
        presser(jeu, "b")
    ts.finir_script(jeu)
    v.verifier("APRES LA REPONSE : B ne remonte rien (boite fermee, reponse gardee)",
               (jeu.lire("hBoite"), jeu.lire("hEtat"), jeu.lire("wDlgReponse"), jeu.lire("wDlgResultat")),
               (0, ETAT_EXPLORATION, 1, DLG_FINI_CHOIX))
    e.fin()


def test_choix_a_part_b_revient_a_la_question(v):
    """doudou_lea_a : 4 boites, la derniere = 1 ligne + 3 reponses : la question d'abord, A, puis les reponses."""
    e = essai([SC_CHOIX] + num("doudou_lea_a") + [SC_FIN])
    jeu = e.jeu
    parler(jeu)
    for _ in range(3):
        assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
        jeu.pb.tick(3)
        presser(jeu, "a")
    assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
    jeu.pb.tick(3)
    question = ligne_boite(jeu, 0)
    presser(jeu, "a")
    attendre_choix(jeu)
    v.verifier("les reponses sont sur un ecran a part", jeu.lire("wChoixLigne"), 0)
    presser(jeu, "b")
    assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
    jeu.pb.tick(3)
    v.verifier("B : on revient a la question (relue, repere)", (ligne_boite(jeu, 0), jeu.lire("wDlgRelit"), coin(jeu)), (question, 1, SYMBOLE_B))
    v.verifier("... pas de reponse donnee", jeu.lire("wDlgResultat"), 0)
    presser(jeu, "b")
    assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
    jeu.pb.tick(3)
    v.verifier("B encore : la boite d'avant", ligne_boite(jeu, 0) != question, True)
    presser(jeu, "a")
    assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
    jeu.pb.tick(3)
    v.verifier("A : la question", ligne_boite(jeu, 0), question)
    presser(jeu, "a")
    attendre_choix(jeu)
    presser(jeu, "a")
    jeu.attendre(5)
    v.verifier("reponse 0 validee", (jeu.lire("wDlgReponse"), jeu.lire("wDlgResultat")), (0, DLG_FINI_CHOIX))
    presser(jeu, "b")
    jeu.attendre(5)
    v.verifier("apres la reponse, B ne fait rien", (jeu.lire("hBoite"), jeu.lire("wDlgReponse")), (0, 0))
    ts.finir_script(jeu)
    e.fin()


def test_la_pile_suffit_pour_le_texte_le_plus_long(v):
    v.verifier("assez de places pour les boites d'avant d'un texte de BOITES_MAX boites",
               DLG_HIST_NB >= textes.BOITES_MAX - 1, True)
    r = textes.charger_textes(os.path.join(RACINE, "donnees"))
    v.verifier("aucun texte du jeu n'a plus de boites que la pile ne peut en garder",
               max(len(t.boites) for t in r.liste) <= DLG_HIST_NB + 1, True)
    # texte de 4 boites : on remonte 3 fois de suite, puis on redescend jusqu'a la fin
    e = essai([ts.SC_DIRE] + num("doudou_lea_a")[:2] + [SC_FIN])
    jeu = e.jeu
    parler(jeu)
    lignes = []
    for _ in range(3):
        assert attendre_phase_s(jeu, DLG_ATTENTE, 400) or jeu.lire("wDlgPhase") == DLG_CHOIX
        jeu.pb.tick(3)
        lignes.append(ligne_boite(jeu, 0))
        presser(jeu, "a")
    assert attendre_phase_s(jeu, DLG_ATTENTE, 400) or jeu.lire("wDlgPhase") == DLG_CHOIX
    v.verifier("4e boite atteinte : 3 en pile", jeu.lire("wDlgHistN"), 3)
    vues = []
    for _ in range(3):
        presser(jeu, "b")
        assert attendre_phase_s(jeu, DLG_ATTENTE, 400)
        jeu.pb.tick(3)
        vues.append(ligne_boite(jeu, 0))
    v.verifier("on remonte les 3 boites, de la plus recente a la plus ancienne", vues, lignes[::-1])
    v.verifier("tout en haut : la pile est vide", jeu.lire("wDlgHistN"), 0)
    e.fin()
