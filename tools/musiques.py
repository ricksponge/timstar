#!/usr/bin/env python3
"""Fabrique la musique du jeu (ticket T57).

  musiques.py <donnees> <sortie>

Lit donnees/musiques/*.txt (un morceau par fichier) et ecrit dans <sortie> :
  musique_numeros.inc   les numeros MUS_xxx et MUS_NB (aucun octet de cartouche)
  musique_donnees.inc   TableMusiques, TableHauteurs, TablePercMusique, les morceaux et leurs flux

Le format d'un fichier est decrit dans donnees/musiques/essai.txt (et la ligne « sans_boucle », voir intro.txt : le morceau
joue une fois puis se tait ; sans elle il reboucle). Rien n'est devine : une note inconnue, une
longueur hors de 1 a 255, une voie qui ne dure pas autant que les autres, un morceau sans voie : l'outil
s'arrete avec un message qui dit le fichier, la ligne et ce qui ne va pas.
Le format lu par le moteur (src/musique.asm) : en-tete de 4 voies (r1, r2, adresse du flux) + 16 octets d'onde ;
un flux est une suite de paires (note, longueur) finie par $FF.
"""
import glob
import os
import re
import sys

NOMS = ["do", "do#", "re", "re#", "mi", "fa", "fa#", "sol", "sol#", "la", "la#", "si"]
OCTAVE_MIN, OCTAVE_MAX = 2, 6
NB_NOTES = (OCTAVE_MAX - OCTAVE_MIN + 1) * 12          # 60 : do2 a si6 ; l'indice 0 est le silence
# Les percussions : (nom, enveloppe rNR42, bruit rNR43). Le numero est la place + 1 (0 = silence).
PERCUSSIONS = [("bombe", 0xA2, 0x5C), ("caisse", 0x93, 0x34), ("charley", 0x51, 0x10)]
LONGUEUR_MAX = 255
# Fin d'un flux : $FF = le morceau reboucle (MUS_BOUCLE de src/musique.asm) ; $FE = il ne reboucle pas : la voie se tait
# pour de bon (MUS_FINI de src/musique.asm). Un morceau est sans boucle quand son fichier a la ligne « sans_boucle ».
FIN_BOUCLE = 0xFF
FIN_SANS_BOUCLE = 0xFE
TIMBRES = {12: 0x00, 25: 0x40, 50: 0x80, 75: 0xC0}      # pourcentage -> bits 7 et 6
VOLUMES = {100: 0x20, 50: 0x40, 25: 0x60}               # voie 3 : bits 6 et 5 de rNR32


class Erreur(Exception):
    pass


def hauteur(indice):
    """La valeur 11 bits de la puce pour la note d'indice 1 a NB_NOTES (formule : 2048 - 131072 / frequence)."""
    midi = 36 + indice - 1                               # do2 = 36
    freq = 440.0 * 2 ** ((midi - 69) / 12)
    return round(2048 - 131072 / freq)


def indice_note(nom):
    m = re.fullmatch(r"(do#?|re#?|mi|fa#?|sol#?|la#?|si)([0-9])", nom)
    if not m or m.group(1) not in NOMS:
        return None
    octave = int(m.group(2))
    if not OCTAVE_MIN <= octave <= OCTAVE_MAX:
        return None
    return (octave - OCTAVE_MIN) * 12 + NOMS.index(m.group(1)) + 1


