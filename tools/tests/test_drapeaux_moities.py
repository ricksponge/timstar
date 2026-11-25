"""T29 : les drapeaux en deux moities, 256 communs et 256 propres au personnage joue
(src/drapeaux.asm, tools/drapeaux.py, donnees/drapeaux.txt).

1. L'outil (sans emulateur) : il decide la moitie et l'octet de drapeau ; il fait respecter les plages (lues dans
   src/materiel.inc) ; il refuse un script qui cite un drapeau propre d'une autre aventure.
2. L'emulateur : les trois jeux de routines (commun, propre, octet) ; une commande de script `poser` / `si` sur un
   drapeau propre touche le bloc du personnage ; avec les VRAIES touches du carnet, un drapeau propre pose par le
   gendarme est vu baisse par Rouxy et retrouve au retour, un drapeau commun est vu par les deux.
Aucun numero du jeu n'est recopie : plages, octets de sauvegarde, personnages, constantes DR_ sont lus a la source.
"""
import os
import shutil
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes
import test_drapeaux as td
import test_scripts as ts
from test_changement import changer_vers, lu
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import drapeaux  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
MAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"(?:PLAGE|MOITIE)_[A-Z0-9_]+")
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SV[CP]_[A-Z_]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
DR = lire_constantes(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), r"DR_[A-Z0-9_]+")
GENDARME, ROUXY = HEROS["HEROS_GENDARME"], HEROS["HEROS_ROUXY"]
PROPRE = DR["DR_MOTEUR_PROPRE_ESSAI"]       # le vrai drapeau propre de donnees/drapeaux.txt (octet 128 +)


def refus(v, nom, texte, morceaux):
    with td.DonneesDrapeaux() as c:
        c.ecrire(texte)
        try:
            drapeaux.charger(c.donnees)
        except ErreurDessin as e:
            msg = str(e)
            v.verifier(f"{nom} : refusé", True, True)
            for m in morceaux:
                v.verifier(f"{nom} : le message dit « {m} »", m in msg, True)
            return
    v.verifier(f"{nom} : refusé", False, True)


def charge(texte):
    with td.DonneesDrapeaux() as c:
        c.ecrire(texte)
        return drapeaux.charger(c.donnees)


# ---------------------------------------------------------------- 1. l'outil

def test_l_outil_decide_la_moitie_et_l_octet(v):
    d = charge("c0  Un commun.\n@propre tous\nmoteur  Un propre au moteur.\n@propre gendarme\ng0  Propre au gendarme.\n"
               "g1  Un autre.\n@propre eleve\ne0  Propre a l'eleve.\n@commun\nc1  Un commun apres.\n")
    v.verifier("les communs gardent leur rang (les propres n'en prennent pas)", (d["c0"].numero, d["c1"].numero), (0, 1))
    v.verifier("un commun : l'octet est le numéro, bit 7 baissé", (d["c0"].octet, d["c1"].octet, d["c0"].propre), (0, 1, False))
    debut = MAT["MOITIE_PROPRE_DEBUT"]
    moteur = MAT["PLAGE_MOTEUR_PROPRE_DEBUT"] - debut
    aventure = MAT["PLAGE_AVENTURE_DEBUT"] - debut
    v.verifier("« tous » : première place de PLAGE_MOTEUR_PROPRE", (d["moteur"].numero, d["moteur"].octet),
               (debut + moteur, drapeaux.BIT_PROPRE + moteur))
    v.verifier("un personnage : première place de PLAGE_AVENTURE", (d["g0"].numero, d["g0"].octet),
               (debut + aventure, drapeaux.BIT_PROPRE + aventure))
    v.verifier("le suivant du même personnage prend la place d'après", d["g1"].octet, d["g0"].octet + 1)
    v.verifier("un autre personnage a les MÊMES numéros (chacun a sa copie)", d["e0"].octet, d["g0"].octet)
    v.verifier("qui a posé quoi", (d["moteur"].qui, d["g0"].qui, d["e0"].qui, d["c1"].qui), ("tous", "gendarme", "eleve", None))
    v.verifier("tout propre des deux premieres zones a le bit 7 levé, tout commun non (la zone haute : voir test_drapeaux_recuperes)",
               [bool(x.octet & drapeaux.BIT_PROPRE) == x.propre for x in d.values()], [True] * len(d))
    v.verifier("le bit de l'outil est le bit 7 de TesterOctet (les communs et la zone haute en dessous)", drapeaux.BIT_PROPRE, 0x80)


