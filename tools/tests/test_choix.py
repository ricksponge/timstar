"""T18 : les choix de reponse (format des textes, curseur dans la boite) et les commandes de script
`choix`, `selon`, `points`.

1. L'outil (sans emulateur) : le format « {choix} puis > reponse » et tous ses refus.
2. Le moteur (PyBoy) : les reponses s'affichent dans la boite (avec la question si la place le permet),
   le curseur bouge et boucle, A valide, B ne fait rien, le numero va dans wDlgReponse.
3. Les scripts : chaque reponse mene a sa suite, les points bougent comme prevu, le vrai dialogue du bourg.
"""
import os
import shutil
import sys

from outils import RACINE, lire_constantes
from outils import Jeu

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
import test_scripts as ts  # noqa: E402
import test_habitants as th  # noqa: E402
from test_textes import (lire, refus, lancer, demarrer, CODE_VERS_CAR, DONNEES, POLICE,  # noqa: E402
                         ligne_boite, attendre_phase, appuyer_a, case_fenetre, TUILE_BORD_BAS, TUILE_FLECHE)

CAPTURES = os.path.join(RACINE, "docs", "captures")
# les numeros viennent de src/materiel.inc et src/script.inc (lus, jamais ecrits ici)
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_DIALOGUE, ETAT_SCRIPT = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_DIALOGUE"], _ETATS["ETAT_SCRIPT"]
_DLG = lire_constantes(os.path.join(RACINE, "src", "dialogue.asm"), r"DLG_[A-Z_]+")
DLG_ECRIT, DLG_ATTENTE, DLG_CHOIX = _DLG["DLG_ECRIT"], _DLG["DLG_ATTENTE"], _DLG["DLG_CHOIX"]
DLG_EN_COURS, DLG_FINI, DLG_FINI_CHOIX = _DLG["DLG_EN_COURS"], _DLG["DLG_FINI"], _DLG["DLG_FINI_CHOIX"]
_SC = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"SC_[A-Z]+")
SC_FIN, SC_DIRE, SC_TOURNER, SC_CHOIX, SC_SELON, SC_POINTS = _SC["SC_FIN"], _SC["SC_DIRE"], _SC["SC_TOURNER"], _SC["SC_CHOIX"], _SC["SC_SELON"], _SC["SC_POINTS"]
CURSEUR = POLICE.symboles["choix"]
ESPACE = 0x20
GARDE = 10
ADR = ts.ADR_ESSAI


# ------------------------------------------------------------------ l'outil
def test_outil_format_du_choix(v):
    r = lire("[t] Qui\nQue faire ?\n{choix}\n> Oui\n> Non, merci\n")
    b = r.liste[0].boites[0]
    v.verifier("le choix est note sur la boite", (b.choix, [t for t, _ in b.reponses]), (True, ["Oui", "Non, merci"]))
    o = r.liste[0].octets
    fin = bytes([textes.CODES["CHOIX"], 2]) + POLICE.encoder("Oui") + b"\x00" + POLICE.encoder("Non, merci") + b"\x00"
    v.verifier("octets : ... TXT_CHOIX, 2, reponse, TXT_FIN, reponse, TXT_FIN", o.endswith(fin), True)
    r3 = lire("[t]\nQ ?\n{choix}\n> a\n> b\n> c\n")
    v.verifier("3 reponses : accepte", len(r3.liste[0].boites[0].reponses), 3)
    # commentaires et lignes vides entre les reponses
    rc = lire("[t]\nQ ?\n{choix}\n; la bonne\n> a\n\n; l'autre\n> b\n")
    v.verifier("commentaire entre les reponses ignore", len(rc.liste[0].boites[0].reponses), 2)
    # 16 caracteres : la limite exacte passe ; symbole et ponctuation comptent pour 1
    r16 = lire("[t]\nQ ?\n{choix}\n> " + "a" * 16 + "\n> <COEUR>" + "b" * 15 + "\n")
    v.verifier("16 caracteres : accepte", [len(t) for t, _ in r16.liste[0].boites[0].reponses], [16, 22])
    # un texte avec choix puis un autre texte : le choix ne deborde pas
    r2 = lire("[t]\nQ ?\n{choix}\n> a\n> b\n[u]\nSalut\n")
    v.verifier("texte suivant intact", (len(r2.liste), r2.liste[1].octets.endswith(b"\x00")), (2, True))


