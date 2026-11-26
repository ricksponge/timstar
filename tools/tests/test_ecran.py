"""T07 : charger un ecran depuis les donnees.

On verifie, sur l'ecran de la brigade puis sur un ecran d'essai fabrique par le test :
la grille en memoire vive, la carte de collision (case par case), les personnages poses,
la memoire video, la routine CaseSolide, et le cas d'un ecran absent.
"""
import os
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image

from outils import Jeu, RACINE, ROM, SYM, ecrans_libres, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
# Image de depart de reference : la brigade retouchee par T08 (haies, sentier au nord, voiture sur sa place).
# Avant T08, c'etait docs/captures/T04-depart-avant.png (l'ancienne brigade, sans haies). Elle ne doit pas
# changer sans raison : si on redessine la brigade, on la refait ET on la regarde.
CAPTURE_REFERENCE = os.path.join(RACINE, "docs", "captures", "T08-depart-moteur.png")
L, H = 20, 18

# Les morceaux (tuile, palette) des personnages poses de la brigade, dans l'ordre de la table : l'habitant (4),
# puis la voiture (12), morceaux ranges ligne par ligne. Les numeros de tuiles bougent quand on ajoute des
# images au heros : on lit le numero reel du premier morceau de l'habitant et on decale toute la table.
def _decalage_tuiles(reference=196):
    chemin = os.path.join(RACINE, "build", "donnees", "persos.inc")
    with open(chemin) as f:
        for ligne in f:
            if ligne.startswith("DEF HAB_T00 "):
                return int(ligne.split()[-1]) - reference
    raise AssertionError("HAB_T00 introuvable dans persos.inc")


_D = _decalage_tuiles()

TUILES_PALETTES = [(t + _D, p) for t, p in [
    (196, 2), (197, 2), (198, 4), (199, 4),
    (200, 5), (201, 5), (202, 5), (203, 5),
    (204, 6), (205, 6), (205, 6), (206, 6),
    (207, 7), (208, 7), (209, 7), (210, 7),
]]


def oam_attendue(e, persos):
    """Les 16 morceaux posés : la position vient des DONNEES (colonne/ligne de chaque perso dans l'ecran,
    place de chaque morceau dans le perso), pas d'une valeur ecrite en dur. Sprite : Y = 8 * ligne + 16,
    X = 8 * colonne + 8."""
    par_nom = {p.nom: p for p in persos.liste}
    pos = []
    for p in e.persos:
        if p["presence"] != "toujours":
            continue                    # T22 : le doudou n'est la que quand les temoins ont parle
        for dc, dl in cartes.emprise(par_nom[p["nom"]]):
            pos.append((8 * (p["ligne"] + dl) + 16, 8 * (p["col"] + dc) + 8))
    assert len(pos) == len(TUILES_PALETTES), "les persos de l'ecran ne sont plus l'habitant + la voiture"
    return [(y, x, t, pal) for (y, x), (t, pal) in zip(pos, TUILES_PALETTES)]


# ---------- petits outils ----------

def lire(jeu, nom, n):
    a = jeu.adresse(nom)
    return [jeu.pb.memory[a + i] for i in range(n)]


def lire_oam(jeu, debut, nb):
    o = lire(jeu, "wOAM", 160)
    return [tuple(o[4 * (debut + i):4 * (debut + i) + 4]) for i in range(nb)]


def appeler(jeu, nom, limite=8, **regs):
    """Fait executer la routine `nom` par l'emulateur, au debut d'un tour de boucle (comme dans
    test_video). Rend les registres au retour ; ceux du jeu sont remis ensuite."""
    pb = jeu.pb
    r = pb.register_file
    m = pb.memory
    point = jeu.adresse("EtatCourant")
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            for k, val in regs.items():
                setattr(r, k, val)
            sp = r.SP - 2
            r.SP = sp
            m[sp] = point & 0xFF
            m[sp + 1] = point >> 8
            r.PC = jeu.adresse(nom)
            etat["phase"] = 1
        elif etat["phase"] == 1:
            etat["res"] = {"A": r.A, "carry": bool(r.F & 0x10), "nz": not (r.F & 0x80)}
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(limite):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, f"{nom} n'est pas revenue"
    return etat["res"]


def verifier_ecran(v, jeu, e, zones, persos, nom):
    """La memoire vive et la memoire video correspondent a l'ecran decrit par l'outil."""
    zone = zones[e.zone]
    types = dessins.TYPES
    bloqueur = set()
    par_nom = {p.nom: p for p in persos.liste}
    for p in e.persos:
        if p["presence"] == "toujours":
            for dc, dl in cartes.emprise(par_nom[p["nom"]]):
                bloqueur.add((p["col"] + dc, p["ligne"] + dl))
    grille = lire(jeu, "wGrille", L * H)
    attendu = [e.cases[y][x] for y in range(H) for x in range(L)]
    v.verifier(f"{nom} : la copie de travail = la grille du fichier", grille, attendu)

    coll = lire(jeu, "wCollision", L * H)
    attendu = [1 if (x, y) in bloqueur else types[zone.blocs[e.cases[y][x]].collision]
               for y in range(H) for x in range(L)]
    v.verifier(f"{nom} : la carte de collision = types des blocs + personnages", coll, attendu)

    m = jeu.pb.memory
    tuiles = [m[0x9800 + y * 32 + x] for y in range(H) for x in range(L)]
    attrs = [m[1, 0x9800 + y * 32 + x] for y in range(H) for x in range(L)]
    v.verifier(f"{nom} : tuiles dessinees = tuile de chaque bloc",
               tuiles, [zone.blocs[e.cases[y][x]].tuile_video for y in range(H) for x in range(L)])
    v.verifier(f"{nom} : palettes dessinees = palette de chaque bloc",
               attrs, [zone.blocs[e.cases[y][x]].palette for y in range(H) for x in range(L)])


