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
Liaison du 25 novembre 2026 (decision de l'auteur : Timothee se promene sur TOUTE la carte, le village du gendarme est un
« village voisin a pied ») : deux tests de plus, a pied aussi :
  - la liaison BOURG-02 (est) <-> BOURG-16 (ouest) se franchit dans les deux sens, par le chemin que donnent les donnees, avec
    une capture de chaque bord ; passage de 2 cases au moins ;
  - de bout en bout : du parvis MOU-05 jusqu'a la brigade (INT-01, on y entre) et la place de la Mairie (BOURG-04), puis le
    retour au parvis ; la carte du carnet et le voyage rapide montrent alors, pour l'eleve, les lieux du village qu'il a vus.
Controle « on remet Virginie en (14, 10), le test echoue » : voir tools/orchestration/pr/ACCES.md.
"""
import os
import shutil
import sys
from collections import deque

from outils import RACINE
import test_college as tc
import test_doudou as dd
import test_missions as tm
import test_visite as tv
import test_carnet as tcn
import test_carnet_carte as tcc
import test_voyage as tvo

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


# ----------------------------------------------------------------------------------- la liaison avec le village du gendarme
CAPTURES_VILLAGE = os.path.join(RACINE, "docs", "archive", "captures-village")
tc.E.update({n: tm.numero_ecran(n) for n in ("BOURG_01", "BOURG_02", "BOURG_04", "BOURG_06", "INT_01")})


def tous_les_voisins():
    """ecran (identifiant avec _) -> {bord (direction) : ecran voisin}, pour TOUS les ecrans de plein air des donnees."""
    ecrans = cartes.charger_ecrans(DONNEES)[0]
    out = {}
    for ident, e in ecrans.items():
        out[ident.replace("-", "_")] = {COTE_DU_BORD[c]: v.replace("-", "_") for c, (_, v) in e.voisins.items() if v}
    return out


def route(voisins, depart, but):
    """Le plus court chemin par les bords, lu dans les donnees : liste de (bord, ecran d'arrivee), ou None."""
    avant, file = {depart: None}, deque([depart])
    while file:
        ici = file.popleft()
        if ici == but:
            break
        for bord, la in voisins.get(ici, {}).items():
            if la not in avant:
                avant[la] = (ici, bord)
                file.append(la)
    if but not in avant:
        return None
    pas, ici = [], but
    while avant[ici]:
        d, bord = avant[ici]
        pas.append((bord, ici))
        ici = d
    return pas[::-1]


def suivre(jeu, pas, photos=None):
    """Franchit, a pied, chaque bord de la route ; rend les ecrans traverses. `photos` : {ecran d'arrivee : nom de capture}."""
    vus = []
    for bord, vers in pas:
        assert franchir(jeu, bord, vers), f"aucun chemin vers le bord {NOM_DU_BORD[bord]} dans l'ecran {ecran(jeu)} (vers {vers})"
        vus.append(vers)
        if photos and vers in photos:
            jeu.attendre(8)
            copier_photo(jeu, photos[vers])
    return vus


def copier_photo(jeu, nom):
    chemin = jeu.photo(nom)
    os.makedirs(CAPTURES_VILLAGE, exist_ok=True)
    shutil.copy(chemin, os.path.join(CAPTURES_VILLAGE, nom + ".png"))


def test_le_village_voisin_est_a_pied_dans_les_deux_sens(v):
    """BOURG-02 (est) <-> BOURG-16 (ouest) : on le franchit dans les deux sens, a pied, depuis le parvis du college."""
    voisins = tous_les_voisins()
    v.verifier("les donnees disent : BOURG-02 a l'est, BOURG-16", voisins["BOURG_02"].get(DROITE), "BOURG_16")
    v.verifier("les donnees disent : BOURG-16 a l'ouest, BOURG-02", voisins["BOURG_16"].get(GAUCHE), "BOURG_02")
    aller = route(voisins, "BOURG_12", "BOURG_02")
    v.verifier("par les bords, le chemin de la station au village existe (lu dans les donnees)", aller is not None, True)
    jeu = au_parvis()
    du_parvis_a_la_station(jeu)
    vus = suivre(jeu, aller, photos={"BOURG_02": "liaison-bord-est-de-BOURG-02"})
    v.verifier("on arrive dans la rue principale du village, a pied", (ecran(jeu), vus[-1]), (tc.E["BOURG_02"], "BOURG_02"))
    v.verifier("le dernier pas est la liaison : BOURG-16 puis BOURG-02", vus[-2:], ["BOURG_16", "BOURG_02"])
    # le passage fait au moins 2 cases : deux positions de bord de 8 pixels d'ecart sont atteignables
    # (la largeur du passage est controlee par cartes.py et test_bourg ; ici on la mesure sur la collision lue dans le jeu)
    coll = dd.collision(jeu)
    libres = [y for y in range(18) if not coll[y * 20 + 19]]
    v.verifier("BOURG-02, bord est : deux cases libres de suite au moins", any(b - a == 1 for a, b in zip(libres, libres[1:])), True)
    # et le retour, par le meme bord (BOURG-02 est -> BOURG-16 ouest, puis jusqu'a la station)
    retour = route(voisins, "BOURG_02", "BOURG_12")
    v.verifier("le retour commence par la liaison", retour[0], (DROITE, "BOURG_16"))
    vus = suivre(jeu, retour, photos={"BOURG_16": "liaison-bord-ouest-de-BOURG-16"})
    v.verifier("on est revenu a la station, a pied", (ecran(jeu), vus[0]), (tc.E["BOURG_12"], "BOURG_16"))
    tc.par_la_porte(jeu, tc.pos(8, 7), HAUT, "MOU_05")
    v.verifier("et la rame ramene au parvis du college", ecran(jeu), tc.E["MOU_05"])
    jeu.fin()


def entrer_dans_la_brigade_et_en_sortir(jeu):
    tc.par_la_porte(jeu, tc.pos(9, 9), HAUT, "INT_01")
    ici = ecran(jeu)
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "BOURG_01")
    return ici