def test_outil_refus_des_choix(v):
    refus(v, "reponse de 17 caracteres", "[t]\nQ ?\n{choix}\n> " + "a" * 17 + "\n> b\n", "ligne 4", "17 caractères", "maximum est 16")
    refus(v, "une seule reponse", "[t]\nQ ?\n{choix}\n> a\n", "1 réponse", "2 ou 3")
    refus(v, "aucune reponse", "[t]\nQ ?\n{choix}\n", "0 réponse", "2 ou 3")
    refus(v, "aucune reponse (autre texte derriere)", "[t]\nQ ?\n{choix}\n[u]\nSalut\n", "0 réponse")
    refus(v, "quatre reponses", "[t]\nQ ?\n{choix}\n> a\n> b\n> c\n> d\n", "4e réponse", "3 réponses au plus")
    refus(v, "reponse vide", "[t]\nQ ?\n{choix}\n> a\n>\n", "réponse vide")
    refus(v, "reponse sans choix", "[t]\nQ ?\n> a\n", "après {choix}")
    refus(v, "reponse en tete de texte", "[t]\n> a\n", "après {choix}")
    refus(v, "texte apres les reponses", "[t]\nQ ?\n{choix}\n> a\n> b\nsuite\n", "que des réponses", "dernière ligne")
    refus(v, "boite apres les reponses", "[t]\nQ ?\n{choix}\n> a\n> b\n---\nsuite\n", "boîte qui n'est pas la dernière")
    refus(v, "deux {choix}", "[t]\nQ ?\n{choix}\n{choix}\n> a\n> b\n", "deux fois")
    refus(v, "code dans une reponse", "[t]\nQ ?\n{choix}\n> a{pause 3}\n> b\n", "pas de code")
    refus(v, "caractere absent dans une reponse", "[t]\nQ ?\n{choix}\n> a\n> b ☺\n", "☺", "absent de la police")


def test_les_vraies_donnees_ont_leurs_choix(v):
    res = textes.charger_textes(DONNEES)
    avec = [t for t in res.liste if t.boites[-1].choix]
    v.verifier("au moins 4 textes avec choix (3 d'essai + le dialogue du bourg)", len(avec) >= 4, True)
    for t in avec:
        v.verifier(f"{t.nom} : 2 ou 3 reponses de 16 caracteres au plus",
                   2 <= len(t.boites[-1].reponses) <= 3 and all(len(r) <= 16 for r, _ in t.boites[-1].reponses), True)


# ------------------------------------------------------------------ le moteur
def presser(jeu, touche, images=2):
    jeu.pb.button_press(touche)
    jeu.pb.tick(images)
    jeu.pb.button_release(touche)
    jeu.pb.tick(3)


def reponse(jeu, i):
    """Ligne i de la boite lue comme une reponse : (tuile de la colonne 1, texte des colonnes 2 a 18)."""
    col1 = case_fenetre(jeu, 1, 1 + i)[0]
    txt = "".join(CODE_VERS_CAR[case_fenetre(jeu, 2 + k, 1 + i)[0]] for k in range(17))
    return col1, txt.rstrip()


def curseurs(jeu, n=3):
    """Les numeros des lignes dont la colonne 1 porte le curseur."""
    return [i for i in range(n) if case_fenetre(jeu, 1, 1 + i)[0] == CURSEUR]


