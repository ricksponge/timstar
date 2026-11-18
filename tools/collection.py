#!/usr/bin/env python3
"""Module « collection » (ticket T47) : les objets a collectionner, ecrits en texte, deviennent des donnees assembleur.

L'auteur ecrit dans UN seul fichier, donnees/collection/objets.txt : UNE LIGNE PAR OBJET.

    ; une ligne qui commence par « ; » est un commentaire (les lignes vides sont ignorees)
    el_portail  autocollant  courant  eleve  : Le portail
    ge_lambert  carte        courant  gendarme  : Monique Lambert | Maire du village. | Veut des résultats | vite.
    ^ id        ^ famille    ^ rareté ^ personnage  ^ nom affiché  ^ (facultatif) 1 à 3 lignes de texte

AVANT le « : » (separes par des espaces) :
    id           le nom interne : lettres minuscules sans accent, chiffres et _ ; il devient la constante
                 OBJET_<ID> (OBJET_EL_PORTAIL) pour les scripts et le code. Un seul objet par id.
    famille      voir FAMILLES ci-dessous (autocollant, carte, accessoire, badge, trophee...)
    rarete       courant, rare ou tresor (les trois jingles du coffre, doc 02, 6.3)
    personnage   gendarme, eleve, educatrice, rouxy (sa pioche), ou commun (dans la pioche des quatre)
    fixe         (facultatif) l'objet n'est JAMAIS tire au sort : seul un script le donne (coffre cache, coffre
                 d'episode, recompense). Les badges et les trophees sont toujours « fixe » sans l'ecrire.
    dessin=nom   (facultatif) le dessin 16 x 16 de l'objet : le fichier donnees/collection/dessins/<nom>.png.
                 Sans cette option, l'objet n'est pas encore dessine (le carnet montre alors une case par defaut).
    teinte=zone,n,RRGGBB   (facultatif, T49) l'objet est un accessoire qu'on peut PORTER : il change UNE couleur de la
                 palette du personnage joue. zone = tete ou corps (quelle palette : donnees/collection/tenues.txt),
                 n = la couleur de la palette, 1 a 3 (la 0 est transparente), RRGGBB = la nouvelle couleur.
                 Sans cette option, l'objet ne se porte pas (rien ne change pour les objets deja ecrits).
APRES le « : » : le nom affiche (18 caracteres au plus), puis, separes par « | », 0 a 3 lignes de texte de 18
caracteres au plus (le detail de la page Collection : le nom et 3 lignes, doc 02, partie 7). Les caracteres doivent
exister dans la police ; un symbole s'ecrit <COEUR>, <COCHE>... comme dans donnees/textes/.

Directive facultative (une ligne seule) :
    @missions eleve 58     le personnage a 58 missions : sa pioche (ses objets tirables + les communs tirables)
                           doit en compter au moins autant (doc 02, 6.4), sinon l'outil refuse.

LE NUMERO d'un objet est son RANG dans le fichier, a partir de 0 : c'est le numero de son bit dans la sauvegarde
(src/sauvegarde.inc : SVC_COLLECTION, 32 octets = 256 bits). REGLE : on AJOUTE a la FIN du fichier, on n'en retire
pas et on ne change pas l'ordre (comme donnees/drapeaux.txt). `python3 tools/collection.py liste donnees` montre
les numeros.

Ce que l'outil ECRIT dans le dossier de sortie (jamais suivi par git) :
  collection.inc          les CONSTANTES seules (aucun octet) : COLL_NB, COLL_FAM_xxx, COLL_RARE_xxx, COLL_PERSO_xxx,
                          COLL_PAGE_xxx, les decalages COLL_REC_xxx, OBJET_<ID>. Protegees par un garde-fou :
                          tout fichier de src/ peut l'inclure, une fois ou dix fois.
  collection_donnees.inc  les DONNEES (banque BANQUE_COLLECTION) : TableObjets, TableFamilles, TablePages. Inclus
                          une seule fois, par src/collection.asm.

FORMAT DANS LA ROM (banque BANQUE_COLLECTION ; lire avec CopierLointain ou en changeant de banque) :
  TableObjets      COLL_NB entrees de COLL_REC_TAILLE (8) octets, rangees par numero d'objet :
                      +0 COLL_REC_FAMILLE  numero de famille (COLL_FAM_xxx)
                      +1 COLL_REC_RARETE   COLL_RARE_COURANT, _RARE ou _TRESOR
                      +2 COLL_REC_PERSO    COLL_PERSO_xxx (COLL_PERSO_COMMUN = la pioche des quatre)
                      +3 COLL_REC_TIRAGE   1 = peut sortir d'un coffre au hasard, 0 = jamais tire au sort
                      +4 COLL_REC_DESSIN   numero du dessin (0, 1, 2... dans l'ordre d'apparition), COLL_SANS_DESSIN
                                           ($FF) = pas encore dessine
                      +5 COLL_REC_RESERVE  0 (reserve : palette de l'icone)
                      +6 COLL_REC_TEXTE    adresse (2 octets, meme banque) du nom et du texte :
                                           nom (octets de la police), TXT_FIN, puis les lignes de texte separees
                                           par TXT_LIGNE, puis TXT_FIN : c'est le format d'une boite de dialogue,
                                           le nom y tient la place du locuteur. Sans texte : nom, TXT_FIN, TXT_FIN.
  TableFamilles    COLL_FAM_NB entrees de COLL_FAMTAILLE (20) octets : la page (COLL_PAGE_xxx), puis le nom de la
                   famille (« Autocollant »), octets de la police finis par TXT_FIN, complete par des TXT_FIN.
  TablePages       COLL_PAGE_NB entrees de 3 octets : le nombre d'objets de la page, l'adresse (2 octets) de sa liste
                   (les numeros d'objet de la page, dans l'ordre du fichier, un octet chacun).
  Le bit d'un objet dans la sauvegarde : octet (numero div 8) de SVC_COLLECTION, bit (numero mod 8), 0 = poids faible.

T49, LES ACCESSOIRES. donnees/collection/tenues.txt dit, pour chaque heros, quelle palette de personnage (de
palettes.txt, [persos]) est sa tete et quelle palette est son corps. L'outil ecrit en plus, dans collection.inc,
ACC_NB, ACC_REC_xxx et ACC_ZONE_xxx, et dans collection_donnees.inc (banque BANQUE_COLLECTION) :
  TableAccessoires  ACC_NB entrees de ACC_REC_TAILLE (5) octets, rangees par numero d'objet :
                      +0 ACC_REC_OBJET   le numero de l'objet
                      +1 ACC_REC_ZONE    ACC_ZONE_TETE (0) ou ACC_ZONE_CORPS (1)
                      +2 ACC_REC_INDICE  la couleur changee dans la palette, 1 a 3
                      +3 ACC_REC_COULEUR la nouvelle couleur, mot de console (2 octets, bas puis haut)
  TableTenues       2 octets par heros (ordre HEROS_) : le numero de la palette de sa tete, de son corps.

Il REFUSE (message en francais : fichier, ligne, limite) : plus de 256 objets, un id invalide ou en double, une famille,
une rarete ou un personnage inconnus, une option inconnue, un nom affiche vide ou de plus de 18 caracteres, deux objets
de meme nom dans la meme famille pour le meme personnage, un texte de plus de 3 lignes ou une ligne de plus de 18
caracteres, une ligne de texte vide, un caractere absent de la police, un « : » oublie, un dessin dont le fichier est
absent ou qui n'est pas en 16 x 16, une directive @missions fausse, une pioche plus petite que le nombre de missions.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import police as police_mod  # noqa: E402
from dessins import ErreurDessin, Source, lire_couleur, lire_entier, rgb555  # noqa: E402

FICHIER = os.path.join("collection", "objets.txt")
DOSSIER_DESSINS = os.path.join("collection", "dessins")
OBJETS_MAX = 256            # la sauvegarde garde la collection sur 32 octets = 256 bits (doc 02, partie 10)
NOM_MAX = 18                # caracteres du nom affiche (une ligne de la boite)
LIGNE_MAX = 18              # caracteres d'une ligne de texte
LIGNES_MAX = 3              # lignes de texte (doc 02, partie 7 : « le nom et 3 lignes »)
DESSIN_TAILLE = 16          # dessin de 16 x 16 (doc 02, partie 7)
SANS_DESSIN = 0xFF
REC_TAILLE = 8
FAM_TAILLE = 20
ACC_TAILLE = 5              # T49 : un enregistrement de TableAccessoires
ZONES = ["tete", "corps"]   # T49 : les deux endroits ou un accessoire change une couleur
FICHIER_TENUES = os.path.join("collection", "tenues.txt")
NOM_ID = re.compile(r"^[a-z][a-z0-9_]*$")
ENTETE = "; Fichier fabrique par tools/collection.py - ne pas modifier a la main.\n"
CODES = dict(police_mod.CONTROLES)
TXT_FIN, TXT_LIGNE = CODES["FIN"], CODES["LIGNE"]

# Les pages du carnet (doc 02, partie 7) : (nom, libelle, cases visees a terme)
PAGES = [("badges", "Badges d'episode", 80), ("autocollants", "Autocollants", 64), ("habitants", "Habitants", 48),
         ("accessoires", "Accessoires", 32), ("trophees", "Trophees", 16)]

# Les familles : (nom du fichier, nom affiche, page, tire au sort par defaut). ON AJOUTE A LA FIN, on ne change pas
# l'ordre : le numero de famille est ecrit dans les donnees.
FAMILLES = [
    ("badge", "Badge d'épisode", "badges", False),            # un par episode : jamais au hasard (doc 02, 6.3)
    ("autocollant", "Autocollant", "autocollants", True),
    ("badge_club", "Badge de club", "autocollants", True),     # rangés avec les autocollants (doc 02, partie 7)
    ("badge_sortie", "Badge de sortie", "autocollants", True),
    ("metier", "Objet du métier", "autocollants", True),
    ("carte", "Carte d'habitant", "habitants", True),
    ("carte_ami", "Carte d'ami", "habitants", True),
    ("accessoire", "Accessoire", "accessoires", True),
    ("collier", "Collier", "accessoires", True),
    ("foulard", "Foulard", "accessoires", True),
    ("trophee", "Trophée", "trophees", False),                # automatique : jamais au hasard
    # familles des aventures dont les objets ne sont pas encore ecrits (docs 22 et 23) : page a confirmer
    ("photo", "Photo", "autocollants", True),
    ("dessin_offert", "Dessin offert", "autocollants", True),
    ("recette", "Recette", "autocollants", True),
    ("graine", "Graine", "autocollants", True),
    ("os", "Os", "autocollants", True),
    ("jouet", "Jouet", "autocollants", True),
]
RARETES = ["courant", "rare", "tresor"]
# Les personnages, dans l'ordre du document 02 (partie 1) ; « commun » vient apres les quatre.
PERSONNAGES = ["gendarme", "eleve", "educatrice", "rouxy", "commun"]
OPTIONS = ("fixe", "dessin=nom", "teinte=zone,n,RRGGBB")


def _ascii(s):
    import unicodedata
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode("ascii")


class Objet:
    def __init__(self, ident, numero, famille, rarete, perso, tirage, dessin, nom, texte, octets, ligne):
        self.ident, self.numero = ident, numero
        self.famille, self.rarete, self.perso = famille, rarete, perso      # des indices
        self.tirage = tirage                                                # 1 ou 0
        self.dessin = dessin                                                # nom du dessin ou None
        self.nom, self.texte = nom, texte                                   # chaines
        self.octets = octets                                                # nom + texte, octets de la police
        self.ligne = ligne
        self.num_dessin = SANS_DESSIN                                       # rempli par charger()
        self.teinte = None                                                  # T49 : (zone, n, (r, g, b)) ou None

    @property
    def symbole(self):
        return "OBJET_" + self.ident.upper()


class Collection:
    def __init__(self):
        self.objets = []          # dans l'ordre du fichier = par numero
        self.par_id = {}
        self.dessins = []         # les noms de dessins, dans l'ordre d'apparition
        self.missions = {}        # personnage -> nombre de missions (directive @missions)
        self.famille_noms = []    # octets de la police des noms de famille
        self.tenues = []          # T49 : [(palette de la tete, palette du corps)] par heros (vide : pas de fichier)

    def accessoires(self):
        """T49 : les objets qui se portent, dans l'ordre des numeros."""
        return [o for o in self.objets if o.teinte is not None]

    def pioche(self, perso):
        """Les objets que ce personnage peut tirer : les siens et les communs, quand ils sont tirables."""
        p = PERSONNAGES.index(perso)
        c = PERSONNAGES.index("commun")
        return [o for o in self.objets if o.tirage and o.perso in (p, c)]

    def par_page(self):
        """{indice de page: [objets]} dans l'ordre du fichier."""
        pages = {k: [] for k in range(len(PAGES))}
        for o in self.objets:
            pages[page_de(o.famille)].append(o)
        return pages


