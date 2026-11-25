"""Indice de la brigade (jalon 6, decision de l'auteur du 25 nov. 2026) : le joueur ne trouvait pas la brigade. Un habitant du bois (BOURG-16)
montre le chemin, et le passage de la sortie ouest (lignes 14-15) est dessine en chemin (tuile `chemin` existante, aucune tuile neuve).
Le test JOUE a pied depuis le bois : on parle a l'habitant (l'indice), on sort par le bord ouest, on suit la rue, on entre dans INT-01,
puis le voyage rapide du carnet propose la brigade. Controle « on retire le changement, le test echoue » : voir tools/orchestration/pr/INDICE.md.
"""
import os

from outils import RACINE
import test_acces_bourg as ab
import test_carnet as tcn
import test_carnet_carte as tcc
import test_college as tc
import test_parc as tp
import test_visite as tv
import test_voyage as tvo

GAUCHE, HAUT = ab.GAUCHE, ab.HAUT
HABITANT = (12, 12)         # coin haut gauche, lu dans donnees/ecrans/bourg-16.txt


def grille_bourg16():
    with open(os.path.join(RACINE, "donnees", "ecrans", "bourg-16.txt"), encoding="utf-8") as f:
        l = f.read().split("\n")
    i = l.index("grille")
    return l[i + 1:i + 19]


def test_le_passage_ouest_est_dessine_en_chemin(v):
    g = grille_bourg16()
    v.verifier("lignes 14 et 15 : du bord ouest a l'allee, que des cases de chemin", [g[r][:11] for r in (14, 15)], [":" * 11] * 2)
    v.verifier("l'allee (colonnes 9 et 10) rejoint le passage par la ligne 13", g[13][9:11], "::")


def test_l_habitant_du_bois_montre_la_route_puis_on_arrive_a_la_brigade_a_pied(v):
    jeu = tp.depart("BOURG_16", 9, 12)
    avant = jeu.lire("wMissionEnCours")
    j = tv.parler_a(jeu, HABITANT, photos={"boite": 1, "nom_boite": "indice-brigade-boite"})
    v.verifier("l'habitant dit l'indice en 3 boites, rien d'autre", tv.commence_par(j, "indice_brigade"), [])
    v.verifier("l'indice ne change aucun drapeau ni point de mission",
               (tp.pa.flags(jeu, tp.FLAGS_JARDINS), jeu.lire("wMissionEnCours")), ((False,) * 4, avant))
    vus = ab.suivre(jeu, [(GAUCHE, "BOURG_02"), (GAUCHE, "BOURG_01")])
    v.verifier("a pied : bord ouest du bois, la rue, la brigade", vus, ["BOURG_02", "BOURG_01"])
    v.verifier("on entre dans INT-01", ab.entrer_dans_la_brigade_et_en_sortir(jeu), tc.E["INT_01"])
    suivre = ab.suivre(jeu, [(ab.DROITE, "BOURG_02")])
    tcn.ouvrir(jeu)
    tcc.appeler(jeu, "CarnetTourner", A=tcc.PAGE_CARTE)
    jeu.pb.tick(4)
    jeu.tenir("a", 2)
    for _ in range(300):
        jeu.pb.tick(1)
        if jeu.lire("wVoyNb") > 0:
            break
    jeu.pb.tick(60)
    v.verifier("le voyage rapide propose la brigade des qu'on y est alle", tcc.BRIGADE in tvo.ecrans_de(jeu, tvo.liste(jeu)), True)
    jeu.fin()
