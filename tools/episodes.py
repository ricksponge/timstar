#!/usr/bin/env python3
"""Module « episodes » (ticket T35) : les donnees d'un episode, ecrites en texte, deviennent des donnees assembleur.

Une aventure est une suite d'episodes. Un episode : un carton, une ouverture, 2 a 4 missions (M1, 25 nov. 2026 : le joueur les
choisit dans l'ordre qu'il veut ; l'ordre de la ligne `missions` ne sert qu'a l'affichage), une scene de fin, un ecran de fin (doc v2/02, partie 5). L'auteur ecrit dans donnees/episodes/*.txt (un fichier par
aventure). Un episode = un bloc :

    ; une ligne qui commence par « ; » est un commentaire (les lignes vides sont ignorees)
    [gendarme_01_premier_jour]       le nom (minuscules, chiffres, _) : il devient la constante EP_GENDARME_01_PREMIER_JOUR
    heros gendarme                   a qui est l'aventure : gendarme, eleve, educatrice, rouxy
                                     (les noms sont ceux des HEROS_... de src/heros.asm)
    rang 1                           sa place DANS SON AVENTURE, de 1 a 32 : c'est le numero que le carton affiche
                                     (« Episode 1 ») et le bit « episode termine » de la sauvegarde (rang - 1)
    titre Premier jour               le titre, 18 caracteres au plus par ligne ; deux lignes au plus,
                                     separees par « | » (comme un bilan de mission)
    saison debut septembre           le moment de l'annee, 18 caracteres au plus : le carton l'affiche (T36)
    jour samedi                      (facultatif, T53) le jour de la semaine que l'episode IMPOSE tant qu'il se joue :
                                     lundi, mardi, mercredi, jeudi, vendredi, samedi ou dimanche. Sans cette ligne : lundi.
    missions panneau_ecole, doudou_perdu
                                     (facultatif) les missions de l'episode (rangement et affichage, aucun ordre impose), 4 au plus. Ce sont les
                                     noms de donnees/missions/*.txt. Sans cette ligne : aucune mission encore ecrite
                                     (le titre et le rang existent quand meme : le contenu viendra).

Le NUMERO d'un episode (le parametre de la commande de script `episode N`, et sa place dans TableEpisodes) n'est pas
ecrit par l'auteur : il se calcule, « heros x 32 + rang - 1 ». Deux episodes ne peuvent donc pas se marcher dessus.

Ce que l'outil ECRIT dans le dossier de sortie (jamais suivi par git) :
  episodes.inc           NB_EPISODES et les constantes EP_xxx (aucun octet : inclus en banque 0)
  episodes_jours.inc     (T53) TableEpisodesJour : un octet par numero d'episode, le jour qu'il impose (JOUR_ de saisons.inc),
                         inclus en banque BANQUE_TEMPS par src/saisons.asm
  episodes_donnees.inc   TableEpisodes (banque BANQUE_EPISODES : EPISODE_TAILLE octets par numero, voir les EPI_xxx
                         en tete de src/episode.asm) et les textes (titre, saison), chacun fini par 0 ; les deux
                         lignes d'un titre sont separees par TXT_LIGNE.

T37 (REJOUER). Une mission finie peut etre rejouee (src/rejouer.asm). Pour cela chaque mission DECLARE sa plage de drapeaux
(« drapeaux premier dernier » dans donnees/missions/*.txt) et, si elle en a un, son point de depart (« depart ECRAN col ligne »).
L'outil en fait TableRejouer (dans episodes_donnees.inc, banque BANQUE_EPISODES) : RJ_TAILLE octets par numero de mission,
+0 nombre de drapeaux (0 = la mission ne se rejoue pas), +1 moitie (0 communs, 1 propres), +2 decalage du premier dans sa moitie,
+3 ecran de depart (E_AUCUN : on reste ou l'on est), +4 colonne, +5 ligne. Il REFUSE : un drapeau inconnu, le premier apres le
dernier, une plage a cheval sur les deux moities ou sur deux personnages ou sur les drapeaux du moteur, une plage d'une mission
qui touche celle d'une autre, un drapeau propre d'un autre personnage que celui de l'episode, un depart sur un ecran inconnu, sur
une case hors de l'ecran, bloquee ou occupee, un depart sans plage.

Il REFUSE (message en francais : fichier, ligne, limite) : un episode mal forme (ligne inconnue, ligne en double,
rubrique absente), un nom deja pris, un heros inconnu, un rang hors de 1 a 32, un heros et un rang deja pris, un
titre ou une saison trop long ou avec un caractere absent de la police, plus de deux lignes de titre, une mission
inconnue, une mission ecrite deux fois, une mission qui appartient deja a un autre episode, plus de 4 missions.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402
import drapeaux as drapeaux_mod  # noqa: E402
import missions as missions_mod  # noqa: E402
import police as police_mod  # noqa: E402
import saisons as saisons_mod  # noqa: E402  (T53 : les noms des jours)
from dessins import ErreurDessin, Source  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RACINE, "src")
LIGNE_MAX = 18               # un titre (par ligne) ou une saison : la largeur d'une ligne de boite, comme une mission
TITRE_LIGNES_MAX = 2
ENTETE = "; Fichier fabrique par tools/episodes.py - ne pas modifier a la main.\n"
TXT_FIN = dict(police_mod.CONTROLES)["FIN"]
TXT_LIGNE = dict(police_mod.CONTROLES)["LIGNE"]

RE_BLOC = re.compile(r"^\[([^\]]*)\]\s*$")
RE_NUMERO = re.compile(r"^\d+$")
RUBRIQUES = ("heros", "rang", "titre", "saison", "missions", "jour")


LARGEUR, HAUTEUR = 20, 18     # les cases d'un ecran (les memes que tools/cartes.py)
E_AUCUN = 255                 # pas d'ecran de depart (le meme que E_AUCUN de ecrans.inc)


def lire_def(nom, chemin):
    """La valeur d'un « DEF <nom> EQU <nombre> » d'un fichier de src/ : les numeros se lisent a la source."""
    with open(chemin, encoding="utf-8") as f:
        m = re.search(r"^\s*DEF\s+%s\s+EQU\s+(\d+|\$[0-9A-Fa-f]+)" % nom, f.read(), re.M)
    assert m, f"{nom} n'est pas defini dans {chemin}"
    n = m.group(1)
    return int(n[1:], 16) if n.startswith("$") else int(n)


def reglages(dossier_src=None):
    """Les numeros partages, lus dans src/ : les heros (src/heros.asm), les limites (src/episode.asm)."""
    dossier_src = dossier_src or SRC
    chemin_heros = os.path.join(dossier_src, "heros.asm")
    with open(chemin_heros, encoding="utf-8") as f:
        heros = {m.group(1).lower(): int(m.group(2))
                 for m in re.finditer(r"^\s*DEF\s+HEROS_([A-Z]+)\s+EQU\s+(\d+)", f.read(), re.M)}
    nb = heros.pop("nb", None)
    chemin_ep = os.path.join(dossier_src, "episode.asm")
    return {"heros": heros, "heros_nb": nb,
            "rangs_max": lire_def("EPISODE_RANGS_MAX", chemin_ep),
            "missions_max": lire_def("EPISODE_MISSIONS_MAX", chemin_ep)}


class Episode:
    def __init__(self, nom, src, n):
        self.nom, self.src, self.ligne_fichier = nom, src, n
        self.heros = None           # le nom (« gendarme »)
        self.heros_numero = None
        self.rang = None
        self.titre = None           # le texte entier, avec ses « | »
        self.titre_lignes = []      # [(texte, octets)]
        self.saison = None
        self.saison_octets = None
        self.missions = []          # [(nom, numero)] dans l'ordre
        self.jour = 0               # T53 : le jour impose (JOUR_LUNDI = 0 par defaut)

    @property
    def constante(self):
        return "EP_" + self.nom.upper()

    @property
    def numero(self):
        """Sa place dans TableEpisodes et le parametre de `episode N` : heros x rangs_max + rang - 1."""
        return self.heros_numero * self._rangs_max + self.rang - 1


def _ascii(s):
    import unicodedata
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode("ascii")


def _texte(police, texte, src, n, quoi, maxi=LIGNE_MAX):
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


def lire_fichier(chemin, police, racine, regl, missions_par_nom):
    """Lit un fichier d'episodes. Rend la liste des Episode (controles un par un)."""
    src = Source(chemin, racine)
    episodes = []
    e = None
    vus = set()

    def fermer(n):
        nonlocal e
        if e is None:
            return
        for rub in ("heros", "rang", "titre", "saison"):
            if rub not in vus:
                raise src.erreur(e.ligne_fichier, f"épisode « {e.nom} » : il manque la ligne « {rub} »")
        episodes.append(e)
        e = None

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
                raise src.erreur(n, "« [] » : il manque le nom de l'épisode")
            e = Episode(dessins.lire_nom(nom, src, n, "nom d'épisode"), src, n)
            e._rangs_max = regl["rangs_max"]
            e._missions_max = regl["missions_max"]
            vus = set()
            continue
        if e is None:
            raise src.erreur(n, f"« {ligne} » : du texte avant le premier « [nom] » "
                                "(chaque épisode commence par une ligne [nom_de_l_episode])")
        mots = ligne.split(None, 1)
        cle, reste = mots[0].lower(), (mots[1].strip() if len(mots) > 1 else "")
        if cle not in RUBRIQUES:
            raise src.erreur(n, f"ligne incomprise : « {ligne} » (rubriques : " + ", ".join(RUBRIQUES) + ")")
        if cle in vus:
            raise src.erreur(n, f"la ligne « {cle} » est écrite deux fois dans l'épisode « {e.nom} »")
        vus.add(cle)
        if cle == "heros":
            if reste.lower() not in regl["heros"]:
                raise src.erreur(n, f"héros « {reste} » inconnu : " + ", ".join(sorted(regl["heros"]))
                                 + " (les HEROS_... de src/heros.asm)")
            e.heros = reste.lower()
            e.heros_numero = regl["heros"][e.heros]
        elif cle == "rang":
            if not RE_NUMERO.match(reste) or not 1 <= int(reste) <= regl["rangs_max"]:
                raise src.erreur(n, f"rang « {reste} » : un nombre de 1 à {regl['rangs_max']} "
                                    "(la place de l'épisode dans son aventure)")
            e.rang = int(reste)
        elif cle == "titre":
            lignes = [x.strip() for x in reste.split("|")]
            if len(lignes) > TITRE_LIGNES_MAX:
                raise src.erreur(n, f"titre : {len(lignes)} lignes, le maximum est {TITRE_LIGNES_MAX} "
                                    "(les lignes sont séparées par « | »)")
            e.titre = reste
            e.titre_lignes = [(x, _texte(police, x, src, n, "ligne du titre")) for x in lignes]
        elif cle == "saison":
            e.saison = reste
            e.saison_octets = _texte(police, reste, src, n, "saison")
        elif cle == "jour":
            if reste.lower() not in saisons_mod.JOURS:
                raise src.erreur(n, f"jour « {reste} » inconnu : " + ", ".join(saisons_mod.JOURS))
            e.jour = saisons_mod.JOURS.index(reste.lower())
        elif cle == "missions":
            noms = [x.strip() for x in reste.split(",") if x.strip()]
            if len(noms) > regl["missions_max"]:
                raise src.erreur(n, f"missions : {len(noms)} missions, le maximum est {regl['missions_max']} "
                                    "(doc v2/02, partie 5 : 2 à 4 missions par épisode)")
            for nom_m in noms:
                if nom_m not in missions_par_nom:
                    raise src.erreur(n, f"mission « {nom_m} » inconnue (les [nom] de donnees/missions/*.txt)")
                if nom_m in [x for x, _ in e.missions]:
                    raise src.erreur(n, f"la mission « {nom_m} » est écrite deux fois dans l'épisode « {e.nom} »")
                e.missions.append((nom_m, missions_par_nom[nom_m].numero))
    fermer(len(brutes))
    return episodes


