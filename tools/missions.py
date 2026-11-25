#!/usr/bin/env python3
"""Module « missions » (ticket T19) : les donnees d'une mission, ecrites en texte, deviennent des donnees assembleur.

L'auteur ecrit dans donnees/missions/*.txt (un fichier par chapitre ou par theme). Une mission = un bloc :

    ; une ligne qui commence par « ; » est un commentaire (les lignes vides sont ignorees)
    [panneau_ecole]                  le nom (minuscules, chiffres, _) : il devient la constante M_PANNEAU_ECOLE
    numero 24                        0 a 24 : la place de la mission dans la sauvegarde (jamais deux fois le meme)
    titre Le panneau tombé           le titre, 16 caracteres au plus (T98 : la limite du carnet ; ecran de fin, carnet)
    points 4                         le nombre de points d'attention de la mission : 4 a 8 (doc 02, 3.5)
    seuils 2 3                       (facultatif) points pour « Bon travail » (niveau 2), puis pour « Excellent
                                     travail » (niveau 3). Sans cette ligne : niveau 3 = tous les points sauf un,
                                     niveau 2 = au moins la moitie, niveau 1 sinon (la regle du doc 02)
    script Bourg06Nadia              le script qui prend la mission (le label Script_Bourg06Nadia doit exister dans src/)
    etape 1 Écouter Nadia            les etapes, numerotees 1, 2, 3... sans trou (8 au plus) : le texte court du
                                     carnet, 18 caracteres au plus
    note 1 Panneau à terre 8h        (facultatif) les notes que le carnet peut recevoir, 4 au plus, 18 caracteres
    bilan 3 Tout est juste ! | Un compte rendu | comme on les aime.
                                     la phrase de bilan de Marchand pour chaque niveau (1, 2 et 3, obligatoires) :
                                     1 a 3 lignes separees par « | », 18 caracteres au plus par ligne
    drapeaux panneau_pris panneau_rendu
                                     (T37, facultatif) la PLAGE de drapeaux de la mission : le premier et le dernier, par leur
                                     nom (donnees/drapeaux.txt). « Rejouer » les baisse tous, et seulement ceux-la. Sans cette
                                     ligne la mission ne peut pas etre rejouee. L'outil des episodes (tools/episodes.py) verifie
                                     que la plage se suit dans une meme moitie du fichier des drapeaux et que deux missions ne
                                     se partagent aucun drapeau.
    depart BOURG-06 12 10            (T37, facultatif) ou l'on reprend la mission en la rejouant : l'ecran, puis la colonne et la
                                     ligne de la case des pieds du heros (une case libre, a cote de qui donne la mission)

Les trois textes d'appreciation (« Excellent travail », « Bon travail », « Travail correct ») sont les memes pour toutes
les missions : ils sont dans src/fin_mission.asm.

Ce que l'outil ECRIT dans le dossier de sortie (jamais suivi par git) :
  missions.inc   NB_MISSIONS, les constantes M_xxx, TableMissions (banque 0 : 9 octets par numero de mission :
                 points, seuil du niveau 2, seuil du niveau 3, nombre d'etapes, nombre de notes, adresse du
                 script, adresse des textes), et les textes de chaque mission (banque MISSIONS_BANQUE) :
                 titre, bilans, etapes, notes, tous finis par 0 (les lignes d'un bilan sont separees par TXT_LIGNE).

Il REFUSE (message en francais : fichier, ligne, limite) : une mission mal formee (ligne inconnue, ligne en double,
rubrique absente), un nom ou un numero deja pris, un numero hors de 0 a 39, un titre, une etape, une note ou une ligne de
bilan trop longue, un nombre de points hors de 4 a 8, des seuils qui ne vont pas de 1 jusqu'au nombre de points,
des etapes qui ne se suivent pas, un niveau de bilan manquant, un caractere absent de la police, un script
dont le label n'existe pas.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402
import police as police_mod  # noqa: E402
from dessins import ErreurDessin, Source  # noqa: E402

MISSIONS_MAX = 40            # missions du jeu : numeros 0 a 39 (T63 ; la sauvegarde en garde 2 x 40 octets)
TITRE_MAX = 16               # T98 : caracteres du TITRE. Le carnet (page 5 : P5_MISSION_MAX, wCarnetTitre : CARNET_LIGNE - 1) coupe a 16 ;
                             # l'outil refusait 18 et le titre etait coupe a l'ecran. Maintenant l'erreur arrive a la compilation.
LIGNE_MAX = 18               # caracteres d'une etape, d'une note, d'une ligne de bilan (le carnet les passe sur 2 lignes de 16 ; le bilan a 18 colonnes)
POINTS_MIN, POINTS_MAX = 4, 8
ETAPES_MAX = 8
NOTES_MAX = 4
BILAN_LIGNES_MAX = 3
MISSIONS_BANQUE = 1          # la banque 1 : « code moins pressé : titre, carnet, sauvegarde, fin de mission » (doc 07)
# T65 : une SECONDE banque pour les textes des missions : BANQUE_MISSIONS_SUITE (src/materiel.inc, banque 32). Une mission est
# rangee en entier dans une seule des deux. On remplit la banque 1 jusqu'a PLACE_BANQUE_PREMIERE octets (le reste de la banque
# 1 est le code de l'ecran de fin de mission et de la demonstration : rgblink refuse un debordement), puis la suite.
PLACE_BANQUE_PREMIERE = 14336    # octets de textes de mission dans la banque 1 (16 384 - 2 048 gardes pour son code)
PLACE_BANQUE_SUITE = 16384       # octets de textes de mission dans la banque de la suite (elle ne contient rien d'autre)
SUITE_DRAPEAU = 0x8000           # bit 15 d'une adresse de textes : « la mission est dans la seconde banque » (une adresse
                                 # de banque ROM est toujours entre $4000 et $7FFF : ce bit est libre). Meme valeur que
                                 # SUITE_DRAPEAU de src/materiel.inc ; le moteur le retire en lisant (MissionTextes).
TXT_FIN = dict(police_mod.CONTROLES)["FIN"]
TXT_LIGNE = dict(police_mod.CONTROLES)["LIGNE"]
ENTETE = "; Fichier fabrique par tools/missions.py - ne pas modifier a la main.\n"

RE_BLOC = re.compile(r"^\[([^\]]*)\]\s*$")
RE_NUMERO = re.compile(r"^\d+$")
RE_ECRAN = re.compile(r"^[A-Z][A-Z0-9]*-\d\d$")
NOM_DRAPEAU = re.compile(r"^[a-z][a-z0-9_]*$")


class Mission:
    def __init__(self, nom, src, n):
        self.nom, self.src, self.ligne_fichier = nom, src, n
        self.numero = None
        self.titre = None
        self.points = None
        self.seuils = None            # (niveau 2, niveau 3) ou None : regle du doc 02
        self.script = None
        self.etapes = {}              # numero -> (texte, ligne du fichier)
        self.notes = {}
        self.bilans = {}              # niveau -> liste de lignes
        self.drapeaux = None          # T37 : (nom du premier drapeau, nom du dernier) ou None
        self.depart = None            # T37 : (identifiant d'ecran, colonne, ligne) ou None

    @property
    def constante(self):
        return "M_" + self.nom.upper()


def seuils_par_defaut(points):
    """La regle du doc 02 : niveau 3 = tous les points ou tous sauf un ; niveau 2 = au moins la moitie."""
    return (points + 1) // 2, max(points - 1, 1)


def niveau(points_gagnes, seuil2, seuil3):
    """Le niveau (1 a 3) obtenu : la meme regle que le jeu (src/missions.asm, CmdFinMission)."""
    if points_gagnes >= seuil3:
        return 3
    if points_gagnes >= seuil2:
        return 2
    return 1


def _ascii(s):
    import unicodedata
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode("ascii")


def _texte(police, texte, src, n, quoi, maxi):
    """Controle la longueur et les caracteres d'un texte court. Rend ses octets."""
    texte = texte.strip()
    if not texte:
        raise src.erreur(n, f"{quoi} vide")
    if len(texte) > maxi:
        raise src.erreur(n, f"{quoi} de {len(texte)} caractères, le maximum est {maxi} : « {texte} »")
    try:
        return police.encoder(texte)
    except ErreurDessin as e:
        raise src.erreur(n, f"{quoi} : {e} (dans « {texte} »)")


