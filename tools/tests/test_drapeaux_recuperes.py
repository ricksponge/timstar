"""T101 : des drapeaux propres de plus pour les missions (tools/drapeaux.py, src/materiel.inc, donnees/drapeaux.txt).

Avant : un script n'atteint que les decalages propres 0 a 126 ; le moteur en gardait 32 (0 a 31) pour un seul drapeau ; les
missions de l'eleve n'avaient plus que ce qui reste apres le decalage 115. Maintenant PLAGE_MOTEUR_PROPRE est resserree et la
place rendue (PLAGE_AVENTURE_BIS, decalages 4 a 31) s'ouvre pour l'aventure d'un personnage quand sa premiere zone est pleine.
RIEN ne change : ni le format de la sauvegarde (SVP_DRAPEAUX fait toujours 32 octets), ni le format d'un script, ni le numero
d'un drapeau deja declare.

1. L'outil (sans emulateur) : au dela de l'ancienne limite, les drapeaux passent (zone BIS) ; au dela de la nouvelle, refus ;
   les drapeaux deja declares du vrai fichier ne bougent pas ; une mission a cheval sur les deux zones est refusee ; une mission
   dans la zone BIS est acceptee.
2. Le jeu (PyBoy), de bout en bout : un script pose et lit des drapeaux de la zone BIS (et le dernier de la zone principale),
   on sauvegarde, on eteint, on rallume : ils sont la ; « Rejouer » baisse ceux de la mission et eux seuls.
Aucun numero du jeu n'est recopie : plages, tailles et octets de sauvegarde sont lus a la source.
"""
import os
import shutil
import sys

from outils import Jeu, RACINE, lire_constantes
import test_drapeaux as td
import test_rejouer as tr
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import drapeaux  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
MAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"(?:PLAGE|MOITIE)_[A-Z0-9_]+")
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVP_[A-Z_]+")

PROPRE0 = MAT["MOITIE_PROPRE_DEBUT"]
DEBUT_PRINCIPALE = MAT["PLAGE_AVENTURE_DEBUT"] - PROPRE0              # premier decalage de l'aventure
FIN_PRINCIPALE = drapeaux.PROPRES_MAX                                  # le dernier decalage nomme par un script + 1
DEBUT_BIS = MAT["PLAGE_AVENTURE_BIS_DEBUT"] - PROPRE0
NB_BIS = MAT["PLAGE_AVENTURE_BIS_NB"]
PLACE_PRINCIPALE = FIN_PRINCIPALE - DEBUT_PRINCIPALE                   # ce que l'AVANT permettait a un personnage
# ticket PLACE : la 3e zone (zone haute) : les octets ZONE_HAUTE_OCTET a 127 sont des propres de decalage ZONE_HAUTE_DECALAGE et +
HAUT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ZONE_HAUTE_[A-Z]+")
OCTET_HAUT, DECALAGE_HAUT, NB_HAUT = HAUT["ZONE_HAUTE_OCTET"], HAUT["ZONE_HAUTE_DECALAGE"], HAUT["ZONE_HAUTE_NB"]
PLACE_TOTALE = PLACE_PRINCIPALE + NB_BIS + NB_HAUT


def se_nomme_dans_un_script(octet):
    """Un octet qu'une commande de script peut ecrire pour un propre : 128 a 254, ou la zone haute (ZONE_HAUTE_OCTET a 127)."""
    return 128 <= octet <= 254 or OCTET_HAUT <= octet <= 127


def charge(texte):
    with td.DonneesDrapeaux() as c:
        c.ecrire(texte)
        return drapeaux.charger(c.donnees)


def liste(qui, n, depart=0):
    return f"@propre {qui}\n" + "".join(f"{qui[0]}{i:03d}  Le propre {i}.\n" for i in range(depart, depart + n))


# ---------------------------------------------------------------- 1. l'outil

