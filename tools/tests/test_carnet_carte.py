"""T41 : la page « Carte » du carnet (src/carnet/page3.asm, donnees : src/carnet/page3_donnees.inc).

On verifie : seuls les lieux DECOUVERTS s'affichent (un lieu inconnu laisse sa case blanche, une route n'apparait
que si ses deux lieux sont connus) ; le lieu du personnage CLIGNOTE (deux dessins, en alternance, sans toucher
au reste de la page) et, dans un interieur, c'est le lieu de la porte qui clignote ; le « ! » de l'episode suivant est
juste a gauche de son lieu, et seulement s'il n'y a pas d'episode en cours, que l'episode a un lieu de lancement et
que ce lieu est decouvert ; un heros qui n'a aucun lieu voit un texte et pas de point clignotant ; arriver dans un
ecran le note (ChargerEcran) ; A ferme le carnet et ouvre le voyage rapide, qui peut partir ou etre annule ; les
autres touches (B, gauche, droite) restent a la charpente. Captures dans docs/captures/T41-*.png.

Les touches sont de VRAIES pressions. Aucun numero du jeu n'est recopie : etats, touches, heros, ecrans, octets de
sauvegarde, tuiles et numeros de page sont lus dans src/ et build/donnees/ (lire_constantes) ; les lieux, leurs cases
et leurs noms sont lus dans la cartouche, dans les tables de page3_donnees.inc (par le fichier .sym).
"""
import os

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles, SYM
from test_carnet import (CODES, FENETRE, NUMEROS_DE_PAGE, copier_capture, ouvrir, rangee)
from test_carnet_personnages import appeler, toucher

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "build", "donnees")
_ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
EXPLORATION, TRANSITION = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_TRANSITION"]
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
GENDARME, ELEVE, EDUCATRICE = HEROS["HEROS_GENDARME"], HEROS["HEROS_ELEVE"], HEROS["HEROS_EDUCATRICE"]
ECRANS = lire_constantes(os.path.join(DONNEES, "ecrans.inc"), r"E_[A-Z0-9_]+")
ECOLE, MAIRIE, BRIGADE, RUE = (ECRANS[n] for n in ("E_BOURG_06", "E_BOURG_04", "E_BOURG_01", "E_BOURG_02"))
INT_BRIGADE = ECRANS["E_INT_01"]
SVC_LIEUX = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVC_LIEUX")["SVC_LIEUX"]
EPISODE_AUCUN = lire_constantes(os.path.join(SRC, "episode.asm"), r"EPISODE_AUCUN")["EPISODE_AUCUN"]
_CARTE = lire_constantes(os.path.join(SRC, "carnet", "page3.asm"), r"CARTE_[A-Z_]+")
_DONNEES = lire_constantes(os.path.join(SRC, "carnet", "page3_donnees.inc"), r"C[LTDA]_[A-Z_]+|CTS_[HV]|CARTE_FIN")
_TUILES = lire_constantes(os.path.join(DONNEES, "police.inc"), r"TUILE_CARTE_[A-Z_]+|SYMBOLE_CARTE_[A-Z]+")
LIEU, ICI = _TUILES["TUILE_CARTE_LIEU"], _TUILES["SYMBOLE_CARTE_ICI"]
TRAIT_H, TRAIT_V = _TUILES["TUILE_CARTE_TRAIT_H"], _TUILES["TUILE_CARTE_TRAIT_V"]
PAGE_CARTE = NUMEROS_DE_PAGE["CARNET_PAGE_CARTE"]
CLIGNOTE = _CARTE["CARTE_CLIGNOTE"]
BLANC = CODES[" "]
POINT = CODES["!"]
DECODE = {c: ch for ch, c in CODES.items()}
SYMBOLES = lire_symboles(SYM)


# ---------------------------------------------------------------- les donnees de la carte, lues dans la cartouche
def _rom():
    with open(ROM, "rb") as f:
        return f.read()


