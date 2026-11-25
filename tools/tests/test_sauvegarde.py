"""T21 puis T27 : la sauvegarde par blocs (src/sauvegarde.asm, src/sauvegarde.inc).

On joue pour de vrai (touche SELECT, reponse Oui, « Partie gardee. »), on eteint la console en recuperant
le contenu de sa memoire de sauvegarde (comme le fichier .ram d'une cartouche a pile), on la rallume avec ce
contenu et on regarde ce que le jeu reprend. On verifie aussi :
  - le FORMAT exact des deux copies : un bloc COMMUN puis les QUATRE blocs de personnage, chacun avec sa
    propre somme de controle (T27) ;
  - qu'un bloc ecrit a la main est relu PUIS REECRIT a l'identique, octet pour octet, champs des autres
    chantiers compris (le jeu ne doit effacer le champ de personne) ;
  - que les quatre blocs de personnage sont INDEPENDANTS : sauver n'ecrit que le bloc commun et le bloc du
    personnage joue ; on reprend le personnage que designe SVC_DERNIER ;
  - qu'une sauvegarde de l'ANCIEN format (T21, version 1) n'est plus relue ;
  - une copie abimee (donnee, somme, signature, version) : la deuxieme est prise ; deux copies abimees, ou
    une copie dont la somme est juste mais dont le contenu est absurde (ecran inexistant, position hors ecran,
    etat de bloc impossible) : partie neuve, sans plantage ;
  - une memoire de sauvegarde vide, pleine de $FF ou de hasard, et une memoire de travail pleine de hasard au
    demarrage (comme sur une vraie console) : partie neuve ;
  - la memoire de sauvegarde reste FERMEE en dehors des deux routines Ouvrir / Fermer (qui s'appellent par paires) ;
  - « Non » ne sauve rien.
Le calcul « attendu » (places des champs, sommes) est refait ici en Python a partir des SEULES constantes de
src/sauvegarde.inc, lues avec lire_constantes : aucun numero d'octet n'est recopie en dur.
"""
import os
import random

import numpy as np

from outils import RACINE, Jeu, ecrans_libres, lire_constantes
from test_ecran import appeler, lire
from test_transition import Monde, chemin, coll_console, marcher, sortir, X_MAX, Y_MAX

# ---------- les numeros, lus a la source ----------
_INC = os.path.join(RACINE, "src", "sauvegarde.inc")
SV = lire_constantes(_INC, r"SVC_[A-Z_]+|SVP_[A-Z_]+|SAUVE_[A-Z_]+")
_MAT = os.path.join(RACINE, "src", "materiel.inc")
_D = lire_constantes(_MAT, r"DIR_BAS|DIR_DROITE|ETAT_EXPLORATION")
DIR_BAS, DIR_DROITE = _D["DIR_BAS"], _D["DIR_DROITE"]
ETAT_EXPLORATION = _D["ETAT_EXPLORATION"]
MISSION = lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_]+")["M_PANNEAU_ECOLE"]


ECRAN_LIBRE, ECRAN_LIBRE_HORS_TABLE = ecrans_libres()   # numeros sans ecran, lus dans ecrans.inc
AUCUNE = 0xFF       # MISSION_AUCUNE (src/script.inc)
MISSIONS_MAX = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
EPISODE_AUCUN = lire_constantes(os.path.join(RACINE, "src", "episode.asm"), r"EPISODE_AUCUN")["EPISODE_AUCUN"]

TAILLE = SV["SAUVE_TAILLE"]
T_COMMUN, T_PERSO = SV["SVC_TAILLE"], SV["SVP_TAILLE"]
NB_PERSOS = SV["SVP_NB_PERSONNAGES"]
VERSION = SV["SAUVE_VERSION"]
# la place des deux copies dans les 8 Ko de la memoire de la cartouche ($A000-$BFFF)
COPIE_A = SV["SAUVE_COPIE_A"] & 0x1FFF
COPIE_B = SV["SAUVE_COPIE_B"] & 0x1FFF

_E = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"E_BOURG_01|E_BOURG_02")
E_BOURG_01, E_BOURG_02 = _E["E_BOURG_01"], _E["E_BOURG_02"]
DEPART = (72, 78)
# les drapeaux et les points du test : un motif different pour chaque octet (un decalage se verrait)
DRAPEAUX = [(37 * i + 5) & 0xFF for i in range(SV["SVC_DRAPEAUX_NB"])]
POINTS = 3


# ---------- le format, refait ici ----------

def _graine_depart():
    import re
    src = open(os.path.join(RACINE, "src", "hasard.asm"), encoding="utf-8").read()
    return int(re.search(r"DEF GRAINE_DEPART\s+EQU \$([0-9A-Fa-f]+)", src).group(1), 16)


def _somme(bloc, place):
    """La somme de controle (16 bits) des octets qui precedent `place`, rangee en `place`."""
    s = sum(bloc[:place]) & 0xFFFF
    bloc[place], bloc[place + 1] = s & 0xFF, s >> 8
    return bloc


def bloc_commun(dernier=0, drapeaux=(0,) * 32, version=VERSION, motif=None):
    """Le bloc commun attendu. `motif` : {place: octets} pour les champs des autres chantiers."""
    b = bytearray(T_COMMUN)
    motif = dict(motif or {})
    motif.setdefault(SV["SVC_GRAINE"], [_graine_depart() & 0xFF, _graine_depart() >> 8])   # T28 : la graine est sauvee
    for place, octets in motif.items():
        b[place:place + len(octets)] = bytes(octets)
    b[SV["SVC_SIGNATURE"]:SV["SVC_SIGNATURE"] + 4] = b"BRIG"
    b[SV["SVC_VERSION"]] = version
    b[SV["SVC_DERNIER"]] = dernier
    b[SV["SVC_DRAPEAUX"]:SV["SVC_DRAPEAUX"] + len(drapeaux)] = bytes(drapeaux)
    return bytes(_somme(b, SV["SVC_SOMME"]))


def bloc_perso(ecran, x, y, regard, points=0, mission=0, etape=0, notes=0,
               etat=None, motif=None):
    """Le bloc d'un personnage. `mission` = 0 pour « aucune », sinon le numero + 1."""
    b = bytearray(T_PERSO)
    b[SV["SVP_EPISODE_NUM"]] = EPISODE_AUCUN          # T66 : SauverPartie range elle-meme « aucun episode » ($FF), pas 0
    for place, octets in (motif or {}).items():
        b[place:place + len(octets)] = bytes(octets)
    b[SV["SVP_ETAT"]] = SV["SVP_EN_COURS"] if etat is None else etat
    b[SV["SVP_ECRAN"]], b[SV["SVP_X"]], b[SV["SVP_Y"]], b[SV["SVP_REGARD"]] = ecran, x, y, regard
    b[SV["SVP_MISSION"]], b[SV["SVP_ETAPE"]] = mission, etape
    b[SV["SVP_POINTS"]], b[SV["SVP_NOTES"]] = points, notes
    if 0 < mission <= MISSIONS_MAX and 1 <= etape <= 8 and not b[SV["SVP_ETAPES"] + mission - 1]:   # (une mission absurde reste absurde)
        b[SV["SVP_ETAPES"] + mission - 1] = etape       # T66 : la mission en cours est aussi dans la table des etapes
    return bytes(_somme(b, SV["SVP_SOMME"]))


