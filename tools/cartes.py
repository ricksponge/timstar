#!/usr/bin/env python3
"""Module « cartes » : un fichier texte par ecran (donnees/ecrans/*.txt) devient
des donnees assembleur (doc 07, section 4.2).

Il ecrit dans le dossier de sortie :
  ecrans.inc       constantes, les ecrans (banques de ROM 6 a 8, jamais la banque 0) et la table
                   des ecrans TableEcrans (banque 0 : 3 octets par ecran, pour que le chargeur la lise
                   sans changer de banque)
                   Il contient aussi, pour le chargeur d'ecran (src/ecran.asm) : TableZones (tuiles, blocs et
                   palettes de chaque zone), TableMorceaux (les morceaux 8x8 de chaque personnage) et
                   PalettesPersos.

Format d'un fichier d'ecran (« ; » = commentaire, lignes vides ignorees) :
  ecran BOURG-01                 identifiant ; le fichier s'appelle bourg-01.txt
  zone bourg                     zone dont on prend les blocs
  musique 0                      facultatif
  accent college_a               facultatif (T58) : nom d'un accent de palettes.txt pour la palette 6 de CET ecran ;
                                 sans cette ligne, l'ecran prend l'accent de sa zone
  nord aucun                     voisins : un identifiant d'ecran ou « aucun » (4 lignes obligatoires)
  est aucun
  sud aucun
  ouest aucun
  grille                         18 lignes de 20 lettres (une lettre = un bloc de la zone)
  ....................
  fin
  perso habitant 3 10 regard=bas attitude=immobile presence=toujours script=Nom
  porte 9 8 vers INT-01 10 16    case de la porte, ecran d'arrivee, case d'arrivee (T10 : voir valider_portes)
  declencheur 4 10 2 1 mode=marche drapeau=nom script=Nom
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402
import drapeaux as drapeaux_mod  # noqa: E402
from dessins import ErreurDessin, Source  # noqa: E402

LARGEUR, HAUTEUR = 20, 18
ECRAN_DEPART = "BOURG-01"          # l'ecran affiche au demarrage (jusqu'a T07)

# Numero d'un ecran = base de son prefixe + (son numero dans l'identifiant - 1).
# Stable : ajouter un ecran ne change jamais le numero des autres (il est dans la sauvegarde).
PREFIXES = {"BOURG": 0, "COT": 16, "D12": 32, "ORM": 48, "MOU": 64, "LAC": 80, "FOR": 96, "INT": 112}
ECRANS_PAR_PREFIXE = 16
E_AUCUN = 0xFF
# Une porte peut mener a un interieur qui n'est pas encore dessine (identifiant INT-xx) : on le laisse passer,
# on definit sa constante E_INT_xx, et le moteur ne s'en sert qu'une fois l'interieur cree.
INTERIEUR_A_VENIR = "INT-"
FIN = 0xFF                          # fin d'une liste (portes, personnages, declencheurs)
# Refuser les passages d'une seule case (passages_etroits). Les tests des autres controles le coupent pour
# garder un ecran d'essai ancien (ECRAN_FIXE de test_cartes.py) : le jeu, lui, ne le coupe jamais.
CONTROLER_PASSAGES = True

# Les ecrans vont dans les banques 6 a 8 (doc 07, section 2).
BANQUE_PREMIERE, BANQUE_DERNIERE, BANQUE_TAILLE = 6, 8, 0x4000

COTES = ("nord", "est", "sud", "ouest")          # ordre des octets dans l'en-tete (doc 07)
OPPOSE = {"nord": "sud", "sud": "nord", "est": "ouest", "ouest": "est"}
REGARDS = {"haut": 0, "bas": 1, "gauche": 2, "droite": 3}
ATTITUDES = {"immobile": 0}
MODES = {"marche": 0, "a": 1}                    # EN_MARCHANT, AVEC_A
MAX_PERSONNAGES, MAX_VEHICULES = 4, 1
# Quels fichiers de donnees/persos/ sont un vehicule, ou le heros ? (Les autres sont des personnages.)
# Ecrit ici et non dans les fichiers de persos, que d'autres tickets modifient en meme temps.
VEHICULES = ("voiture",)
HEROS = ("gendarme",)


def genre(perso):
    """« heros », « vehicule » ou « personnage »."""
    if perso.nom in HEROS:
        return "heros"
    return "vehicule" if perso.nom in VEHICULES else "personnage"

NOM_DRAPEAU = re.compile(r"^[a-z][a-z0-9_]*$")
NOM_SCRIPT = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
ID_ECRAN = re.compile(r"^([A-Z][A-Z0-9]*)-(\d\d)$")

# taille en octets : en-tete 12, grille 360, puis les listes (chacune finie par FIN)
TAILLE_ENTETE = 12
TAILLE_PORTE, TAILLE_PERSO, TAILLE_DECLENCHEUR = 5, 8, 8


# ------------------------------------------------------------- identifiants
def numero_ecran(ident):
    """Numero d'un ecran d'apres son identifiant, ou None si l'identifiant est faux."""
    m = ID_ECRAN.match(ident)
    if not m or m.group(1) not in PREFIXES:
        return None
    k = int(m.group(2))
    if not 1 <= k <= ECRANS_PAR_PREFIXE:
        return None
    return PREFIXES[m.group(1)] + k - 1


def explique_identifiants():
    return (f"un identifiant s'écrit PREFIXE-NN, avec NN de 01 à {ECRANS_PAR_PREFIXE:02d} et PREFIXE parmi "
            + ", ".join(PREFIXES))


def symbole(ident):
    return ident.replace("-", "_")


# ------------------------------------------------------------------ lecture
class Ecran:
    def __init__(self, src):
        self.src = src
        self.ident = None
        self.ligne_ident = 0
        self.numero = None
        self.zone = None
        self.musique = 0
        self.accent = None         # T58 : accent propre a l'ecran (nom), ou None = celui de la zone
        self.ligne_accent = 0
        self.voisins = {}          # cote -> (ligne du fichier, identifiant ou None)
        self.ligne_grille = 0
        self.grille = []           # [(ligne du fichier, texte)]
        self.persos = []           # dict : n, nom, col, ligne, regard, attitude, presence, script
        self.portes = []           # dict : n, col, ligne, vers, vcol, vligne
        self.declencheurs = []     # dict : n, col, ligne, larg, haut, mode, drapeau, script
        # remplis par valider_ecran
        self.cases = []            # 18 lignes de 20 numeros de bloc
        self.blocs = []            # 18 lignes de 20 objets Bloc
        self.taille = 0


