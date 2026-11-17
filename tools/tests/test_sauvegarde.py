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

from outils import RACINE, Jeu, lire_constantes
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
AUCUNE = 0xFF       # MISSION_AUCUNE (src/script.inc)

TAILLE = SV["SAUVE_TAILLE"]
T_COMMUN, T_PERSO = SV["SVC_TAILLE"], SV["SVP_TAILLE"]
NB_PERSOS = SV["SVP_NB_PERSONNAGES"]
VERSION = SV["SAUVE_VERSION"]
# la place des deux copies dans les 8 Ko de la memoire de la cartouche ($A000-$BFFF)
COPIE_A = SV["SAUVE_COPIE_A"] & 0x1FFF
COPIE_B = SV["SAUVE_COPIE_B"] & 0x1FFF

E_BOURG_01, E_BOURG_02 = 0, 1
DEPART = (72, 78)
# les drapeaux et les points du test : un motif different pour chaque octet (un decalage se verrait)
DRAPEAUX = [(37 * i + 5) & 0xFF for i in range(SV["SVC_DRAPEAUX_NB"])]
POINTS = 3


# ---------- le format, refait ici ----------

def _somme(bloc, place):
    """La somme de controle (16 bits) des octets qui precedent `place`, rangee en `place`."""
    s = sum(bloc[:place]) & 0xFFFF
    bloc[place], bloc[place + 1] = s & 0xFF, s >> 8
    return bloc


def bloc_commun(dernier=0, drapeaux=(0,) * 32, version=VERSION, motif=None):
    """Le bloc commun attendu. `motif` : {place: octets} pour les champs des autres chantiers."""
    b = bytearray(T_COMMUN)
    for place, octets in (motif or {}).items():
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
    for place, octets in (motif or {}).items():
        b[place:place + len(octets)] = bytes(octets)
    b[SV["SVP_ETAT"]] = SV["SVP_EN_COURS"] if etat is None else etat
    b[SV["SVP_ECRAN"]], b[SV["SVP_X"]], b[SV["SVP_Y"]], b[SV["SVP_REGARD"]] = ecran, x, y, regard
    b[SV["SVP_MISSION"]], b[SV["SVP_ETAPE"]] = mission, etape
    b[SV["SVP_POINTS"]], b[SV["SVP_NOTES"]] = points, notes
    return bytes(_somme(b, SV["SVP_SOMME"]))


def bloc_vide():
    """Un personnage jamais joue : tout a zero, somme juste (c'est SVP_ETAT qui dit « jamais »)."""
    return bytes(_somme(bytearray(T_PERSO), SV["SVP_SOMME"]))


def copie(commun, persos):
    """Une copie complete : le bloc commun puis les quatre blocs de personnage."""
    assert len(persos) == NB_PERSOS
    c = bytes(commun) + b"".join(persos)
    assert len(c) == TAILLE, f"une copie fait {TAILLE} octets, pas {len(c)}"
    return c


def copie_simple(ecran, x, y, regard, points=0, drapeaux=(0,) * 32, dernier=0, version=VERSION, **kw):
    """Une copie ou seul le personnage `dernier` a une aventure ; les trois autres n'ont jamais ete joues."""
    persos = [bloc_vide()] * NB_PERSOS
    persos[dernier] = bloc_perso(ecran, x, y, regard, points=points, **kw)
    return copie(bloc_commun(dernier=dernier, drapeaux=drapeaux, version=version), persos)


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
    attendue = copie_simple(avant["ecran"], *avant["pos"], avant["dir"], points=POINTS, drapeaux=DRAPEAUX)
    v.verifier("copie A : le bloc commun et le bloc du personnage joue", ram[COPIE_A:COPIE_A + T_COMMUN + T_PERSO],
               attendue[:T_COMMUN + T_PERSO])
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
               ram2[COPIE_A:COPIE_A + T_COMMUN + T_PERSO],
               copie_simple(avant["ecran"], *pos2, ram2[COPIE_A + place_perso(0, "REGARD")],
                            points=POINTS, drapeaux=DRAPEAUX)[:T_COMMUN + T_PERSO])
    v.verifier("resauver apres la reprise : la position a bien change", pos2 != avant["pos"], True)
    v.verifier("resauver apres la reprise : A = B", ram2[COPIE_A:COPIE_A + TAILLE] == ram2[COPIE_B:COPIE_B + TAILLE], True)


