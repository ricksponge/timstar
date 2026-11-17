"""T31 : la case `bas` (libre pour Rouxy seul) et le bouton A propre au chien.

Ce que le test regarde, dans l'emulateur avec les vraies touches :
  - sous la grille de BOURG-06 (colonne 8, ligne 13) un bloc `bas` : le gendarme, l'eleve et l'educatrice butent
    dessus, Rouxy passe ; les blocs solides voisins arretent Rouxy aussi ;
  - A devant une personne : un humain lance le script comme avant (ACTION_AUCUNE) ; Rouxy choisit « caresser »
    (gueule vide) ou « donner » (gueule pleine) ; A devant rien : « flairer » ou « poser », et rien ne demarre ;
  - la table de A pour Rouxy est celle du doc 23 (partie 2.4), lue dans la cartouche ;
  - l'outil : un bloc `bas` sans passage (cul-de-sac) ou sous un personnage est refuse, avec l'ecran et la case.
Les numeros (heros, actions, etats) sont lus a la source, jamais recopies.
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes, lire_symboles
from test_cartes import Copie, refus
from test_ecran import appeler, lire
from test_transition import poser

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402

_H = lire_constantes(os.path.join(RACINE, "src", "heros.asm"), r"(?:HEROS|CIBLE|ACTION)_[A-Z]+")
_E = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
DEFAUT = dessins.TYPES
ROUXY = _H["HEROS_ROUXY"]
HUMAINS = [_H["HEROS_GENDARME"], _H["HEROS_ELEVE"], _H["HEROS_EDUCATRICE"]]
TOUS = HUMAINS + [ROUXY]

# la case `bas` de BOURG-06 et la place d'ou on l'aborde par le haut : les pieds (x + 4 a x + 11, y + 8 a y + 15)
# couvrent la seule colonne 8 (x = 60) ; y = 80 : pieds dans la ligne 12, juste au-dessus de la ligne 13
COL_BAS, LIGNE_BAS = 8, 13
X_BAS, Y_AU_DESSUS = 8 * COL_BAS - 4, 8 * (LIGNE_BAS - 1) - 8


def ecrire(jeu, nom, valeur):
    jeu.pb.memory[jeu.adresse(nom)] = valeur


def aller_a(jeu, ident, ecrans):
    """Charge l'ecran `ident` (sans l'afficher : la collision et les personnages suffisent) et pose le heros."""
    res = appeler(jeu, "ChargerEcran", A=ecrans[ident].numero)
    assert not res["carry"], f"{ident} ne se charge pas"


def test_la_case_bas_laisse_passer_rouxy_seul(v):
    ecrans, _, _, persos = cartes.charger_ecrans(os.path.join(RACINE, "donnees"))
    v.verifier("le type `bas` est le cinquieme", DEFAUT["bas"], 4)
    v.verifier("l'outil la compte pleine pour un humain", cartes.collision(ecrans["BOURG-06"], persos)[LIGNE_BAS][COL_BAS], 1)
    for heros in TOUS:
        jeu = Jeu()
        jeu.attendre(180)
        aller_a(jeu, "BOURG-06", ecrans)
        v.verifier(f"heros {heros} : la case bas est dans la carte de collision",
                   lire(jeu, "wCollision", 360)[LIGNE_BAS * 20 + COL_BAS], DEFAUT["bas"])
        ecrire(jeu, "wHerosJoue", heros)
        poser(jeu, X_BAS, Y_AU_DESSUS)
        jeu.tenir("down", 24)
        x, y = jeu.position()
        if heros == ROUXY:
            v.verifier("Rouxy traverse la case bas (pieds sous la grille)", (x, y > Y_AU_DESSUS + 16), (X_BAS, True))
        else:
            v.verifier(f"heros {heros} bute sur la case bas", (x, y), (X_BAS, Y_AU_DESSUS))
        # a gauche de la case bas, la grille est un bloc solide : Rouxy ne la traverse pas
        poser(jeu, X_BAS - 8, Y_AU_DESSUS)
        jeu.tenir("down", 24)
        v.verifier(f"heros {heros} bute sur la grille pleine voisine", jeu.position(), (X_BAS - 8, Y_AU_DESSUS))
        jeu.fin()


def devant_l_habitant(jeu):
    """BOURG-01 : on marche comme dans test_marche jusqu'a l'habitant, le regard vers lui."""
    jeu.attendre(180)
    jeu.fermer_les_portes()
    jeu.pb.memory[jeu.adresse("wVoisinNord")] = 0xFF
    jeu.pb.memory[jeu.adresse("wVoisinEst")] = 0xFF
    jeu.tenir("up", 60)
    jeu.tenir("down", 10)
    jeu.tenir("left", 200)
    assert jeu.position() == (36, 74), f"le heros n'est pas contre l'habitant : {jeu.position()}"


def appuyer_sur_a(jeu):
    jeu.pb.button_press("a")
    jeu.attendre(2)
    jeu.pb.button_release("a")
    jeu.attendre(2)


def test_a_devant_une_personne_selon_le_heros(v):
    for heros, gueule, action in [(HUMAINS[0], 0, "ACTION_AUCUNE"), (HUMAINS[1], 0, "ACTION_AUCUNE"),
                                  (HUMAINS[2], 0, "ACTION_AUCUNE"), (ROUXY, 0, "ACTION_CARESSER"),
                                  (ROUXY, 1, "ACTION_DONNER")]:
        jeu = Jeu()
        devant_l_habitant(jeu)
        ecrire(jeu, "wHerosJoue", heros)
        ecrire(jeu, "wHerosGueule", gueule)
        jeu.attendre(2)
        v.verifier(f"heros {heros}, gueule {gueule} : l'action choisie devant la personne",
                   jeu.lire("wHerosAction"), _H[action])
        appuyer_sur_a(jeu)
        v.verifier(f"heros {heros}, gueule {gueule} : la personne repond (son script demarre)",
                   jeu.lire("hEtat"), _E["ETAT_SCRIPT"])
        jeu.fin()


def test_a_devant_rien_selon_la_gueule(v):
    for gueule, action in [(0, "ACTION_FLAIRER"), (1, "ACTION_POSER")]:
        jeu = Jeu()
        jeu.attendre(180)
        jeu.fermer_les_portes()
        poser(jeu, 100, 100)                      # la route, loin de tout habitant
        ecrire(jeu, "wHerosJoue", ROUXY)
        ecrire(jeu, "wHerosGueule", gueule)
        jeu.attendre(2)
        v.verifier(f"Rouxy, gueule {gueule}, devant rien : {action}", jeu.lire("wHerosAction"), _H[action])
        appuyer_sur_a(jeu)
        v.verifier("rien ne demarre (pas d'effet avant les tickets suivants)", jeu.lire("hEtat"), _E["ETAT_EXPLORATION"])
        jeu.fin()
    jeu = Jeu()
    jeu.attendre(180)
    poser(jeu, 100, 100)
    jeu.attendre(2)
    v.verifier("un humain devant rien : ACTION_AUCUNE", jeu.lire("wHerosAction"), _H["ACTION_AUCUNE"])
    jeu.fin()


def test_la_table_de_a_pour_rouxy_est_celle_du_doc_23(v):
    """Doc 23, partie 2.4 : [cible][gueule vide, gueule pleine]. Lue dans la cartouche, pas dans le code."""
    sym = lire_symboles()
    banque, adresse = sym["TableActionsRouxy"]
    v.verifier("la table est en banque 0", banque, 0)
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        f.seek(adresse)
        octets = list(f.read(2 * _H["CIBLE_NB"]))
    A, C = (lambda n: _H["ACTION_" + n]), (lambda n: _H["CIBLE_" + n])
    attendu = {C("PERSONNE"): (A("CARESSER"), A("DONNER")),     # personne, gueule vide / pleine
               C("ANIMAL"): (A("ABOYER"), A("ABOYER")),         # un animal : aboyer doucement
               C("PORTE"): (A("ABOYER"), A("ABOYER")),          # une porte fermee : aboyer doucement
               C("OBJET"): (A("PRENDRE"), A("PRENDRE")),        # un objet : le prendre (un 2e pose le 1er)
               C("ODEUR"): (A("RENIFLER"), A("RENIFLER")),      # une source d'odeur : renifler
               C("TERRE"): (A("CREUSER"), A("CREUSER")),        # de la terre meuble : creuser
               C("RIEN"): (A("FLAIRER"), A("POSER"))}           # rien : flairer, ou poser si la gueule est pleine
    obtenu = {c: (octets[2 * c], octets[2 * c + 1]) for c in range(_H["CIBLE_NB"])}
    v.verifier("les 7 cibles, gueule vide et pleine", obtenu, attendu)
    v.verifier("aucune action hors de la liste", all(o < _H["ACTION_NB"] for o in octets), True)


def test_l_outil_refuse_une_case_bas_sans_passage(v):
    """Une case `bas` doit se traverser (case libre de chaque cote sur un axe) et ne porte aucun personnage."""
    with Copie(vraies=True) as c:
        c.charger()
        v.verifier("la vraie case bas (BOURG-06) est acceptee", True, True)
    # cul-de-sac : on bouche la case sous la case bas (colonne 8, ligne 14), il ne reste que le haut
    with Copie(vraies=True) as c:
        c.remplacer("5.()cBB..BBB.().b::5", "5.()cBB.BBBB.().b::5", "ecrans", "bourg-06.txt")
        msg = refus(v, "case bas sans passage", c, ["BOURG-06", "case « bas » sans passage",
                                                    f"colonne {COL_BAS}, ligne {LIGNE_BAS}"])
        v.verifier("le message cite le fichier", "bourg-06.txt" in (msg or ""), True)
    # un habitant pose sur la case bas : refuse comme sur une case solide
    with Copie(vraies=True) as c:
        t = c.lire("ecrans", "bourg-06.txt")
        c.ecrire(t.replace("\nfin\n", "\nfin\n", 1) + f"\nperso habitant {COL_BAS} {LIGNE_BAS}\n", "ecrans", "bourg-06.txt")
        refus(v, "personnage sur une case bas", c, ["bourg-06.txt", "case bas", "colonne 8, ligne 13"])