def options(mots, permises, src, n):
    """Lit des « cle=valeur » ; rend un dict."""
    out = {}
    for m in mots:
        if "=" not in m:
            raise src.erreur(n, f"« {m} » : une option s'écrit cle=valeur (options permises : {', '.join(permises)})")
        k, v = m.split("=", 1)
        if k not in permises:
            raise src.erreur(n, f"option « {k} » inconnue (options permises : {', '.join(permises)})")
        if k in out:
            raise src.erreur(n, f"l'option « {k} » est écrite deux fois")
        if not v:
            raise src.erreur(n, f"l'option « {k} » n'a pas de valeur")
        out[k] = v
    return out


def nom_script(v, src, n):
    if not NOM_SCRIPT.match(v):
        raise src.erreur(n, f"script « {v} » : lettres sans accent, chiffres et _ seulement, en commençant par une lettre")
    return v


def nom_drapeau(v, src, n):
    if not NOM_DRAPEAU.match(v):
        raise src.erreur(n, f"drapeau « {v} » : lettres minuscules sans accent, chiffres et _ seulement, "
                            "en commençant par une lettre")
    return v


def lire_ecran(chemin, racine=None):
    src = Source(chemin, racine)
    e = Ecran(src)
    dans_grille = grille_lue = False
    for n, ligne in dessins.lignes_utiles(chemin):
        if dans_grille:
            if ligne == "fin":
                dans_grille, grille_lue = False, True
            else:
                e.grille.append((n, ligne))
            continue
        mots = ligne.split()
        mot = mots[0]
        if mot == "ecran":
            if len(mots) != 2:
                raise src.erreur(n, "« ecran » s'écrit : ecran <IDENTIFIANT>, par exemple ecran BOURG-01")
            if e.ident is not None:
                raise src.erreur(n, f"« ecran » est écrit deux fois (déjà ligne {e.ligne_ident})")
            e.ident, e.ligne_ident = mots[1], n
            e.numero = numero_ecran(e.ident)
            if e.numero is None:
                raise src.erreur(n, f"identifiant d'écran « {e.ident} » faux : {explique_identifiants()}")
        elif mot == "zone":
            if len(mots) != 2:
                raise src.erreur(n, "« zone » attend un seul mot")
            if e.zone is not None:
                raise src.erreur(n, "« zone » est écrite deux fois")
            e.zone = mots[1]
        elif mot == "musique":
            if len(mots) != 2:
                raise src.erreur(n, "« musique » attend un seul nombre")
            e.musique = dessins.lire_entier(mots[1], src, n, "numéro de musique", 0, 254)
        elif mot == "accent":
            if len(mots) != 2:
                raise src.erreur(n, "« accent » s'écrit : accent <nom d'un accent de palettes.txt>")
            if e.accent is not None:
                raise src.erreur(n, f"« accent » est écrit deux fois (déjà ligne {e.ligne_accent})")
            e.accent, e.ligne_accent = mots[1], n
        elif mot in COTES:
            if len(mots) != 2:
                raise src.erreur(n, f"« {mot} » s'écrit : {mot} <IDENTIFIANT D'ÉCRAN> ou {mot} aucun")
            if mot in e.voisins:
                raise src.erreur(n, f"« {mot} » est écrit deux fois (déjà ligne {e.voisins[mot][0]})")
            if mots[1] == "aucun":
                e.voisins[mot] = (n, None)
            else:
                if numero_ecran(mots[1]) is None:
                    raise src.erreur(n, f"voisin « {mots[1]} » : {explique_identifiants()} (ou « aucun »)")
                e.voisins[mot] = (n, mots[1])
        elif mot == "grille":
            if len(mots) != 1:
                raise src.erreur(n, "« grille » s'écrit seul sur sa ligne")
            if grille_lue:
                raise src.erreur(n, "la grille est écrite deux fois")
            dans_grille = True
            e.ligne_grille = n
        elif mot == "perso":
            if len(mots) < 4:
                raise src.erreur(n, "un personnage s'écrit : perso <nom> <colonne> <ligne> "
                                    "[regard=bas] [attitude=immobile] [presence=toujours] [script=Nom]")
            o = options(mots[4:], ("regard", "attitude", "presence", "script"), src, n)
            regard = o.get("regard", "bas")
            if regard not in REGARDS:
                raise src.erreur(n, f"regard « {regard} » inconnu ({', '.join(REGARDS)})")
            attitude = o.get("attitude", "immobile")
            if attitude not in ATTITUDES:
                raise src.erreur(n, f"attitude « {attitude} » inconnue ({', '.join(ATTITUDES)})")
            presence = o.get("presence", "toujours")
            if presence != "toujours":
                nom_drapeau(presence, src, n)
            script = nom_script(o["script"], src, n) if "script" in o else None
            e.persos.append({
                "n": n, "nom": mots[1],
                "col": dessins.lire_entier(mots[2], src, n, "colonne"),
                "ligne": dessins.lire_entier(mots[3], src, n, "ligne"),
                "regard": regard, "attitude": attitude, "presence": presence, "script": script})
        elif mot == "porte":
            if len(mots) != 7 or mots[3] != "vers":
                raise src.erreur(n, "une porte s'écrit : porte <colonne> <ligne> vers <ÉCRAN D'ARRIVÉE> "
                                    "<colonne d'arrivée> <ligne d'arrivée>")
            if numero_ecran(mots[4]) is None:
                raise src.erreur(n, f"écran d'arrivée « {mots[4]} » : {explique_identifiants()}")
            e.portes.append({
                "n": n,
                "col": dessins.lire_entier(mots[1], src, n, "colonne de la porte"),
                "ligne": dessins.lire_entier(mots[2], src, n, "ligne de la porte"),
                "vers": mots[4],
                "vcol": dessins.lire_entier(mots[5], src, n, "colonne d'arrivée"),
                "vligne": dessins.lire_entier(mots[6], src, n, "ligne d'arrivée")})
        elif mot == "declencheur":
            if len(mots) < 5:
                raise src.erreur(n, "un déclencheur s'écrit : declencheur <colonne> <ligne> <largeur> <hauteur> "
                                    "[mode=marche|a] [drapeau=nom] [script=Nom]")
            o = options(mots[5:], ("mode", "drapeau", "script"), src, n)
            mode = o.get("mode", "marche")
            if mode not in MODES:
                raise src.erreur(n, f"mode « {mode} » inconnu (marche = en marchant dessus, a = avec la touche A)")
            e.declencheurs.append({
                "n": n,
                "col": dessins.lire_entier(mots[1], src, n, "colonne"),
                "ligne": dessins.lire_entier(mots[2], src, n, "ligne"),
                "larg": dessins.lire_entier(mots[3], src, n, "largeur", 1),
                "haut": dessins.lire_entier(mots[4], src, n, "hauteur", 1),
                "mode": mode,
                "drapeau": nom_drapeau(o["drapeau"], src, n) if "drapeau" in o else None,
                "script": nom_script(o["script"], src, n) if "script" in o else None})
        else:
            raise src.erreur(n, f"ligne incomprise : « {ligne} » (mots connus : ecran, zone, musique, nord, est, "
                                "sud, ouest, grille, fin, perso, porte, declencheur)")
    if dans_grille:
        raise ErreurDessin(f"{src.court} : la grille n'est pas fermée : il manque la ligne « fin » après les "
                           f"{len(e.grille)} lignes de grille")
    if e.ident is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « ecran <IDENTIFIANT> »")
    nom_attendu = e.ident.lower() + ".txt"
    if os.path.basename(chemin) != nom_attendu:
        raise src.erreur(e.ligne_ident, f"l'écran s'appelle {e.ident} : le fichier doit s'appeler {nom_attendu} "
                                        f"(il s'appelle {os.path.basename(chemin)})")
    if e.zone is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « zone <nom> »")
    for c in COTES:
        if c not in e.voisins:
            raise ErreurDessin(f"{src.court} : il manque la ligne « {c} » (un identifiant d'écran ou « aucun »)")
    if not grille_lue:
        raise ErreurDessin(f"{src.court} : il manque la grille (ligne « grille », 18 lignes de 20 lettres, ligne « fin »)")
    return e


