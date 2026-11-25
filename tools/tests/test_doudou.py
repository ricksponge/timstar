"""OUTILS de marche pour les tests des missions (marcher au pixel sur la collision lue dans la console, sortir par un bord, parler).

Ce fichier etait le test de « Le doudou perdu » du GENDARME (T22) : la mission est maintenant celle de TIMOTHEE (25 nov. 2026,
decision de l'auteur : un seul heros jouable) et son test est tools/tests/test_lea.py. Les 7 anciens tests du gendarme sont retires ;
les fonctions de marche restent ici parce que test_acces_bourg, test_college, test_visite et test_banques_suite les utilisent.
"""
import os
import shutil
import sys
from collections import deque

from outils import RACINE, Jeu, lire_constantes, taper_si_coffre
import test_carnet as tk
import test_drapeaux as td
import test_missions as tm
import test_scripts as ts
import test_textes as tt_
from test_textes import demarrer

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402

CAPTURES = os.path.join(RACINE, "docs", "captures")
SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
_ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_SCRIPT, ETAT_TRANSITION, ETAT_FIN_MISSION = (
    _ETATS[n] for n in ("ETAT_EXPLORATION", "ETAT_SCRIPT", "ETAT_TRANSITION", "ETAT_FIN_MISSION"))
DR = td.DR
M = tm.numero_mission("doudou_perdu")
AUCUNE, FINIE = tm.AUCUNE, tm.FINIE
X_MAX, Y_MAX = 160 - 16, 144 - 16
E = {n: tm.numero_ecran(n) for n in ("BOURG_01", "BOURG_02", "BOURG_04", "BOURG_06", "INT_01", "INT_02")}
BAS, HAUT, GAUCHE, DROITE = "down", "up", "left", "right"
DELTA = {BAS: (0, 1), HAUT: (0, -1), GAUCHE: (-1, 0), DROITE: (1, 0)}


# ------------------------------------------------------------------ marcher
def collision(jeu):
    a = jeu.adresse("wCollision")
    return [jeu.pb.memory[a + i] & 1 for i in range(360)]


