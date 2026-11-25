"""T72 : les quatre heros commencent (et reviennent) chacun a SA place.

T80 : un seul personnage jouable. Timothee commence par titre + Start, SANS ecran de choix (test_start_mene_droit_...). Les trois
autres ne se choisissent plus que si l'on rallume l'ecran (wChMontrer = 1, tc.ouvrir_choix) : le code reste pour les scenes d'empathie.
On joue avec les VRAIES touches : titre (Start), choix (croix, A, « Oui »). On lit ensuite OU l'on arrive :
  - Maximilien devant la brigade (BOURG-01) ;
  - Timothee dans sa chambre : chez maman (INT-10) par defaut, chez papa (INT-11) quand le drapeau propre maison_papa est leve ;
  - Rouxy dans son panier (INT-09) ;
  - Emilie : PROVISOIRE (ticket du Service, SRV-01) la ville, devant chez elle (MOU-02).
La case de depart est libre (EstLibre), le heros ne bouge pas tout seul, et le meme endroit sert de POINT DE RETOUR
(ChangerHeros vers un personnage jamais joue, ou dont l'endroit garde est inaccessible). Une capture par heros est
copiee dans docs/captures/ (regardee par l'auteur du ticket).
Les numeros d'ecran, de heros, d'etat, de phase et de drapeau sont LUS dans les sources, jamais recopies.
"""
import os
import shutil

from outils import Jeu, RACINE, lire_constantes, intro_attend, jusqu_a_l_exploration
import test_choix_heros as tc
import test_changement as tch
import test_drapeaux as td
import test_missions as tm
from test_ecran import appeler
from test_sauvegarde import bloc_perso, bloc_vide, copie, bloc_commun, deux_copies, SV

SRC = os.path.join(RACINE, "src")
CAPTURES = os.path.join(RACINE, "docs", "captures")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
GENDARME, ELEVE, EDUCATRICE, ROUXY = (HEROS[n] for n in ("HEROS_GENDARME", "HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY"))
DIR = lire_constantes(os.path.join(SRC, "materiel.inc"), r"DIR_[A-Z]+|X_MAX|Y_MAX")
ETAT = tc.ETAT
DR = td.DR

# ou chacun doit arriver : (ecran, colonne, ligne des pieds). Les ecrans sont lus dans build/donnees/ecrans.inc.
OU = {
    GENDARME: ("BOURG_01", None, None, "maximilien"),
    ELEVE: ("INT_10", 6, 7, "timothee-chez-maman"),
    EDUCATRICE: ("MOU_02", 5, 9, "emilie"),
    ROUXY: ("INT_09", 16, 5, "rouxy"),
}
PLACE_CHOIX = {ELEVE: [], EDUCATRICE: ["right"], GENDARME: ["down"], ROUXY: ["down", "right"]}   # depuis la place 0 (Timothee)


def case(col, ligne):
    """La position (x, y) du heros dont les pieds sont sur la case (col, ligne) : comme une arrivee par une porte."""
    return 8 * col - 4, 8 * ligne - 8


def lire_pos(j):
    return j.lire("wEcranNum"), j.lire("hJoueurX"), j.lire("hJoueurY"), j.lire("hDirection")


def libre(j, x, y):
    """La place est-elle libre dans l'ecran charge ? (lecture seule : EstLibre rend Z quand c'est libre)"""
    return not appeler(j, "EstLibre", B=x, C=y)["nz"]


def commencer_direct():
    """T80 : du titre au premier ecran de jeu, sans sauvegarde : Start, et rien d'autre (Timothee, le seul personnage jouable)."""
    j = Jeu(depart="titre")
    tc.jusqu_a_l_ecran_titre(j, _Echec())
    j.tenir("start", 3)
    assert jusqu_a_l_exploration(j) is not None, "le jeu ne commence pas"       # INTRO-MUSIQUE : l'intro est sautee avec B
    j.attendre(20)
    return j


def commencer(heros, nom_capture):
    """Du titre au premier ecran de jeu avec ce personnage, sans sauvegarde. Timothee : Start seul (T80). Les autres : l'ecran
    de choix est rallume (wChMontrer = 1 dans ouvrir_choix) ; touches, confirmation « Oui »."""
    if heros == ELEVE:
        return commencer_direct()
    j = tc.ouvrir_choix()
    for touche in PLACE_CHOIX[heros]:
        j.tenir(touche, 3)
    j.tenir("a", 3)
    j.tenir("a", 3)                     # « C'est parti ? Oui »
    assert tc.attendre_etat(j, ETAT["ETAT_EXPLORATION"], "l'exploration commence", _Echec()), "le jeu ne commence pas"
    j.attendre(20)
    return j