def table(nom, taille):
    """Les lignes d'une table de page3_donnees.inc (banque et adresse du fichier .sym), jusqu'a CARTE_FIN."""
    banque, adr = SYMBOLES[nom]
    rom = _rom()
    debut = banque * 0x4000 + (adr - 0x4000 if banque else adr)
    lignes = []
    while rom[debut] != _DONNEES["CARTE_FIN"]:
        lignes.append(list(rom[debut:debut + taille]))
        debut += taille
    return lignes


def lieux_du_village():
    """Les lieux du gendarme : {ecran: (colonne, rangee, colonne du nom, rangee du nom, nom)}."""
    rom = _rom()
    sortie = {}
    for l in table("CarteTableLieux", _DONNEES["CL_TAILLE"]):
        if not l[_DONNEES["CL_MASQUE"]] & (1 << GENDARME):
            continue
        ptr = l[_DONNEES["CL_NOM"]] | (l[_DONNEES["CL_NOM"] + 1] << 8)
        banque = SYMBOLES["CarteTableLieux"][0]
        debut = banque * 0x4000 + ptr - 0x4000
        fin = rom.index(0, debut)
        nom = "".join(DECODE[c] for c in rom[debut:fin])
        sortie[l[_DONNEES["CL_ECRAN"]]] = (l[_DONNEES["CL_COL"]], l[_DONNEES["CL_RANGEE"]],
                                           l[_DONNEES["CL_NOM_COL"]], l[_DONNEES["CL_NOM_RANG"]], nom)
    return sortie


VILLAGE = lieux_du_village()
TRAITS = [t for t in table("CarteTableTraits", _DONNEES["CT_TAILLE"]) if t[_DONNEES["CT_MASQUE"]] & (1 << GENDARME)]


def cases_du_trait(t):
    c, r, sens, n = t[_DONNEES["CT_COL"]], t[_DONNEES["CT_RANGEE"]], t[_DONNEES["CT_SENS"]], t[_DONNEES["CT_LONG"]]
    return [(c + i, r) if sens == _DONNEES["CTS_H"] else (c, r + i) for i in range(n)]