def page_de(famille):
    nom = FAMILLES[famille][2]
    return [p[0] for p in PAGES].index(nom)


def _encoder(texte, police, src, n, quoi):
    """Octets de la police pour `texte` ; rend (octets, nombre de caracteres visibles)."""
    out = bytearray()
    visibles = 0
    i = 0
    while i < len(texte):
        c = texte[i]
        if c in "{}":
            raise src.erreur(n, f"{quoi} « {texte} » : les codes { '{ }' } n'existent pas ici (pas de pause ni de choix)")
        if c == "<":
            j = texte.find(">", i)
            if j < 0:
                raise src.erreur(n, f"{quoi} « {texte} » : « < » sans « > » pour le fermer")
            nom = texte[i + 1:j].lower()
            if nom not in police.symboles:
                raise src.erreur(n, f"{quoi} : symbole « <{texte[i + 1:j]}> » inconnu (symboles : "
                                    + ", ".join(f"<{s.upper()}>" for s in police.symboles) + ")")
            out.append(police.symboles[nom])
            visibles += 1
            i = j + 1
        else:
            try:
                out += police.encoder(c)
            except ErreurDessin as e:
                raise src.erreur(n, f"{quoi} « {texte} » : {e}")
            visibles += 1
            i += 1
    return bytes(out), visibles


