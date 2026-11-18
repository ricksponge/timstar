#!/usr/bin/env python3
"""T52 : les saisons et les moments. Controle donnees/saisons/*.txt et fabrique build/donnees/saisons_donnees.inc.

Usage : python3 tools/saisons.py donnees build/donnees src

Les numeros (SAISON_, MOMENT_) sont lus dans src/saisons.inc : ce sont eux qui font foi, l'ordre des sections des
fichiers de donnees doit les suivre.
Couleurs : RRGGBB, ramenees a 5 bits (valeur >> 3) comme la console, rangees en 2 octets (poids faible d'abord).
"""
import os
import re
import sys


# T53 : les noms des jours, dans l'ordre des JOUR_ de src/saisons.inc (lundi = 0). Ce sont eux que `jour` d'un episode
# (donnees/episodes/*.txt) accepte ; le test verifie l'accord avec saisons.inc.
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")


def lire_constantes(chemin, prefixe):
    out = {}
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"\s*DEF\s+(%s[A-Z_]+)\s+EQU\s+(\d+)" % prefixe, ligne)
            if m:
                out[m.group(1)] = int(m.group(2))
    return out


def rgb555(hexa):
    assert re.fullmatch(r"[0-9A-Fa-f]{6}", hexa), f"couleur illisible : {hexa!r}"
    r, v, b = (int(hexa[i:i + 2], 16) >> 3 for i in (0, 2, 4))
    return r | (v << 5) | (b << 10)


def sections(chemin):
    """[(nom, [lignes de mots])] : les commentaires (;) et les lignes vides sont ignores."""
    out = []
    with open(chemin, encoding="utf-8") as f:
        for n, ligne in enumerate(f, 1):
            ligne = ligne.split(";")[0].strip()
            if not ligne:
                continue
            if ligne.startswith("["):
                assert ligne.endswith("]"), f"{chemin}:{n} : section mal fermee"
                out.append((ligne[1:-1].strip(), []))
            else:
                assert out, f"{chemin}:{n} : une ligne avant la premiere section"
                out[-1][1].append((n, ligne.split()))
    return out


def table_facteur(f):
    """32 valeurs : la composante de 5 bits multipliee par f, arrondie au multiple de 8 (en 8 bits) vers le bas."""
    return [min(31, int(v * 8 * f) // 8) for v in range(32)]


def lire_saisons(chemin, constantes):
    sec = sections(chemin)
    noms = [n for n, _ in sec]
    attendus = [k[len("SAISON_"):].lower() for k, _ in sorted(constantes.items(), key=lambda kv: kv[1]) if k != "SAISON_NB"]
    assert noms == attendus, f"{chemin} : les sections {noms} ne suivent pas les SAISON_ de src/saisons.inc {attendus}"
    out = []
    for nom, lignes in sec:
        paires = []
        for n, mots in lignes:
            assert len(mots) == 2, f"{chemin}:{n} : « couleur_de_reference couleur_de_la_saison » attendu"
            a, b = rgb555(mots[0]), rgb555(mots[1])
            if a != b:                      # deux couleurs egales a 5 bits : rien a faire
                paires.append((a, b))
        sources = [a for a, _ in paires]
        assert len(set(sources)) == len(sources), f"saison {nom} : une couleur de reference est citee deux fois"
        assert len(paires) < 32, f"saison {nom} : trop de couleurs"
        out.append(paires)
    return out


def lire_moments(chemin, constantes):
    sec = sections(chemin)
    out = {}
    for nom, lignes in sec:
        cle = "MOMENT_" + nom.upper()
        assert cle in constantes, f"{chemin} : le moment « {nom} » n'est pas dans src/saisons.inc"
        d = {"decor": None, "persos": None, "remplace": [], "garde": []}
        for n, mots in lignes:
            if mots[0] in ("decor", "persos"):
                assert len(mots) == 4, f"{chemin}:{n} : « {mots[0]} R V B » attendu"
                f = [float(x) for x in mots[1:]]
                assert all(0 <= x <= 1.5 for x in f), f"{chemin}:{n} : facteur hors de 0 a 1,5"
                d[mots[0]] = f
            elif mots[0] == "remplace_decor":
                assert len(mots) == 3, f"{chemin}:{n} : « remplace_decor DE VERS » attendu"
                d["remplace"].append((rgb555(mots[1]), rgb555(mots[2])))
            elif mots[0] == "garde_persos":
                assert len(mots) == 2, f"{chemin}:{n} : « garde_persos COULEUR » attendu"
                d["garde"].append(rgb555(mots[1]))
            else:
                raise AssertionError(f"{chemin}:{n} : mot inconnu {mots[0]!r}")
        assert d["decor"] and d["persos"], f"{chemin} : le moment {nom} veut une ligne decor et une ligne persos"
        out[constantes[cle]] = d
    for m in (constantes["MOMENT_SOIR"], constantes["MOMENT_NUIT"]):
        assert m in out, f"{chemin} : il manque la section du moment numero {m}"
    return out


def ecrire(sortie, saisons, moments, constantes):
    L = ["; FABRIQUE par tools/saisons.py d'apres donnees/saisons/ : ne pas modifier a la main.",
         "; Une saison : db n, puis n fois (dw couleur de reference, dw couleur de la saison).",
         "TableSaisons:"]
    L += [f"    dw Saison{i}" for i in range(len(saisons))]
    for i, paires in enumerate(saisons):
        L.append(f"Saison{i}:")
        L.append(f"    db {len(paires)}")
        L += [f"    dw ${a:04X}, ${b:04X}" for a, b in paires]
    L += ["", "; Un moment (soir, nuit) : 3 tables de 32 octets (rouge, vert, bleu : composante 5 bits -> composante 5 bits),",
          "; puis db n et n fois (dw couleur, dw couleur remplacante). Decor d'abord, puis personnages.",
          "TableMoments:"]
    ordre = [constantes["MOMENT_SOIR"], constantes["MOMENT_NUIT"]]
    for m in ordre:
        L.append(f"    dw Moment{m}Decor, Moment{m}Persos")
    for m in ordre:
        d = moments[m]
        for genre, exc in (("Decor", d["remplace"]), ("Persos", [(c, c) for c in d["garde"]])):
            f = d[genre.lower()]
            L.append(f"Moment{m}{genre}:")
            for k in range(3):
                t = table_facteur(f[k])
                L.append("    db " + ", ".join(str(x) for x in t))
            L.append(f"    db {len(exc)}")
            L += [f"    dw ${a:04X}, ${b:04X}" for a, b in exc]
    with open(sortie, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def main():
    donnees, build, src = sys.argv[1:4]
    inc = os.path.join(src, "saisons.inc")
    sai = lire_constantes(inc, "SAISON_")
    mom = lire_constantes(inc, "MOMENT_")
    assert sai["SAISON_NB"] == len([k for k in sai]) - 1, "SAISON_NB ne suit pas les SAISON_"
    saisons = lire_saisons(os.path.join(donnees, "saisons", "saisons.txt"), sai)
    moments = lire_moments(os.path.join(donnees, "saisons", "moments.txt"), mom)
    os.makedirs(build, exist_ok=True)
    ecrire(os.path.join(build, "saisons_donnees.inc"), saisons, moments, mom)
    print(f"saisons : {len(saisons)} saisons, {len(moments)} moments a formule")


if __name__ == "__main__":
    main()