def libre(coll, x, y):
    """Comme EstLibre (src/joueur.asm) : les 4 coins des pieds (x+4..x+11, y+8..y+15) sur des cases libres."""
    return all(not coll[(py // 8) * 20 + px // 8] for px in (x + 4, x + 11) for py in (y + 8, y + 15))


def chemin(coll, depart, but):
    """Le plus court chemin (liste de positions, pixel par pixel) du depart au but, ou None."""
    if not (0 <= but[0] <= X_MAX and 0 <= but[1] <= Y_MAX) or not libre(coll, *but):
        return None
    vus = {depart: None}
    file = deque([depart])
    while file:
        p = file.popleft()
        if p == but:
            out = []
            while p is not None:
                out.append(p)
                p = vus[p]
            return out[::-1]
        for dx, dy in DELTA.values():
            q = (p[0] + dx, p[1] + dy)
            if q not in vus and 0 <= q[0] <= X_MAX and 0 <= q[1] <= Y_MAX and libre(coll, *q):
                vus[q] = p
                file.append(q)
    return None


def direction(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    return {v: k for k, v in DELTA.items()}[d]


def marcher(jeu, but):
    """Va au pixel `but` en appuyant sur la croix. Rend False si aucun chemin n'existe.
    La croix relachee compte encore une image : on relit donc la position et on recalcule le chemin apres chaque
    trait droit, jusqu'a etre exactement sur `but`."""
    assert jeu.lire("hEtat") == ETAT_EXPLORATION, "on ne marche qu'en exploration"
    coll = collision(jeu)
    for _ in range(40):
        if jeu.position() == but:
            jeu.attendre(2)
            return True
        c = chemin(coll, jeu.position(), but)
        if c is None:
            return False
        d = direction(c[0], c[1])
        j = 1
        while j < len(c) - 1 and direction(c[j], c[j + 1]) == d:
            j += 1
        jeu.pb.button_press(d)
        arret = c[j - 1] if j >= 2 else None   # la croix relachee compte encore une image : on la lache un pas avant
        for _ in range(400):
            jeu.pb.tick(1)
            if jeu.position() == (arret or c[j]):
                break
        jeu.pb.button_release(d)
        jeu.pb.tick(1)
    raise AssertionError(f"le gendarme n'arrive pas en {but} : il est en {jeu.position()}")


def attendre_ecran_numero(jeu, numero, images=400):
    for _ in range(images):
        if jeu.lire("hEtat") == ETAT_EXPLORATION and jeu.lire("wEcranNum") == numero:
            jeu.attendre(8)
            return True
        jeu.pb.tick(1)
    return False


def pousser(jeu, d, vers):
    """Pousse la croix vers d (contre un bord ou une porte) jusqu'a etre dans l'ecran numero `vers`."""
    jeu.pb.button_press(d)
    for _ in range(200):
        jeu.pb.tick(1)
        if jeu.lire("hEtat") == ETAT_TRANSITION:
            break
    jeu.pb.button_release(d)
    assert attendre_ecran_numero(jeu, vers), f"on n'est pas arrive dans l'ecran {vers} (ecran {jeu.lire('wEcranNum')})"


def sortir(jeu, bord, coordonnee, vers):
    """Marche jusqu'au bord de l'ecran (a la hauteur ou a la colonne donnee) puis le franchit."""
    but = {DROITE: (X_MAX, coordonnee), GAUCHE: (0, coordonnee), HAUT: (coordonnee, 0), BAS: (coordonnee, Y_MAX)}[bord]
    assert marcher(jeu, but), f"pas de chemin jusqu'au bord {bord} ({but}) dans l'ecran {jeu.lire('wEcranNum')}"
    pousser(jeu, bord, vers)


def entrer(jeu, but, vers):
    """Marche devant une porte (case libre juste devant) puis pousse la croix vers le haut, contre elle."""
    assert marcher(jeu, but), f"pas de chemin jusqu'a {but}"
    pousser(jeu, HAUT, vers)


def parler(jeu, col, ligne, taille=2):
    """Va se tenir contre le personnage dont le coin haut gauche est la case (col, ligne), le regarde, tape A.
    `taille` : 2 pour un personnage de 16 x 16, 1 pour le doudou (une seule case)."""
    x0, y0, t = col * 8, ligne * 8, taille * 8
    candidats = [((x0 + t - 4, y0), GAUCHE), ((x0 - 12, y0), DROITE), ((x0, y0 + t - 8), HAUT), ((x0, y0 - 16), BAS)]
    coll = collision(jeu)
    for but, regard in candidats:
        dx, dy = DELTA[regard]
        avant = (but[0] - 4 * dx, but[1] - 4 * dy)       # on arrive en marchant vers lui : le gendarme le regarde
        if libre(coll, *but) and chemin(coll, jeu.position(), avant) is not None:
            assert marcher(jeu, avant)
            assert marcher(jeu, but)
            ts.appuyer_a(jeu)
            jeu.attendre(5)
            assert jeu.lire("hEtat") == ETAT_SCRIPT, f"le personnage ({col}, {ligne}) n'a pas parle"
            return
    raise AssertionError(f"personne ne peut etre approche en ({col}, {ligne})")


# ------------------------------------------------------------------ lire l'etat
def drapeau(jeu, nom):
    return td.leve(jeu, DR["DR_" + nom.upper()])


def drapeaux(jeu):
    """Les drapeaux de la mission qui sont leves, dans l'ordre du fichier."""
    return [n for n in ("pris", "sophie", "girard", "nadia", "au_sol", "trouve", "rendu", "fini") if drapeau(jeu, "doudou_" + n)]


def mission(jeu):
    return tm.etat_mission(jeu)


def carnet(jeu, nom=None):
    """Ouvre le carnet (Start), lit titre, etape et notes, le referme (B). Rend (titre, etape, notes)."""
    tk.ouvrir(jeu)
    assert jeu.lire("hEtat") == tk._ETATS["ETAT_CARNET"], "le carnet ne s'ouvre pas"
    if nom:
        tk.copier_capture(jeu, nom)
    titre = tk.texte(jeu, 3)
    etape = " ".join(t for t in (tk.texte(jeu, 6), tk.texte(jeu, 7)) if t)
    notes = []
    for k in range(4):
        a, b = tk.texte(jeu, 9 + 2 * k, 2), tk.texte(jeu, 10 + 2 * k)
        if a and "ien encore" not in a:
            notes.append((a.lstrip("-") + " " + b).strip())
    jeu.tenir("b", 3)
    jeu.attendre(5)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION
    return titre, etape, notes


def dialogue(jeu, reponses=()):
    tm.jouer_dialogue(jeu, list(reponses))
    jeu.attendre(5)


def ecran_de_fin(jeu, niveau):
    """Apres le dernier mot de Marchand : l'ecran de fin. Rend ce qu'il affiche ; le ferme avec A."""
    v = {}
    assert tm.attendre_ecran(jeu, tm.FM_ATTENTE), "l'ecran de fin n'arrive jamais"
    jeu.attendre(3)
    while jeu.lire("wFmVisible") != 1:
        jeu.attendre(1)
    v["entete"] = tm.texte_rangee(jeu, tm.RANGEE_ENTETE).strip()
    v["nom"] = tm.texte_rangee(jeu, tm.RANGEE_NOM).strip()
    v["titre"] = tm.texte_rangee(jeu, tm.RANGEE_TITRE).strip()
    v["niveau"] = tm.texte_rangee(jeu, tm.RANGEE_NIVEAU).strip()
    v["bilan"] = [tm.texte_rangee(jeu, tm.RANGEE_BILAN + i).strip() for i in range(3)]
    v["etoiles"] = sum(1 for k in range(3) if tm.palette(jeu, k) == tm.OR)
    v["photo"] = f"T22-fin-niveau{niveau}"
    jeu.photo(v["photo"])
    shutil.copy(os.path.join(RACINE, "build", "tests", v["photo"] + ".png"), os.path.join(CAPTURES, v["photo"] + ".png"))
    for _ in range(600):
        if jeu.lire("hEtat") == ETAT_FIN_MISSION and jeu.lire("wFmPhase") == tm.FM_ATTENTE and jeu.lire("wFmGarde") == 0:
            jeu.tenir("a", 3)
        if jeu.lire("hEtat") != ETAT_FIN_MISSION:
            break
        jeu.pb.tick(1)
    assert jeu.lire("hEtat") != ETAT_FIN_MISSION, "l'ecran de fin ne se ferme pas"
    return v


def donnees_du_bilan(niveau):
    """Les trois lignes de bilan ecrites dans donnees/missions/doudou.txt pour ce niveau."""
    with open(os.path.join(DONNEES, "missions", "doudou.txt"), encoding="utf-8") as f:
        for ligne in f:
            if ligne.startswith(f"bilan {niveau} "):
                return [t.strip() for t in ligne[len(f"bilan {niveau} "):].split("|")]
    raise AssertionError(f"pas de bilan {niveau}")


def donnees_de_la_mission():
    ms = {m.nom: m for m in tm.missions.charger_missions(tm.DONNEES, police=tm.POLICE)}
    return ms["doudou_perdu"]


# ------------------------------------------------------------------ les trajets (les ecrans du bourg)
# Les coordonnees de bord et de porte viennent des fichiers donnees/ecrans/*.txt (sorties : lignes 12 a 15 de la route,
# sentier colonnes 17-18, rues colonnes 9-10 ; la porte de la brigade est en colonnes 9-10, ligne 8).
def b1_vers_b2(jeu):
    sortir(jeu, DROITE, 96, E["BOURG_02"])


def b2_vers_b4(jeu):
    sortir(jeu, HAUT, 72, E["BOURG_04"])


def b4_vers_b2(jeu):
    sortir(jeu, BAS, 72, E["BOURG_02"])


def b2_vers_b1(jeu):
    sortir(jeu, GAUCHE, 96, E["BOURG_01"])


def b1_vers_b6(jeu):
    sortir(jeu, HAUT, 136, E["BOURG_06"])


def b6_vers_b1(jeu):
    sortir(jeu, BAS, 136, E["BOURG_01"])


def b6_vers_b4(jeu):
    sortir(jeu, DROITE, 80, E["BOURG_04"])


def b4_vers_b6(jeu):
    sortir(jeu, GAUCHE, 80, E["BOURG_06"])


def b1_vers_bureau(jeu):
    entrer(jeu, (72, 64), E["INT_01"])           # la porte de la brigade, depuis la case juste devant
    entrer(jeu, (112, 24), E["INT_02"])          # la porte du fond de l'accueil, vers le bureau


# Les personnages (colonne, ligne de leur coin haut gauche), lus dans les fichiers d'ecran
LEA, SOPHIE = (6, 9), (12, 9)
GIRARD = (14, 10)
NADIA = (12, 11)
DOUDOU = (16, 6)
MARCHAND, COLLIN = (6, 5), (11, 5)


def verifier_les_donnees_de_position(v):
    """Les positions ci-dessus sont celles des fichiers d'ecran (si un fichier change, ce test le dit)."""
    ecrans, _, _, _ = cartes.charger_ecrans(DONNEES)
    attendu = {"BOURG-04": {"lea": LEA, "garnier": SOPHIE}, "BOURG-02": {"girard": GIRARD}, "BOURG-06": {"nadia": NADIA},
               "BOURG-01": {"doudou": DOUDOU}, "INT-02": {"marchand": MARCHAND, "collin": COLLIN}}
    for ident, persos in attendu.items():
        lus = {p["nom"]: (p["col"], p["ligne"]) for p in ecrans[ident].persos}
        for nom, pos in persos.items():
            v.verifier(f"{ident} : {nom} est en {pos} dans le fichier d'ecran", lus.get(nom), pos)