def _lire_dessin(donnees, nom, src, n):
    if not NOM_ID.match(nom):
        raise src.erreur(n, f"dessin « {nom} » : lettres minuscules sans accent, chiffres et _ seulement")
    chemin = os.path.join(donnees, DOSSIER_DESSINS, nom + ".png")
    court = os.path.join("donnees", DOSSIER_DESSINS, nom + ".png")
    if not os.path.isfile(chemin):
        raise src.erreur(n, f"dessin « {nom} » : le fichier {court} n'existe pas (le poser, ou ne pas écrire dessin=)")
    from PIL import Image
    with Image.open(chemin) as im:
        if im.size != (DESSIN_TAILLE, DESSIN_TAILLE):
            raise src.erreur(n, f"dessin « {nom} » : {DESSIN_TAILLE} x {DESSIN_TAILLE} attendu, "
                                f"{im.size[0]} x {im.size[1]} trouvé ({court})")


def _lire_teinte(texte, src, n):
    """« corps,2,D8E83A » -> (numero de zone, couleur 1 a 3, (r, g, b))."""
    morceaux = texte.split(",")
    if len(morceaux) != 3:
        raise src.erreur(n, f"teinte « {texte} » : écrire teinte=zone,n,RRGGBB (par exemple teinte=corps,2,D8E83A)")
    zone, col, rgb = morceaux
    if zone not in ZONES:
        raise src.erreur(n, f"teinte : zone « {zone} » inconnue (zones : {', '.join(ZONES)})")
    col = lire_entier(col, src, n, "teinte : numéro de couleur", 1, 3)
    return ZONES.index(zone), col, lire_couleur(rgb, src, n)


