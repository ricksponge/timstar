"""T16 : l'interpreteur de scripts (src/script.asm) : parler avec A, `dire`, `tourner`, `fin`.

On verifie : A devant un habitant lance son texte et l'habitant se tourne vers le gendarme ; A dans le
vide, face a un mur, sur le cote, trop loin, ou devant un personnage sans script ne fait rien ; pendant le
script le gendarme ne bouge pas ; a la fin on repasse en exploration, le gendarme remarche et l'habitant
retrouve son regard ; les commandes tourner (parleur, autre place, place absente, vers le joueur) et la
commande inconnue ; le calcul « vers le joueur » dans les quatre sens ; l'interlocuteur est trouve des 4 cotes.
Les essais a script sur mesure sont des copies de la cartouche ou l'on ecrit un petit script en banque 9
(comme test_habitants.py pour l'ecran d'essai).
"""
import os
import re
import shutil
import tempfile

from PIL import Image

from outils import Jeu, RACINE, lire_constantes, lire_symboles
import test_habitants as th

CAPTURES = os.path.join(RACINE, "docs", "captures")
# Les numeros d'etat sont LUS dans src/materiel.inc, ceux des commandes dans src/script.inc (jamais ecrits ici).
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_DIALOGUE, ETAT_TRANSITION, ETAT_SCRIPT = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_DIALOGUE"], _ETATS["ETAT_TRANSITION"], _ETATS["ETAT_SCRIPT"]
_DIR = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_[A-Z]+")
DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE = _DIR["DIR_BAS"], _DIR["DIR_HAUT"], _DIR["DIR_GAUCHE"], _DIR["DIR_DROITE"]
_SCR = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"QUI_PARLEUR|VERS_JOUEUR|BANQUE_SCRIPTS")
QUI_PARLEUR, VERS_JOUEUR = _SCR["QUI_PARLEUR"], _SCR["VERS_JOUEUR"]
RIEN = 0xFF
_SC = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"SC_[A-Z]+")
SC_FIN, SC_DIRE, SC_TOURNER = _SC["SC_FIN"], _SC["SC_DIRE"], _SC["SC_TOURNER"]
BANQUE_SCRIPTS = _SCR["BANQUE_SCRIPTS"]
ADR_ESSAI = 0x7E00      # fin de la banque 9 : libre (remplie d'un seul octet)


# ---------- petits outils ----------

def numero_texte(nom):
    with open(os.path.join(RACINE, "build", "donnees", "textes.inc"), encoding="utf-8") as f:
        m = re.search(r"DEF TEXTE_%s EQU (\d+)" % nom.upper(), f.read())
    assert m, f"texte inconnu : {nom}"
    return int(m.group(1))


def dire(nom):
    n = numero_texte(nom)
    return [SC_DIRE, n & 255, n >> 8]


def tourner(qui, direction):
    return [SC_TOURNER, qui, direction]


def etat(jeu):
    return jeu.lire("hEtat")


def regards(jeu, n):
    """Le regard (octet 3 de l'entree) des n premiers presents de wPresents."""
    p = th.lire(jeu, "wPresents", 6 * n)
    return [p[6 * i + 3] for i in range(n)]


def appuyer_a(jeu, images=3):
    jeu.tenir("a", images)


def finir_script(jeu):
    """Fait defiler le texte avec A jusqu'au retour a l'exploration (au plus ~20 secondes)."""
    for _ in range(80):
        if etat(jeu) != ETAT_SCRIPT:
            break
        jeu.attendre(15)
        appuyer_a(jeu, 2)
    jeu.attendre(10)


def rien_ne_se_passe(v, jeu, nom):
    jeu.attendre(30)
    v.verifier(nom + " : pas de script", etat(jeu), ETAT_EXPLORATION)
    v.verifier(nom + " : pas de boite", jeu.lire("hBoite"), 0)


