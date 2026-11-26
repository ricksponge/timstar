"""T69 : le college et les deux maisons de Timothee PARLENT, et on y va a pied.

Le test MARCHE pour de vrai (comme test_doudou.py) : il cherche un chemin au pixel sur la collision lue dans la console,
appuie sur la croix, pousse contre les bords et les portes, parle avec A. Rien n'est place en memoire, sauf la case de
depart (la chambre ou l'on commence : on traverse une vraie transition de porte pour y arriver).

Ce qu'on verifie :
  - les deux trajets : depuis chez papa (INT-07, MOU-01, MOU-03, MOU-05...) et depuis chez maman (INT-09, MOU-02, MOU-03,
    MOU-05...), a pied, jusqu'au bureau de Lise, et Lise parle (une capture de chaque, regardee par l'auteur du ticket) ;
  - le lien avec la ville : la rame de la station du T10 (BOURG-12) mene au parvis (MOU-05), et le banc de l'arret ramene ;
  - chaque personnage du college dit, boite par boite, le texte du fichier (donnees/textes/college.txt) ;
  - les plaques, le panneau, le plan et l'enseigne se lisent avec A (src/lecture.asm), pas avec un autre bouton ;
  - les reponses des choix (Louane, Octave, Lise, Ryan) donnent la bonne suite, et se tromper ne coute aucun point ;
  - les deux maisons : le sac de sport, le cahier, la feuille que Ryan prete (une seule fois).
Les numeros d'ecran, de texte, d'etat et de drapeau sont LUS dans les sources, jamais recopies.
"""
import os
import shutil
import sys

from outils import RACINE, lire_constantes
import test_doudou as dd
import test_drapeaux as td
import test_missions as tm
import test_scripts as ts
import test_textes as tt_
from test_ecran import appeler
from test_transition import attendre_fin

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
_ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_SCRIPT = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_SCRIPT"]
_DLG = lire_constantes(os.path.join(SRC, "dialogue.asm"), r"DLG_[A-Z_]+")
DLG_ATTENTE, DLG_CHOIX = _DLG["DLG_ATTENTE"], _DLG["DLG_CHOIX"]
COTE_PORTE = lire_constantes(os.path.join(SRC, "transition.asm"), r"COTE_PORTE")["COTE_PORTE"]
BANQUE_SCRIPTS_SUITE = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_SCRIPTS_SUITE")["BANQUE_SCRIPTS_SUITE"]
BAS, HAUT, GAUCHE, DROITE = dd.BAS, dd.HAUT, dd.GAUCHE, dd.DROITE
TEXTES = textes.charger_textes(DONNEES)
DR = td.DR
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVP_[A-Z_]+")
ZONE_HAUTE = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ZONE_HAUTE_OCTET|ZONE_HAUTE_DECALAGE")
ECRANS = ("INT_07", "INT_09", "INT_11", "MOU_01", "MOU_02", "MOU_03", "MOU_05", "MOU_06", "MOU_07", "MOU_08", "MOU_09",
          "MOU_10", "MOU_11", "MOU_12", "BOURG_12")
E = {n: tm.numero_ecran(n) for n in ECRANS}


# ------------------------------------------------------------------ petits outils
def pos(col, ligne):
    """Position (x, y) du heros dont les pieds sont exactement sur la case (col, ligne)."""
    return max(0, min(144, 8 * col - 4)), max(0, min(128, 8 * ligne - 8))


def aller_dans(jeu, ident, col, ligne):
    """Met le jeu dans l'ecran `ident`, sur la case (col, ligne), par la vraie transition d'une porte (comme DetecterPorte)."""
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")], m[jeu.adresse("wTrArrLigne")] = col, ligne
    appeler(jeu, "LancerTransition", A=E[ident], C=COTE_PORTE)
    jeu.attendre(2)
    attendre_fin(jeu)
    assert jeu.lire("wEcranNum") == E[ident], f"on n'est pas dans {ident}"
    jeu.attendre(8)


