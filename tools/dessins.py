#!/usr/bin/env python3
"""Transforme les dessins du jeu en donnees assembleur (src/gfx.inc).

Chaque dessin est decoupe en tuiles de 8x8 pixels. Chaque tuile recoit une
palette de 4 couleurs au plus (3 pour les personnages), comme sur une vraie
Game Boy Color. Le resultat est du texte assembleur : aucun fichier image
n'entre dans la cartouche.
"""
import sys

W, H = 160, 144

G1 = (0x7C, 0xC6, 0x6F)
G2 = (0x5F, 0xAE, 0x55)
ROAD = (0x8D, 0x8D, 0x8D)
EDGE = (0xC9, 0xC9, 0xC9)
WHITE = (0xFF, 0xFF, 0xFF)
SAND = (0xD9, 0xC9, 0xA3)
ROOF = (0x3A, 0x4F, 0x9A)
NAVY = (0x26, 0x35, 0x6E)
CREAM = (0xF1, 0xE6, 0xC8)
SHADE = (0xCD, 0xBF, 0x9A)
GLASS = (0x8F, 0xC7, 0xEE)
BROWN = (0x7A, 0x4A, 0x22)
YEL = (0xF2, 0xD2, 0x4B)
POLE = (0x5F, 0x5E, 0x5A)
FB = (0x2A, 0x48, 0xC8)
FR = (0xD6, 0x3A, 0x3A)
TREE = (0x2F, 0x8A, 0x3A)
BLACK = (0x11, 0x11, 0x11)
KEPI = (0x1A, 0x2A, 0x6C)
SKIN = (0xF2, 0xC9, 0xA0)
LBLUE = (0x6F, 0xB3, 0xE8)
HAIR = (0x6B, 0x3F, 0x1D)
RED = (0xD6, 0x58, 0x3A)
TROU = (0x5A, 0x4A, 0x3A)
SIREN = (0x4A, 0xA3, 0xFF)


def canvas(w, h, fill):
    return [[fill] * w for _ in range(h)]


def rect(c, x, y, w, h, col):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            c[yy][xx] = col


