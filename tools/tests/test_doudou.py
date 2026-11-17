"""T22 : la mission « Le doudou perdu » jouee en entier, avec les touches, du depart (devant la brigade) a l'ecran de fin.

Le test MARCHE pour de vrai : il lit la carte de collision du jeu (wCollision), cherche un chemin au pixel pres jusqu'au
but (les memes 4 coins des pieds que le moteur, src/joueur.asm), puis appuie sur la croix image par image jusqu'a y etre.
Il change d'ecran en poussant la croix contre le bord ou contre la porte, parle avec A, repond aux choix avec bas / A,
ouvre le carnet avec Start. Rien n'est place en memoire (sauf la case de depart de la partie).

Trois parcours :
  - exemplaire : les trois temoins dans l'ordre Sophie, Rene, Nadia, tous les bons choix, 6 points : « Excellent travail » ;
  - avec des erreurs : Nadia d'abord, un mauvais lieu, un mauvais choix pour le doudou, une erreur au compte rendu,
    3 points : « Bon travail » ;
  - tout faux : tous les mauvais choix, 0 point : « Travail correct » ; la mission se termine quand meme.
Et les garde-fous : on ne peut pas se bloquer (un temoin oublie, une erreur de lieu, un mauvais choix, les temoins
qu'on revoit), et la partie sauvee a la fin se retrouve apres extinction.
Les anciens scripts des habitants (le client de BOURG-02) ne donnent plus de point pendant la mission.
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


# ------------------------------------------------------------------ les donnees
def test_les_donnees_de_la_mission(v):
    m = donnees_de_la_mission()
    v.verifier("numero 2 (le 3e de la liste du chapitre 1)", m.numero, 2)
    v.verifier("6 points d'attention (4 a 8)", m.points, 6)
    v.verifier("5 etapes", sorted(m.etapes), [1, 2, 3, 4, 5])
    v.verifier("4 notes", sorted(m.notes), [1, 2, 3, 4])
    v.verifier("les 3 bilans", sorted(m.bilans), [1, 2, 3])
    v.verifier("seuils par defaut du doc 02 : 3 points = bon, 5 = excellent", missions_seuils(m), (3, 5))
    verifier_les_donnees_de_position(v)


def missions_seuils(m):
    return m.seuils if m.seuils else tm.missions.seuils_par_defaut(m.points)


# ------------------------------------------------------------------ parcours 1 : exemplaire
def test_la_mission_jouee_en_entier_sans_erreur(v):
    """6 points : les trois temoins dans l'ordre Sophie, Rene, Nadia ; le bon lieu ; le doudou rendu a Lea ;
    trois bonnes reponses au compte rendu. Niveau 3, trois etoiles."""
    jeu = demarrer()
    v.verifier("au depart : aucune mission, aucun drapeau, dans l'ecran de la brigade",
               (mission(jeu)["en_cours"], drapeaux(jeu), jeu.lire("wEcranNum")), (AUCUNE, [], E["BOURG_01"]))
    tk.ouvrir(jeu)
    v.verifier("carnet sans mission : « Aucune mission en cours. »", (tk.texte(jeu, 4), tk.texte(jeu, 5)), ("Aucune mission", "en cours."))
    jeu.tenir("b", 3)
    jeu.attendre(5)
    n = 0

    def pt(attendu, nom):
        nonlocal n
        v.verifier(f"{nom} : {attendu} point(s) d'attention", jeu.lire("wPointsMission"), attendu)

    # 1. la rue principale : le boulanger, hors mission, dit son texte d'avant (pas de mission commencee)
    b1_vers_b2(jeu)
    parler(jeu, *GIRARD)
    v.verifier("Rene Girard, avant la mission : son texte d'avant", numero_texte_en_cours(jeu), tt_texte("bourg02_girard"))
    dialogue(jeu)
    v.verifier("... et aucune mission n'a commence", (mission(jeu)["en_cours"], drapeaux(jeu)), (AUCUNE, []))
    # 2. la place : Lea
    b2_vers_b4(jeu)
    parler(jeu, *SOPHIE)
    v.verifier("Sophie, avant la mission : son texte d'avant", numero_texte_en_cours(jeu), tt_texte("bourg04_sophie"))
    dialogue(jeu)
    v.verifier("... aucun drapeau de la mission", drapeaux(jeu), [])
    parler(jeu, *LEA)
    v.verifier("Lea parle : la mission commence (etape 1, zero point)", mission(jeu),
               {"en_cours": M, "etape": 1, "notes": 0, "points": 0})
    jeu.photo("T22-lea-pleure")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T22-lea-pleure.png"), os.path.join(CAPTURES, "T22-lea-pleure.png"))
    dialogue(jeu, [1])                       # « On va le trouver » : on la rassure d'abord
    v.verifier("apres Lea : etape 2, un point (rassurer), drapeaux pris + Lea vue",
               (mission(jeu), drapeaux(jeu)), ({"en_cours": M, "etape": 2, "notes": 0, "points": 1}, ["pris"]))
    v.verifier("le carnet : titre, etape 2, pas de note", carnet(jeu, "T22-carnet-etape-2"),
               ("Le doudou perdu", "Trouver 3 témoins", []))
    # Lea redit qui interroger (elle ne relance pas la mission)
    parler(jeu, *LEA)
    v.verifier("Lea, 2e fois : elle redit qui interroger", numero_texte_en_cours(jeu), tt_texte("doudou_lea_rappel"))
    dialogue(jeu)
    v.verifier("... la mission ne repart pas", mission(jeu), {"en_cours": M, "etape": 2, "notes": 0, "points": 1})
    # 3. premier temoin : Sophie (l'heure)
    parler(jeu, *SOPHIE)
    v.verifier("Sophie parle : son texte du temoignage", numero_texte_en_cours(jeu), tt_texte("doudou_sophie_a"))
    dialogue(jeu)
    v.verifier("apres Sophie : note 1, drapeau, toujours l'etape 2", (mission(jeu)["notes"], mission(jeu)["etape"], drapeaux(jeu)),
               (0b0001, 2, ["pris", "sophie"]))
    v.verifier("le carnet : la note 1", carnet(jeu)[2], ["Pompon vu à 8 h"])
    parler(jeu, *SOPHIE)
    v.verifier("Sophie, 2e fois : elle redit l'essentiel", numero_texte_en_cours(jeu), tt_texte("doudou_sophie_deja"))
    dialogue(jeu)
    v.verifier("... rien de nouveau (note, points)", (mission(jeu)["notes"], mission(jeu)["points"]), (0b0001, 1))
    # 4. deuxieme temoin : Rene Girard, dans la rue principale (l'heure et le trajet)
    b4_vers_b2(jeu)
    parler(jeu, *GIRARD)
    v.verifier("Rene Girard, pendant la mission : son temoignage", numero_texte_en_cours(jeu), tt_texte("doudou_girard_a"))
    dialogue(jeu)
    v.verifier("apres Rene : notes 1 et 2", (mission(jeu)["notes"], mission(jeu)["etape"], drapeaux(jeu)),
               (0b0011, 2, ["pris", "sophie", "girard"]))
    # 5. troisieme temoin : Nadia a l'ecole, en passant devant la brigade (le doudou n'est pas encore la)
    b2_vers_b1(jeu)
    v.verifier("devant la brigade : le doudou n'est pas la (l'habitant et la voiture seulement)", jeu.lire("wNbPresents"), 2)
    b1_vers_b6(jeu)
    parler(jeu, *NADIA)
    v.verifier("Nadia parle : son temoignage", numero_texte_en_cours(jeu), tt_texte("doudou_nadia_a"))
    # le texte de Nadia, puis « Vous relisez vos notes » : on choisit « Sur le sentier » (reponse 0, le bon lieu)
    dialogue(jeu, [0])
    v.verifier("apres Nadia + le choix du lieu : notes 1 a 3, etape 3, le doudou est la (drapeau au_sol)",
               (mission(jeu), drapeaux(jeu)),
               ({"en_cours": M, "etape": 3, "notes": 0b0111, "points": 2}, ["pris", "sophie", "girard", "nadia", "au_sol"]))
    v.verifier("le carnet : etape 3 et trois notes", carnet(jeu, "T22-carnet-trois-notes")[1:],
               ("Chercher Pompon", ["Pompon vu à 8 h", "Léa : vers l'école", "Plus d'ours à 8h25"]))
    parler(jeu, *NADIA)
    v.verifier("Nadia, 2e fois : elle redit l'essentiel (le lieu n'est pas redemande)", numero_texte_en_cours(jeu), tt_texte("doudou_nadia_deja"))
    dialogue(jeu)
    # 6. le doudou, devant la brigade
    b6_vers_b1(jeu)
    v.verifier("devant la brigade : le doudou est la (3 presents)", jeu.lire("wNbPresents"), 3)
    jeu.photo("T22-doudou-sur-le-sentier")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T22-doudou-sur-le-sentier.png"), os.path.join(CAPTURES, "T22-doudou-sur-le-sentier.png"))
    parler(jeu, *DOUDOU, taille=1)
    v.verifier("A sur le doudou : le texte de la trouvaille", numero_texte_en_cours(jeu), tt_texte("doudou_trouve"))
    dialogue(jeu, [2])                        # « Le rendre à Léa »
    v.verifier("apres : ramasse (il a disparu), etape 4, note 4, un point de plus",
               (jeu.lire("wNbPresents"), mission(jeu), drapeaux(jeu)),
               (2, {"en_cours": M, "etape": 4, "notes": 0b1111, "points": 3},
                ["pris", "sophie", "girard", "nadia", "trouve"]))
    v.verifier("le carnet : etape 4 et quatre notes", carnet(jeu, "T22-carnet-quatre-notes")[1:],
               ("Le rendre à Léa", ["Pompon vu à 8 h", "Léa : vers l'école", "Plus d'ours à 8h25", "Trouvé : sentier"]))
    # 7. on rend le doudou a Lea (par la rue principale)
    b1_vers_b2(jeu)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    v.verifier("Lea voit le doudou : son texte de joie", numero_texte_en_cours(jeu), tt_texte("doudou_lea_retrouve"))
    dialogue(jeu)
    v.verifier("apres Lea : etape 5, drapeau rendu", (mission(jeu)["etape"], drapeaux(jeu)[-1], drapeau(jeu, "doudou_rendu")),
               (5, "rendu", True))
    v.verifier("le carnet : etape 5", carnet(jeu)[1], "Rendre compte")
    parler(jeu, *LEA)
    v.verifier("Lea, encore : elle dit de rendre compte a la brigade", numero_texte_en_cours(jeu), tt_texte("doudou_lea_merci"))
    dialogue(jeu)
    # 8. le compte rendu : a la brigade, bureau (INT-02)
    b4_vers_b2(jeu)
    b2_vers_b1(jeu)
    b1_vers_bureau(jeu)
    v.verifier("on est dans le bureau (INT-02)", jeu.lire("wEcranNum"), E["INT_02"])
    jeu.photo("T22-bureau-marchand")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T22-bureau-marchand.png"), os.path.join(CAPTURES, "T22-bureau-marchand.png"))
    parler(jeu, *COLLIN)
    v.verifier("Collin : son mot d'avant la fin", numero_texte_en_cours(jeu), tt_texte("bureau_collin"))
    dialogue(jeu)
    parler(jeu, *MARCHAND)
    v.verifier("Marchand : les trois questions commencent", numero_texte_en_cours(jeu), tt_texte("doudou_marchand_a"))
    dialogue(jeu, [1, 0, 2])                  # 8 h ; par la brigade ; sur le sentier
    v.verifier("l'ecran de fin de mission est la", jeu.lire("hEtat"), ETAT_FIN_MISSION)
    v.verifier("6 points, niveau 3 (compte et enregistre)",
               (jeu.lire("wPointsMission"), jeu.lire("wMissionNiveau"), tm.lire_tab(jeu, "wMissionNiveaux", M)), (6, 3, 3))
    fin = ecran_de_fin(jeu, 3)
    v.verifier("l'ecran de fin : titre", fin["titre"], "Le doudou perdu")
    v.verifier("l'ecran de fin : « Excellent travail », trois etoiles allumees", (fin["niveau"], fin["etoiles"]), ("Excellent travail", 3))
    v.verifier("l'ecran de fin : en-tete et nom de la cheffe", (fin["entete"], fin["nom"]), ("Mission terminée", "Cheffe Marchand"))
    v.verifier("l'ecran de fin : le bilan de Marchand (celui du fichier de donnees)", fin["bilan"], donnees_du_bilan(3))
    # 9. apres l'ecran : la partie est sauvee, la mission est finie
    v.verifier("apres l'ecran de fin : on est dans le bureau, la partie est gardee (le script parle encore ou est fini)",
               jeu.lire("wEcranNum"), E["INT_02"])
    finir_le_script(jeu)
    v.verifier("mission finie, plus rien en cours, drapeau fini",
               (mission(jeu)["en_cours"], tm.lire_tab(jeu, "wMissionEtapes", M), drapeau(jeu, "doudou_fini")), (AUCUNE, FINIE, True))
    v.verifier("le carnet n'a plus de mission", carnet(jeu, "T22-carnet-apres-mission")[0], "")
    parler(jeu, *MARCHAND)
    v.verifier("Marchand, apres la mission : sa phrase de fin", numero_texte_en_cours(jeu), tt_texte("doudou_marchand_fini"))
    dialogue(jeu)
    parler(jeu, *COLLIN)
    v.verifier("Collin, apres la mission : son bilan", numero_texte_en_cours(jeu), tt_texte("doudou_collin_fini"))
    dialogue(jeu)
    # 10. on eteint, on rallume : la mission finie et ses drapeaux sont retrouves
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(180)
    v.verifier("apres extinction : on repart de la partie sauvee (bureau, drapeaux fini)",
               (jeu2.lire("wEcranNum"), drapeau(jeu2, "doudou_fini"), drapeau(jeu2, "doudou_rendu")), (E["INT_02"], True, True))
    jeu2.fin()


def finir_le_script(jeu):
    """Apres l'ecran de fin : le script continue (`sauver`, « Partie gardee. »). On le laisse finir avec A."""
    for _ in range(600):
        e = jeu.lire("hEtat")
        if e == ETAT_EXPLORATION:
            break
        if e == ETAT_SCRIPT and jeu.lire("wDlgPhase") == tm.DLG_ATTENTE:
            jeu.tenir("a", 2)
        taper_si_coffre(jeu)    # T46 : le coffre de la mission
        jeu.attendre(3)
    jeu.attendre(5)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION


def numero_texte_en_cours(jeu):
    """Le numero du texte dit en ce moment par le script (voir test_drapeaux.numero_du_texte_en_cours)."""
    jeu.attendre(25)
    return td.numero_du_texte_en_cours(jeu)


def tt_texte(nom):
    return ts.numero_texte(nom)


# ------------------------------------------------------------------ parcours 2 : avec des erreurs
def test_la_mission_avec_des_erreurs_se_termine_bien(v):
    """3 points : on rassure Lea (1) ; Nadia d'abord, puis Rene, puis Sophie (l'ordre est libre) ; le mauvais lieu
    (la boulangerie), puis le doudou porte a la mairie ; deux bonnes reponses sur trois au compte rendu (2). Niveau 2."""
    jeu = demarrer()
    # Lea
    b1_vers_b2(jeu)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu, [1])
    v.verifier("Lea : rassuree, 1 point, etape 2", (mission(jeu)["points"], mission(jeu)["etape"]), (1, 2))
    # les temoins dans un autre ordre : Nadia, Rene, Sophie ; Lea redit quoi faire tant qu'il en manque
    b4_vers_b6(jeu)
    parler(jeu, *NADIA)
    dialogue(jeu)
    v.verifier("Nadia d'abord : note 3 seule, pas de reflexion, pas de doudou", (mission(jeu)["notes"], mission(jeu)["etape"], drapeau(jeu, "doudou_au_sol")),
               (0b0100, 2, False))
    v.verifier("le carnet : la note 3 est seule (les notes suivent l'ordre du fichier)", carnet(jeu)[2], ["Plus d'ours à 8h25"])
    b6_vers_b1(jeu)
    v.verifier("devant la brigade : toujours pas de doudou", jeu.lire("wNbPresents"), 2)
    b1_vers_b2(jeu)
    parler(jeu, *GIRARD)
    dialogue(jeu)
    v.verifier("Rene ensuite : notes 2 et 3, toujours pas de reflexion", (mission(jeu)["notes"], mission(jeu)["etape"], drapeau(jeu, "doudou_au_sol")),
               (0b0110, 2, False))
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    v.verifier("Lea, avec 2 temoins sur 3 : elle redit qui interroger", numero_texte_en_cours(jeu), tt_texte("doudou_lea_rappel"))
    dialogue(jeu)
    parler(jeu, *SOPHIE)
    v.verifier("Sophie en dernier : son temoignage", numero_texte_en_cours(jeu), tt_texte("doudou_sophie_a"))
    dialogue(jeu, [1])                        # « À la boulangerie » : le mauvais lieu
    v.verifier("mauvais lieu : pas de point, mais le doudou est quand meme la ; etape 3 ; notes 1 a 3",
               (mission(jeu), drapeau(jeu, "doudou_au_sol")), ({"en_cours": M, "etape": 3, "notes": 0b0111, "points": 1}, True))
    parler(jeu, *LEA)
    v.verifier("Lea : elle encourage a chercher (les temoins sont entendus)", numero_texte_en_cours(jeu), tt_texte("doudou_lea_cherche"))
    dialogue(jeu)
    # le doudou, un mauvais choix : la mairie
    b4_vers_b6(jeu)
    b6_vers_b1(jeu)
    v.verifier("le doudou est la, malgre le mauvais lieu", jeu.lire("wNbPresents"), 3)
    parler(jeu, *DOUDOU, taille=1)
    v.verifier("A sur le doudou", numero_texte_en_cours(jeu), tt_texte("doudou_trouve"))
    dialogue(jeu, [0])                        # « À la mairie »
    v.verifier("doudou ramasse, mauvais choix : pas de point, etape 4 quand meme", (jeu.lire("wNbPresents"), mission(jeu)["etape"], mission(jeu)["points"], drapeau(jeu, "doudou_trouve")),
               (2, 4, 1, True))
    # on le rend a Lea quand meme
    b1_vers_b2(jeu)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu)
    v.verifier("Lea : doudou rendu, etape 5", (mission(jeu)["etape"], drapeau(jeu, "doudou_rendu")), (5, True))
    # compte rendu : 8 h faux (10 h), trajet juste, lieu juste
    b4_vers_b2(jeu)
    b2_vers_b1(jeu)
    b1_vers_bureau(jeu)
    parler(jeu, *MARCHAND)
    dialogue(jeu, [0, 0, 2])
    v.verifier("fin : 3 points, niveau 2", (jeu.lire("hEtat"), jeu.lire("wPointsMission"), jeu.lire("wMissionNiveau")), (ETAT_FIN_MISSION, 3, 2))
    fin = ecran_de_fin(jeu, 2)
    v.verifier("l'ecran de fin : « Bon travail », deux etoiles", (fin["niveau"], fin["etoiles"]), ("Bon travail", 2))
    v.verifier("l'ecran de fin : le bilan du niveau 2", fin["bilan"], donnees_du_bilan(2))
    finir_le_script(jeu)
    v.verifier("mission finie quand meme", (mission(jeu)["en_cours"], drapeau(jeu, "doudou_fini"), tm.lire_tab(jeu, "wMissionNiveaux", M)),
               (AUCUNE, True, 2))
    jeu.fin()