def par_la_porte(jeu, depuis, d, vers):
    """Marche jusqu'a la case `depuis` (pixels des pieds), puis pousse la croix vers d contre la porte."""
    assert dd.marcher(jeu, depuis), f"pas de chemin jusqu'a {depuis} dans l'ecran {jeu.lire('wEcranNum')}"
    dd.pousser(jeu, d, E[vers])


def par_le_bord(jeu, bord, coordonnee, vers):
    dd.sortir(jeu, bord, coordonnee, E[vers])


def _octet_propre(jeu, nom):
    """L'adresse et le masque d'un drapeau PROPRE (octet de drapeau 128 et plus) dans le bloc du personnage joue."""
    octet = DR["DR_" + nom.upper()]
    k = octet - 128
    if octet < 128:                                   # 25 nov. 2026 (ticket PLACE) : la zone haute (octets 64 a 127) designe des propres de decalage 127 a 190
        assert octet >= ZONE_HAUTE["ZONE_HAUTE_OCTET"], f"{nom} n'est pas un drapeau propre"
        k = ZONE_HAUTE["ZONE_HAUTE_DECALAGE"] + octet - ZONE_HAUTE["ZONE_HAUTE_OCTET"]
    return jeu.adresse("wSauvePerso") + SV["SVP_DRAPEAUX"] + k // 8, 1 << (k % 8)


def drapeau(jeu, nom):
    a, bit = _octet_propre(jeu, nom)
    return bool(jeu.pb.memory[a] & bit)


def fixer(jeu, nom, leve=True):
    a, bit = _octet_propre(jeu, nom)
    jeu.pb.memory[a] = (jeu.pb.memory[a] | bit) if leve else (jeu.pb.memory[a] & ~bit & 0xFF)


def lignes(jeu):
    """Les 3 lignes de la boite, lues sur l'ecran. Une tuile qui n'est pas une lettre (la fleche d'une reponse) se lit « > »."""
    return ["".join(tt_.CODE_VERS_CAR.get(tt_.case_fenetre(jeu, 1 + k, 1 + i)[0], ">") for k in range(18)).strip()
            for i in range(3)]


def attendues(nom):
    """Les boites d'un texte du fichier : liste de listes de lignes (les lignes vides retirees)."""
    return [[l.strip() for l in b.lignes if l.strip()] for b in TEXTES.par_nom[nom].boites]


def parcourir(jeu, reponses=(), capture=None):
    """Fait defiler le dialogue en cours : rend la liste des boites VUES (lignes lues sur l'ecran) quand elles sont ecrites,
    et le nombre de choix faits. A pour continuer, bas puis A pour les reponses (liste de numeros)."""
    vus, faits = [], 0
    jeu.attendre(3)
    for _ in range(3000):
        e = jeu.lire("hEtat")
        if e == ETAT_EXPLORATION:
            break
        phase = jeu.lire("wDlgPhase")
        if e == ETAT_SCRIPT and jeu.lire("hBoite") == 1 and phase in (DLG_ATTENTE, DLG_CHOIX):
            lu = [l for l in lignes(jeu) if l]
            if not vus or vus[-1] != lu:
                vus.append(lu)
                if capture and len(vus) == 1:
                    prendre_photo(jeu, capture)        # la capture : la premiere boite est a l'ecran, le personnage derriere
            if phase == DLG_CHOIX:
                jeu.attendre(tm.tc.GARDE + 3)
                for _ in range(reponses[faits]):
                    tm.tc.presser(jeu, "down")
                tm.tc.presser(jeu, "a")
                faits += 1
            else:
                jeu.tenir("a", 2)
        jeu.attendre(4)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION, "le script ne finit pas"
    jeu.attendre(5)
    return vus, faits


def regarder(jeu, d):
    """Tourne le heros vers d sans bouger (il est deja contre l'obstacle) : une pression courte de la croix."""
    jeu.tenir(d, 2)


