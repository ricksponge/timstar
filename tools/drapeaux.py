#!/usr/bin/env python3
"""Module « drapeaux » (ticket T17) : la liste des drapeaux d'avancement devient des constantes assembleur.

Un drapeau est un fait que le jeu retient (« on a deja parle a Lea », « le boulanger est venu sur la
place »). L'auteur les declare dans UN seul fichier, donnees/drapeaux.txt, une ligne par drapeau :

    ; une ligne qui commence par « ; » est un commentaire (les lignes vides sont ignorees)
    bourg04_lea_vue    On a deja parle a Lea sur la place de la Mairie.
    ^ nom              ^ commentaire : une phrase qui dit ce que le drapeau retient (obligatoire)

Le NOM : lettres minuscules sans accent, chiffres et _ (il commence par une lettre). Il devient la
constante DR_<NOM> (en majuscules) : `poser DR_BOURG04_LEA_VUE` dans un script, `presence=bourg04_lea_vue`
ou `drapeau=bourg04_lea_vue` dans un fichier d'ecran (ecrits sans le DR_).

Le NUMERO d'un drapeau COMMUN est son rang parmi les communs du fichier, a partir de 0. REGLE : on AJOUTE les
nouveaux drapeaux a la FIN du fichier, on n'en retire pas et on ne change pas l'ordre, parce que la sauvegarde
(T21) range les drapeaux par numero.

T29 : LES DEUX MOITIES. Il y a 512 numeros : 0 a 255 COMMUNS (les quatre aventures les partagent ; gardes dans
SVC_DRAPEAUX), 256 a 511 PROPRES (chaque personnage a les siens ; gardes dans SVP_DRAPEAUX). Les quatre aventures
ont les MEMES numeros propres : elles ne se les disputent pas, chacune a sa copie. Dans donnees/drapeaux.txt, une
ligne `@commun` ou `@propre <qui>` change de moitie pour les drapeaux qui suivent (au debut : commun) :

    @propre tous        drapeaux du moteur propres a chaque personnage (rejouer, essais) : plage PLAGE_MOTEUR_PROPRE
    @propre gendarme    drapeaux de l'aventure du gendarme (eleve, educatrice, rouxy de meme) : plage PLAGE_AVENTURE
    @commun             retour aux drapeaux communs

LE FORMAT D'UN SCRIPT NE CHANGE PAS : le drapeau d'une commande (poser, oter, si, sinon, presence d'un ecran)
reste UN octet. Cet « octet de drapeau » est decide par l'outil et lu par TesterOctet / PoserOctet / OterOctet
(drapeaux.asm) : 0 a 63 = le drapeau COMMUN de ce numero (0 a 127 avant le ticket PLACE ; 64 a 127 sont la ZONE HAUTE, voir plus bas) ; 128 a 254 (bit 7 leve) = le drapeau PROPRE de numero
256 + (octet - 128). 255 reste « toujours » / « aucun ». DR_<NOM> vaut cet octet. Consequence : un script atteint
128 drapeaux communs (0 a 127) et 127 drapeaux propres par personnage (decalage 0 a 126, soit les numeros 256 a
382) ; le reste des deux moities (communs 128 a 255 : evenements, coffres ; propres 383 a 511) s'atteint depuis
l'assembleur, par TesterDrapeau / TesterPropre (numero en toutes lettres).

T101 : DEUX ZONES POUR L'AVENTURE. Un script n'atteint que les decalages propres 0 a 126. Le moteur n'en utilisait qu'un
(PLAGE_MOTEUR_PROPRE : 32 places reservees, 1 prise) : elle n'en garde que 4 et la place rendue devient PLAGE_AVENTURE_BIS
(decalages 4 a 31, 28 places). Les drapeaux `@propre <personnage>` se rangent d'abord dans PLAGE_AVENTURE (decalages 32 a 126, comme
avant : AUCUN numero deja declare ne bouge, la sauvegarde les range par numero), puis, quand elle est pleine, dans la zone BIS.
Total : 123 par personnage au lieu de 95. Une mission (ligne `drapeaux premier dernier`) tient dans UNE zone : a cheval, elle est
refusee (episodes.table_rejouer), parce que sa plage de numeros ne se suit plus.

TICKET PLACE (25 nov. 2026) : TROISIEME ZONE, la ZONE HAUTE. La place de l'eleve etait pleine (124 sur 124 : zone principale 95 +
zone BIS 29). Un script nomme 255 octets : 128 communs (0 a 127) et 127 propres (128 a 254). Mais seuls 44 communs servaient
(plus 1 evenement d'essai) : les octets 64 a 127 etaient reserves a des evenements qui n'existent pas. Ils designent maintenant les
drapeaux PROPRES de decalage 127 a 190 (src/materiel.inc : ZONE_HAUTE_OCTET, ZONE_HAUTE_DECALAGE, ZONE_HAUTE_NB ; src/drapeaux.asm :
AdresseOctet). 64 places de plus par personnage, dans le bloc de sauvegarde SVP_DRAPEAUX qui existe deja (256 bits) : aucun octet de
sauvegarde de plus, aucun numero deja declare ne bouge. L'outil y range les `@propre <personnage>` quand la zone BIS est pleine.
Prix : les communs n'ont plus que les octets 0 a 63, donc 2 evenements nommables dans un script (il n'y en a qu'un).

LES PLAGES sont lues dans src/materiel.inc (PLAGE_...) : les drapeaux `@propre tous` tiennent dans
PLAGE_MOTEUR_PROPRE, ceux d'un personnage dans PLAGE_AVENTURE ; les communs restent avant les coffres.

UNE AVENTURE NE LIT PAS CELLE D'UN AUTRE : un fichier de src/ (script de mission) qui cite un drapeau propre d'un
personnage doit porter, dans un commentaire, la ligne `; AVENTURE: gendarme` (le meme personnage). Un fichier d'une
autre aventure, ou sans cette ligne, est refuse. Les drapeaux communs et les `@propre tous` sont permis partout.

T51 : LES EVENEMENTS COMMUNS (un moment que plusieurs personnages peuvent vivre, chacun de son cote). Une ligne
`@evenement <nom> <commentaire>` dans donnees/drapeaux.txt reserve UN OCTET entier de PLAGE_EVENEMENTS (8 numeros
communs qui se suivent, dans l'ordre des declarations : le 1er evenement a PLAGE_EVENEMENTS_DEBUT) et fabrique ses 8 bits :
DR_<NOM>_VU_<PERSONNAGE> (« vecu par », un par personnage : gendarme, eleve, educatrice, rouxy) et DR_<NOM>_DETAIL0 a 3.
La convention est ecrite en tete de donnees/drapeaux.txt ; l'outil la fait respecter (voir verifier_evenements).

Ce que l'outil ECRIT dans le dossier de sortie (jamais suivi par git) :
  drapeaux.inc   DEF DR_<NOM> EQU numero pour chaque drapeau, et DR_NB (leur nombre)

Il REFUSE (message en francais : fichier, ligne) : (T51) un evenement sans octet commun libre, un 11e evenement (voir
Evenements.nommables), un script qui EXIGE un evenement vecu par un autre ; un nom invalide, un nom en double, un nom reserve
(toujours, aucun, nb), un drapeau sans commentaire, plus de NB_MAX drapeaux communs (64 depuis le ticket PLACE), plus de places propres que
la plage (voir plus haut), un `@propre` sans personnage ou avec un personnage inconnu, et, quand on lui donne le
dossier des sources, un symbole DR_xxx ecrit dans un fichier de src/ qui n'est pas un drapeau declare.
Les ecrans (tools/cartes.py) font la meme verification pour presence= et drapeau=.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dessins import ErreurDessin, Source  # noqa: E402

FICHIER = "drapeaux.txt"
# drapeaux COMMUNS nommes : octets 0 a ZONE_HAUTE_OCTET - 1 (64 depuis le ticket PLACE ; 128 avant) ; $FF = « toujours » / « aucun ».
# Les octets ZONE_HAUTE_OCTET a 127 designent des drapeaux PROPRES (la zone haute) : voir src/materiel.inc et src/drapeaux.asm.
BIT_PROPRE = 0x80        # octet de drapeau : bit 7 leve = drapeau PROPRE (T29). Meme chose dans src/drapeaux.asm.
PROPRES_MAX = 127        # drapeaux propres nommes par personnage : decalages 0 a 126 (l'octet 255 reste « toujours »)
QUI_TOUS = "tous"
SRC_DEFAUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "src")
RESERVES = ("toujours", "aucun", "nb", "max")
NOM_DRAPEAU = re.compile(r"^[a-z][a-z0-9_]*$")
# les symboles DR_ qui existent sans etre des drapeaux (definis dans ecrans.inc ou ici)
SYMBOLES_SPECIAUX = ("DR_TOUJOURS", "DR_AUCUN", "DR_NB", "DR_MAX")
# T51 : un script ne nomme que les communs 0 a NB_MAX - 1 (127 avant le ticket PLACE) : les evenements nommables sont ceux dont l'octet tient avant 128
# (NB_MAX - PLAGE_EVENEMENTS_DEBUT) // 8 = 2 (10 avant le ticket PLACE) : les derniers octets de la plage ne s'atteignent que par l'assembleur
DETAILS = 4                      # bits de detail d'un evenement ; les 4 autres sont les « vecu par » (un par personnage)
ENTETE = "; Fichier fabrique par tools/drapeaux.py - ne pas modifier a la main.\n"


def lire_def(chemin, motif):
    """{nom: entier} des lignes « DEF NOM EQU n » d'un fichier d'assembleur (les numeros ne sont jamais recopies ici)."""
    out = {}
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"\s*DEF\s+(%s)\s+EQU\s+(\d+)" % motif, ligne)
            if m:
                out[m.group(1)] = int(m.group(2))
    return out


def zone_haute(mat):
    """(premier octet de script, decalage propre de cet octet, nombre de places) de la zone haute ; (128, 0, 0) si absente."""
    return mat.get("ZONE_HAUTE_OCTET", 128), mat.get("ZONE_HAUTE_DECALAGE", 0), mat.get("ZONE_HAUTE_NB", 0)


def nb_communs_max(dossier_src=None):
    """Combien de drapeaux communs un script nomme : les octets 0 a ZONE_HAUTE_OCTET - 1 (le reste est la zone haute)."""
    return zone_haute(plages(dossier_src)[0])[0]


def plages(dossier_src=None):
    """Les plages (src/materiel.inc) et les personnages (src/heros.asm) : {PLAGE_X_DEBUT: n ...}, [noms des personnages]."""
    src = dossier_src or SRC_DEFAUT
    if not os.path.isfile(os.path.join(src, "materiel.inc")):
        src = SRC_DEFAUT                     # un petit dossier d'essai : on lit les plages du vrai src/
    mat = lire_def(os.path.join(src, "materiel.inc"), r"(?:PLAGE|MOITIE|ZONE_HAUTE)_[A-Z0-9_]+")
    if not os.path.isfile(os.path.join(src, "heros.asm")):
        src = SRC_DEFAUT
    heros = lire_def(os.path.join(src, "heros.asm"), r"HEROS_[A-Z]+")
    noms = [k[6:].lower() for k, _ in sorted(heros.items(), key=lambda kv: kv[1]) if k != "HEROS_NB"]
    return mat, noms


NB_MAX = nb_communs_max()   # lu dans src/materiel.inc (ZONE_HAUTE_OCTET) : jamais recopie


def places_aventure(dossier_src=None):
    """(zone principale, zone BIS, zone haute) : le nombre de drapeaux propres qu'un personnage peut declarer dans chacune.
    Lu dans src/materiel.inc : les tests et le controle de la place libre ne recopient jamais ces nombres."""
    mat, _ = plages(dossier_src)
    debut = mat["PLAGE_AVENTURE_DEBUT"] - mat["MOITIE_PROPRE_DEBUT"]
    principale = min(debut + mat["PLAGE_AVENTURE_NB"], PROPRES_MAX) - debut
    return principale, mat.get("PLAGE_AVENTURE_BIS_NB", 0), zone_haute(mat)[2]


class Drapeau:
    """numero : 0 a 255 (commun) ou 256 a 511 (propre) ; octet : ce que les commandes de script ecrivent (DR_<NOM>) ;
    qui : None (commun), « tous » (propre a chaque personnage, moteur) ou le nom du personnage (propre a son aventure)."""
    def __init__(self, nom, numero, commentaire, ligne, qui=None, octet=None):
        self.nom = nom
        self.numero = numero
        self.commentaire = commentaire
        self.ligne = ligne
        self.qui = qui
        self.octet = numero if octet is None else octet
        self.zone = 0            # T101 : 0 = zone principale de l'aventure, 1 = zone BIS (PLAGE_AVENTURE_BIS) ; PLACE : 2 = zone haute
        self.evenement = None    # T51 : (nom de l'evenement, « vu » ou « detail », personnage ou rang du detail)

    @property
    def propre(self):
        return self.qui is not None

    @property
    def symbole(self):
        return "DR_" + self.nom.upper()


def charger(donnees):
    """Lit donnees/drapeaux.txt et rend {nom: Drapeau}, dans l'ordre du fichier. Fichier absent = aucun drapeau."""
    chemin = os.path.join(donnees, FICHIER)
    if not os.path.isfile(chemin):
        return {}
    src = Source(chemin, os.path.dirname(os.path.abspath(donnees)))
    mat, personnages = plages()
    moitie_propre = mat["MOITIE_PROPRE_DEBUT"]
    # les places propres : « tous » au debut de la moitie, un personnage a partir de PLAGE_AVENTURE (decalages)
    debut_aventure = mat["PLAGE_AVENTURE_DEBUT"] - moitie_propre
    fin_aventure = min(debut_aventure + mat["PLAGE_AVENTURE_NB"], PROPRES_MAX)
    fin_moteur = mat["PLAGE_MOTEUR_PROPRE_DEBUT"] - moitie_propre + mat["PLAGE_MOTEUR_PROPRE_NB"]
    prochain = {QUI_TOUS: mat["PLAGE_MOTEUR_PROPRE_DEBUT"] - moitie_propre}
    for p in personnages:
        prochain[p] = debut_aventure
    # T101 : DEUX ZONES pour l'aventure d'un personnage : la principale (PLAGE_AVENTURE), puis, quand elle est pleine (un
    # script n'atteint pas au-dela du decalage 126), la zone BIS (PLAGE_AVENTURE_BIS, au-dessous : les places que le moteur
    # n'utilise plus). Les drapeaux deja declares ne bougent pas : la sauvegarde les range par numero.
    debut_bis = mat.get("PLAGE_AVENTURE_BIS_DEBUT", 0) - moitie_propre
    fin_bis = debut_bis + mat.get("PLAGE_AVENTURE_BIS_NB", 0)
    # TICKET PLACE : une 3e zone, la ZONE HAUTE : les decalages propres 127 a 190, qu'un script nomme par les octets 64 a 127
    # (ceux qui ne sont plus des communs ; src/materiel.inc, src/drapeaux.asm). Elle s'ouvre quand la zone BIS est pleine.
    haut_octet, haut_decalage, haut_nb = zone_haute(mat)
    fin_haut = haut_decalage + haut_nb
    en_bis = set()                     # les personnages dont la zone principale est pleine
    en_haut = set()                    # ... puis ceux dont la zone BIS est pleine aussi
    qui = None
    nb_communs = 0
    out = {}
    evenements = Evenements(mat, personnages)       # T51
    with open(chemin, encoding="utf-8") as f:
        for n, ligne in enumerate(f, 1):
            ligne = ligne.strip()
            if not ligne or ligne.startswith(";"):
                continue
            mots = ligne.split(None, 1)
            nom = mots[0]
            if nom.startswith("@"):
                reste = mots[1].split() if len(mots) > 1 else []
                if nom == "@commun" and not reste:
                    qui = None
                elif nom == "@evenement":
                    declarer_evenement(evenements, out, mots[1] if len(mots) > 1 else "", qui, nb_communs, src, n)
                elif nom == "@propre":
                    if len(reste) != 1:
                        raise src.erreur(n, "« @propre » veut un mot : « tous » (drapeaux du moteur) ou un personnage ("
                                            + ", ".join(personnages) + ")")
                    if reste[0] not in prochain:
                        raise src.erreur(n, f"« @propre {reste[0]} » : personnage inconnu (« tous » ou "
                                            + ", ".join(personnages) + ")")
                    qui = reste[0]
                else:
                    raise src.erreur(n, f"directive « {ligne} » inconnue : « @commun », « @propre <qui> » ou « @evenement <nom> <commentaire> »")
                continue
            if not NOM_DRAPEAU.match(nom):
                raise src.erreur(n, f"drapeau « {nom} » : lettres minuscules sans accent, chiffres et _ seulement, "
                                    "en commençant par une lettre")
            if nom in RESERVES:
                raise src.erreur(n, f"« {nom} » est un nom réservé (DR_{nom.upper()} existe déjà avec un autre sens)")
            if nom in out:
                raise src.erreur(n, f"le drapeau « {nom} » est déjà déclaré ligne {out[nom].ligne}")
            if len(mots) < 2:
                raise src.erreur(n, f"le drapeau « {nom} » n'a pas de commentaire : écrire, après le nom, "
                                    "une phrase qui dit ce qu'il retient")
            if qui is None:
                if nb_communs >= NB_MAX:
                    raise src.erreur(n, f"trop de drapeaux communs : {NB_MAX} au plus (numéros 0 à {NB_MAX - 1} : "
                                        "l'octet d'une commande de script ne va pas plus loin ; les numéros 128 à 255 sont "
                                        "ceux des événements et des coffres, qu'on atteint depuis l'assembleur)")
                if nb_communs in evenements.numeros:
                    raise src.erreur(n, f"le drapeau commun « {nom} » aurait le numéro {nb_communs}, déjà réservé à l'événement "
                                        f"« {evenements.numeros[nb_communs]} » (PLAGE_EVENEMENTS) : les drapeaux communs "
                                        "ordinaires tiennent avant la plage des événements, ou après la fin de la plage")
                out[nom] = Drapeau(nom, nb_communs, mots[1].strip(), n)
                nb_communs += 1
            else:
                decalage = prochain[qui]
                if qui != QUI_TOUS and qui not in en_bis and decalage == fin_aventure and fin_bis > debut_bis:
                    decalage = prochain[qui] = debut_bis              # T101 : la zone principale est pleine : zone BIS
                    en_bis.add(qui)
                if qui != QUI_TOUS and qui in en_bis and qui not in en_haut and decalage == fin_bis and haut_nb:
                    decalage = prochain[qui] = haut_decalage          # PLACE : la zone BIS est pleine : zone haute
                    en_haut.add(qui)
                zone = 2 if qui in en_haut else (1 if qui in en_bis else 0)
                limite = fin_moteur if qui == QUI_TOUS else (fin_haut if zone == 2 else (fin_bis if zone else fin_aventure))
                if decalage >= limite:
                    plage = ("PLAGE_MOTEUR_PROPRE" if qui == QUI_TOUS else
                             ("ZONE_HAUTE" if zone == 2 else ("PLAGE_AVENTURE_BIS" if zone else "PLAGE_AVENTURE")))
                    raise src.erreur(n, f"trop de drapeaux propres « {qui} » : la place s'arrête au décalage {limite - 1} "
                                        f"({plage} de src/materiel.inc ; un script nomme les décalages 0 à "
                                        f"{PROPRES_MAX - 1} par les octets 128 à 254, et la zone haute par les octets "
                                        f"{haut_octet} à 127)")
                prochain[qui] = decalage + 1
                octet = (haut_octet + decalage - haut_decalage) if zone == 2 else BIT_PROPRE + decalage
                out[nom] = Drapeau(nom, moitie_propre + decalage, mots[1].strip(), n, qui, octet)
                out[nom].zone = zone
    return out