def charger_episodes(donnees, dossier=None, police=None, dossier_src=None, liste_missions=None):
    """Lit donnees/episodes/*.txt (ou `dossier`), controle tout. Rend la liste des Episode, triee par numero."""
    racine = os.path.dirname(os.path.abspath(donnees))
    if police is None:
        police = police_mod.charger_police(donnees)
    if liste_missions is None:
        liste_missions = missions_mod.charger_missions(donnees, police=police)
    missions_par_nom = {m.nom: m for m in liste_missions}
    regl = reglages(dossier_src)
    dossier = dossier or os.path.join(donnees, "episodes")
    fichiers = sorted(f for f in os.listdir(dossier) if f.endswith(".txt")) if os.path.isdir(dossier) else []
    par_nom, par_numero, par_mission = {}, {}, {}
    liste = []
    for f in fichiers:
        for e in lire_fichier(os.path.join(dossier, f), police, racine, regl, missions_par_nom):
            if e.nom in par_nom:
                av = par_nom[e.nom]
                raise e.src.erreur(e.ligne_fichier, f"l'épisode « {e.nom} » existe déjà "
                                                    f"({av.src.court} ligne {av.ligne_fichier})")
            if e.numero in par_numero:
                av = par_numero[e.numero]
                raise e.src.erreur(e.ligne_fichier, f"le rang {e.rang} de {e.heros} est déjà pris par l'épisode "
                                                    f"« {av.nom} » ({av.src.court} ligne {av.ligne_fichier})")
            for nom_m, _ in e.missions:
                if nom_m in par_mission:
                    av = par_mission[nom_m]
                    raise e.src.erreur(e.ligne_fichier, f"la mission « {nom_m} » est déjà dans l'épisode "
                                                        f"« {av.nom} » ({av.src.court} ligne {av.ligne_fichier}) : "
                                                        "une mission n'appartient qu'à un seul épisode")
                par_mission[nom_m] = e
            par_nom[e.nom], par_numero[e.numero] = e, e
            liste.append(e)
    liste.sort(key=lambda x: x.numero)
    return liste