def test_la_place_rendue_est_reelle(v):
    v.verifier("le moteur n'a plus que quelques places, l'aventure et sa zone BIS se touchent sans trou ni chevauchement",
               (MAT["PLAGE_MOTEUR_PROPRE_DEBUT"] + MAT["PLAGE_MOTEUR_PROPRE_NB"], MAT["PLAGE_AVENTURE_BIS_DEBUT"]
                + MAT["PLAGE_AVENTURE_BIS_NB"]), (MAT["PLAGE_AVENTURE_BIS_DEBUT"], MAT["PLAGE_AVENTURE_DEBUT"]))
    v.verifier("la zone BIS tient dans ce qu'un script atteint (decalage < 127)", DEBUT_BIS + NB_BIS <= DEBUT_PRINCIPALE, True)
    v.verifier("le drapeau d'essai du moteur a encore sa place", MAT["PLAGE_MOTEUR_PROPRE_NB"] >= 1, True)


def test_un_personnage_depasse_l_ancienne_limite(v):
    d = charge(liste("gendarme", PLACE_TOTALE))
    octets = [x.octet for x in d.values()]
    v.verifier(f"{PLACE_TOTALE} propres passent (l'ancienne limite etait {PLACE_PRINCIPALE})", len(d), PLACE_TOTALE)
    v.verifier("les premiers suivent l'aventure, comme avant",
               octets[:PLACE_PRINCIPALE], list(range(drapeaux.BIT_PROPRE + DEBUT_PRINCIPALE, drapeaux.BIT_PROPRE + FIN_PRINCIPALE)))
    v.verifier("les suivants prennent la zone BIS, dans l'ordre",
               octets[PLACE_PRINCIPALE:PLACE_PRINCIPALE + NB_BIS],
               list(range(drapeaux.BIT_PROPRE + DEBUT_BIS, drapeaux.BIT_PROPRE + DEBUT_BIS + NB_BIS)))
    v.verifier("puis la zone haute (ticket PLACE) : les octets ZONE_HAUTE_OCTET a 127, dans l'ordre",
               octets[PLACE_PRINCIPALE + NB_BIS:], list(range(OCTET_HAUT, OCTET_HAUT + NB_HAUT)))
    v.verifier("... ce sont les decalages propres qui suivent le dernier de la zone principale (numeros qui se suivent)",
               [x.numero - PROPRE0 for x in list(d.values())[PLACE_PRINCIPALE + NB_BIS:]],
               list(range(DECALAGE_HAUT, DECALAGE_HAUT + NB_HAUT)))
    v.verifier("tous les octets sont differents et un script les nomme (128 a 254 ou zone haute)",
               (len(set(octets)), all(se_nomme_dans_un_script(o) for o in octets)), (PLACE_TOTALE, True))
    v.verifier("aucun octet de la zone haute n'est un commun nomme (les communs s'arretent avant)",
               min(o for o in octets if o < 128) >= drapeaux.NB_MAX, True)
    v.verifier("aucun ne marche sur le drapeau d'essai du moteur", drapeaux.BIT_PROPRE + 0 in octets, False)
    v.verifier("les zones sont marquees 0, 1 puis 2",
               (d["g000"].zone, d[f"g{PLACE_PRINCIPALE:03d}"].zone, d[f"g{PLACE_PRINCIPALE + NB_BIS:03d}"].zone), (0, 1, 2))
    with td.DonneesDrapeaux() as c:
        c.ecrire(liste("gendarme", PLACE_TOTALE + 1))
        try:
            drapeaux.charger(c.donnees)
        except Exception as e:                                  # ErreurDessin
            msg = str(e)
            v.verifier("un de plus que la nouvelle limite : refuse, et le message nomme la zone",
                       ("trop de drapeaux propres" in msg, "ZONE_HAUTE" in msg), (True, True))
        else:
            v.verifier("un de plus que la nouvelle limite : refuse", False, True)


def test_les_autres_personnages_ont_les_memes_places(v):
    d = charge(liste("gendarme", PLACE_TOTALE) + liste("eleve", PLACE_TOTALE))
    v.verifier("deux personnages, les memes octets (chacun sa copie)",
               [d[f"g{i:03d}"].octet for i in range(PLACE_TOTALE)], [d[f"e{i:03d}"].octet for i in range(PLACE_TOTALE)])