def _scripts_connus(dossier_src, dossier_scripts=None):
    """Les labels Script_xxx ecrits dans les fichiers .asm du dossier src et (T84) de donnees/scripts/."""
    connus = set()
    chemins = glob.glob(os.path.join(dossier_src, "*.asm"))
    if dossier_scripts:
        chemins += glob.glob(os.path.join(dossier_scripts, "*.asm"))
    for chemin in chemins:
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                m = re.match(r"^(Script_[A-Za-z0-9_]+):", ligne)
                if m:
                    connus.add(m.group(1))
    return connus


def lire_fichier(chemin, police, racine):
    """Lit un fichier de missions. Rend la liste des Mission (controlees une par une)."""
    src = Source(chemin, racine)
    missions = []
    m = None
    vus = set()            # rubriques deja lues dans la mission en cours

    def fermer(n):
        nonlocal m
        if m is None:
            return
        for rub, nom in (("numero", "numero"), ("titre", "titre"), ("points", "points"), ("script", "script")):
            if rub not in vus:
                raise src.erreur(m.ligne_fichier, f"mission « {m.nom} » : il manque la ligne « {nom} »")
        if not m.etapes:
            raise src.erreur(m.ligne_fichier, f"mission « {m.nom} » : il faut au moins une ligne « etape 1 ... »")
        for k in range(1, len(m.etapes) + 1):
            if k not in m.etapes:
                raise src.erreur(m.ligne_fichier, f"mission « {m.nom} » : l'étape {k} manque (les étapes se suivent : 1, 2, 3...)")
        for k in range(1, len(m.notes) + 1):
            if k not in m.notes:
                raise src.erreur(m.ligne_fichier, f"mission « {m.nom} » : la note {k} manque (les notes se suivent : 1, 2, 3...)")
        for k in (1, 2, 3):
            if k not in m.bilans:
                raise src.erreur(m.ligne_fichier, f"mission « {m.nom} » : il manque la ligne « bilan {k} ... » "
                                                  "(un bilan pour chaque niveau : 1, 2 et 3)")
        if m.seuils is None:
            m.seuils = seuils_par_defaut(m.points)
        s2, s3 = m.seuils
        if not 1 <= s2 <= s3 <= m.points:
            raise src.erreur(m.ligne_fichier, f"mission « {m.nom} » : seuils {s2} et {s3} : il faut 1 <= seuil du niveau 2 <= "
                                              f"seuil du niveau 3 <= {m.points} points")
        missions.append(m)
        m = None

    with open(chemin, encoding="utf-8") as f:
        brutes = f.read().splitlines()
    for n, brute in enumerate(brutes, 1):
        ligne = brute.strip()
        if not ligne or ligne.startswith(";"):
            continue
        bloc = RE_BLOC.match(ligne)
        if bloc:
            fermer(n)
            nom = bloc.group(1).strip()
            if not nom:
                raise src.erreur(n, "« [] » : il manque le nom de la mission")
            m = Mission(dessins.lire_nom(nom, src, n, "nom de mission"), src, n)
            vus = set()
            continue
        if m is None:
            raise src.erreur(n, f"« {ligne} » : du texte avant le premier « [nom] » (chaque mission commence par une ligne [nom_de_la_mission])")
        mots = ligne.split(None, 1)
        cle, reste = mots[0].lower(), (mots[1].strip() if len(mots) > 1 else "")
        if cle in ("numero", "titre", "points", "seuils", "script", "drapeaux", "depart"):
            if cle in vus:
                raise src.erreur(n, f"la ligne « {cle} » est écrite deux fois dans la mission « {m.nom} »")
            vus.add(cle)
        if cle == "numero":
            if not RE_NUMERO.match(reste) or not 0 <= int(reste) < MISSIONS_MAX:
                raise src.erreur(n, f"numéro « {reste} » : un nombre de 0 à {MISSIONS_MAX - 1}")
            m.numero = int(reste)
        elif cle == "titre":
            m.titre = reste
            m.titre_octets = _texte(police, reste, src, n, "titre", TITRE_MAX)
        elif cle == "points":
            if not RE_NUMERO.match(reste) or not POINTS_MIN <= int(reste) <= POINTS_MAX:
                raise src.erreur(n, f"points « {reste} » : un nombre de {POINTS_MIN} à {POINTS_MAX} (doc 02, section 3.5)")
            m.points = int(reste)
        elif cle == "seuils":
            vals = reste.split()
            if len(vals) != 2 or not all(RE_NUMERO.match(v) for v in vals):
                raise src.erreur(n, "seuils : deux nombres, « seuils 2 3 » (points pour le niveau 2, puis pour le niveau 3)")
            m.seuils = (int(vals[0]), int(vals[1]))
        elif cle == "script":
            if not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", reste):
                raise src.erreur(n, f"script « {reste} » : le nom après « Script_ », en lettres et chiffres (par exemple Bourg06Nadia)")
            m.script = reste
        elif cle == "drapeaux":
            noms = reste.split()
            if len(noms) != 2 or not all(NOM_DRAPEAU.match(x) for x in noms):
                raise src.erreur(n, "drapeaux : deux noms de drapeau, « drapeaux premier dernier » (le premier et le dernier de la "
                                    "mission, tels qu'ils sont dans donnees/drapeaux.txt)")
            m.drapeaux = (noms[0], noms[1])
        elif cle == "depart":
            vals = reste.split()
            if len(vals) != 3 or not (RE_ECRAN.match(vals[0]) and RE_NUMERO.match(vals[1]) and RE_NUMERO.match(vals[2])):
                raise src.erreur(n, "depart : « depart ECRAN colonne ligne », par exemple « depart BOURG-06 12 10 » "
                                    "(l'identifiant de l'écran, puis la case des pieds du héros)")
            m.depart = (vals[0], int(vals[1]), int(vals[2]))
        elif cle in ("etape", "note"):
            mots2 = reste.split(None, 1)
            if len(mots2) != 2 or not RE_NUMERO.match(mots2[0]):
                raise src.erreur(n, f"« {cle} » : écrire « {cle} <numéro> <texte> »")
            k = int(mots2[0])
            table, maxi = (m.etapes, ETAPES_MAX) if cle == "etape" else (m.notes, NOTES_MAX)
            if not 1 <= k <= maxi:
                raise src.erreur(n, f"{cle} {k} : les numéros vont de 1 à {maxi}")
            if k in table:
                raise src.erreur(n, f"{cle} {k} est écrite deux fois dans la mission « {m.nom} »")
            octets = _texte(police, mots2[1], src, n, cle if cle == "note" else "étape", LIGNE_MAX)
            table[k] = (mots2[1].strip(), octets)
        elif cle == "bilan":
            mots2 = reste.split(None, 1)
            if len(mots2) != 2 or mots2[0] not in ("1", "2", "3"):
                raise src.erreur(n, "bilan : écrire « bilan <niveau 1, 2 ou 3> ligne 1 | ligne 2 | ligne 3 »")
            k = int(mots2[0])
            if k in m.bilans:
                raise src.erreur(n, f"bilan {k} est écrit deux fois dans la mission « {m.nom} »")
            lignes = [x.strip() for x in mots2[1].split("|")]
            if len(lignes) > BILAN_LIGNES_MAX:
                raise src.erreur(n, f"bilan {k} : {len(lignes)} lignes, le maximum est {BILAN_LIGNES_MAX}")
            m.bilans[k] = [(x, _texte(police, x, src, n, f"ligne du bilan {k}", LIGNE_MAX)) for x in lignes]
        else:
            raise src.erreur(n, f"ligne incomprise : « {ligne} » (rubriques : numero, titre, points, seuils, script, etape, note, bilan, drapeaux, depart)")
    fermer(len(brutes))
    return missions