def tester_collision(v, jeu, nom):
    """CaseSolide, un pixel par case (3 pixels differents dans la case), contre wCollision."""
    coll = lire(jeu, "wCollision", L * H)
    faux = 0
    for y in range(H):
        for x in range(L):
            px, py = x * 8 + (x * 3) % 8, y * 8 + (y * 5) % 8
            res = appeler(jeu, "CaseSolide", D=px, E=py)
            if res["nz"] != bool(coll[y * L + x] & 1):
                faux += 1
    v.verifier(f"{nom} : CaseSolide bloque exactement les cases solides et d'eau (360 cases)", faux, 0)


# ---------- la brigade ----------

def test_ecran_de_depart_charge_depuis_les_donnees(v):
    ecrans, _, zones, persos = cartes.charger_ecrans(DONNEES)
    e = ecrans["BOURG-01"]
    jeu = Jeu()
    jeu.attendre(180)
    v.verifier("numero de l'ecran courant = E_BOURG_01", jeu.lire("wEcranNum"), e.numero)
    v.verifier("zone de l'ecran courant", jeu.lire("wEcranZone"), 0)
    # les voisins viennent du fichier de l'ecran (T08 : sentier au nord -> BOURG-06, route a l'est -> BOURG-02,
    # rien au sud ni a l'ouest) ; 0xFF = aucun voisin
    voisins = [0xFF if e.voisins[c][1] is None else ecrans[e.voisins[c][1]].numero for c in cartes.COTES]
    v.verifier("les 4 voisins (nord, est, sud, ouest) = ceux du fichier", lire(jeu, "wVoisinNord", 4), voisins)
    v.verifier("nord et est existent, sud et ouest : aucun", [x != 0xFF for x in voisins], [True, True, False, False])
    v.verifier("la banque de l'ecran", jeu.lire("wEcranBanque"), jeu.symboles["Ecran_BOURG_01"][0])
    verifier_ecran(v, jeu, e, zones, persos, "brigade")
    jeu.fin()


def test_collision_de_la_brigade_retouchee(v):
    """Depuis T08 la brigade a des haies sur les bords : elle ne ressemble plus a l'ancienne carte (celle de
    T05, sans haies, voiture en bas a droite). La reference est donc calculee depuis les donnees avec
    tools/cartes.py ; la carte dessinee a la main (NOUVELLE_COLLISION) est controlee par test_cartes."""
    ecrans, _, _, persos = cartes.charger_ecrans(DONNEES)
    attendu = ["".join(str(c) for c in ligne) for ligne in cartes.collision(ecrans["BOURG-01"], persos)]
    jeu = Jeu()
    jeu.attendre(180)
    coll = lire(jeu, "wCollision", L * H)
    obtenu = ["".join(str(c & 1) for c in coll[y * L:(y + 1) * L]) for y in range(H)]
    v.verifier("blocage case pour case = celui calcule depuis les donnees", obtenu, attendu)
    tester_collision(v, jeu, "brigade")
    jeu.fin()


def test_personnages_poses_comme_les_donnees(v):
    """L'habitant (colonne 3, ligne 10) et la voiture (colonne 12, ligne 9, sur sa place dalle) : leurs
    16 morceaux sont poses la ou les donnees le disent. Avant T08 la voiture etait en bas a droite."""
    ecrans, _, _, persos = cartes.charger_ecrans(DONNEES)
    jeu = Jeu()
    jeu.attendre(180)
    v.verifier("16 morceaux, places 4 a 19 de la table fantome", lire_oam(jeu, 4, 16),
               oam_attendue(ecrans["BOURG-01"], persos))
    v.verifier("rien d'autre apres", lire_oam(jeu, 20, 20), [(0, 0, 0, 0)] * 20)
    jeu.fin()


def test_image_de_depart_identique(v):
    jeu = Jeu()
    jeu.attendre(180)
    chemin = jeu.photo("ecran_depart")
    reference = np.array(Image.open(CAPTURE_REFERENCE).convert("RGB"))
    apres = np.array(Image.open(chemin).convert("RGB"))
    v.verifier("capture de depart = capture de reference de T08 (pixel pour pixel)",
               bool((reference == apres).all()), True)
    jeu.fin()