# ---------------------------------------------------------------- controles
def emprise(perso):
    """Les cases (colonne relative, ligne relative) que couvrent les morceaux d'un personnage.
    T22 : un personnage a poses (le gendarme, Lea, Nadia...) occupe un carre de 2 x 2 cases dans le jeu
    (src/ecran.asm, PoserPersonnages) ; sa planche, elle, est plus large (une pose par direction), ce qui
    ne compte pas pour les cases bloquees."""
    if getattr(perso, "nb_images", 0):
        return [(0, 0), (1, 0), (0, 1), (1, 1)]
    return [(c, r) for (r, c) in sorted(perso.morceaux)]


def valider_ecran(e, zones, persos):
    """Controles d'un seul ecran (grille, blocs, personnages). Remplit e.cases, e.blocs, e.taille."""
    src = e.src
    if e.zone not in zones:
        raise src.erreur(0, f"zone « {e.zone} » inconnue (zones connues : {', '.join(sorted(zones)) or 'aucune'})")
    z = zones[e.zone]
    par_lettre = {b.lettre: b for b in z.blocs}
    numero_bloc = {b.lettre: i for i, b in enumerate(z.blocs)}

    if len(e.grille) != HAUTEUR:
        raise src.erreur(e.ligne_grille,
                         f"la grille a {len(e.grille)} lignes, il en faut {HAUTEUR}")
    for y, (n, ligne) in enumerate(e.grille):
        if len(ligne) != LARGEUR:
            raise src.erreur(n, f"la ligne de grille {y} a {len(ligne)} lettres, il en faut {LARGEUR}")
        lc, lb = [], []
        for x, ch in enumerate(ligne):
            b = par_lettre.get(ch)
            if b is None:
                raise src.erreur(n, f"colonne {x} : la lettre « {ch} » n'est le bloc d'aucune ligne de la zone "
                                    f"« {z.nom} » (donnees/tuiles/{z.nom}.txt)")
            lc.append(numero_bloc[ch])
            lb.append(b)
        e.cases.append(lc)
        e.blocs.append(lb)

    par_nom = {p.nom: p for p in persos.liste}
    pris = {}                                   # case -> nom du personnage qui l'occupe
    nb = {"personnage": 0, "vehicule": 0}
    jeu_ecran = {}                              # T22 : le jeu de tuiles de personnages de l'ecran -> le premier qui l'a demande
    for p in e.persos:
        n = p["n"]
        if p["nom"] not in par_nom:
            raise src.erreur(n, f"personnage « {p['nom']} » inconnu (connus : "
                                f"{', '.join(sorted(q.nom for q in persos.liste))})")
        perso = par_nom[p["nom"]]
        g = genre(perso)
        if g == "heros":
            raise src.erreur(n, f"« {perso.nom} » est le héros : il ne se pose pas dans un écran "
                                "(le jeu le place à l'arrivée)")
        # T22 : deux jeux de tuiles de personnages se recouvrent en memoire video : un ecran n'en charge qu'un
        # (les personnages du jeu « base » sont toujours la). Voir tools/dessins.py (ligne « jeu ») et src/jeux_persos.asm.
        if getattr(perso, "jeu", "base") != "base":
            jeu_ecran.setdefault(perso.jeu, perso.nom)
            if len(jeu_ecran) > 1:
                autres = ", ".join(f"« {nom} » (jeu « {j} »)" for j, nom in jeu_ecran.items())
                raise src.erreur(n, f"cet écran mélange deux jeux de personnages, qui ne tiennent pas ensemble en mémoire "
                                    f"vidéo : {autres}. Changez la ligne « jeu » d'un fichier de donnees/persos/")
        nb[g] += 1
        if g == "personnage" and nb["personnage"] > MAX_PERSONNAGES:
            raise src.erreur(n, f"{nb['personnage']}e personnage : un écran en a {MAX_PERSONNAGES} au plus "
                                f"(plus {MAX_VEHICULES} véhicule)")
        if g == "vehicule" and nb["vehicule"] > MAX_VEHICULES:
            raise src.erreur(n, f"{nb['vehicule']}e véhicule : un écran en a {MAX_VEHICULES} au plus "
                                f"(en plus des {MAX_PERSONNAGES} personnages)")
        for dc, dl in emprise(perso):
            x, y = p["col"] + dc, p["ligne"] + dl
            if not (0 <= x < LARGEUR and 0 <= y < HAUTEUR):
                raise src.erreur(n, f"« {perso.nom} » posé en colonne {p['col']}, ligne {p['ligne']} sort de l'écran "
                                    f"({LARGEUR} × {HAUTEUR} cases)")
            b = e.blocs[y][x]
            if b.collision in dessins.TYPES_BLOQUANTS or b.collision == "porte":
                raise src.erreur(n, f"« {perso.nom} » est posé sur une case {b.collision} : colonne {x}, ligne {y} "
                                    f"(bloc « {b.nom} », lettre « {b.lettre} »)")
            if (x, y) in pris:
                raise src.erreur(n, f"« {perso.nom} » chevauche « {pris[(x, y)]} » : colonne {x}, ligne {y}")
            pris[(x, y)] = perso.nom

    for q in e.portes:
        n = q["n"]
        if not (0 <= q["col"] < LARGEUR and 0 <= q["ligne"] < HAUTEUR):
            raise src.erreur(n, f"la porte (colonne {q['col']}, ligne {q['ligne']}) sort de l'écran")
        if not (0 <= q["vcol"] < LARGEUR and 0 <= q["vligne"] < HAUTEUR):
            raise src.erreur(n, f"la case d'arrivée (colonne {q['vcol']}, ligne {q['vligne']}) sort de l'écran")
    cases_portes = {}
    for q in e.portes:
        k = (q["col"], q["ligne"])
        if k in cases_portes:
            raise src.erreur(q["n"], f"deux portes sur la même case (colonne {k[0]}, ligne {k[1]}) : "
                                     f"voir la ligne {cases_portes[k]}")
        cases_portes[k] = q["n"]
    for d in e.declencheurs:
        n = d["n"]
        if d["col"] + d["larg"] > LARGEUR or d["ligne"] + d["haut"] > HAUTEUR:
            raise src.erreur(n, f"le déclencheur sort de l'écran ({LARGEUR} × {HAUTEUR} cases)")

    e.taille = (TAILLE_ENTETE + LARGEUR * HAUTEUR + len(e.portes) * TAILLE_PORTE + 1
                + len(e.persos) * TAILLE_PERSO + 1 + len(e.declencheurs) * TAILLE_DECLENCHEUR + 1)


