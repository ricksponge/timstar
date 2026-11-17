"""T21 : la sauvegarde (src/sauvegarde.asm).

On joue pour de vrai (touche SELECT, reponse Oui, « Partie gardee. »), on eteint la console en recuperant
le contenu de sa memoire de sauvegarde (comme le fichier .ram d'une cartouche a pile), on la rallume avec ce
contenu et on regarde ce que le jeu reprend. On verifie aussi :
  - le FORMAT exact des deux copies (signature, version, ecran, position, regard, mission, drapeaux, somme) ;
  - une copie abimee (donnee, somme, signature, version) : la deuxieme est prise ; deux copies abimees, ou
    une copie dont la somme est juste mais dont le contenu est absurde (ecran inexistant, position hors ecran) :
    partie neuve, sans plantage ;
  - une memoire de sauvegarde vide, pleine de $FF ou de hasard, et une memoire de travail pleine de hasard au
    demarrage (comme sur une vraie console) : partie neuve ;
  - la memoire de sauvegarde reste FERMEE en dehors des deux routines Ouvrir / Fermer (qui s'appellent par paires) ;
  - « Non » ne sauve rien.
Le calcul « attendu » (format, somme) est refait ici en Python, pas lu dans le code assembleur.
"""
import os
import random

import numpy as np

from outils import RACINE, Jeu, lire_constantes
from test_ecran import appeler, lire
from test_transition import Monde, chemin, coll_console, marcher, sortir, X_MAX

TAILLE = 51
COPIE_B = 0x80
VERSION = 1
E_BOURG_01, E_BOURG_02 = 0, 1
DEPART = (72, 78)
_DIR = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_BAS|DIR_DROITE")
DIR_BAS, DIR_DROITE = _DIR["DIR_BAS"], _DIR["DIR_DROITE"]
ETAT_EXPLORATION = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_EXPLORATION")["ETAT_EXPLORATION"]
MISSION = lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_]+")["M_PANNEAU_ECOLE"]
AUCUNE = 0xFF       # MISSION_AUCUNE (src/script.inc)
# les drapeaux et les points du test : un motif different pour chaque octet (un decalage se verrait)
DRAPEAUX = [(37 * i + 5) & 0xFF for i in range(32)]
POINTS = 3


# ---------- le format, refait ici ----------

def copie_attendue(ecran, x, y, direction, points, drapeaux, version=VERSION, mission_reserve=(0,) * 7):
    corps = list(b"BRIG") + [version, ecran, x, y, direction, points, *mission_reserve] + list(drapeaux)
    assert len(corps) == TAILLE - 2
    somme = sum(corps) & 0xFFFF
    return bytes(corps + [somme & 0xFF, somme >> 8])


def deux_copies(copie):
    """Une memoire de sauvegarde de 8 Ko avec cette copie en A et en B (le reste a $FF, comme une cartouche neuve)."""
    ram = bytearray([0xFF] * 8192)
    ram[0:TAILLE] = copie
    ram[COPIE_B:COPIE_B + TAILLE] = copie
    return bytes(ram)


def abimer(ram, copie, octet, valeur=None):
    """Change un octet de la copie A (copie=0) ou B (copie=COPIE_B)."""
    r = bytearray(ram)
    r[copie + octet] = (r[copie + octet] ^ 0x55) if valeur is None else valeur
    return bytes(r)


# ---------- la console ----------

class Console(Jeu):
    """Un jeu dont on compte les ouvertures et fermetures de la memoire de sauvegarde."""

    def __init__(self, ram=None, hasard_memoire=None):
        super().__init__(ram=ram)
        self.ouvertures = 0
        self.fermetures = 0
        self.lu_ouvert = None        # ce qu'on voit en $A000 au moment de fermer (elle est donc ouverte)
        self.pb.hook_register(*self.symboles["OuvrirSauvegarde"], self._ouvre, None)
        self.pb.hook_register(*self.symboles["FermerSauvegarde"], self._ferme, None)
        if hasard_memoire is not None:
            self.pb.hook_register(0, 0x0150, self._remplir, hasard_memoire)   # tout debut du jeu (Demarrage)

    def _ouvre(self, _):
        self.ouvertures += 1

    def _ferme(self, _):
        self.fermetures += 1
        self.lu_ouvert = [self.pb.memory[0xA000 + i] for i in range(4)]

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
        return self.pb.memory[0xA000] == 0xFF and self.pb.memory[0xA080] == 0xFF

    def etat(self):
        return {
            "ecran": self.lire("wEcranNum"),
            "pos": self.position(),
            "dir": self.lire("hDirection"),
            "points": self.lire("wPointsMission"),
            "drapeaux": lire(self, "wDrapeaux", 32),
            "etat": self.lire("hEtat"),
        }

    def poser_etat(self, drapeaux=DRAPEAUX, points=POINTS):
        for i, d in enumerate(drapeaux):
            self.pb.memory[self.adresse("wDrapeaux") + i] = d
        self.pb.memory[self.adresse("wPointsMission")] = points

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
                    "drapeaux": [0] * 32, "etat": ETAT_EXPLORATION}


