"""TEXTES-I : les trois voix dans huit conversations calmes (respire, le CDI, un coin calme, le vestiaire, le foot,
le jeu de roles, aider Louane, a son rythme). Aucun emulateur : on lit donnees/textes/ avec l'outil des textes.

(a) une boite de narration (sans nom) ne dit jamais « tu » (ni te, toi, ton, ta, tes, t') ;
(b) chaque conversation a au moins une boite dite par Timothee, et une boite « A RETENIR » dite par lui ;
(c) aucun mot de reussite (mission, bravo, reussi, prouve) dans les boites.
"""
import os
import re
import sys

from outils import RACINE

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police as police_mod  # noqa: E402
import textes  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
FICHIERS = ["respire", "le_cdi", "un_coin_calme", "le_vestiaire", "foot", "le_jeu_de_roles", "aider_louane", "a_son_rythme"]
RE_TU = re.compile(r"\b(tu|te|toi|ton|ta|tes)\b|\bt'", re.IGNORECASE)
RE_INTERDIT = re.compile(r"mission|bravo|r[ée]ussi|prouv", re.IGNORECASE)
TIMOTHEE = "Timothée"


def _lire(nom):
    police = police_mod.charger_police(DONNEES)
    return textes.lire_fichier(os.path.join(DONNEES, "textes", nom + ".txt"), police, RACINE)


def _boites(nom):
    """(nom du texte, locuteur de la boite, texte de la boite) pour chaque boite du fichier."""
    sortie = []
    for t in _lire(nom):
        for b in t.boites:
            sortie.append((t.nom, b.locuteur[0] if b.locuteur else None, " ".join(b.lignes)))
    return sortie


def test_narration_sans_tu(v):
    for nom in FICHIERS:
        fautes = [(n, txt) for n, loc, txt in _boites(nom) if not loc and RE_TU.search(txt)]
        v.verifier(f"{nom} : aucune boite de narration ne dit « tu » (fautes : {fautes})", fautes, [])


def test_une_boite_de_timothee_et_a_retenir(v):
    for nom in FICHIERS:
        boites = _boites(nom)
        de_tim = [txt for _, loc, txt in boites if loc == TIMOTHEE]
        v.verifier(f"{nom} : au moins une boite dite par Timothee", len(de_tim) >= 1, True)
        v.verifier(f"{nom} : une boite « A RETENIR » dite par Timothee", any(t.startswith("À RETENIR") for t in de_tim), True)


def test_aucun_mot_de_reussite(v):
    for nom in FICHIERS:
        fautes = [(n, txt) for n, loc, txt in _boites(nom) if RE_INTERDIT.search(txt)]
        v.verifier(f"{nom} : aucun mot de reussite (fautes : {fautes})", fautes, [])
