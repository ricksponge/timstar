"""Finitions (26 novembre 2026) : ce qu'un joueur rencontrait et qui ne repondait rien.

  - trois portes du bourg dont l'interieur n'est pas dessine (boulangerie BOURG-02, mairie BOURG-04, ecole BOURG-06) : A devant la porte dit pourquoi on n'entre pas ;
  - trois habitants qui ne disaient rien (Virginie BOURG-09, Myriam BOURG-10, Jean-Claude BOURG-12) : une phrase chacun ;
  - le panneau du hall (MOU-08, mission « Lire le panneau ») : le mur sous l'enseigne VIE SCOLAIRE, lisible de partout sous l'enseigne, avec le mot « panneau ».
On joue aux vraies touches (se tenir devant, regarder, A). Les numeros d'ecran sont lus, les textes sont ceux de donnees/textes (jamais recopies ici).
"""
import os
import sys

from outils import RACINE
import test_college as tc
import test_doudou as dd
import test_missions as tm
import test_visite as tv

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
for n in ("BOURG_02", "BOURG_04", "BOURG_06", "BOURG_09", "BOURG_10", "BOURG_12", "MOU_08"):
    tc.E[n] = tm.numero_ecran(n)

ECRANS = cartes.charger_ecrans(DONNEES)[0]
LES_PORTES = (("BOURG-02", "PorteBoulangerie", "porte_boulangerie"), ("BOURG-04", "PorteMairie", "porte_mairie"), ("BOURG-06", "PorteEcole", "porte_ecole"))
LES_HABITANTS = (("BOURG-09", "virginie", "BourgVirginie", "bourg09_virginie"), ("BOURG-10", "myriam", "BourgMyriam", "bourg10_myriam"),
                 ("BOURG-12", "jeanclaude", "BourgJeanclaude", "bourg12_jeanclaude"))


def pas_de_depart(jeu, ident):
    """Pose le heros sur la case libre la plus proche du centre de l'ecran `ident` (par la vraie transition d'une porte)."""
    k = ident.replace("-", "_")
    tc.aller_dans(jeu, k, 10, 10)
    coll = dd.collision(jeu)
    libres = [(abs(c - 10) + abs(l - 9), c, l) for c in range(1, 19) for l in range(1, 16) if dd.libre(coll, *tc.pos(c, l))]
    _, c, l = min(libres)
    tc.aller_dans(jeu, k, c, l)


def test_les_donnees_chaque_porte_et_chaque_habitant_a_son_script(v):
    for ident, script, texte in LES_PORTES:
        z = [d for d in ECRANS[ident].declencheurs if d["script"] == script]
        porte = [p for p in ECRANS[ident].portes]
        v.verifier(f"{ident} : un declencheur A {script}", [d["mode"] for d in z], ["a"])
        v.verifier(f"{ident} : il couvre les deux cases de la porte", [(d["col"], d["ligne"], d["larg"], d["haut"]) for d in z],
                   [(min(p["col"] for p in porte), porte[0]["ligne"], 2, 1)])
        v.verifier(f"{texte} : 3 lignes de 18 caracteres au plus", max(len(l) for b in tc.attendues(texte) for l in b) <= 18, True)
    for ident, nom, script, texte in LES_HABITANTS:
        v.verifier(f"{nom} ({ident}) : il a un script", [p["script"] for p in ECRANS[ident].persos if p["nom"] == nom], [script])


def test_a_devant_une_porte_fermee_dit_pourquoi(v):
    for ident, script, texte in LES_PORTES:
        jeu = tv.eleve_chez_maman()
        pas_de_depart(jeu, ident)
        z = [d for d in ECRANS[ident].declencheurs if d["script"] == script][0]
        tc.lu_a_la_zone(v, f"{ident} : la porte", jeu, tc.pos(z["col"], z["ligne"] + 1), dd.HAUT, texte)


def test_les_trois_habitants_repondent(v):
    for ident, nom, script, texte in LES_HABITANTS:
        jeu = tv.eleve_chez_maman()
        pas_de_depart(jeu, ident)
        p = [p for p in ECRANS[ident].persos if p["nom"] == nom][0]
        tc.dit(v, f"{nom}", jeu, p["col"], p["ligne"], texte)


def test_le_panneau_du_hall_se_lit_de_tout_l_ecran_sous_l_enseigne(v):
    z = [d for d in ECRANS["MOU-08"].declencheurs if d["script"] == "AfficheMur"][0]
    v.verifier("la zone couvre l'enseigne VIE SCOLAIRE (colonnes 2 a 13)", (z["col"], z["col"] + z["larg"] - 1), (2, 13))
    v.verifier("le texte dit « panneau », pas « affiche »", ("PANNEAU" in tc.attendues("affiche_mur")[0][0], "AFFICHE" in tc.attendues("affiche_mur")[0][0]), (True, False))
    for col in (3, 8, 12):
        jeu = tv.eleve_chez_maman()
        tc.aller_dans(jeu, "MOU_08", 10, 12)
        tc.lu_a_la_zone(v, f"le panneau, colonne {col}", jeu, tc.pos(col, 4), dd.HAUT, "affiche_mur")