class Essai:
    """Une cartouche dont l'ecran 0 est une prairie avec ces personnages ; `scripts` = {adresse: octets}."""

    def __init__(self, entrees, scripts=None):
        self.dossier = tempfile.mkdtemp(prefix="essai-t16-")
        chemin = th.fabriquer_rom(self.dossier, entrees)
        if scripts:
            with open(chemin, "rb") as f:
                rom = bytearray(f.read())
            for adr, octets in scripts.items():
                base = BANQUE_SCRIPTS * 0x4000 + (adr - 0x4000)
                assert len(set(rom[base:base + 0x100])) == 1, "place de script non libre"
                rom[base:base + len(octets)] = bytes(octets)
            with open(chemin, "wb") as f:
                f.write(rom)
        self.jeu = Jeu(rom=chemin)
        self.jeu.attendre(180)

    def fin(self):
        self.jeu.fin()
        shutil.rmtree(self.dossier, ignore_errors=True)


def placer(jeu, x, y, direction):
    """Pose le gendarme (en memoire) : l'etat de l'exploration, sans marcher."""
    m = jeu.pb.memory
    m[jeu.adresse("hJoueurX")] = x
    m[jeu.adresse("hJoueurY")] = y
    m[jeu.adresse("hDirection")] = direction
    jeu.attendre(2)


# ---------- la brigade : parler a l'habitant ----------

def aller_contre_l_habitant(jeu):
    """Le gendarme descend puis marche vers la gauche jusqu'a l'habitant (colonne 3, ligne 10)."""
    jeu.tenir("down", 4)
    jeu.tenir("left", 200)
    assert jeu.position() == (36, 82), jeu.position()


def test_a_devant_l_habitant_ouvre_son_texte(v):
    jeu = Jeu()
    jeu.attendre(180)
    aller_contre_l_habitant(jeu)
    avant = regards(jeu, 2)
    v.verifier("deux presents : l'habitant puis la voiture", jeu.lire("wNbPresents"), 2)
    v.verifier("le gendarme regarde a gauche", jeu.lire("hDirection"), DIR_GAUCHE)
    v.verifier("avant : on explore, pas de boite", (etat(jeu), jeu.lire("hBoite")), (ETAT_EXPLORATION, 0))
    appuyer_a(jeu)
    jeu.attendre(60)
    v.verifier("A : l'etat est le script", etat(jeu), ETAT_SCRIPT)
    v.verifier("A : la boite est ouverte", jeu.lire("hBoite"), 1)
    v.verifier("le script attend la fin du texte", jeu.lire("wScriptAttente"), 1)
    v.verifier("le parleur est la place 0", jeu.lire("wScriptParleur"), 0)
    v.verifier("l'habitant se tourne vers le gendarme (a sa droite)", regards(jeu, 2)[0], DIR_DROITE)
    v.verifier("la voiture n'a pas bouge", regards(jeu, 2)[1], avant[1])
    # pendant le script le gendarme ne bouge pas, meme si on tient une touche de la croix
    jeu.pb.button_press("right")
    jeu.attendre(30)
    jeu.pb.button_release("right")
    v.verifier("pendant le script le gendarme ne bouge pas", jeu.position(), (36, 82))
    # la capture : l'habitant parle (la boite est dessinee lettre par lettre : on attend un peu)
    jeu.attendre(80)
    jeu.photo("T16-habitant-parle")
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", "T16-habitant-parle.png"),
                os.path.join(CAPTURES, "T16-habitant-parle.png"))
    finir_script(jeu)
    v.verifier("fin : retour a l'exploration", etat(jeu), ETAT_EXPLORATION)
    v.verifier("fin : la boite est fermee", jeu.lire("hBoite"), 0)
    v.verifier("fin : l'habitant reprend son regard d'origine", regards(jeu, 2), avant)
    jeu.tenir("down", 3)
    v.verifier("fin : le gendarme peut marcher", jeu.position(), (36, 85))
    # on peut reparler
    jeu.tenir("up", 3)
    jeu.tenir("left", 5)
    appuyer_a(jeu)
    jeu.attendre(40)
    v.verifier("on peut lui reparler", etat(jeu), ETAT_SCRIPT)
    jeu.fin()