def _lire_tenues(donnees, chemin, racine):
    """donnees/collection/tenues.txt : « heros zone palette », 8 lignes. Rend [(palette tete, palette corps)] par heros,
    les palettes etant des numeros de [persos] dans palettes.txt."""
    from dessins import charger_palettes, lire_nom, lignes_utiles
    src = Source(chemin, racine)
    if not os.path.isfile(chemin):
        raise ErreurDessin(f"{src.court} : le fichier manque (il dit quelle palette est la tête et le corps de chaque héros)")
    pal = charger_palettes(os.path.join(donnees, "palettes.txt"), racine)
    res = {}
    for n, ligne in lignes_utiles(chemin):
        mots = ligne.split()
        if len(mots) != 3:
            raise src.erreur(n, "écrire : héros zone palette (par exemple : gendarme tete tete_kepi)")
        heros, zone, nom = mots
        if heros not in PERSONNAGES[:4]:
            raise src.erreur(n, f"héros « {heros} » inconnu (" + ", ".join(PERSONNAGES[:4]) + ")")
        if zone not in ZONES:
            raise src.erreur(n, f"zone « {zone} » inconnue (zones : {', '.join(ZONES)})")
        num = pal.role_perso(lire_nom(nom, src, n, "palette"))
        if num is None:
            raise src.erreur(n, f"palette « {nom} » absente de la section [persos] de palettes.txt")
        if (heros, zone) in res:
            raise src.erreur(n, f"« {heros} {zone} » est écrit deux fois")
        res[(heros, zone)] = num
    for h in PERSONNAGES[:4]:
        for z in ZONES:
            if (h, z) not in res:
                raise src.erreur(0, f"il manque la ligne « {h} {z} <palette> »")
    return [tuple(res[(h, z)] for z in ZONES) for h in PERSONNAGES[:4]]


