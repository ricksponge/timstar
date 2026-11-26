"""TEXTES-J (26 novembre 2026) : les textes du college et de la visite parlent avec les TROIS VOIX et sans vocabulaire de reussite.

Decision de l'auteur (un jeu pour un enfant de 10 ans qui entre en 6e) : plus de « missions reussies ou ratees » ; on se promene, on parle, on decouvre.
  (a) la narration (boite sans nom : « @ » seul, ou texte sans locuteur) ne dit jamais « tu » ni « ton / ta / tes / toi » ;
  (b) aucun mot interdit (mission, bravo, reussi, prouve, infirmerie, « est reel ») dans les textes de donnees/textes/college.txt, visite.txt,
      propositions.txt ;
  (c) chaque texte garde son etiquette (les scripts les lisent) ; Timothee, quand il parle, dit « je » et jamais « tu ».
Sans emulateur : les fichiers sont lus directement.
"""
import os
import re
import unicodedata

from outils import RACINE

TEXTES = os.path.join(RACINE, "donnees", "textes")
FICHIERS = ("college.txt", "visite.txt", "propositions.txt")
LIGNES_REPONSE = ("{choix}",)

# Etiquettes d'avant TEXTES-J : on en ajoute au besoin, on n'en retire aucune (les scripts les citent).
ETIQUETTES = {
    "college.txt": """college_panneau college_ryan_parvis college_louane_parvis college_louane_moi_aussi college_louane_un_peu
        college_louane_ca_va college_samia_grille college_samia_grille_bis college_malo_cour college_malo_cour_bis college_agathe_cour
        college_porte_self college_karim_hall college_karim_numeros college_plan college_hugo_couloir college_lise_couloir
        college_lise_couloir_oui college_lise_couloir_regarde college_lise_couloir_plus_tard college_chartier_classe college_octave_place
        college_octave_oui college_octave_devant college_octave_sais_pas college_lila_self college_lise_visite college_lise_bureau
        college_lise_perdu college_lise_bruit college_lise_bonjour college_lise_bis""".split(),
    "visite.txt": """visite_louane_debut visite_louane_grille visite_louane_malo visite_indice_samia visite_louane_apres visite_ryan
        visite_panneau visite_samia visite_samia_malo visite_indice_malo visite_samia_apres visite_malo_manque_samia
        visite_indice_samia_malo visite_malo_cour visite_cour_monde visite_cour_portes visite_cour_grand visite_cour_fin
        visite_malo_lieux visite_malo_rappel visite_malo_fin visite_fin_bus visite_karim visite_karim_deja visite_plan
        visite_tout_trouve visite_lila visite_lila_deja""".split(),
    "propositions.txt": """offre_karim offre_karim_non offre_samia offre_samia_non offre_louane offre_louane_non changer_mission
        offre_malo offre_malo_non""".split(),
}
INTERDITS = ("mission", "bravo", "reussi", "prouve", "infirmerie", "est reel")
TU = re.compile(r"\b(tu|toi|ton|ta|tes)\b|\bt'", re.I)
TU_STRICT = re.compile(r"\btu\b|\bt'", re.I)


def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def lire(fichier):
    """[(nom, [(locuteur ou None, texte de la boite)])] : le locuteur d'une boite est celui de l'en-tete, sauf « @ » (personne) ou « @ Nom »."""
    textes, courant = [], None
    with open(os.path.join(TEXTES, fichier), encoding="utf-8") as f:
        lignes = f.read().split("\n")
    boite = None
    for ligne in lignes:
        if ligne.startswith(";") or ligne.strip() == "":
            continue
        m = re.match(r"^\[([a-z0-9_]+)\]\s*(.*)$", ligne)
        if m:
            courant = (m.group(1), m.group(2).strip() or None, [])
            textes.append(courant)
            boite = [courant[1], []]
            courant[2].append(boite)
            continue
        if ligne.strip() == "---":
            boite = [courant[1], []]
            courant[2].append(boite)
            continue
        if ligne.startswith("{") or ligne.startswith(">"):
            continue
        if ligne.startswith("@") and not boite[1]:
            boite[0] = ligne[1:].strip() or None
            continue
        boite[1].append(ligne.strip())
    return [(n, [(loc, " ".join(b)) for loc, b in boites]) for n, _, boites in textes]


def test_chaque_texte_garde_son_etiquette(v):
    for fichier in FICHIERS:
        noms = [n for n, _ in lire(fichier)]
        manque = [e for e in ETIQUETTES[fichier] if e not in noms]
        v.verifier(f"{fichier} : aucune etiquette retiree", manque, [])
        v.verifier(f"{fichier} : aucune etiquette en double", len(noms), len(set(noms)))


def test_la_narration_ne_dit_jamais_tu(v):
    for fichier in FICHIERS:
        fautes = [(n, t) for n, boites in lire(fichier) for loc, t in boites if loc is None and TU.search(t)]
        v.verifier(f"{fichier} : aucune boite de narration avec « tu »", fautes, [])


def test_timothee_dit_je_et_jamais_tu(v):
    for fichier in FICHIERS:
        fautes = [(n, t) for n, boites in lire(fichier) for loc, t in boites if loc == "Timothée" and TU_STRICT.search(t)]
        v.verifier(f"{fichier} : Timothee ne dit pas « tu »", fautes, [])
    nb = sum(1 for f in FICHIERS for _, boites in lire(f) for loc, _ in boites if loc == "Timothée")
    v.verifier("Timothee parle dans les textes (au moins 40 boites)", nb >= 40, True)


def test_aucun_mot_de_reussite_ni_mot_interdit(v):
    for fichier in FICHIERS:
        fautes = [(n, m) for n, boites in lire(fichier) for _, t in boites for m in INTERDITS if m in sans_accent(t)]
        v.verifier(f"{fichier} : aucun mot interdit", fautes, [])


def test_apres_un_choix_timothee_redit_sa_reponse(v):
    """Dans college.txt et visite.txt, un texte de reponse a un {choix} (les suites des textes a choix) commence par une boite de Timothee."""
    suites = {
        "college.txt": "college_louane_moi_aussi college_louane_un_peu college_louane_ca_va college_lise_couloir_oui "
                       "college_lise_couloir_regarde college_lise_couloir_plus_tard college_octave_oui college_octave_devant "
                       "college_octave_sais_pas college_lise_perdu college_lise_bruit college_lise_bonjour".split(),
        "visite.txt": "visite_cour_monde visite_cour_portes visite_cour_grand".split(),
        "propositions.txt": "offre_karim_non offre_samia_non offre_louane_non offre_malo_non".split(),
    }
    for fichier, noms in suites.items():
        par_nom = dict(lire(fichier))
        pas_timothee = [n for n in noms if par_nom[n][0][0] != "Timothée"]
        v.verifier(f"{fichier} : les suites des choix commencent par Timothee", pas_timothee, [])