def test_les_vrais_drapeaux_ne_bougent_pas_et_le_vrai_fichier_en_gagne(v):
    """Compatibilite des sauvegardes : un drapeau deja declare garde son numero ; les nouveaux (ajoutes a la fin) vont plus loin."""
    reel = drapeaux.charger(DONNEES)
    texte = open(os.path.join(DONNEES, drapeaux.FICHIER), encoding="utf-8").read()
    for qui in ("eleve", "gendarme", "educatrice", "rouxy"):
        deja = sum(1 for x in reel.values() if x.qui == qui)
        reste = PLACE_TOTALE - deja
        suite = "\n@propre %s\n" % qui + "".join(f"zz_{qui}_{i:03d}  Un de plus.\n" for i in range(reste))
        d = charge(texte + suite)
        v.verifier(f"{qui} : le vrai fichier + {reste} drapeaux passent ({deja} declares)", len(d), len(reel) + reste)
        v.verifier(f"{qui} : aucun drapeau declare n'a change de numero ni d'octet",
                   [(n, x.numero, x.octet) for n, x in reel.items()], [(n, d[n].numero, d[n].octet) for n in reel])
        nouveaux = [d[f"zz_{qui}_{i:03d}"].octet for i in range(reste)]
        v.verifier(f"{qui} : les nouveaux sont des octets propres tous differents, jamais deja pris par ce personnage",
                   (len(set(nouveaux)), set(nouveaux) & {x.octet for x in reel.values() if x.qui in (qui, "tous")}), (reste, set()))
        if nouveaux:
            v.verifier(f"{qui} : tous se nomment dans un script (128 a 254, ou la zone haute)",
                       all(se_nomme_dans_un_script(o) for o in nouveaux), True)
        try:
            charge(texte + suite + f"zz_{qui}_trop  Un de trop.\n")
        except Exception:
            v.verifier(f"{qui} : un de trop est refuse", True, True)
        else:
            v.verifier(f"{qui} : un de trop est refuse", False, True)


def test_les_missions_et_la_zone_bis(v):
    """Une mission se rejoue sur une plage de numeros qui se suivent : tout dans une zone, sinon refus clair."""
    vieux = tr.DRAPEAUX_ESSAI
    tr.DRAPEAUX_ESSAI = "@propre gendarme\n" + "".join(f"g{i:03d}  Le propre {i}.\n" for i in range(PLACE_PRINCIPALE + 6))
    try:
        dernier_p = f"g{PLACE_PRINCIPALE - 1:03d}"
        premier_b, dernier_b = f"g{PLACE_PRINCIPALE:03d}", f"g{PLACE_PRINCIPALE + 5:03d}"
        r = tr.table_d_essai(("un", 0, f"drapeaux g000 {dernier_p}"), ("deux", 1, f"drapeaux {premier_b} {dernier_b}"))
        v.verifier("mission dans la zone principale : 1re entree", r[0][:3], (PLACE_PRINCIPALE, 1, DEBUT_PRINCIPALE))
        v.verifier("mission dans la zone BIS : le decalage du premier est DEBUT_BIS", r[1][:3], (6, 1, DEBUT_BIS))
        tr.refus_table(v, "mission a cheval sur les deux zones", [("un", 0, f"drapeaux {dernier_p} {premier_b}")],
                       "deux zones", dernier_p, premier_b)
    finally:
        tr.DRAPEAUX_ESSAI = vieux


# ---------------------------------------------------------------- 2. le jeu

def octet_bis(k):
    return drapeaux.BIT_PROPRE + DEBUT_BIS + k


DERNIER_PRINCIPAL = drapeaux.BIT_PROPRE + FIN_PRINCIPALE - 1          # le dernier octet qu'un script nomme (254)
VOISIN_MOTEUR = drapeaux.BIT_PROPRE + DEBUT_BIS - 1                   # le dernier decalage du moteur (juste sous la zone BIS)


def propres(jeu, i):
    return jeu.pb.memory[jeu.adresse("wSauvePerso") + SV["SVP_DRAPEAUX"] + i]