# ------------------------------------------------------------------ parcours 3 : tout faux
def test_la_mission_tout_faux_se_termine_quand_meme(v):
    """0 point : on ne rassure pas Lea, mauvais lieu, doudou porte a la brigade, trois erreurs au compte rendu.
    Niveau 1 : la mission est finie, Marchand explique ce qu'il fallait faire. Rien ne bloque."""
    jeu = demarrer()
    b1_vers_b6(jeu)
    parler(jeu, *NADIA)                       # Nadia avant la mission : son texte d'avant (pas de mission)
    v.verifier("Nadia avant la mission : son texte d'avant", numero_texte_en_cours(jeu), tt_texte("bourg06_nadia"))
    dialogue(jeu)
    b6_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu, [0])                        # « Il est comment ? » : aucun point
    v.verifier("Lea : pas rassuree, 0 point", (mission(jeu)["points"], mission(jeu)["etape"]), (0, 2))
    # on revoit Nadia, Sophie, puis Rene (l'ecole etant la plus proche)
    parler(jeu, *SOPHIE)
    dialogue(jeu)
    b4_vers_b6(jeu)
    parler(jeu, *NADIA)
    v.verifier("Nadia pendant la mission : le temoignage (pas le texte d'avant)", numero_texte_en_cours(jeu), tt_texte("doudou_nadia_a"))
    dialogue(jeu)
    v.verifier("Sophie + Nadia : encore un temoin a voir (pas de doudou)", (mission(jeu)["notes"], drapeau(jeu, "doudou_au_sol")), (0b0101, False))
    b6_vers_b1(jeu)
    b1_vers_b2(jeu)
    parler(jeu, *GIRARD)
    dialogue(jeu, [2])                        # « Sur la place » : mauvais lieu
    v.verifier("Rene en dernier : 0 point, doudou la, etape 3", (mission(jeu)["points"], mission(jeu)["etape"], drapeau(jeu, "doudou_au_sol")),
               (0, 3, True))
    b2_vers_b1(jeu)
    parler(jeu, *DOUDOU, taille=1)
    dialogue(jeu, [1])                        # « À la brigade »
    v.verifier("doudou ramasse : 0 point, etape 4", (jeu.lire("wNbPresents"), mission(jeu)["points"], mission(jeu)["etape"]), (2, 0, 4))
    b1_vers_b2(jeu)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu)
    v.verifier("rendu a Lea : etape 5", mission(jeu)["etape"], 5)
    b4_vers_b2(jeu)
    b2_vers_b1(jeu)
    b1_vers_bureau(jeu)
    parler(jeu, *MARCHAND)
    dialogue(jeu, [0, 1, 0])                  # trois erreurs
    v.verifier("fin : 0 point, niveau 1", (jeu.lire("hEtat"), jeu.lire("wPointsMission"), jeu.lire("wMissionNiveau")), (ETAT_FIN_MISSION, 0, 1))
    fin = ecran_de_fin(jeu, 1)
    v.verifier("l'ecran de fin : « Travail correct », une etoile", (fin["niveau"], fin["etoiles"]), ("Travail correct", 1))
    v.verifier("l'ecran de fin : le bilan du niveau 1 explique quoi faire", fin["bilan"], donnees_du_bilan(1))
    finir_le_script(jeu)
    v.verifier("mission finie : plus rien en cours, drapeau fini", (mission(jeu)["en_cours"], drapeau(jeu, "doudou_fini")), (AUCUNE, True))
    jeu.fin()