def lire_zone(jeu, a_pied, d):
    """Va se tenir sur `a_pied` (pixels), regarde vers d, tape A : le script de la zone doit demarrer."""
    assert dd.marcher(jeu, a_pied), f"pas de chemin jusqu'a {a_pied}"
    regarder(jeu, d)
    ts.appuyer_a(jeu)
    jeu.attendre(5)
    assert jeu.lire("hEtat") == ETAT_SCRIPT, f"rien ne se lit en {a_pied} vers {d}"


def dire_au_perso(jeu, col, ligne, nom, reponses=()):
    """Parle au personnage dont le coin haut gauche est (col, ligne) et verifie que les boites sont celles du texte `nom`."""
    dd.parler(jeu, col, ligne)
    vus, faits = parcourir(jeu, reponses)
    return vus, faits


def prendre_photo(jeu, nom):
    """Capture agrandie x3 dans build/tests ET docs/captures (a regarder)."""
    jeu.photo(nom)
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(CAPTURES, nom + ".png"))


def verifier_boites(v, nom_test, vus, nom_texte):
    """Les boites VUES commencent par celles du texte `nom_texte` (donnees/textes), mot pour mot, ligne par ligne.
    Un texte qui finit par {choix} est suivi d'une boite de reponses (la premiere marquee « > ») : on la verifie aussi.
    Rend les boites qui restent (la suite : le texte de la reponse choisie)."""
    voulu = attendues(nom_texte)
    boites = TEXTES.par_nom[nom_texte].boites
    v.verifier(f"{nom_test} : les boites du texte {nom_texte}", vus[:len(voulu)], voulu)
    reste = vus[len(voulu):]
    if boites[-1].choix:
        rep = [texte for texte, _ in boites[-1].reponses]
        v.verifier(f"{nom_test} : les reponses proposees", reste[:1], [[">" + rep[0]] + rep[1:]])
        reste = reste[1:]
    return reste


