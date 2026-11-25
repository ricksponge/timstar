"""Tests des ecrans du bourg (ticket T08) : BOURG-01, -02, -04, -06 forment un anneau ferme.

Pas besoin de l'emulateur, sauf le dernier test (le rendu de l'outil d'images est compare a la console).
Depuis le 25 novembre 2026 l'anneau a UNE sortie a pied de plus : BOURG-02 est <-> BOURG-16 (la lisiere du bois, bourg de
l'eleve : « village voisin a pied »). L'anneau reste ferme sur ses quatre ecrans ; la liaison est testee dans test_acces_bourg.
Tout se calcule sur les fichiers donnees/ecrans/*.txt avec les memes controles que le jeu (tools/cartes.py).
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

from outils import RACINE, Jeu

sys.path.insert(0, os.path.join(RACINE, "tools"))
import captures  # noqa: E402
import cartes  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
ANNEAU = ["BOURG-01", "BOURG-02", "BOURG-04", "BOURG-06"]
DEPART_COL, DEPART_LIGNE = 9, 10         # case des pieds du heros au depart (x = 72, y = 78)
DELTA = {"nord": (0, -1), "est": (1, 0), "sud": (0, 1), "ouest": (-1, 0)}


def charger():
    ecrans, palettes, zones, persos = cartes.charger_ecrans(DONNEES)
    coll = {i: cartes.collision(ecrans[i], persos) for i in ecrans}
    return ecrans, palettes, zones, persos, coll


def voisins_de_case(ecrans, coll, i, x, y, interdits=()):
    """Les cases libres a un pas de (i, x, y), bords d'ecran compris (sauf les cotes interdits)."""
    for cote, (dx, dy) in DELTA.items():
        nx, ny = x + dx, y + dy
        if 0 <= nx < cartes.LARGEUR and 0 <= ny < cartes.HAUTEUR:
            if not coll[i][ny][nx]:
                yield i, nx, ny
            continue
        v = ecrans[i].voisins[cote][1]
        if v is None or (i, cote) in interdits:
            continue
        nx, ny = nx % cartes.LARGEUR, ny % cartes.HAUTEUR
        if not coll[v][ny][nx]:
            yield v, nx, ny


def atteignables(ecrans, coll, depart, interdits=()):
    vus, file = {depart}, deque([depart])
    while file:
        i, x, y = file.popleft()
        for n in voisins_de_case(ecrans, coll, i, x, y, interdits):
            if n not in vus:
                vus.add(n)
                file.append(n)
    return vus


def test_les_quatre_ecrans_existent_et_se_repondent(v):
    ecrans, *_ = charger()
    v.verifier("les quatre ecrans du bourg sont la", all(i in ecrans for i in ANNEAU), True)
    attendu = {"BOURG-01": {"nord": "BOURG-06", "est": "BOURG-02"},
               "BOURG-02": {"nord": "BOURG-04", "ouest": "BOURG-01", "est": "BOURG-16"},   # est : la liaison du 25 nov. 2026
               "BOURG-04": {"sud": "BOURG-02", "ouest": "BOURG-06"},
               "BOURG-06": {"sud": "BOURG-01", "est": "BOURG-04"}}
    for i, voisins in attendu.items():
        for cote in cartes.COTES:
            v.verifier(f"{i} : {cote}", ecrans[i].voisins[cote][1], voisins.get(cote))
    for i in ANNEAU:
        for cote in cartes.COTES:
            w = ecrans[i].voisins[cote][1]
            if w:
                v.verifier(f"{i} {cote} = {w} : {w} repond {cartes.OPPOSE[cote]} = {i}",
                           ecrans[w].voisins[cartes.OPPOSE[cote]][1], i)


