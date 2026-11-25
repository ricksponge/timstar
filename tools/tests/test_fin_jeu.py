"""T85 : la fin du jeu est BRANCHEE sur le vrai episode 1 de Timothee. On joue la partie depuis l'allumage, avec les vraies
touches, SANS aucun appeler_rom ni aucun octet ecrit a la main.

Chemin joue : titre (Start) -> la chambre de Timothee -> la porte, la rue, le parvis du college -> episode 1 « La visite » (carton,
mission 1 : le panneau, Samia, Malo ; coffre ; mission 2 : Karim, le plan, Lila, Malo ; coffre ; scene du bus) -> ecran de fin
d'episode (SANS « A suivre ») -> coffre dore -> fin douce -> la lettre des parents (six boites, celles du fichier) -> l'etoile
(l'ecran du tresor) -> l'exploration.

M1 (25 novembre 2026) : la fin ne vient plus « apres le dernier episode » mais a 70 % des missions de l'eleve, dans n'importe quel ordre
(src/episode.asm, FinJeuControler, appelee par CmdFin ; le script de la scene : Script_FinDuJeu, src/scripts_lettre.asm).
Ce que ce fichier garde :
  - sur une COPIE du jeu ou les episodes 2 a 6 de l'eleve n'ont pas de mission (le total est alors 2 : la visite), la scene finale se joue
    aux vraies touches des que la 2e mission est finie : ecran de fin, coffre, scene du bus, fin d'episode, coffre dore, fin douce, lettre,
    etoile. Si le moteur ne lance plus Script_FinDuJeu (la ligne `call FinJeuControler` de CmdFin), le test ECHOUE ;
  - sur le VRAI jeu (15 missions), finir l'episode 1 (2 sur 15) ne termine PAS le jeu : « A suivre », aucune lettre, aucune etoile ;
  - les ordres libres, la 11e mission, « une fois gagnee, elle reste gagnee » et « une mission de plus recule la fin » sont dans
    test_missions_libres.py.
Les numeros d'etat, de phase, de drapeau sont LUS dans les sources. On attend des ETATS, avec des limites en images.
Captures : docs/captures/T85-*.png (a regarder).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes, intro_attend

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402
import test_college as tc  # noqa: E402
import test_drapeaux as td  # noqa: E402
import test_episodes as te  # noqa: E402
import test_visite as tv  # noqa: E402
from test_lettre import a_l_objet, boites_du_fichier, objet  # noqa: E402
from test_textes import DLG_ATTENTE, ligne_boite  # noqa: E402

SRC = os.path.join(RACINE, "src")
CAPTURES = os.path.join(RACINE, "docs", "captures")
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
NOM_ETAT = {v: k for k, v in ETAT.items()}
P6 = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"P6_[A-Z]+")
ECE = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_[A-Z_]+")
DR = td.DR
LIMITE_FIN = 9000      # images pour la derniere scene (Malo, le bus, la fin d'episode, la fin douce, la lettre, l'etoile)
EPISODE_2 = "eleve_02_la_veille"


def capture(j, nom):
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(j.photo(nom), os.path.join(CAPTURES, f"{nom}.png"))


def a_suivre_affiche(j):
    """La rangee ECE_R_SUITE de l'ecran de fin porte-t-elle du texte ? (une rangee vide n'a qu'une seule tuile)"""
    tuiles = {int(j.pb.tilemap_background[c, ECE["ECE_R_SUITE"]]) for c in range(1, 19)}
    return len(tuiles) > 1