# ---------------------------------------------------------------- la partie
def ecrire(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def decouvrir(jeu, *ecrans):
    """Remplace les lieux decouverts de la sauvegarde commune par ceux-la (le bit n = l'ecran n)."""
    for i in range(16):
        ecrire(jeu, "wSauveCommun", 0, SVC_LIEUX + i)
    for n in ecrans:
        o = jeu.adresse("wSauveCommun") + SVC_LIEUX + n // 8
        jeu.pb.memory[o] |= 1 << (n % 8)


def connus(jeu):
    base = jeu.adresse("wSauveCommun") + SVC_LIEUX
    return {n for n in range(128) if jeu.pb.memory[base + n // 8] >> (n % 8) & 1}


def carte(heros=GENDARME, decouverts=(), ecran=BRIGADE, termines=0, en_cours=EPISODE_AUCUN, jeu=None):
    """Le jeu, ce heros, ces lieux decouverts, debout dans cet ecran (sans le recharger : on change juste le numero),
    avec ces episodes termines (un entier : le bit n = le rang n + 1) ; puis le carnet ouvert a la page Carte."""
    jeu = jeu or Jeu()
    jeu.attendre(300)
    assert jeu.lire("hEtat") == EXPLORATION, "le jeu devrait etre en exploration"
    appeler(jeu, "HerosPoser", A=heros)
    decouvrir(jeu, *decouverts)
    ecrire(jeu, "wEcranNum", ecran)
    for i in range(4):
        ecrire(jeu, "wEpisodesTermines", (termines >> (8 * i)) & 255, i)
    ecrire(jeu, "wEpisodeEnCours", en_cours)
    jeu.attendre(5)
    ouvrir(jeu)
    appeler(jeu, "CarnetTourner", A=PAGE_CARTE)
    jeu.pb.tick(4)                              # la derniere case de la file arrive a l'ecran une image plus tard
    return jeu


def tuile(jeu, col, rang):
    return jeu.pb.memory[FENETRE + rang * 32 + col]


def nom_visible(jeu, col, rang, nom):
    return "".join(DECODE.get(tuile(jeu, col + i, rang), "?") for i in range(len(nom))) == nom


def quelque_chose_autour(jeu, col, rang, largeur):
    return any(tuile(jeu, c, rang) != BLANC for c in range(col, col + largeur))


def lieu_dessine(jeu, e):
    c, r = VILLAGE[e][0], VILLAGE[e][1]
    return tuile(jeu, c, r) in (LIEU, ICI)


def nom_dessine(jeu, e):
    _, _, nc, nr, nom = VILLAGE[e]
    return nom_visible(jeu, nc, nr, nom)


def le_bang(jeu):
    """Les cases de la carte (rangees 1 a 13) qui portent un « ! »."""
    return [(c, r) for r in range(1, 14) for c in range(1, 19) if tuile(jeu, c, r) == POINT]


def echantillon(jeu, col, rang, images):
    """La tuile de cette case a chaque image, pendant `images` images."""
    sortie = []
    for _ in range(images):
        jeu.pb.tick(1)
        sortie.append(tuile(jeu, col, rang))
    return sortie


# ---------------------------------------------------------------- les tests
def test_seul_le_lieu_ou_l_on_se_tient_est_decouvert_au_depart(v):
    jeu = carte(decouverts=())
    v.verifier("la page affichee est la carte", jeu.lire("wCarnetPage"), PAGE_CARTE)
    v.verifier("la brigade (ou l'on se tient) est notee puis dessinee", lieu_dessine(jeu, BRIGADE), True)
    v.verifier("son nom est ecrit", nom_dessine(jeu, BRIGADE), True)
    for e in (ECOLE, MAIRIE, RUE):
        v.verifier(f"l'ecran {e}, jamais vu, n'est pas dessine", lieu_dessine(jeu, e), False)
        c, r, nc, nr, nom = VILLAGE[e]
        v.verifier(f"l'ecran {e} : son nom n'est pas ecrit", quelque_chose_autour(jeu, nc, nr, len(nom)), False)
    for t in TRAITS:
        v.verifier("aucune route : un seul lieu connu", [tuile(jeu, c, r) for c, r in cases_du_trait(t)],
                   [BLANC] * len(cases_du_trait(t)))
    v.verifier("noter la brigade est reste dans la sauvegarde", BRIGADE in connus(jeu), True)
    jeu.fin()


def test_les_lieux_decouverts_s_affichent_avec_leurs_routes(v):
    jeu = carte(decouverts=(ECOLE, MAIRIE, BRIGADE, RUE))
    for e in (ECOLE, MAIRIE, BRIGADE, RUE):
        v.verifier(f"lieu {e} dessine", lieu_dessine(jeu, e), True)
        v.verifier(f"lieu {e} : son nom", nom_dessine(jeu, e), True)
    for t in TRAITS:
        sens = TRAIT_H if t[_DONNEES["CT_SENS"]] == _DONNEES["CTS_H"] else TRAIT_V
        v.verifier("route entre deux lieux connus", [tuile(jeu, c, r) for c, r in cases_du_trait(t)],
                   [sens] * len(cases_du_trait(t)))
    # deux lieux seulement, relies par une route : seule celle-la
    jeu.fin()
    jeu = carte(decouverts=(ECOLE, BRIGADE))
    v.verifier("la mairie et la rue manquent", (lieu_dessine(jeu, MAIRIE), lieu_dessine(jeu, RUE)), (False, False))
    for t in TRAITS:
        deux = {t[_DONNEES["CT_ECRAN_A"]], t[_DONNEES["CT_ECRAN_B"]]}
        attendu = TRAIT_H if t[_DONNEES["CT_SENS"]] == _DONNEES["CTS_H"] else TRAIT_V
        v.verifier(f"la route {sorted(deux)} n'existe que si ses deux bouts sont connus",
                   all(tuile(jeu, c, r) == attendu for c, r in cases_du_trait(t)), deux == {ECOLE, BRIGADE})
    jeu.fin()


def test_le_lieu_du_personnage_clignote_et_rien_d_autre(v):
    jeu = carte(decouverts=(ECOLE, MAIRIE, BRIGADE, RUE))
    c, r = VILLAGE[BRIGADE][:2]
    v.verifier("un lieu clignote, c'est la brigade", (jeu.lire("wCarteIci"), jeu.lire("wCarteCol"), jeu.lire("wCarteRangee")),
               (1, c, r))
    avant = [tuile(jeu, x, y) for y in range(18) for x in range(20)]
    serie = echantillon(jeu, c, r, 5 * CLIGNOTE)
    v.verifier("la case ne prend que les deux dessins", sorted(set(serie)), sorted({LIEU, ICI}))
    changements = [i for i in range(1, len(serie)) if serie[i] != serie[i - 1]]
    v.verifier("elle change au moins 3 fois en 5 periodes", len(changements) >= 3, True)
    ecarts = {changements[i + 1] - changements[i] for i in range(len(changements) - 1)}
    v.verifier("toutes les CARTE_CLIGNOTE images", ecarts, {CLIGNOTE})
    apres = [tuile(jeu, x, y) for y in range(18) for x in range(20)]
    differentes = [(i % 20, i // 20) for i in range(360) if avant[i] != apres[i]]
    v.verifier("seule la case du lieu a pu changer", differentes in ([], [(c, r)]), True)
    # les autres lieux ne clignotent pas
    for e in (ECOLE, MAIRIE, RUE):
        cc, rr = VILLAGE[e][:2]
        v.verifier(f"le lieu {e} ne clignote pas", set(echantillon(jeu, cc, rr, CLIGNOTE + 2)), {LIEU})
    jeu.fin()


def test_dans_un_interieur_le_lieu_de_la_porte_clignote(v):
    jeu = carte(decouverts=(ECOLE, BRIGADE), ecran=INT_BRIGADE)
    c, r = VILLAGE[BRIGADE][:2]
    v.verifier("l'interieur de la brigade : c'est la brigade qui clignote", (jeu.lire("wCarteIci"), jeu.lire("wCarteCol"),
               jeu.lire("wCarteRangee")), (1, c, r))
    v.verifier("l'ecole, elle, ne clignote pas", set(echantillon(jeu, *VILLAGE[ECOLE][:2], CLIGNOTE + 2)), {LIEU})
    jeu.fin()


def test_le_point_d_exclamation_marque_le_lieu_de_l_episode_suivant(v):
    jeu = carte(decouverts=(ECOLE, BRIGADE))
    c, r = VILLAGE[BRIGADE][:2]
    v.verifier("« ! » juste a gauche de la brigade, nulle part ailleurs", le_bang(jeu), [(c - 1, r)])
    v.verifier("la page le dit dans sa legende", jeu.lire("wCarteBang"), 1)
    copier_capture(jeu, "T41-carte-point-exclamation")
    jeu.fin()
    # l'episode 1 est termine : le suivant n'a pas de lieu de lancement dans les donnees
    jeu = carte(decouverts=(ECOLE, BRIGADE), termines=1)
    v.verifier("episode 1 fini, le 2 n'a pas de lieu connu : pas de « ! »", le_bang(jeu), [])
    jeu.fin()
    # un episode est en cours : on ne propose pas le suivant
    jeu = carte(decouverts=(ECOLE, BRIGADE), en_cours=0)
    v.verifier("un episode est en cours : pas de « ! »", le_bang(jeu), [])
    jeu.fin()
    # le lieu de lancement n'est pas decouvert : le « ! » ne le trahit pas (on se tient a la mairie)
    jeu = carte(decouverts=(ECOLE,), ecran=MAIRIE)
    v.verifier("lieu de lancement inconnu : pas de « ! »", le_bang(jeu), [])
    v.verifier("la brigade n'est pas dessinee non plus", lieu_dessine(jeu, BRIGADE), False)
    jeu.fin()
    # un autre heros n'a pas ce lieu de lancement
    jeu = carte(heros=ELEVE, decouverts=(BRIGADE,))
    v.verifier("l'eleve n'a pas de « ! » au village", jeu.lire("wCarteBang"), 0)
    jeu.fin()


def test_un_heros_sans_lieu_voit_un_texte_et_aucun_point_clignotant(v):
    # l'educatrice : aucun lieu dans la table (son service n'a pas d'ecran). L'eleve, lui, voit le village depuis le 25 nov. 2026.
    jeu = carte(heros=EDUCATRICE, decouverts=(BRIGADE, RUE))
    v.verifier("aucun lieu dessine pour l'educatrice", [lieu_dessine(jeu, e) for e in VILLAGE], [False] * len(VILLAGE))
    v.verifier("rien ne clignote", jeu.lire("wCarteIci"), 0)
    v.verifier("aucun lieu compte", jeu.lire("wCarteNb"), 0)
    v.verifier("le texte dit qu'il n'y a rien", rangee(jeu, 7)[1:18].strip(), "Aucun lieu connu.")
    v.verifier("la page garde son titre", rangee(jeu, 0)[1:8], " Carte ")
    copier_capture(jeu, "T41-carte-vide")
    jeu.fin()


def test_l_eleve_voit_le_village_voisin_sur_sa_carte(v):
    """25 nov. 2026 : Timothee est le seul heros jouable et le village du gendarme est un village voisin, a pied. Les quatre
    lieux et les quatre routes ont donc le bit de l'ELEVE (en plus de celui du gendarme), lu dans la cartouche ; l'educatrice et
    Rouxy ne les voient toujours pas. Puis la carte de l'eleve, dessinee comme celle du gendarme."""
    lieux = table("CarteTableLieux", _DONNEES["CL_TAILLE"])
    traits = table("CarteTableTraits", _DONNEES["CT_TAILLE"])
    ecrans_village = {ECOLE, MAIRIE, BRIGADE, RUE}
    du_village = [l for l in lieux if l[_DONNEES["CL_ECRAN"]] in ecrans_village]
    v.verifier("les quatre lieux du village sont dans la table", len(du_village), 4)
    for h, nom in ((ELEVE, "l'eleve"), (GENDARME, "le gendarme")):
        v.verifier(f"{nom} voit les quatre lieux", [bool(l[_DONNEES["CL_MASQUE"]] & (1 << h)) for l in du_village], [True] * 4)
        v.verifier(f"{nom} voit les quatre routes", [bool(t[_DONNEES["CT_MASQUE"]] & (1 << h)) for t in traits], [True] * len(traits))
    for h, nom in ((EDUCATRICE, "l'educatrice"), (HEROS["HEROS_ROUXY"], "Rouxy")):
        v.verifier(f"{nom} ne voit ni lieu ni route du village",
                   [bool(x[0] & (1 << h)) for x in du_village + traits], [False] * (len(du_village) + len(traits)))
    jeu = carte(heros=ELEVE, decouverts=(ECOLE, MAIRIE, BRIGADE, RUE), ecran=RUE)
    for e in (ECOLE, MAIRIE, BRIGADE, RUE):
        v.verifier(f"l'eleve : lieu {e} dessine", (lieu_dessine(jeu, e), nom_dessine(jeu, e)), (True, True))
    for t in TRAITS:
        sens = TRAIT_H if t[_DONNEES["CT_SENS"]] == _DONNEES["CTS_H"] else TRAIT_V
        v.verifier("l'eleve : route entre deux lieux connus", [tuile(jeu, c, r) for c, r in cases_du_trait(t)],
                   [sens] * len(cases_du_trait(t)))
    c, r = VILLAGE[RUE][:2]
    v.verifier("l'eleve est dans la rue : c'est elle qui clignote",
               (jeu.lire("wCarteIci"), jeu.lire("wCarteCol"), jeu.lire("wCarteRangee")), (1, c, r))
    jeu.fin()


def test_arriver_dans_un_ecran_le_note(v):
    jeu = carte(decouverts=())
    for e in (RUE, MAIRIE, INT_BRIGADE):
        v.verifier(f"l'ecran {e} n'est pas encore connu", e in connus(jeu), False)
        res = appeler(jeu, "ChargerEcran", A=e)
        v.verifier(f"ChargerEcran({e}) a trouve l'ecran", res["carry"], False)
        v.verifier(f"arriver dans l'ecran {e} le note", e in connus(jeu), True)
    jeu.fin()


def test_a_ferme_le_carnet_et_ouvre_le_voyage_b_l_annule(v):
    jeu = carte(decouverts=(ECOLE, BRIGADE, RUE))
    v.verifier("le carnet est ouvert", jeu.lire("hCarnet"), 1)
    jeu.pb.button_press("a")
    jeu.pb.tick(2)
    jeu.pb.button_release("a")
    for _ in range(300):                       # le fondu vers le blanc, puis la liste
        jeu.pb.tick(1)
        if jeu.lire("wVoyNb") > 0:
            break
    v.verifier("A a ferme le carnet", jeu.lire("hCarnet"), 0)
    v.verifier("la liste du voyage compte les lieux decouverts de ce heros (brigade, rue)", jeu.lire("wVoyNb"), 2)
    jeu.pb.tick(60)                            # le fondu depuis le blanc
    copier_capture(jeu, "T41-carte-voyage")
    jeu.tenir("b", 2)
    for _ in range(300):
        jeu.pb.tick(1)
        if jeu.lire("hEtat") == EXPLORATION and jeu.lire("wVoyResultat") == 0:
            jeu.pb.tick(30)
            break
    v.verifier("B : l'exploration est revenue, le carnet reste ferme", (jeu.lire("hEtat"), jeu.lire("hCarnet")), (EXPLORATION, 0))
    v.verifier("B : le voyage n'est pas parti", jeu.lire("wVoyResultat"), 0)
    jeu.fin()


def test_a_puis_a_part_en_voyage(v):
    jeu = carte(decouverts=(BRIGADE, RUE))
    jeu.tenir("a", 2)
    for _ in range(300):
        jeu.pb.tick(1)
        if jeu.lire("wVoyNb") > 0:
            break
    jeu.pb.tick(60)
    jeu.tenir("down", 2)                       # la rue
    jeu.tenir("a", 2)
    parti = False
    for _ in range(300):
        jeu.pb.tick(1)
        if jeu.lire("hEtat") == TRANSITION:
            parti = True
            break
    v.verifier("A sur un point : le voyage part (ETAT_TRANSITION)", parti, True)
    v.verifier("le carnet est ferme", jeu.lire("hCarnet"), 0)
    for _ in range(400):
        jeu.pb.tick(1)
        if jeu.lire("hEtat") == EXPLORATION:
            break
    v.verifier("on arrive en exploration, dans la rue", (jeu.lire("hEtat"), jeu.lire("wEcranNum")), (EXPLORATION, RUE))
    jeu.fin()


def test_les_autres_touches_restent_a_la_charpente(v):
    jeu = carte(decouverts=(BRIGADE,))
    toucher(jeu, "DROITE")
    v.verifier("droite : la page d'apres", jeu.lire("wCarnetPage"), (PAGE_CARTE + 1))
    toucher(jeu, "GAUCHE")
    v.verifier("gauche : retour a la carte", jeu.lire("wCarnetPage"), PAGE_CARTE)
    toucher(jeu, "GAUCHE")
    v.verifier("gauche : la page d'avant", jeu.lire("wCarnetPage"), PAGE_CARTE - 1)
    toucher(jeu, "DROITE")
    # le clignotement repart d'une page propre (tick et etat remis a zero a la composition)
    v.verifier("de retour sur la carte : le point clignote", jeu.lire("wCarteIci"), 1)
    jeu.tenir("b", 2)
    jeu.attendre(20)
    v.verifier("B ferme le carnet", (jeu.lire("hCarnet"), jeu.lire("hEtat")), (0, EXPLORATION))
    jeu.fin()


def test_les_captures_de_la_carte(v):
    jeu = carte(decouverts=(ECOLE, MAIRIE, BRIGADE, RUE))
    copier_capture(jeu, "T41-carte-village")          # « ici » plein (la page vient d'etre composee)
    c, r = VILLAGE[BRIGADE][:2]
    for _ in range(3 * CLIGNOTE):
        jeu.pb.tick(1)
        if tuile(jeu, c, r) == LIEU:
            break
    jeu.pb.tick(3)
    copier_capture(jeu, "T41-carte-village-creux")    # l'autre moitie du clignotement
    jeu.fin()
    jeu = carte(decouverts=())
    copier_capture(jeu, "T41-carte-depart")           # le premier jour : un seul lieu
    jeu.fin()