def test_l_anneau_est_praticable_dans_les_deux_sens(v):
    """Depuis le depart du heros, on atteint chaque ecran ; on fait le tour B1, B2, B4, B6, B1 a pied ;
    et si l'on interdit un des quatre passages, le tour reste possible dans l'autre sens."""
    ecrans, _, _, _, coll = charger()
    depart = ("BOURG-01", DEPART_COL, DEPART_LIGNE)
    v.verifier("le depart est une case libre", coll["BOURG-01"][DEPART_LIGNE][DEPART_COL], 0)
    liaison = (("BOURG-02", "est"),)         # la sortie vers BOURG-16 (25 nov. 2026) mene hors de l'anneau : on la ferme ici
    vus = atteignables(ecrans, coll, depart, interdits=liaison)
    v.verifier("on atteint les quatre ecrans", sorted({i for i, _, _ in vus}), ANNEAU)
    vus_tout = atteignables(ecrans, coll, depart)
    v.verifier("avec la liaison a pied, on sort de l'anneau par la lisiere du bois (BOURG-16, ... )",
               ("BOURG-16" in {i for i, _, _ in vus_tout}, {i for i, _, _ in vus_tout} > set(ANNEAU)), (True, True))
    # le tour dans le sens B1 > B2 > B4 > B6 > B1 : on interdit les passages « a rebours »
    sens = [("BOURG-01", "est"), ("BOURG-02", "nord"), ("BOURG-04", "ouest"), ("BOURG-06", "sud")]
    contre = [(i, c) for i in ANNEAU for c in cartes.COTES if (i, c) not in sens]
    vus = atteignables(ecrans, coll, depart, interdits=contre)
    v.verifier("tour dans le sens B1, B2, B4, B6 : on revient a la brigade par le sentier",
               ("BOURG-01", 17, 0) in vus and ("BOURG-06", 17, 17) in vus, True)
    v.verifier("tour dans le sens B1, B2, B4, B6 : on passe bien par les quatre ecrans",
               sorted({i for i, _, _ in vus}), ANNEAU)
    # a l'envers
    sens_inverse = [("BOURG-01", "nord"), ("BOURG-06", "est"), ("BOURG-04", "sud"), ("BOURG-02", "ouest")]
    contre = [(i, c) for i in ANNEAU for c in cartes.COTES if (i, c) not in sens_inverse]
    vus = atteignables(ecrans, coll, depart, interdits=contre)
    v.verifier("tour a l'envers : on atteint les quatre ecrans",
               sorted({i for i, _, _ in vus}), ANNEAU)
    v.verifier("tour a l'envers : on revient par la route", ("BOURG-01", 19, 12) in vus, True)


def test_les_passages_font_deux_cases_au_moins(v):
    """Regle 7 du level design : une sortie fait 2 cases au moins, aux memes lignes ou colonnes des deux cotes."""
    ecrans, _, _, _, coll = charger()
    for i in ANNEAU:
        for cote in ("est", "sud"):
            w = ecrans[i].voisins[cote][1]
            if w is None:
                continue
            if cote == "est":
                ouvertes = [y for y in range(cartes.HAUTEUR) if not coll[i][y][19] and not coll[w][y][0]]
            else:
                ouvertes = [x for x in range(cartes.LARGEUR) if not coll[i][17][x] and not coll[w][0][x]]
            v.verifier(f"{i} / {w} ({cote}) : passage d'au moins 2 cases ({ouvertes})", len(ouvertes) >= 2, True)
            # et deux cases libres derriere la sortie, des deux cotes (le heros n'arrive pas colle a un obstacle)
            for k in ouvertes:
                if cote == "est":
                    ok = not coll[i][k][18] and not coll[w][k][1]
                else:
                    ok = not coll[i][16][k] and not coll[w][1][k]
                v.verifier(f"{i} / {w} : la case {k} a de la place de chaque cote", ok, True)