def test_a_dans_le_vide_au_mur_ou_sur_le_cote_ne_fait_rien(v):
    jeu = Jeu()
    jeu.attendre(180)
    appuyer_a(jeu)
    rien_ne_se_passe(v, jeu, "A dans le vide (au depart)")
    v.verifier("le gendarme n'a pas bouge", jeu.position(), (72, 78))
    jeu.tenir("up", 40)                                     # il monte jusqu'a un obstacle ou le haut
    haut = jeu.position()
    appuyer_a(jeu)
    rien_ne_se_passe(v, jeu, "A face a un mur ou au haut de l'ecran")
    v.verifier("A face a un mur : il n'a pas bouge", jeu.position(), haut)
    # sur le cote de l'habitant : il est a gauche du gendarme, qui regarde en bas puis en haut
    jeu.fin()
    jeu = Jeu()
    jeu.attendre(180)
    aller_contre_l_habitant(jeu)
    for touche, nom, d in (("down", "regard vers le bas", DIR_BAS), ("up", "regard vers le haut", DIR_HAUT)):
        jeu.tenir(touche, 1)
        v.verifier("le gendarme est contre l'habitant, " + nom, jeu.lire("hDirection"), d)
        appuyer_a(jeu)
        rien_ne_se_passe(v, jeu, "A sur le cote de l'habitant (" + nom + ")")
        jeu.tenir("left", 3)
    # trop loin : 8 pixels entre ses pieds et l'habitant (on le sonde jusqu'a 5 pixels)
    placer(jeu, 44, 82, DIR_GAUCHE)
    appuyer_a(jeu)
    rien_ne_se_passe(v, jeu, "A trop loin de l'habitant")
    placer(jeu, 40, 82, DIR_GAUCHE)
    appuyer_a(jeu)
    jeu.attendre(30)
    v.verifier("a 4 pixels, il repond", etat(jeu), ETAT_SCRIPT)
    jeu.fin()


def test_le_dos_tourne_a_l_habitant_ne_fait_rien(v):
    jeu = Jeu()
    jeu.attendre(180)
    aller_contre_l_habitant(jeu)
    jeu.tenir("right", 1)                                   # il se tourne vers la droite, l'habitant est derriere
    appuyer_a(jeu)
    rien_ne_se_passe(v, jeu, "A le dos tourne a l'habitant")
    jeu.fin()


# ---------- un personnage sans script, et les quatre cotes ----------

def test_un_personnage_sans_script_ne_repond_pas(v):
    # le gendarme part de (72, 78) et regarde en bas ; un habitant juste dessous (colonne 9, ligne 12)
    sans = Essai([th.entree(th.P_HABITANT, 9, 12)])
    appuyer_a(sans.jeu)
    rien_ne_se_passe(v, sans.jeu, "habitant sans script")
    sans.fin()
    avec = Essai([th.entree(th.P_HABITANT, 9, 12, script=ADR_ESSAI)],
                 {ADR_ESSAI: dire("essai_court") + [SC_FIN]})
    appuyer_a(avec.jeu)
    avec.jeu.attendre(40)
    v.verifier("le meme habitant avec un script repond", etat(avec.jeu), ETAT_SCRIPT)
    avec.fin()