def jouer_et_sauver():
    """Le heros marche jusqu'a BOURG-02, des drapeaux et des points sont poses, puis il sauve avec SELECT.
    Rend (etat avant l'extinction, ram, image de l'ecran)."""
    jeu = Console()
    jeu.demarrer()
    monde = Monde()
    pas = chemin(monde, "BOURG-01", coll_console(jeu), jeu.position(), lambda x, y: x == X_MAX)
    marcher(jeu, pas)
    sortir(jeu, "est")
    jeu.poser_etat()
    jeu.attendre(10)
    jeu.sauver_avec_select()
    etat = jeu.etat()
    image = np.array(jeu.pb.screen.ndarray)
    ferme_apres = jeu.fermee()
    ram = jeu.eteindre()
    return jeu, etat, ram, image, ferme_apres


# ---------- les tests ----------

def test_sauver_puis_reprendre_a_l_identique(v):
    jeu, avant, ram, image, ferme_apres = jouer_et_sauver()
    v.verifier("avant l'extinction : on est dans BOURG-02", avant["ecran"], E_BOURG_02)
    v.verifier("avant l'extinction : en exploration (la boite s'est fermee)", avant["etat"], ETAT_EXPLORATION)
    v.verifier("les drapeaux sont ceux du test", avant["drapeaux"], DRAPEAUX)
    # le format, octet par octet
    attendue = copie_attendue(avant["ecran"], *avant["pos"], avant["dir"], POINTS, DRAPEAUX)
    v.verifier("copie A : le format exact", ram[0:TAILLE], attendue)
    v.verifier("copie B : identique a la copie A", ram[COPIE_B:COPIE_B + TAILLE], attendue)
    v.verifier("signature BRIG et version", ram[0:5], b"BRIG" + bytes([VERSION]))
    v.verifier("le reste de la memoire de sauvegarde n'est pas touche",
               ram[TAILLE:COPIE_B] == bytes(COPIE_B - TAILLE) and ram[COPIE_B + TAILLE:] == bytes(8192 - COPIE_B - TAILLE), True)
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
    v.verifier("resauver apres la reprise : copie A (position = celle d'apres la marche)", ram2[0:TAILLE],
               copie_attendue(avant["ecran"], ram2[6], ram2[7], ram2[8], POINTS, DRAPEAUX))
    v.verifier("resauver apres la reprise : la position a bien change", (ram2[6], ram2[7]) != avant["pos"], True)
    v.verifier("resauver apres la reprise : A = B", ram2[0:TAILLE] == ram2[COPIE_B:COPIE_B + TAILLE], True)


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
    _, avant, ram, _, _ = jouer_et_sauver()
    jeu = Console(ram=ram, hasard_memoire=9)
    jeu.demarrer()
    v.verifier("hasard au demarrage, avec sauvegarde : on reprend", jeu.etat(), avant)
    jeu.fin()


def test_une_copie_abimee_la_seconde_est_prise(v):
    _, avant, ram, _, _ = jouer_et_sauver()
    for nom, octet, valeur in [("signature", 1, None), ("version", 4, VERSION + 1), ("ecran", 5, None),
                               ("position X", 6, None), ("un drapeau", 20, None), ("somme (octet bas)", 49, None),
                               ("somme (octet haut)", 50, None)]:
        jeu = Console(ram=abimer(ram, 0, octet, valeur))
        jeu.demarrer()
        v.verifier(f"copie A abimee ({nom}) : on reprend avec la copie B", jeu.etat(), avant)
        v.verifier(f"copie A abimee ({nom}) : deux lectures, memoire refermee",
                   (jeu.ouvertures, jeu.fermetures, jeu.fermee()), (2, 2, True))
        jeu.fin()
    # l'autre sens : B abimee, A bonne -> A, une seule lecture
    jeu = Console(ram=abimer(ram, COPIE_B, 20))
    jeu.demarrer()
    v.verifier("copie B abimee : on reprend avec la copie A", jeu.etat(), avant)
    v.verifier("copie B abimee : une seule lecture", (jeu.ouvertures, jeu.fermetures), (1, 1))
    jeu.fin()
    # coupure pendant l'ecriture de A : A a les nouvelles donnees et l'ancienne somme ; B est l'ancienne partie
    ancienne = copie_attendue(E_BOURG_01, 72, 78, DIR_BAS, 0, [0] * 32)
    nouvelle = bytearray(copie_attendue(E_BOURG_02, 0, 100, DIR_DROITE, 1, DRAPEAUX))
    nouvelle[-2:] = ancienne[-2:]
    r = bytearray([0xFF] * 8192)
    r[0:TAILLE] = nouvelle
    r[COPIE_B:COPIE_B + TAILLE] = ancienne
    jeu = Console(ram=bytes(r))
    jeu.demarrer()
    v.verifier("coupure pendant l'ecriture de A : on garde l'ancienne partie (B)", partie_neuve(jeu.etat()), True)
    jeu.fin()