# ---------------------------------------------------------------- rejouer (T37)
def table_rejouer(liste_missions, liste_episodes, donnees, ecrans=None):
    """{numero de mission: (nombre de drapeaux, moitie, decalage, ecran, colonne, ligne)} pour les missions qui se rejouent.
    `ecrans` : ce que rend cartes.charger_ecrans (None = le lire, seulement si une mission a un depart)."""
    drap = drapeaux_mod.charger(donnees)
    mat, _ = drapeaux_mod.plages()
    moitie_propre = mat["MOITIE_PROPRE_DEBUT"]
    heros_de_mission = {}
    for ep in liste_episodes:
        for nom_m, _ in ep.missions:
            heros_de_mission[nom_m] = ep.heros
    lignes, pris = {}, {}                         # pris : numero de drapeau -> nom de la mission
    for m in liste_missions:
        if m.depart is not None and m.drapeaux is None:
            raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : une ligne « depart » sans ligne « drapeaux » "
                                                "(une mission qui ne se rejoue pas n'a pas de départ)")
        if m.drapeaux is None:
            continue
        premier, dernier = m.drapeaux
        for nom_d in (premier, dernier):
            if nom_d not in drap:
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : le drapeau « {nom_d} » n'existe pas "
                                                    f"(donnees/{drapeaux_mod.FICHIER})")
        a, b = drap[premier], drap[dernier]
        if a.propre and a.qui != drapeaux_mod.QUI_TOUS and a.zone != b.zone:
            raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : « {premier} » et « {dernier} » sont dans deux zones "
                                                "différentes des drapeaux propres (PLAGE_AVENTURE, PLAGE_AVENTURE_BIS et "
                                                "la zone haute, T101 et ticket PLACE) : une plage de mission doit tenir dans une seule. Déclarer ses drapeaux "
                                                "ensemble, d'un seul côté de la jonction (remplir la fin de la première zone "
                                                "avec des drapeaux de réserve)")
        if a.numero > b.numero:
            raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : « {premier} » vient après « {dernier} » dans "
                                                f"donnees/{drapeaux_mod.FICHIER} (écrire le premier, puis le dernier)")
        if a.propre != b.propre or a.qui != b.qui:
            raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : « {premier} » et « {dernier} » ne sont pas de la même "
                                                "moitié (communs d'un côté, propres à un personnage de l'autre)")
        if a.qui == drapeaux_mod.QUI_TOUS:
            raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : « {premier} » est un drapeau du moteur "
                                                "(@propre tous) : une mission n'en prend pas")
        heros = heros_de_mission.get(m.nom)
        if a.propre and heros is not None and a.qui != heros:
            raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : ses drapeaux sont propres à « {a.qui} », "
                                                f"mais son épisode est celui de « {heros} »")
        for k in range(a.numero, b.numero + 1):
            if k in pris:
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : le drapeau numéro {k} est déjà dans la plage de "
                                                    f"la mission « {pris[k]} » (deux missions ne se partagent aucun drapeau)")
            pris[k] = m.nom
        nb = b.numero - a.numero + 1
        debut = a.numero - (moitie_propre if a.propre else 0)
        ecran = E_AUCUN
        col = ligne = 0
        if m.depart is not None:
            ident, col, ligne = m.depart
            import cartes as cartes_mod   # (lourd : seulement si un depart est ecrit)
            if ecrans is None:
                ecrans = cartes_mod.charger_ecrans(donnees)
            tous, _, _, persos = ecrans
            ecran = cartes_mod.numero_ecran(ident)
            if ident not in tous:
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : l'écran « {ident} » du départ n'existe pas "
                                                    "(donnees/ecrans/)")
            if not (0 <= col < LARGEUR and 0 <= ligne < HAUTEUR):
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : départ en colonne {col}, ligne {ligne} : "
                                                    f"hors de l'écran ({LARGEUR} colonnes × {HAUTEUR} lignes)")
            if cartes_mod.collision(tous[ident], persos)[ligne][col]:
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : la case de départ (colonne {col}, ligne {ligne}) "
                                                    f"de {ident} est bloquée (un bloc solide ou un personnage)")
            if any(q["col"] == col and q["ligne"] == ligne for q in tous[ident].portes):
                raise m.src.erreur(m.ligne_fichier, f"mission « {m.nom} » : la case de départ est une porte de {ident}")
        lignes[m.numero] = (nb, 1 if a.propre else 0, debut, ecran, col, ligne)
    return lignes


