"""TEXTES-K (26 novembre 2026) : les conversations de la maison, du village et de la mediatheque suivent les trois voix de l'auteur.

  1. Un personnage parle : son nom en etiquette, il dit « tu » a Timothee.
  2. Timothee parle : etiquette « Timothée », « je » ; il redit son choix et dit « A retenir ».
  3. Narration (boite sans nom) : jamais de « tu », de « ton », de « ta », de « tes », de « toi ».

Pour chaque fichier de textes de ce chantier : (a) aucune boite de narration ne contient « tu » ; (b) il existe une boite dite par Timothee ;
(c) aucun mot de reussite (mission, bravo, reussi, prouve) dans une boite ; (d) les conversations qui apprennent quelque chose ont une boite « A retenir »
dite par Timothee. Les textes sont lus dans donnees/textes avec l'outil lui-meme (jamais ecrits ici en dur).
"""
import os
import re
import sys

from outils import RACINE

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police as police_mod  # noqa: E402
import textes  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
POLICE = police_mod.charger_police(DONNEES)

FICHIERS = ("mon_sac", "sac_de_sport", "carnet_de_liaison", "bon_chemin", "deux_maisons", "rencontres", "a_l_etang", "aux_jardins",
            "avec_rouxy", "lea_doudou", "un_pain_merci", "un_livre_court", "bourg")
# les conversations qui se terminent par un conseil a retenir (les autres : des rencontres, des plaques, des objets)
AVEC_A_RETENIR = ("mon_sac", "sac_de_sport", "carnet_de_liaison", "bon_chemin", "a_l_etang", "aux_jardins", "avec_rouxy", "lea_doudou",
                  "un_pain_merci", "un_livre_court")
SECOND_PERSONNE = re.compile(r"\b(tu|ton|ta|tes|toi)\b|\bt'", re.I)
INTERDITS = re.compile(r"\b(mission|bravo|r[ée]ussi\w*|prouv\w*)", re.I)
TIMOTHEE = "Timothée"


def lire(fichier):
    chemin = os.path.join(DONNEES, "textes", fichier + ".txt")
    return textes.lire_fichier(chemin, POLICE, RACINE)


def nom(b):
    """Le nom de celui qui parle dans une boite (None : narration). L'outil range (texte, octets)."""
    return None if b.locuteur is None else b.locuteur[0]


def boites(fichier):
    """(texte, boite, 'ligne1 ligne2 ligne3') pour chaque boite du fichier."""
    for t in lire(fichier):
        for b in t.boites:
            yield t, b, " ".join(b.lignes)


def test_aucune_narration_ne_dit_tu(v):
    for f in FICHIERS:
        fautes = [f"{t.nom} : {phrase}" for t, b, phrase in boites(f) if nom(b) is None and SECOND_PERSONNE.search(phrase)]
        v.verifier(f"{f} : aucune boite de narration ne dit tu / ton / ta / tes / toi", fautes, [])


def test_chaque_fichier_a_une_boite_de_timothee(v):
    for f in FICHIERS:
        nb = sum(1 for _, b, _ in boites(f) if nom(b) == TIMOTHEE)
        v.verifier(f"{f} : au moins une boite dite par {TIMOTHEE} (trouvees : {nb})", nb >= 1, True)


def test_aucun_mot_de_reussite(v):
    for f in FICHIERS:
        fautes = [f"{t.nom} : {phrase}" for t, b, phrase in boites(f) if INTERDITS.search(phrase)]
        v.verifier(f"{f} : aucun mot de reussite (mission, bravo, reussi, prouve)", fautes, [])


def test_une_boite_a_retenir_par_conversation(v):
    for f in AVEC_A_RETENIR:
        retenir = [t.nom for t, b, phrase in boites(f) if nom(b) == TIMOTHEE and phrase.lower().startswith("à retenir")]
        v.verifier(f"{f} : une boite « À retenir » dite par {TIMOTHEE} (trouvees : {len(retenir)})", len(retenir) >= 1, True)


def test_les_choix_sont_redits_par_timothee(v):
    """Apres un {choix} de ces fichiers, chaque texte de reponse (meme prefixe que la question) commence par une boite de Timothee."""
    manque = []
    for f in FICHIERS:
        liste = lire(f)
        for t in liste:
            if not t.boites or not t.boites[-1].choix:
                continue
            # les reponses sont dans les textes qui portent le meme prefixe que la question (« _simple » : l'objet vu avant la mission, pas une reponse)
            suites = [u for u in liste if u.nom != t.nom and u.nom.startswith(t.nom + "_") and u.boites and not u.nom.endswith("_simple")]
            for u in suites:
                if nom(u.boites[0]) != TIMOTHEE:
                    manque.append(f"{f} : {u.nom}")
    v.verifier("chaque reponse a un choix commence par une boite de Timothee", manque, [])
