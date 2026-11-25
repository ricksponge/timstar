"""Acces au bourg (jalon 6, correction) : on y va A PIED, sans rien poser en memoire que la case de depart.

Pourquoi : tata Virginie etait posee en (14, 10) dans BOURG-09 (la Grande Rue). Un personnage fait 2 x 2 cases, et la rue ne fait que
DEUX lignes de large (10 et 11) : elle la barrait. BOURG-10, la mediatheque (mission 37), le parc, l'etang, la guinguette et le bois
etaient inaccessibles a pied, et aucun test ne le voyait (ils se placent tous dans l'ecran voulu avec aller_dans).

Deux tests, qui MARCHENT (pas de teleportation entre les ecrans) :
  - du parvis du college (MOU-05) a la mediatheque (INT-14) et retour : le banc de l'arret, la station du T10 (BOURG-12), la Grande Rue
    (BOURG-09), la Grand'Place (BOURG-10), la porte de la mediatheque, puis le meme chemin a l'envers jusqu'au parvis (par la rame) ;
  - les huit ecrans du bourg de l'eleve (BOURG-09 a 16) sont relies a pied : depuis la station, on franchit chaque bord declare dans
    donnees/ecrans/ (nord / est / sud / ouest) puis on revient par le bord oppose, de proche en proche. La liste des ecrans et leurs
    voisins sont LUS dans les donnees, jamais recopies.
Controle « on remet Virginie en (14, 10), le test echoue » : voir tools/orchestration/pr/ACCES.md.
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
BAS, HAUT, GAUCHE, DROITE = dd.BAS, dd.HAUT, dd.GAUCHE, dd.DROITE
BOURG = tuple("BOURG_%02d" % n for n in range(9, 17))        # les huit ecrans du bourg de l'eleve
tc.E.update({n: tm.numero_ecran(n) for n in BOURG + ("MOU_05", "INT_14")})
COTE_DU_BORD = {"nord": HAUT, "est": DROITE, "sud": BAS, "ouest": GAUCHE}
OPPOSE = {HAUT: BAS, BAS: HAUT, GAUCHE: DROITE, DROITE: GAUCHE}
NOM_DU_BORD = {v: k for k, v in COTE_DU_BORD.items()}
RUE = 72              # y du heros dont les pieds sont sur la ligne 10 de la Grande Rue (la rue : lignes 10 et 11)


def au_parvis():
    """Timothee, sur le parvis du college (MOU-05), devant le banc de l'arret."""
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_05", 10, 12)
    return jeu


def ecran(jeu):
    return jeu.lire("wEcranNum")


def du_parvis_a_la_station(jeu):
    tc.par_la_porte(jeu, tc.pos(1, 12), HAUT, "BOURG_12")


def test_a_pied_du_parvis_a_la_mediatheque_et_retour(v):
    jeu = au_parvis()
    vus = [ecran(jeu)]
    du_parvis_a_la_station(jeu); vus.append(ecran(jeu))
    tc.par_le_bord(jeu, DROITE, RUE, "BOURG_09"); vus.append(ecran(jeu))
    tc.par_le_bord(jeu, DROITE, RUE, "BOURG_10"); vus.append(ecran(jeu))
    tc.par_la_porte(jeu, tc.pos(12, 7), HAUT, "INT_14"); vus.append(ecran(jeu))
    v.verifier("a l'aller : parvis, station, Grande Rue, Grand'Place, mediatheque (tous a pied)", vus,
               [tc.E[n] for n in ("MOU_05", "BOURG_12", "BOURG_09", "BOURG_10", "INT_14")])
    # le retour : la porte de la mediatheque (en bas), puis la Grand'Place, la Grande Rue, la station, la rame
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "BOURG_10"); vus.append(ecran(jeu))
    assert franchir(jeu, GAUCHE, "BOURG_09"); vus.append(ecran(jeu))
    assert franchir(jeu, GAUCHE, "BOURG_12"); vus.append(ecran(jeu))
    tc.par_la_porte(jeu, tc.pos(8, 7), HAUT, "MOU_05"); vus.append(ecran(jeu))
    v.verifier("au retour : jusqu'au parvis, a pied, par le meme chemin", vus[5:],
               [tc.E[n] for n in ("BOURG_10", "BOURG_09", "BOURG_12", "MOU_05")])
    jeu.fin()


def voisins_du_bourg():
    """ecran (identifiant avec _) -> {bord (direction) : ecran voisin}, lus dans donnees/ecrans/, bourg de l'eleve seulement."""
    ecrans = cartes.charger_ecrans(DONNEES)[0]
    out = {}
    for n in BOURG:
        e = ecrans[n.replace("_", "-")]
        out[n] = {COTE_DU_BORD[c]: ident.replace("-", "_") for c, (_, ident) in e.voisins.items()
                  if ident is not None and ident.replace("-", "_") in BOURG}
    return out


def franchir(jeu, bord, vers):
    """Marche jusqu'a un point du bord `bord` de l'ecran courant (le premier que le chemin atteint) puis le franchit.
    Rend False si aucun point du bord n'est atteignable depuis la ou l'on est."""
    coll = dd.collision(jeu)
    if bord in (GAUCHE, DROITE):
        x = 0 if bord == GAUCHE else dd.X_MAX
        points = [(x, y) for y in range(0, dd.Y_MAX + 1, 8)]
    else:
        y = 0 if bord == HAUT else dd.Y_MAX
        points = [(x, y) for x in range(0, dd.X_MAX + 1, 8)]
    for but in points:
        if dd.chemin(coll, jeu.position(), but) is not None:
            assert dd.marcher(jeu, but)
            dd.pousser(jeu, bord, tc.E[vers])
            return True
    return False


def test_les_huit_ecrans_du_bourg_sont_relies_a_pied(v):
    voisins = voisins_du_bourg()
    jeu = au_parvis()
    du_parvis_a_la_station(jeu)
    v.verifier("on arrive dans la station du T10 (BOURG-12)", ecran(jeu), tc.E["BOURG_12"])
    faits, vus, impasses = set(), {"BOURG_12"}, []

    def explorer(ici):
        """Franchit chaque bord de `ici` non encore pris, explore l'ecran d'en face, puis revient par le bord oppose."""
        for bord, vers in voisins[ici].items():
            if (ici, bord) in faits:
                continue
            faits.add((ici, bord))
            if not franchir(jeu, bord, vers):
                impasses.append((ici, NOM_DU_BORD[bord], vers))
                continue
            vus.add(vers)
            faits.add((vers, OPPOSE[bord]))
            explorer(vers)
            if not franchir(jeu, OPPOSE[bord], ici):
                impasses.append((vers, NOM_DU_BORD[OPPOSE[bord]], ici))

    explorer("BOURG_12")
    v.verifier("aucun bord ne reste sans chemin (ecran, bord, ecran d'en face)", impasses, [])
    v.verifier("les huit ecrans du bourg ont ete traverses a pied", sorted(vus), sorted(BOURG))
    v.verifier("apres le tour, on est revenu a la station", ecran(jeu), tc.E["BOURG_12"])
    tc.par_la_porte(jeu, tc.pos(8, 7), HAUT, "MOU_05")
    v.verifier("et la rame ramene au parvis du college", ecran(jeu), tc.E["MOU_05"])
    jeu.fin()