def attendre_phase_s(jeu, phase, images_max=300):
    """Comme attendre_phase, mais dans un script (l'etat du jeu est ETAT_SCRIPT, pas ETAT_DIALOGUE)."""
    for _ in range(images_max):
        if jeu.lire("wDlgPhase") == phase and jeu.lire("hBoite") == 1:
            return True
        jeu.pb.tick(1)
    return False


def attendre_choix(jeu):
    assert attendre_phase_s(jeu, DLG_CHOIX, 400), "les reponses ne sont jamais apparues"
    jeu.attendre(GARDE + 3)


def test_question_et_reponses_ensemble(v):
    """Question d'une ligne + 2 reponses : tout tient, on voit tout, sans A entre les deux."""
    jeu = demarrer()
    lancer(jeu, "essai_choix")
    attendre_choix(jeu)                                   # (on n'a appuye sur rien)
    v.verifier("le choix est en cours", (jeu.lire("wDlgPhase"), jeu.lire("wDlgResultat")), (DLG_CHOIX, DLG_EN_COURS))
    v.verifier("question toujours la, ligne 1", ligne_boite(jeu, 0), "Que faites-vous ?".ljust(18))
    v.verifier("reponse 0, ligne 2, avec le curseur", reponse(jeu, 1), (CURSEUR, "Je note"))
    v.verifier("reponse 1, ligne 3, sans curseur", reponse(jeu, 2), (ESPACE, "Je préviens"))
    v.verifier("un seul curseur, sur la reponse 0", (curseurs(jeu), jeu.lire("wChoixCurseur"), jeu.lire("wChoixNb")), ([1], 0, 2))
    v.verifier("la boite est ouverte", jeu.lire("hBoite"), 1)
    jeu.photo("T18-question-et-reponses")
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", "T18-question-et-reponses.png"),
                os.path.join(CAPTURES, "T18-question-et-reponses.png"))
    jeu.fin()


def test_curseur_bouge_boucle_et_valide(v):
    jeu = demarrer()
    lancer(jeu, "essai_choix")
    attendre_choix(jeu)
    presser(jeu, "down")
    v.verifier("bas : le curseur est sur la reponse 1", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (1, [2]))
    v.verifier("bas : l'ancien curseur est efface", reponse(jeu, 1), (ESPACE, "Je note"))
    presser(jeu, "down")
    v.verifier("bas depuis la derniere : il boucle a la premiere", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (0, [1]))
    presser(jeu, "up")
    v.verifier("haut depuis la premiere : il boucle a la derniere", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (1, [2]))
    presser(jeu, "up")
    v.verifier("haut : la premiere", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (0, [1]))
    presser(jeu, "left")
    presser(jeu, "right")
    v.verifier("gauche et droite ne font rien", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (0, [1]))
    # B ne fait rien : on ne peut pas refuser de repondre
    presser(jeu, "down")
    presser(jeu, "b")
    jeu.attendre(10)
    v.verifier("B : toujours dans le choix, boite ouverte, curseur ou il etait",
               (jeu.lire("wDlgPhase"), jeu.lire("wDlgResultat"), jeu.lire("hBoite"), jeu.lire("wChoixCurseur")),
               (DLG_CHOIX, DLG_EN_COURS, 1, 1))
    # start et select non plus
    presser(jeu, "start")
    presser(jeu, "select")
    v.verifier("start et select : rien", (jeu.lire("wDlgPhase"), jeu.lire("wDlgResultat")), (DLG_CHOIX, DLG_EN_COURS))
    # A valide la reponse pointee (la 1)
    presser(jeu, "a")
    jeu.attendre(5)
    v.verifier("A : fini avec choix", jeu.lire("wDlgResultat"), DLG_FINI_CHOIX)
    v.verifier("A : la reponse choisie est la 1", jeu.lire("wDlgReponse"), 1)
    v.verifier("A : la boite est fermee et on rend la main", (jeu.lire("hBoite"), jeu.lire("hEtat")), (0, ETAT_EXPLORATION))
    jeu.fin()