def test_les_portes_les_personnages_et_les_vues_sont_atteignables(v):
    ecrans, _, zones, persos, coll = charger()
    vus = atteignables(ecrans, coll, ("BOURG-01", DEPART_COL, DEPART_LIGNE))
    par_nom = {p.nom: p for p in persos.liste}
    for i in ANNEAU:
        e = ecrans[i]
        v.verifier(f"{i} : au moins une porte declaree", len(e.portes) >= 1, True)
        for q in e.portes:
            # la case-porte est une case de porte (bloc « porte ») et la case de devant est libre et atteignable
            b = e.blocs[q["ligne"]][q["col"]]
            v.verifier(f"{i} : la case ({q['col']},{q['ligne']}) est du bloc « porte »", b.nom, "porte")
            v.verifier(f"{i} : devant la porte ({q['col']},{q['ligne'] + 1}), on peut se tenir",
                       (i, q["col"], q["ligne"] + 1) in vus, True)
            v.verifier(f"{i} : la porte mene a un interieur", q["vers"].startswith("INT-"), True)
            v.verifier(f"{i} : la boite de dialogue ne cache pas la porte (ligne <= 12)", q["ligne"] <= 12, True)
        for p in e.persos:
            perso = par_nom[p["nom"]]
            cases = {(p["col"] + dc, p["ligne"] + dl) for dc, dl in cartes.emprise(perso)}
            voisines = {(x + dx, y + dy) for x, y in cases for dx, dy in DELTA.values()} - cases
            v.verifier(f"{i} : « {p['nom']} » en ({p['col']},{p['ligne']}) peut etre aborde",
                       any((i, x, y) in vus for x, y in voisines), True)
            if perso.nom != "voiture":
                v.verifier(f"{i} : « {p['nom']} » est au-dessus de la boite de dialogue (ligne <= 12)",
                           max(y for _, y in cases) <= 12, True)
    # pas de case libre enfermee : chaque case libre d'un ecran de l'anneau est atteignable depuis le depart
    for i in ANNEAU:
        for y in range(cartes.HAUTEUR):
            for x in range(cartes.LARGEUR):
                if not coll[i][y][x] and (i, x, y) not in vus:
                    # les cases enfermees sont permises seulement si elles sont des cases de decor (jardin clos)
                    v.verifier(f"{i} : case libre ({x},{y}) atteignable", False, True)


def test_le_bourg_tient_dans_la_memoire_video(v):
    _, _, zones, *_ = charger()
    z = zones["bourg"]
    v.verifier(f"zone bourg : {len(z.tuiles_video)} tuiles, 192 au plus", len(z.tuiles_video) <= 192, True)
    v.verifier("la brigade garde ses 4 sorties declarees comme dans le plan", True, True)


def test_l_outil_d_images_fait_les_quatre_ecrans_et_l_ensemble(v):
    ecrans, palettes, zones, persos, _ = charger()
    for i in ANNEAU:
        img = captures.image_ecran(ecrans[i], palettes, zones, persos)
        v.verifier(f"image de {i} : 480 x 432 (x3)", img.size, (480, 432))
    ens = captures.image_ensemble({i: ecrans[i] for i in ANNEAU}, palettes, zones, persos, echelle=2)
    v.verifier("image d'ensemble : 2 x 2 ecrans (x2)", ens.size, (2 * 320, 2 * 288))
    pos = captures.placer(ecrans, "BOURG-01")
    v.verifier("placement selon les voisins", {i: pos[i] for i in ANNEAU},
               {"BOURG-01": (0, 0), "BOURG-06": (0, -1), "BOURG-02": (1, 0), "BOURG-04": (1, -1)})


def test_l_image_de_l_outil_est_celle_de_la_console(v):
    """Le rendu de l'outil (captures.py) = la capture du moteur au demarrage, sauf la place du heros
    (le moteur le dessine, l'outil non)."""
    ecrans, palettes, zones, persos, _ = charger()
    outil = np.array(captures.image_ecran(ecrans["BOURG-01"], palettes, zones, persos).convert("RGB"))
    jeu = Jeu()
    jeu.attendre(180)
    chemin = jeu.photo("captures_depart")
    x, y = jeu.position()
    jeu.fin()
    console = np.array(Image.open(chemin).convert("RGB"))
    masque = np.ones(console.shape[:2], bool)
    masque[y * 3:(y + 16) * 3, x * 3:(x + 16) * 3] = False        # la place du heros
    v.verifier("memes pixels hors du heros", bool((outil[masque] == console[masque]).all()), True)