def libre(bloc):
    return bloc.collision not in dessins.TYPES_BLOQUANTS


def valider_ensemble(ecrans):
    """Controles entre ecrans : voisins, bords, portes. Rend la liste des problemes (vide si tout va bien)."""
    pb = []
    nums = {}
    for e in ecrans.values():
        if e.numero in nums:
            pb.append(f"{e.src.court} : l'identifiant {e.ident} est déjà celui de {nums[e.numero]}")
        nums[e.numero] = e.src.court
    for e in ecrans.values():
        for c in COTES:
            n, v = e.voisins[c]
            if v is None:
                continue
            if v == e.ident:
                pb.append(str(e.src.erreur(n, f"{c} = {v} : un écran ne peut pas être son propre voisin")))
                continue
            if v not in ecrans:
                pb.append(str(e.src.erreur(n, f"{c} = {v} : cet écran n'existe pas "
                                              f"(il faudrait un fichier donnees/ecrans/{v.lower()}.txt)")))
                continue
            retour = ecrans[v].voisins[OPPOSE[c]][1]
            if retour != e.ident:
                autre = ecrans[v]
                dit = f"{OPPOSE[c]} = {retour}" if retour else f"{OPPOSE[c]} = aucun"
                pb.append(str(e.src.erreur(
                    n, f"{e.ident} dit « {c} = {v} », mais {v} dit « {dit} » (ligne {autre.voisins[OPPOSE[c]][0]} "
                       f"de {autre.src.court}) : il devrait dire « {OPPOSE[c]} = {e.ident} »")))
    if pb:
        return pb
    # les bords : une case libre d'un cote doit tomber sur une case libre de l'autre
    for e in ecrans.values():
        for c in ("est", "sud"):
            v = e.voisins[c][1]
            if v is None:
                continue
            f = ecrans[v]
            if c == "est":
                paires = [(e.blocs[y][LARGEUR - 1], f.blocs[y][0], y) for y in range(HAUTEUR)]
                quoi, unite = "colonne", "ligne"
            else:
                paires = [(e.blocs[HAUTEUR - 1][x], f.blocs[0][x], x) for x in range(LARGEUR)]
                quoi, unite = "ligne", "colonne"
            ouvert_chez_e = [k for a, b, k in paires if libre(a) and not libre(b)]
            ouvert_chez_f = [k for a, b, k in paires if libre(b) and not libre(a)]
            bord_e = "dernière colonne" if c == "est" else "dernière ligne"
            bord_f = "première colonne" if c == "est" else "première ligne"
            if ouvert_chez_e:
                pb.append(f"passage {c} de {e.ident} vers {v} : {unite} {', '.join(map(str, ouvert_chez_e))} : "
                          f"la case est libre dans {e.ident} ({bord_e}) mais bloquée dans {v} ({bord_f})")
            if ouvert_chez_f:
                pb.append(f"passage {c} de {e.ident} vers {v} : {unite} {', '.join(map(str, ouvert_chez_f))} : "
                          f"la case est libre dans {v} ({bord_f}) mais bloquée dans {e.ident} ({bord_e})")
    # les portes : l'ecran d'arrivee existe et la case d'arrivee est libre
    for e in ecrans.values():
        for q in e.portes:
            v = q["vers"]
            if v not in ecrans and v.startswith(INTERIEUR_A_VENIR):
                continue            # un interieur cree plus tard (T10...) : la porte est deja declaree
            if v not in ecrans:
                pb.append(str(e.src.erreur(q["n"], f"porte vers {v} : cet écran n'existe pas "
                                                   f"(il faudrait un fichier donnees/ecrans/{v.lower()}.txt)")))
                continue
            b = ecrans[v].blocs[q["vligne"]][q["vcol"]]
            if not libre(b):
                pb.append(str(e.src.erreur(q["n"], f"porte vers {v} : la case d'arrivée (colonne {q['vcol']}, "
                                                   f"ligne {q['vligne']}) est bloquée dans {v} (bloc « {b.nom} »)")))
    return pb


def valider_portes(ecrans, persos):
    """T10 : controles des portes (le heros entre en POUSSANT la croix contre la case de la porte, qui doit donc
    etre un bloc solide ; il arrive sur la case LIBRE devant la porte de l'autre ecran, tourne vers le bas).
    Rend la liste des problemes (vide si tout va bien).
      - la case de la porte est un bloc solide (sinon le heros marcherait dessus sans rien declencher) ;
        c'est aussi ce qui rend « inactive » une porte vers un interieur pas encore dessine ;
      - si l'ecran d'arrivee existe : sa case d'arrivee (deja controlee libre, donc jamais une porte) n'est pas
        occupee par un personnage, et il a une porte de retour vers l'ecran de depart dont la case d'arrivee est a
        2 cases au plus de la porte d'ou l'on vient (en ressortant, le heros se retrouve DEVANT la porte, jamais
        dedans : sinon il repartirait aussitot)."""
    pb = []
    coll = {i: collision(e, persos) for i, e in ecrans.items()}
    for e in ecrans.values():
        for q in e.portes:
            b = e.blocs[q["ligne"]][q["col"]]
            if libre(b):
                pb.append(str(e.src.erreur(q["n"], f"porte (colonne {q['col']}, ligne {q['ligne']}) : la case est le bloc "
                                                   f"« {b.nom} », de type {b.collision} ; une porte est un bloc SOLIDE "
                                                   "(le héros entre en poussant la croix contre elle)")))
            v = q["vers"]
            if v not in ecrans:
                continue
            f = ecrans[v]
            if coll[v][q["vligne"]][q["vcol"]]:
                bf = f.blocs[q["vligne"]][q["vcol"]]
                if libre(bf):
                    pb.append(str(e.src.erreur(q["n"], f"porte vers {v} : un personnage occupe la case d'arrivée "
                                                       f"(colonne {q['vcol']}, ligne {q['vligne']})")))
            retours = [r for r in f.portes if r["vers"] == e.ident]
            if not retours:
                pb.append(str(e.src.erreur(q["n"], f"porte vers {v} : {v} n'a aucune porte de retour vers {e.ident} "
                                                   "(il faut une ligne « porte ... vers " + e.ident + " ... » dans "
                                                   f"{f.src.court})")))
            elif not any(max(abs(r["vcol"] - q["col"]), abs(r["vligne"] - q["ligne"])) <= 2 for r in retours):
                arr = ", ".join(f"(colonne {r['vcol']}, ligne {r['vligne']})" for r in retours)
                pb.append(str(e.src.erreur(q["n"], f"porte vers {v} : en ressortant, le héros arrive en {arr}, loin de la "
                                                   f"porte (colonne {q['col']}, ligne {q['ligne']}) : il doit se retrouver "
                                                   "devant elle (2 cases au plus)")))
    return pb