def test_la_premiere_reponse_validee_est_la_0(v):
    jeu = demarrer()
    lancer(jeu, "essai_choix")
    attendre_choix(jeu)
    jeu.pb.memory[jeu.adresse("wDlgReponse")] = 7           # une valeur d'avant : elle doit etre remplacee
    presser(jeu, "a")
    jeu.attendre(5)
    v.verifier("A tout de suite : la reponse 0 (le curseur demarre sur la premiere)", jeu.lire("wDlgReponse"), 0)
    jeu.fin()


def test_touches_ignorees_juste_apres_l_apparition(v):
    """A tape trop vite (ou martele) ne valide pas a l'aveugle : pendant la garde, les touches sont ignorees."""
    jeu = demarrer()
    lancer(jeu, "essai_choix")
    assert attendre_phase(jeu, DLG_CHOIX, 400)
    presser(jeu, "a", 1)
    v.verifier("A pendant la garde : le choix continue", (jeu.lire("wDlgPhase"), jeu.lire("wDlgResultat")), (DLG_CHOIX, DLG_EN_COURS))
    jeu.attendre(GARDE + 3)
    presser(jeu, "a")
    jeu.attendre(3)
    v.verifier("A apres la garde : valide", jeu.lire("wDlgResultat"), DLG_FINI_CHOIX)
    jeu.fin()


def test_trois_reponses_la_question_d_abord_puis_a(v):
    """3 reponses : la question ne tient pas avec elles. Elle reste a l'ecran (fleche), A fait place aux reponses."""
    jeu = demarrer()
    lancer(jeu, "essai_choix3")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    assert attendre_phase(jeu, DLG_ATTENTE)
    jeu.attendre(3)
    v.verifier("la question est a l'ecran", ligne_boite(jeu, 0), "Que faites-vous ?".ljust(18))
    v.verifier("pas encore de reponse (pas de curseur)", (curseurs(jeu), jeu.lire("wDlgSortie")), ([], 2))
    appuyer_a(jeu)
    attendre_choix(jeu)
    v.verifier("reponse 0 : curseur", reponse(jeu, 0), (CURSEUR, "Je note"))
    v.verifier("reponse 1", reponse(jeu, 1), (ESPACE, "Je préviens"))
    v.verifier("reponse 2", reponse(jeu, 2), (ESPACE, "J'attends"))
    v.verifier("la fleche « suite » est redevenue le bord du bas",
               case_fenetre(jeu, 18, 4)[0], TUILE_BORD_BAS)
    jeu.photo("T18-trois-reponses")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T18-trois-reponses.png"),
                os.path.join(CAPTURES, "T18-trois-reponses.png"))
    for attendu in (1, 2, 0):
        presser(jeu, "down")
        v.verifier(f"bas : curseur sur {attendu}", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (attendu, [attendu]))
    presser(jeu, "up")
    v.verifier("haut depuis 0 : boucle a la derniere (2)", (jeu.lire("wChoixCurseur"), curseurs(jeu)), (2, [2]))
    presser(jeu, "a")
    jeu.attendre(3)
    v.verifier("A : reponse 2", (jeu.lire("wDlgReponse"), jeu.lire("wDlgResultat")), (2, DLG_FINI_CHOIX))
    jeu.fin()


def test_question_de_deux_lignes_et_deux_reponses(v):
    jeu = demarrer()
    lancer(jeu, "essai_choix2l")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    assert attendre_phase(jeu, DLG_ATTENTE)
    jeu.attendre(3)
    v.verifier("question ligne 1", ligne_boite(jeu, 0), "Vous avez vu".ljust(18))
    v.verifier("question ligne 2", ligne_boite(jeu, 1), "quelque chose ?".ljust(18))
    appuyer_a(jeu)
    attendre_choix(jeu)
    v.verifier("reponses sur les lignes 1 et 2", (reponse(jeu, 0), reponse(jeu, 1)), ((CURSEUR, "Oui, un scooter"), (ESPACE, "Non, rien")))
    v.verifier("la 3e ligne est vide (l'ancienne question est effacee)", ligne_boite(jeu, 2).strip(), "")
    presser(jeu, "down")
    presser(jeu, "a")
    jeu.attendre(3)
    v.verifier("reponse 1 validee", jeu.lire("wDlgReponse"), 1)
    jeu.fin()