def asm_rejouer(liste_missions, lignes, taille):
    """TableRejouer : une entree de `taille` octets par numero de mission (a zero : cette mission ne se rejoue pas)."""
    nb = (liste_missions[-1].numero + 1) if liste_missions else 0
    par_numero = {m.numero: m for m in liste_missions}
    o = ["", "; --- T37 : rejouer. Une entree par numero de mission (RJ_xxx de src/rejouer.asm) :",
         ";   +0 nombre de drapeaux (0 = ne se rejoue pas)  +1 moitie (0 communs, 1 propres)  +2 decalage du premier",
         ";   +3 ecran de depart (E_AUCUN : on reste ou l'on est)  +4 colonne  +5 ligne", "",
         'SECTION "Episode_rejouer", ROMX, BANK[BANQUE_EPISODES]', "",
         "EXPORT TableRejouer, TableRejouerFin   ; visibles dans le fichier .sym (tests)",
         "TableRejouer:"]
    for k in range(nb):
        m = par_numero.get(k)
        r = lignes.get(k)
        if r is None:
            o.append(f"    ds RJ_TAILLE, 0                 ; {k} : {m.nom if m else '(aucune mission)'} : ne se rejoue pas")
        else:
            n_dr, moitie, debut, ecran, col, ligne = r
            ec = "E_AUCUN" if ecran == E_AUCUN else "E_" + m.depart[0].replace("-", "_")
            o.append(f"    db {n_dr}, {moitie}, {debut}, {ec}, {col}, {ligne}"
                     f"       ; {k} : {m.nom} (drapeaux, moitie, premier, depart)")
    o += ["TableRejouerFin:", f"ASSERT TableRejouerFin - TableRejouer == {nb} * RJ_TAILLE", ""]
    return "\n".join(o)