def lire_morceau(chemin):
    nom, voies, flux, onde, boucle = None, {}, {}, None, True
    base = os.path.basename(chemin)

    def echec(n, texte):
        raise Erreur(f"{base} ligne {n} : {texte}")

    with open(chemin, encoding="utf-8") as f:
        lignes = f.read().splitlines()
    for n, brut in enumerate(lignes, 1):
        ligne = brut.split("#")[0] if brut.lstrip().startswith("#") else brut
        ligne = ligne.strip()
        if not ligne:
            continue
        if ligne.startswith("morceau "):
            nom = ligne.split()[1]
            if not re.fullmatch(r"[a-z][a-z0-9_]*", nom):
                echec(n, f"nom de morceau « {nom} » : minuscules, chiffres et _ seulement")
        elif ligne == "sans_boucle":
            boucle = False
        elif ligne.startswith("voie "):
            mots = ligne.split()
            if len(mots) < 3 or mots[1] not in "1234" or len(mots[1]) != 1:
                echec(n, "« voie N nom reglages » avec N de 1 a 4")
            reglages = dict(m.split("=", 1) for m in mots[3:] if "=" in m)
            r1 = r2 = 0
            if mots[1] in "12":
                if int(reglages.get("timbre", -1)) not in TIMBRES:
                    echec(n, f"timbre= doit valoir {sorted(TIMBRES)}")
                r1 = TIMBRES[int(reglages["timbre"])]
                if "enveloppe" not in reglages:
                    echec(n, "enveloppe= manque")
                r2 = int(reglages["enveloppe"].replace("$", "0x"), 16)
                if r2 >> 4 == 0:
                    echec(n, "enveloppe= : un volume de depart a zero ne fait aucun son")
            elif mots[1] == "3":
                if int(reglages.get("volume", -1)) not in VOLUMES:
                    echec(n, f"volume= doit valoir {sorted(VOLUMES)}")
                r1 = VOLUMES[int(reglages["volume"])]
            voies[int(mots[1])] = (r1, r2)
        elif ligne.startswith("onde "):
            h = ligne.split()[1]
            if not re.fullmatch(r"[0-9A-Fa-f]{32}", h):
                echec(n, "onde : 32 chiffres hexadecimaux (16 octets)")
            onde = bytes.fromhex(h)
        elif re.match(r"[1-4]:", ligne):
            v = int(ligne[0])
            if v not in voies:
                echec(n, f"la voie {v} n'est pas declaree plus haut")
            if v in flux:
                echec(n, f"la voie {v} est ecrite deux fois")
            evenements = []
            for mot in ligne[2:].split():
                if ":" not in mot:
                    echec(n, f"« {mot} » : il faut note:longueur")
                note, longueur = mot.rsplit(":", 1)
                if not longueur.isdigit() or not 1 <= int(longueur) <= LONGUEUR_MAX:
                    echec(n, f"« {mot} » : la longueur va de 1 a {LONGUEUR_MAX}")
                if note == "-":
                    i = 0
                elif v == 4:
                    noms = [p[0] for p in PERCUSSIONS]
                    if note not in noms:
                        echec(n, f"« {note} » : percussion inconnue ({', '.join(noms)})")
                    i = noms.index(note) + 1
                else:
                    i = indice_note(note)
                    if i is None:
                        echec(n, f"« {note} » : note inconnue (do2 a si6)")
                evenements.append((i, int(longueur)))
            flux[v] = evenements
        else:
            echec(n, f"ligne incomprise : {ligne[:40]}")
    if nom is None:
        raise Erreur(f"{base} : pas de ligne « morceau nom »")
    if not flux:
        raise Erreur(f"{base} : aucune voie ecrite")
    if 3 in voies and onde is None:
        raise Erreur(f"{base} : la voie 3 demande une ligne « onde ... »")
    durees = {v: sum(l for _, l in e) for v, e in flux.items()}
    if len(set(durees.values())) != 1:
        raise Erreur(f"{base} : les voies ne durent pas autant de pas {durees} : le morceau derive a chaque tour")
    return {"nom": nom, "voies": voies, "flux": flux, "onde": onde or bytes(16), "duree": durees[min(durees)],
            "boucle": boucle}


def fabriquer(donnees, sortie):
    fichiers = sorted(glob.glob(os.path.join(donnees, "musiques", "*.txt")))
    if not fichiers:
        raise Erreur("aucun morceau dans donnees/musiques")
    morceaux = [lire_morceau(f) for f in fichiers]
    noms = [m["nom"] for m in morceaux]
    if len(set(noms)) != len(noms) or len(noms) > 254:
        raise Erreur("deux morceaux portent le meme nom, ou plus de 254 morceaux")
    os.makedirs(sortie, exist_ok=True)
    num = ["; fabrique par tools/musiques.py : ne pas modifier a la main", ""]
    for i, m in enumerate(morceaux):
        num.append(f"DEF MUS_{m['nom'].upper()} EQU {i}")
    num.append(f"DEF MUS_NB EQU {len(morceaux)}")
    with open(os.path.join(sortie, "musique_numeros.inc"), "w", encoding="utf-8") as f:
        f.write("\n".join(num) + "\n")
    d = ["; fabrique par tools/musiques.py : ne pas modifier a la main", "", "TableMusiques:"]
    d += [f"    dw Morceau_{m['nom']}" for m in morceaux]
    d += ['ASSERT (@ - TableMusiques) / 2 == MUS_NB, "TableMusiques : un morceau par numero"', ""]
    d.append("; la hauteur de chaque note (indice 1 = do2) ; l'indice 0 est le silence")
    d.append("TableHauteurs:")
    d.append("    dw 0")
    d += [f"    dw {hauteur(i)}" for i in range(1, NB_NOTES + 1)]
    d.append("TablePercMusique:")
    d.append("    dw 0")
    d += [f"    db ${e:02X}, ${b:02X}    ; {n}" for n, e, b in PERCUSSIONS]
    d.append("")
    for m in morceaux:
        d.append(f"Morceau_{m['nom']}:    ; {m['duree']} pas" + ("" if m["boucle"] else ", sans boucle"))
        for v in (1, 2, 3, 4):
            r1, r2 = m["voies"].get(v, (0, 0))
            adresse = f"Flux_{m['nom']}_{v}" if v in m["flux"] else "0"
            d.append(f"    db ${r1:02X}, ${r2:02X}")
            d.append(f"    dw {adresse}")
        d.append("    db " + ", ".join(f"${b:02X}" for b in m["onde"]))
        for v in sorted(m["flux"]):
            d.append(f"Flux_{m['nom']}_{v}:")
            for i in range(0, len(m["flux"][v]), 8):
                d.append("    db " + ", ".join(f"{n}, {l}" for n, l in m["flux"][v][i:i + 8]))
            d.append(f"    db ${FIN_BOUCLE if m['boucle'] else FIN_SANS_BOUCLE:02X}")
        d.append("")
    with open(os.path.join(sortie, "musique_donnees.inc"), "w", encoding="utf-8") as f:
        f.write("\n".join(d) + "\n")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    try:
        fabriquer(sys.argv[1], sys.argv[2])
    except Erreur as e:
        print(f"musiques.py : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