def sans_temps(octets):
    """T66 : le temps de jeu compte tout seul (une seconde toutes les 60 images) : on ne peut pas le comparer octet pour octet.
    Rend ces octets (le bloc commun suivi de zero a quatre blocs de personnage) avec les deux temps remis a zero et les
    sommes refaites. Pour un bloc de personnage seul : sans_temps_perso."""
    b = bytearray(octets)
    b[SV["SVC_TEMPS"]:SV["SVC_TEMPS"] + 4] = bytes(4)
    b[:T_COMMUN] = _somme(b[:T_COMMUN], SV["SVC_SOMME"])
    for k in range((len(b) - T_COMMUN) // T_PERSO):
        d = T_COMMUN + k * T_PERSO
        b[d:d + T_PERSO] = sans_temps_perso(b[d:d + T_PERSO])
    return bytes(b)


def sans_temps_perso(bloc):
    b = bytearray(bloc)
    b[SV["SVP_TEMPS"]:SV["SVP_TEMPS"] + 3] = bytes(3)
    return bytes(_somme(b, SV["SVP_SOMME"]))


def temps_lus(ram, copie_debut, num=0):
    """(temps total, temps du personnage num) en secondes, lus dans une copie."""
    c = copie_debut + SV["SVC_TEMPS"]
    p = copie_debut + T_COMMUN + num * T_PERSO + SV["SVP_TEMPS"]
    return int.from_bytes(ram[c:c + 4], "little"), int.from_bytes(ram[p:p + 3], "little")


def bloc_vide():
    """Un personnage jamais joue : tout a zero, somme juste (c'est SVP_ETAT qui dit « jamais »)."""
    return bytes(_somme(bytearray(T_PERSO), SV["SVP_SOMME"]))


def copie(commun, persos):
    """Une copie complete : le bloc commun puis les quatre blocs de personnage."""
    assert len(persos) == NB_PERSOS
    c = bytes(commun) + b"".join(persos)
    assert len(c) == TAILLE, f"une copie fait {TAILLE} octets, pas {len(c)}"
    return c


def lieux_notes(*ecrans, base=None):
    """T41 : les 16 octets de SVC_LIEUX quand ces ecrans ont ete charges (ChargerEcran note chaque arrivee : bit n = ecran n)."""
    o = list(base or [0] * 16)
    for n in ecrans:
        o[n // 8] |= 1 << (n % 8)
    return o


def copie_simple(ecran, x, y, regard, points=0, drapeaux=(0,) * 32, dernier=0, version=VERSION, lieux=(), **kw):
    """Une copie ou seul le personnage `dernier` a une aventure ; les trois autres n'ont jamais ete joues.
    `lieux` : les ecrans charges pendant la partie (T41 : ils sont notes dans SVC_LIEUX)."""
    persos = [bloc_vide()] * NB_PERSOS
    persos[dernier] = bloc_perso(ecran, x, y, regard, points=points, **kw)
    motif = {SV["SVC_LIEUX"]: lieux_notes(*lieux)} if lieux else None
    return copie(bloc_commun(dernier=dernier, drapeaux=drapeaux, version=version, motif=motif), persos)


def deux_copies(c):
    """Une memoire de sauvegarde de 8 Ko avec cette copie en A et en B (le reste a $FF, cartouche neuve)."""
    ram = bytearray([0xFF] * 8192)
    ram[COPIE_A:COPIE_A + TAILLE] = c
    ram[COPIE_B:COPIE_B + TAILLE] = c
    return bytes(ram)


def place_commun(champ):
    return SV["SVC_" + champ]


def place_perso(num, champ):
    return T_COMMUN + num * T_PERSO + SV["SVP_" + champ]


def abimer(ram, copie_debut, place, valeur=None):
    """Change un octet d'une copie (copie_debut = COPIE_A ou COPIE_B)."""
    r = bytearray(ram)
    i = copie_debut + place
    r[i] = (r[i] ^ 0x55) if valeur is None else valeur
    return bytes(r)


def bloc_lu(ram, copie_debut, num):
    """Le bloc du personnage `num` tel qu'il est dans la memoire de sauvegarde."""
    i = copie_debut + T_COMMUN + num * T_PERSO
    return ram[i:i + T_PERSO]


# ---------- la console ----------

class Console(Jeu):
    """Un jeu dont on compte les ouvertures et fermetures de la memoire de sauvegarde."""

    def __init__(self, ram=None, hasard_memoire=None):
        super().__init__(ram=ram)
        self.ouvertures = 0
        self.fermetures = 0
        self.lu_ouvert = None        # ce qu'on voit au debut de la copie A au moment de fermer (donc ouverte)
        self.pb.hook_register(*self.symboles["OuvrirSauvegarde"], self._ouvre, None)
        self.pb.hook_register(*self.symboles["FermerSauvegarde"], self._ferme, None)
        if hasard_memoire is not None:
            self.pb.hook_register(0, 0x0150, self._remplir, hasard_memoire)   # tout debut du jeu (Demarrage)

    def _ouvre(self, _):
        self.ouvertures += 1

    def _ferme(self, _):
        self.fermetures += 1
        self.lu_ouvert = [self.pb.memory[SV["SAUVE_COPIE_A"] + i] for i in range(4)]

    def _remplir(self, graine):
        """Comme sur une vraie console : la memoire de travail et la memoire rapide ne sont pas a zero."""
        g = random.Random(graine)
        for a in range(0xC000, 0xE000):
            self.pb.memory[a] = g.randrange(256)
        for a in range(0xFF80, 0xFFFC):         # pas la pile ($FFFC-$FFFE) : le jeu vient de la regler
            self.pb.memory[a] = g.randrange(256)

    def demarrer(self):
        self.attendre(200)          # le demarrage de la console couleur dure plus d'une seconde

    def compter_a_partir_d_ici(self):
        """Remet les compteurs a zero (la lecture du demarrage est deja comptee)."""
        self.ouvertures = self.fermetures = 0

    def fermee(self):
        """La memoire de sauvegarde est fermee : la console rend $FF quand on la lit."""
        return (self.pb.memory[SV["SAUVE_COPIE_A"]] == 0xFF
                and self.pb.memory[SV["SAUVE_COPIE_B"]] == 0xFF)

    def etat(self):
        return {
            "ecran": self.lire("wEcranNum"),
            "pos": self.position(),
            "dir": self.lire("hDirection"),
            "points": self.lire("wPointsMission"),
            "drapeaux": lire(self, "wDrapeaux", SV["SVC_DRAPEAUX_NB"]),
            "etat": self.lire("hEtat"),
        }

    def poser_etat(self, drapeaux=DRAPEAUX, points=POINTS, heros=None):
        for i, d in enumerate(drapeaux):
            self.pb.memory[self.adresse("wDrapeaux") + i] = d
        self.pb.memory[self.adresse("wPointsMission")] = points
        if heros is not None:
            self.pb.memory[self.adresse("wHerosJoue")] = heros

    def sauver_avec_select(self):
        """SELECT, la question, Oui (premiere reponse), « Partie gardee. », A pour fermer."""
        self.tenir("select", 2)
        self.attendre(60)
        self.tenir("a", 2)
        self.attendre(60)
        self.tenir("a", 2)
        self.attendre(60)


def partie_neuve(etat):
    return etat == {"ecran": E_BOURG_01, "pos": DEPART, "dir": DIR_BAS, "points": 0,
                    "drapeaux": [0] * SV["SVC_DRAPEAUX_NB"], "etat": ETAT_EXPLORATION}


_PARTIE = {}


def jouer_et_sauver():
    """Le heros marche jusqu'a BOURG-02, des drapeaux et des points sont poses, puis il sauve avec SELECT.
    Rend (etat avant l'extinction, ram, image de l'ecran, memoire refermee). Fait une seule fois : la marche
    est la partie lente des tests, et son resultat ne depend de rien d'autre."""
    if not _PARTIE:
        jeu = Console()
        jeu.demarrer()
        monde = Monde()
        pas = chemin(monde, "BOURG-01", coll_console(jeu), jeu.position(), lambda x, y: x == X_MAX)
        marcher(jeu, pas)
        sortir(jeu, "est")
        jeu.poser_etat()
        jeu.attendre(10)
        jeu.sauver_avec_select()
        _PARTIE["etat"] = jeu.etat()
        _PARTIE["image"] = np.array(jeu.pb.screen.ndarray)
        _PARTIE["ferme"] = jeu.fermee()
        _PARTIE["ram"] = jeu.eteindre()
    return _PARTIE["etat"], _PARTIE["ram"], _PARTIE["image"], _PARTIE["ferme"]


# ---------- les tests ----------

def test_sauver_puis_reprendre_a_l_identique(v):
    avant, ram, image, ferme_apres = jouer_et_sauver()
    v.verifier("avant l'extinction : on est dans BOURG-02", avant["ecran"], E_BOURG_02)
    v.verifier("avant l'extinction : en exploration (la boite s'est fermee)", avant["etat"], ETAT_EXPLORATION)
    v.verifier("les drapeaux sont ceux du test", avant["drapeaux"], DRAPEAUX)
    # le format, octet par octet : le bloc commun, le bloc du gendarme, les trois autres jamais touches
    attendue = copie_simple(avant["ecran"], *avant["pos"], avant["dir"], points=POINTS, drapeaux=DRAPEAUX,
                            lieux=(E_BOURG_01, E_BOURG_02))     # T41 : les deux ecrans traverses sont notes
    v.verifier("copie A : le bloc commun et le bloc du personnage joue (hors temps de jeu)",
               sans_temps(ram[COPIE_A:COPIE_A + T_COMMUN + T_PERSO]), sans_temps(attendue[:T_COMMUN + T_PERSO]))
    v.verifier("copie B : identique a la copie A", ram[COPIE_B:COPIE_B + T_COMMUN + T_PERSO],
               ram[COPIE_A:COPIE_A + T_COMMUN + T_PERSO])
    v.verifier("signature BRIG et version du format", ram[COPIE_A:COPIE_A + 5], b"BRIG" + bytes([VERSION]))
    v.verifier("les trois autres personnages n'ont pas ete ecrits (zeros)",
               [bloc_lu(ram, c, n) for c in (COPIE_A, COPIE_B) for n in (1, 2, 3)], [bytes(T_PERSO)] * 6)
    v.verifier("le reste de la memoire de sauvegarde n'est pas touche",
               ram[COPIE_A + TAILLE:COPIE_B] == bytes(COPIE_B - COPIE_A - TAILLE)
               and ram[COPIE_B + TAILLE:] == bytes(8192 - COPIE_B - TAILLE), True)
    v.verifier("la memoire est refermee apres la sauvegarde", ferme_apres, True)
    # on rallume avec ce contenu
    jeu2 = Console(ram=ram)
    jeu2.demarrer()
    apres = jeu2.etat()
    v.verifier("reprise : meme ecran, meme position, meme regard, memes drapeaux, memes points", apres, avant)
    v.verifier("reprise : l'ecran est dessine comme avant l'extinction",
               bool(np.array_equal(np.array(jeu2.pb.screen.ndarray), image)), True)
    v.verifier("reprise : la memoire est ouverte puis refermee, une fois (la copie A suffit)",
               (jeu2.ouvertures, jeu2.fermetures), (1, 1))
    v.verifier("reprise : la memoire de sauvegarde est refermee", jeu2.fermee(), True)
    # le jeu marche normalement ensuite
    x0 = jeu2.position()[0]
    jeu2.tenir("right", 8)
    v.verifier("apres la reprise, le gendarme marche", jeu2.position()[0] > x0, True)
    # on resauve apres la reprise : meme contenu qu'avant, pas de derive
    jeu2.sauver_avec_select()
    ram2 = jeu2.eteindre()
    pos2 = (ram2[COPIE_A + place_perso(0, "X")], ram2[COPIE_A + place_perso(0, "Y")])
    v.verifier("resauver apres la reprise : copie A (position = celle d'apres la marche)",
               sans_temps(ram2[COPIE_A:COPIE_A + T_COMMUN + T_PERSO]),
               sans_temps(copie_simple(avant["ecran"], *pos2, ram2[COPIE_A + place_perso(0, "REGARD")],
                                       points=POINTS, drapeaux=DRAPEAUX, lieux=(E_BOURG_01, E_BOURG_02))[:T_COMMUN + T_PERSO]))
    v.verifier("resauver apres la reprise : la position a bien change", pos2 != avant["pos"], True)
    v.verifier("resauver apres la reprise : A = B", ram2[COPIE_A:COPIE_A + TAILLE] == ram2[COPIE_B:COPIE_B + TAILLE], True)


def test_un_bloc_ecrit_puis_relu_a_l_identique(v):
    """T27 : une copie ecrite a la main, avec un motif dans TOUS les champs, est relue puis REECRITE octet
    pour octet. Le jeu ne doit effacer le champ d'aucun autre chantier (options, collection, carnet...), ni
    les 8 octets gardes de l'ancien prenom."""
    motif_c = {place_commun("OPTIONS"): [0x5A], place_commun("JOUR"): [4], place_commun("GRAINE"): [0x12, 0x34],
               place_commun("COLLECTION"): [(7 * i + 1) & 0xFF for i in range(32)],
               place_commun("LIEUX"): lieux_notes(E_BOURG_02, base=[(3 * i + 9) & 0xFF for i in range(16)]),   # T41 : l'ecran charge est note
               place_commun("MINIJEUX"): [(5 * i + 2) & 0xFF for i in range(9)],
               place_commun("JETONS"): [11], place_commun("TEMPS"): [1, 2, 3, 4],
               place_commun("RESERVE"): [0] * 6}
    motif_p = {SV["SVP_PRENOM"]: [1, 2, 3, 4, 5, 6, 7, 8],      # octets gardes : personne ne les ecrit plus
               SV["SVP_APPARENCE"]: [2], SV["SVP_EPISODE_NUM"]: [EPISODE_AUCUN], SV["SVP_SAISON"]: [1, 2],
               SV["SVP_ETAPES"]: [3 if i == MISSION else (i * 2 + 1) & 7 for i in range(64)],   # (la mission en cours est a l'etape 3)
               SV["SVP_APPRECIATIONS"]: [(9 * i + 3) & 0xFF for i in range(16)],
               SV["SVP_EPISODES"]: [0x81, 0x42, 0x24, 0x18],
               SV["SVP_DRAPEAUX"]: [(13 * i + 7) & 0xFF for i in range(32)],
               SV["SVP_ACCESSOIRES"]: [6, 7], SV["SVP_CARNET"]: [8, 7, 6, 5, 4, 3, 2, 1],
               SV["SVP_COFFRES"]: [9, 2], SV["SVP_TEMPS"]: [5, 6, 7], SV["SVP_RESERVE"]: [0] * 2}
    persos = [bloc_vide()] * NB_PERSOS
    persos[0] = bloc_perso(E_BOURG_02, 80, 78, DIR_DROITE, points=POINTS, mission=MISSION + 1, etape=3,
                           notes=0b0101, motif=motif_p)
    c = copie(bloc_commun(dernier=0, drapeaux=DRAPEAUX, motif=motif_c), persos)
    ram = deux_copies(c)
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("le bloc est relu : ecran, position, regard",
               (jeu.lire("wEcranNum"), jeu.position(), jeu.lire("hDirection")), (E_BOURG_02, (80, 78), DIR_DROITE))
    v.verifier("le bloc est relu : les drapeaux communs", lire(jeu, "wDrapeaux", SV["SVC_DRAPEAUX_NB"]), DRAPEAUX)
    v.verifier("le bloc est relu : la mission en cours, son etape, ses notes, ses points",
               (jeu.lire("wMissionEnCours"), jeu.lire("wMissionEtape"), jeu.lire("wMissionNotes"),
                jeu.lire("wPointsMission")), (MISSION, 3, 0b0101, POINTS))
    jeu.sauver_avec_select()
    apres = jeu.eteindre()
    v.verifier("reecrit a l'identique : la copie A, octet pour octet (hors temps de jeu)",
               sans_temps(apres[COPIE_A:COPIE_A + TAILLE]), sans_temps(c))
    v.verifier("reecrit a l'identique : la copie B, octet pour octet (hors temps de jeu)",
               sans_temps(apres[COPIE_B:COPIE_B + TAILLE]), sans_temps(c))
    t0 = (int.from_bytes(bytes([1, 2, 3, 4]), "little"), int.from_bytes(bytes([5, 6, 7]), "little"))
    t1 = temps_lus(apres, COPIE_A)
    v.verifier("le temps de jeu a avance de quelques secondes seulement (total, personnage)",
               (0 <= t1[0] - t0[0] <= 30, t1[0] - t0[0] == t1[1] - t0[1]), (True, True))
    v.verifier("les 8 octets gardes de l'ancien prenom sont intacts",
               apres[COPIE_A + place_perso(0, "PRENOM"):COPIE_A + place_perso(0, "PRENOM") + 8],
               bytes([1, 2, 3, 4, 5, 6, 7, 8]))


def test_les_quatre_blocs_de_personnage_sont_independants(v):
    """T27 : chaque personnage a son bloc. On reprend celui que designe SVC_DERNIER, et sauver n'ecrit que
    le bloc commun et ce bloc-la : les trois autres aventures ne bougent pas d'un octet."""
    places = [(E_BOURG_01, 72, 78, DIR_BAS), (E_BOURG_02, 80, 78, DIR_DROITE),
              (E_BOURG_01, 88, 86, DIR_DROITE), (E_BOURG_02, 96, 94, DIR_BAS)]
    persos = [bloc_perso(*places[n], points=n + 1) for n in range(NB_PERSOS)]
    for n in range(NB_PERSOS):
        ram = deux_copies(copie(bloc_commun(dernier=n, drapeaux=DRAPEAUX), persos))
        jeu = Console(ram=ram)
        jeu.demarrer()
        ecran, x, y, regard = places[n]
        v.verifier(f"SVC_DERNIER = {n} : on reprend l'aventure de ce personnage",
                   (jeu.lire("wEcranNum"), jeu.position(), jeu.lire("hDirection"), jeu.lire("wPointsMission")),
                   (ecran, (x, y), regard, n + 1))
        v.verifier(f"SVC_DERNIER = {n} : le jeu sait qui est joue (wHerosJoue)", jeu.lire("wHerosJoue"), n)
        if n != 2:
            jeu.fin()
            continue
        # on sauve : seuls le bloc commun et le bloc 2 changent
        jeu.sauver_avec_select()
        apres = jeu.eteindre()
        for c in (COPIE_A, COPIE_B):
            cote = "A" if c == COPIE_A else "B"
            v.verifier(f"copie {cote} : les trois autres personnages n'ont pas bouge",
                       [bloc_lu(apres, c, k) for k in (0, 1, 3)], [persos[k] for k in (0, 1, 3)])
            v.verifier(f"copie {cote} : le bloc du personnage joue est celui du jeu",
                       sans_temps_perso(bloc_lu(apres, c, 2)), sans_temps_perso(bloc_perso(*places[2], points=3)))
            v.verifier(f"copie {cote} : le bloc commun dit toujours « personnage 2 »",
                       apres[c + place_commun("DERNIER")], 2)


def test_la_version_1_n_est_plus_relue(v):
    """L'ancien format de T21 (51 octets, signature BRIG, version 1) : refuse, partie neuve, sans bruit."""
    corps = list(b"BRIG") + [1, E_BOURG_02, 80, 78, DIR_DROITE, POINTS] + [0] * 7 + DRAPEAUX
    somme = sum(corps) & 0xFFFF
    v1 = bytes(corps + [somme & 0xFF, somme >> 8])
    ram = bytearray([0xFF] * 8192)
    ram[0:len(v1)] = v1
    ram[0x80:0x80 + len(v1)] = v1                 # les deux copies de l'ancien format
    jeu = Console(ram=bytes(ram))
    jeu.demarrer()
    v.verifier("une sauvegarde de version 1 : partie neuve", partie_neuve(jeu.etat()), True)
    v.verifier("une sauvegarde de version 1 : memoire refermee", jeu.fermee(), True)
    jeu.tenir("right", 6)
    v.verifier("une sauvegarde de version 1 : le jeu marche", jeu.position()[0] > DEPART[0], True)
    jeu.fin()


def test_partie_neuve_si_rien_de_valable(v):
    hasard = random.Random(7)
    for nom, ram in [("memoire vide (zeros)", bytes(8192)),
                     ("memoire de cartouche neuve ($FF)", bytes([0xFF] * 8192)),
                     ("memoire pleine de hasard", bytes(hasard.randrange(256) for _ in range(8192)))]:
        jeu = Console(ram=ram)
        jeu.demarrer()
        v.verifier(f"{nom} : partie neuve", partie_neuve(jeu.etat()), True)
        v.verifier(f"{nom} : les deux copies ont ete essayees, memoire refermee",
                   (jeu.ouvertures, jeu.fermetures, jeu.fermee()), (2, 2, True))
        jeu.tenir("right", 6)
        v.verifier(f"{nom} : le jeu marche", jeu.position()[0] > DEPART[0], True)
        jeu.fin()


def test_memoire_de_travail_pas_a_zero_au_demarrage(v):
    """Sur une vraie console, la memoire vive n'est pas a zero quand le jeu demarre."""
    for graine in (1, 2, 3):
        jeu = Console(hasard_memoire=graine)
        jeu.demarrer()
        v.verifier(f"hasard {graine}, sans sauvegarde : partie neuve", partie_neuve(jeu.etat()), True)
        jeu.fin()
    avant, ram, _, _ = jouer_et_sauver()
    jeu = Console(ram=ram, hasard_memoire=9)
    jeu.demarrer()
    v.verifier("hasard au demarrage, avec sauvegarde : on reprend", jeu.etat(), avant)
    jeu.fin()


def test_une_copie_abimee_la_seconde_est_prise(v):
    avant, ram, _, _ = jouer_et_sauver()
    cas = [("signature", place_commun("SIGNATURE") + 1, None),
           ("version du format", place_commun("VERSION"), VERSION + 1),
           ("personnage joue hors limites", place_commun("DERNIER"), NB_PERSOS),
           ("un drapeau commun", place_commun("DRAPEAUX") + 3, None),
           ("somme du bloc commun (octet bas)", place_commun("SOMME"), None),
           ("somme du bloc commun (octet haut)", place_commun("SOMME") + 1, None),
           ("etat du bloc du personnage", place_perso(0, "ETAT"), SV["SVP_JAMAIS"]),
           ("ecran du personnage", place_perso(0, "ECRAN"), None),
           ("position X du personnage", place_perso(0, "X"), None),
           ("somme du bloc du personnage", place_perso(0, "SOMME"), None)]
    for nom, place, valeur in cas:
        jeu = Console(ram=abimer(ram, COPIE_A, place, valeur))
        jeu.demarrer()
        v.verifier(f"copie A abimee ({nom}) : on reprend avec la copie B", jeu.etat(), avant)
        v.verifier(f"copie A abimee ({nom}) : deux lectures, memoire refermee",
                   (jeu.ouvertures, jeu.fermetures, jeu.fermee()), (2, 2, True))
        jeu.fin()
    # l'autre sens : B abimee, A bonne -> A, une seule lecture
    jeu = Console(ram=abimer(ram, COPIE_B, place_perso(0, "SOMME")))
    jeu.demarrer()
    v.verifier("copie B abimee : on reprend avec la copie A", jeu.etat(), avant)
    v.verifier("copie B abimee : une seule lecture", (jeu.ouvertures, jeu.fermetures), (1, 1))
    jeu.fin()
    # coupure pendant l'ecriture de A : A a les nouvelles donnees et l'ancienne somme ; B est l'ancienne partie
    ancienne = copie_simple(E_BOURG_01, *DEPART, DIR_BAS)
    nouvelle = bytearray(copie_simple(E_BOURG_02, 0, 100, DIR_DROITE, points=1, drapeaux=DRAPEAUX))
    i = place_perso(0, "SOMME")
    nouvelle[i:i + 2] = ancienne[i:i + 2]
    r = bytearray([0xFF] * 8192)
    r[COPIE_A:COPIE_A + TAILLE] = nouvelle
    r[COPIE_B:COPIE_B + TAILLE] = ancienne
    jeu = Console(ram=bytes(r))
    jeu.demarrer()
    # T28 : le bloc commun de A est bon (il garde les drapeaux), le personnage de A ne l'est pas : on le prend dans B
    v.verifier("coupure pendant l'ecriture de A : le personnage est celui de B (l'ancien)",
               (jeu.etat()["ecran"], jeu.etat()["pos"], jeu.etat()["dir"], jeu.etat()["points"]),
               (E_BOURG_01, DEPART, DIR_BAS, 0))
    v.verifier("coupure pendant l'ecriture de A : le bloc commun est celui de A (bloc par bloc)",
               jeu.etat()["drapeaux"], DRAPEAUX)
    jeu.fin()


def test_deux_copies_abimees_partie_neuve_sans_planter(v):
    _, ram, _, _ = jouer_et_sauver()
    cas = [("signature des deux", abimer(abimer(ram, COPIE_A, 0), COPIE_B, 3)),
           ("drapeaux des deux", abimer(abimer(ram, COPIE_A, place_commun("DRAPEAUX")),
                                        COPIE_B, place_commun("DRAPEAUX") + 9)),
           ("A abimee (commun), B effacee ($00)", abimer(ram[:COPIE_B] + bytes(8192 - COPIE_B), COPIE_A,
                                                place_commun("DRAPEAUX")))]
    # des copies dont les sommes sont JUSTES mais dont le contenu est absurde (une autre version du jeu)
    absurdes = [("ecran sans entree dans la table", copie_simple(ECRAN_LIBRE, 72, 78, DIR_BAS)),
                ("ecran au-dela de la table", copie_simple(ECRAN_LIBRE_HORS_TABLE, 72, 78, DIR_BAS)),
                ("ecran 255", copie_simple(0xFF, 72, 78, DIR_BAS)),
                ("X hors de l'ecran", copie_simple(0, X_MAX + 1, 78, DIR_BAS)),
                ("Y hors de l'ecran", copie_simple(0, 72, Y_MAX + 1, DIR_BAS)),
                ("regard impossible", copie_simple(0, 72, 78, DIR_DROITE + 1)),
                ("version du format inconnue", copie_simple(0, 72, 78, DIR_BAS, version=VERSION + 1)),
                ("version precedente du format (T63 : les niveaux de mission ont bouge)", copie_simple(0, 72, 78, DIR_BAS, version=VERSION - 1)),
                ("etat de bloc impossible", copie_simple(0, 72, 78, DIR_BAS, etat=SV["SVP_FINI"] + 1)),
                ("personnage jamais joue", copie_simple(0, 72, 78, DIR_BAS, etat=SV["SVP_JAMAIS"])),
                ("copie entierement a zero", bytes(TAILLE))]
    cas += [(nom + " (sommes justes)", deux_copies(c)) for nom, c in absurdes]
    for nom, r in cas:
        jeu = Console(ram=r)
        jeu.demarrer()
        v.verifier(f"{nom} : partie neuve", partie_neuve(jeu.etat()), True)
        jeu.tenir("down", 6)
        v.verifier(f"{nom} : le jeu tourne (le gendarme marche)", jeu.position()[1] > DEPART[1], True)
        v.verifier(f"{nom} : memoire refermee", jeu.fermee(), True)
        jeu.fin()


def test_la_memoire_de_sauvegarde_reste_fermee(v):
    """Fermee au repos, ouverte seulement entre Ouvrir et Fermer, jamais oubliee ouverte."""
    jeu = Console()
    jeu.demarrer()
    jeu.compter_a_partir_d_ici()
    echantillons = []
    jeu.tenir("select", 2)                      # la question est posee : rien n'est encore ecrit
    for _ in range(10):
        jeu.attendre(10)
        echantillons.append(jeu.fermee())
    v.verifier("pendant la question : fermee, jamais ouverte", (all(echantillons), jeu.ouvertures), (True, 0))
    jeu.tenir("a", 2)                           # Oui : on sauve
    v.verifier("sauvegarde faite : une ouverture, une fermeture", (jeu.ouvertures, jeu.fermetures), (1, 1))
    v.verifier("au moment de fermer, elle etait ouverte et contenait BRIG", jeu.lu_ouvert, list(b"BRIG"))
    for _ in range(10):
        jeu.attendre(10)
        echantillons.append(jeu.fermee())
    v.verifier("apres la sauvegarde (boite, fermeture de la boite) : fermee", all(echantillons), True)
    jeu.tenir("a", 2)
    jeu.tenir("right", 40)
    jeu.tenir("left", 40)
    v.verifier("en marchant : fermee", jeu.fermee(), True)
    v.verifier("ouvertures et fermetures vont par paires", jeu.ouvertures, jeu.fermetures)
    jeu.fin()


def test_non_ne_sauve_rien(v):
    jeu = Console()
    jeu.demarrer()
    jeu.compter_a_partir_d_ici()
    jeu.tenir("select", 2)
    jeu.attendre(60)
    jeu.tenir("down", 2)                        # curseur sur Non
    jeu.attendre(10)
    jeu.tenir("a", 2)
    jeu.attendre(60)
    v.verifier("Non : retour a l'exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("Non : la memoire de sauvegarde n'a pas ete ouverte", jeu.ouvertures, 0)
    ram = jeu.eteindre()
    v.verifier("Non : la memoire de sauvegarde est restee vide", ram == bytes(8192), True)


def test_effacer_la_sauvegarde(v):
    _, ram, _, _ = jouer_et_sauver()
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("avant : LireSauvegarde trouve une copie", appeler(jeu, "LireSauvegarde")["carry"], False)
    appeler(jeu, "EffacerSauvegarde")
    v.verifier("apres : LireSauvegarde n'en trouve plus", appeler(jeu, "LireSauvegarde")["carry"], True)
    v.verifier("effacer : memoire refermee", jeu.fermee(), True)
    apres = jeu.eteindre()
    v.verifier("effacer : les deux copies entieres sont a zero, le reste est intact",
               apres == bytes(TAILLE) + ram[COPIE_A + TAILLE:COPIE_B] + bytes(TAILLE) + ram[COPIE_B + TAILLE:],
               True)


# ---------- T19 : la mission dans la sauvegarde (rangee par T27 dans le bloc du personnage) ----------

def etat_mission(jeu):
    """Ce que le jeu retient de la mission : en cours, etape, notes, points, et l'etape rangee dans wMissionEtapes."""
    m = jeu.pb.memory
    return {"en_cours": jeu.lire("wMissionEnCours"), "etape": jeu.lire("wMissionEtape"),
            "notes": jeu.lire("wMissionNotes"), "points": jeu.lire("wPointsMission"),
            "table": m[jeu.adresse("wMissionEtapes") + MISSION]}


def test_la_mission_en_cours_est_sauvee_et_reprise(v):
    jeu = Console()
    jeu.demarrer()
    m = jeu.pb.memory
    m[jeu.adresse("wMissionEnCours")] = MISSION
    m[jeu.adresse("wMissionEtape")] = 3
    m[jeu.adresse("wMissionNotes")] = 0b0101
    m[jeu.adresse("wMissionEtapes") + MISSION] = 3
    jeu.poser_etat()
    jeu.attendre(10)
    jeu.sauver_avec_select()
    avant = etat_mission(jeu)
    ram = jeu.eteindre()
    v.verifier("les quatre octets de la mission dans le bloc du personnage",
               [ram[COPIE_A + place_perso(0, c)] for c in ("MISSION", "ETAPE", "POINTS", "NOTES")],
               [MISSION + 1, 3, POINTS, 0b0101])
    v.verifier("copie A : le bloc commun et le bloc du personnage (hors temps de jeu)",
               sans_temps(ram[COPIE_A:COPIE_A + T_COMMUN + T_PERSO]),
               sans_temps(copie_simple(E_BOURG_01, *DEPART, DIR_BAS, points=POINTS, drapeaux=DRAPEAUX,
                                       mission=MISSION + 1, etape=3, notes=0b0101,
                                       lieux=(E_BOURG_01,))[:T_COMMUN + T_PERSO]))
    v.verifier("copie B : identique", ram[COPIE_B:COPIE_B + TAILLE], ram[COPIE_A:COPIE_A + TAILLE])
    jeu2 = Console(ram=ram)
    jeu2.demarrer()
    apres = etat_mission(jeu2)
    v.verifier("reprise : la mission, l'etape, les notes et les points sont retrouves", apres, avant)
    v.verifier("reprise : et l'etape est aussi dans wMissionEtapes", apres["table"], 3)
    jeu2.fin()


def test_sans_mission_rien_n_est_invente(v):
    jeu = Console()
    jeu.demarrer()
    v.verifier("partie neuve : aucune mission", etat_mission(jeu),
               {"en_cours": AUCUNE, "etape": 0, "notes": 0, "points": 0, "table": 0})
    jeu.poser_etat()
    jeu.sauver_avec_select()
    ram = jeu.eteindre()
    v.verifier("sauve sans mission : mission, etape et notes a zero (les points restent)",
               [ram[COPIE_A + place_perso(0, c)] for c in ("MISSION", "ETAPE", "POINTS", "NOTES")],
               [0, 0, POINTS, 0])
    jeu2 = Console(ram=ram)
    jeu2.demarrer()
    v.verifier("reprise sans mission : aucune mission", etat_mission(jeu2),
               {"en_cours": AUCUNE, "etape": 0, "notes": 0, "points": POINTS, "table": 0})
    jeu2.fin()


def une_case_vide():
    """Le premier numero de mission qu'aucune mission des donnees n'utilise (lu dans build/donnees/missions.inc, jamais recopie)."""
    pris = set(lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_0-9]+").values())
    maximum = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
    return min(n for n in range(maximum) if n not in pris)


def test_une_mission_incoherente_est_ignoree(v):
    """Une copie dont les sommes sont justes mais dont la mission est absurde : la partie reprend, sans mission."""
    for nom, mission, etape in [("numero hors limites", 99, 1), ("case vide de TableMissions", une_case_vide() + 1, 1),   # la valeur sauvee est le numero + 1 : la premiere mission que les donnees n'utilisent pas (25 nov. 2026 : la 6 est prise)
                                ("etape 0", MISSION + 1, 0), ("etape trop grande", MISSION + 1, 9)]:
        ram = deux_copies(copie_simple(E_BOURG_01, *DEPART, DIR_BAS, points=POINTS, drapeaux=DRAPEAUX,
                                       mission=mission, etape=etape))
        jeu = Console(ram=ram)
        jeu.demarrer()
        v.verifier(f"{nom} : aucune mission, la partie reprend",
                   (etat_mission(jeu), jeu.etat()["ecran"]),
                   ({"en_cours": AUCUNE, "etape": 0, "notes": 0, "points": POINTS, "table": 0}, E_BOURG_01))
        jeu.fin()
    # des notes qui n'existent pas (bits 4 a 7) sont ecartees
    ram = deux_copies(copie_simple(E_BOURG_01, *DEPART, DIR_BAS, points=POINTS, drapeaux=DRAPEAUX,
                                   mission=MISSION + 1, etape=2, notes=0xF3))
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("notes hors limites : seuls les 4 bits des notes sont gardes", etat_mission(jeu)["notes"], 0b0011)
    jeu.fin()


# ---------- T28 : bloc par bloc, bloc abime, collection ----------

COLLECTION = [(7 * i + 1) & 0xFF for i in range(32)]
MOTIF_C = {place_commun("COLLECTION"): COLLECTION, place_commun("JETONS"): [11], place_commun("GRAINE"): [0x12, 0x34]}
PLACES = [(E_BOURG_01, 72, 78, DIR_BAS), (E_BOURG_02, 80, 78, DIR_DROITE),
          (E_BOURG_01, 88, 86, DIR_DROITE), (E_BOURG_02, 96, 94, DIR_BAS)]


def persos_du_test(coffres=True):
    """Les quatre aventures, chacune avec ses coffres : (n + 3, n + 1) = nombre, compteur du rare."""
    return [bloc_perso(*PLACES[n], points=n + 1,
                       motif={SV["SVP_COFFRES"]: [n + 3, n + 1]} if coffres else None) for n in range(NB_PERSOS)]


def memoire(communA, persosA, communB=None, persosB=None):
    ram = bytearray([0xFF] * 8192)
    ram[COPIE_A:COPIE_A + TAILLE] = copie(communA, persosA)
    ram[COPIE_B:COPIE_B + TAILLE] = copie(communB or communA, persosB or persosA)
    return bytes(ram)


def etat_collection(jeu, num):
    m = jeu.pb.memory
    return {"collection": lire(jeu, "wCollObtenus", 32), "jetons": jeu.lire("wCollJetons"),
            "graine": (jeu.lire("wGraine"), m[jeu.adresse("wGraine") + 1]),
            "coffres": (m[jeu.adresse("wCollCoffres") + num], m[jeu.adresse("wCollRetard") + num])}


def test_la_collection_est_gardee_et_reprise(v):
    """T28 : la collection, les jetons, la graine du hasard et les coffres du personnage joue sont dans la
    sauvegarde. On les pose dans la memoire du jeu, on sauve, on eteint, on rallume : tout revient."""
    jeu = Console()
    jeu.demarrer()
    m = jeu.pb.memory
    for i, o in enumerate(COLLECTION):
        m[jeu.adresse("wCollObtenus") + i] = o
    m[jeu.adresse("wCollJetons")] = 11
    m[jeu.adresse("wGraine")], m[jeu.adresse("wGraine") + 1] = 0x12, 0x34
    jeu.poser_etat(heros=2)
    m[jeu.adresse("wCollCoffres") + 2], m[jeu.adresse("wCollRetard") + 2] = 9, 4
    m[jeu.adresse("wCollCoffres") + 1] = 77            # un autre personnage : pas dans le bloc du personnage 2
    jeu.attendre(10)
    jeu.sauver_avec_select()
    ram = jeu.eteindre()
    for c, cote in ((COPIE_A, "A"), (COPIE_B, "B")):
        v.verifier(f"copie {cote} : la collection", list(ram[c + place_commun("COLLECTION"):c + place_commun("COLLECTION") + 32]), COLLECTION)
        v.verifier(f"copie {cote} : jetons et graine", list(ram[c + place_commun("JETONS"):c + place_commun("JETONS") + 1])
                   + list(ram[c + place_commun("GRAINE"):c + place_commun("GRAINE") + 2]), [11, 0x12, 0x34])
        v.verifier(f"copie {cote} : les coffres du personnage joue (dans SON bloc)",
                   list(ram[c + place_perso(2, "COFFRES"):c + place_perso(2, "COFFRES") + 2]), [9, 4])
    jeu2 = Console(ram=ram)
    jeu2.demarrer()
    v.verifier("reprise : la collection, les jetons, la graine et les coffres du personnage", etat_collection(jeu2, 2),
               {"collection": COLLECTION, "jetons": 11, "graine": (0x12, 0x34), "coffres": (9, 4)})
    jeu2.fin()


def test_une_graine_a_zero_est_resemee(v):
    """Une graine a zero ne sortirait plus jamais de zero : la reprise remet celle du depart."""
    ram = deux_copies(copie(bloc_commun(motif={place_commun("GRAINE"): [0, 0]}), [bloc_vide()] * 3 + [bloc_vide()]))
    jeu = Console(ram=ram)
    jeu.demarrer()
    graine = jeu.lire("wGraine") | (jeu.pb.memory[jeu.adresse("wGraine") + 1] << 8)
    v.verifier("graine a zero : la graine du depart est remise", graine, _graine_depart())
    jeu.fin()


def test_chaque_bloc_est_pris_dans_la_copie_ou_il_est_bon(v):
    """T28 : le bloc commun de A est bon mais le personnage de A est abime ; en B c'est l'inverse. On prend
    le commun de A et le personnage de B, et on le montre par des octets qui different entre les deux copies."""
    persosA = persos_du_test()
    persosB = [bloc_perso(*PLACES[n], points=n + 5) for n in range(NB_PERSOS)]
    ram = memoire(bloc_commun(dernier=1, drapeaux=DRAPEAUX, motif=MOTIF_C), persosA,
                  bloc_commun(dernier=1, drapeaux=[9] * 32, motif={place_commun("JETONS"): [3]}), persosB)
    ram = abimer(ram, COPIE_A, place_perso(1, "X"))                  # le personnage 1 de A
    ram = abimer(ram, COPIE_B, place_commun("DRAPEAUX") + 2)         # le bloc commun de B
    jeu = Console(ram=ram)
    jeu.demarrer()
    e = jeu.etat()
    v.verifier("le commun vient de A (drapeaux), le personnage de B (position, points)",
               (e["drapeaux"], e["pos"], e["ecran"], e["points"]), (DRAPEAUX, PLACES[1][1:3], PLACES[1][0], 6))
    v.verifier("la collection vient de A", etat_collection(jeu, 1)["jetons"], 11)
    jeu.fin()
    # le contraire : le commun de A est abime, le personnage de A est bon, celui de B est abime
    # T81 : le moteur BAISSE « aventure de l'eleve finie » a la lecture quand l'eleve a un episode avec des missions a jouer :
    # le motif de B ne la porte donc pas (sinon le jeu la baisse et l'octet change, ce qui n'a rien a voir avec le choix de la copie).
    nf = lire_constantes(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), r"DR_ELEVE_AVENTURE_FINIE")["DR_ELEVE_AVENTURE_FINIE"]
    drap_b = [9] * 32
    drap_b[nf // 8] &= ~(1 << (nf % 8)) & 0xFF
    ram = memoire(bloc_commun(dernier=1, drapeaux=DRAPEAUX, motif=MOTIF_C), persosA,
                  bloc_commun(dernier=1, drapeaux=drap_b), persosB)
    ram = abimer(ram, COPIE_A, place_commun("DRAPEAUX"))
    ram = abimer(ram, COPIE_B, place_perso(1, "Y"))
    jeu = Console(ram=ram)
    jeu.demarrer()
    e = jeu.etat()
    v.verifier("commun de B (A abime), personnage de A (celui de B est abime)",
               (e["drapeaux"], e["pos"], e["points"]), (drap_b, PLACES[1][1:3], 2))
    v.verifier("trois lectures : commun A, commun B, personnage A", (jeu.ouvertures, jeu.fermetures), (3, 3))
    v.verifier("memoire refermee", jeu.fermee(), True)
    jeu.fin()


def test_un_personnage_abime_des_deux_cotes_repasse_a_jamais_joue(v):
    """T28 : le personnage 2 est abime dans A et dans B. Il repart du debut ; la collection, les drapeaux
    communs et les trois autres aventures ne bougent pas, meme apres une sauvegarde."""
    persos = persos_du_test()
    commun = bloc_commun(dernier=2, drapeaux=DRAPEAUX, motif=MOTIF_C)
    ram = memoire(commun, persos)
    ram = abimer(abimer(ram, COPIE_A, place_perso(2, "SOMME")), COPIE_B, place_perso(2, "ECRAN"))
    jeu = Console(ram=ram)
    jeu.demarrer()
    e = jeu.etat()
    v.verifier("le personnage abime repart du debut (ecran, position, regard, points)",
               (e["ecran"], e["pos"], e["dir"], e["points"]), (E_BOURG_01, DEPART, DIR_BAS, 0))
    v.verifier("mais les drapeaux communs sont gardes", e["drapeaux"], DRAPEAUX)
    v.verifier("la collection, les jetons et la graine sont gardes",
               {k: x for k, x in etat_collection(jeu, 2).items() if k != "coffres"},
               {"collection": COLLECTION, "jetons": 11, "graine": (0x12, 0x34)})
    v.verifier("ses coffres repartent de zero", etat_collection(jeu, 2)["coffres"], (0, 0))
    v.verifier("c'est toujours le personnage 2 qui est joue", jeu.lire("wHerosJoue"), 2)
    v.verifier("aucune mission en cours", jeu.lire("wMissionEnCours"), AUCUNE)
    jeu.sauver_avec_select()
    apres = jeu.eteindre()
    for c, cote in ((COPIE_A, "A"), (COPIE_B, "B")):
        v.verifier(f"copie {cote} : les trois autres personnages n'ont pas bouge d'un octet",
                   [bloc_lu(apres, c, k) for k in (0, 1, 3)], [persos[k] for k in (0, 1, 3)])
        v.verifier(f"copie {cote} : le personnage 2 est un debut d'aventure",
                   sans_temps_perso(bloc_lu(apres, c, 2)),
                   sans_temps_perso(bloc_perso(E_BOURG_01, *DEPART, DIR_BAS, motif={SV["SVP_COFFRES"]: [0, 0]})))
        v.verifier(f"copie {cote} : le bloc commun garde sa collection",
                   list(apres[c + place_commun("COLLECTION"):c + place_commun("COLLECTION") + 32]), COLLECTION)
    # et au rallumage suivant, tout est bon
    jeu2 = Console(ram=apres)
    jeu2.demarrer()
    v.verifier("rallume : le personnage 2 reprend a son nouveau debut", jeu2.etat()["pos"], DEPART)
    jeu2.fin()


def test_les_quatre_personnages_abimes_un_par_un(v):
    """Pour chaque personnage : abime des deux cotes, il repart a zero ; les trois autres, joues ensuite avec
    le meme fichier, sont retrouves tels quels."""
    persos = persos_du_test()
    for n in range(NB_PERSOS):
        ram = memoire(bloc_commun(dernier=n, drapeaux=DRAPEAUX, motif=MOTIF_C), persos)
        ram = abimer(abimer(ram, COPIE_A, place_perso(n, "X")), COPIE_B, place_perso(n, "Y"))
        jeu = Console(ram=ram)
        jeu.demarrer()
        v.verifier(f"personnage {n} abime des deux cotes : repart du debut", jeu.etat()["pos"], DEPART)
        jeu.fin()
        autre = (n + 1) % NB_PERSOS
        ram2 = memoire(bloc_commun(dernier=autre, drapeaux=DRAPEAUX, motif=MOTIF_C), persos)
        ram2 = abimer(abimer(ram2, COPIE_A, place_perso(n, "X")), COPIE_B, place_perso(n, "Y"))
        jeu = Console(ram=ram2)
        jeu.demarrer()
        v.verifier(f"personnage {n} abime : le personnage {autre}, lui, est retrouve",
                   (jeu.etat()["ecran"], jeu.etat()["pos"], jeu.etat()["points"], etat_collection(jeu, autre)["coffres"]),
                   (PLACES[autre][0], PLACES[autre][1:3], autre + 1, (autre + 3, autre + 1)))
        jeu.fin()


def test_un_bloc_jamais_joue_dont_la_somme_est_juste_n_est_pas_remplace(v):
    """Un personnage « jamais joue » en A (somme juste) n'est pas remplace par une vieille aventure de B :
    la somme juste dit que le bloc est bon."""
    persosA = [bloc_vide()] * NB_PERSOS
    persosB = persos_du_test()
    ram = memoire(bloc_commun(dernier=1, drapeaux=DRAPEAUX), persosA, bloc_commun(dernier=1, drapeaux=DRAPEAUX), persosB)
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("jamais joue (somme juste) : on repart du debut", jeu.etat()["pos"], DEPART)
    v.verifier("jamais joue : une seule lecture (on ne va pas chercher dans B)", (jeu.ouvertures, jeu.fermetures), (1, 1))
    v.verifier("jamais joue : les drapeaux communs sont gardes", jeu.etat()["drapeaux"], DRAPEAUX)
    jeu.fin()


def test_le_bloc_commun_abime_des_deux_cotes_partie_neuve(v):
    """Sans bloc commun on ne sait pas qui jouait : partie neuve, meme si les blocs de personnage sont bons."""
    ram = memoire(bloc_commun(dernier=1, drapeaux=DRAPEAUX, motif=MOTIF_C), persos_du_test())
    ram = abimer(abimer(ram, COPIE_A, place_commun("JOUR")), COPIE_B, place_commun("OPTIONS"))
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("commun abime des deux cotes : partie neuve", partie_neuve(jeu.etat()), True)
    v.verifier("commun abime des deux cotes : collection vide", etat_collection(jeu, 0)["collection"], [0] * 32)
    jeu.fin()
