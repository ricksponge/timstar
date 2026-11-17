#!/usr/bin/env python3
"""Controle des numeros partages entre le jeu et les tests (skill chantier-parallele).

A lancer depuis la racine du depot, avant de rendre un ticket et avant chaque fusion :

    python3 -I .claude/skills/chantier-parallele/verifier.py

Il ne modifie rien. Il lit src/ et tools/tests/ et signale :
  ERREUR  un test contient un numero ecrit en dur qui n'est PAS celui du jeu (le test parle d'autre chose
          que ce qu'il croit : c'est la panne du 17 novembre 2026) ;
  ERREUR  deux constantes d'une meme famille numerotee (ETAT_, SC_) ont le meme numero ;
  ERREUR  le compteur d'une famille (ETAT_NB, SC_NB) ne vaut pas le plus grand numero + 1 ;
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


def constantes_du_jeu():
    """{nom: [(valeur, fichier, ligne)]} pour les « DEF NOM EQU nombre » de src/ (nombres simples seulement)."""
    out = {}
    for chemin in sorted(glob.glob(os.path.join(RACINE, "src", "*.inc")) + glob.glob(os.path.join(RACINE, "src", "*.asm"))):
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


def main():
    jeu = constantes_du_jeu()
    erreurs, a_faire, infos = [], [], []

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

    for chemin in sorted(glob.glob(os.path.join(RACINE, "src", "*"))):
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