def charger(donnees, chemin=None, police=None):
    """Lit donnees/collection/objets.txt (ou `chemin`), controle tout. Rend une Collection.
    Leve ErreurDessin au premier defaut. Fichier absent = collection vide."""
    racine = os.path.dirname(os.path.abspath(donnees))
    chemin = chemin or os.path.join(donnees, FICHIER)
    res = Collection()
    if not os.path.isfile(chemin):
        return res
    if police is None:
        police = police_mod.charger_police(donnees)
    src = Source(chemin, racine)
    familles = [f[0] for f in FAMILLES]
    vus = {}          # (famille, perso, nom affiche) -> ligne
    with open(chemin, encoding="utf-8") as f:
        lignes = f.readlines()
    for n, brut in enumerate(lignes, 1):
        ligne = brut.strip()
        if not ligne or ligne.startswith(";"):
            continue
        if ligne.startswith("@"):
            mots = ligne.split()
            if mots[0] != "@missions" or len(mots) != 3 or not re.fullmatch(r"\d+", mots[2]):
                raise src.erreur(n, f"directive « {ligne} » : écrire « @missions <personnage> <nombre> »")
            if mots[1] not in PERSONNAGES[:4]:
                raise src.erreur(n, f"personnage « {mots[1]} » inconnu dans @missions (" + ", ".join(PERSONNAGES[:4]) + ")")
            if mots[1] in res.missions:
                raise src.erreur(n, f"@missions {mots[1]} est déjà écrit")
            res.missions[mots[1]] = int(mots[2])
            continue
        avant, deux_points, apres = ligne.partition(":")
        mots = avant.split()
        if not deux_points:
            raise src.erreur(n, "il manque « : » avant le nom affiché (écrire : id famille rareté personnage : Nom)")
        if len(mots) < 4:
            raise src.erreur(n, "il faut, avant « : », l'id, la famille, la rareté et le personnage "
                                f"(trouvé : {' '.join(mots) or 'rien'})")
        ident, fam, rar, per = mots[:4]
        if len(res.objets) >= OBJETS_MAX:
            raise src.erreur(n, f"trop d'objets : {OBJETS_MAX} au plus (la sauvegarde garde la collection sur "
                                f"{OBJETS_MAX // 8} octets, un bit par objet ; numéros 0 à {OBJETS_MAX - 1})")
        if not NOM_ID.match(ident):
            raise src.erreur(n, f"id « {ident} » : lettres minuscules sans accent, chiffres et _ seulement, "
                                "en commençant par une lettre")
        if ident in res.par_id:
            raise src.erreur(n, f"l'objet « {ident} » existe déjà (ligne {res.par_id[ident].ligne})")
        if fam not in familles:
            raise src.erreur(n, f"famille « {fam} » inconnue (familles : {', '.join(familles)})")
        rar = _ascii(rar)
        if rar not in RARETES:
            raise src.erreur(n, f"rareté « {mots[2]} » inconnue (raretés : courant, rare, tresor)")
        if per not in PERSONNAGES:
            raise src.erreur(n, f"personnage « {per} » inconnu (personnages : {', '.join(PERSONNAGES)})")
        i_fam = familles.index(fam)
        tirage = 1 if FAMILLES[i_fam][3] else 0
        dessin = None
        teinte = None
        for opt in mots[4:]:
            if opt == "fixe":
                tirage = 0
            elif opt.startswith("teinte="):
                teinte = _lire_teinte(opt[len("teinte="):], src, n)
                if FAMILLES[i_fam][2] != "accessoires":
                    raise src.erreur(n, f"« teinte= » : seuls les objets de la page Accessoires se portent "
                                        f"(familles accessoire, collier, foulard), pas « {fam} »")
            elif opt.startswith("dessin="):
                dessin = opt[len("dessin="):]
                _lire_dessin(donnees, dessin, src, n)
            else:
                raise src.erreur(n, f"option « {opt} » inconnue (options : fixe, dessin=nom, teinte=zone,n,RRGGBB)")
        morceaux = [m.strip() for m in apres.split("|")]
        nom, textes = morceaux[0], morceaux[1:]
        if not nom:
            raise src.erreur(n, f"l'objet « {ident} » n'a pas de nom affiché (écrire « : Le nom »)")
        octets_nom, visibles = _encoder(nom, police, src, n, "nom")
        if visibles > NOM_MAX:
            raise src.erreur(n, f"nom « {nom} » : {visibles} caractères, le maximum est {NOM_MAX}")
        if len(textes) > LIGNES_MAX:
            raise src.erreur(n, f"l'objet « {ident} » : {len(textes)} lignes de texte, le maximum est {LIGNES_MAX}")
        corps = []
        for t in textes:
            if not t:
                raise src.erreur(n, f"l'objet « {ident} » : une ligne de texte est vide (ôter le « | » en trop)")
            o, v = _encoder(t, police, src, n, "texte")
            if v > LIGNE_MAX:
                raise src.erreur(n, f"texte « {t} » : {v} caractères, le maximum est {LIGNE_MAX} par ligne")
            corps.append(o)
        cle = (i_fam, per, nom)
        if cle in vus:
            raise src.erreur(n, f"« {nom} » existe déjà dans la famille « {fam} » pour « {per} » (ligne {vus[cle]}) : "
                                "deux objets de même nom se confondraient dans le carnet")
        vus[cle] = n
        octets = octets_nom + bytes((TXT_FIN,))
        octets += bytes((TXT_LIGNE,)).join(corps) + bytes((TXT_FIN,))
        o = Objet(ident, len(res.objets), i_fam, RARETES.index(rar), PERSONNAGES.index(per), tirage, dessin, nom,
                  " | ".join(textes), octets, n)
        o.teinte = teinte
        if dessin is not None:
            if dessin not in res.dessins:
                if len(res.dessins) >= SANS_DESSIN:
                    raise src.erreur(n, f"trop de dessins différents : {SANS_DESSIN} au plus")
                res.dessins.append(dessin)
            o.num_dessin = res.dessins.index(dessin)
        res.objets.append(o)
        res.par_id[ident] = o
    for k, (_, nom_aff, _, _) in enumerate(FAMILLES):
        octets, v = _encoder(nom_aff, police, src, 0, f"famille {FAMILLES[k][0]}")
        if v >= FAM_TAILLE:
            raise ErreurDessin(f"tools/collection.py : le nom de famille « {nom_aff} » est trop long")
        res.famille_noms.append(octets)
    # une page ne compte jamais 256 objets : son compteur tient sur un octet
    for k, objets in res.par_page().items():
        if len(objets) > 255:
            raise ErreurDessin(f"{src.court} : la page « {PAGES[k][0]} » compte {len(objets)} objets, le maximum est 255")
    # T49 : les accessoires ont besoin des tenues (quelle palette est la tete, quelle palette est le corps)
    tenues = os.path.join(donnees, FICHIER_TENUES)
    if res.accessoires() or os.path.isfile(tenues):
        res.tenues = _lire_tenues(donnees, tenues, racine)
    # la pioche : au moins autant d'objets que de missions (doc 02, 6.4)
    for perso, nb in res.missions.items():
        p = res.pioche(perso)
        if len(p) < nb:
            raise ErreurDessin(f"{src.court} : la pioche de « {perso} » compte {len(p)} objets tirables pour "
                               f"{nb} missions : il en faut au moins {nb} (ajouter {nb - len(p)} objet(s), propres "
                               "au personnage ou communs)")
    return res