def test_l_interlocuteur_est_trouve_des_quatre_cotes(v):
    # l'habitant : colonne 9, ligne 8 -> x 72 a 87, y 64 a 79. Le gendarme, colle a lui, le regarde.
    cas = [("au-dessus (regard bas)", 72, 48, DIR_BAS, DIR_HAUT),
           ("en dessous (regard haut)", 72, 72, DIR_HAUT, DIR_BAS),
           ("a gauche (regard droite)", 56, 66, DIR_DROITE, DIR_GAUCHE),
           ("a droite (regard gauche)", 88, 66, DIR_GAUCHE, DIR_DROITE)]
    for nom, x, y, regard, attendu in cas:
        e = Essai([th.entree(th.P_HABITANT, 9, 8, script=ADR_ESSAI)],
                  {ADR_ESSAI: dire("essai_court") + [SC_FIN]})
        placer(e.jeu, x, y, regard)
        appuyer_a(e.jeu)
        e.jeu.attendre(40)
        v.verifier(f"gendarme {nom} : il repond", etat(e.jeu), ETAT_SCRIPT)
        v.verifier(f"gendarme {nom} : l'habitant le regarde", regards(e.jeu, 1)[0], attendu)
        e.fin()


# ---------- les commandes ----------

def test_tourner_vers_le_joueur_et_regard_rendu_a_la_fin(v):
    # le gendarme regarde en bas ; l'habitant est dessous et regardait a gauche (fichier : GAUCHE)
    script = tourner(QUI_PARLEUR, DIR_DROITE) + tourner(QUI_PARLEUR, VERS_JOUEUR) \
        + dire("essai_court") + tourner(QUI_PARLEUR, DIR_DROITE) + [SC_FIN]
    e = Essai([th.entree(th.P_HABITANT, 9, 12, regard=th.GAUCHE, script=ADR_ESSAI)], {ADR_ESSAI: script})
    jeu = e.jeu
    v.verifier("avant : il regarde a gauche", regards(jeu, 1), [DIR_GAUCHE])
    appuyer_a(jeu)
    jeu.attendre(40)
    v.verifier("pendant le texte : il regarde le gendarme (vers le haut)", regards(jeu, 1), [DIR_HAUT])
    finir_script(jeu)
    v.verifier("fin : exploration", etat(jeu), ETAT_EXPLORATION)
    v.verifier("fin : il a repris son regard (malgre le dernier `tourner`)", regards(jeu, 1), [DIR_GAUCHE])
    e.fin()


def test_tourner_un_autre_personnage_et_une_place_absente(v):
    # place 0 : le parleur, juste sous le gendarme ; place 1 : un autre, en haut a gauche, regard HAUT du fichier
    script = tourner(1, DIR_DROITE) + tourner(7, DIR_GAUCHE) + tourner(1, VERS_JOUEUR) \
        + tourner(QUI_PARLEUR, DIR_GAUCHE) + [SC_FIN]
    e = Essai([th.entree(th.P_HABITANT, 9, 12, regard=th.BAS, script=ADR_ESSAI),
               th.entree(th.P_HABITANT, 2, 2, regard=th.HAUT)], {ADR_ESSAI: script})
    jeu = e.jeu
    v.verifier("avant : regards bas et haut", regards(jeu, 2), [DIR_BAS, DIR_HAUT])
    appuyer_a(jeu)
    jeu.attendre(30)
    v.verifier("fin : exploration (sans dire, le script finit tout de suite)", etat(jeu), ETAT_EXPLORATION)
    # la place 1 regarde vers le gendarme (en bas a droite : l'ecart vertical est le plus grand -> vers le bas)
    # la place 7 n'existe pas : rien ne casse ; le parleur a repris son regard
    v.verifier("la place 1 a ete tournee vers le gendarme, le parleur a repris le sien",
               regards(jeu, 2), [DIR_BAS, DIR_BAS])
    v.verifier("le gendarme a pu repartir", (etat(jeu), jeu.lire("hBoite")), (ETAT_EXPLORATION, 0))
    e.fin()


def test_une_commande_inconnue_arrete_le_script(v):
    script = [99] + dire("essai_court") + [SC_FIN]
    e = Essai([th.entree(th.P_HABITANT, 9, 12, script=ADR_ESSAI)], {ADR_ESSAI: script})
    appuyer_a(e.jeu)
    rien_ne_se_passe(v, e.jeu, "commande inconnue")
    e.fin()