def test_apres_un_choix_un_autre_texte_est_propre(v):
    """Le choix ne laisse rien derriere lui : la boite se rouvre propre pour un autre texte."""
    jeu = demarrer()
    lancer(jeu, "essai_choix3")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    assert attendre_phase(jeu, DLG_ATTENTE)
    appuyer_a(jeu)
    attendre_choix(jeu)
    presser(jeu, "a")
    jeu.attendre(5)
    lancer(jeu, "essai_court")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("l'autre texte : ligne 1", ligne_boite(jeu, 0), "Oui, c'est ça !".ljust(18))
    v.verifier("l'autre texte : plus de curseur ni de reponse", (ligne_boite(jeu, 1).strip(), ligne_boite(jeu, 2).strip(), curseurs(jeu)), ("", "", []))
    jeu.fin()


# ------------------------------------------------------------------ les scripts
def num(nom):
    n = ts.numero_texte(nom)
    return [n & 255, n >> 8]


def lbl(adr):
    return [adr & 255, adr >> 8]


def choisir(jeu, i, trois=True):
    """Dans un script qui a lance un texte a choix : fait defiler la question (A) puis choisit la reponse i."""
    assert attendre_phase_s(jeu, DLG_ECRIT, 300)
    appuyer_a(jeu)
    if trois:
        assert attendre_phase_s(jeu, DLG_ATTENTE)
        appuyer_a(jeu)
    attendre_choix(jeu)
    for _ in range(i):
        presser(jeu, "down")
    presser(jeu, "a")
    jeu.attendre(3)


def script_a_trois_suites():
    """choix + selon 3 etiquettes ; chaque suite dit un texte different puis donne 0, 1 ou 2 points."""
    principal = 3 + 8
    s0 = [SC_DIRE] + num("essai_court") + [SC_POINTS, 0, SC_FIN]
    s1 = [SC_DIRE] + num("essai_pause") + [SC_POINTS, 1, SC_FIN]
    s2 = [SC_DIRE] + num("essai_accueil") + [SC_POINTS, 2, SC_FIN]
    a0 = ADR + principal
    a1 = a0 + len(s0)
    a2 = a1 + len(s1)
    return ([SC_CHOIX] + num("essai_choix3") + [SC_SELON, 3] + lbl(a0) + lbl(a1) + lbl(a2)) + s0 + s1 + s2


def essai_habitant(octets):
    return ts.Essai([th.entree(th.P_HABITANT, 9, 12, script=ADR)], {ADR: octets})


def test_chaque_reponse_mene_a_sa_suite_et_donne_ses_points(v):
    attendu = [("Oui, c'est ça !", 0), ("Un instant…", 1), ("Bonjour, je suis", 2)]
    for i, (ligne, pts) in enumerate(attendu):
        e = essai_habitant(script_a_trois_suites())
        jeu = e.jeu
        v.verifier(f"reponse {i} : on part de 0 point", jeu.lire("wPointsMission"), 0)
        ts.appuyer_a(jeu)
        choisir(jeu, i)
        v.verifier(f"reponse {i} : wDlgReponse", jeu.lire("wDlgReponse"), i)
        v.verifier(f"reponse {i} : le script reste le chef", jeu.lire("hEtat"), ETAT_SCRIPT)
        v.verifier(f"reponse {i} : pas de point avant la fin de la suite", jeu.lire("wPointsMission"), 0)
        assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
        jeu.attendre(3)
        v.verifier(f"reponse {i} : la bonne suite parle", ligne_boite(jeu, 0), ligne.ljust(18))
        ts.finir_script(jeu)
        v.verifier(f"reponse {i} : exploration", (jeu.lire("hEtat"), jeu.lire("hBoite")), (ETAT_EXPLORATION, 0))
        v.verifier(f"reponse {i} : {pts} point(s)", jeu.lire("wPointsMission"), pts)
        e.fin()