# ---------------------------------------------------------------- assembleur
def _octets_asm(octets):
    return ["    db " + ", ".join(f"${b:02X}" for b in octets[i:i + 16]) for i in range(0, len(octets), 16)]


def asm_constantes(res):
    o = [ENTETE, "; Les constantes de la collection (aucun octet). Format : en tete de tools/collection.py.",
         "; Numero d'un objet = son rang dans donnees/collection/objets.txt = son bit dans la sauvegarde (SVC_COLLECTION).",
         "; Ce fichier peut etre inclus plusieurs fois (garde-fou ci-dessous).", "",
         "IF !DEF(COLLECTION_CONSTANTES)", "DEF COLLECTION_CONSTANTES EQU 1", "",
         f"DEF COLL_NB            EQU {len(res.objets)}      ; nombre d'objets ecrits",
         f"DEF COLL_MAX           EQU {OBJETS_MAX}     ; plafond : 32 octets de sauvegarde, 1 bit chacun",
         f"DEF COLL_SANS_DESSIN   EQU ${SANS_DESSIN:02X}    ; COLL_REC_DESSIN d'un objet pas encore dessine",
         f"DEF COLL_NB_DESSINS    EQU {len(res.dessins)}", "",
         "; Un enregistrement de TableObjets (COLL_REC_TAILLE octets par objet)",
         "DEF COLL_REC_FAMILLE   EQU 0", "DEF COLL_REC_RARETE    EQU 1", "DEF COLL_REC_PERSO     EQU 2",
         "DEF COLL_REC_TIRAGE    EQU 3", "DEF COLL_REC_DESSIN    EQU 4", "DEF COLL_REC_RESERVE   EQU 5",
         "DEF COLL_REC_TEXTE     EQU 6", f"DEF COLL_REC_TAILLE    EQU {REC_TAILLE}", "",
         "; Les familles (numero ecrit dans COLL_REC_FAMILLE ; une entree de TableFamilles = COLL_FAMTAILLE octets)"]
    for k, (nom, _, _, _) in enumerate(FAMILLES):
        o.append(f"DEF COLL_FAM_{nom.upper():<14} EQU {k}")
    o += [f"DEF COLL_FAM_NB          EQU {len(FAMILLES)}", f"DEF COLL_FAMTAILLE       EQU {FAM_TAILLE}", "",
          "; Les raretes"]
    for k, nom in enumerate(RARETES):
        o.append(f"DEF COLL_RARE_{nom.upper():<9} EQU {k}")
    o += [f"DEF COLL_RARE_NB        EQU {len(RARETES)}", "",
          "; Les personnages (ordre du doc 02, partie 1) ; COMMUN = dans la pioche des quatre"]
    for k, nom in enumerate(PERSONNAGES):
        o.append(f"DEF COLL_PERSO_{nom.upper():<10} EQU {k}")
    o += ["", "; Les pages du carnet (T48) : nombre d'objets de chaque page, et nombre de cases visees (doc 02, partie 7)"]
    pages = res.par_page()
    for k, (nom, _, vise) in enumerate(PAGES):
        o.append(f"DEF COLL_PAGE_{nom.upper():<12} EQU {k}")
    o.append(f"DEF COLL_PAGE_NB           EQU {len(PAGES)}")
    for k, (nom, _, vise) in enumerate(PAGES):
        o.append(f"DEF COLL_PAGE_{nom.upper()}_NB EQU {len(pages[k])}   ; {len(pages[k])} objets, {vise} cases visees")
    o += ["", "; La pioche de chaque personnage : ses objets tirables PLUS les communs tirables (doc 02, 6.4)"]
    nb_commun = sum(1 for x in res.objets if x.tirage and x.perso == 4)
    for k, nom in enumerate(PERSONNAGES[:4]):
        propres = sum(1 for x in res.objets if x.tirage and x.perso == k)
        o.append(f"DEF COLL_PIOCHE_{nom.upper():<10} EQU {propres + nb_commun}   ; {propres} propres + {nb_commun} communs")
    o += ["", "; T49 : les accessoires qu'on porte (TableAccessoires : ACC_REC_TAILLE octets par accessoire)",
          f"DEF ACC_NB             EQU {len(res.accessoires())}", f"DEF ACC_REC_TAILLE     EQU {ACC_TAILLE}",
          "DEF ACC_REC_OBJET      EQU 0", "DEF ACC_REC_ZONE       EQU 1", "DEF ACC_REC_INDICE     EQU 2",
          "DEF ACC_REC_COULEUR    EQU 3"]
    for k, z in enumerate(ZONES):
        o.append(f"DEF ACC_ZONE_{z.upper():<10} EQU {k}")
    o.append(f"DEF ACC_ZONES          EQU {len(ZONES)}")
    o += ["", "; Un numero par objet (OBJET_<ID>), pour les scripts et le code"]
    for x in res.objets:
        o.append(f"DEF {x.symbole} EQU {x.numero}")
    o += ["", "ENDC", ""]
    return "\n".join(o)


