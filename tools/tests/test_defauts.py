"""Defauts connus corriges a la main (docs/reprise.md, section 5). Chaque test joue le defaut a pied, aux vraies touches.

  1. Karim (MOU-08) : A devant le guichet, la ou on se met naturellement (sous le comptoir, face au mur), ne disait rien.
     MESURE : Karim est derriere le comptoir (cases 4 a 10, lignes 6 et 7, solides). Le point sonde par A est a 6 pixels devant les pieds ;
     de la case sous le comptoir il tombe dans le comptoir, jamais dans Karim. Seuls les cotes de Karim (a gauche et a droite) marchaient.
     CORRECTION : un declencheur mode=a sur le comptoir, dont le script est l'aiguillage de Karim (donnees/ecrans/mou-08.txt).
"""
import os

import test_college as tc
import test_doudou as dd
import test_paquet_a as pa
import test_visite as tv

BAS, HAUT, GAUCHE, DROITE = tv.BAS, tv.HAUT, tv.GAUCHE, tv.DROITE
ETAT_SCRIPT = tv.ETAT_SCRIPT
EXPLORATION = tv.ETAT_EXPLORATION

# Sous le comptoir, juste contre le mur, au milieu de Karim : x = 48 (pieds sur les colonnes 6 et 7), y = 56 (pieds sur la ligne 8).
SOUS_LE_COMPTOIR = (48, 56)


def test_karim_repond_devant_le_guichet(v):
    jeu = pa.debut("MOU_08", 9, 12)
    v.verifier("on peut se tenir sous le comptoir", dd.libre(dd.collision(jeu), *SOUS_LE_COMPTOIR), True)
    j = tv.lire_a(jeu, SOUS_LE_COMPTOIR, HAUT)
    voulu = tv.boites("college_karim_hall")
    v.verifier("A devant le guichet : Karim dit le texte du hall, comme de cote", j.boites[:len(voulu)], voulu)
    v.verifier("on retrouve l'exploration", jeu.lire("hEtat"), EXPLORATION)


def test_karim_repond_toujours_de_cote(v):
    """Le contournement d'avant n'est pas casse : par la droite, Karim parle comme avant."""
    jeu = pa.debut("MOU_08", 9, 12)
    j = tv.parler_a(jeu, tv.KARIM)
    voulu = tv.boites("college_karim_hall")
    v.verifier("de cote : le texte du hall", j.boites[:len(voulu)], voulu)


# ---------------------------------------------------------------------------------------------------------------------------------
#  2. La page Carte du carnet disait « Aucun lieu connu » meme a la fin de l'aventure (GitHub #207 / T93).
#     MESURE (avant) : Timothee ayant visite tous ses ecrans (MOU et INT), wCarteNb = 0 et la page disait « Aucun lieu connu. » ;
#     avec en plus tout le village, wCarteNb = 4 (le village seulement). CAUSE : CarteTableLieux (src/carnet/page3_donnees.inc) n'avait de
#     ligne que pour les quatre ecrans du village : aucun ecran de l'eleve n'y etait. SVC_LIEUX etait bien rempli.
#     CORRECTION : trois lignes (college, papa, maman : les points du voyage rapide), le masque de l'eleve seul, et les interieurs.
# ---------------------------------------------------------------------------------------------------------------------------------
import test_carnet_carte as tcc  # noqa: E402

E = tcc.ECRANS


def lieux_de_l_eleve():
    """Les lignes de CarteTableLieux que voit l'eleve et pas le gendarme : {ecran: (col, rangee, col du nom, rangee du nom)}."""
    sortie = {}
    for l in tcc.table("CarteTableLieux", tcc._DONNEES["CL_TAILLE"]):
        m = l[tcc._DONNEES["CL_MASQUE"]]
        if m & (1 << tcc.ELEVE) and not m & (1 << tcc.GENDARME):
            sortie[l[tcc._DONNEES["CL_ECRAN"]]] = tuple(l[tcc._DONNEES[k]] for k in ("CL_COL", "CL_RANGEE", "CL_NOM_COL", "CL_NOM_RANG"))
    return sortie


def eleve_sur_la_carte(arrivees):
    """Un jeu neuf, Timothee ; il arrive (vraie transition, qui note le lieu : ChargerEcran) dans ces ecrans, dans l'ordre ; puis la page Carte."""
    jeu = pa.debut("MOU_01", 4, 8)
    tcc.decouvrir(jeu)      # rien n'est connu : le jeu de test note la brigade au demarrage et la rue de papa a l'arrivee (on repart de zero)
    for ident, col, ligne in arrivees:
        tc.aller_dans(jeu, ident, col, ligne)
    tcc.ouvrir(jeu)
    tcc.appeler(jeu, "CarnetTourner", A=tcc.PAGE_CARTE)
    jeu.pb.tick(4)
    return jeu


def test_la_carte_de_l_eleve_liste_les_lieux_visites(v):
    sur_la_carte = lieux_de_l_eleve()
    v.verifier("trois lieux pour l'eleve : le college, chez papa, chez maman",
               sorted(sur_la_carte), sorted([E["E_MOU_05"], E["E_MOU_01"], E["E_MOU_02"]]))
    # on a visite les trois (rue de papa, square de maman, parvis du college : de vraies arrivees), puis on est dans le hall (MOU-08, dedans)
    jeu = eleve_sur_la_carte([("MOU_01", 4, 8), ("MOU_02", 5, 9), ("MOU_05", 9, 10), ("MOU_08", 9, 15)])
    v.verifier("trois lieux dessines", jeu.lire("wCarteNb"), 3)
    for ecran, (c, r, nc, nr) in sorted(sur_la_carte.items()):
        v.verifier(f"l'ecran {ecran} : sa case est dessinee", tcc.tuile(jeu, c, r) in (tcc.LIEU, tcc.ICI), True)
    v.verifier("le texte vide a disparu", "Aucun" in tcc.rangee(jeu, 7), False)
    v.verifier("le nom du college est ecrit", tcc.nom_visible(jeu, sur_la_carte[E["E_MOU_05"]][2], sur_la_carte[E["E_MOU_05"]][3], "Collège"), True)
    v.verifier("dans le hall (dedans), le point qui clignote est celui du college",
               (jeu.lire("wCarteIci"), jeu.lire("wCarteCol"), jeu.lire("wCarteRangee")),
               (1, sur_la_carte[E["E_MOU_05"]][0], sur_la_carte[E["E_MOU_05"]][1]))


def test_un_lieu_pas_visite_n_est_pas_dessine(v):
    sur_la_carte = lieux_de_l_eleve()
    jeu = eleve_sur_la_carte([("MOU_05", 9, 10)])
    v.verifier("un seul lieu connu : le college", jeu.lire("wCarteNb"), 1)
    for ecran in (E["E_MOU_01"], E["E_MOU_02"]):
        c, r = sur_la_carte[ecran][:2]
        v.verifier(f"l'ecran {ecran} (pas visite) : sa case reste blanche", tcc.tuile(jeu, c, r), tcc.BLANC)


def test_le_gendarme_ne_voit_pas_le_quartier_de_l_eleve(v):
    jeu = tcc.carte(heros=tcc.GENDARME, decouverts=(E["E_MOU_01"], E["E_MOU_02"], E["E_MOU_05"], tcc.BRIGADE), ecran=tcc.BRIGADE)
    v.verifier("le gendarme : la brigade seulement", jeu.lire("wCarteNb"), 1)
