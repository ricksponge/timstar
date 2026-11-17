#!/usr/bin/env python3
"""PROVISOIRE (ticket T05) : fabrique les donnees de l'ecran de la brigade.

Ce petit outil lit donnees/provisoire/brigade.txt (une grille de lettres de blocs)
et ecrit build/donnees/ecran_provisoire.inc : la carte, les palettes, les
personnages fixes et la carte de collision, dans le meme format qu'avant T05.
Il sera remplace par le module « cartes » (ticket T06) : ne pas s'y attacher.

Format du fichier (les commentaires commencent par « ; ») :
  zone bourg
  grille            puis 18 lignes de 20 lettres de blocs
  bloque <colonne> <ligne> <largeur> <hauteur>    cases en plus infranchissables
  perso <nom> <x> <y>                             personnage fixe, en pixels
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402
from dessins import ErreurDessin, Source  # noqa: E402

LARGEUR, HAUTEUR = 20, 18


def lire_ecran(chemin, racine=None):
    src = Source(chemin, racine)
    e = {"zone": None, "grille": [], "bloque": [], "persos": []}
    dans_grille = False
    for n, ligne in dessins.lignes_utiles(chemin):
        if dans_grille and len(e["grille"]) < HAUTEUR:
            e["grille"].append((n, ligne))
            continue
        mots = ligne.split()
        if mots[0] == "zone" and len(mots) == 2:
            e["zone"] = mots[1]
        elif mots[0] == "grille" and len(mots) == 1:
            dans_grille = True
        elif mots[0] == "bloque" and len(mots) == 5:
            e["bloque"].append((n, [dessins.lire_entier(m, src, n, "case") for m in mots[1:]]))
        elif mots[0] == "perso" and len(mots) == 4:
            e["persos"].append((n, mots[1], dessins.lire_entier(mots[2], src, n, "x"),
                                dessins.lire_entier(mots[3], src, n, "y")))
        else:
            raise src.erreur(n, f"ligne incomprise : « {ligne} »")
    if e["zone"] is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « zone <nom> »")
    if len(e["grille"]) != HAUTEUR:
        raise ErreurDessin(f"{src.court} : la grille a {len(e['grille'])} lignes, il en faut {HAUTEUR}")
    return src, e


def fabriquer(donnees, sortie):
    racine = os.path.dirname(os.path.abspath(donnees))
    palettes, zones, persos = dessins.charger_tout(donnees)
    src, e = lire_ecran(os.path.join(donnees, "provisoire", "brigade.txt"), racine)
    if e["zone"] not in zones:
        raise ErreurDessin(f"{src.court} : zone « {e['zone']} » inconnue")
    z = zones[e["zone"]]
    par_lettre = {b.lettre: b for b in z.blocs}

    carte, attrs, coll = [], [], [[0] * 32 for _ in range(HAUTEUR)]
    for y, (n, ligne) in enumerate(e["grille"]):
        if len(ligne) != LARGEUR:
            raise src.erreur(n, f"la ligne a {len(ligne)} lettres, il en faut {LARGEUR}")
        lc, la = [], []
        for x, ch in enumerate(ligne):
            b = par_lettre.get(ch)
            if b is None:
                raise src.erreur(n, f"colonne {x} : la lettre « {ch} » n'est le bloc d'aucune ligne de la zone")
            lc.append(b.tuile_video)
            la.append(b.palette)
            coll[y][x] = 1 if b.collision in dessins.TYPES_BLOQUANTS else 0
        carte.append(lc)
        attrs.append(la)
    for n, (cx, cy, cw, ch) in e["bloque"]:
        if cx + cw > LARGEUR or cy + ch > HAUTEUR:
            raise src.erreur(n, "ce rectangle sort de l'écran (20 × 18 cases)")
        for y in range(cy, cy + ch):
            for x in range(cx, cx + cw):
                coll[y][x] = 1

    par_nom = {p.nom: p for p in persos.liste}
    oam = []
    for n, nom, x, y in e["persos"]:
        if nom not in par_nom:
            raise src.erreur(n, f"personnage « {nom} » inconnu")
        for (r, c) in sorted(par_nom[nom].morceaux):
            tuile, slot = persos.numeros[(nom, r, c)]
            oam.append((y + r * 8 + 16, x + c * 8 + 8, tuile, slot))

    o = ["; Fichier fabrique par tools/ecran_provisoire.py - PROVISOIRE, remplace par le module cartes (T06).",
         "", 'SECTION "EcranProvisoire", ROM0', "",
         "; quelle tuile dans chaque case de l'ecran (20 x 18)", "TileMap:"]
    o += ["    db " + ",".join(f"{v:3d}" for v in l) for l in carte]
    o += ["", "; quelle palette dans chaque case", "AttrMap:"]
    o += ["    db " + ",".join(str(v) for v in l) for l in attrs]
    o.append("")
    o += dessins.asm_palettes("BGPalettes", dessins.couleurs_bg(palettes, z), False)
    o.append("")
    o += dessins.asm_palettes("OBJPalettes", persos.palettes, True)
    o += ["", "; personnages immobiles : Y, X, tuile, palette", "StaticOAM:"]
    o += [f"    db {y},{x},{t},{p}" for y, x, t, p in oam]
    o += ["StaticOAMEnd:", "", "; 1 = infranchissable (32 cases par ligne)", "CollisionMap:"]
    o += ["    db " + ",".join(str(v) for v in l) for l in coll]
    o.append("")
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "ecran_provisoire.inc"), "w") as f:
        f.write("\n".join(o))
    print(f"écran provisoire : {len(oam)} morceaux de personnages fixes")


def main(argv):
    if len(argv) != 3:
        print("usage : ecran_provisoire.py <dossier donnees> <dossier de sortie>", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2])
    except ErreurDessin as e:
        print(f"ERREUR (écran provisoire) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