# ---------------------------------------------------------------- assembleur
def _octets_asm(octets):
    return ["    db " + ", ".join(f"${b:02X}" for b in octets[i:i + 16]) for i in range(0, len(octets), 16)]


def _chaine(etiquette, octets, commentaire):
    return [f"{etiquette}:   ; {commentaire}"] + _octets_asm(bytes(octets) + bytes((TXT_FIN,)))


def asm_constantes(liste):
    """episodes.inc : les constantes seules (aucun octet : ce fichier est inclus en banque 0)."""
    nb = (liste[-1].numero + 1) if liste else 0
    o = [ENTETE, "; Les episodes (doc v2/02, partie 5). Un numero = heros x EPISODE_RANGS_MAX + rang - 1.",
         "; Le format du fichier texte et celui de la table : en tete de tools/episodes.py et de src/episode.asm.", "",
         f"DEF NB_EPISODES EQU {nb}"]
    for e in liste:
        o.append(f"DEF {e.constante} EQU {e.numero}       ; {e.heros} {e.rang} : {_ascii(e.titre)}")
    return "\n".join(o) + "\n"


def asm_donnees(liste):
    """episodes_donnees.inc : la table et les textes, en banque BANQUE_EPISODES."""
    nb = (liste[-1].numero + 1) if liste else 0
    o = [ENTETE, "; La table des episodes et leurs textes, en banque BANQUE_EPISODES (src/materiel.inc).",
         "; Une entree : EPISODE_TAILLE octets (voir les EPI_xxx de src/episode.asm) :",
         ";   +0 nombre de missions   +1 les missions dans l'ordre (EPISODE_MISSIONS_MAX octets)",
         ";   +5 adresse du titre     +7 adresse de la saison   (les deux dans cette banque)",
         "; Une entree dont l'adresse du titre est 0 : pas d'episode a ce numero.", "",
         'SECTION "Episode_donnees", ROMX, BANK[BANQUE_EPISODES]', "",
         "EXPORT TableEpisodes, TableEpisodesFin   ; visibles dans le fichier .sym (tests)",
         "TableEpisodes:"]
    par_numero = {e.numero: e for e in liste}
    for k in range(nb):
        e = par_numero.get(k)
        if e is None:
            o.append(f"    ds EPISODE_TAILLE, 0            ; {k} : (aucun episode)")
            continue
        o.append(f"    db {len(e.missions)}                           ; {k} : {e.heros} {e.rang}, "
                 f"{_ascii(e.titre)} ({len(e.missions)} mission(s))")
        places = [f"M_{n.upper()}" for n, _ in e.missions]
        places += ["MISSION_AUCUNE"] * (e._missions_max - len(places))
        o.append("    db " + ", ".join(places))
        o.append(f"    dw Episode_{e.nom}_titre, Episode_{e.nom}_saison")
    o += ["TableEpisodesFin:", ""]
    for e in liste:
        o.append(f"EXPORT Episode_{e.nom}_titre, Episode_{e.nom}_saison")
        octets = bytearray()
        for i, (_, oc) in enumerate(e.titre_lignes):
            if i:
                octets.append(TXT_LIGNE)
            octets += oc
        o += _chaine(f"Episode_{e.nom}_titre", octets,
                     "titre : " + " / ".join(_ascii(t) for t, _ in e.titre_lignes))
        o += _chaine(f"Episode_{e.nom}_saison", e.saison_octets, "saison : " + _ascii(e.saison))
        o.append("")
    return "\n".join(o)