def charger_missions(donnees, dossier=None, police=None, dossier_src=None):
    """Lit donnees/missions/*.txt (ou `dossier`), controle tout. Rend la liste des Mission, triee par numero.
    `dossier_src` : le dossier src/ (pour verifier que les scripts existent) ; None = ne pas verifier."""
    racine = os.path.dirname(os.path.abspath(donnees))
    if police is None:
        police = police_mod.charger_police(donnees)
    dossier = dossier or os.path.join(donnees, "missions")
    fichiers = sorted(f for f in os.listdir(dossier) if f.endswith(".txt")) if os.path.isdir(dossier) else []
    par_nom, par_numero = {}, {}
    liste = []
    connus = _scripts_connus(dossier_src, os.path.join(donnees, "scripts")) if dossier_src else None
    for f in fichiers:
        for m in lire_fichier(os.path.join(dossier, f), police, racine):
            if m.nom in par_nom:
                av = par_nom[m.nom]
                raise m.src.erreur(m.ligne_fichier, f"la mission « {m.nom} » existe déjà ({av.src.court} ligne {av.ligne_fichier})")
            if m.numero in par_numero:
                av = par_numero[m.numero]
                raise m.src.erreur(m.ligne_fichier, f"le numéro {m.numero} est déjà pris par la mission « {av.nom} » "
                                                    f"({av.src.court} ligne {av.ligne_fichier})")
            if connus is not None and "Script_" + m.script not in connus:
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : le script « Script_{m.script} » n'existe dans aucun "
                                                    "fichier de donnees/scripts/ ni de src/ (écrire « Script_" + m.script + ": » dans donnees/scripts/<mission>.asm)")
            par_nom[m.nom], par_numero[m.numero] = m, m
            liste.append(m)
    liste.sort(key=lambda x: x.numero)
    return liste