class _Echec:
    def verifier(self, nom, obtenu, attendu):
        assert obtenu == attendu, nom


def attendu(heros):
    ecran, col, ligne, _ = OU[heros]
    num = tm.numero_ecran(ecran)
    if col is None:
        return num, tch.SAUVE["DEPART_X"], tch.SAUVE["DEPART_Y"], DIR["DIR_BAS"]
    x, y = case(col, ligne)
    return num, x, y, DIR["DIR_BAS"]


def copier_capture(j, nom):
    chemin = j.photo(nom)
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(chemin, os.path.join(CAPTURES, f"{nom}.png"))


def un_heros(v, heros):
    nom = OU[heros][3]
    j = commencer(heros, nom)
    v.verifier(f"{nom} : le heros joue est le bon", j.lire("wHerosJoue"), heros)
    v.verifier(f"{nom} : ecran, X, Y, regard du depart", lire_pos(j), attendu(heros))
    _, x, y, _ = lire_pos(j)
    v.verifier(f"{nom} : la case de depart est libre", libre(j, x, y), True)
    v.verifier(f"{nom} : l'exploration tourne", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    copier_capture(j, f"T72-depart-{nom}")
    j.fin()


def test_maximilien_commence_devant_la_brigade(v):
    un_heros(v, GENDARME)


def test_timothee_commence_dans_sa_chambre(v):
    un_heros(v, ELEVE)


def test_emilie_commence_dans_la_ville(v):
    un_heros(v, EDUCATRICE)


def test_rouxy_commence_dans_son_panier(v):
    un_heros(v, ROUXY)


# ------------------------------------------------------------------ le point de retour
def ram_avec(eleve_bloc):
    """Une sauvegarde ou Maximilien est le dernier joue, et Timothee a ce bloc."""
    blocs = [bloc_perso(0, 72, 78, 0), eleve_bloc, bloc_vide(), bloc_vide()]
    # l'ordre des blocs est celui des HEROS_ : gendarme, eleve, educatrice, rouxy
    return deux_copies(copie(bloc_commun(dernier=GENDARME), blocs))


def motif_papa(leve):
    """Le drapeau propre maison_papa leve (ou non) dans un bloc de Timothee."""
    k = DR["DR_MAISON_PAPA"] - 128
    octets = [0] * 32
    if leve:
        octets[k // 8] = 1 << (k % 8)
    return {SV["SVP_DRAPEAUX"]: octets}


def retour_de_timothee(v, leve, ecran_attendu, quoi):
    """Maximilien joue ; on passe a Timothee (jamais joue) : le drapeau de SON bloc dit chez qui il dort."""
    bloc = bloc_perso(0, 72, 78, 0, etat=SV["SVP_JAMAIS"], motif=motif_papa(leve))
    j = Jeu(ram=ram_avec(bloc))
    j.attendre(10)
    tch.changer_vers(j, ELEVE)              # les vraies touches : carnet, page Personnages, Changer, Timothee, Oui
    col, ligne = 6, 7
    v.verifier(f"{quoi} : ecran, X, Y, regard", lire_pos(j), (tm.numero_ecran(ecran_attendu), *case(col, ligne), DIR["DIR_BAS"]))
    v.verifier(f"{quoi} : c'est bien un retour au point de depart", j.lire("wChgRetour"), 1)
    j.fin()


def test_timothee_revient_dans_sa_chambre_chez_maman(v):
    retour_de_timothee(v, False, "INT_10", "chez maman")


def test_timothee_revient_dans_sa_chambre_chez_papa(v):
    retour_de_timothee(v, True, "INT_11", "chez papa")
    # la capture de la chambre de chez papa
    bloc = bloc_perso(0, 72, 78, 0, etat=SV["SVP_JAMAIS"], motif=motif_papa(True))
    j = Jeu(ram=ram_avec(bloc))
    j.attendre(10)
    tch.changer_vers(j, ELEVE)
    _, x, y, _ = lire_pos(j)
    v.verifier("chez papa : la case de depart est libre", libre(j, x, y), True)
    copier_capture(j, "T72-depart-timothee-chez-papa")
    j.fin()


def test_les_autres_reviennent_chacun_a_sa_place(v):
    """Rouxy et Emilie, jamais jouees, passent par « Changer » du carnet : leur point de retour est le meme que leur depart."""
    for heros in (ROUXY, EDUCATRICE, GENDARME):
        j = Jeu(ram=ram_avec(bloc_perso(0, 72, 78, 0)))
        j.attendre(10)
        if heros == GENDARME:
            tch.changer_vers(j, ELEVE)                  # d'abord ailleurs, pour que le retour au gendarme change quelque chose
        tch.changer_vers(j, heros)
        v.verifier(f"{OU[heros][3]} : ecran, X, Y, regard du retour", lire_pos(j), attendu(heros))
        j.fin()


# ------------------------------------------------------------------ T80 : titre, Start, la chambre
def test_start_mene_droit_a_la_chambre_sans_ecran_de_choix(v):
    """De l'allumage : titre, Start, la chambre de Timothee. L'ecran « Qui veux-tu etre ? » n'est jamais montre."""
    j = Jeu(depart="titre")
    tc.jusqu_a_l_ecran_titre(j, _Echec())
    j.tenir("start", 3)
    vues = set()
    for _ in range(tc.LIMITE * 3):
        if intro_attend(j):
            j.tenir("b", 3)                     # INTRO-MUSIQUE : une partie neuve passe par l'intro ; B la saute
        else:
            j.attendre(1)
        if j.lire("hEtat") == ETAT["ETAT_CHOIX"]:
            vues.add(j.lire("wChPhase"))
        if j.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
    v.verifier("on arrive en exploration", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    montre = {tc.CH["CH_ENTREE"], tc.CH["CH_CHOIX"], tc.CH["CH_CONFIRME"]}
    v.verifier("l'ecran de choix n'est jamais dessine (aucune de ses phases visibles)", vues & montre, set())
    v.verifier("une partie neuve passe par l'intro (CH_INTRO vue)", tc.CH["CH_INTRO"] in vues, True)
    j.attendre(30)
    v.verifier("c'est Timothee", j.lire("wHerosJoue"), ELEVE)
    v.verifier("dans sa chambre, a sa place", lire_pos(j), attendu(ELEVE))
    v.verifier("le heros n'est pas pose sur une case bloquee", libre(j, lire_pos(j)[1], lire_pos(j)[2]), True)
    copier_capture(j, "T80-titre-start-chambre")
    j.fin()


def _ram_eleve(dernier):
    """Une sauvegarde d'AVANT T80 : Timothee a une aventure (episodes termines, coffres) et `dernier` est le dernier joue."""
    ram = tch.ram_de_depart()
    tch.ecrire_bloc(ram, ELEVE, ecran=tm.numero_ecran("INT_10"), x=case(8, 6)[0], y=case(8, 6)[1], regard=DIR["DIR_GAUCHE"],
                    episodes=(0x21, 0, 0, 0), coffres=6)
    for c in (tch.COPIE_A, tch.COPIE_B):
        ram[c + SV["SVC_DERNIER"]] = dernier
        n = SV["SVC_SOMME"]
        somme = sum(ram[c:c + n]) & 0xFFFF
        ram[c + n], ram[c + n + 1] = somme & 0xFF, somme >> 8
    return bytes(ram)


def test_une_sauvegarde_d_avant_se_relit_sans_l_ecran_de_choix(v):
    """Le travail de ChLancer (relire l'episode, les coffres, la place) continue sans l'ecran : on lit l'etat apres Start,
    que le dernier joue soit Timothee ou Maximilien (ancienne sauvegarde)."""
    for dernier, quoi in ((ELEVE, "dernier joue = Timothee"), (GENDARME, "dernier joue = Maximilien")):
        j = Jeu(depart="titre", ram=_ram_eleve(dernier))
        tc.jusqu_a_l_ecran_titre(j, _Echec())
        j.tenir("start", 3)
        assert tc.attendre_etat(j, ETAT["ETAT_EXPLORATION"], "l'exploration reprend", _Echec()), "le jeu ne reprend pas"
        j.attendre(20)
        v.verifier(f"{quoi} : c'est Timothee qui joue", j.lire("wHerosJoue"), ELEVE)
        v.verifier(f"{quoi} : il est la ou il etait (ecran, X, Y, regard)", lire_pos(j),
                   (tm.numero_ecran("INT_10"), *case(8, 6), DIR["DIR_GAUCHE"]))
        v.verifier(f"{quoi} : ses episodes termines sont relus", tch.lu(j, "wEpisodesTermines", 0), 0x21)
        v.verifier(f"{quoi} : ses coffres sont relus", tch.lu(j, "wCollCoffres", ELEVE), 6)
        # garder la partie ne doit pas ecraser ce qui est dans la cartouche
        appeler(j, "SauverPartie")
        ram = j.eteindre()
        b = tch.COPIE_A + SV["SVC_TAILLE"] + ELEVE * SV["SVP_TAILLE"]
        v.verifier(f"{quoi} : la cartouche garde ses coffres apres Garder", ram[b + SV["SVP_COFFRES"]], 6)
        v.verifier(f"{quoi} : et le dernier joue est Timothee", ram[tch.COPIE_A + SV["SVC_DERNIER"]], ELEVE)