def asm_jours(liste):
    """T53 episodes_jours.inc : le jour impose par chaque episode, un octet par numero (lundi si pas d'episode)."""
    nb = (liste[-1].numero + 1) if liste else 0
    par_numero = {e.numero: e for e in liste}
    o = [ENTETE, "; Le jour de la semaine que chaque episode impose (JOUR_ de src/saisons.inc), un octet par numero d'episode.",
         "; Inclus en banque BANQUE_TEMPS par src/saisons.asm. NB_EPISODES entrees.", "",
         "TableEpisodesJour:"]
    for k in range(nb):
        e = par_numero.get(k)
        o.append(f"    db {e.jour if e else 0}                           ; {k} : " + (e.nom if e else "(aucun episode)"))
    o += ["TableEpisodesJourFin:", f"ASSERT TableEpisodesJourFin - TableEpisodesJour == {nb}", ""]
    return "\n".join(o)


def fabriquer(donnees, sortie, dossier_src=None):
    police = police_mod.charger_police(donnees)
    liste_missions = missions_mod.charger_missions(donnees, police=police)
    liste = charger_episodes(donnees, dossier_src=dossier_src, police=police, liste_missions=liste_missions)
    lignes = table_rejouer(liste_missions, liste, donnees)
    taille = lire_def("RJ_TAILLE", os.path.join(dossier_src or SRC, "rejouer.asm"))
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "episodes.inc"), "w", encoding="utf-8") as f:
        f.write(asm_constantes(liste))
    with open(os.path.join(sortie, "episodes_donnees.inc"), "w", encoding="utf-8") as f:
        f.write(asm_donnees(liste) + asm_rejouer(liste_missions, lignes, taille))
    with open(os.path.join(sortie, "episodes_jours.inc"), "w", encoding="utf-8") as f:
        f.write(asm_jours(liste))
    par_heros = {}
    for e in liste:
        par_heros.setdefault(e.heros, []).append(e)
    detail = ", ".join(f"{h} {len(v)}" for h, v in sorted(par_heros.items()))
    nb_missions = sum(len(e.missions) for e in liste)
    print(f"episodes : {len(liste)} episode(s) ({detail or 'aucun'}), {nb_missions} mission(s) placee(s), "
          f"{len(lignes)} mission(s) qui se rejouent")
    return liste


def main(argv):
    if len(argv) not in (3, 4):
        print("usage : episodes.py <dossier donnees> <dossier de sortie> [<dossier src>]", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2], argv[3] if len(argv) == 4 else None)
    except ErreurDessin as e:
        print(f"ERREUR (episodes) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
