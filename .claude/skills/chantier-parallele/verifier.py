#!/usr/bin/env python3
"""Controle des numeros partages entre le jeu et les tests (skill chantier-parallele).

A lancer depuis la racine du depot, avant de rendre un ticket et avant chaque fusion :

    python3 -I .claude/skills/chantier-parallele/verifier.py

Il ne modifie rien. Il lit src/ et tools/tests/ et signale :
  ERREUR  un test contient un numero ecrit en dur qui n'est PAS celui du jeu (le test parle d'autre chose
          que ce qu'il croit : c'est la panne du 17 novembre 2026) ;
  ERREUR  deux constantes d'une meme famille numerotee (ETAT_, SC_) ont le meme numero ;
  ERREUR  le compteur d'une famille (ETAT_NB, SC_NB) ne vaut pas le plus grand numero + 1 ;
  ERREUR  (T25) deux chantiers ont la meme banque de ROM (BANQUE_... de src/, ou les plages des outils
          dessins.py, cartes.py, textes.py, ou un BANK[n] ecrit en dur dans src/) ;
  ERREUR  (T25) les plages de drapeaux (PLAGE_..._DEBUT / _NB de src/materiel.inc) se chevauchent, laissent un
          trou, ou ne couvrent pas exactement les deux moities de 256 ;
  A FAIRE un test recopie en dur un numero du jeu (juste aujourd'hui, faux au prochain decalage) ;
  INFO    les lignes marquees provisoires dans src/.
Code de sortie : 1 s'il y a au moins une ERREUR, 0 sinon.
"""
import ast
import glob
import os
import re
import sys

RACINE = os.getcwd()
# Les familles numerotees : (prefixe, compteur). Ajouter une ligne quand une nouvelle table de sauts apparait.
FAMILLES = [("ETAT_", "ETAT_NB"), ("SC_", "SC_NB")]
PROVISOIRE = re.compile(r"PROVISOIRE|A REMPLACER|\bESSAI\b")
DEF = re.compile(r"^\s*DEF\s+([A-Za-z_][A-Za-z0-9_]*)\s+EQU\s+(\$[0-9A-Fa-f]+|%[01]+|\d+)\s*(?:;.*)?$")


def valeur(texte):
    if texte.startswith("$"):
        return int(texte[1:], 16)
    if texte.startswith("%"):
        return int(texte[1:], 2)
    return int(texte)


def fichiers_src(*motifs):
    """Les fichiers de src/ et de ses sous-dossiers (src/carnet/...) qui finissent par l'un des suffixes.
    T84 : aussi les scripts de mission, donnees/scripts/*.asm (assembleur, comme ceux de src/)."""
    out = []
    for dossier in ("src", os.path.join("donnees", "scripts")):
        for racine, _, noms in os.walk(os.path.join(RACINE, dossier)):
            out += [os.path.join(racine, n) for n in noms if n.endswith(motifs)]
    return sorted(out)


def constantes_du_jeu():
    """{nom: [(valeur, fichier, ligne)]} pour les « DEF NOM EQU nombre » de src/ (nombres simples seulement)."""
    out = {}
    for chemin in fichiers_src(".inc", ".asm"):
        with open(chemin, encoding="utf-8") as f:
            for n, ligne in enumerate(f, 1):
                m = DEF.match(ligne)
                if m:
                    out.setdefault(m.group(1), []).append((valeur(m.group(2)), os.path.relpath(chemin, RACINE), n))
    return out


def nombres_en_dur(chemin):
    """Rend [(nom, valeur, ligne)] pour les « NOM = 3 » et « A, B = 1, 2 » d'un fichier de test."""
    with open(chemin, encoding="utf-8") as f:
        arbre = ast.parse(f.read(), chemin)
    trouves = []
    for noeud in ast.walk(arbre):
        if not isinstance(noeud, ast.Assign) or len(noeud.targets) != 1:
            continue
        cible, val = noeud.targets[0], noeud.value
        if isinstance(cible, ast.Name):
            paires = [(cible, val)]
        elif isinstance(cible, ast.Tuple) and isinstance(val, ast.Tuple) and len(cible.elts) == len(val.elts):
            paires = list(zip(cible.elts, val.elts))
        else:
            continue
        for c, v in paires:
            if (isinstance(c, ast.Name) and c.id.isupper() and isinstance(v, ast.Constant)
                    and isinstance(v.value, int) and not isinstance(v.value, bool)):
                trouves.append((c.id, v.value, noeud.lineno))
    return trouves


