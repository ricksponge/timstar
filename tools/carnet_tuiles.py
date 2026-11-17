#!/usr/bin/env python3
"""Tuiles du carnet, page Collection (ticket T48) : donnees/interface/carnet/tuiles.txt -> src/carnet/page4_tuiles.inc.

Le fichier texte decrit des images de 16 x 16 pixels, un caractere par pixel :
    .  blanc (couleur 0)   b  bleu clair (1)   n  marine (2)   k  noir (3)      (palette d'interface, palette 7)
    image <nom>
    <16 lignes de 16 caracteres>
Une image = 4 tuiles, rangees dans l'ordre haut gauche, haut droite, bas gauche, bas droite. Les images se suivent dans
l'ordre du fichier. L'outil ecrit DEF CC_IMG_<NOM> EQU <rang> pour chaque image, puis les octets (section ROMX de la
banque BANQUE_CARNET). Le fichier .inc est suivi par git : apres un changement du dessin, relancer cet outil.

    python3 tools/carnet_tuiles.py            ecrit src/carnet/page4_tuiles.inc
    python3 tools/carnet_tuiles.py --verifier  rend 1 si le .inc n'est pas a jour
"""
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(RACINE, "donnees", "interface", "carnet", "tuiles.txt")
SORTIE = os.path.join(RACINE, "src", "carnet", "page4_tuiles.inc")
COULEURS = {".": 0, "b": 1, "n": 2, "k": 3}


class ErreurCarnet(Exception):
    pass


def lire(chemin=SOURCE):
    """Rend [(nom, [16 lignes])] ; refuse une image mal formee."""
    images, nom, lignes = [], None, []

    def fermer():
        if nom is None:
            return
        if len(lignes) != 16:
            raise ErreurCarnet("image %s : %d lignes au lieu de 16" % (nom, len(lignes)))
        images.append((nom, lignes[:]))

    with open(chemin, encoding="utf-8") as f:
        for n, brut in enumerate(f, 1):
            ligne = brut.rstrip("\n")
            if not ligne.strip() or ligne.startswith(";"):
                continue
            m = re.match(r"image ([a-z0-9_]+)$", ligne)
            if m:
                fermer()
                nom, lignes = m.group(1), []
                if any(nom == i[0] for i in images):
                    raise ErreurCarnet("ligne %d : l'image %s existe deja" % (n, nom))
                continue
            if nom is None:
                raise ErreurCarnet("ligne %d : un dessin avant la ligne « image nom »" % n)
            if len(ligne) != 16 or any(c not in COULEURS for c in ligne):
                raise ErreurCarnet("ligne %d (image %s) : 16 caracteres parmi . b n k attendus" % (n, nom))
            lignes.append(ligne)
    fermer()
    if not images:
        raise ErreurCarnet("aucune image dans " + chemin)
    return images


def tuile(lignes, x0, y0):
    octets = []
    for y in range(y0, y0 + 8):
        lo = hi = 0
        for x in range(x0, x0 + 8):
            c = COULEURS[lignes[y][x]]
            lo = (lo << 1) | (c & 1)
            hi = (hi << 1) | (c >> 1)
        octets += [lo, hi]
    return octets


def octets_de(images):
    """Les octets de toutes les tuiles : 4 par image (haut gauche, haut droite, bas gauche, bas droite)."""
    sortie = []
    for _, lignes in images:
        for y0, x0 in ((0, 0), (0, 8), (8, 0), (8, 8)):
            sortie += tuile(lignes, x0, y0)
    return sortie


def generer(images):
    t = ["; Fichier fabrique par tools/carnet_tuiles.py depuis donnees/interface/carnet/tuiles.txt - ne pas modifier a la main.",
         "; Les images de la page Collection du carnet (ticket T48) : 4 tuiles chacune, rangees dans l'ordre du fichier source.", ""]
    for i, (nom, _) in enumerate(images):
        t.append("DEF CC_IMG_%s EQU %d" % (nom.upper(), i))
    t.append("DEF CC_NB_IMAGES EQU %d" % len(images))
    t += ["", 'SECTION "CarnetPage4_tuiles", ROMX, BANK[BANQUE_CARNET]', "", "Tuiles_CarnetP4:"]
    o = octets_de(images)
    for i in range(0, len(o), 16):
        t.append("    db " + ", ".join("$%02X" % b for b in o[i:i + 16]))
    t += ["Tuiles_CarnetP4Fin:", ""]
    return "\n".join(t)


def main():
    texte = generer(lire())
    if "--verifier" in sys.argv:
        with open(SORTIE, encoding="utf-8") as f:
            return 0 if f.read() == texte else 1
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write(texte)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ErreurCarnet as e:
        print("ERREUR :", e)
        sys.exit(2)