def collision(e, persos):
    """Carte de collision d'un ecran : 18 lignes de 20 valeurs, 1 = infranchissable.
    Un bloc solide ou d'eau bloque ; un personnage ou un vehicule pose bloque toutes ses cases.
    T22 : un personnage qui n'est present que quand un drapeau est leve (presence=...) n'est pas compte : c'est
    la carte de l'ecran AU DEPART, comme le jeu la montre avant que l'histoire avance."""
    coll = [[0 if libre(b) else 1 for b in ligne] for ligne in e.blocs]
    par_nom = {p.nom: p for p in persos.liste}
    for p in e.persos:
        if p["presence"] != "toujours":
            continue                    # T22 : absent au depart (presence=un drapeau) : il ne bloque pas encore
        for dc, dl in emprise(par_nom[p["nom"]]):
            coll[p["ligne"] + dl][p["col"] + dc] = 1
    return coll


def passages_etroits(ecrans, persos, avec_persos=False):
    """Les passages d'une seule case : rend la liste des problemes (vide si tout va bien).

    Les pieds du heros font 8 pixels de large, comme une case : dans un passage d'une seule case on ne passe
    qu'aligne au pixel pres. Le level design (doc 04, regle 6) demande 2 cases au moins.

    REGLE. Une case libre est un « passage d'une seule case » quand ses deux voisines d'un axe sont bloquees
    (gauche ET droite, ou haut ET bas) et que ses deux voisines de l'autre axe sont libres (on la traverse
    de part en part : c'est un couloir ou une porte dans une haie, pas le fond d'une niche).
    Le heros ne passe alors qu'en s'alignant sur cette case, meme si un autre chemin existe plus loin : on l'interdit
    aussi quand un detour existe, car l'alignement au pixel est penible partout.
    - Une case voisine hors de l'ecran compte comme bloquee s'il n'y a pas d'ecran voisin de ce cote ;
      sinon c'est la case du bord de l'ecran voisin qui compte (les passages entre ecrans se jugent ensemble).
    - Seuls les BLOCS du decor comptent comme bloques (solides, eau). Les personnages et la voiture poses bloquent
      bien le heros dans le jeu, mais le scenario les place et peut les deplacer : on ne les compte pas ici
      (avec_persos=True les compte, pour information).
    - Les cases « porte » (declarees dans le fichier) sont des blocs solides : elles bloquent, donc une porte n'est
      jamais un passage etroit."""
    if avec_persos:
        coll = {i: collision(e, persos) for i, e in ecrans.items()}
    else:
        coll = {i: [[0 if libre(b) else 1 for b in ligne] for ligne in e.blocs] for i, e in ecrans.items()}
    decalage = {"nord": (0, -1), "est": (1, 0), "sud": (0, 1), "ouest": (-1, 0)}

    def libre_en(i, x, y, dx, dy):
        nx, ny = x + dx, y + dy
        if 0 <= nx < LARGEUR and 0 <= ny < HAUTEUR:
            return not coll[i][ny][nx]
        cote = [c for c, d in decalage.items() if d == (dx, dy)][0]
        v = ecrans[i].voisins[cote][1]
        if v is None or v not in ecrans:
            return False
        return not coll[v][ny % HAUTEUR][nx % LARGEUR]

    pb = []
    for i in sorted(ecrans):
        etroites = []
        for y in range(HAUTEUR):
            for x in range(LARGEUR):
                if coll[i][y][x]:
                    continue
                g, d = libre_en(i, x, y, -1, 0), libre_en(i, x, y, 1, 0)
                h, b = libre_en(i, x, y, 0, -1), libre_en(i, x, y, 0, 1)
                if (not g and not d and h and b) or (not h and not b and g and d):
                    etroites.append((x, y))
        if etroites:
            cases = ", ".join(f"(colonne {x}, ligne {y})" for x, y in etroites)
            pb.append(f"{ecrans[i].src.court} ({i}) : passage d'une seule case, à élargir à 2 cases au moins "
                      f"(les pieds du héros font 8 pixels, doc 04 règle 6) : {cases}")
    return pb


def passages_bas(ecrans):
    """T31 : les cases « bas » (libres pour Rouxy, pleines pour les humains) doivent se TRAVERSER. Rend la liste des
    problemes (vide si tout va bien).

    REGLE. Vue du chien, une case « bas » a ses deux voisines libres (libre ou bas) sur un meme axe : gauche ET droite,
    ou haut ET bas. Sinon c'est une niche ou un cul-de-sac, pas un passage (doc 23, partie 2.3 : un passage bas relie
    deux endroits). Une voisine hors de l'ecran compte comme la case du bord de l'ecran voisin ; sans ecran voisin,
    elle compte comme bloquee."""
    decalage = {"nord": (0, -1), "est": (1, 0), "sud": (0, 1), "ouest": (-1, 0)}

    def chien_passe(i, x, y):
        return ecrans[i].blocs[y][x].collision in ("libre", "bas")

    def voisine(i, x, y, dx, dy):
        nx, ny = x + dx, y + dy
        if 0 <= nx < LARGEUR and 0 <= ny < HAUTEUR:
            return chien_passe(i, nx, ny)
        cote = [c for c, d in decalage.items() if d == (dx, dy)][0]
        v = ecrans[i].voisins[cote][1]
        if v is None or v not in ecrans:
            return False
        return chien_passe(v, nx % LARGEUR, ny % HAUTEUR)

    pb = []
    for i in sorted(ecrans):
        impasses = []
        for y in range(HAUTEUR):
            for x in range(LARGEUR):
                if ecrans[i].blocs[y][x].collision != "bas":
                    continue
                g, d = voisine(i, x, y, -1, 0), voisine(i, x, y, 1, 0)
                h, b = voisine(i, x, y, 0, -1), voisine(i, x, y, 0, 1)
                if not ((g and d) or (h and b)):
                    impasses.append((x, y))
        if impasses:
            cases = ", ".join(f"(colonne {x}, ligne {y})" for x, y in impasses)
            pb.append(f"{ecrans[i].src.court} ({i}) : case « bas » sans passage : il faut une case libre de chaque côté, "
                      f"à gauche et à droite ou en haut et en bas (doc 23, partie 2.3) : {cases}")
    return pb