def leve(jeu, decalage):
    return bool(propres(jeu, decalage // 8) & (1 << (decalage % 8)))


def test_de_bout_en_bout_poser_lire_sauver_reprendre_rejouer(v):
    # un script : il pose les NB_BIS drapeaux de la zone BIS, le dernier de la zone principale et le dernier du moteur ;
    # puis `si` sur le premier et sur le dernier de la zone BIS : si ils sont vus leves, le commun 5 reste leve.
    pose = [td.poser_(octet_bis(k)) for k in range(NB_BIS)] + [td.poser_(DERNIER_PRINCIPAL), td.poser_(VOISIN_MOTEUR)]
    script = td.monter(pose + [td.poser_(5), ("si", octet_bis(0), "a"), td.oter_(5), ":a",
                               ("si", octet_bis(NB_BIS - 1), "b"), td.oter_(5), ":b", td.FIN])
    e = td.essai_un_parleur(script)
    jeu = e.jeu
    v.verifier("avant : aucun drapeau propre", [propres(jeu, i) for i in range(32)], [0] * 32)
    td.lancer_et_finir(jeu)
    for k in range(NB_BIS):
        if not leve(jeu, DEBUT_BIS + k):
            v.verifier(f"poser : le drapeau BIS {k} est leve", False, True)
            break
    else:
        v.verifier(f"poser : les {NB_BIS} drapeaux de la zone BIS sont leves dans le bloc du personnage", True, True)
    v.verifier("... le dernier de la zone principale et le dernier du moteur aussi",
               (leve(jeu, FIN_PRINCIPALE - 1), leve(jeu, DEBUT_BIS - 1)), (True, True))
    v.verifier("... et rien d'autre : ni le drapeau d'essai du moteur, ni les places de l'aventure du milieu",
               [leve(jeu, i) for i in list(range(0, DEBUT_BIS - 1)) + list(range(DEBUT_BIS + NB_BIS, FIN_PRINCIPALE - 1))],
               [False] * (DEBUT_BIS - 1 + FIN_PRINCIPALE - 1 - DEBUT_BIS - NB_BIS))
    v.verifier("si a lu les drapeaux de la zone BIS (premier et dernier) : le commun 5 est reste leve",
               jeu.pb.memory[jeu.adresse("wDrapeaux")] & 0x20, 0x20)
    avant = [propres(jeu, i) for i in range(32)]
    appeler(jeu, "SauverPartie")
    ram = jeu.eteindre()
    shutil.rmtree(e.dossier, ignore_errors=True)

    # on rallume : la sauvegarde rend les memes octets (le format n'a pas change)
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("apres extinction et reprise : les 32 octets de drapeaux propres sont les memes",
               [propres(jeu2, i) for i in range(32)], avant)
    v.verifier("... et TesterOctet les voit (premier, dernier de la zone BIS, dernier de la zone principale)",
               [appeler(jeu2, "TesterOctet", A=o)["nz"] for o in (octet_bis(0), octet_bis(NB_BIS - 1), DERNIER_PRINCIPAL)],
               [True, True, True])
    ram2 = jeu2.eteindre()

    # rejouer : une mission dont la plage est TOUTE la zone BIS
    banque, adr = tr.lire_symboles()["TableRejouer"]
    entree = adr + tr.RJ["RJ_TAILLE"] * tr.M_PANNEAU
    dossier, chemin = tr.rom_modifiee({(banque, entree): [NB_BIS, 1, DEBUT_BIS, 255, 0, 0]})
    try:
        jeu3 = Jeu(rom=chemin, ram=ram2)
        jeu3.attendre(200)
        tr.pret_pour(jeu3, tr.M_PANNEAU, 1)
        v.verifier("avant rejouer : les octets de la sauvegarde sont revenus", [propres(jeu3, i) for i in range(32)], avant)
        v.verifier("rejouer : accepte", appeler(jeu3, "RejouerMission", A=tr.M_PANNEAU)["carry"], False)
        attendu = list(avant)
        for k in range(NB_BIS):
            d = DEBUT_BIS + k
            attendu[d // 8] &= ~(1 << (d % 8)) & 255
        v.verifier("rejouer baisse les drapeaux de la zone BIS et eux seuls (le dernier de la zone principale et le dernier du "
                   "moteur restent)", [propres(jeu3, i) for i in range(32)], attendu)
        v.verifier("... le dernier de la zone principale est toujours leve", leve(jeu3, FIN_PRINCIPALE - 1), True)
        jeu3.fin()
    finally:
        shutil.rmtree(dossier, ignore_errors=True)