def plages_des_outils():
    """{nom: (premiere, derniere)} des banques que les outils Python remplissent tout seuls (lues, pas recopiees)."""
    out = {}
    attendu = {"dessins.py": {"BANQUE_TUILES_FIXES": None, "BANQUE_ZONES_PREMIERE": "BANQUE_ZONES_DERNIERE"},
               "cartes.py": {"BANQUE_PREMIERE": "BANQUE_DERNIERE"}, "textes.py": {"BANQUE_PREMIERE": "BANQUE_DERNIERE"}}
    for fichier, noms in attendu.items():
        chemin = os.path.join(RACINE, "tools", fichier)
        if not os.path.exists(chemin):
            continue
        with open(chemin, encoding="utf-8") as f:
            arbre = ast.parse(f.read(), chemin)
        valeurs = {}
        for n in arbre.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1:
                cibles = n.targets[0].elts if isinstance(n.targets[0], ast.Tuple) else [n.targets[0]]
                vals = n.value.elts if isinstance(n.value, ast.Tuple) else [n.value]
                for c, v in zip(cibles, vals):
                    if isinstance(c, ast.Name) and isinstance(v, ast.Constant) and isinstance(v.value, int):
                        valeurs[c.id] = v.value
        for debut, fin in noms.items():
            if debut in valeurs:
                out[f"{fichier}:{debut}"] = (valeurs[debut], valeurs[fin] if fin and fin in valeurs else valeurs[debut])
    return out


def verifier_banques(jeu, erreurs):
    """T25 : une banque de ROM n'appartient qu'a un seul chantier. Les numeros des chantiers sont dans src/ (BANQUE_...)."""
    occupees = []   # (premiere, derniere, qui)
    for nom, lieux in sorted(jeu.items()):
        if nom.startswith("BANQUE_") and not nom.endswith(("_PREMIERE", "_DERNIERE")):
            occupees.append((lieux[0][0], lieux[0][0], f"{nom} ({lieux[0][1]}:{lieux[0][2]})"))
        elif nom.startswith("BANQUE_") and nom.endswith("_PREMIERE"):
            fin = jeu.get(nom[:-len("_PREMIERE")] + "_DERNIERE")
            if fin:
                occupees.append((lieux[0][0], fin[0][0], f"{nom[:-len('_PREMIERE')]} ({lieux[0][1]}:{lieux[0][2]})"))
    for nom, (a, b) in plages_des_outils().items():
        occupees.append((a, b, nom))
    for chemin in fichiers_src(".asm", ".inc"):
        with open(chemin, encoding="utf-8") as f:
            for n, ligne in enumerate(f, 1):
                code = ligne.split(";")[0]
                for m in re.finditer(r"BANK\[(\d+)\]", code):
                    occupees.append((int(m.group(1)), int(m.group(1)), f"BANK[{m.group(1)}] ecrit en dur ({os.path.relpath(chemin, RACINE)}:{n})"))
    occupees.sort()
    for i, (a, b, qui) in enumerate(occupees):
        if b >= 64:
            erreurs.append(f"banque {a}-{b} ({qui}) : au-dela de la cartouche de 1 Mo (64 banques)")
        for a2, b2, qui2 in occupees[i + 1:]:
            if a2 <= b and not (a == a2 and b == b2 and qui.split(" ")[0] == qui2.split(" ")[0]):
                # une meme banque ecrite en dur deux fois (Banque1 et FinMission : BANK[1]) est un partage voulu
                if qui.startswith("BANK[") and qui2.startswith("BANK["):
                    continue
                erreurs.append(f"banque {max(a, a2)} prise deux fois : {qui} et {qui2}")


