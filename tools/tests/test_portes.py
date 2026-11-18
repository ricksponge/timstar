"""T10 : ouvrir les portes (accueil et bureau de la brigade).

Le heros entre en POUSSANT la croix contre une porte (bloc solide declare par une ligne « porte »). On joue le
parcours complet avec les vraies touches : BOURG-01 > INT-01 (accueil) > INT-02 (bureau) > INT-01 > BOURG-01, en
verifiant a chaque arrivee : le numero d'ecran, la grille, la collision, les tuiles de la bonne zone en memoire
video (interieur ou bourg, rechargees en sortant), les palettes, la position (les pieds EXACTEMENT sur la case
d'arrivee), le regard (vers le bas) et qu'on ne repart pas tout seul par la porte qu'on vient de prendre.
Le calcul « attendu » vient des fichiers de donnees (tools/cartes.py), pas du code assembleur.
Plus : les portes inactives (interieurs pas encore dessines) restent des murs, la boite de dialogue bloque les
portes, et l'outil refuse les portes mal faites (cases libres, pas de retour, retour loin de la porte...).
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes
from test_ecran import lire, lire_oam, verifier_ecran
from test_transition import (ETAT_TRANSITION, Monde, attendre_fin, chemin, coll_console, faire_l_anneau, marcher,
                             numero_ecran, oam_attendue, Verif_muet)
from test_cartes import Copie, refus

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402

DIR_BAS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_BAS")["DIR_BAS"]
COTE_PORTE = lire_constantes(os.path.join(RACINE, "src", "transition.asm"), r"COTE_PORTE")["COTE_PORTE"]


# ---------- les donnees, comme l'outil les voit ----------

def pos_sur_case(col, ligne):
    """Position (x, y) du heros dont les pieds (carre de 8x8 en bas du dessin) sont exactement sur la case."""
    return max(0, min(144, 8 * col - 4)), max(0, min(128, 8 * ligne - 8))


def porte_poussee(monde, ident, pos, touche):
    """La porte que la croix `touche` pousse depuis `pos` : on sonde les deux pixels devant les pieds, dans l'ordre
    du moteur (le premier trouve gagne). Rend le dict de la porte, ou None."""
    x, y = pos
    sondes = {"right": [(12, 8), (12, 15)], "left": [(3, 8), (3, 15)], "up": [(4, 7), (11, 7)],
              "down": [(4, 16), (11, 16)]}[touche]
    for dx, dy in sondes:
        px, py = x + dx, y + dy
        if not (0 <= px < 160 and 0 <= py < 144):
            continue
        for q in monde.ecrans[ident].portes:
            if (q["col"], q["ligne"]) == (px // 8, py // 8) and q["vers"] in monde.ecrans:
                return q
    return None


def tuiles_attendues(zone):
    """Les octets de tuiles que la zone doit mettre en memoire video : 16 octets par tuile, deux plans de bits."""
    out = []
    for motif in zone.tuiles_video:
        for ligne in motif:
            bas = sum(((int(c) >> 0) & 1) << (7 - i) for i, c in enumerate(ligne))
            haut = sum(((int(c) >> 1) & 1) << (7 - i) for i, c in enumerate(ligne))
            out += [bas, haut]
    return out


def verifier_tuiles_de_la_zone(v, jeu, monde, e, nom):
    zone = monde.zones[e.zone]
    attendu = tuiles_attendues(zone)
    m = jeu.pb.memory
    obtenu = [m[0x8000 + k] for k in range(len(attendu))]
    v.verifier(f"{nom} : les {len(zone.tuiles_video)} tuiles de la zone « {zone.nom} » sont en memoire video",
               obtenu == attendu, True)


def verifier_arrivee(v, jeu, monde, ident, porte, nom):
    """Apres une entree par `porte` (dict de l'ecran de depart) : tout est celui de l'ecran d'arrivee."""
    e = monde.ecrans[ident]
    verifier_ecran(v, jeu, e, monde.zones, monde.persos, nom)        # numero ci-dessous ; grille, collision, tuiles
    v.verifier(f"{nom} : numero d'ecran", numero_ecran(jeu), e.numero)
    verifier_tuiles_de_la_zone(v, jeu, monde, e, nom)
    zone = monde.zones[e.zone]
    pal = dessins.couleurs_bg(monde.palettes, zone, e.accent)    # T58 : accent de l ecran ; palettes du decor de la zone (8 x 4 couleurs)
    attendu = []
    for p in pal:
        for c in p:
            r, g, b = c
            n = (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)
            attendu += [n & 255, n >> 8]
    v.verifier(f"{nom} : les palettes du decor sont celles de la zone « {zone.nom} »",
               lire(jeu, "wPalDecor", 64), attendu)
    v.verifier(f"{nom} : zone memorisee par le moteur", jeu.lire("wZoneTuiles"), jeu.lire("wEcranZone"))
    v.verifier(f"{nom} : le moteur connait la zone de l'ecran",
               jeu.lire("wEcranZone"), sorted(monde.zones).index(e.zone))
    # position : les pieds sur la case d'arrivee, regard vers le bas, pose immobile
    attendue = pos_sur_case(porte["vcol"], porte["vligne"])
    v.verifier(f"{nom} : le heros est sur la case d'arrivee {porte['vcol'], porte['vligne']} (pieds a la case pres)",
               jeu.position(), attendue)
    v.verifier(f"{nom} : il regarde vers le bas", jeu.lire("hDirection"), DIR_BAS)
    v.verifier(f"{nom} : il est libre (pas dans un mur)", monde.libre(ident, *jeu.position()), True)
    v.verifier(f"{nom} : la boucle repart (etat exploration)", jeu.lire("hEtat"), 0)
    oam = [(y, x) for (y, x, t, a) in lire_oam(jeu, 4, 36) if y != 0 or x != 0]
    v.verifier(f"{nom} : personnages = ceux de ce seul ecran", sorted(oam), oam_attendue(monde, ident))
    voisins = [0xFF if e.voisins[c][1] is None else monde.ecrans[e.voisins[c][1]].numero for c in cartes.COTES]
    v.verifier(f"{nom} : les 4 voisins", lire(jeu, "wVoisinNord", 4), voisins)


def pousser(jeu, touche):
    """Tient la croix jusqu'au debut de la transition, la relache, attend la fin.
    Rend (images avant le debut, mode de placement de la transition : wTrCote)."""
    jeu.pb.button_press(touche)
    n = 0
    while jeu.lire("hEtat") != ETAT_TRANSITION and n < 60:
        jeu.attendre(1)
        n += 1
    cote = jeu.lire("wTrCote")
    jeu.pb.button_release(touche)
    attendre_fin(jeu)
    return n, cote


def aller_a(v, jeu, monde, ident, but, nom):
    """Marche (touches reelles, chemin calcule sur la collision lue dans la console) jusqu'a la position `but`."""
    pas = chemin(monde, ident, coll_console(jeu), jeu.position(), lambda x, y: (x, y) == but)
    v.verifier(f"{nom} : un chemin a pied existe", pas is not None, True)
    marcher(jeu, pas)
    v.verifier(f"{nom} : le heros y est arrive", jeu.position(), but)


# ---------- le parcours complet ----------

def test_entrer_passer_au_bureau_revenir_ressortir(v):
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    b1, i1, i2 = monde.ecrans["BOURG-01"], monde.ecrans["INT-01"], monde.ecrans["INT-02"]
    v.verifier("les ecrans d'interieur existent, zone « interieur »",
               (i1.zone, i2.zone, i1.numero, i2.numero), ("interieur", "interieur", 112, 113))
    v.verifier("depart : BOURG-01, tuiles du bourg", (numero_ecran(jeu), jeu.lire("wEcranZone")), (0, 0))
    verifier_tuiles_de_la_zone(v, jeu, monde, b1, "depart")

    # 1. BOURG-01 > INT-01 : on pousse « haut » contre la porte de la brigade
    porte = porte_poussee(monde, "BOURG-01", (72, 64), "up")
    v.verifier("la porte poussee depuis le depart mene a l'accueil", porte["vers"], "INT-01")
    jeu.pb.button_press("up")
    jeu.attendre(70)                      # le heros marche jusqu'a la porte (14 pixels), la transition part, finit
    jeu.pb.button_release("up")
    jeu.attendre(2)
    v.verifier("en poussant seulement la croix : on est dans l'accueil", numero_ecran(jeu), i1.numero)
    jeu.fin()
    jeu = Jeu()
    jeu.attendre(180)
    n, cote = pousser(jeu, "up")
    jeu.attendre(2)
    v.verifier("la croix poussee contre la porte lance la transition, mode « par une porte »", cote, COTE_PORTE)
    verifier_arrivee(v, jeu, monde, "INT-01", porte, "BOURG-01 > INT-01")
    jeu.photo("T10-accueil-arrivee")

    # 2. on ne repart pas tout seul : sans toucher a rien, rien ne change
    jeu.attendre(40)
    v.verifier("INT-01 : sans toucher a rien, il reste la ou il est", (numero_ecran(jeu), jeu.position()),
               (i1.numero, pos_sur_case(porte["vcol"], porte["vligne"])))

    # 3. INT-01 > INT-02 : le heros marche jusqu'devant la porte du fond (colonne 14, ligne 4), pousse « haut »
    fond = next(q for q in i1.portes if q["vers"] == "INT-02")
    avant = pos_sur_case(fond["col"], fond["ligne"] + 1)
    aller_a(v, jeu, monde, "INT-01", avant, "INT-01 : devant la porte du fond")
    porte2 = porte_poussee(monde, "INT-01", jeu.position(), "up")
    v.verifier("la porte du fond mene au bureau", porte2["vers"], "INT-02")
    pousser(jeu, "up")
    jeu.attendre(2)
    verifier_arrivee(v, jeu, monde, "INT-02", porte2, "INT-01 > INT-02")
    jeu.photo("T10-bureau-arrivee")

    # 4. INT-02 > INT-01 : on repart par le bas ; on se retrouve devant la porte du fond, sans y rentrer
    retour = porte_poussee(monde, "INT-02", jeu.position(), "down")
    v.verifier("INT-02 : pousser « bas » depuis l'arrivee prend la porte de retour vers l'accueil",
               retour["vers"], "INT-01")
    jeu.pb.button_press("down")           # on garde la croix tenue : c'est le piege (repartir aussitot)
    vu = False
    for _ in range(80):
        jeu.attendre(1)
        if jeu.lire("hEtat") == ETAT_TRANSITION:
            vu = True
        if vu and jeu.lire("hEtat") == 0:
            break
    jeu.attendre(30)
    jeu.pb.button_release("down")
    jeu.attendre(2)
    x, y = jeu.position()
    v.verifier("INT-02 > INT-01, croix « bas » toujours tenue : on est dans l'accueil et on y reste (30 images)",
               (numero_ecran(jeu), jeu.lire("hEtat")), (i1.numero, 0))
    v.verifier("... le heros est parti vers le bas, loin de la porte du fond (pas reentre dans le bureau)",
               (x, y > pos_sur_case(retour["vcol"], retour["vligne"])[1]),
               (pos_sur_case(retour["vcol"], retour["vligne"])[0], True))
    jeu.photo("T10-accueil-retour")

    # 5. INT-01 > BOURG-01 : devant les paillassons, on pousse « bas » : on ressort DEVANT la porte, dehors
    sortie = next(q for q in i1.portes if q["vers"] == "BOURG-01")
    pied = pos_sur_case(sortie["col"], sortie["ligne"] - 1)
    aller_a(v, jeu, monde, "INT-01", pied, "INT-01 : devant les paillassons")
    sortie = porte_poussee(monde, "INT-01", jeu.position(), "down")
    v.verifier("les paillassons menent a la brigade", sortie["vers"], "BOURG-01")
    pousser(jeu, "down")
    jeu.attendre(2)
    verifier_arrivee(v, jeu, monde, "BOURG-01", sortie, "INT-01 > BOURG-01")
    verifier_tuiles_de_la_zone(v, jeu, monde, b1, "retour dehors : tuiles du bourg rechargees")
    jeu.photo("T10-brigade-sortie")
    ax, ay = jeu.position()
    # devant la porte : la porte (ligne 8) est juste au-dessus, la case d'arrivee (ligne 9) est libre
    v.verifier("dehors : le heros est devant la porte, sur la ligne 9, pas dans la porte",
               (ay + 8) // 8, sortie["vligne"])
    v.verifier("dehors : il n'est pas sur une case de porte",
               all((q["col"], q["ligne"]) not in [((ax + 4) // 8, (ay + 15) // 8), ((ax + 11) // 8, (ay + 15) // 8)]
                   for q in b1.portes), True)
    jeu.attendre(40)
    v.verifier("dehors, sans toucher a rien : il ne rentre pas tout seul",
               (numero_ecran(jeu), jeu.position()), (b1.numero, (ax, ay)))
    # ... et la porte marche encore : on repousse « haut », on entre de nouveau
    pousser(jeu, "up")
    jeu.attendre(2)
    v.verifier("on rentre de nouveau dans l'accueil en poussant « haut »", numero_ecran(jeu), i1.numero)
    jeu.fin()


def _aller_dans(jeu, monde, ident):
    """Met le jeu dans l'ecran `ident` par la vraie transition (LancerTransition, mode « par une porte », sur une
    case libre quelconque de cet ecran), comme le fait DetecterPorte."""
    from test_ecran import appeler
    coll = monde.coll[ident]
    col, lig = next((c, l) for l in range(18) for c in range(20) if not coll[l][c])
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")], m[jeu.adresse("wTrArrLigne")] = col, lig
    appeler(jeu, "LancerTransition", A=monde.ecrans[ident].numero, C=COTE_PORTE)
    jeu.attendre(2)
    attendre_fin(jeu)
    assert numero_ecran(jeu) == monde.ecrans[ident].numero, ident


def test_chaque_case_de_porte_mene_a_sa_case_d_arrivee(v):
    """Les cases de porte actives de tous les ecrans dessines. Pour chacune : le heros, pieds exactement
    sur la case devant elle, pousse la croix vers la porte et arrive, a la case pres, sur la case d'arrivee declaree.
    La case de devant est la case libre voisine de la porte (dessous pour une porte du mur du haut, dessus pour une
    sortie du bas). Tout vient des donnees."""
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    # TOUTES les portes actives de TOUS les ecrans dessines (la regle : chaque porte menant a un ecran dessine y arrive).
    # Ni liste d'ecrans ni nombre de portes ecrits ici : un ecran de plus, c'est des portes de plus a essayer.
    cas = [(i, q) for i in sorted(monde.ecrans) for q in monde.ecrans[i].portes if q["vers"] in monde.ecrans]
    v.verifier("il y a des portes actives a essayer", len(cas) > 0, True)
    faux, essais = [], 0
    for ident, q in cas:
        _aller_dans(jeu, monde, ident)
        coll = monde.coll[ident]
        dessous, dessus = (q["col"], q["ligne"] + 1), (q["col"], q["ligne"] - 1)
        if q["ligne"] + 1 < 18 and not coll[dessous[1]][dessous[0]]:
            dev, touche = dessous, "up"
        else:
            dev, touche = dessus, "down"
        x, y = pos_sur_case(*dev)
        m = jeu.pb.memory
        m[jeu.adresse("hJoueurX")], m[jeu.adresse("hJoueurY")] = x, y
        jeu.attendre(2)
        v.verifier(f"{ident} : la porte {q['col'], q['ligne']} est bien celle que la croix pousse depuis {dev}",
                   porte_poussee(monde, ident, (x, y), touche) is q, True)
        n, cote = pousser(jeu, touche)
        jeu.attendre(2)
        essais += 1
        ok = (cote == COTE_PORTE and numero_ecran(jeu) == monde.ecrans[q["vers"]].numero
              and jeu.position() == pos_sur_case(q["vcol"], q["vligne"])
              and monde.libre(q["vers"], *jeu.position()))
        if not ok:
            faux.append((ident, (q["col"], q["ligne"]), cote, numero_ecran(jeu), jeu.position()))
    v.verifier(f"{essais} portes essayees : chacune envoie le heros sur sa case d'arrivee, a la case pres", faux, [])
    v.verifier("toutes les portes actives ont ete essayees", essais, len(cas))
    jeu.fin()


# ---------- les portes inactives et la boite de dialogue ----------

def test_les_portes_vers_des_interieurs_pas_dessines_restent_des_murs(v):
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    etats = faire_l_anneau(Verif_muet(), jeu, monde)
    n = 0
    # Les ecrans visites par l'anneau (ceux dont on a un etat), et dont une porte mene a un ecran PAS dessine. Ni
    # liste d'ecrans ni nombre de portes ici : le jour ou un interieur est dessine, sa porte devient active (elle est
    # essayee dans le test d'au-dessus) et sort de celui-ci.
    attendues = 0
    for ident in sorted(i for i in etats if i in monde.ecrans):
        e = monde.ecrans[ident]
        inactives = [q for q in e.portes if q["vers"] not in monde.ecrans]
        attendues += len(inactives)
        for q in inactives:
            etats[ident].seek(0)
            jeu.pb.load_state(etats[ident])
            devant = pos_sur_case(q["col"], q["ligne"] + 1)
            pas = chemin(monde, ident, coll_console(jeu), jeu.position(), lambda x, y: (x, y) == devant)
            v.verifier(f"{ident} : un chemin a pied mene devant la porte {q['col'], q['ligne']}", pas is not None, True)
            marcher(jeu, pas)
            jeu.pb.button_press("up")
            vu = 0
            for _ in range(25):
                jeu.attendre(1)
                vu |= jeu.lire("hEtat")
            jeu.pb.button_release("up")
            n += 1
            v.verifier(f"{ident} : pousser contre la porte {q['col'], q['ligne']} (vers {q['vers']}) ne fait rien",
                       (vu, numero_ecran(jeu), jeu.position()), (0, e.numero, devant))
    v.verifier(f"{n} portes inactives essayees (toutes celles des donnees)", n, attendues)
    jeu.fin()


def test_la_boite_de_dialogue_bloque_les_portes(v):
    jeu = Jeu()
    jeu.attendre(180)
    jeu.pb.memory[jeu.adresse("hBoite")] = 1
    jeu.pb.button_press("up")
    vu = 0
    for _ in range(40):
        jeu.attendre(1)
        vu |= jeu.lire("hEtat")
    jeu.pb.button_release("up")
    v.verifier("boite ouverte : la croix contre la porte ne lance rien", (vu, numero_ecran(jeu)), (0, 0))
    jeu.fin()


# ---------- l'outil refuse les portes mal faites ----------

def _deux_ecrans(c):
    c.deuxieme_ecran()
    # la porte de B1 vers B2 et son retour : cases solides (colonne 9, ligne 8), arrivees devant (ligne 9)
    c.remplacer("perso habitant 3 10", "porte 9 8 vers BOURG-02 9 9\nperso habitant 3 10", "ecrans", "bourg-01.txt")


def test_l_outil_accepte_des_portes_qui_se_repondent(v):
    with Copie() as c:
        _deux_ecrans(c)
        c.remplacer("perso habitant 3 10", "porte 9 8 vers BOURG-01 9 9\nperso habitant 3 10", "ecrans", "bourg-02.txt")
        ecrans, *_ = c.charger()
        v.verifier("deux ecrans, deux portes qui se repondent : accepte", sorted(ecrans), ["BOURG-01", "BOURG-02"])


def test_l_outil_refuse_une_porte_sans_retour(v):
    with Copie() as c:
        _deux_ecrans(c)
        refus(v, "porte sans porte de retour", c, ["porte vers BOURG-02", "aucune porte de retour", "BOURG-01"])


def test_l_outil_refuse_un_retour_loin_de_la_porte(v):
    with Copie() as c:
        _deux_ecrans(c)
        c.remplacer("perso habitant 3 10", "porte 9 8 vers BOURG-01 2 15\nperso habitant 3 10", "ecrans", "bourg-02.txt")
        refus(v, "retour qui arrive loin de la porte", c, ["en ressortant", "devant elle", "2 cases au plus"])


def test_l_outil_refuse_une_porte_sur_une_case_libre(v):
    with Copie() as c:
        _deux_ecrans(c)
        c.remplacer("perso habitant 3 10", "porte 9 8 vers BOURG-01 9 9\nperso habitant 3 10", "ecrans", "bourg-02.txt")
        # la porte de B1 passe sur une case de chemin (libre) : on ne peut pas « pousser » contre elle
        c.remplacer("porte 9 8 vers BOURG-02 9 9", "porte 9 9 vers BOURG-02 9 9", "ecrans", "bourg-01.txt")
        refus(v, "porte sur une case libre", c, ["porte (colonne 9, ligne 9)", "SOLIDE"])


def test_l_outil_refuse_une_arrivee_sur_un_personnage(v):
    with Copie() as c:
        _deux_ecrans(c)
        c.remplacer("perso habitant 3 10", "porte 9 8 vers BOURG-01 3 10\nperso habitant 3 10", "ecrans", "bourg-02.txt")
        refus(v, "arrivee sur un personnage", c, ["un personnage occupe la case d'arrivée"])


def test_les_vraies_portes_passent_l_outil(v):
    """Les vraies donnees : toutes les portes vers un ecran qui existe ont leur retour, devant elles.

    On verifie des PROPRIETES, pas une liste figee : la liste des portes grandit a chaque batiment ajoute
    (le college en a apporte dix), et la figer faisait echouer ce test sans qu'aucun defaut n'existe
    (regle de CLAUDE.md : les tests lisent a la source, jamais en dur)."""
    ecrans, _, zones, persos = cartes.charger_ecrans(os.path.join(RACINE, "donnees"))
    v.verifier("aucun probleme de portes", cartes.valider_portes(ecrans, persos), [])
    actives = [(i, q["vers"]) for i, e in ecrans.items() for q in e.portes if q["vers"] in ecrans]
    v.verifier("il y a des portes actives", len(actives) > 0, True)
    # chaque porte a son retour : A -> B implique B -> A
    paires = set(actives)
    sans_retour = sorted(p for p in paires if (p[1], p[0]) not in paires)
    v.verifier("toute porte active a son retour", sans_retour, [])
    # deux cases par porte : le compte total est pair, et chaque couple apparait deux fois
    from collections import Counter
    compte = Counter(actives)
    pas_deux = sorted(p for p, n in compte.items() if n != 2)
    v.verifier("deux cases pour chaque porte", pas_deux, [])
    v.verifier("le compte total est coherent", len(actives), 2 * len(paires))