# ----------------------------------------------------------------- chargement
def verifier_drapeaux(ecrans, drapeaux):
    """T17 : un drapeau de presence (presence=) ou de declencheur (drapeau=) doit etre declare dans donnees/drapeaux.txt."""
    for e in ecrans.values():
        for p in e.persos:
            if p["presence"] != "toujours":
                drapeaux_mod.verifier_nom(drapeaux, p["presence"], e.src, p["n"], "drapeau de présence")
        for d in e.declencheurs:
            if d["drapeau"]:
                drapeaux_mod.verifier_nom(drapeaux, d["drapeau"], e.src, d["n"], "drapeau")


def valider_accent_ecran(e, palettes):
    """T58 : l'accent declare par un ecran existe, et il a un numero (1 a 15) que le moteur sait ecrire."""
    if e.accent is None:
        return
    dessins.verifier_accent(e.accent, palettes, e.src, e.ligne_accent)
    if numero_accent(palettes, e.accent) > dessins.ACCENTS_ECRAN_MAX:
        raise e.src.erreur(e.ligne_accent, f"accent « {e.accent} » : le moteur ne sait choisir que parmi les "
                                           f"{dessins.ACCENTS_ECRAN_MAX} premiers accents de palettes.txt")


def numero_accent(palettes, nom):
    """T58 : 1 pour le premier accent de palettes.txt, 2 pour le suivant... (0 = pas d'accent propre a l'ecran)."""
    return list(palettes.accents).index(nom) + 1


def charger_ecrans(donnees):
    """Lit donnees/ecrans/*.txt, controle tout. Rend (ecrans par identifiant, palettes, zones, persos).
    Leve ErreurDessin au premier fichier faux, ou avec la liste des problemes entre ecrans."""
    racine = os.path.dirname(os.path.abspath(donnees))
    palettes, zones, persos = dessins.charger_tout(donnees)
    dossier = os.path.join(donnees, "ecrans")
    fichiers = sorted(f for f in os.listdir(dossier) if f.endswith(".txt")) if os.path.isdir(dossier) else []
    ecrans = {}
    for f in fichiers:
        e = lire_ecran(os.path.join(dossier, f), racine)
        if e.ident in ecrans:
            raise ErreurDessin(f"{e.src.court} : l'écran {e.ident} est déjà décrit dans {ecrans[e.ident].src.court}")
        valider_ecran(e, zones, persos)
        valider_accent_ecran(e, palettes)
        ecrans[e.ident] = e
    verifier_drapeaux(ecrans, drapeaux_mod.charger(donnees))
    if ECRAN_DEPART not in ecrans:
        raise ErreurDessin(f"l'écran de départ {ECRAN_DEPART} est absent (donnees/ecrans/{ECRAN_DEPART.lower()}.txt)")
    pb = valider_ensemble(ecrans)
    if pb:
        raise ErreurDessin("écrans qui ne vont pas ensemble :\n  - " + "\n  - ".join(pb))
    pb = valider_portes(ecrans, persos)
    if pb:
        raise ErreurDessin("portes qui ne vont pas :\n  - " + "\n  - ".join(pb))
    pb = passages_etroits(ecrans, persos) if CONTROLER_PASSAGES else []
    if pb:
        raise ErreurDessin("passages trop étroits :\n  - " + "\n  - ".join(pb))
    pb = passages_bas(ecrans)
    if pb:
        raise ErreurDessin("passages bas qui ne vont pas :\n  - " + "\n  - ".join(pb))
    return ecrans, palettes, zones, persos


# ---------------------------------------------------------------- assembleur
ENTETE = ("; Fichier fabrique par tools/cartes.py - ne pas modifier a la main.\n")


def repartir_en_banques(ecrans):
    """Range les ecrans (dans l'ordre de leur numero) dans les banques 6 a 8. Rend {identifiant: banque}."""
    banque, reste, out = BANQUE_PREMIERE, BANQUE_TAILLE, {}
    for e in sorted(ecrans.values(), key=lambda e: e.numero):
        if e.taille > reste:
            banque += 1
            reste = BANQUE_TAILLE
        if banque > BANQUE_DERNIERE:
            total = sum(x.taille for x in ecrans.values())
            raise ErreurDessin(f"les écrans ne tiennent pas dans les banques {BANQUE_PREMIERE} à {BANQUE_DERNIERE} "
                               f"({len(ecrans)} écrans, {total} octets, {BANQUE_TAILLE} octets par banque)")
        out[e.ident] = banque
        reste -= e.taille
    return out