def verifier_plages_drapeaux(jeu, erreurs):
    """T25 : les plages de drapeaux (feuilles PLAGE_x_DEBUT / PLAGE_x_NB) se suivent sans trou ni chevauchement et
    couvrent les deux moities (MOITIE_COMMUNE, MOITIE_PROPRE)."""
    feuilles = sorted((jeu[n][0][0], jeu[n[:-len("_DEBUT")] + "_NB"][0][0], n[len("PLAGE_"):-len("_DEBUT")])
                      for n in jeu if n.startswith("PLAGE_") and n.endswith("_DEBUT") and n[:-len("_DEBUT")] + "_NB" in jeu)
    if not feuilles:
        return
    suivant = 0
    for debut, nb, nom in feuilles:
        if debut != suivant:
            erreurs.append(f"plages de drapeaux : {nom} commence a {debut}, attendu {suivant} ({'chevauchement' if debut < suivant else 'trou'})")
        suivant = debut + nb
    moities = [("COMMUNE", 0, 256), ("PROPRE", 256, 256)]
    for nom, debut, nb in moities:
        d, n = jeu.get(f"MOITIE_{nom}_DEBUT"), jeu.get(f"MOITIE_{nom}_NB")
        if not d or not n or (d[0][0], n[0][0]) != (debut, nb):
            erreurs.append(f"plages de drapeaux : MOITIE_{nom} doit valoir debut {debut}, nombre {nb}")
    if suivant != 512:
        erreurs.append(f"plages de drapeaux : elles couvrent {suivant} numeros, attendu 512")
    for nom, debut, nb in moities:
        for d, n, f in feuilles:
            if debut <= d < debut + nb and d + n > debut + nb:
                erreurs.append(f"plages de drapeaux : {f} deborde de la moitie {nom.lower()}")


def main():
    jeu = constantes_du_jeu()
    erreurs, a_faire, infos = [], [], []
    verifier_banques(jeu, erreurs)
    verifier_plages_drapeaux(jeu, erreurs)

    for prefixe, compteur in FAMILLES:
        membres = {n: d[0] for n, d in jeu.items() if n.startswith(prefixe) and n != compteur}
        par_numero = {}
        for nom, (val, fichier, ligne) in membres.items():
            par_numero.setdefault(val, []).append(f"{nom} ({fichier}:{ligne})")
        for val, noms in sorted(par_numero.items()):
            if len(noms) > 1:
                erreurs.append(f"famille {prefixe} : le numero {val} est pris deux fois : " + ", ".join(sorted(noms)))
        if membres and compteur in jeu:
            attendu = max(v for v, _, _ in membres.values()) + 1
            if jeu[compteur][0][0] != attendu:
                erreurs.append(f"{compteur} vaut {jeu[compteur][0][0]}, attendu {attendu} (plus grand numero + 1)")
        elif membres:
            a_faire.append(f"famille {prefixe} : pas de compteur {compteur} dans src/")

    for chemin in sorted(glob.glob(os.path.join(RACINE, "tools", "tests", "*.py"))):
        rel = os.path.relpath(chemin, RACINE)
        for nom, val, ligne in nombres_en_dur(chemin):
            if nom not in jeu:
                continue
            valeurs = sorted({v for v, _, _ in jeu[nom]})
            source = ", ".join(f"{f}:{n}" for _, f, n in jeu[nom])
            if val not in valeurs:
                erreurs.append(f"{rel}:{ligne} : {nom} = {val} dans le test, mais {valeurs[0]} dans le jeu ({source})")
            else:
                a_faire.append(f"{rel}:{ligne} : {nom} = {val} recopie en dur (a lire dans {jeu[nom][0][1]} avec lire_constantes)")

    for chemin in fichiers_src(".asm", ".inc"):
        with open(chemin, encoding="utf-8") as f:
            nb = sum(1 for ligne in f if PROVISOIRE.search(ligne))
        if nb:
            infos.append(f"{os.path.relpath(chemin, RACINE)} : {nb} ligne(s) marquee(s) provisoire")

    for titre, lignes in (("ERREUR", erreurs), ("A FAIRE", a_faire), ("INFO", infos)):
        for ligne in lignes:
            print(f"{titre:8}{ligne}")
    print()
    print(f"{len(erreurs)} erreur(s), {len(a_faire)} point(s) a faire, {len(infos)} information(s)")
    print("NUMEROS COHERENTS" if not erreurs else "IL Y A DES NUMEROS FAUX : ne pas fusionner")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