def test_un_numero_de_texte_inconnu_est_saute(v):
    script = [SC_DIRE, 0xFF, 0x7F] + tourner(QUI_PARLEUR, DIR_DROITE) + [SC_FIN]
    e = Essai([th.entree(th.P_HABITANT, 9, 12, script=ADR_ESSAI)], {ADR_ESSAI: script})
    appuyer_a(e.jeu)
    rien_ne_se_passe(v, e.jeu, "numero de texte inconnu")
    e.fin()


def test_un_long_script_ne_fige_pas_le_jeu(v):
    # 60 commandes `tourner` : l'interpreteur en fait 32 au plus par image, puis continue a l'image suivante
    script = tourner(QUI_PARLEUR, DIR_DROITE) * 60 + dire("essai_court") + [SC_FIN]
    e = Essai([th.entree(th.P_HABITANT, 9, 12, script=ADR_ESSAI)], {ADR_ESSAI: script})
    jeu = e.jeu
    appuyer_a(jeu, 1)
    jeu.attendre(2)
    v.verifier("apres 2 images le script tourne encore, sans boite", (etat(jeu), jeu.lire("hBoite")), (ETAT_SCRIPT, 0))
    jeu.attendre(40)
    v.verifier("puis le texte s'ouvre", (etat(jeu), jeu.lire("hBoite")), (ETAT_SCRIPT, 1))
    e.fin()


def test_lancer_un_script_sans_parleur(v):
    # LancerScript (appelee par d'autres modules) : A = banque, HL = adresse ; tourner QUI_PARLEUR ne fait rien
    script = tourner(QUI_PARLEUR, DIR_DROITE) + dire("essai_court") + [SC_FIN]
    e = Essai([th.entree(th.P_HABITANT, 2, 2, regard=th.BAS)], {ADR_ESSAI: script})
    jeu = e.jeu
    th.appeler(jeu, "LancerScript", A=BANQUE_SCRIPTS, HL=ADR_ESSAI)
    jeu.attendre(60)
    v.verifier("le script est lance", (etat(jeu), jeu.lire("hBoite")), (ETAT_SCRIPT, 1))
    v.verifier("pas de parleur", jeu.lire("wScriptParleur"), RIEN)
    v.verifier("personne n'a ete tourne", regards(jeu, 1), [DIR_BAS])
    finir_script(jeu)
    v.verifier("fin : exploration", etat(jeu), ETAT_EXPLORATION)
    e.fin()


# ---------- « vers le joueur » : le calcul, dans les quatre sens ----------

def test_regard_vers_le_joueur_calcul(v):
    # habitant : colonne 8, ligne 8 -> x 64 a 79, y 64 a 79
    e = Essai([th.entree(th.P_HABITANT, 8, 8)])
    jeu = e.jeu
    entree = jeu.adresse("wPresents")
    cas = [("gendarme a droite, colle", 76, 64, DIR_DROITE),
           ("gendarme a gauche, colle", 52, 64, DIR_GAUCHE),
           ("gendarme au-dessus, colle", 68, 48, DIR_HAUT),
           ("gendarme en dessous, colle", 68, 72, DIR_BAS),
           ("gendarme loin en diagonale, plus loin a droite", 140, 100, DIR_DROITE),
           ("gendarme loin en diagonale, plus loin en bas", 90, 125, DIR_BAS),
           ("gendarme loin en diagonale, plus loin a gauche", 0, 100, DIR_GAUCHE),
           ("gendarme loin en haut a gauche, plus loin en haut", 40, 0, DIR_HAUT)]
    for nom, x, y, attendu in cas:
        m = jeu.pb.memory
        m[jeu.adresse("hJoueurX")] = x
        m[jeu.adresse("hJoueurY")] = y
        res = th.appeler(jeu, "RegardVersJoueur", HL=entree)
        v.verifier(nom, res["A"], attendu)
    e.fin()
