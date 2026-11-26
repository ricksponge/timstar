"""TEXTES-H : les trois voix dans les douze conversations de l'ecole (oser demander, a qui parler, le plan du hall, karate,
ma permanence, la recreation, quatre adultes, le mot de retard, les trois portes, cahier oublie, lire le panneau, premier plateau).

Les textes sont LUS dans donnees/textes/*.txt (aucune phrase ecrite en dur ici) :
  (a) aucune boite de NARRATION (sans nom : « @ » seul, ou texte sans locuteur) ne contient « tu » (ni t', toi, ton, ta, tes) ;
  (b) chaque conversation a au moins une boite dite par Timothée, et un texte « retenir » ou une phrase finale dite par lui ;
  (c) aucun mot de reussite (mission, bravo, reussi, prouve, « le college est reel ») dans ce qui s'affiche.
Pas d'emulateur : on lit seulement les fichiers."""
import os
import re
import unicodedata

from outils import RACINE

CONVERSATIONS = ("oser_demander", "a_qui_parler", "le_plan_du_hall", "karate", "ma_permanence", "recreation",
                 "quatre_adultes", "mot_de_retard", "trois_portes", "cahier_oublie", "lire_le_panneau", "premier_plateau")
RE_SECONDE_PERSONNE = re.compile(r"\b(tu|t'|toi|ton|ta|tes)\b|\bt'", re.I)
RE_REUSSITE = re.compile(r"mission|bravo|r[ée]ussi|prouv[ée]|coll[èe]ge est r[ée]el|vrai coll[èe]ge", re.I)


def sans_accent(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()


def boites(fichier):
    """Rend la liste des (nom du texte, locuteur, texte de la boite) d'un fichier de donnees/textes."""
    chemin = os.path.join(RACINE, "donnees", "textes", fichier + ".txt")
    rendu, nom, defaut, courante, spec = [], None, None, [], None

    def fermer():
        if nom is not None and courante:
            rendu.append((nom, defaut if spec is None else spec[0], " ".join(courante)))

    for ligne in open(chemin, encoding="utf-8"):
        ligne = ligne.rstrip("\n")
        if ligne.startswith(";") or not ligne.strip():
            continue
        m = re.match(r"\[(\w+)\]\s*(.*)$", ligne)
        if m:
            fermer()
            nom, defaut, courante, spec = m.group(1), (m.group(2).strip() or None), [], None
            continue
        if ligne.strip() == "---":
            fermer()
            courante, spec = [], None
            continue
        if ligne.startswith("@") and not courante and spec is None:
            spec = ((ligne[1:].strip() or None),)
            continue
        if ligne.startswith(("{", ">")):
            continue
        courante.append(ligne.strip())
    fermer()
    return rendu


def test_textes_h_la_narration_ne_dit_pas_tu(v):
    for f in CONVERSATIONS:
        fautes = [(n, t) for n, loc, t in boites(f) if loc is None and RE_SECONDE_PERSONNE.search(t)]
        v.verifier(f"{f} : aucune boite de narration ne dit « tu »", fautes, [])


def test_textes_h_timothee_parle_dans_chaque_conversation(v):
    for f in CONVERSATIONS:
        timo = [n for n, loc, t in boites(f) if loc and sans_accent(loc) == "Timothee"]
        v.verifier(f"{f} : il existe une boite dite par Timothée", len(timo) > 0, True)
        retenir = [n for n in timo if "retenir" in n or n in ("parler_fin", "recre_fin", "quatre_fin")]
        v.verifier(f"{f} : un « A retenir » dit par Timothée", len(retenir) > 0, True)


def test_textes_h_timothee_ne_dit_pas_tu(v):
    for f in CONVERSATIONS:
        fautes = [(n, t) for n, loc, t in boites(f) if loc and sans_accent(loc) == "Timothee" and re.search(r"\btu\b", t, re.I)]
        v.verifier(f"{f} : Timothée dit « je », jamais « tu »", fautes, [])


def test_textes_h_aucun_mot_de_reussite(v):
    for f in CONVERSATIONS:
        fautes = [(n, t) for n, loc, t in boites(f) if RE_REUSSITE.search(sans_accent(t))]
        v.verifier(f"{f} : aucun mot de reussite", fautes, [])