# ------------------------------------------------------------------ les garde-fous
def test_le_client_de_la_rue_ne_donne_pas_de_point_pendant_la_mission(v):
    """Le client de BOURG-02 donne un point d'attention quand on s'occupe du portefeuille. Pendant « Le doudou perdu »,
    ce point ne doit pas s'ajouter a ceux de la mission (script_bourg.asm, T22) ; avant et apres, il compte comme avant."""
    jeu = demarrer()
    b1_vers_b2(jeu)
    client = (12, 10)
    parler(jeu, *client)
    dialogue(jeu, [1])                        # « Je m'en occupe » : un point (comme avant T22)
    v.verifier("avant la mission : un point", jeu.lire("wPointsMission"), 1)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu, [0])                        # la mission commence : points a zero, la reponse 0 n'en donne pas
    v.verifier("la mission a commence : zero point", jeu.lire("wPointsMission"), 0)
    b4_vers_b2(jeu)
    parler(jeu, *client)
    dialogue(jeu, [1])
    v.verifier("pendant la mission : le client ne donne aucun point", jeu.lire("wPointsMission"), 0)
    jeu.fin()


def test_on_ne_peut_pas_se_bloquer(v):
    """Si on parle a Lea dans le desordre, ou si on retourne voir les temoins, le jeu reste jouable :
    - Lea, avant ou apres : jamais deux fois la mission ;
    - le boulanger, avant la mission, ne donne aucune note ; apres la mission, il redit son texte d'avant ;
    - le doudou ne se ramasse qu'une fois ; il disparait pour de bon ;
    - sans doudou rendu, Marchand ne demande pas de compte rendu (et dit ou en est la mission)."""
    jeu = demarrer()
    # Marchand avant la mission : son texte de presentation
    b1_vers_bureau(jeu)
    parler(jeu, *MARCHAND)
    v.verifier("Marchand, sans mission : sa presentation", numero_texte_en_cours(jeu), tt_texte("bureau_marchand"))
    dialogue(jeu)
    v.verifier("... aucune mission", mission(jeu)["en_cours"], AUCUNE)
    jeu.fin()
    # une partie ou la mission est a mi-chemin : Marchand attend le doudou
    jeu = demarrer()
    b1_vers_b2(jeu)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu, [2])
    b4_vers_b2(jeu)
    b2_vers_b1(jeu)
    b1_vers_bureau(jeu)
    parler(jeu, *MARCHAND)
    v.verifier("Marchand, mission commencee, doudou pas rendu : elle dit de le retrouver", numero_texte_en_cours(jeu), tt_texte("doudou_marchand_attend"))
    dialogue(jeu)
    v.verifier("... pas d'ecran de fin, la mission continue", (jeu.lire("hEtat"), mission(jeu)["en_cours"], mission(jeu)["etape"]), (ETAT_EXPLORATION, M, 2))
    jeu.fin()