# ---------------------------------------------------------------- assembleur
def _octets_asm(octets):
    return ["    db " + ", ".join(f"${b:02X}" for b in octets[i:i + 16]) for i in range(0, len(octets), 16)]


def _chaine(etiquette, octets, commentaire):
    return [f"{etiquette}:   ; {commentaire}"] + _octets_asm(bytes(octets) + bytes((TXT_FIN,)))


def asm_missions(liste):
    nb = (liste[-1].numero + 1) if liste else 0
    banque_de, tailles = rangement(liste)
    o = [ENTETE, "; Les missions (doc 02 3.4 et 3.5, doc 07 4.4).",
         "; TableMissions : 9 octets par numero de mission (une entree a zero = pas de mission a ce numero) :",
         ";   +0 points d'attention   +1 seuil du niveau 2   +2 seuil du niveau 3   +3 nombre d'etapes   +4 nombre de notes",
         ";   +5 adresse du script (banque BANQUE_SCRIPTS ; bit 15 leve = banque BANQUE_SCRIPTS_SUITE)",
         ";   +7 adresse des textes (banque MISSIONS_BANQUE ; bit 15 leve = banque BANQUE_MISSIONS_SUITE) : on lit par MissionTextes",
         "; Les textes d'une mission : 16 octets de pointeurs (voir MT_xxx dans src/script.inc), puis les chaines,",
         "; chacune finie par 0 ; les lignes d'un bilan sont separees par TXT_LIGNE.", "",
         f"DEF NB_MISSIONS EQU {nb}",
         f"DEF MISSIONS_BANQUE EQU {MISSIONS_BANQUE}"]
    for m in liste:
        o.append(f"DEF {m.constante} EQU {m.numero}")
    o += ["", 'SECTION "TableMissions", ROM0', "",
          "EXPORT TableMissions, TableMissionsFin   ; visibles dans le fichier .sym (tests)",
          "TableMissions:"]
    par_numero = {m.numero: m for m in liste}
    for k in range(nb):
        m = par_numero.get(k)
        if m is None:
            o.append(f"    ds 9, 0                         ; {k} : (aucune mission)")
        else:
            o.append(f"    db {m.points}, {m.seuils[0]}, {m.seuils[1]}, {len(m.etapes)}, {len(m.notes)}"
                     f"       ; {k} : {m.nom} (points, seuils 2 et 3, etapes, notes)")
            o.append(f"    dw Script_{m.script} + ((BANK(Script_{m.script}) == BANQUE_SCRIPTS_SUITE) * SUITE_DRAPEAU), "
                     f"Mission_{m.nom} + ((BANK(Mission_{m.nom}) == BANQUE_MISSIONS_SUITE) * SUITE_DRAPEAU)")
    o += ["TableMissionsFin:", ""]
    for suite in (False, True):
        ici = [m for m in liste if (banque_de[m.nom] == "suite") == suite]
        if not ici:
            continue
        o += [f'SECTION "MissionsTextes{"Suite" if suite else ""}", ROMX, BANK[{"BANQUE_MISSIONS_SUITE" if suite else "MISSIONS_BANQUE"}]', ""]
        for m in ici:
            o += _asm_textes_mission(m)
    return "\n".join(o)