def test_deux_copies_abimees_partie_neuve_sans_planter(v):
    _, _, ram, _, _ = jouer_et_sauver()
    cas = [("signature des deux", abimer(abimer(ram, 0, 0), COPIE_B, 3)),
           ("donnees des deux", abimer(abimer(ram, 0, 8), COPIE_B, 25)),
           ("somme des deux", abimer(abimer(ram, 0, 49), COPIE_B, 50)),
           ("A abimee, B effacee ($00)", abimer(ram[:COPIE_B] + bytes(8192 - COPIE_B), 0, 7))]
    # des copies dont la somme est JUSTE mais dont le contenu est absurde (une partie venue d'une autre version du jeu)
    absurdes = [("ecran inexistant", copie_attendue(0x77, 72, 78, 0, 0, [0] * 32)),
                ("ecran 255", copie_attendue(0xFF, 72, 78, 0, 0, [0] * 32)),
                ("X hors de l'ecran", copie_attendue(0, 200, 78, 0, 0, [0] * 32)),
                ("Y hors de l'ecran", copie_attendue(0, 72, 200, 0, 0, [0] * 32)),
                ("regard impossible", copie_attendue(0, 72, 78, 9, 0, [0] * 32)),
                ("version inconnue", copie_attendue(0, 72, 78, 0, 0, [0] * 32, version=VERSION + 1))]
    cas += [(nom + " (somme juste)", deux_copies(c)) for nom, c in absurdes]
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
    _, _, ram, _, _ = jouer_et_sauver()
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("avant : LireSauvegarde trouve une copie", appeler(jeu, "LireSauvegarde")["carry"], False)
    appeler(jeu, "EffacerSauvegarde")
    v.verifier("apres : LireSauvegarde n'en trouve plus", appeler(jeu, "LireSauvegarde")["carry"], True)
    v.verifier("effacer : memoire refermee", jeu.fermee(), True)
    apres = jeu.eteindre()
    v.verifier("effacer : les deux copies sont a zero, le reste est intact",
               apres == bytes(TAILLE) + ram[TAILLE:COPIE_B] + bytes(TAILLE) + ram[COPIE_B + TAILLE:], True)


# ---------- T19 : la mission dans la sauvegarde ----------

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
    # le format : octet 9 = points, 10 = mission + 1, 11 = etape, 12 = notes, 13 a 16 libres
    v.verifier("octets de mission de la copie A", list(ram[9:17]), [POINTS, MISSION + 1, 3, 0b0101, 0, 0, 0, 0])
    v.verifier("copie A : format exact", ram[0:TAILLE], copie_attendue(0, *DEPART, DIR_BAS, POINTS, DRAPEAUX,
                                                                      mission_reserve=(MISSION + 1, 3, 0b0101, 0, 0, 0, 0)))
    v.verifier("copie B : identique", ram[COPIE_B:COPIE_B + TAILLE], ram[0:TAILLE])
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
    v.verifier("sauve sans mission : les octets de mission sont a zero (sauf les points)", list(ram[9:17]), [POINTS, 0, 0, 0, 0, 0, 0, 0])
    jeu2 = Console(ram=ram)
    jeu2.demarrer()
    v.verifier("reprise sans mission : aucune mission", etat_mission(jeu2),
               {"en_cours": AUCUNE, "etape": 0, "notes": 0, "points": POINTS, "table": 0})
    jeu2.fin()


def test_une_mission_incoherente_est_ignoree(v):
    """Une copie dont la somme est juste mais dont la mission est absurde : la partie reprend, sans mission."""
    for nom, reserve in [("numero hors limites", (99, 1, 0, 0, 0, 0, 0)),
                         ("case vide de TableMissions", (4, 1, 0, 0, 0, 0, 0)),
                         ("etape 0", (MISSION + 1, 0, 0, 0, 0, 0, 0)),
                         ("etape trop grande", (MISSION + 1, 9, 0, 0, 0, 0, 0))]:
        ram = deux_copies(copie_attendue(E_BOURG_01, *DEPART, DIR_BAS, POINTS, DRAPEAUX, mission_reserve=reserve))
        jeu = Console(ram=ram)
        jeu.demarrer()
        v.verifier(f"{nom} : aucune mission, la partie reprend",
                   (etat_mission(jeu), jeu.etat()["ecran"]),
                   ({"en_cours": AUCUNE, "etape": 0, "notes": 0, "points": POINTS, "table": 0}, E_BOURG_01))
        jeu.fin()
    # des notes qui n'existent pas (bits 4 a 7) sont ecartees
    ram = deux_copies(copie_attendue(E_BOURG_01, *DEPART, DIR_BAS, POINTS, DRAPEAUX, mission_reserve=(MISSION + 1, 2, 0xF3, 0, 0, 0, 0)))
    jeu = Console(ram=ram)
    jeu.demarrer()
    v.verifier("notes hors limites : seuls les 4 bits des notes sont gardes", etat_mission(jeu)["notes"], 0b0011)
    jeu.fin()