def test_selon_sans_etiquette_pour_la_reponse_continue(v):
    # 3 reponses mais 2 etiquettes : la reponse 2 n'a pas de suite propre, le script continue derriere la table (points 7)
    principal = 3 + 2 + 4 + 2 + 1
    a0 = ADR + principal
    s0 = [SC_POINTS, 1, SC_FIN]
    a1 = a0 + len(s0)
    s1 = [SC_POINTS, 2, SC_FIN]
    octets = [SC_CHOIX] + num("essai_choix3") + [SC_SELON, 2] + lbl(a0) + lbl(a1) + [SC_POINTS, 7, SC_FIN] + s0 + s1
    for i, pts in enumerate((1, 2, 7)):
        e = essai_habitant(octets)
        ts.appuyer_a(e.jeu)
        choisir(e.jeu, i)
        e.jeu.attendre(10)
        v.verifier(f"reponse {i} : {pts} point(s), script fini", (e.jeu.lire("wPointsMission"), e.jeu.lire("hEtat")), (pts, ETAT_EXPLORATION))
        e.fin()


def test_choix_sur_un_texte_sans_choix_donne_la_reponse_0(v):
    a0 = ADR + 3 + 2 + 4
    octets = [SC_CHOIX] + num("essai_court") + [SC_SELON, 2] + lbl(a0) + lbl(a0 + 3) \
        + [SC_POINTS, 1, SC_FIN] + [SC_POINTS, 9, SC_FIN]
    e = essai_habitant(octets)
    e.jeu.pb.memory[e.jeu.adresse("wDlgReponse")] = 1       # valeur d'avant : `choix` la remet a 0
    ts.appuyer_a(e.jeu)
    assert attendre_phase_s(e.jeu, DLG_ECRIT, 300)
    ts.finir_script(e.jeu)
    v.verifier("texte sans choix : reponse 0, suite 0 (1 point)", (e.jeu.lire("wDlgReponse"), e.jeu.lire("wPointsMission")), (0, 1))
    e.fin()


def test_points_addition_zero_plafond_et_lecture(v):
    octets = [SC_POINTS, 3, SC_POINTS, 0, SC_POINTS, 4, SC_FIN]
    e = essai_habitant(octets)
    jeu = e.jeu
    jeu.pb.memory[jeu.adresse("wPointsMission")] = 5          # InitPoints doit remettre a zero
    res = th.appeler(jeu, "InitPoints")
    v.verifier("InitPoints remet a zero", jeu.lire("wPointsMission"), 0)
    ts.appuyer_a(jeu)
    jeu.attendre(10)
    v.verifier("points 3, points 0, points 4 : 7", jeu.lire("wPointsMission"), 7)
    res = th.appeler(jeu, "LirePoints")
    v.verifier("LirePoints rend la valeur dans A", res["A"], 7)
    e.fin()
    e = essai_habitant([SC_POINTS, 200, SC_POINTS, 100, SC_POINTS, 0, SC_FIN])
    ts.appuyer_a(e.jeu)
    e.jeu.attendre(10)
    v.verifier("200 + 100 : plafonne a 255", e.jeu.lire("wPointsMission"), 255)
    e.fin()


def test_rien_ne_s_affiche_pour_les_points(v):
    """`points` ne rend pas la main et n'ouvre aucune boite : le script finit tout de suite."""
    e = essai_habitant([SC_POINTS, 1, SC_FIN])
    ts.appuyer_a(e.jeu)
    e.jeu.attendre(3)
    v.verifier("points : pas de boite, retour a l'exploration", (e.jeu.lire("hBoite"), e.jeu.lire("hEtat")), (0, ETAT_EXPLORATION))
    e.fin()


