#!/usr/bin/env python3
"""Images du livret qui ne sont pas des illustrations seules : la planche des personnages (sprites du jeu)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pix import *
OUT = os.path.join(RACINE, "docs", "packaging", "illustrations")
GENS = [("Timothée", "eleve", 0, 0), ("Rouxy", "rouxy", 0, 0), ("Louane", "louane", 0, 0), ("Agathe", "agathe", 0, 0), ("Samia", "samia", 0, 0), ("Karim", "karim", 0, 0),
        ("Lise", "lise", 0, 0), ("Mme Chartier", "chartier", 0, 0), ("Lila", "lila", 0, 0), ("Malo", "malo", 0, 0), ("Hugo", "hugo", 0, 0), ("Octave", "octave", 0, 0)]
def personnages():
    cols, W, H = 4, 96, 50
    c = C(cols * W, 3 * H, NUIT); c.rect(0, 0, c.w, c.h, NUIT)
    for i, (nom, f, a, b) in enumerate(GENS):
        x, y = (i % cols) * W, (i // cols) * H
        c.rect(x + 2, y + 2, W - 4, H - 4, MARINE); c.cadre(x + 2, y + 2, W - 4, H - 4, BLEU_PALE, 1)
        s = pose(f, a, b); s = s.resize((32, 32), Image.NEAREST); c.paste(s, x + (W - 32) // 2, y + 5)
        texte(c, x + W // 2, y + 39, nom, 1, CREME, ancre="c")
    return c
if __name__ == "__main__":
    c = personnages(); c.agrandi(4).save(os.path.join(OUT, "personnages.png")); print("personnages", c.w, c.h, "-> x4")