def asm_ecran(e, zones, persos, banque):
    sym = "Ecran_" + symbole(e.ident)
    zone = e.zone.upper()
    par_nom = {p.nom: p for p in persos.liste}
    o = [f'SECTION "{sym}", ROMX, BANK[{banque}]', "", f"EXPORT {sym}",
         f"; {e.ident} (zone {e.zone}) : {e.taille} octets, fichier {os.path.basename(e.src.chemin)}",
         f"{sym}:",
         f"    db ZONE_{zone}, {e.musique}             ; zone, musique"]
    if e.accent is not None:       # T58 : l'accent de l'ecran dans les 4 bits hauts de l'octet de zone
        o[-1] = (f"    db ZONE_{zone} | (ACCENT_{e.accent.upper()} << 4), {e.musique}   "
                 f"; zone, accent propre a l'ecran ({e.accent}), musique")
    voisins = ", ".join("E_AUCUN" if e.voisins[c][1] is None else "E_" + symbole(e.voisins[c][1]) for c in COTES)
    o.append(f"    db {voisins}   ; voisins : nord, est, sud, ouest")
    o.append("    dw .portes, .persos, .declencheurs")
    o.append(f"    ; {LARGEUR * HAUTEUR} octets : {HAUTEUR} lignes de {LARGEUR} numeros de bloc "
             "(la lettre de chaque ligne en commentaire)")
    for y in range(HAUTEUR):
        o.append("    db " + ",".join(f"{v:3d}" for v in e.cases[y]) + f"   ; {e.grille[y][1]}")
    o += [".portes          ; colonne, ligne, ecran d'arrivee, colonne d'arrivee, ligne d'arrivee"]
    for q in e.portes:
        o.append(f"    db {q['col']}, {q['ligne']}, E_{symbole(q['vers'])}, {q['vcol']}, {q['vligne']}")
    o += ["    db FIN", ".persos          ; qui, colonne, ligne, regard, attitude, drapeau de presence, script"]
    for p in e.persos:
        dr = "DR_TOUJOURS" if p["presence"] == "toujours" else "DR_" + p["presence"].upper()
        sc = "0" if p["script"] is None else _adresse_script(p["script"])
        o.append(f"    db P_{p['nom'].upper()}, {p['col']}, {p['ligne']}, REGARD_{p['regard'].upper()}, "
                 f"ATT_{p['attitude'].upper()}, {dr}")
        o.append(f"    dw {sc}")
    o += ["    db FIN", ".declencheurs    ; colonne, ligne, largeur, hauteur, mode, drapeau, script"]
    for d in e.declencheurs:
        dr = "DR_AUCUN" if d["drapeau"] is None else "DR_" + d["drapeau"].upper()
        sc = "0" if d["script"] is None else _adresse_script(d["script"])
        mode = "EN_MARCHANT" if d["mode"] == "marche" else "AVEC_A"
        o.append(f"    db {d['col']}, {d['ligne']}, {d['larg']}, {d['haut']}, {mode}, {dr}")
        o.append(f"    dw {sc}")
    o += ["    db FIN", ""]
    return o


def _adresse_script(nom):
    """T65 : l'adresse d'un script, avec le bit 15 leve s'il est dans la seconde banque des scripts (BANQUE_SCRIPTS_SUITE,
    src/materiel.inc). Le choix est fait a l'edition de liens par BANK() : cet outil ne sait pas dans quelle banque il est."""
    s = "Script_" + nom
    return f"{s} + ((BANK({s}) == BANQUE_SCRIPTS_SUITE) * SUITE_DRAPEAU)"


def interieurs_a_venir(ecrans):
    """Identifiants INT-xx cites par une porte mais sans fichier d'ecran, tries."""
    return sorted({q["vers"] for e in ecrans.values() for q in e.portes
                   if q["vers"] not in ecrans and q["vers"].startswith(INTERIEUR_A_VENIR)})


def asm_ecrans(ecrans, zones, persos, palettes=None):
    banques = repartir_en_banques(ecrans)
    o = [ENTETE, "; Les ecrans, la table des ecrans et leurs constantes (doc 07, section 4.2).",
         "; En-tete d'un ecran (12 octets) : zone, musique, voisins N E S O, adresse des portes,",
         "; des personnages, des declencheurs (dans la meme banque), puis la grille de 360 octets,",
         "; puis les trois listes, chacune finie par FIN.", ""]
    o += ["DEF FIN EQU $FF                 ; fin d'une liste", f"DEF E_AUCUN EQU ${E_AUCUN:02X}              ; pas de voisin : bord ferme",
          f"DEF BANQUE_ECRANS_PREMIERE EQU {BANQUE_PREMIERE}", f"DEF BANQUE_ECRANS_DERNIERE EQU {BANQUE_DERNIERE}",
          f"DEF ECRAN_LARGEUR EQU {LARGEUR}", f"DEF ECRAN_HAUTEUR EQU {HAUTEUR}", "",
          "; decalages dans l'en-tete d'un ecran",
          "DEF ECRAN_ZONE EQU 0", "DEF ECRAN_MUSIQUE EQU 1", "DEF ECRAN_NORD EQU 2", "DEF ECRAN_EST EQU 3",
          "DEF ECRAN_SUD EQU 4", "DEF ECRAN_OUEST EQU 5", "DEF ECRAN_PORTES EQU 6", "DEF ECRAN_PERSOS EQU 8",
          "DEF ECRAN_DECLENCHEURS EQU 10", f"DEF ECRAN_GRILLE EQU {TAILLE_ENTETE}", "",
          "; tailles d'un element des listes",
          f"DEF PORTE_TAILLE EQU {TAILLE_PORTE}", f"DEF PERSO_TAILLE EQU {TAILLE_PERSO}",
          f"DEF DECLENCHEUR_TAILLE EQU {TAILLE_DECLENCHEUR}", "",
          "; regards, attitudes, modes de declencheur, drapeaux speciaux",
          "DEF REGARD_HAUT EQU 0", "DEF REGARD_BAS EQU 1", "DEF REGARD_GAUCHE EQU 2", "DEF REGARD_DROITE EQU 3",
          "DEF ATT_IMMOBILE EQU 0", "DEF EN_MARCHANT EQU 0", "DEF AVEC_A EQU 1",
          "DEF DR_TOUJOURS EQU $FF           ; present sans condition", "DEF DR_AUCUN EQU $FF               ; pas de drapeau", ""]
    o.append("; numero de zone")
    for i, nom in enumerate(sorted(zones)):
        o.append(f"DEF ZONE_{nom.upper()} EQU {i}")
    if palettes is not None:
        o += ["", "; T58 : numero de chaque accent (1 = le premier de palettes.txt). Dans l'octet de zone d'un ecran, les 4 bits",
              "; hauts donnent l'accent propre a l'ecran (0 = celui de la zone) : ZONE_xxx | (ACCENT_xxx << 4)."]
        for nom in palettes.accents:
            o.append(f"DEF ACCENT_{nom.upper()} EQU {numero_accent(palettes, nom)}")
    o += ["", "; numero de personnage (ordre des fichiers de donnees/persos)"]
    for i, p in enumerate(persos.liste):
        o.append(f"DEF P_{p.nom.upper()} EQU {i}")
    o += ["", "; numero de chaque ecran (stable : prefixe + numero de l'identifiant)"]
    for e in sorted(ecrans.values(), key=lambda e: e.numero):
        o.append(f"DEF E_{symbole(e.ident)} EQU {e.numero}")
    for ident in interieurs_a_venir(ecrans):
        o.append(f"DEF E_{symbole(ident)} EQU {numero_ecran(ident)}      ; interieur pas encore dessine (une porte y mene)")
    haut = max(e.numero for e in ecrans.values()) + 1
    o += [f"DEF NB_ECRANS_TABLE EQU {haut}      ; nombre d'entrees de TableEcrans", ""]

    o += ['SECTION "TableEcrans", ROM0', "",
          "; Table des ecrans : 3 octets par numero d'ecran (banque, adresse basse, adresse haute).",
          "; Banque 0 = cet ecran n'existe pas (encore). Entree de l'ecran n : TableEcrans + 3 * n.",
          "EXPORT TableEcrans, TableEcransFin   ; visibles dans le fichier .sym (tests, T07)",
          "TableEcrans:"]
    par_num = {e.numero: e for e in ecrans.values()}
    for k in range(haut):
        e = par_num.get(k)
        if e is None:
            o.append(f"    db 0, 0, 0                  ; {k} : pas d'ecran")
        else:
            sym = "Ecran_" + symbole(e.ident)
            o.append(f"    db BANK({sym})\n    dw {sym}                 ; {k} : {e.ident}")
    o += ["TableEcransFin:", ""]
    for e in sorted(ecrans.values(), key=lambda e: e.numero):
        o += asm_ecran(e, zones, persos, banques[e.ident])
    return "\n".join(o), banques


