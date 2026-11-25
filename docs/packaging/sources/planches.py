#!/usr/bin/env python3
"""Planches de packaging de TIMSTAR : jaquette, etiquette, affiche, carre, banniere.
Usage : python3 docs/packaging/sources/planches.py   -> PNG dans docs/packaging/planches/
Chaque planche est dessinee sur une grille logique, puis agrandie d'un coefficient entier (GP), au plus proche voisin.
Dimensions reelles : 12 pixels par millimetre (environ 305 dpi) sauf l'etiquette (24 pixels par millimetre)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pix import *
import illustrations as I

OUT = os.path.join(RACINE, "docs", "packaging", "planches")
os.makedirs(OUT, exist_ok=True)

def cap(dossier, nom): return capture(f"docs/archive/captures-solution/{dossier}/{nom}.png")
def cadre_image(c, im, x, y, ep=2, col=CREME):
    im = im.im if isinstance(im, C) else im
    c.rect(x - ep, y - ep, im.width + 2 * ep, im.height + 2 * ep, col); c.im.paste(im, (x, y)); c.d = ImageDraw.Draw(c.im)
def sprite_k(c, nom, x, y, k, col=0, lig=0):
    s = pose(nom, col, lig); s = s.resize((s.width * k, s.height * k), Image.NEAREST); c.paste(s, x, y); return s.size
def ombre_portee(c, cx, y, rx): c.ell(cx, y, rx, 2, mix(c.get(cx, y), (0, 0, 0), .5))
def centre(c, y, s, k=1, col=CREME, ombre=None, w=None, adv=7): return texte(c, (w or c.w) // 2, y, s, k, col, ombre, ancre="c", adv=adv)
def pastille(c, x, y, s, fond=MARINE, col=CREME, bord=BLEU_PALE):
    w = len(s) * 7 + 8; c.rect(x, y, w, 14, bord); c.rect(x + 1, y + 1, w - 2, 12, fond); texte(c, x + 4, y + 3, s, 1, col); return w
def etendre(c, b):
    g = C(c.w + 2 * b, c.h + 2 * b); g.im.paste(c.im, (b, b))
    for x in range(b): 
        g.im.paste(c.im.crop((0, 0, 1, c.h)), (x, b)); g.im.paste(c.im.crop((c.w - 1, 0, c.w, c.h)), (b + c.w + x, b))
    row = g.im.crop((0, b, g.w, b + 1)); rowb = g.im.crop((0, b + c.h - 1, g.w, b + c.h))
    for y in range(b): g.im.paste(row, (0, y)); g.im.paste(rowb, (0, b + c.h + y))
    g.d = ImageDraw.Draw(g.im); return g
def sauve(c, k, nom, dossier=OUT):
    p = os.path.join(dossier, nom); im = c.agrandi(k); im.save(p, dpi=(305, 305)); print(f"{nom:34s} {im.width} x {im.height} px  (grille {c.w} x {c.h}, x{k})"); return im

MENTION = "Jeu de fiction : personnages et situations inventés."
CONSOLE = "Pour console portable compatible Game Boy Color"

# ================================================================== JAQUETTE (gp 4)
def face(variante="A"):
    c = I.ciel(390, 420, graine=5, etoiles=170)
    c.cadre(8, 8, 374, 404, BLEU_PALE, 2); c.cadre(12, 12, 366, 396, MARINE, 1)
    pastille(c, 20, 20, "1 JOUEUR"); pastille(c, 390 - 20 - 7 * 11 - 8, 20, "AVENTURE", ROUGE, BLANC, CREME)
    # titre
    logo(c, (390 - largeur_logo(3)) // 2, 52, 3)
    centre(c, 134, "Une étoile est tombée.", 2, CREME, BRUN)
    centre(c, 156, "Retrouve-la !", 2, OR, BRUN)
    # grande image
    if variante == "A":
        sc = I.ill_meteorite_tombe(); lueur_ok = True
    else:
        sc = I.ill_silhouette()
    im = sc.agrandi(2)                       # 320 x 180 : chaque pixel de jeu = 2 pixels logiques, soit 8 pixels imprimes
    cadre_image(c, im, 35, 190, 4, OR); c.cadre(31, 186, 328, 188, BRUN, 1)
    # personnages
    if variante == "A":
        sprite_k(c, "eleve", 54, 318, 4); sprite_k(c, "rouxy", 262, 322, 4, 0, 2)
    else:
        sprite_k(c, "eleve", 54, 318, 4); sprite_k(c, "rouxy", 262, 322, 4, 0, 2)
    centre(c, 396, CONSOLE, 1, BLEU_PALE)
    return c

def dos():
    c = I.ciel(390, 420, graine=8, etoiles=150)
    c.cadre(8, 8, 374, 404, BLEU_PALE, 2); c.cadre(12, 12, 366, 396, MARINE, 1)
    logo(c, (390 - largeur_logo(1)) // 2, 20, 1)
    txt = ("Une étoile est tombée du ciel. Elle se cache et elle attend. "
           "Fais des missions, trouve les indices, résous l'énigme : le trésor est au bout.")
    L = coupe(txt, 25)
    for i, l in enumerate(L): texte(c, 195, 50 + i * 22, l, 2, CREME, ancre="c")
    y = 50 + len(L) * 22 + 6
    a, b = cap("a_l_etang", "01-lieu").crop((0, 0, 160, 120)), cap("avec_rouxy", "01-lieu").crop((0, 0, 160, 120))
    cadre_image(c, a, 28, y, 2, CREME); cadre_image(c, b, 202, y, 2, CREME)
    y += 128
    centre(c, y, "Missions libres, carnet, carte, objets et Rouxy.", 1, BLEU_PALE)
    y += 16; x = 30
    for s in ("1 JOUEUR", "SAUVEGARDE AUTO", "SANS CHRONO"): x += pastille(c, x, y, s) + 8
    y += 20
    centre(c, y, MENTION, 1, CREME); centre(c, y + 11, "Une cartouche unique, faite pour Timothée.", 1, BLEU_PALE)
    centre(c, 396, CONSOLE, 1, BLEU_PALE)
    return c

def tranche():
    t = C(420, 60, NUIT); t.im.paste(I.ciel(420, 60, graine=3, etoiles=40).im, (0, 0)); t.d = ImageDraw.Draw(t.im)
    logo(t, 110, 18, 1, "TIMSTAR"); 
    etoile5(t, 40, 30, 11, OR, BRUN); etoile5(t, 380, 30, 11, OR, BRUN)
    t.rect(0, 0, 420, 3, BLEU_PALE); t.rect(0, 57, 420, 3, BLEU_PALE)
    r = t.im.transpose(Image.ROTATE_270)          # le titre se lit de haut en bas (usage francais)
    c = C(60, 420); c.im = r; c.d = ImageDraw.Draw(r); return c

def jaquette():
    d, t, f = dos(), tranche(), face("A")
    mid = C(840, 420); mid.im.paste(d.im, (0, 0)); mid.im.paste(t.im, (390, 0)); mid.im.paste(f.im, (450, 0))
    return etendre(mid, 9)       # fond perdu 3 mm = 9 pixels logiques
def gabarit(c):
    g = C(c.w, c.h); g.im.paste(c.im); R = (255, 40, 40); V = (40, 255, 255)
    for x in (9, 399, 459, 849): g.rect(x, 0, 1, c.h, R if x in (9, 849) else V)
    for y in (9, 429): g.rect(0, y, c.w, 1, R)
    texte(g, 12, 12, "COUPE", 1, R, NOIR); texte(g, 402, 12, "PLI", 1, V, NOIR)
    return g

# ================================================================== ETIQUETTE (gp 6) 36 x 30 mm + 1 mm de fond perdu
def etiquette():
    c = I.ciel(152, 128, graine=14, etoiles=60)
    c.cadre(5, 5, 142, 118, BLEU_PALE, 1)
    logo(c, (152 - largeur_logo(1)) // 2, 12, 1)
    I.comete(c, 20, 40, 70, 54, CREME, (255, 170, 60), 2); lueur(c, 70, 54, 9, (255, 205, 90)); I.rocher(c, 70, 54, 5, 4)
    etoile4(c, 122, 44, 3, CREME, BLEU_PALE); etoile4(c, 34, 62, 2, CREME, BLEU_PALE)
    I.collines(c, 98, 0, NUIT3, 3, 3, 50)
    sprite_k(c, "eleve", 34, 74, 2); sprite_k(c, "rouxy", 92, 78, 2, 0, 2)
    centre(c, 64, "Aventure", 1, OR, BRUN); 
    centre(c, 111, "Pour Timothée", 1, CREME)
    return c
def etiquette_gabarit(c):
    g = C(c.w, c.h); g.im.paste(c.im); R = (255, 40, 40)
    g.cadre(4, 4, c.w - 8, c.h - 8, R, 1); return g

# ================================================================== AFFICHE A3 (gp 12) 297 x 420 mm
def affiche():
    c = I.ciel(297, 420, graine=22, etoiles=420, haut=NUIT3, bas=(46, 74, 150))
    logo(c, (297 - largeur_logo(2)) // 2, 26, 2)
    for i, l in enumerate(("Une étoile est", "tombée du ciel.")): centre(c, 88 + i * 24, l, 2, CREME, BRUN)
    for i, l in enumerate(("Sauras-tu la", "retrouver ?")): centre(c, 148 + i * 24, l, 2, OR, BRUN)
    I.comete(c, 10, 196, 196, 262, CREME, (255, 150, 50), 10); I.comete(c, 36, 186, 196, 262, CREME, (255, 110, 40), 4)
    lueur(c, 196, 262, 54, (255, 205, 90)); I.rocher(c, 196, 262, 28, 4)
    for dx, dy in ((-38, -30), (40, -24), (-42, 18), (38, 32), (6, -50)): etoile4(c, 196 + dx, 262 + dy, 3, BLANC, CIEL)
    I.collines(c, 304, 0, (14, 40, 70), 2, 8, 120); I.collines(c, 314, 0, NUIT3, 9, 6, 70); I.maisons_nuit(c, 316, 3, 9)
    c.rect(0, 316, 297, 104, NUIT3)
    for y in range(316, 420, 4):
        for x in range((y // 4 % 2) * 4, 297, 8): c.rect(x, y, 1, 1, (20, 30, 70))
    sprite_k(c, "eleve", 70, 276, 6); sprite_k(c, "rouxy", 178, 290, 6, 0, 2)
    etapes = ("MISSIONS", "INDICES", "ÉNIGME", "TRÉSOR"); tot = sum(len(s) * 7 + 8 for s in etapes) + 3 * 14
    x0 = (297 - tot) // 2
    for i, s in enumerate(etapes):
        x0 += pastille(c, x0, 372, s, MARINE, CREME, OR)
        if i < 3: texte(c, x0 + 3, 375, "»", 1, OR); x0 += 14
    centre(c, 389, "Pour console portable", 1, BLEU_PALE); centre(c, 398, "compatible Game Boy Color", 1, BLEU_PALE)
    c.cadre(8, 8, 281, 404, BLEU_PALE, 2); c.cadre(13, 13, 271, 394, MARINE, 1)
    return c

# ================================================================== CARRE (gp 4) 1080 x 1080
def carre():
    c = I.ciel(270, 270, graine=33, etoiles=120)
    c.cadre(6, 6, 258, 258, BLEU_PALE, 2); c.cadre(10, 10, 250, 250, MARINE, 1)
    logo(c, (270 - largeur_logo(2)) // 2, 20, 2)
    cadre_image(c, I.ill_meteorite_posee(), 55, 80, 3, OR)
    centre(c, 180, "Un jeu rien que", 2, CREME, BRUN); centre(c, 202, "pour Timothée !", 2, OR, BRUN)
    sprite_k(c, "eleve", 18, 224, 2); sprite_k(c, "rouxy", 222, 226, 2, 0, 2)
    centre(c, 240, "Bientôt dans tes mains", 1, BLEU_PALE)
    return c

# ================================================================== BANNIERE (gp 4) 1920 x 640
def banniere():
    c = I.ciel(480, 160, graine=44, etoiles=150)
    I.comete(c, 150, 6, 330, 60, CREME, (255, 170, 60), 4); lueur(c, 330, 60, 18, (255, 205, 90)); I.rocher(c, 330, 60, 9, 4)
    etoile4(c, 400, 22, 3, CREME, BLEU_PALE); etoile4(c, 280, 100, 2, CREME, BLEU_PALE); etoile4(c, 440, 70, 2, CREME, BLEU_PALE)
    I.collines(c, 134, 0, (14, 40, 70), 2, 5, 120); I.collines(c, 144, 0, NUIT3, 9, 4, 60); I.maisons_nuit(c, 146, 5, 14)
    c.rect(0, 146, 480, 14, NUIT3)
    logo(c, 24, 26, 2)
    texte(c, 26, 82, "Une étoile est tombée du ciel.", 1, CREME, BRUN)
    texte(c, 26, 96, "Missions, indices, énigme : trouve le trésor !", 1, OR, BRUN)
    sprite_k(c, "eleve", 390, 108, 2); sprite_k(c, "rouxy", 428, 118, 2, 0, 2)
    texte(c, 26, 120, "Une aventure pour Timothée", 1, BLEU_PALE)
    return c

if __name__ == "__main__":
    f_a, f_b, d, t = face("A"), face("B"), dos(), tranche()
    sauve(f_a, 4, "jaquette-face-A.png"); sauve(f_b, 4, "jaquette-face-B.png"); sauve(d, 4, "jaquette-dos.png"); sauve(t, 4, "jaquette-tranche.png")
    j = jaquette(); sauve(j, 4, "jaquette-complete.png"); sauve(gabarit(j), 4, "jaquette-gabarit.png")
    e = etiquette(); sauve(e, 6, "etiquette.png"); sauve(etiquette_gabarit(e), 6, "etiquette-gabarit.png")
    sauve(affiche(), 12, "affiche-A3.png"); sauve(carre(), 4, "carre-1080.png"); sauve(banniere(), 4, "banniere-1920x640.png")