def test_l_outil_fait_respecter_les_plages(v):
    n_moteur = MAT["PLAGE_MOTEUR_PROPRE_NB"]
    tous = "@propre tous\n" + "".join(f"m{i:02d}  Le propre {i}.\n" for i in range(n_moteur))
    d = charge(tous)
    v.verifier("PLAGE_MOTEUR_PROPRE pleine : passe", len(d), n_moteur)
    v.verifier("... et le dernier est le dernier de la plage",
               d[f"m{n_moteur - 1:02d}"].numero, MAT["PLAGE_MOTEUR_PROPRE_DEBUT"] + n_moteur - 1)
    refus(v, "un propre « tous » de trop", tous + "mtrop  De trop.\n", ["trop de drapeaux propres", "tous", "PLAGE_MOTEUR_PROPRE",
                                                                         f"ligne {n_moteur + 2}"])
    # PLAGE_AVENTURE : un script atteint au plus 127 decalages ; l'aventure commence apres le moteur
    # T101 : + la zone BIS (PLAGE_AVENTURE_BIS), ouverte quand la premiere est pleine (voir test_drapeaux_recuperes.py)
    # ticket PLACE : + la zone haute (octets ZONE_HAUTE_OCTET a 127), ouverte quand la zone BIS est pleine
    place = sum(drapeaux.places_aventure())
    g = "@propre gendarme\n" + "".join(f"g{i:03d}  Le propre {i}.\n" for i in range(place))
    v.verifier("PLAGE_AVENTURE : tout ce qu'un script atteint passe", len(charge(g)), place)
    refus(v, "un propre « gendarme » de trop", g + "gtrop  De trop.\n", ["trop de drapeaux propres", "gendarme", "ZONE_HAUTE"])
    refus(v, "@propre sans personnage", "@propre\nx  Un.\n", ["@propre", "ligne 1"])
    refus(v, "@propre d'un inconnu", "@propre pirate\nx  Un.\n", ["pirate", "inconnu", "gendarme"])
    refus(v, "directive inconnue", "@partout\nx  Un.\n", ["@partout", "inconnue"])
    refus(v, "@commun avec un mot", "@commun gendarme\nx  Un.\n", ["inconnue"])


def src_essai(fichiers):
    tmp = tempfile.mkdtemp(prefix="t29-src-")
    for nom, texte in fichiers.items():
        with open(os.path.join(tmp, nom), "w", encoding="utf-8") as f:
            f.write(texte)
    return tmp