def asm_moteur(palettes, zones, persos):
    """Les tables que le chargeur d'ecran lit : zones, palettes, morceaux des personnages (en banque 0)."""
    o = ['SECTION "TablesMoteur", ROM0', "",
         "; Une zone = 8 octets : adresse des tuiles, taille des tuiles (octets), adresse des blocs, adresse des palettes.",
         "; Entree de la zone n : TableZones + 8 * n (n = ZONE_<NOM>).",
         "EXPORT TableZones, TableMorceaux, PalettesPersos", "TableZones:"]
    for nom in sorted(zones):
        cap = nom.capitalize()
        o.append(f"    dw Tuiles_{cap}, Tuiles_{cap}Fin - Tuiles_{cap}, Blocs_{cap}, Palettes_{cap}   ; zone {nom}")
    o += ["", "; T23 : la banque des tuiles de chaque zone (un octet par zone, meme ordre que TableZones)",
          "EXPORT TableBanquesZones", "TableBanquesZones:"]
    for nom in sorted(zones):
        o.append(f"    db BANK(Tuiles_{nom.capitalize()})   ; zone {nom}")
    o += ["", "; Les palettes de decor de chaque zone (8 palettes de 4 couleurs, 64 octets)"]
    for nom in sorted(zones):
        o += dessins.asm_palettes(f"Palettes_{nom.capitalize()}", dessins.couleurs_bg(palettes, zones[nom]), False)
    o += ["", "; T58 : les accents de palettes.txt, 8 octets chacun, dans l'ordre : l'accent n (ACCENT_xxx) est a",
          "; AccentsEcran + 8 * (n - 1). Le chargeur d'ecran en recopie un sur la palette 6 quand l'ecran en declare un.",
          "EXPORT AccentsEcran"]
    o += dessins.asm_palettes("AccentsEcran", list(palettes.accents.values()), False)
    o += ["", "; Les palettes des personnages (64 octets)"]
    o += dessins.asm_palettes("PalettesPersos", persos.palettes, True)
    o += ["", "; Les morceaux de chaque personnage : adresse de sa liste, dans l'ordre des numeros P_<NOM>.",
          "; Une liste : nombre de morceaux, puis pour chacun : decalage Y (pixels), decalage X (pixels),",
          "; numero de tuile, palette. Le decalage est un multiple de 8 : (decalage / 8) = case relative.",
          "TableMorceaux:"]
    # T75 : seuls les personnages SANS poses (la voiture) passent par cette liste (DessinerMorceaux, PoserPersonnages) ; les
    # autres se dessinent par leurs poses (TablePoses). Leur liste etait ecrite pour rien : 1,6 Ko de banque 0.
    for p in persos.liste:
        o.append("    dw 0" if p.nb_images else f"    dw Morceaux_{p.nom.upper()}")
    for p in persos.liste:
        if p.nb_images:
            continue
        morceaux = sorted(p.morceaux)
        o.append(f"Morceaux_{p.nom.upper()}:")
        o.append(f"    db {len(morceaux)}")
        for (r, c) in morceaux:
            tuile, slot = persos.numeros[(p.nom, r, c)]
            o.append(f"    db {r * 8}, {c * 8}, {tuile}, {slot}")
    # T68 : les emplacements de palette que chaque personnage UTILISE (un bit par emplacement 0 a 7, dans l'ordre des
    # numeros P_<NOM>). accessoire.asm s'en sert pour donner au heros joue un emplacement qui n'est qu'a lui sur l'ecran.
    # Dans la banque de la collection (celle de accessoire.asm) : la banque 0 est comptee au plus juste.
    o += ["", "; T68 : pour chaque personnage (P_<NOM>), les emplacements de palette qu'il utilise (bit n = emplacement n).",
          "; Lu par accessoire.asm (palette privee du heros joue). Un octet par personnage.",
          'SECTION "Collection_slots_persos", ROMX, BANK[BANQUE_COLLECTION]',
          "EXPORT TableSlotsPerso", "TableSlotsPerso:"]
    for p in persos.liste:
        masque = 0
        for (_, slot) in p.morceaux.values():
            masque |= 1 << slot
        o.append(f"    db %{masque:08b}   ; {p.nom}")
    o.append("")
    return "\n".join(o)


# ---------------------------------------------------------------- fabrication
def fabriquer(donnees, sortie):
    ecrans, palettes, zones, persos = charger_ecrans(donnees)
    texte, banques = asm_ecrans(ecrans, zones, persos, palettes)
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "ecrans.inc"), "w") as f:
        f.write(texte + "\n" + asm_moteur(palettes, zones, persos))
    # les scripts : leurs symboles Script_<Nom> doivent etre definis dans src/ (les drapeaux DR_<NOM>, eux, sont
    # verifies par charger_ecrans et fabriques par tools/drapeaux.py)
    noms = sorted({"Script_" + x for e in ecrans.values()
                   for x in [p["script"] for p in e.persos if p["script"]]
                   + [d["script"] for d in e.declencheurs if d["script"]]})
    if noms:
        print("cartes : ATTENTION, ces symboles doivent etre definis ailleurs : " + ", ".join(noms))
    avenir = interieurs_a_venir(ecrans)
    if avenir:
        print("cartes : portes vers des interieurs a venir : " + ", ".join(avenir))
    ou = ", ".join(f"{i} en banque {b}" for i, b in sorted(banques.items()))
    print(f"cartes : {len(ecrans)} écran(s) ({ou}) ; écran de départ {ECRAN_DEPART}")
    return ecrans


def main(argv):
    if len(argv) != 3:
        print("usage : cartes.py <dossier donnees> <dossier de sortie>", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2])
    except ErreurDessin as e:
        print(f"ERREUR (cartes) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