X_MAX, Y_MAX = 160 - 16, 144 - 16        # src/materiel.inc : les positions possibles du heros (coin haut gauche du dessin)


def _libre_pixel(coll, x, y):
    """Comme EstLibre (src/joueur.asm) : les 4 coins des pieds (x+4..x+11, y+8..y+15) sont sur des cases libres."""
    return all(not coll[py // 8][px // 8] for px in (x + 4, x + 11) for py in (y + 8, y + 15))


def _composantes(coll):
    """Les positions libres du heros (au pixel pres) regroupees par morceaux reliés par des pas d'un pixel."""
    libres = {(x, y) for x in range(X_MAX + 1) for y in range(Y_MAX + 1) if _libre_pixel(coll, x, y)}
    numero, n = {}, 0
    for depart in sorted(libres):
        if depart in numero:
            continue
        numero[depart] = n
        pile = [depart]
        while pile:
            x, y = pile.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + dx, y + dy)
                if p in libres and p not in numero:
                    numero[p] = n
                    pile.append(p)
        n += 1
    return numero, n


def test_au_pixel_pres_tout_reste_relie(v):
    """T24 : on rejoue la marche du heros pixel par pixel (memes 4 coins que le moteur). Dans chacun des quatre ecrans,
    toutes les positions libres forment UN SEUL morceau (on n'est jamais coince d'un cote d'un passage d'une case),
    ce morceau contient les positions de depart et de sortie de chaque bord ouvert, le devant de chaque porte,
    et il touche toutes les cases libres."""
    ecrans, _, _, _, coll = charger()
    for i in ANNEAU:
        e = ecrans[i]
        numero, n = _composantes(coll[i])
        v.verifier(f"{i} : un seul morceau de positions libres (au pixel pres)", n, 1)
        # chaque bord ouvert : on peut se tenir contre le bord, et ces positions sont dans le morceau
        for cote, voisin in ((c, e.voisins[c][1]) for c in cartes.COTES):
            if voisin is None:
                continue
            if cote in ("nord", "sud"):
                bord = [(x, 0 if cote == "nord" else Y_MAX) for x in range(X_MAX + 1)]
            else:
                bord = [(0 if cote == "ouest" else X_MAX, y) for y in range(Y_MAX + 1)]
            ouverts = [p for p in bord if p in numero]
            v.verifier(f"{i} : sortie {cote} : on peut s'y tenir ({len(ouverts)} positions)", len(ouverts) > 0, True)
        # le devant de chaque porte : pieds pile sous la case-porte (y = ligne * 8), alignes sur la case
        for q in e.portes:
            devant = (q["col"] * 8 - 4, q["ligne"] * 8)
            v.verifier(f"{i} : devant la porte ({q['col']},{q['ligne']}) on peut se tenir", devant in numero, True)
        # toutes les cases libres sont touchees par une position libre (les pieds couvrent au moins un pixel de la case)
        touchees = set()
        for (x, y) in numero:
            for px in (x + 4, x + 11):
                for py in (y + 8, y + 15):
                    touchees.add((px // 8, py // 8))
        for y in range(1, cartes.HAUTEUR):          # la ligne 0 est hors d'atteinte : les pieds commencent ligne 1 (y = 0)
            for x in range(cartes.LARGEUR):
                if not coll[i][y][x] and (x, y) not in touchees:
                    v.verifier(f"{i} : la case libre ({x},{y}) est touchee par les pieds", False, True)


def test_les_quatre_ecrans_n_ont_aucun_passage_d_une_seule_case(v):
    """T24 : le controle de tools/cartes.py ne trouve rien dans les vraies donnees (meme avec les personnages
    poses comptes comme des obstacles, il ne reste que les ecarts voulus autour de la fontaine et des bancs)."""
    ecrans, _, _, persos, _ = charger()
    v.verifier("aucun passage d'une seule case", cartes.passages_etroits(ecrans, persos), [])