def test_le_gendarme_ne_bouge_pas_pendant_le_choix(v):
    e = essai_habitant(script_a_trois_suites())
    jeu = e.jeu
    ts.appuyer_a(jeu)
    assert attendre_phase_s(jeu, DLG_ECRIT, 300)
    appuyer_a(jeu)
    assert attendre_phase_s(jeu, DLG_ATTENTE)
    appuyer_a(jeu)
    attendre_choix(jeu)
    avant = jeu.position()
    presser(jeu, "left", 10)
    presser(jeu, "right", 10)
    v.verifier("croix gauche/droite : il ne bouge pas", jeu.position(), avant)
    e.fin()


# ------------------------------------------------------------------ le vrai dialogue du bourg
def vers_le_client(jeu):
    """Va dans BOURG-02 (par le bord est de BOURG-01) puis se place contre le client et lui parle."""
    for y in range(0, 130, 6):
        ts.placer(jeu, 142, y, 3)
        jeu.tenir("right", 8)
        jeu.attendre(100)
        if jeu.lire("wEcranNum") != 0:
            break
    assert jeu.lire("wEcranNum") == 1, "on n'a pas pu passer dans BOURG-02"
    ts.placer(jeu, 84, 82, 3)
    ts.appuyer_a(jeu)


def parcourir_jusqu_au_choix(jeu):
    """Fait defiler les boites du client avec A jusqu'a ce que le choix apparaisse."""
    for _ in range(400):
        if jeu.lire("wDlgPhase") == DLG_CHOIX and jeu.lire("hEtat") == ETAT_SCRIPT:
            break
        if jeu.lire("wDlgPhase") == DLG_ATTENTE:
            appuyer_a(jeu)
        jeu.attendre(4)
    else:
        raise AssertionError("le choix du client n'est jamais apparu")
    jeu.attendre(GARDE + 3)


def test_le_vrai_dialogue_du_client(v):
    # La reponse commence par une boite de Timothee (« Je dis : a la / mairie ! » ou « brigade ! ») : on lit la 2e ligne, dans le texte
    # du jeu (jamais recopiee : la relecture litteraire l'a deja changee une fois).
    textes_attendus = {i: (textes.charger_textes(DONNEES).par_nom[n].boites[0].lignes[1].strip(), i)
                       for i, n in enumerate(("bourg02_pf_mairie", "bourg02_pf_brigade"))}
    for i, (ligne, pts) in textes_attendus.items():
        jeu = demarrer()
        vers_le_client(jeu)
        jeu.attendre(5)
        v.verifier(f"reponse {i} : le client parle (etat script)", jeu.lire("hEtat"), ETAT_SCRIPT)
        parcourir_jusqu_au_choix(jeu)
        v.verifier(f"reponse {i} : la question est visible avec les reponses", ligne_boite(jeu, 0), "Que faire ?".ljust(18))
        v.verifier(f"reponse {i} : reponses", (reponse(jeu, 1), reponse(jeu, 2)), ((CURSEUR, "À la mairie"), (ESPACE, "À la brigade")))
        if i == 0:
            jeu.photo("T18-choix-du-client")
            shutil.copy(os.path.join(RACINE, "build", "tests", "T18-choix-du-client.png"),
                        os.path.join(CAPTURES, "T18-choix-du-client.png"))
        for _ in range(i):
            presser(jeu, "down")
        presser(jeu, "a")
        assert attendre_phase_s(jeu, DLG_ATTENTE, 300)
        jeu.attendre(3)
        v.verifier(f"reponse {i} : la bonne suite", ligne_boite(jeu, 1), ligne.ljust(18))
        ts.finir_script(jeu)
        v.verifier(f"reponse {i} : exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
        v.verifier(f"reponse {i} : {pts} point(s)", jeu.lire("wPointsMission"), pts)
        jeu.fin()