def test_un_bloc_ecrit_puis_relu_a_l_identique(v):
    """T27 : une copie ecrite a la main, avec un motif dans TOUS les champs, est relue puis REECRITE octet
    pour octet. Le jeu ne doit effacer le champ d'aucun autre chantier (options, collection, carnet...), ni
    les 8 octets gardes de l'ancien prenom."""
    motif_c = {place_commun("OPTIONS"): [0x5A], place_commun("JOUR"): [4], place_commun("GRAINE"): [0x12, 0x34],
               place_commun("COLLECTION"): [(7 * i + 1) & 0xFF for i in range(32)],
               place_commun("LIEUX"): [(3 * i + 9) & 0xFF for i in range(16)],
               place_commun("MINIJEUX"): [(5 * i + 2) & 0xFF for i in range(9)],
               place_commun("JETONS"): [11], place_commun("TEMPS"): [1, 2, 3, 4],
               place_commun("RESERVE"): [0] * 6}
    motif_p = {SV["SVP_PRENOM"]: [1, 2, 3, 4, 5, 6, 7, 8],      # octets gardes : personne ne les ecrit plus
               SV["SVP_APPARENCE"]: [2], SV["SVP_EPISODE_NUM"]: [3], SV["SVP_SAISON"]: [1, 2],
               SV["SVP_ETAPES"]: [(i * 2 + 1) & 7 for i in range(64)],
               SV["SVP_APPRECIATIONS"]: [(9 * i + 3) & 0xFF for i in range(16)],
               SV["SVP_EPISODES"]: [0x81, 0x42, 0x24, 0x18],
               SV["SVP_DRAPEAUX"]: [(13 * i + 7) & 0xFF for i in range(32)],
               SV["SVP_ACCESSOIRES"]: [6, 7], SV["SVP_CARNET"]: [8, 7, 6, 5, 4, 3, 2, 1],
               SV["SVP_COFFRES"]: [9, 2], SV["SVP_TEMPS"]: [5, 6, 7], SV["SVP_RESERVE"]: [0] * 4}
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
    v.verifier("reecrit a l'identique : la copie A, octet pour octet", apres[COPIE_A:COPIE_A + TAILLE], c)
    v.verifier("reecrit a l'identique : la copie B, octet pour octet", apres[COPIE_B:COPIE_B + TAILLE], c)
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
                       bloc_lu(apres, c, 2), bloc_perso(*places[2], points=3))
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
    v.verifier("coupure pendant l'ecriture de A : on garde l'ancienne partie (B)", partie_neuve(jeu.etat()), True)
    jeu.fin()


def test_deux_copies_abimees_partie_neuve_sans_planter(v):
    _, ram, _, _ = jouer_et_sauver()
    cas = [("signature des deux", abimer(abimer(ram, COPIE_A, 0), COPIE_B, 3)),
           ("drapeaux des deux", abimer(abimer(ram, COPIE_A, place_commun("DRAPEAUX")),
                                        COPIE_B, place_commun("DRAPEAUX") + 9)),
           ("sommes des deux blocs de personnage", abimer(abimer(ram, COPIE_A, place_perso(0, "SOMME")),
                                                          COPIE_B, place_perso(0, "SOMME") + 1)),
           ("A abimee, B effacee ($00)", abimer(ram[:COPIE_B] + bytes(8192 - COPIE_B), COPIE_A,
                                                place_perso(0, "ECRAN")))]
    # des copies dont les sommes sont JUSTES mais dont le contenu est absurde (une autre version du jeu)
    absurdes = [("ecran inexistant", copie_simple(0x77, 72, 78, DIR_BAS)),
                ("ecran 255", copie_simple(0xFF, 72, 78, DIR_BAS)),
                ("X hors de l'ecran", copie_simple(0, X_MAX + 1, 78, DIR_BAS)),
                ("Y hors de l'ecran", copie_simple(0, 72, Y_MAX + 1, DIR_BAS)),
                ("regard impossible", copie_simple(0, 72, 78, DIR_DROITE + 1)),
                ("version du format inconnue", copie_simple(0, 72, 78, DIR_BAS, version=VERSION + 1)),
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
    v.verifier("copie A : le bloc commun et le bloc du personnage", ram[COPIE_A:COPIE_A + T_COMMUN + T_PERSO],
               copie_simple(E_BOURG_01, *DEPART, DIR_BAS, points=POINTS, drapeaux=DRAPEAUX,
                            mission=MISSION + 1, etape=3, notes=0b0101)[:T_COMMUN + T_PERSO])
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


def test_une_mission_incoherente_est_ignoree(v):
    """Une copie dont les sommes sont justes mais dont la mission est absurde : la partie reprend, sans mission."""
    for nom, mission, etape in [("numero hors limites", 99, 1), ("case vide de TableMissions", 4, 1),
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