def asm_donnees(res):
    o = [ENTETE, "; Les donnees de la collection, en banque BANQUE_COLLECTION (src/materiel.inc). Format : en tete de",
         "; tools/collection.py. Inclus UNE fois, par src/collection.asm.", "",
         'SECTION "Collection_donnees", ROMX, BANK[BANQUE_COLLECTION]', "",
         "EXPORT TableObjets, TableObjetsFin, TableFamilles, TableFamillesFin, TablePages, TablePagesFin", "",
         f"; {len(res.objets)} objets x {REC_TAILLE} octets : famille, rarete, personnage, tirage, dessin, reserve, adresse du texte",
         "TableObjets:"]
    for x in res.objets:
        o.append(f"    db {x.famille}, {x.rarete}, {x.perso}, {x.tirage}, "
                 f"{x.num_dessin if x.dessin is not None else 'COLL_SANS_DESSIN'}, 0")
        o.append(f"    dw ObjetTexte{x.numero:03d}      ; {x.numero} : {x.ident}")
    o += ["TableObjetsFin:", "", f"; {len(FAMILLES)} familles x {FAM_TAILLE} octets : page, nom (fini par TXT_FIN)",
          "TableFamilles:"]
    for k, (nom, _, page, _) in enumerate(FAMILLES):
        octets = res.famille_noms[k]
        pad = bytes((TXT_FIN,)) * (FAM_TAILLE - 1 - len(octets))
        o.append(f"    ; {k} : {nom}")
        o.append(f"    db {[p[0] for p in PAGES].index(page)}")
        o += _octets_asm(octets + pad)
    o += ["TableFamillesFin:", "", "; une entree par page : nombre d'objets, adresse de la liste de leurs numeros",
          "TablePages:"]
    for k, (nom, _, _) in enumerate(PAGES):
        o.append(f"    db {len(res.par_page()[k])}")
        o.append(f"    dw ListePage{k}      ; {nom}")
    o += ["TablePagesFin:", ""]
    for k, (nom, _, _) in enumerate(PAGES):
        o.append(f"ListePage{k}:      ; {nom}")
        nums = [x.numero for x in res.par_page()[k]]
        if nums:
            o += _octets_asm(nums)
        else:
            o.append("    ; (page vide)")
    acc = res.accessoires()
    o += ["", "EXPORT TableAccessoires, TableTenues", "",
          f"; T49 : {len(acc)} accessoire(s) x {ACC_TAILLE} octets : objet, zone, couleur changee, nouvelle couleur (mot)",
          "TableAccessoires:"]
    for x in acc:
        zone, col, rgb = x.teinte
        o.append(f"    db {x.numero}, {zone}, {col}")
        o.append(f"    dw ${rgb555(rgb):04X}      ; {x.ident} : {ZONES[zone]}, couleur {col}")
    if not acc:
        o.append("    ; (aucun accessoire)")
    o += ["", "; T49 : par heros (ordre HEROS_), le numero de la palette de personnage de sa tete puis de son corps",
          "TableTenues:"]
    for h, nom in enumerate(PERSONNAGES[:4]):
        t = res.tenues[h] if res.tenues else (0, 0)
        o.append(f"    db {t[0]}, {t[1]}      ; {nom}")
    o += ["", "; Le nom et le texte de chaque objet : nom, TXT_FIN, lignes separees par TXT_LIGNE, TXT_FIN"]
    for x in res.objets:
        o.append(f"ObjetTexte{x.numero:03d}:      ; {x.ident} : {_ascii(x.nom)}")
        o += _octets_asm(x.octets)
    o.append("")
    return "\n".join(o)