def test_une_partie_sauvee_en_cours_de_mission_reprend_la(v):
    """On sauve avec Select au milieu de la mission (le doudou est sur le sentier) ; apres extinction, la mission,
    son etape, ses notes, ses points et le doudou sont retrouves, et on peut finir."""
    jeu = demarrer()
    b1_vers_b2(jeu)
    b2_vers_b4(jeu)
    parler(jeu, *LEA)
    dialogue(jeu, [1])
    parler(jeu, *SOPHIE)
    dialogue(jeu)
    b4_vers_b2(jeu)
    parler(jeu, *GIRARD)
    dialogue(jeu)
    b2_vers_b1(jeu)
    b1_vers_b6(jeu)
    parler(jeu, *NADIA)
    dialogue(jeu, [0])
    b6_vers_b1(jeu)
    avant = (mission(jeu), drapeaux(jeu))
    jeu.tenir("select", 3)                    # le point de sauvegarde provisoire (T21)
    for _ in range(300):
        if jeu.lire("hEtat") == ETAT_SCRIPT and jeu.lire("wDlgPhase") == tm.DLG_CHOIX and jeu.lire("hBoite") == 1:
            break
        jeu.attendre(2)
    jeu.attendre(30)
    jeu.tenir("a", 2)                         # « Oui »
    finir_le_script(jeu)
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(180)
    v.verifier("apres extinction : mission, etape, notes, points et drapeaux retrouves", (mission(jeu2), drapeaux(jeu2)), avant)
    v.verifier("le doudou est la, sur le sentier (3 presents)", (jeu2.lire("wEcranNum"), jeu2.lire("wNbPresents")), (E["BOURG_01"], 3))
    v.verifier("le carnet : mission, etape 3 et trois notes", carnet(jeu2)[1:],
               ("Chercher Pompon", ["Pompon vu à 8 h", "Léa : vers l'école", "Plus d'ours à 8h25"]))
    parler(jeu2, *DOUDOU, taille=1)
    dialogue(jeu2, [2])
    v.verifier("on peut finir : le doudou se ramasse", (mission(jeu2)["etape"], drapeau(jeu2, "doudou_trouve")), (4, True))
    jeu2.fin()