def taille_textes(m):
    """Octets que prennent en ROM les textes d'une mission : 16 pointeurs de 2 octets, puis chaque chaine et son 0 final."""
    n = 2 * (1 + 3 + ETAPES_MAX + NOTES_MAX)
    n += len(m.titre_octets) + 1
    for k in (1, 2, 3):
        n += sum(len(oc) for _, oc in m.bilans[k]) + max(0, len(m.bilans[k]) - 1) + 1
    n += sum(len(oc) + 1 for _, oc in m.etapes.values())
    n += sum(len(oc) + 1 for _, oc in m.notes.values())
    return n


def rangement(liste):
    """T65 : {nom de mission: "premiere" ou "suite"}. Dans l'ordre des numeros, on remplit la banque MISSIONS_BANQUE jusqu'a
    PLACE_BANQUE_PREMIERE octets, puis la banque de la suite (on ne revient jamais en arriere). Une mission ne coupe pas une
    banque. Rend aussi {banque: octets pris}. Refuse ce qui ne tient pas dans les deux."""
    banque_de, pris = {}, {"premiere": 0, "suite": 0}
    place = {"premiere": PLACE_BANQUE_PREMIERE, "suite": PLACE_BANQUE_SUITE}
    courante = "premiere"
    for m in liste:
        t = taille_textes(m)
        if pris[courante] + t > place[courante] and courante == "premiere":
            courante = "suite"
        if pris[courante] + t > place[courante]:
            raise ErreurDessin(f"les textes des missions ne tiennent pas dans les banques {MISSIONS_BANQUE} et BANQUE_MISSIONS_SUITE "
                               f"({sum(pris.values()) + t} octets, la mission « {m.nom} » ne rentre plus : "
                               f"{place['premiere']} + {place['suite']} octets de place)")
        banque_de[m.nom] = courante
        pris[courante] += t
    return banque_de, pris