def taille_donnees(res):
    """Octets pris par les donnees dans la banque."""
    textes = sum(len(x.octets) for x in res.objets)
    listes = len(res.objets)
    return (len(res.objets) * REC_TAILLE + len(FAMILLES) * FAM_TAILLE + len(PAGES) * 3 + listes + textes
            + len(res.accessoires()) * ACC_TAILLE + 8)


def fabriquer(donnees, sortie):
    res = charger(donnees)
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "collection.inc"), "w", encoding="utf-8") as f:
        f.write(asm_constantes(res))
    with open(os.path.join(sortie, "collection_donnees.inc"), "w", encoding="utf-8") as f:
        f.write(asm_donnees(res))
    pages = res.par_page()
    detail = ", ".join(f"{PAGES[k][0]} {len(pages[k])}/{PAGES[k][2]}" for k in range(len(PAGES)))
    print(f"collection : {len(res.objets)} objet(s) sur {OBJETS_MAX} au plus, {taille_donnees(res)} octets "
          f"(banque BANQUE_COLLECTION) ; pages : {detail}")
    return res


def liste(donnees):
    res = charger(donnees)
    for x in res.objets:
        print(f"{x.numero:3d}  {x.ident:<22} {FAMILLES[x.famille][0]:<13} {RARETES[x.rarete]:<8} "
              f"{PERSONNAGES[x.perso]:<10} {'tire' if x.tirage else 'fixe'}  {x.nom}")
    return res


def main(argv):
    try:
        if len(argv) == 3 and argv[1] == "liste":
            liste(argv[2])
        elif len(argv) == 3:
            fabriquer(argv[1], argv[2])
        else:
            print("usage : collection.py <dossier donnees> <dossier de sortie>\n"
                  "        collection.py liste <dossier donnees>", file=sys.stderr)
            return 2
    except ErreurDessin as e:
        print(f"ERREUR (collection) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