def test_ecran_absent_refuse(v):
    jeu = Jeu()
    jeu.attendre(180)
    avant = lire(jeu, "wGrille", L * H)
    res = appeler(jeu, "ChargerEcran", A=ecrans_libres()[0])    # un numero sans ecran, cherche dans ecrans.inc
    v.verifier("un numero sans ecran : retenue a 1", res["carry"], True)
    v.verifier("rien n'a change", lire(jeu, "wGrille", L * H), avant)
    v.verifier("l'ecran courant n'a pas change", jeu.lire("wEcranNum"), 0)
    res = appeler(jeu, "ChargerEcran", A=0)
    v.verifier("l'ecran 0 se recharge : retenue a 0", res["carry"], False)
    v.verifier("la banque visible est rendue", jeu.lire("hBanque"), 1)
    jeu.fin()


# ---------- un autre ecran que la brigade ----------

def fabriquer_rom_d_essai(dossier):
    """Copie de la cartouche ou l'ecran 0 (E_BOURG_01) pointe vers un ecran d'essai, ecrit par ce test
    dans la place libre de la banque 6. Rend (chemin de la ROM, description de l'ecran d'essai)."""
    sym = lire_symboles()
    banque = sym["Ecran_BOURG_01"][0]
    adr = 0x7C00                                   # place libre en fin de banque
    with open(ROM, "rb") as f:
        rom = bytearray(f.read())
    base = banque * 0x4000 + (adr - 0x4000)
    libre = rom[base]                              # octet de remplissage de l'editeur de liens
    assert all(b == libre for b in rom[base:base + 0x400]), "la place de l'ecran d'essai n'est pas libre"
    grille = [(i * 7 + i // L) % 59 for i in range(L * H)]    # un damier de tous les blocs, y compris solides
    voisins = [17, 33, 0xFF, 5]
    persos_adr = adr + 12 + L * H
    # personnages : l'habitant en colonne 10, ligne 2, present ; un autre, absent (drapeau 5)
    # (le numero de l'habitant est celui de son rang dans donnees/persos : il bouge quand on ajoute des personnages)
    num = [p.nom for p in cartes.charger_ecrans(DONNEES)[3].liste].index("habitant")
    hab = [num, 10, 2, 1, 0, 0xFF, 0, 0]
    absent = [num, 3, 14, 1, 0, 5, 0, 0]
    ecran = bytearray([0, 3] + voisins + [0] * 6) + bytes(grille) + bytes(hab + absent + [0xFF])
    portes_adr = adr + len(ecran)                  # deux listes vides : un seul FIN chacune
    ecran += bytes([0xFF])
    decl_adr = adr + len(ecran)
    ecran += bytes([0xFF])
    ecran[6:12] = bytes([portes_adr & 255, portes_adr >> 8, persos_adr & 255, persos_adr >> 8,
                         decl_adr & 255, decl_adr >> 8])
    rom[base:base + len(ecran)] = ecran
    # la table des ecrans : l'entree 0 pointe vers lui (meme banque)
    t = sym["TableEcrans"][1]
    rom[t + 1:t + 3] = bytes([adr & 255, adr >> 8])
    chemin = os.path.join(dossier, "essai.gbc")
    with open(chemin, "wb") as f:
        f.write(rom)
    return chemin, grille, voisins


def test_un_autre_ecran_se_charge(v):
    dossier = tempfile.mkdtemp(prefix="essai-t07-")
    try:
        chemin, grille, voisins = fabriquer_rom_d_essai(dossier)
        jeu = Jeu(rom=chemin)
        jeu.attendre(180)
        _, _, zones, persos = cartes.charger_ecrans(DONNEES)
        zone = zones["bourg"]
        v.verifier("la grille d'essai est celle de la memoire vive", lire(jeu, "wGrille", L * H), grille)
        v.verifier("les voisins de l'ecran d'essai", lire(jeu, "wVoisinNord", 4), voisins)
        v.verifier("la musique", jeu.lire("wEcranMusique"), 3)
        # collision : types des blocs, plus les cases de l'habitant present (colonnes 10-11, lignes 2-3)
        coll = lire(jeu, "wCollision", L * H)
        types = dessins.TYPES
        occupees = {(10, 2), (11, 2), (10, 3), (11, 3)}
        attendu = [1 if (x, y) in occupees else types[zone.blocs[grille[y * L + x]].collision]
                   for y in range(H) for x in range(L)]
        v.verifier("collision de l'ecran d'essai (l'absent ne bloque pas)", coll, attendu)
        v.verifier("l'habitant present est pose, pas l'absent",
                   lire_oam(jeu, 4, 5), [(32, 88, 196 + _D, 2), (32, 96, 197 + _D, 2), (40, 88, 198 + _D, 4),
                                         (40, 96, 199 + _D, 4), (0, 0, 0, 0)])
        m = jeu.pb.memory
        tuiles = [m[0x9800 + y * 32 + x] for y in range(H) for x in range(L)]
        v.verifier("l'ecran d'essai est dessine",
                   tuiles, [zone.blocs[b].tuile_video for b in grille])
        jeu.photo("ecran_essai")
        tester_collision(v, jeu, "ecran d'essai")
        jeu.fin()
    finally:
        shutil.rmtree(dossier, ignore_errors=True)