def test_du_parvis_a_la_brigade_et_a_la_mairie_et_retour_avec_carte_et_voyage(v):
    """De bout en bout, pour l'ELEVE : du parvis MOU-05, a pied, jusqu'a la brigade (on y entre), puis la place de la Mairie, et le
    retour jusqu'au parvis. Ensuite la carte du carnet et le voyage rapide montrent les lieux du village qu'il a vus."""
    voisins = tous_les_voisins()
    jeu = au_parvis()
    du_parvis_a_la_station(jeu)
    vus = suivre(jeu, route(voisins, "BOURG_12", "BOURG_01"))
    v.verifier("a pied jusqu'a la brigade, par la liaison et la rue principale",
               (vus[-1], "BOURG_16" in vus, "BOURG_02" in vus), ("BOURG_01", True, True))
    v.verifier("on est devant la brigade", ecran(jeu), tc.E["BOURG_01"])
    v.verifier("on entre dans la brigade (INT-01) et on en ressort", entrer_dans_la_brigade_et_en_sortir(jeu), tc.E["INT_01"])
    v.verifier("on est revenu dehors, devant la brigade", ecran(jeu), tc.E["BOURG_01"])
    suivre(jeu, [(DROITE, "BOURG_02"), (HAUT, "BOURG_04")])      # par la rue principale et le sentier : on ne passe pas par l'ecole
    v.verifier("on est sur la place de la Mairie (BOURG-04)", ecran(jeu), tc.E["BOURG_04"])
    # la carte : l'eleve a vu la brigade, la rue et la mairie (par ChargerEcran) ; pas encore l'ecole
    tcn.ouvrir(jeu)
    tcc.appeler(jeu, "CarnetTourner", A=tcc.PAGE_CARTE)
    jeu.pb.tick(4)
    v.verifier("la carte : brigade, rue et mairie sont dessinees",
               [tcc.lieu_dessine(jeu, e) for e in (tcc.BRIGADE, tcc.RUE, tcc.MAIRIE)], [True, True, True])
    v.verifier("la carte : l'ecole, jamais vue, ne l'est pas", tcc.lieu_dessine(jeu, tcc.ECOLE), False)
    v.verifier("la carte : le nom de la mairie est ecrit, l'eleve y est (elle clignote)",
               (tcc.nom_dessine(jeu, tcc.MAIRIE), jeu.lire("wCarteIci")), (True, 1))
    copier_photo(jeu, "carte-de-l-eleve-au-village")
    # le voyage rapide, ouvert depuis le carnet (A) : la brigade et la rue sont proposees
    jeu.tenir("a", 2)
    for _ in range(300):
        jeu.pb.tick(1)
        if jeu.lire("wVoyNb") > 0:
            break
    jeu.pb.tick(60)
    liste_ecrans = tvo.ecrans_de(jeu, tvo.liste(jeu))
    v.verifier("le voyage rapide de l'eleve propose la brigade et la rue", {tcc.BRIGADE, tcc.RUE} <= set(liste_ecrans), True)
    copier_photo(jeu, "voyage-de-l-eleve-au-village")
    jeu.fin()
    # le retour a pied, du village jusqu'au parvis (jeu neuf : on refait le chemin a l'envers depuis la rue)
    jeu = au_parvis()
    du_parvis_a_la_station(jeu)
    suivre(jeu, route(voisins, "BOURG_12", "BOURG_02"))
    retour = suivre(jeu, route(voisins, "BOURG_02", "BOURG_12"))
    v.verifier("de la rue a la station, a pied, en repassant par la liaison", retour[:1], ["BOURG_16"])
    tc.par_la_porte(jeu, tc.pos(8, 7), HAUT, "MOU_05")
    v.verifier("jusqu'au parvis du college", ecran(jeu), tc.E["MOU_05"])
    jeu.fin()