def _asm_textes_mission(m):
    o = []
    o.append(f"EXPORT Mission_{m.nom}")
    o.append(f"; {m.nom} : numero {m.numero}, {_ascii(m.titre)}")
    o.append(f"Mission_{m.nom}:")
    o.append(f"    dw Mission_{m.nom}_titre")
    for k in (1, 2, 3):
        o.append(f"    dw Mission_{m.nom}_bilan{k}")
    for k in range(1, ETAPES_MAX + 1):
        o.append(f"    dw Mission_{m.nom}_etape{k}" if k in m.etapes else "    dw 0")
    for k in range(1, NOTES_MAX + 1):
        o.append(f"    dw Mission_{m.nom}_note{k}" if k in m.notes else "    dw 0")
    o += _chaine(f"Mission_{m.nom}_titre", m.titre_octets, _ascii(m.titre))
    for k in (1, 2, 3):
        octets = bytearray()
        for i, (_, oc) in enumerate(m.bilans[k]):
            if i:
                octets.append(TXT_LIGNE)
            octets += oc
        o += _chaine(f"Mission_{m.nom}_bilan{k}", octets, "bilan " + str(k) + " : " + " / ".join(_ascii(t) for t, _ in m.bilans[k]))
    for k, (t, oc) in sorted(m.etapes.items()):
        o += _chaine(f"Mission_{m.nom}_etape{k}", oc, f"etape {k} : {_ascii(t)}")
    for k, (t, oc) in sorted(m.notes.items()):
        o += _chaine(f"Mission_{m.nom}_note{k}", oc, f"note {k} : {_ascii(t)}")
    o.append("")
    return o


def fabriquer(donnees, sortie, dossier_src=None):
    liste = charger_missions(donnees, dossier_src=dossier_src)
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "missions.inc"), "w", encoding="utf-8") as f:
        f.write(asm_missions(liste))
    print(f"missions : {len(liste)} mission(s) ({', '.join(m.nom for m in liste) or 'aucune'})")
    return liste


def main(argv):
    if len(argv) not in (3, 4):
        print("usage : missions.py <dossier donnees> <dossier de sortie> [<dossier src>]", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2], argv[3] if len(argv) == 4 else None)
    except ErreurDessin as e:
        print(f"ERREUR (missions) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