def dit(v, nom_test, jeu, col, ligne, nom_texte, reponse=None, suite=None):
    """Parle au personnage (col, ligne) : ses boites sont celles de `nom_texte` ; si le texte pose une question, on repond
    `reponse` (0, 1, 2) et la suite est celle du texte `suite`. Rend (boites vues, nombre de choix faits)."""
    dd.parler(jeu, col, ligne)
    vus, faits = parcourir(jeu, [] if reponse is None else [reponse])
    reste = verifier_boites(v, nom_test, vus, nom_texte)
    if suite is not None:
        v.verifier(f"{nom_test} : la reponse {reponse} donne le texte {suite}", reste, attendues(suite))
    else:
        v.verifier(f"{nom_test} : rien apres le texte", reste, [])
    v.verifier(f"{nom_test} : le jeu est revenu a l'exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    return vus, faits


def lu_a_la_zone(v, nom_test, jeu, a_pied, d, nom_texte):
    """Se tient sur `a_pied`, regarde vers d, tape A : le panneau (declencheur mode=a) dit `nom_texte`."""
    lire_zone(jeu, a_pied, d)
    vus, _ = parcourir(jeu)
    verifier_boites(v, nom_test, vus, nom_texte)
    v.verifier(f"{nom_test} : le jeu est revenu a l'exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)


def etat_visite_finie(jeu):
    """T77 : ces ecrans servent d'abord a l'episode 1 (« La visite », juin). Ces tests parlent du college de la RENTREE : on pose donc
    ce que la visite laisse derriere elle (ses drapeaux, ses deux missions finies), un seul endroit pour tous les tests d'ici.
    Sans cela, Louane, Samia, Malo... diraient leurs textes de la visite (tools/tests/test_visite.py les verifie)."""
    for nom in ("visite_grille_pris", "visite_panneau", "visite_samia", "visite_grille_fini", "visite_lieux_pris", "visite_vs",
                "visite_infirmerie", "visite_cdi", "visite_toilettes", "visite_self", "visite_lieux_tout", "visite_lieux_fini",
                "quatre_fini", "coin_fini", "retard_fini", "parler_fini", "aider_fini", "karate_fini", "foot_fini", "vest_fini",
                "plan_fini", "rythme_fini", "roles_fini", "pain_fini"):   # 25 nov. 2026 (episode 9) : les quatre dernieres missions sont finies elles aussi
        # M2 : les adultes proposent leurs missions des le debut (plus de visite obligatoire) ; ici elles sont finies, pour tester leurs textes ordinaires de la rentree
        fixer(jeu, nom)


def demarrer_dans(ident, col, ligne):
    jeu = tt_.demarrer()
    etat_visite_finie(jeu)
    aller_dans(jeu, ident, col, ligne)
    return jeu


# ------------------------------------------------------------------ les deux trajets, a pied
CHEMIN = ("INT_07", "MOU_01", "MOU_03", "MOU_05", "MOU_06", "MOU_07", "MOU_08", "MOU_12")


def du_parvis_au_bureau_de_lise(jeu, vus_ecrans):
    """De MOU-05 (le parvis) a MOU-12 (le bureau de Lise), a pied : la grille, la cour, la porte du hall, la porte de Lise."""
    def note():
        vus_ecrans.append(jeu.lire("wEcranNum"))
    par_le_bord(jeu, HAUT, 68, "MOU_06"); note()
    par_le_bord(jeu, HAUT, 68, "MOU_07"); note()
    par_la_porte(jeu, pos(4, 5), HAUT, "MOU_08"); note()
    par_la_porte(jeu, pos(14, 4), HAUT, "MOU_12"); note()


def lise_d_avant(v, nom_test, jeu, nom_texte, reponses=(1,), suite=None, capture=None):
    """SIMPL-C : parler a Lise lance « Je respire » des la 1re visite (test_respire.py). La Lise d'AVANT (sa visite, sa question, son
    « re-bonjour », son compteur college_lise_bureau_vu) reste celle qu'on obtient quand une AUTRE mission est en cours et qu'on repond « Non »
    a « On change de mission ? » : on pose donc une autre mission en cours, on repond Non (reponses[0] = 1), puis le reste des reponses."""
    fixer(jeu, "portes_pris")
    dd.parler(jeu, 12, 7)
    vus, _ = parcourir(jeu, list(reponses), capture=capture)
    reste = verifier_boites(v, nom_test + " : la garde", vus, "changer_mission")
    voulu = attendues(nom_texte)
    v.verifier(f"{nom_test} : les boites du texte {nom_texte}", reste[:len(voulu)], voulu)
    if suite is not None:
        reste = verifier_boites(v, nom_test, reste, nom_texte)
        v.verifier(f"{nom_test} : la reponse donne le texte {suite}", reste, attendues(suite))
    v.verifier(f"{nom_test} : le jeu est revenu a l'exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)


def test_a_pied_depuis_chez_papa_jusqu_a_lise(v):
    """Chez papa (INT-07) : la porte du bas, la rue Paul Rivet, le passage, la rue du college, le parvis, la grille, la cour,
    le hall, la porte ouverte de Lise. Puis Lise parle (premiere visite)."""
    jeu = demarrer_dans("INT_07", 9, 15)
    vus_ecrans = [jeu.lire("wEcranNum")]
    par_la_porte(jeu, pos(9, 15), BAS, "MOU_01"); vus_ecrans.append(jeu.lire("wEcranNum"))
    par_le_bord(jeu, HAUT, 68, "MOU_03"); vus_ecrans.append(jeu.lire("wEcranNum"))
    par_le_bord(jeu, HAUT, 68, "MOU_05"); vus_ecrans.append(jeu.lire("wEcranNum"))
    du_parvis_au_bureau_de_lise(jeu, vus_ecrans)
    v.verifier("chez papa : les ecrans traverses, a pied, dans l'ordre", vus_ecrans, [E[n] for n in CHEMIN[:4] + CHEMIN[4:]])
    lise_d_avant(v, "chez papa : Lise (1re visite)", jeu, "college_lise_visite", capture="T69-chez-papa-lise")
    v.verifier("chez papa : Lise se souvient de la visite", drapeau(jeu, "college_lise_vue"), True)
    jeu.fin()


def test_a_pied_depuis_chez_maman_jusqu_a_lise(v):
    """Chez maman (INT-09) : le cahier sur la table, la porte du bas, le square, le trottoir vers la gauche (l'AUTRE chemin :
    on arrive par la droite de la rue du college), le parvis ; Ryan prete une feuille ; la grille, la cour, le hall, Lise."""
    jeu = demarrer_dans("INT_09", 9, 15)
    lu_a_la_zone(v, "chez maman : le cahier", jeu, pos(8, 8), BAS, "oubli_cahier")
    v.verifier("chez maman : le cahier oublie est retenu", drapeau(jeu, "maison_cahier_oublie"), True)
    vus_ecrans = [jeu.lire("wEcranNum")]
    par_la_porte(jeu, pos(9, 15), BAS, "MOU_02"); vus_ecrans.append(jeu.lire("wEcranNum"))
    par_le_bord(jeu, GAUCHE, 8, "MOU_03"); vus_ecrans.append(jeu.lire("wEcranNum"))
    v.verifier("chez maman : on arrive dans la rue du college par la DROITE", jeu.position()[0] > 100, True)
    par_le_bord(jeu, HAUT, 68, "MOU_05"); vus_ecrans.append(jeu.lire("wEcranNum"))
    dit(v, "chez maman : Ryan, 1re fois", jeu, 6, 10, "college_ryan_parvis")
    dit(v, "chez maman : Ryan prete une feuille", jeu, 6, 10, "oubli_college_feuille")
    v.verifier("chez maman : la feuille est prise", drapeau(jeu, "college_feuille_prise"), True)
    du_parvis_au_bureau_de_lise(jeu, vus_ecrans)
    v.verifier("chez maman : les ecrans traverses, a pied, dans l'ordre",
               vus_ecrans, [E[n] for n in ("INT_09", "MOU_02", "MOU_03", "MOU_05", "MOU_06", "MOU_07", "MOU_08", "MOU_12")])
    lise_d_avant(v, "chez maman : Lise", jeu, "college_lise_visite", capture="T69-chez-maman-lise")
    jeu.fin()


# ------------------------------------------------------------------ la ville et le parvis
def test_la_rame_mene_au_parvis_et_le_banc_ramene(v):
    """BOURG-12 (la station du T10) : pousser contre la rame mene au parvis (MOU-05) ; le banc de l'arret ramene a la station."""
    jeu = demarrer_dans("BOURG_12", 8, 7)
    par_la_porte(jeu, pos(8, 7), HAUT, "MOU_05")
    v.verifier("la rame : on arrive sur le parvis", jeu.lire("wEcranNum"), E["MOU_05"])
    par_la_porte(jeu, pos(1, 12), HAUT, "BOURG_12")
    v.verifier("le banc : on revient a la station", jeu.lire("wEcranNum"), E["BOURG_12"])
    jeu.fin()


# ------------------------------------------------------------------ les personnages et les panneaux
def test_les_plaques_de_rue_se_lisent_avec_a(v):
    jeu = demarrer_dans("MOU_01", 5, 8)
    lu_a_la_zone(v, "plaque de la rue Paul Rivet", jeu, pos(14, 8), HAUT, "plaque_rue_paul_rivet")
    jeu.fin()
    jeu = demarrer_dans("MOU_02", 5, 9)
    lu_a_la_zone(v, "plaque du square", jeu, pos(9, 13), HAUT, "plaque_square_francois_rude")
    jeu.fin()


def test_a_ailleurs_ne_lit_rien(v):
    """A au milieu de la rue, ou le dos tourne a la plaque : aucun script."""
    jeu = demarrer_dans("MOU_01", 5, 8)
    assert dd.marcher(jeu, pos(14, 8))
    regarder(jeu, BAS)
    ts.appuyer_a(jeu)
    ts.rien_ne_se_passe(v, jeu, "A le dos tourne a la plaque")
    jeu.fin()


def test_le_panneau_le_plan_et_l_enseigne_se_lisent(v):
    jeu = demarrer_dans("MOU_05", 9, 13)
    lu_a_la_zone(v, "panneau du parvis", jeu, pos(9, 9), HAUT, "college_panneau")
    jeu.fin()
    jeu = demarrer_dans("MOU_07", 9, 14)
    lu_a_la_zone(v, "enseigne du self", jeu, pos(16, 5), HAUT, "college_porte_self")
    jeu.fin()
    jeu = demarrer_dans("MOU_08", 9, 15)
    lu_a_la_zone(v, "plan du hall", jeu, pos(12, 10), HAUT, "college_plan")
    jeu.fin()


def test_chaque_personnage_du_college_dit_son_texte(v):
    essais = [
        ("MOU_05", (9, 13), 6, 10, "college_ryan_parvis", "Ryan"),
        ("MOU_06", (9, 15), 13, 10, "college_samia_grille", "Samia"),
        ("MOU_07", (9, 14), 6, 6, "college_malo_cour", "Malo"),
        ("MOU_07", (9, 14), 11, 7, "college_agathe_cour", "Agathe"),
        ("MOU_08", (9, 15), 6, 4, "college_karim_hall", "Karim"),
        ("MOU_09", (9, 15), 6, 5, "college_hugo_couloir", "Hugo"),
        ("MOU_10", (9, 15), 7, 4, "college_chartier_classe", "Chartier"),
        ("MOU_11", (9, 15), 12, 6, "college_lila_self", "Lila"),
    ]
    # Paquet A : quatre de ces personnages portent maintenant une mission (donnees/scripts/{trois_portes,cahier_oublie,oser_demander,
    # premier_plateau}.asm). Leur PREMIERE parole est testee dans test_paquet_a.py ; ici ils sont tels qu'apres leur mission (drapeau pose) :
    # Karim, Mme Chartier et Lila redisent leur texte d'avant ; Hugo dit sa phrase de fin de mission.
    # A3 et A9 (paquet A, suite) : Samia porte « Le mot de retard » ; Karim porte aussi « A qui parler ? » (test_paquet_a3_a9.py).
    apres_la_mission = {"Karim": ("oser_fini", "parler_fini"), "Hugo": ("portes_fini",), "Chartier": ("cahier_fini",), "Lila": ("plateau_fini",),
                        "Samia": ("retard_fini",)}
    for ident, (c, l), pc, pl, texte, nom in essais:
        jeu = demarrer_dans(ident, c, l)
        for drapeau_fini in apres_la_mission.get(nom, ()):
            fixer(jeu, drapeau_fini)
        dit(v, nom, jeu, pc, pl, "portes_hugo_fini" if nom == "Hugo" else texte)
        jeu.fin()


def test_les_choix_donnent_la_bonne_suite_et_ne_coutent_rien(v):
    cas = [
        ("MOU_05", (9, 13), 12, 10, "college_louane_parvis", ["college_louane_moi_aussi", "college_louane_un_peu", "college_louane_ca_va"]),
        ("MOU_10", (9, 15), 12, 8, "college_octave_place", ["college_octave_oui", "college_octave_devant", "college_octave_sais_pas"]),
    ]
    for ident, (c, l), pc, pl, texte, suites in cas:
        jeu = demarrer_dans(ident, c, l)
        pts = jeu.lire("wPointsMission")
        for k, suite in enumerate(suites):
            dit(v, f"{texte} reponse {k}", jeu, pc, pl, texte, reponse=k, suite=suite)
        v.verifier(f"{texte} : aucun point gagne ni perdu", jeu.lire("wPointsMission"), pts)
        jeu.fin()


def test_les_deuxiemes_fois(v):
    """Samia, Malo, Karim et Ryan disent autre chose la fois suivante ; Lise : visite, question, puis bonjour."""
    jeu = demarrer_dans("MOU_06", 9, 15)
    fixer(jeu, "retard_fini")               # A3 : Samia porte « Le mot de retard » ; ici, apres sa mission (voir test_paquet_a3_a9.py)
    dit(v, "Samia 1", jeu, 13, 10, "college_samia_grille")
    dit(v, "Samia 2", jeu, 13, 10, "college_samia_grille_bis")
    jeu.fin()
    jeu = demarrer_dans("MOU_07", 9, 14)
    dit(v, "Malo 1", jeu, 6, 6, "college_malo_cour")
    dit(v, "Malo 2", jeu, 6, 6, "college_malo_cour_bis")
    jeu.fin()
    jeu = demarrer_dans("MOU_08", 9, 15)
    fixer(jeu, "oser_fini")                 # paquet A : Karim porte « Oser demander » ; ici, apres sa mission (voir test_paquet_a.py)
    fixer(jeu, "parler_fini")               # A9 : puis « A qui parler ? », finie aussi (voir test_paquet_a3_a9.py)
    dit(v, "Karim 1", jeu, 6, 4, "college_karim_hall")
    dit(v, "Karim 2", jeu, 6, 4, "college_karim_numeros")
    jeu.fin()
    jeu = demarrer_dans("MOU_05", 9, 13)
    dit(v, "Ryan 1", jeu, 6, 10, "college_ryan_parvis")
    dit(v, "Ryan 2 (pas de cahier oublie) : la question du soir", jeu, 6, 10, "ryan_ou_dors", reponse=0, suite="ryan_ou_dors_papa")
    dit(v, "Ryan 3", jeu, 6, 10, "ryan_ou_dors", reponse=1, suite="ryan_ou_dors_maman")
    jeu.fin()
    jeu = demarrer_dans("MOU_12", 9, 15)
    lise_d_avant(v, "Lise 1", jeu, "college_lise_visite")
    lise_d_avant(v, "Lise 2", jeu, "college_lise_bureau", reponses=(1, 1), suite="college_lise_bruit")
    lise_d_avant(v, "Lise 3", jeu, "college_lise_bis")
    jeu.fin()


def test_le_sac_de_sport_chez_papa(v):
    jeu = demarrer_dans("INT_11", 9, 15)
    lu_a_la_zone(v, "le sac de sport", jeu, pos(5, 8), GAUCHE, "oubli_sac_sport")
    jeu.fin()


def test_les_scripts_du_college_sont_en_seconde_banque(v):
    """Chaque script du fichier est dans la banque BANQUE_SCRIPTS_SUITE (lu dans le fichier .sym)."""
    jeu = tt_.demarrer()
    noms = [n for n in jeu.symboles if n.startswith("Script_College") or n.startswith("Script_Plaque")
            or n.startswith("Script_Oubli") or n.startswith("Script_Matin") or n == "Script_CheminCarrefour"]
    v.verifier("les scripts du college existent", len(noms) >= 20, True)
    v.verifier("tous en banque BANQUE_SCRIPTS_SUITE", {jeu.symboles[n][0] for n in noms}, {BANQUE_SCRIPTS_SUITE})
    jeu.fin()


def test_un_objet_regarde_ne_porte_aucun_nom_de_locuteur(v):
    """T70 : le sac de sport et le cahier oublies s'affichent sans personne a l'ecran : la boite n'a pas de nom
    (la ligne `[nom]` n'a pas de locuteur et la premiere ligne est « @ »)."""
    chemin = os.path.join(RACINE, "donnees", "textes", "deux_maisons.txt")
    lignes = open(chemin, encoding="utf-8").read().split("\n")
    for nom in ("oubli_sac_sport", "oubli_cahier"):
        i = lignes.index(f"[{nom}]") if f"[{nom}]" in lignes else -1
        v.verifier(f"{nom} : l'en-tete n'a pas de locuteur", i >= 0, True)
        v.verifier(f"{nom} : premiere ligne « @ »", lignes[i + 1] if i >= 0 else None, "@")