def verifie_src(fichiers, d):
    tmp = src_essai(fichiers)
    try:
        return drapeaux.verifier_sources(d, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_l_outil_refuse_un_script_qui_lit_un_drapeau_propre_d_une_autre_aventure(v):
    d = charge("commun  Un commun.\n@propre tous\nmoteur  Un propre du moteur.\n@propre gendarme\nbadge_g  Au gendarme.\n"
               "@propre eleve\ncahier_e  A l'eleve.\n")
    ok = "; AVENTURE: gendarme\n    si DR_BADGE_G, .la\n    poser DR_COMMUN\n    oter DR_MOTEUR\n.la\n    fin\n"
    v.verifier("un script du gendarme lit un drapeau propre du gendarme, un commun et un propre « tous »",
               verifie_src({"scripts_g.asm": ok}, d), 1)
    v.verifier("un fichier sans aventure peut citer communs et propres « tous »",
               verifie_src({"moteur.asm": "    poser DR_COMMUN\n    si DR_MOTEUR, .la\n.la\n"}, d), 1)
    v.verifier("un drapeau propre cité seulement en commentaire ne compte pas",
               verifie_src({"a.asm": "    poser DR_COMMUN ; DR_CAHIER_E ne se lit pas ici\n"}, d), 1)
    for nom, texte, morceaux in (
            ("script du gendarme qui lit celui de l'élève", "; AVENTURE: gendarme\n    si DR_CAHIER_E, .la\n.la\n",
             ["a.asm ligne 2", "DR_CAHIER_E", "propre à l'aventure « eleve »", "gendarme"]),
            ("fichier sans aventure qui lit un propre de personnage", "    si DR_BADGE_G, .la\n.la\n",
             ["a.asm ligne 1", "DR_BADGE_G", "sans ligne « ; AVENTURE"]),
            ("aventure inconnue", "; AVENTURE: pirate\n    fin\n", ["a.asm ligne 1", "pirate", "inconnu"])):
        try:
            verifie_src({"a.asm": texte}, d)
        except ErreurDessin as e:
            msg = str(e)
            v.verifier(f"{nom} : refusé", True, True)
            for m in morceaux:
                v.verifier(f"{nom} : le message dit « {m} »", m in msg, True)
        else:
            v.verifier(f"{nom} : refusé", False, True)


def test_les_vrais_fichiers_respectent_les_moities(v):
    d = drapeaux.charger(DONNEES)
    v.verifier("le drapeau propre d'essai existe, propre à tous", (d["moteur_propre_essai"].qui, d["moteur_propre_essai"].propre),
               ("tous", True))
    v.verifier("DR_ = l'octet : bit 7 levé, dans PLAGE_MOTEUR_PROPRE",
               (PROPRE & 0x80, 256 + (PROPRE & 0x7F) >= MAT["PLAGE_MOTEUR_PROPRE_DEBUT"],
                256 + (PROPRE & 0x7F) < MAT["PLAGE_MOTEUR_PROPRE_DEBUT"] + MAT["PLAGE_MOTEUR_PROPRE_NB"]), (0x80, True, True))
    # les 15 drapeaux du jalon 1 restent COMMUNS et a leur numero (arbitrage de T29)
    for nom, numero in (("bourg01_habitant_vu", 0), ("bourg04_lea_vue", 1), ("bourg04_girard_venu", 2), ("doudou_fini", 13)):
        v.verifier(f"{nom} : commun, numéro {numero}", (d[nom].propre, d[nom].numero, d[nom].octet), (False, numero, numero))
    v.verifier("les communs nommés restent dans les plages communes ouvertes (avant les coffres)",
               max(x.numero for x in d.values() if not x.propre) < MAT["PLAGE_COFFRES_DEBUT"], True)
    v.verifier("tous les fichiers de src/ passent la verification des aventures", drapeaux.verifier_sources(d, SRC) > 5, True)


# ---------------------------------------------------------------- 2. l'emulateur

def propres(jeu, i=0):
    return jeu.pb.memory[jeu.adresse("wSauvePerso") + SV["SVP_DRAPEAUX"] + i]


def commun(jeu, i=0):
    return jeu.pb.memory[jeu.adresse("wDrapeaux") + i]


def nz(jeu, routine, numero):
    return appeler(jeu, routine, A=numero)["nz"]


def test_les_trois_jeux_de_routines(v):
    jeu = Jeu()
    jeu.attendre(200)
    # commun : comme avant T29, numero 0 a 255 (ici 200 : une moitie d'octet que TesterOctet n'atteint pas)
    appeler(jeu, "PoserDrapeau", A=200)
    v.verifier("PoserDrapeau 200 : bit 0 de l'octet 25 des communs", commun(jeu, 25), 0x01)
    v.verifier("... TesterDrapeau le voit, pas le 201", (nz(jeu, "TesterDrapeau", 200), nz(jeu, "TesterDrapeau", 201)), (True, False))
    v.verifier("... le bloc du personnage n'est pas touché", propres(jeu, 25), 0)
    # propre : decalage 0 a 255
    appeler(jeu, "PoserPropre", A=9)
    appeler(jeu, "PoserPropre", A=255)
    v.verifier("PoserPropre 9 et 255 : octet 1 bit 1, octet 31 bit 7 de SVP_DRAPEAUX", (propres(jeu, 1), propres(jeu, 31)), (0x02, 0x80))
    v.verifier("... les communs ne bougent pas", (commun(jeu, 1), commun(jeu, 31)), (0, 0))
    v.verifier("TesterPropre les voit, pas le voisin", (nz(jeu, "TesterPropre", 9), nz(jeu, "TesterPropre", 8)), (True, False))
    appeler(jeu, "OterPropre", A=9)
    v.verifier("OterPropre 9 le baisse, 255 reste", (propres(jeu, 1), propres(jeu, 31)), (0, 0x80))
    # octet de drapeau : bit 7 baisse = commun, leve = propre de decalage octet - 128
    appeler(jeu, "PoserOctet", A=PROPRE)
    appeler(jeu, "PoserOctet", A=5)
    v.verifier("PoserOctet DR_PROPRE : un propre ; PoserOctet 5 : un commun",
               (propres(jeu, (PROPRE & 0x7F) // 8) >> ((PROPRE & 0x7F) % 8) & 1, commun(jeu, 0)), (1, 0x20))
    v.verifier("TesterOctet les voit", (nz(jeu, "TesterOctet", PROPRE), nz(jeu, "TesterOctet", 5)), (True, True))
    v.verifier("... et ne confond pas : l'octet 127 (commun) et l'octet 254 (propre 126) sont baissés",
               (nz(jeu, "TesterOctet", 127), nz(jeu, "TesterOctet", 254)), (False, False))
    appeler(jeu, "OterOctet", A=PROPRE)
    v.verifier("OterOctet DR_PROPRE le baisse, le commun 5 reste", (nz(jeu, "TesterOctet", PROPRE), nz(jeu, "TesterOctet", 5)),
               (False, True))


def test_un_script_pose_et_lit_un_drapeau_propre(v):
    """Les commandes poser / si / oter prennent l'octet de drapeau : un propre va dans le bloc du personnage."""
    d = PROPRE
    # poser DR_PROPRE ; si DR_PROPRE .la (saute par-dessus oter 5 : 5 reste leve) ; oter 5 ; .la : fin
    script = td.monter([td.poser_(d), td.poser_(5), ("si", d, "la"), td.oter_(5), ":la", td.FIN])
    e = td.essai_un_parleur(script)
    jeu = e.jeu
    v.verifier("avant : rien", (propres(jeu, (d & 0x7F) // 8), commun(jeu, 0)), (0, 0))
    td.lancer_et_finir(jeu)
    v.verifier("poser DR_PROPRE : le bit est dans le bloc du personnage", propres(jeu, (d & 0x7F) // 8) >> ((d & 0x7F) % 8) & 1, 1)
    v.verifier("... et les communs n'ont que le drapeau 5 (le propre n'y est pas tombe)", commun(jeu, 0), 0x20)
    v.verifier("si DR_PROPRE a vu le drapeau leve : le saut a eu lieu, oter 5 n'a pas eu lieu", commun(jeu, 0) & 0x20, 0x20)
    e.fin()


def test_un_drapeau_propre_est_vu_a_zero_par_un_autre_personnage(v):
    """Avec les vraies touches du carnet : gendarme -> Rouxy -> gendarme."""
    jeu = Jeu()
    jeu.attendre(200)
    v.verifier("on commence par le gendarme", lu(jeu, "wHerosJoue"), GENDARME)
    appeler(jeu, "PoserOctet", A=PROPRE)                       # propre, pose par le gendarme
    appeler(jeu, "PoserOctet", A=7)                            # commun
    v.verifier("le gendarme voit les deux", (nz(jeu, "TesterOctet", PROPRE), nz(jeu, "TesterOctet", 7)), (True, True))
    changer_vers(jeu, ROUXY)
    v.verifier("Rouxy est joue", lu(jeu, "wHerosJoue"), ROUXY)
    v.verifier("Rouxy voit le propre du gendarme BAISSE", nz(jeu, "TesterOctet", PROPRE), False)
    v.verifier("... et tout son bloc de drapeaux propres est a zero", [propres(jeu, i) for i in range(32)], [0] * 32)
    v.verifier("Rouxy voit le commun leve", nz(jeu, "TesterOctet", 7), True)
    # Rouxy pose le meme drapeau propre : il ne change rien pour le gendarme
    appeler(jeu, "PoserOctet", A=PROPRE + 1)
    appeler(jeu, "PoserOctet", A=9)
    changer_vers(jeu, GENDARME)
    v.verifier("le gendarme est de retour", lu(jeu, "wHerosJoue"), GENDARME)
    v.verifier("il retrouve SON propre (garde dans son bloc)", nz(jeu, "TesterOctet", PROPRE), True)
    v.verifier("... et ne voit pas celui de Rouxy", nz(jeu, "TesterOctet", PROPRE + 1), False)
    v.verifier("le commun pose par Rouxy est vu par le gendarme, le sien aussi", (nz(jeu, "TesterOctet", 9), nz(jeu, "TesterOctet", 7)),
               (True, True))
    changer_vers(jeu, ROUXY)
    v.verifier("Rouxy retrouve le sien et pas celui du gendarme", (nz(jeu, "TesterOctet", PROPRE + 1), nz(jeu, "TesterOctet", PROPRE)),
               (True, False))
