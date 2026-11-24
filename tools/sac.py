#!/usr/bin/env python3
"""Module « sac » (C1, mini-jeu « Mon sac ») : l'emploi du temps (donnees/emploi-du-temps.txt) devient la liste des affaires de chaque jour.

    python3 tools/sac.py <dossier donnees> <dossier de sortie>

Format du fichier : voir son en-tete. Ce que l'outil ECRIT (build/donnees/sac.inc, jamais suivi par git), inclus par src/mon_sac.asm :
  SAC_NB, SAC_JOURS, SAC_JOUR_TAILLE   le nombre d'affaires, de jours (5), et la taille d'un enregistrement de jour (56 octets)
  SacNoms                              SAC_NB noms de 8 signes (completes par des espaces) : les affaires, dans l'ordre de la planche
  SacJours                             un enregistrement par jour (lundi a vendredi) :
                                         dw  les affaires qu'il faut ce jour-la (un bit par affaire, le bit 0 est la premiere)
                                         db  3 lignes de 18 signes : « Pour : Lundi », puis les matieres du jour, sur deux lignes au plus
Les textes sont ecrits entre guillemets : c'est l'assembleur qui les traduit avec la table de caracteres de la police.

Il REFUSE (message en francais : fichier, ligne) : une ligne incomprise, un nom de plus de 8 signes, plus de 16 affaires, une matiere
declaree deux fois, un jour inconnu, absent ou ecrit deux fois, une matiere inconnue dans un jour, un jour sans matiere ou avec plus de
6 matieres, des matieres qui ne tiennent pas sur deux lignes de 18 signes.
"""
import os
import re
import sys

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi"]
NOM_MAX = 8
AFFAIRES_MAX = 16
LIGNE = 18
MATIERES_PAR_JOUR_MAX = 6
RE_ID = re.compile(r"^[a-z][a-z0-9_]*$")


class Erreur(Exception):
    pass


def erreur(fichier, n, texte):
    return Erreur(f"{fichier} ligne {n} : {texte}")


def lire(chemin):
    nom = os.path.basename(chemin)
    toujours, matieres, jours = [], {}, {}
    with open(chemin, encoding="utf-8") as f:
        for n, brut in enumerate(f, 1):
            ligne = brut.split(";")[0].strip()
            if not ligne:
                continue
            mots = ligne.split()
            if mots[0] == "affaire":
                if len(mots) != 2:
                    raise erreur(nom, n, "« affaire <Nom> » : un seul mot (8 signes au plus)")
                if len(mots[1]) > NOM_MAX:
                    raise erreur(nom, n, f"le nom « {mots[1]} » a plus de {NOM_MAX} signes")
                toujours.append(mots[1])
            elif mots[0] == "matiere":
                if len(mots) != 3 or not RE_ID.match(mots[1]):
                    raise erreur(nom, n, "« matiere <id> <Nom> » : un id en minuscules sans accent, puis un nom d'un mot")
                if mots[1] in matieres:
                    raise erreur(nom, n, f"la matiere « {mots[1]} » est deja declaree")
                if len(mots[2]) > NOM_MAX:
                    raise erreur(nom, n, f"le nom « {mots[2]} » a plus de {NOM_MAX} signes")
                matieres[mots[1]] = mots[2]
            elif mots[0] in JOURS:
                if mots[0] in jours:
                    raise erreur(nom, n, f"« {mots[0]} » est ecrit deux fois")
                if not 2 <= len(mots) <= 1 + MATIERES_PAR_JOUR_MAX:
                    raise erreur(nom, n, f"{mots[0]} : de 1 a {MATIERES_PAR_JOUR_MAX} matieres")
                jours[mots[0]] = (n, mots[1:])
            else:
                raise erreur(nom, n, f"ligne incomprise : « {ligne} » (affaire, matiere, ou un jour de lundi a vendredi)")
    if len(toujours) + len(matieres) > AFFAIRES_MAX:
        raise Erreur(f"{nom} : {len(toujours) + len(matieres)} affaires, {AFFAIRES_MAX} au plus (un bit chacune)")
    if not matieres:
        raise Erreur(f"{nom} : aucune matiere")
    for j in JOURS:
        if j not in jours:
            raise Erreur(f"{nom} : il manque le jour « {j} » (les cinq jours de lundi a vendredi sont obligatoires)")
        n, liste = jours[j]
        for m in liste:
            if m not in matieres:
                raise erreur(nom, n, f"{j} : la matiere « {m} » n'est pas declaree (lignes « matiere »)")
    return toujours, matieres, jours


def deux_lignes(noms, jour, nom):
    """Les noms des matieres sur deux lignes de 18 signes au plus (coupees entre deux noms)."""
    lignes, cour = [], ""
    for m in noms:
        essai = (cour + " " + m) if cour else m
        if len(essai) <= LIGNE:
            cour = essai
        else:
            lignes.append(cour)
            cour = m
    lignes.append(cour)
    if len(lignes) > 2:
        raise Erreur(f"{nom} : les matieres de {jour} ne tiennent pas sur deux lignes de {LIGNE} signes ({' '.join(noms)})")
    while len(lignes) < 2:
        lignes.append("")
    return lignes


def fabriquer(dossier_donnees, sortie):
    chemin = os.path.join(dossier_donnees, "emploi-du-temps.txt")
    toujours, matieres, jours = lire(chemin)
    ordre = list(matieres)                                  # l'ordre de declaration
    affaires = toujours + [matieres[m] for m in ordre]      # l'ordre de la planche
    numero = {m: len(toujours) + k for k, m in enumerate(ordre)}
    nom = os.path.basename(chemin)
    o = ["; Fabrique par tools/sac.py (C1) a partir de donnees/emploi-du-temps.txt - NE PAS MODIFIER.",
         f"DEF SAC_NB EQU {len(affaires)}",
         f"DEF SAC_JOURS EQU {len(JOURS)}",
         f"DEF SAC_JOUR_TAILLE EQU {2 + 3 * LIGNE}",
         "SacNoms:"]
    for k, a in enumerate(affaires):
        o.append(f'    db "{a.ljust(NOM_MAX)}"        ; {k}')
    o.append("SacJours:")
    for j in JOURS:
        _, liste = jours[j]
        masque = (1 << len(toujours)) - 1
        for m in liste:
            masque |= 1 << numero[m]
        lignes = deux_lignes([matieres[m] for m in liste], j, nom)
        titre = "Pour : " + j.capitalize()
        o.append(f"    dw ${masque:04X}        ; {j}")
        for t in (titre, *lignes):
            o.append(f'    db "{t.ljust(LIGNE)}"')
    o.append('ASSERT @ - SacJours == SAC_JOURS * SAC_JOUR_TAILLE, "SacJours : un enregistrement par jour"')
    os.makedirs(sortie, exist_ok=True)
    texte = "\n".join(o) + "\n"
    out = os.path.join(sortie, "sac.inc")
    if not os.path.exists(out) or open(out, encoding="utf-8").read() != texte:
        with open(out, "w", encoding="utf-8") as f:
            f.write(texte)
    print(f"sac : {len(affaires)} affaires ({len(toujours)} tous les jours), {len(JOURS)} jours")


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    try:
        fabriquer(argv[1], argv[2])
    except Erreur as e:
        print(f"ERREUR (sac) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
