#!/usr/bin/env python3
"""Fabrique l'image PNG d'un ecran a partir de son fichier texte, de la planche de sa zone et des
palettes (rendu fidele a la console : couleurs sur 5 bits, personnages poses, agrandi x3).

  captures.py ecran <donnees> <IDENTIFIANT> <image.png> [--boite]
  captures.py tout  <donnees> <dossier> [prefixe]      une image par ecran + une image d'ensemble

L'image d'ensemble assemble les ecrans selon leurs voisins declares (nord/est/sud/ouest).
Option --boite : grise les 5 dernieres rangees (la boite de dialogue les couvre).
Ce n'est PAS une capture du moteur : c'est un controle visuel des donnees (le moteur n'affiche pas
encore tous les ecrans).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cartes  # noqa: E402
import dessins  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

ECHELLE = 3


def rgb_console(c):
    """La couleur comme l'emulateur PyBoy la montre : 5 bits par composante, poids faibles a zero
    (c'est ce que les captures des tests contiennent ; le test compare l'outil a la console pixel pour pixel)."""
    return tuple((v >> 3) << 3 for v in c)


def image_ecran(e, palettes, zones, persos, echelle=ECHELLE, boite=False):
    """L'image (20 x 18 cases) de l'ecran e, telle que la console la montre."""
    z = zones[e.zone]
    pals = dessins.couleurs_bg(palettes, z, e.accent)   # T58 : l'accent de l'ecran, sinon celui de la zone
    img = Image.new("RGB", (cartes.LARGEUR * 8, cartes.HAUTEUR * 8))
    px = img.load()
    for y, ligne in enumerate(e.blocs):
        for x, b in enumerate(ligne):
            t = z.tuiles_planche[b.tuile]
            pal = pals[b.palette]
            for j in range(8):
                for i in range(8):
                    px[x * 8 + i, y * 8 + j] = rgb_console(t[j][i])
    # personnages : motif = chiffres 0 (transparent) a 3 ; couleurs = palette d'objets du morceau
    par_nom = {p.nom: p for p in persos.liste}
    for p in e.persos:
        if p["presence"] != "toujours":
            continue                    # T22 : absent au depart (il n'apparait que quand un drapeau est leve)
        perso = par_nom[p["nom"]]
        if perso.nb_images:
            # T22 : un personnage a poses (Lea, Nadia...) : sa planche a une pose par direction ; on dessine
            # l'image immobile de son regard, comme le moteur (4 morceaux, miroir possible)
            morceaux = [(i // 2, i % 2, persos.motif(perso, t), persos.palette_de(perso, a & 7), a & dessins.ATTR_MIROIR)
                        for i, (t, a) in enumerate(perso.poses[(p["regard"], 0)])]
        else:
            morceaux = [(r, c, motif, persos.palettes[slot], 0) for (r, c), (motif, slot) in sorted(perso.morceaux.items())]
        for r, c, motif, cols, miroir in morceaux:
            for j in range(8):
                for i in range(8):
                    k = int(motif[j][i])
                    if k:
                        ii = 7 - i if miroir else i
                        px[(p["col"] + c) * 8 + ii, (p["ligne"] + r) * 8 + j] = rgb_console(cols[k - 1])
    img = img.resize((img.width * echelle, img.height * echelle), 0)
    if boite:
        voile = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(voile)
        d.rectangle([0, 13 * 8 * echelle, img.width, img.height], fill=(0, 0, 0, 110))
        img = Image.alpha_composite(img.convert("RGBA"), voile).convert("RGB")
    return img


def placer(ecrans, depart):
    """Position (colonne, ligne) de chaque ecran relie a `depart` par les voisins declares."""
    delta = {"nord": (0, -1), "sud": (0, 1), "est": (1, 0), "ouest": (-1, 0)}
    pos, pile = {depart: (0, 0)}, [depart]
    while pile:
        i = pile.pop()
        for c in cartes.COTES:
            v = ecrans[i].voisins[c][1]
            if v and v in ecrans and v not in pos:        # (un voisin hors de la liste donnee : on ne le place pas)
                pos[v] = (pos[i][0] + delta[c][0], pos[i][1] + delta[c][1])
                pile.append(v)
    return pos


def image_ensemble(ecrans, palettes, zones, persos, depart="BOURG-01", echelle=2):
    pos = placer(ecrans, depart)
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    w, h = cartes.LARGEUR * 8 * echelle, cartes.HAUTEUR * 8 * echelle
    img = Image.new("RGB", ((max(xs) - min(xs) + 1) * w, (max(ys) - min(ys) + 1) * h), (0x20, 0x20, 0x28))
    for ident, (x, y) in pos.items():
        vignette = image_ecran(ecrans[ident], palettes, zones, persos, echelle)
        img.paste(vignette, ((x - min(xs)) * w, (y - min(ys)) * h))
    return img


def fabriquer(donnees, dossier, prefixe="T08-bourg"):
    ecrans, palettes, zones, persos = cartes.charger_ecrans(donnees)
    os.makedirs(dossier, exist_ok=True)
    for ident, e in sorted(ecrans.items()):
        nom = f"{prefixe}-{ident.split('-')[1]}.png" if ident.startswith("BOURG") else f"{prefixe}-{ident.lower()}.png"
        image_ecran(e, palettes, zones, persos).save(os.path.join(dossier, nom))
    image_ensemble(ecrans, palettes, zones, persos).save(os.path.join(dossier, f"{prefixe}-ensemble.png"))


def main(argv):
    try:
        if len(argv) >= 5 and argv[1] == "ecran":
            ecrans, palettes, zones, persos = cartes.charger_ecrans(argv[2])
            if argv[3] not in ecrans:
                raise ErreurDessin(f"écran « {argv[3]} » inconnu (connus : {', '.join(sorted(ecrans))})")
            image_ecran(ecrans[argv[3]], palettes, zones, persos, boite="--boite" in argv).save(argv[4])
        elif len(argv) >= 4 and argv[1] == "tout":
            fabriquer(argv[2], argv[3], *(argv[4:5]))
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except ErreurDessin as e:
        print(f"ERREUR (captures) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