# ---------------------------------------------------------------- decor
FONT = {
    "G": ["111", "100", "101", "101", "111"],
    "E": ["111", "100", "110", "100", "111"],
    "N": ["1001", "1101", "1011", "1001", "1001"],
    "D": ["110", "101", "101", "101", "110"],
    "A": ["010", "101", "111", "101", "101"],
    "R": ["110", "101", "110", "101", "101"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "I": ["1", "1", "1", "1", "1"],
}


def decor():
    c = canvas(W, H, G1)
    for x, y in [(8, 80), (28, 68), (136, 84), (20, 134), (100, 136),
                 (148, 60), (60, 6), (100, 4), (150, 10), (12, 10),
                 (52, 84), (108, 82)]:
        rect(c, x, y, 2, 2, G2)
    # route
    rect(c, 0, 96, 160, 32, ROAD)
    rect(c, 0, 96, 160, 2, EDGE)
    rect(c, 0, 126, 160, 2, EDGE)
    for x in range(4, 160, 24):
        rect(c, x, 111, 12, 2, WHITE)
    # chemin
    rect(c, 72, 72, 16, 24, SAND)
    # brigade
    rect(c, 40, 16, 80, 14, ROOF)
    rect(c, 40, 30, 80, 2, NAVY)
    rect(c, 40, 32, 80, 40, CREAM)
    rect(c, 40, 32, 2, 40, SHADE)
    rect(c, 118, 32, 2, 40, SHADE)
    rect(c, 56, 34, 48, 9, NAVY)
    x = 58
    for ch in "GENDARMERIE":
        g = FONT[ch]
        for r, row in enumerate(g):
            for i, bit in enumerate(row):
                if bit == "1":
                    c[36 + r][x + i] = WHITE
        x += len(g[0]) + 1
    for wx in (48, 100):
        rect(c, wx, 50, 12, 12, GLASS)
        rect(c, wx + 5, 50, 2, 12, NAVY)
    rect(c, 72, 52, 16, 20, BROWN)
    rect(c, 84, 62, 2, 2, YEL)
    # mat et drapeau
    rect(c, 126, 24, 2, 48, POLE)
    rect(c, 128, 24, 3, 8, FB)
    rect(c, 131, 24, 2, 8, WHITE)
    rect(c, 133, 24, 3, 8, FR)
    # arbre
    rect(c, 8, 24, 24, 24, TREE)
    for cx, cy in [(8, 24), (30, 24), (8, 46), (30, 46)]:
        rect(c, cx, cy, 2, 2, G1)
    for x, y in [(14, 30), (24, 34), (18, 40), (12, 38), (26, 28)]:
        rect(c, x, y, 2, 2, G2)
    rect(c, 18, 48, 4, 8, BROWN)
    # buisson
    rect(c, 136, 130, 16, 12, TREE)
    for cx, cy in [(136, 130), (150, 130), (136, 140), (150, 140)]:
        rect(c, cx, cy, 2, 2, G1)
    for x, y in [(140, 134), (146, 137)]:
        rect(c, x, y, 2, 2, G2)
    return c


# cases infranchissables : (colonne, ligne, largeur, hauteur) en tuiles
SOLIDES = [
    (5, 2, 10, 7),    # brigade
    (1, 3, 3, 3),     # arbre
    (2, 6, 1, 1),     # tronc
    (15, 3, 1, 6),    # mat
    (16, 3, 1, 1),    # drapeau
    (17, 16, 2, 2),   # buisson
    (3, 10, 2, 2),    # habitant
    (13, 13, 4, 3),   # voiture
]


# ---------------------------------------------------------- personnages
def gendarme():
    c = canvas(16, 16, None)
    rect(c, 4, 0, 8, 3, KEPI)
    rect(c, 3, 3, 10, 1, BLACK)
    rect(c, 4, 4, 8, 4, SKIN)
    c[5][6] = BLACK
    c[5][9] = BLACK
    rect(c, 3, 8, 10, 4, LBLUE)
    rect(c, 2, 8, 1, 3, LBLUE)
    rect(c, 13, 8, 1, 3, LBLUE)
    rect(c, 4, 12, 8, 3, KEPI)
    rect(c, 4, 15, 3, 1, BLACK)
    rect(c, 9, 15, 3, 1, BLACK)
    return c


def habitant():
    c = canvas(16, 16, None)
    rect(c, 4, 0, 8, 4, HAIR)
    rect(c, 4, 4, 8, 4, SKIN)
    c[5][6] = BLACK
    c[5][9] = BLACK
    rect(c, 3, 8, 10, 4, RED)
    rect(c, 4, 12, 8, 3, TROU)
    rect(c, 4, 15, 3, 1, BLACK)
    rect(c, 9, 15, 3, 1, BLACK)
    return c


def voiture():
    c = canvas(32, 24, None)
    rect(c, 14, 2, 4, 3, SIREN)
    rect(c, 7, 5, 18, 6, FB)
    rect(c, 9, 6, 6, 4, GLASS)
    rect(c, 17, 6, 6, 4, GLASS)
    rect(c, 1, 10, 30, 10, FB)
    rect(c, 1, 14, 30, 2, WHITE)
    rect(c, 5, 20, 6, 3, BLACK)
    rect(c, 21, 20, 6, 3, BLACK)
    return c


# ------------------------------------------------------------ decoupage
def tuiles(c):
    h, w = len(c), len(c[0])
    out = []
    for ty in range(0, h, 8):
        ligne = []
        for tx in range(0, w, 8):
            ligne.append([c[ty + y][tx:tx + 8] for y in range(8)])
        out.append(ligne)
    return out


def couleurs(t):
    return frozenset(p for row in t for p in row if p is not None)


def ranger(ensembles, maxi, limite, quoi):
    """Regroupe les jeux de couleurs dans le moins de palettes possible."""
    pals = []
    for s in sorted(set(ensembles), key=lambda s: (-len(s), sorted(s))):
        if len(s) > maxi:
            sys.exit(f"{quoi} : une tuile utilise {len(s)} couleurs (max {maxi})")
        for p in pals:
            if s <= p:
                break
        else:
            for i, p in enumerate(pals):
                if len(p | s) <= maxi:
                    pals[i] = p | s
                    break
            else:
                pals.append(set(s))
    if len(pals) > limite:
        sys.exit(f"{quoi} : {len(pals)} palettes (max {limite})")
    return [sorted(p) for p in pals]


def rgb555(c):
    r, g, b = c
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


def main(sortie):
    banque = []        # motifs de tuiles uniques

    def numero(motif):
        if motif not in banque:
            banque.append(motif)
        return banque.index(motif)

    # --- personnages (OBJ) : couleur 0 = transparent
    objets = [("GEND", gendarme(), None), ("HAB", habitant(), (24, 80)),
              ("VOIT", voiture(), (104, 104))]
    obj_t = [(nom, tuiles(c), pos) for nom, c, pos in objets]
    opals = ranger([couleurs(t) for _, tl, _ in obj_t for l in tl for t in l
                    if couleurs(t)], 3, 8, "personnages")

    def obj_tuile(t):
        s = couleurs(t)
        pi = next(i for i, p in enumerate(opals) if s <= set(p))
        motif = tuple("".join("0" if px is None else str(opals[pi].index(px) + 1)
                              for px in row) for row in t)
        return numero(motif), pi

    consts, oam_fixe = [], []
    for nom, tl, pos in obj_t:
        for r, ligne in enumerate(tl):
            for k, t in enumerate(ligne):
                if not couleurs(t):
                    continue
                n, pi = obj_tuile(t)
                if pos is None:
                    consts.append((f"{nom}_T{r}{k}", n))
                    consts.append((f"{nom}_P{r}{k}", pi))
                else:
                    oam_fixe.append((pos[1] + r * 8 + 16, pos[0] + k * 8 + 8, n, pi))

    # --- decor (BG)
    bg = tuiles(decor())
    bpals = ranger([couleurs(t) for l in bg for t in l], 4, 8, "decor")
    carte, attrs = [], []
    for ligne in bg:
        lc, la = [], []
        for t in ligne:
            s = couleurs(t)
            pi = next(i for i, p in enumerate(bpals) if s <= set(p))
            motif = tuple("".join(str(bpals[pi].index(px)) for px in row) for row in t)
            lc.append(numero(motif))
            la.append(pi)
        carte.append(lc)
        attrs.append(la)
    if len(banque) > 256:
        sys.exit(f"trop de tuiles : {len(banque)}")

    coll = [[0] * 32 for _ in range(18)]
    for cx, cy, cw, ch in SOLIDES:
        for y in range(cy, cy + ch):
            for x in range(cx, cx + cw):
                coll[y][x] = 1

    o = ["; Fichier fabrique par tools/dessins.py - ne pas modifier a la main.",
         "; Chaque chiffre est un pixel : 0 a 3 = numero de couleur dans la palette.",
         ""]
    for nom, v in consts:
        o.append(f"DEF {nom} EQU {v}")
    o += ["", 'SECTION "Dessins", ROM0', "", "TileData:"]
    for i, motif in enumerate(banque):
        o.append(f"; tuile {i}")
        o += [f"    dw `{row}" for row in motif]
    o += ["TileDataEnd:", "", "; quelle tuile dans chaque case de l'ecran (20 x 18)", "TileMap:"]
    o += ["    db " + ",".join(f"{v:3d}" for v in l) for l in carte]
    o += ["", "; quelle palette dans chaque case", "AttrMap:"]
    o += ["    db " + ",".join(str(v) for v in l) for l in attrs]

    def palettes(nom, pals, decal):
        o.extend(["", f"{nom}:"])
        for p in range(8):
            cols = list(pals[p]) if p < len(pals) else []
            cols = ([cols[0]] if decal and cols else []) + cols
            cols = [rgb555(c) for c in cols] + [0] * (4 - len(cols))
            o.append("    dw " + ",".join(f"${v:04X}" for v in cols[:4]))

    palettes("BGPalettes", bpals, False)
    palettes("OBJPalettes", opals, True)
    o += ["", "; personnages immobiles : Y, X, tuile, palette", "StaticOAM:"]
    o += [f"    db {y},{x},{n},{p}" for y, x, n, p in oam_fixe]
    o += ["StaticOAMEnd:", "", "; 1 = infranchissable (32 cases par ligne)", "CollisionMap:"]
    o += ["    db " + ",".join(str(v) for v in l) for l in coll]
    o.append("")
    with open(sortie, "w") as f:
        f.write("\n".join(o))
    print(f"{len(banque)} tuiles, {len(bpals)} palettes decor, "
          f"{len(opals)} palettes personnages, {len(oam_fixe)} sprites fixes")


if __name__ == "__main__":
    main(sys.argv[1])