def du_titre_a_la_chambre(j, v, avec_captures):
    """Start au titre, puis (tant que l'ecran de choix existe) A, jusqu'a l'exploration. Rien n'est force."""
    from test_titre import jusqu_a_l_ecran_titre
    jusqu_a_l_ecran_titre(j, v)
    if avec_captures:
        capture(j, "T85-1-titre")
    j.tenir("start", 3)
    for n in range(1200):
        if j.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        if intro_attend(j):
            j.tenir("b", 3)                    # INTRO-MUSIQUE : l'intro de la partie neuve ; B la saute (test_intro.py la joue en entier)
        j.pb.tick(1)
    v.verifier("le jeu arrive dans l'exploration avec les touches seules", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    j.attendre(20)


def jouer_la_fin(j, captures_sur_boite=None, avec_captures=True):
    """De la fin de l'episode a l'etoile. Rend (etats vus dans l'ordre, boites vues dans l'ordre).
    S'arrete a l'etoile (carnet, mode tresor) OU quand l'exploration revient (l'episode suivant a pris la main)."""
    vus, boites = [], []
    derniere_boite = None
    pris = set()
    calme = 0
    captures_sur_boite = captures_sur_boite or {}

    for n in range(LIMITE_FIN):
        etat = j.lire("hEtat")
        nom = NOM_ETAT.get(etat, str(etat))
        if not vus or vus[-1] != nom:
            vus.append(nom)
        if etat == ETAT["ETAT_CARNET"] and j.lire("wP6Mode") == P6["P6_TRESOR"]:
            return vus, boites
        # La commande `tresor` ferme le script (une courte image d'exploration) PUIS ouvre l'etoile : un retour a l'exploration
        # n'est « definitif » (l'episode suivant a pris la main, pas de fin du jeu) que s'il dure.
        calme = calme + 1 if (etat == ETAT["ETAT_EXPLORATION"] and "ETAT_FIN_EPISODE" in vus) else 0
        if calme > 60:
            return vus, boites
        attente = j.lire("wDlgPhase") == DLG_ATTENTE and j.lire("hBoite") == 1
        if attente and etat in (ETAT["ETAT_SCRIPT"], ETAT["ETAT_DIALOGUE"]):
            lues = [ligne_boite(j, k).rstrip() for k in range(3)]
            if not any(lues):
                j.pb.tick(1)       # la boite se vide entre deux pages : on attend qu'elle soit ecrite
                continue
            if lues != derniere_boite:
                derniere_boite = lues
                boites.append(lues)
                j.attendre(2)
                cle = tuple(lues)
                if avec_captures and cle in captures_sur_boite and cle not in pris:
                    pris.add(cle)
                    capture(j, captures_sur_boite[cle])
                j.tenir("a", 2)
            j.pb.tick(1)
            continue
        if etat == ETAT["ETAT_CARTON"] and j.lire("wEcPhase") == ECE["ECE_ATTENTE"]:
            j.tenir("a", 2)
        elif etat == ETAT["ETAT_FIN_MISSION"] and n % 40 == 0:
            j.tenir("a", 2)
        elif etat == ETAT["ETAT_FIN_EPISODE"] and j.lire("wEcPhase") == ECE["ECE_ATTENTE"]:
            if "fin_episode" not in pris:
                pris.add("fin_episode")
                j.attendre(ECE["ECE_GARDE"] + 4)
                while j.lire("wEcVisible") != 1:
                    j.attendre(1)
                if avec_captures:
                    capture(j, "T85-7-fin-episode")
                vus.append("A_SUIVRE=" + str(a_suivre_affiche(j)))
            j.tenir("a", 2)
        elif etat == ETAT["ETAT_COFFRE"] and n % 40 == 0:
            j.tenir("a", 2)
        j.pb.tick(1)
    raise AssertionError(f"la scene finale n'arrive pas a son terme en {LIMITE_FIN} images ; etats vus : {vus} ; boites : {boites}")


def jouer_l_episode_1(j, v, avec_captures=True):
    """Tout l'episode 1 avec les vraies touches, jusqu'a la derniere conversation avec Malo EXCLUE (la scene finale est
    jouee par `jouer_la_fin`). Part de la chambre, juste apres l'allumage."""
    v.verifier("on commence dans la chambre de Timothee (INT-10)", j.lire("wEcranNum"), tv.E["INT_10"])
    if avec_captures:
        capture(j, "T85-2-chambre")
    tv.aller_au_parvis(j)
    v.verifier("on arrive sur le parvis du college", j.lire("wEcranNum"), tv.E["MOU_05"])
    tv.parler_a(j, tv.LOUANE, photos={"carton": "T85-3-carton"} if avec_captures else None)
    v.verifier("l'episode 1 est en cours", j.lire("wEpisodeEnCours"), tv.EP)
    tv.lire_a(j, tc.pos(9, 9), tv.HAUT)
    tc.par_le_bord(j, tv.HAUT, 68, "MOU_06")
    tv.parler_a(j, tv.SAMIA)
    tc.fixer(j, "foot_fini")                                 # « Tir au but » (test_foot.py) : Malo ne le propose pas ici
    tc.fixer(j, "vest_fini")                                 # « Le vestiaire » (test_vestiaire.py) : idem
    tc.par_le_bord(j, tv.HAUT, 68, "MOU_07")
    tv.parler_a(j, tv.MALO, reponses=[1])
    tv.parler_a(j, tv.MALO)                                  # la mission 2
    tv.au_hall(j)
    tv.parler_a(j, tv.KARIM)
    tv.lire_a(j, tc.pos(12, 10), tv.HAUT)                    # CINQ-LIEUX : le plan se lit, aucune question
    tv.du_hall_a_la_cour(j)
    tv.au_self(j)
    v.verifier("la mission 1 est jouee, la 2e finit avec Lila (le dernier lieu, au self) : la derniere conversation est la sienne",
               (tv.etat_mission(j, tv.M1), tv.propre(j, "visite_lieux_tout")), (tv.FINIE, False))


def jouer_la_partie(v, rom=None, sym=None, avec_captures=True, captures_sur_boite=None):
    """Du titre jusqu'a la fin de la scene finale. Rend (le jeu, etats vus, boites vues)."""
    j = Jeu(depart="titre", **({"rom": rom, "sym": sym} if rom else {}))
    du_titre_a_la_chambre(j, v, avec_captures)
    jouer_l_episode_1(j, v, avec_captures)
    tv.aborder(j, *tv.LILA)                                  # la derniere conversation (CINQ-LIEUX : au self) : le plan plie, le bus, la fin
    vus, boites = jouer_la_fin(j, captures_sur_boite, avec_captures)
    return j, vus, boites


def fabriquer_la_copie_de_l_aventure_courte(dossier):
    """Copie du jeu OU LES EPISODES 2 A 6 DE L'ELEVE N'ONT PAS DE MISSION : le total est 2 (la visite), donc la fin (70 %) arrive des la
    2e mission (le jeu d'avant le jalon 4). Le vrai jeu range maintenant 15 missions : sa fin est jouee dans test_missions_libres.py."""
    for nom in ("src", "donnees", "tools", "Makefile"):
        a, b = os.path.join(RACINE, nom), os.path.join(dossier, nom)
        if os.path.isdir(a):
            shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__", "tests"))
        else:
            shutil.copy(a, b)
    chemin = os.path.join(dossier, "donnees", "episodes", "aventures.txt")
    lignes = open(chemin, encoding="utf-8").read().split("\n")
    sortie, courant = [], None
    for l in lignes:
        if l.startswith("["):
            courant = l.strip("[]")
        if l.startswith("missions ") and courant and courant.startswith("eleve_") and courant != "eleve_01_la_visite":
            continue
        sortie.append(l)
    open(chemin, "w", encoding="utf-8").write("\n".join(sortie))
    r = subprocess.run(["make"], cwd=dossier, capture_output=True, text=True)
    assert r.returncode == 0, f"la copie ne se fabrique pas :\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}"
    return os.path.join(dossier, "gendarme.gbc"), os.path.join(dossier, "build", "gendarme.sym")


def test_la_partie_se_joue_du_titre_a_l_etoile(v):
    t = textes.charger_textes(os.path.join(RACINE, "donnees"))
    douce = [b.lignes + [""] * (3 - len(b.lignes)) for b in t.par_nom["fin_douce"].boites]
    lettre_boites = [b + [""] * (3 - len(b)) for b in boites_du_fichier()]
    sur_boite = {tuple(douce[0]): "T85-8-fin-douce", tuple(lettre_boites[0]): "T85-9-lettre"}
    _, lettre = objet()

    dossier = tempfile.mkdtemp(prefix="t85c_")
    rom, sym = fabriquer_la_copie_de_l_aventure_courte(dossier)
    j, vus, boites = jouer_la_partie(v, rom=rom, sym=sym, captures_sur_boite=sur_boite)
    j.attendre(120)                  # l'etoile se dessine : on laisse le temps de la voir
    capture(j, "T85-10-etoile")

    ordre = [e for e in vus if e in ("ETAT_FIN_MISSION", "ETAT_COFFRE", "ETAT_FIN_EPISODE", "ETAT_CARNET")]
    v.verifier("les ecrans de la scene finale : fin de mission, coffre, fin d'episode, coffre dore, etoile",
               ordre, ["ETAT_FIN_MISSION", "ETAT_COFFRE", "ETAT_FIN_EPISODE", "ETAT_COFFRE", "ETAT_CARNET"])
    v.verifier("l'ecran de fin d'episode ne dit PAS « A suivre » (aucun episode avec des missions derriere)",
               "A_SUIVRE=False" in vus, True)
    v.verifier("les boites vues finissent par la fin douce puis les six boites de la lettre",
               boites[-(len(douce) + 6):], douce + lettre_boites)
    v.verifier("la fin douce ne contient ni le mot « fin », ni chiffre (date, age)",
               bool(re.search(r"\bfin\b|\d", " ".join(sum(douce, [])).lower())), False)
    v.verifier("l'objet « La lettre » est donne", a_l_objet(j, lettre.numero), True)
    v.verifier("le drapeau « aventure finie » est leve (par le script, apres la lettre)",
               td.leve(j, DR["DR_ELEVE_AVENTURE_FINIE"]), True)
    v.verifier("l'etoile est ouverte par le jeu (carnet, mode tresor)", j.lire("wP6Mode"), P6["P6_TRESOR"])
    v.verifier("plus aucun episode en cours", j.lire("wEpisodeEnCours"), 255)

    for _ in range(40):
        if j.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        j.tenir("a", 2)
    v.verifier("apres l'etoile : l'exploration", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    v.verifier("le tresor est marque lu", td.leve(j, DR["DR_TRESOR_VU"]), True)
    capture(j, "T85-11-apres")
    j.fin()
    shutil.rmtree(dossier, ignore_errors=True)


# ------------------------------------------------------------------ « la fin recule toute seule »
MISSION_BIDON = """; T85 : mission BIDON, fabriquee par test_fin_jeu.py dans une copie du jeu (jamais dans le depot).
[bidon_t85]
numero {numero}
titre Mission bidon
points 4
seuils 2 3
script PanneauNadia
etape 1 Premiere etape
bilan 3 Tres bien !
bilan 2 Pas mal.
bilan 1 A refaire.
"""


def fabriquer_une_copie_avec_une_mission_a_l_episode_2(dossier, en_plus=0):
    """(`en_plus` : autant de missions bidon de plus, dans l'episode 4, pour les tests de seuil : a 19 missions, UNE de plus ne recule plus la fin a 70 %.)
    Copie le jeu (sources et donnees seulement) dans `dossier`, ajoute UNE mission a l'episode 2 de l'eleve (une ligne `missions`
    et un fichier de mission : de la DONNEE, pas une ligne de code), fabrique la cartouche. Rend (rom, sym)."""
    for nom in ("src", "donnees", "tools", "Makefile"):
        a, b = os.path.join(RACINE, nom), os.path.join(dossier, nom)
        if os.path.isdir(a):
            shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__", "tests"))
        else:
            shutil.copy(a, b)
    pris = {int(m) for f in os.listdir(os.path.join(dossier, "donnees", "missions"))
            for m in re.findall(r"^numero (\d+)", open(os.path.join(dossier, "donnees", "missions", f), encoding="utf-8").read(), re.M)}
    libres = sorted(set(range(40)) - pris)[:1 + en_plus]
    for k, libre in enumerate(libres):
        with open(os.path.join(dossier, "donnees", "missions", "bidon_t85.txt" if k == 0 else f"bidon_t85_{k}.txt"), "w", encoding="utf-8") as f:
            f.write(MISSION_BIDON.format(numero=libre).replace("[bidon_t85]", "[bidon_t85]" if k == 0 else f"[bidon_t85_{k}]"))
    chemin = os.path.join(dossier, "donnees", "episodes", "aventures.txt")
    texte = open(chemin, encoding="utf-8").read()
    ancre = "missions mon_sac, le_sac_de_sport, je_respire\n"   # l'episode 2 a maintenant ses missions (jalon 4) : on en ajoute une
    assert texte.count(ancre) == 1 and EPISODE_2 in texte, "l'episode 2 de l'eleve a change : adapter le test"
    texte = texte.replace(ancre, ancre.rstrip("\n") + ", bidon_t85\n")
    if en_plus:
        ancre4 = "missions oser_demander, a_qui_parler, carnet_de_liaison\n"       # l'episode 4 (3 missions, 4 au plus)
        assert texte.count(ancre4) == 1 and en_plus == 1, "l'episode 4 de l'eleve a changé : adapter le test"
        texte = texte.replace(ancre4, ancre4.rstrip("\n") + ", bidon_t85_1\n")
    open(chemin, "w", encoding="utf-8").write(texte)
    r = subprocess.run(["make"], cwd=dossier, capture_output=True, text=True)
    assert r.returncode == 0, f"la copie ne se fabrique pas :\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}"
    return os.path.join(dossier, "gendarme.gbc"), os.path.join(dossier, "build", "gendarme.sym")


def test_finir_l_episode_1_ne_termine_pas_le_jeu(v):
    """M1 : sur le vrai jeu, la visite (2 missions sur 15) ne fait PAS la fin : « A suivre », on entre dans l'episode 2, ni lettre ni etoile."""
    j, vus, boites = jouer_la_partie(v, avec_captures=False)
    v.verifier("l'ecran de fin d'episode DIT « A suivre » (d'autres episodes ont des missions)", "A_SUIVRE=True" in vus, True)
    v.verifier("pas d'etoile : le jeu rend la main dans l'exploration", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    v.verifier("on est entre dans l'episode 2, tout seul", j.lire("wEpisodeEnCours"), te.constante_fabriquee("EP_ELEVE_02_LA_VEILLE"))
    v.verifier("la fin douce n'a pas ete dite", any(b == ["La journée est", "finie. Tu rentres.", "Rouxy t'attend."] for b in boites), False)
    v.verifier("le drapeau « aventure finie » reste baisse", td.leve(j, DR["DR_ELEVE_AVENTURE_FINIE"]), False)
    v.verifier("la lettre n'est pas donnee", a_l_objet(j, objet()[1].numero), False)
    v.verifier("aucun carnet de tresor ouvert", j.lire("hCarnet"), 0)
    j.fin()
