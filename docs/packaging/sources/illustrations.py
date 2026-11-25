#!/usr/bin/env python3
"""Illustrations ORIGINALES de TIMSTAR, dessinees en code (Pillow), pixel art, sans photo ni capture.
Usage : python3 docs/packaging/sources/illustrations.py   -> ecrit les PNG dans docs/packaging/illustrations/
Chaque fonction rend une toile logique (C) ; le PNG final est agrandi x6, au plus proche voisin."""
import os, sys, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pix import *

SORTIE = os.path.join(RACINE, "docs", "packaging", "illustrations")
ROCHE, ROCHE_O, ROCHE_C = (96, 108, 176), (44, 54, 112), (184, 206, 250)

# ------------------------------------------------------------------ pieces communes
def ciel(w, h, haut=NUIT3, bas=(40, 68, 140), graine=1, etoiles=70):
    c = C(w, h, haut); r = random.Random(graine); n = 7
    cols = [mix(haut, bas, i / (n - 1)) for i in range(n)]
    for y in range(h):
        t = y / h * (n - 1); i = int(t); f = t - i
        for x in range(w):
            j = i + (1 if (f > 0.5 or (f > 0.2 and (x + y) % 2 == 0)) and i < n - 1 else 0)
            c.px(x, y, cols[min(j, n - 1)])
    for _ in range(etoiles):
        x, y = r.randrange(w), r.randrange(int(h * 0.8))
        c.px(x, y, CREME if r.random() < .7 else BLEU_PALE)
    for _ in range(max(3, etoiles // 14)):
        etoile4(c, r.randrange(4, w - 4), r.randrange(4, int(h * 0.6)), r.choice((1, 2, 2, 3)), CREME, BLEU_PALE)
    return c

def rocher(c, cx, cy, R, graine=3, eclat=True):
    r = random.Random(graine); pts = []; n = 11
    for i in range(n):
        a = i * 2 * math.pi / n + r.uniform(-.15, .15); k = R * r.uniform(.72, 1.0)
        pts.append((cx + k * math.cos(a), cy + k * math.sin(a) * .88))
    c.poly(pts, ROCHE_O)
    pts2 = [(cx + (x - cx) * .86 - R * .05, cy + (y - cy) * .86 - R * .05) for x, y in pts]
    c.poly(pts2, ROCHE)
    pts3 = [(cx + (x - cx) * .5 - R * .22, cy + (y - cy) * .5 - R * .22) for x, y in pts[:7]]
    c.poly(pts3, ROCHE_C)
    for _ in range(int(R)):               # grain de la roche
        a, k = r.uniform(0, 6.28), r.uniform(0, R * .6)
        x, y = int(cx + k * math.cos(a) + R * .1), int(cy + k * math.sin(a) * .8 + R * .15)
        c.px(x, y, ROCHE_O)
    if eclat:
        etoile4(c, int(cx - R * .3), int(cy - R * .35), max(2, int(R * .45)), BLANC, CIEL)

def collines(c, y, haut, col, graine=5, amp=6, per=40):
    r = random.Random(graine); ph = r.uniform(0, 6)
    for x in range(c.w):
        yy = int(y + amp * math.sin(x / per * 6.28 + ph) + amp * .5 * math.sin(x / per * 2.1 + ph * 2))
        c.rect(x, yy, 1, c.h - yy, col)

def maisons_nuit(c, y, graine=2, n=7, col=NUIT3, fen=JAUNE):
    r = random.Random(graine); x = 6
    for i in range(n):
        w = r.randrange(9, 15); h = r.randrange(6, 11)
        c.rect(x, y - h, w, h, col)
        for k in range(w // 2):                       # toit en escalier
            c.rect(x + k, y - h - 1 - k if k < w // 2 else 0, w - 2 * k, 1, col)
        if r.random() < .8: c.px(x + w // 3, y - h // 2, fen); c.px(x + 2 * w // 3, y - h // 2, fen)
        x += w + r.randrange(3, 8)
        if x > c.w - 14: break
    # un clocher
    cx = c.w * 2 // 3; c.rect(cx, y - 18, 5, 18, col); c.poly([(cx - 1, y - 18), (cx + 6, y - 18), (cx + 2, y - 27)], col)
    c.px(cx + 2, y - 13, fen)

def comete(c, x0, y0, x1, y1, tete=BLANC, queue=(255, 214, 120), larg=3, fond=None):
    n = int(math.hypot(x1 - x0, y1 - y0))
    for i in range(n):
        t = i / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        l = max(0, larg * t)
        col = mix(fond or c.get(int(min(max(x, 0), c.w - 1)), int(min(max(y, 0), c.h - 1))), queue, min(1, .15 + t))
        for k in range(-int(l), int(l) + 1):
            if abs(k) < l * (0.5 if (i % 3) else 1) + .5: c.px(int(x + k * .5), int(y + k * .5 * -.0 + (k if abs(x1 - x0) < abs(y1 - y0) else 0) * 0 + k * .5), col)
    c.disc(x1, y1, larg, tete)

def planete(c, cx, cy, r, base, bande, anneau=None):
    if anneau:
        c.ell(cx, cy, r * 1.9, r * .45, anneau[0]); c.ell(cx, cy, r * 1.9 - 2, r * .45 - 1, mix(anneau[0], NUIT3, .6))
    c.disc(cx, cy, r, base)
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * .4:
                if (y - int(cy - r)) % 5 in (1, 2) and (x + y) % 1 == 0: c.px(x, y, bande)
                if x - cx > r * .35 or y - cy > r * .55: c.px(x, y, mix(c.get(x, y), NUIT3, .45) if (x + y) % 2 == 0 else mix(c.get(x, y), NUIT3, .25))
    if anneau:  # le devant de l'anneau
        for x in range(int(cx - r * 1.9), int(cx + r * 1.9) + 1):
            dy = int(round(.45 * r * math.sqrt(max(0, 1 - ((x - cx) / (r * 1.9)) ** 2))))
            if dy > 0: c.px(x, int(cy + dy), anneau[0]); c.px(x, int(cy + dy - 1), anneau[0])

def terre(c, cx, cy, r):
    c.disc(cx, cy, r + 1, (120, 190, 255)); c.disc(cx, cy, r, (36, 104, 196))
    rr = random.Random(9)
    for _ in range(5):
        bx, by = cx + rr.uniform(-r * .6, r * .5), cy + rr.uniform(-r * .6, r * .5)
        for y in range(int(by - r * .3), int(by + r * .3)):
            for x in range(int(bx - r * .4), int(bx + r * .4)):
                if (x - cx) ** 2 + (y - cy) ** 2 < (r - 1) ** 2 and ((x - bx) / (r * .4)) ** 2 + ((y - by) / (r * .28)) ** 2 < 1: c.px(x, y, H3 if (x + y) % 7 else H2)
    for y in range(int(cy - r), int(cy + r)):
        for x in range(int(cx - r), int(cx + r)):
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r and (x - cx) + (y - cy) > r * .5 and (x + y) % 2 == 0: c.px(x, y, mix(c.get(x, y), NUIT3, .5))
    for k in range(3): c.rect(int(cx - r * .5 + k * 4), int(cy - r * .55 + k * 3), 6, 1, BLANC)

def lune(c, cx, cy, r, col=CREME):
    c.disc(cx, cy, r, col); c.disc(cx + r * .45, cy - r * .1, r * .85, mix(c.get(int(cx + r + 2), int(cy)), (0, 0, 0), 0))

# ------------------------------------------------------------------ les illustrations
def ill_ciel_nuit():
    c = ciel(160, 90, graine=11, etoiles=110); collines(c, 78, 0, NUIT3, 4, 4, 60); maisons_nuit(c, 80, 8); return c

def ill_etoile_filante():
    c = ciel(160, 90, graine=21, etoiles=90)
    comete(c, 30, 8, 118, 52, BLANC, (190, 220, 255), 3)
    etoile4(c, 118, 52, 5, BLANC, CIEL); collines(c, 74, 0, NUIT3, 7, 4, 50); return c

def ill_meteorite_tombe():
    c = ciel(160, 90, graine=31, etoiles=80)
    comete(c, 10, 2, 100, 56, CREME, (255, 170, 60), 4)
    comete(c, 24, 0, 100, 56, CREME, (255, 120, 40), 2)
    lueur(c, 100, 56, 16, (255, 200, 110)); rocher(c, 100, 56, 7, 4)
    for dx, dy in ((8, -10), (-12, 4), (14, 6), (-4, -14)): etoile4(c, 100 + dx, 56 + dy, 1, CREME)
    collines(c, 76, 0, NUIT3, 3, 4, 70); return c

def ill_meteorite_posee():
    c = ciel(160, 90, graine=41, etoiles=100)
    lune(c, 124, 20, 9); collines(c, 70, 0, (14, 40, 70), 2, 6, 80); collines(c, 78, 0, NUIT3, 9, 5, 50)
    lueur(c, 80, 74, 22, (190, 225, 255)); rocher(c, 80, 72, 8, 6)
    for dx, dy in ((14, -8), (-16, -4), (6, -16), (-8, -14)): etoile4(c, 80 + dx, 72 + dy, 2, BLANC, CIEL)
    return c

def ill_voyage():
    c = ciel(160, 90, graine=51, etoiles=120, haut=(6, 10, 34), bas=(26, 40, 100))
    planete(c, 118, 54, 14, (210, 150, 90), (176, 112, 60), anneau=((232, 210, 150),))
    planete(c, 22, 20, 6, (120, 160, 220), (90, 130, 200))
    comete(c, 4, 82, 66, 44, CREME, (255, 200, 120), 3); lueur(c, 66, 44, 10, (255, 230, 170)); rocher(c, 66, 44, 5, 8)
    return c

def ill_arrivee():
    c = ciel(160, 90, graine=61, etoiles=100, haut=(6, 10, 34), bas=(20, 34, 90))
    terre(c, 112, 50, 24)
    comete(c, 4, 20, 70, 38, CREME, (255, 200, 120), 3); lueur(c, 70, 38, 10, (255, 230, 170)); rocher(c, 70, 38, 4.5, 8)
    return c

def ill_naissance():
    c = ciel(160, 90, graine=71, etoiles=130, haut=(4, 6, 24), bas=(30, 40, 100))
    for k in range(3): c.ell(80, 45, 70 - k * 14, 20 - k * 4, mix(c.get(80, 45), (90, 80, 170), .12 + k * .05))
    lueur(c, 80, 45, 26, (255, 236, 170)); rocher(c, 80, 45, 10, 12)
    for i in range(10):
        a = i * .628; etoile4(c, int(80 + 28 * math.cos(a)), int(45 + 18 * math.sin(a)), 1, CREME)
    return c

def ill_attente():
    c = ill_meteorite_posee()
    texte(c, 20, 10, "z", 2, BLEU_PALE); texte(c, 30, 4, "z", 1, BLEU_PALE)
    return c

def ill_silhouette():
    """Silhouette du joueur (le Timothee du jeu, de dos) sous le ciel, avec Rouxy."""
    c = ciel(160, 90, graine=81, etoiles=110); collines(c, 70, 0, NUIT3, 5, 4, 60)
    for nom, x, y, k, lig in (("eleve", 52, 58, 3, 1), ("rouxy", 92, 62, 3, 2)):
        s = pose(nom, 0, lig); s = s.resize((s.width * k, s.height * k), Image.NEAREST); px = s.load()
        for j in range(s.height):
            for i in range(s.width):
                if px[i, j][3]: px[i, j] = NUIT3 + (255,)
        c.paste(s, x, y - s.height + 12)
    c.rect(0, 70, 160, 20, NUIT3)
    comete(c, 60, 4, 120, 34, BLANC, (190, 220, 255), 2); etoile4(c, 120, 34, 4, BLANC, CIEL)
    return c

def ill_carte_tresor():
    c = C(160, 90, (96, 72, 40)); c.rect(0, 0, 160, 90, (96, 72, 40))
    c.rect(12, 6, 136, 78, MUR); c.cadre(12, 6, 136, 78, MUR2, 2); c.cadre(15, 9, 130, 72, (200, 170, 120), 1)
    r = random.Random(3)
    for _ in range(60): c.px(r.randrange(16, 144), r.randrange(10, 80), (228, 214, 170))
    for (x, y, w, h, col) in ((24, 50, 36, 22, H2), (92, 16, 40, 18, H2), (62, 60, 30, 14, (170, 200, 230))):     # formes vagues, sans lieu
        c.ell(x + w // 2, y + h // 2, w // 2, h // 2, col); c.ell(x + w // 2, y + h // 2, w // 2 - 2, h // 2 - 2, mix(col, MUR, .35))
    for x, y in ((34, 56), (44, 60), (100, 22), (112, 26), (122, 22)):
        c.rect(x, y, 6, 4, H3); c.px(x + 2, y - 1, H3)
    pts = [(30, 28), (48, 22), (62, 36), (80, 40), (92, 56), (110, 50), (122, 64)]
    for (a, b) in zip(pts, pts[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]))
        for i in range(0, n, 3): c.px(int(a[0] + (b[0] - a[0]) * i / n), int(a[1] + (b[1] - a[1]) * i / n), BRUN); c.px(int(a[0] + (b[0] - a[0]) * i / n) + 1, int(a[1] + (b[1] - a[1]) * i / n), BRUN)
    x, y = pts[-1]
    for i in range(-4, 5): c.rect(x + i - 1, y + i - 1, 3, 3, ROUGE); c.rect(x - i - 1, y + i - 1, 3, 3, ROUGE)
    etoile5(c, 30, 28, 5, OR, BRUN)
    c.rect(136, 12, 1, 16, BRUN); c.poly([(136, 8), (133, 14), (139, 14)], ROUGE); c.poly([(136, 32), (133, 26), (139, 26)], BRUN)
    return c

def ill_college():
    c = ciel(160, 90, graine=91, etoiles=0, haut=(30, 40, 110), bas=(250, 170, 100))
    c.disc(110, 58, 14, (255, 220, 140)); c.disc(110, 58, 10, (255, 240, 190))
    S = (26, 24, 66)                                                      # silhouette : AUCUN panneau, AUCUN nom
    c.rect(0, 80, 160, 10, S); c.rect(18, 50, 124, 30, S); c.rect(60, 38, 40, 42, S); c.rect(74, 30, 12, 10, S)
    c.poly([(60, 38), (80, 28), (100, 38)], S); c.rect(8, 60, 14, 20, S); c.rect(138, 58, 14, 22, S)
    for row in (56, 66):
        for x in range(24, 136, 9):
            if 58 < x < 100 and row < 60: continue
            c.rect(x, row, 4, 5, (250, 214, 110) if (x * 7 + row) % 5 else S)
    for x in range(66, 96, 8): c.rect(x, 44, 4, 6, (250, 214, 110))
    c.rect(77, 68, 6, 12, (250, 214, 110))
    return c

def ill_village():
    c = C(160, 90, CIEL)
    for y in range(40): 
        if y % 8 < 3 and y > 20: c.rect(0, y, 160, 1, mix(CIEL, BLANC, .25))
    for x, y, w in ((20, 12, 22), (96, 20, 28), (130, 8, 18)): c.ell(x + w // 2, y, w // 2, 4, BLANC)
    c.rect(0, 66, 160, 24, H2); collines(c, 64, 0, H2, 2, 3, 70)
    for i, (x, w, h, toit) in enumerate(((10, 24, 16, TUILE), (40, 22, 14, ARDOISE), (92, 26, 18, TUILE), (124, 22, 15, ARDOISE))):
        y = 78 - h
        c.rect(x, y, w, h, MUR); c.rect(x, y + h - 3, w, 3, MUR2)
        c.poly([(x - 2, y), (x + w // 2, y - 9), (x + w + 2, y)], toit)
        c.rect(x + w // 2 - 2, y + h - 8, 4, 8, BOIS); c.rect(x + 3, y + 4, 4, 4, CIEL); c.rect(x + w - 7, y + 4, 4, 4, CIEL)
    x = 66; c.rect(x, 40, 12, 38, MUR); c.rect(x, 40, 2, 38, MUR2); c.poly([(x - 1, 40), (x + 13, 40), (x + 6, 26)], ARDOISE)   # clocher, sans nom
    c.rect(x + 4, 48, 4, 6, BOIS); c.rect(x + 4, 62, 4, 7, MARINE)
    c.rect(0, 78, 160, 12, H3); c.rect(0, 80, 160, 10, H2)
    for y in range(78, 90): c.rect(70, y, 8 + (y - 78) // 2, 1, MUR2)  # chemin
    for x, y in ((4, 74), (52, 76), (84, 74), (150, 72)):
        c.rect(x + 2, y, 3, 8, BOIS); c.disc(x + 3, y - 3, 6, H3); c.disc(x + 1, y - 5, 4, H2)
    return c

def arbre(c, x, base, taille, saison):
    """taille 1..4 : l'arbre grandit. saison : printemps / ete / automne / hiver."""
    h = 8 + taille * 9; ep = 1 + taille; 
    c.rect(x - ep // 2, base - h, ep, h, BOIS)
    if saison == "hiver":
        for k in range(1, taille + 2):
            yy = base - h + k * 4
            c.line((x, yy), (x - 4 - k, yy - 3 - k), BOIS); c.line((x, yy), (x + 4 + k, yy - 3 - k), BOIS)
        return
    couleurs = {"printemps": (H1, H2), "ete": (H3, H2), "automne": ((216, 112, 32), (240, 184, 48))}[saison]
    R = 5 + taille * 3
    c.disc(x, base - h - R // 2, R, couleurs[0]); c.disc(x - R // 3, base - h - R // 2 - R // 3, R * .6, couleurs[1])
    rr = random.Random(taille + len(saison))
    if saison == "printemps":
        for _ in range(taille * 4): c.px(int(x + rr.uniform(-R, R)), int(base - h - R / 2 + rr.uniform(-R, R * .6)), (250, 190, 210))
    if saison == "automne":
        for _ in range(3 + taille): c.px(int(x + rr.uniform(-R - 3, R + 3)), int(base - rr.uniform(0, 4)), (216, 112, 32))

def ill_saisons():
    c = C(160, 90, CIEL)
    for i, (s, fond) in enumerate((("printemps", CIEL), ("ete", (120, 190, 240)), ("automne", (200, 210, 220)), ("hiver", (190, 205, 230)))):
        x0 = i * 40; c.rect(x0, 0, 40, 90, fond)
        c.rect(x0, 70, 40, 20, BLANC if s == "hiver" else (H2 if s != "automne" else (150, 160, 80)))
        if s == "ete": c.disc(x0 + 30, 12, 6, JAUNE)
        if s == "hiver":
            r = random.Random(4)
            for _ in range(18): c.px(x0 + r.randrange(40), r.randrange(60), BLANC)
        arbre(c, x0 + 20, 72, i + 1, s)
        if i: c.rect(x0, 0, 1, 90, MARINE)
    return c

def ill_timothee_rouxy():
    c = C(160, 90, CIEL); c.rect(0, 60, 160, 30, H2)
    c.disc(130, 16, 8, JAUNE); 
    for x, y, w in ((14, 14, 24), (60, 24, 20)): c.ell(x + w // 2, y, w // 2, 4, BLANC)
    for y in range(64, 90, 4):
        for x in range((y // 4 % 2) * 4, 160, 8): c.rect(x, y, 2, 2, H3)
    for nom, x, y, lig, col in (("eleve", 20, 22, 0, 0), ("rouxy", 90, 42, 2, 0)):
        s = pose(nom, col, lig); k = 4; s = s.resize((s.width * k, s.height * k), Image.NEAREST)
        c.paste(s, x, y)
    return c

def ill_commandes():
    c = C(160, 90, NUIT)
    c.rect(8, 8, 144, 74, ARDOISE); c.cadre(8, 8, 144, 74, MARINE, 2)
    px, py = 38, 44
    c.rect(px - 4, py - 15, 8, 30, NOIR); c.rect(px - 15, py - 4, 30, 8, NOIR)
    c.rect(px - 3, py - 14, 6, 28, (50, 50, 60)); c.rect(px - 14, py - 3, 28, 6, (50, 50, 60))
    for (dx, dy) in ((0, -10), (0, 10), (-10, 0), (10, 0)): c.rect(px + dx - 1, py + dy - 1, 3, 3, CREME)
    for (bx, by, L, col) in ((118, 38, "A", ROUGE), (100, 48, "B", ROUGE)):
        c.disc(bx, by, 8, NOIR); c.disc(bx, by, 7, col); texte(c, bx - 3, by - 3, L, 1, BLANC, adv=7)
    for (sx, L) in ((64, "SELECT"), (102, "START")):
        c.ell(sx, 64, 9, 3, NOIR); c.ell(sx, 64, 8, 2, (70, 70, 90)); texte(c, sx - len(L) * 3, 70, L, 1, CREME, adv=6)
    return c


def ill_quete():
    """Les quatre temps de la quete : missions -> indices -> enigme -> tresor, et la barre « vers le tresor »."""
    c = C(160, 90, NUIT); c.rect(0, 0, 160, 90, NUIT)
    r = random.Random(5)
    for _ in range(40): c.px(r.randrange(160), r.randrange(90), BLEU_PALE if r.random() < .5 else NUIT2)
    xs = [3 + i * 42 for i in range(4)]
    for i, x in enumerate(xs):
        c.rect(x, 12, 28, 30, OR); c.rect(x + 1, 13, 26, 28, MARINE)
        texte(c, x + 11, 2, str(i + 1), 1, CREME)
        if i < 3:
            for k in range(6): c.px(x + 30 + k, 27, CREME)
            c.poly([(x + 36, 23), (x + 36, 31), (x + 40, 27)], CREME)
    s = pose("eleve", 0, 0); c.paste(s, xs[0] + 6, 20); texte(c, xs[0] + 20, 14, "!", 1, OR)
    cx, cy = xs[1] + 12, 24                                           # la loupe
    c.disc(cx, cy, 6, CREME); c.disc(cx, cy, 4, CIEL); c.line((cx + 4, cy + 4), (cx + 10, cy + 10), CREME); c.line((cx + 5, cy + 4), (cx + 11, cy + 10), CREME)
    texte(c, xs[2] + 8, 21, "?", 2, OR)
    etoile5(c, xs[3] + 14, 27, 10, OR, BRUN)
    # la barre
    texte(c, 80, 52, "VERS LE TRÉSOR", 1, CREME, ancre="c")
    c.rect(10, 64, 140, 8, CREME); c.rect(11, 65, 138, 6, MARINE); c.rect(11, 65, 97, 6, BLEU_CLAIR)
    c.rect(108, 61, 1, 14, ROUGE)
    etoile5(c, 150, 68, 8, OR, BRUN)
    texte(c, 80, 78, "assez de missions", 1, BLEU_PALE, ancre="c")
    return c

# --- les pages du conte (7), meme taille 160 x 90
CONTE = [ill_naissance, ill_voyage, ill_arrivee, ill_meteorite_tombe, ill_meteorite_posee, ill_silhouette, ill_carte_tresor]
TOUT = {"ciel_nuit": ill_ciel_nuit, "etoile_filante": ill_etoile_filante, "meteorite_tombe": ill_meteorite_tombe,
        "meteorite_posee": ill_meteorite_posee, "voyage": ill_voyage, "arrivee": ill_arrivee, "naissance": ill_naissance,
        "silhouette_joueur": ill_silhouette, "carte_tresor": ill_carte_tresor, "college_silhouette": ill_college,
        "village": ill_village, "saisons_arbre": ill_saisons, "timothee_rouxy": ill_timothee_rouxy, "commandes": ill_commandes, "quete": ill_quete}

if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    for nom, f in TOUT.items():
        c = f(); c.agrandi(6).save(os.path.join(SORTIE, nom + ".png")); print(nom, c.w, "x", c.h, "->", c.w * 6, "x", c.h * 6)
    for i, f in enumerate(CONTE, 1):
        c = f(); c.agrandi(6).save(os.path.join(SORTIE, "conte-%d.png" % i))