class Evenements:
    """T51 : l'etat des evenements pendant la lecture de donnees/drapeaux.txt. numeros = {numero commun: nom de l'evenement}."""
    def __init__(self, mat, personnages):
        self.debut = mat["PLAGE_EVENEMENTS_DEBUT"]
        self.places = mat["PLAGE_EVENEMENTS_NB"] // 8            # 16 octets
        self.nommables = max(0, (NB_MAX - self.debut) // 8)       # 2 : l'octet d'un drapeau COMMUN va jusqu'a NB_MAX - 1 (zone haute au-dela)
        self.personnages = personnages
        self.noms = []
        self.numeros = {}


def declarer_evenement(ev, out, reste, qui, nb_communs, src, n):
    """`@evenement <nom> <commentaire>` : reserve un octet commun et fabrique ses 8 drapeaux (dans `out`)."""
    if qui is not None:
        raise src.erreur(n, "« @evenement » : un événement est COMMUN (les quatre aventures le partagent) : "
                            "l'écrire sous « @commun », pas sous « @propre »")
    mots = reste.split(None, 1)
    if len(mots) < 2:
        raise src.erreur(n, "« @evenement » veut un nom puis un commentaire : « @evenement fete_ecole Ce qui se passe… »")
    nom, commentaire = mots[0], mots[1].strip()
    if not NOM_DRAPEAU.match(nom) or nom in RESERVES:
        raise src.erreur(n, f"événement « {nom} » : lettres minuscules sans accent, chiffres et _ seulement, "
                            "en commençant par une lettre")
    if nom in ev.noms:
        raise src.erreur(n, f"l'événement « {nom} » est déjà déclaré")
    rang = len(ev.noms)
    if rang >= ev.nommables:
        raise src.erreur(n, f"trop d'événements : {ev.nommables} au plus. L'octet d'une commande de script ne va pas "
                            f"au-delà de {NB_MAX - 1} (T29) : les {ev.nommables} premiers octets de la plage "
                            f"(numéros {ev.debut} à {NB_MAX - 1}) se nomment dans un script ; les {ev.places - ev.nommables} "
                            "derniers ne s'atteignent que par l'assembleur (TesterDrapeau avec le numéro), "
                            "l'outil ne les déclare pas")
    debut = ev.debut + 8 * rang
    if nb_communs > debut:
        raise src.erreur(n, f"événement « {nom} » : pas d'octet commun libre : les drapeaux communs ordinaires vont déjà "
                            f"jusqu'au numéro {nb_communs - 1}, et l'octet de cet événement est {debut} à {debut + 7} "
                            f"(PLAGE_EVENEMENTS commence à {ev.debut}). Il faut moins de {ev.debut} drapeaux communs "
                            "ordinaires avant la plage")
    bits = [("vu", p, f"{nom}_vu_{p}", f"vécu par {p}") for p in ev.personnages]
    bits += [("detail", i, f"{nom}_detail{i}", f"détail {i}") for i in range(DETAILS)]
    if len(bits) != 8:
        raise src.erreur(n, f"{len(ev.personnages)} personnages + {DETAILS} détails ne tiennent pas dans un octet")
    for k, (genre, qui_ou_rang, nom_bit, quoi) in enumerate(bits):
        if nom_bit in out:
            raise src.erreur(n, f"« {nom_bit} » (bit de l'événement « {nom} ») est déjà déclaré ligne {out[nom_bit].ligne}")
        d = Drapeau(nom_bit, debut + k, f"[événement {nom}] {quoi} : {commentaire}", n)
        d.evenement = (nom, genre, qui_ou_rang)
        out[nom_bit] = d
        ev.numeros[debut + k] = nom
    ev.noms.append(nom)


# Les commandes de script qui font AVANCER l'histoire : les deux versions d'une variante doivent en faire autant
AVANCEMENT = ("poser", "oter", "mission", "etape", "note", "points", "fin_mission", "episode", "fin_episode", "coffre")
SAUTS = ("si", "sinon")
MARQUE_SUITE = re.compile(r";\s*SUITE\s*:\s*(\.?[A-Za-z_][A-Za-z0-9_]*)")


def _analyser_script(texte):
    """[(ligne, etiquette ou None, commande ou None, [arguments], commentaire)] d'un fichier d'assembleur ; une etiquette
    locale « .x » est rangee sous « <global>.x »."""
    out, global_ = [], ""
    for n, brut in enumerate(texte.split("\n"), 1):
        code, _, com = brut.partition(";")
        if not code.strip():
            continue
        if not code[0].isspace():
            m = re.match(r"(\.?[A-Za-z_][A-Za-z0-9_]*)", code)
            if not m or m.group(1).upper() in ("SECTION", "INCLUDE", "MACRO", "DEF", "ENDM", "ASSERT", "EXPORT"):
                continue
            nom = m.group(1)
            if nom.startswith("."):
                nom = global_ + nom
            else:
                global_ = nom
            out.append((n, nom, None, [], com))
            code = " " + code[m.end():].lstrip(":").strip()
            if not code.strip():
                continue
        mots = code.strip().split(None, 1)
        args = [a.strip() for a in mots[1].split(",")] if len(mots) > 1 else []
        out.append((n, None, mots[0].lower(), args, com))
    return out


def _etiquette(nom, instr, i):
    """Le nom complet d'une etiquette citee a l'instruction i : « .x » est local au dernier global avant i."""
    if not nom.startswith("."):
        return nom
    for _, e, _, _, _ in reversed(instr[:i]):
        if e and not e.startswith("."):
            return e.split(".")[0] + nom
    return nom


def _atteint(instr, depart, but, bits_evenements):
    """Toutes les routes depuis `depart` (indice) arrivent-elles a l'etiquette `but` ? Rend (oui, ensemble des
    commandes d'avancement croisees en route, ligne ou la route s'arrete)."""
    index = {e: k for k, (_, e, _, _, _) in enumerate(instr) if e}
    vus, avance, pile = set(), set(), [depart]
    while pile:
        k = pile.pop()
        while True:
            if k >= len(instr):
                return False, avance, instr[-1][0]
            if k in vus:
                break
            vus.add(k)
            ligne, etiq, cmd, args, _ = instr[k]
            if etiq:
                if etiq == but:
                    break
                k += 1
                continue
            if cmd in AVANCEMENT and not (cmd in ("poser", "oter") and args and args[0] in bits_evenements):
                avance.add((cmd, tuple(args)))
            if cmd in ("fin", "ret", "reti"):
                return False, avance, ligne
            if cmd == "aller":
                cible = _etiquette(args[0], instr, k)
                if cible == but:
                    break
                if cible not in index:
                    return False, avance, ligne
                k = index[cible]
                continue
            if cmd in SAUTS:
                cible = _etiquette(args[1], instr, k)
                if cible in index and cible != but:
                    pile.append(index[cible])
                elif cible not in index:
                    return False, avance, ligne
            k += 1
    return True, avance, 0


def verifier_evenements(drapeaux, dossier_src, racine=None, scripts=None):
    """T51 : la regle des evenements dans les scripts de src/. Rend le nombre de lectures verifiees.

    REGLE. Un script peut lire un bit d'evenement (`si` / `sinon` sur DR_<EV>_VU_<autre personnage> ou DR_<EV>_DETAIL<i>)
    SEULEMENT pour choisir une VARIANTE : la ligne porte la marque `; SUITE: .etiquette`, et les DEUX versions (celle
    qui saute, celle qui continue) doivent arriver a cette etiquette sans passer par `fin`, en faisant les memes
    commandes d'avancement (poser, oter, mission, etape, note, points, fin_mission, episode, fin_episode, coffre ; les
    bits d'evenement eux-memes sont exceptes). Ainsi la version par defaut (personne n'a vecu l'evenement) mene au
    meme endroit que la variante : un personnage ne peut jamais rester bloque parce qu'un autre n'a pas joue.
    Un personnage lit librement son PROPRE « vu » (fichier `; AVENTURE: <lui>`), et ne pose que le sien.
    LIMITES : seules les commandes de script sont lues (une lecture ecrite en assembleur par TesterDrapeau n'est pas
    vue) ; la regle controle la forme (les deux versions se rejoignent et avancent pareil), pas le sens du texte ;
    un texte de variante qui dirait « je t'attends » sans bloquer ne serait pas refuse.
    """
    par_symbole = {d.symbole: d for d in drapeaux.values() if d.evenement}
    if not par_symbole:
        return 0
    _, personnages = plages(dossier_src)
    nb = 0
    if not os.path.isdir(dossier_src):
        return nb
    for chemin in _fichiers_asm(dossier_src, scripts, (".asm",)):
        with open(chemin, encoding="utf-8") as fh:
            texte = fh.read()
        if "DR_" not in texte:
            continue
        src = Source(chemin, racine)
        aventure = None
        for ligne in texte.split("\n"):
            m = MARQUE_AVENTURE.match(ligne)
            if m:
                aventure = m.group(1).lower()
                break
        instr = _analyser_script(texte)
        index = {e: j for j, (_, e, _, _, _) in enumerate(instr) if e}
        for k, (n, etiq, cmd, args, com) in enumerate(instr):
            if etiq or cmd not in ("poser", "oter") + SAUTS:
                continue
            d = par_symbole.get(args[0]) if args else None
            if d is None:
                continue
            _, genre, qui_bit = d.evenement
            if cmd in ("poser", "oter"):
                if genre == "vu" and qui_bit != aventure:
                    ou = f"de l'aventure « {aventure} »" if aventure else "sans ligne « ; AVENTURE: <qui> »"
                    raise src.erreur(n, f"{d.symbole} dit « vécu par {qui_bit} » : seul un script de {qui_bit} "
                                        f"(« ; AVENTURE: {qui_bit} » en tête du fichier) le pose ou le baisse ; ce fichier est {ou}")
                continue
            nb += 1
            if genre == "vu" and qui_bit == aventure:
                continue                               # son propre « vu » : libre
            regle = ("un script ne peut lire un événement vécu par un autre personnage que pour choisir une VARIANTE, "
                     "avec une version par défaut qui se joue quand personne ne l'a vécu : écrire sur cette ligne "
                     "« ; SUITE: .etiquette » (l'endroit où les deux versions se rejoignent)")
            m = MARQUE_SUITE.search(";" + com)
            if not m:
                raise src.erreur(n, f"{cmd} {d.symbole} : {regle}")
            suite = _etiquette(m.group(1), instr, k)
            if suite not in index:
                raise src.erreur(n, f"{cmd} {d.symbole} : l'étiquette « {m.group(1)} » de « ; SUITE: » n'existe pas dans ce fichier")
            cible = _etiquette(args[1], instr, k)
            if cible not in index:
                raise src.erreur(n, f"{cmd} {d.symbole} : l'étiquette « {args[1]} » est inconnue dans ce fichier")
            if cible == suite:
                raise src.erreur(n, f"{cmd} {d.symbole} : la variante saute directement à « {m.group(1)} » : une variante "
                                    "doit jouer quelque chose avant de rejoindre la suite")
            bits = set(par_symbole)
            ok1, av1, l1 = _atteint(instr, k + 1, suite, bits)
            ok2, av2, l2 = _atteint(instr, index[cible], suite, bits)
            for ok, quelle, ligne in ((ok1, "la version qui continue", l1), (ok2, f"la version « {args[1]} »", l2)):
                if not ok:
                    raise src.erreur(n, f"{cmd} {d.symbole} : {quelle} n'arrive pas à « {m.group(1)} » (elle s'arrête "
                                        f"ligne {ligne}, par fin ou sans étiquette) : le script EXIGE que l'événement ait "
                                        f"été vécu. Règle : {regle}")
            if av1 != av2:
                txt = ", ".join(c + " " + ", ".join(a) for c, a in sorted(av1 ^ av2))
                raise src.erreur(n, f"{cmd} {d.symbole} : les deux versions ne font pas avancer pareil ({txt}) : "
                                    "la version par défaut doit poser les mêmes drapeaux, étapes, notes et points que la variante")
    return nb


def verifier_nom(drapeaux, nom, src, n, quoi="drapeau"):
    """Refuse un nom de drapeau (celui d'un ecran) qui n'est pas declare."""
    if nom not in drapeaux:
        raise src.erreur(n, f"{quoi} « {nom} » inconnu : le déclarer dans donnees/{FICHIER} "
                            "(une ligne : le nom, puis un commentaire)")


def _fichiers_asm(dossier_src, scripts, suffixes):
    """Les fichiers de src/ (sous-dossiers compris) et, depuis T84, ceux de donnees/scripts/ (`scripts`) : chemins complets, tries."""
    out = []
    for dossier in (dossier_src, scripts):
        if dossier and os.path.isdir(dossier):
            out += [os.path.join(r, f) for r, _, noms in os.walk(dossier) for f in noms if f.endswith(suffixes)]
    return sorted(out)


MARQUE_AVENTURE = re.compile(r"^\s*;\s*AVENTURE\s*:\s*([A-Za-z]+)\s*$")


def verifier_sources(drapeaux, dossier_src, racine=None, scripts=None):
    """Refuse un symbole DR_xxx ecrit dans src/**/*.asm ou src/**/*.inc sans drapeau declare, et (T29) un drapeau
    PROPRE d'un personnage cite par un fichier qui n'est pas de son aventure (ligne « ; AVENTURE: <qui> »).
    Rend le nombre de fichiers lus."""
    par_symbole = {d.symbole: d for d in drapeaux.values()}
    connus = set(par_symbole) | set(SYMBOLES_SPECIAUX)
    _, personnages = plages(dossier_src)
    nb = 0
    if not os.path.isdir(dossier_src):
        return nb
    # T25 : aussi les sous-dossiers de src/ (les pages du carnet : src/carnet/page1.asm ...)
    for chemin in _fichiers_asm(dossier_src, scripts, (".asm", ".inc")):
        nb += 1
        src = Source(chemin, racine)
        with open(chemin, encoding="utf-8") as fh:
            lignes = fh.read().split("\n")
        aventure = None
        for n, ligne in enumerate(lignes, 1):
            m = MARQUE_AVENTURE.match(ligne)
            if m:
                aventure = m.group(1).lower()
                if aventure not in personnages:
                    raise src.erreur(n, f"« ; AVENTURE: {m.group(1)} » : personnage inconnu ("
                                        + ", ".join(personnages) + ")")
                break
        for n, ligne in enumerate(lignes, 1):
            code = ligne.split(";")[0]
            for m in re.finditer(r"\bDR_[A-Z0-9_]+\b", code):
                if m.group(0) not in connus:
                    nom = m.group(0)[3:].lower()
                    raise src.erreur(n, f"le drapeau {m.group(0)} n'existe pas : le déclarer dans donnees/{FICHIER} "
                                        f"(une ligne : « {nom} » puis un commentaire)")
                d = par_symbole.get(m.group(0))
                if d is not None and d.qui not in (None, QUI_TOUS) and d.qui != aventure:
                    ou = f"de l'aventure « {aventure} »" if aventure else "sans ligne « ; AVENTURE: <qui> »"
                    raise src.erreur(n, f"le drapeau {m.group(0)} est propre à l'aventure « {d.qui} » : ce fichier est {ou}. "
                                        f"Une aventure ne lit pas les drapeaux propres d'une autre (écrire "
                                        f"« ; AVENTURE: {d.qui} » en tête du fichier si c'est bien un script de {d.qui})")
    return nb


def asm_drapeaux(drapeaux):
    o = [ENTETE, "; Un drapeau = un numero (son rang dans donnees/drapeaux.txt). Voir tools/drapeaux.py.", ""]
    o.append("; T29 : la valeur est l'OCTET DE DRAPEAU des commandes de script : commun sous ZONE_HAUTE_OCTET (src/materiel.inc), propre au personnage au-dessus (zone haute, puis 128 a 254).")
    for d in drapeaux.values():
        marque = f"[propre {d.qui}] " if d.propre else ""
        o.append(f"DEF {d.symbole} EQU {d.octet}".ljust(44) + f"; {marque}{d.commentaire}")
    o += ["", f"DEF DR_NB EQU {len(drapeaux)}".ljust(44) + "; nombre de drapeaux declares", ""]
    return "\n".join(o)


def fabriquer(donnees, sortie, dossier_src=None):
    drapeaux = charger(donnees)
    racine = os.path.dirname(os.path.abspath(donnees))
    if dossier_src:
        scripts = os.path.join(donnees, "scripts")              # T84 : un fichier de script par mission
        verifier_sources(drapeaux, dossier_src, racine, scripts)
        verifier_evenements(drapeaux, dossier_src, racine, scripts)      # T51
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "drapeaux.inc"), "w", encoding="utf-8") as f:
        f.write(asm_drapeaux(drapeaux))
    propres = sum(1 for d in drapeaux.values() if d.propre)
    bits_ev = sum(1 for d in drapeaux.values() if d.evenement)
    suite = f" (dont {bits_ev // 8} événement(s) de 8 bits)" if bits_ev else ""
    print(f"drapeaux : {len(drapeaux) - propres} commun(s) sur {NB_MAX} possibles{suite}, {propres} propre(s)")
    return drapeaux


def main(argv):
    if len(argv) not in (3, 4):
        print("usage : drapeaux.py <dossier donnees> <dossier de sortie> [<dossier src>]", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2], argv[3] if len(argv) == 4 else None)
    except ErreurDessin as e:
        print(f"ERREUR (drapeaux) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
