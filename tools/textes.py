#!/usr/bin/env python3
"""Module « textes » (ticket T15) : les dialogues ecrits en texte deviennent des donnees assembleur.

L'auteur ecrit dans donnees/textes/*.txt (un fichier par theme ou par mission). Faciles a lire
et a corriger sur un telephone. FORMAT (doc 07, section 4.3) :

    ; une ligne qui commence par « ; » est un commentaire (les lignes vides sont ignorees)
    [nom_du_texte] Locuteur           un texte : un nom (minuscules, chiffres, _) et, si on veut,
                                      le nom de celui qui parle (16 caracteres au plus)
    On a force ma                     une ligne de la boite : 18 caracteres au plus
    porte de derriere.                (3 lignes au plus par boite ; espaces du debut et de la fin ignores)
    ---                               fin de la boite : la suivante commence (4 boites au plus par texte)
    @ Autre                           (en tete de boite) un autre locuteur pour cette boite seulement ;
    @                                 « @ » seul : personne ne parle dans cette boite
    Je n'ai rien touche<COEUR>        un symbole de la police s'ecrit <NOM> : <SUITE> <CHOIX> <BOUTON_A>
                                      <BOUTON_B> <COCHE> <COEUR> ; il compte pour 1 caractere
    {pause 30}                        pause de 30 images (1 a 255) a cet endroit ; compte pour 0 caractere ;
                                      seul sur sa ligne, elle ne compte pas comme une ligne de texte
    {prenom}                          le prenom du heros joue (Maximilien, Timothée, Émilie ou Rouxy), ecrit par
                                      le jeu a l'affichage. Il compte pour la longueur du PLUS LONG des quatre
                                      (10) : la ligne tient avec n'importe quel heros. Pas dans une reponse.
    {choix}                           seul sur une ligne, dans la derniere boite : apres ce texte, le
                                      jeu affiche un choix de reponse (ticket T18). Il doit etre suivi
    > Oui, bien sur                   de 2 ou 3 reponses, une par ligne, qui commencent par « > »
    > Non, merci                      (16 caracteres au plus chacune). Rien d'autre apres.
    \\;                                un point-virgule au debut d'une ligne (ailleurs, « ; » est un
                                      caractere comme un autre)

Les numeros des textes suivent l'ordre : fichiers par ordre alphabetique, puis ordre d'ecriture.
Le nom d'un texte devient la constante TEXTE_<NOM> (en majuscules) dans textes.inc.

Ce que l'outil ECRIT dans le dossier de sortie (jamais suivi par git) :
  textes.inc   NB_TEXTES, les constantes TEXTE_xxx, la table des textes (en banque 11, la premiere des textes ;
               on la lit par LireEntreeTexte, en banque 0) :
               TableTextes + 3 * numero = banque, adresse basse, adresse haute ; les textes,
               rangés dans les banques de ROM 11 a 20 (T65 : 11 a 15, puis 16 a 20)

Format d'une BOITE dans la ROM (lu par src/dialogue.asm) :
    nom du locuteur (octets de la police), TXT_FIN         (juste TXT_FIN s'il n'y a pas de nom)
    lignes de texte separees par TXT_LIGNE ; {pause n} donne TXT_PAUSE, n
    puis la fin de la boite : TXT_ATTENTE (une autre boite suit),
    TXT_FIN (c'est la derniere) ou TXT_CHOIX (derniere, avec un choix)
    Apres TXT_CHOIX : un octet = le nombre de reponses (2 ou 3), puis chaque reponse
    (octets de la police) suivie de TXT_FIN.

Il REFUSE (message en francais : fichier, ligne, limite) : une ligne de plus de 18 caracteres, plus de 3
lignes dans une boite, plus de 4 boites dans un texte, un nom de locuteur trop long, un caractere
absent de la police, un texte ou une boite vide, un nom de texte en double, un nom de texte invalide,
un code { } inconnu, un {choix} mal place ou sans 2 ou 3 reponses, une reponse de plus de 16 caracteres, du texte avant le premier [nom], un texte qui ne tient pas
dans les banques 11 a 20.
"""
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402
import police as police_mod  # noqa: E402
from dessins import ErreurDessin, Source  # noqa: E402

HEROS_ASM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "heros.asm")
RE_PRENOM_ASM = re.compile(r'^HerosPrenom\w+:\s*db\s+"([^"]+)"\s*,\s*0\b', re.M)
LIGNE_MAX = 18           # caracteres par ligne de la boite
LIGNES_MAX = 3           # lignes par boite
BOITES_MAX = 4           # boites par texte (doc 02, section 3.2)
REPONSE_MAX = 16         # caracteres d'une reponse (curseur en colonne 1, reponse en colonnes 2 a 17)
REPONSES_MIN, REPONSES_MAX = 2, 3
LOCUTEUR_MAX = 16        # caracteres du nom du locuteur (cadre de 18 cases, une espace de chaque cote)
PAUSE_MAX = 255
BANQUE_PREMIERE, BANQUE_DERNIERE, BANQUE_TAILLE = 11, 15, 0x4000
MATERIEL_INC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "materiel.inc")


def _banques_suite():
    """T65 : la suite des banques de textes (16 a 20) est reservee dans src/materiel.inc (BANQUE_TEXTES_SUITE_...) : un
    numero n'existe qu'a un seul endroit, l'outil le LIT la."""
    with open(MATERIEL_INC, encoding="utf-8") as f:
        t = f.read()
    try:
        return tuple(int(re.search(r"DEF\s+BANQUE_TEXTES_SUITE_%s\s+EQU\s+(\d+)" % n, t).group(1)) for n in ("PREMIERE", "DERNIERE"))
    except AttributeError:
        raise ErreurDessin(f"{MATERIEL_INC} : BANQUE_TEXTES_SUITE_PREMIERE et _DERNIERE sont introuvables")


BANQUE_SUITE_PREMIERE, BANQUE_SUITE_DERNIERE = _banques_suite()
# Les banques des textes, dans l'ordre ou on les remplit : 11 a 15, puis 16 a 20 (T65). La table est dans la premiere.
BANQUES_TEXTES = tuple(range(BANQUE_PREMIERE, BANQUE_DERNIERE + 1)) + tuple(range(BANQUE_SUITE_PREMIERE, BANQUE_SUITE_DERNIERE + 1))
CODES = dict(police_mod.CONTROLES)       # FIN, LIGNE, ATTENTE, ... -> octet
TXT_FIN, TXT_LIGNE, TXT_ATTENTE = CODES["FIN"], CODES["LIGNE"], CODES["ATTENTE"]
TXT_PAUSE, TXT_CHOIX, TXT_PRENOM = CODES["PAUSE"], CODES["CHOIX"], CODES["PRENOM"]
ENTETE = "; Fichier fabrique par tools/textes.py - ne pas modifier a la main.\n"

RE_TEXTE = re.compile(r"^\[([^\]]*)\]\s*(.*)$")
RE_SEPARATEUR = re.compile(r"^-{3,}$")


class Boite:
    def __init__(self, locuteur, ligne_fichier):
        self.locuteur = locuteur          # texte ou None
        self.lignes = []                  # lignes visibles (texte)
        self.octets = bytearray()         # corps : lignes, pauses
        self.choix = False
        self.reponses = []                # (texte, octets) apres {choix}
        self.ligne_fichier = ligne_fichier
        self.nb_car = 0


class Texte:
    def __init__(self, nom, locuteur, src, n):
        self.nom, self.locuteur, self.src, self.ligne_fichier = nom, locuteur, src, n
        self.boites = []
        self.numero = None
        self.octets = b""
        self.banque = None

    @property
    def symbole(self):
        return "Texte_" + self.nom


class Textes:
    def __init__(self):
        self.liste = []       # dans l'ordre des numeros
        self.par_nom = {}
        self.banques = {}     # nom -> banque

    def numero(self, nom):
        return self.par_nom[nom].numero


def _ascii(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode("ascii")


def prenoms(src):
    """Les quatre prenoms fixes des heros, lus dans src/heros.asm (la seule table du jeu)."""
    chemin = HEROS_ASM
    try:
        with open(chemin, encoding="utf-8") as f:
            noms = RE_PRENOM_ASM.findall(f.read())
    except OSError as e:
        raise ErreurDessin(f"{{prenom}} : impossible de lire {chemin} ({e})")
    if len(noms) != 4:
        raise ErreurDessin(f"{{prenom}} : src/heros.asm doit donner 4 lignes « HerosPrenomXxx: db \"...\", 0 », {len(noms)} trouvée(s)")
    return noms


def largeur_prenom(src):
    """Largeur retenue pour {prenom} : celle du prenom le plus long, pour que la ligne tienne quel que soit le heros."""
    return max(len(p) for p in prenoms(src))


def _lire_nom_locuteur(texte, police, src, n):
    """Encode le nom d'un locuteur ; refuse un nom trop long."""
    texte = texte.strip()
    if len(texte) > LOCUTEUR_MAX:
        raise src.erreur(n, f"nom de locuteur « {texte} » : {len(texte)} caractères, le maximum est {LOCUTEUR_MAX}")
    try:
        return police.encoder(texte)
    except ErreurDessin as e:
        raise src.erreur(n, f"nom de locuteur « {texte} » : {e}")


def _lire_ligne(txt, police, src, n):
    """Encode une ligne de la boite. Rend (octets, nombre de caracteres visibles, est_choix).
    Les codes { } donnent des octets sans compter comme des caracteres."""
    out = bytearray()
    visibles = 0
    choix = False
    codes = 0
    i = 0
    while i < len(txt):
        c = txt[i]
        if c == "{":
            j = txt.find("}", i)
            if j < 0:
                raise src.erreur(n, "« { » sans « } » pour le fermer")
            mots = txt[i + 1:j].split()
            if not mots:
                raise src.erreur(n, "« {} » vide : écrire {pause 30} ou {choix}")
            nom = mots[0].lower()
            if nom == "pause":
                if len(mots) != 2 or not re.fullmatch(r"\d+", mots[1]):
                    raise src.erreur(n, f"« {{{' '.join(mots)}}} » : écrire {{pause N}} avec N en images (1 à {PAUSE_MAX})")
                v = int(mots[1])
                if not 1 <= v <= PAUSE_MAX:
                    raise src.erreur(n, f"pause de {v} images : il faut entre 1 et {PAUSE_MAX}")
                out += bytes((TXT_PAUSE, v))
            elif nom == "choix":
                if len(mots) != 1:
                    raise src.erreur(n, "{choix} s'écrit seul, sans rien dedans")
                choix = True
            elif nom in ("prenom", "prénom"):
                if len(mots) != 1:
                    raise src.erreur(n, "{prenom} s'écrit seul, sans rien dedans")
                out.append(TXT_PRENOM)
                visibles += largeur_prenom(src)
                i = j + 1
                continue
            elif nom == "mot_heros":
                raise src.erreur(n, f"« {{{mots[0]}}} » n'existe pas encore (les textes restent neutres : décision 4 du README)")
            else:
                raise src.erreur(n, f"code « {{{mots[0]}}} » inconnu (codes possibles : {{pause N}}, {{choix}})")
            codes += 1
            i = j + 1
        elif c == "<":
            j = txt.find(">", i)
            if j < 0:
                raise src.erreur(n, "« < » sans « > » pour le fermer")
            nom = txt[i + 1:j].lower()
            if nom in ("prenom", "prénom"):
                raise src.erreur(n, "« <PRENOM> » n'existe pas encore sous cette forme : écrire {prenom} (avec des accolades)")
            if nom not in police.symboles:
                raise src.erreur(n, f"symbole « <{txt[i + 1:j]}> » inconnu (symboles : "
                                    + ", ".join(f"<{s.upper()}>" for s in police.symboles) + ")")
            out.append(police.symboles[nom])
            visibles += 1
            i = j + 1
        elif c == "\\":
            if txt[i + 1:i + 2] != ";":
                raise src.erreur(n, "« \\ » doit être suivi d'un point-virgule (\\;)")
            out.append(police.codes[";"])
            visibles += 1
            i += 2
        else:
            try:
                out += police.encoder(c)
            except ErreurDessin as e:
                raise src.erreur(n, f"{e} (dans « {txt} »)")
            visibles += 1
            i += 1
    if choix and (visibles or codes > 1):
        raise src.erreur(n, "{choix} doit être seul sur sa ligne")
    return bytes(out), visibles, choix


def lire_fichier(chemin, police, racine):
    """Lit un fichier de textes. Rend la liste des Texte (sans numero ni banque)."""
    src = Source(chemin, racine)
    textes = []
    texte = None
    boite = None
    ouverte_a = 0

    def fermer_boite(n, derniere):
        """Controle une boite finie. n = ligne ou on s'en apercoit."""
        nonlocal boite
        if boite is None:
            return
        if not boite.lignes:
            raise src.erreur(boite.ligne_fichier, f"boîte vide dans le texte « {texte.nom} » : il faut 1 à {LIGNES_MAX} lignes")
        if boite.choix and not REPONSES_MIN <= len(boite.reponses) <= REPONSES_MAX:
            raise src.erreur(boite.choix_ligne, f"{{choix}} dans « {texte.nom} » : {len(boite.reponses)} réponse(s) ; "
                                                f"il en faut {REPONSES_MIN} ou {REPONSES_MAX}, une par ligne « > réponse »")
        texte.boites.append(boite)
        boite = None

    def nouvelle_boite(n):
        nonlocal boite
        if len(texte.boites) >= BOITES_MAX:
            raise src.erreur(n, f"texte « {texte.nom} » : plus de {BOITES_MAX} boîtes (le maximum est {BOITES_MAX} par texte)")
        boite = Boite(texte.locuteur, n)

    def fermer_texte(n):
        nonlocal texte
        if texte is None:
            return
        fermer_boite(n, True)
        if not texte.boites:
            raise src.erreur(texte.ligne_fichier, f"le texte « {texte.nom} » est vide")
        textes.append(texte)
        texte = None

    with open(chemin, encoding="utf-8") as f:
        brutes = f.read().splitlines()
    for n, brute in enumerate(brutes, 1):
        ligne = brute.strip()
        if not ligne or ligne.startswith(";"):
            continue
        m = RE_TEXTE.match(ligne)
        if m:
            fermer_texte(n)
            nom = dessins.lire_nom(m.group(1).strip(), src, n, "nom de texte") if m.group(1).strip() else None
            if nom is None:
                raise src.erreur(n, "« [] » : il manque le nom du texte")
            locuteur = None
            if m.group(2).strip():
                locuteur = (m.group(2).strip(), _lire_nom_locuteur(m.group(2), police, src, n))
            texte = Texte(nom, locuteur, src, n)
            continue
        if texte is None:
            raise src.erreur(n, f"« {ligne} » : du texte avant le premier « [nom] » (chaque texte commence par une ligne [nom_du_texte])")
        if RE_SEPARATEUR.match(ligne):
            if boite is None or not boite.lignes:
                raise src.erreur(n, f"« --- » sans texte avant : boîte vide dans « {texte.nom} »")
            fermer_boite(n, False)
            continue
        if ligne.startswith("@"):
            if boite is not None and (boite.lignes or boite.octets):
                raise src.erreur(n, "« @ » doit être la première ligne de la boîte (avant son texte)")
            if boite is None:
                nouvelle_boite(n)
            nom = ligne[1:].strip()
            boite.locuteur = (nom, _lire_nom_locuteur(nom, police, src, n)) if nom else None
            boite.locuteur_fixe = True
            continue
        if ligne.startswith(">"):
            if boite is None or not boite.choix:
                raise src.erreur(n, "« > réponse » : une réponse ne peut venir qu'après {choix}")
            rep = ligne[1:].strip()
            if not rep:
                raise src.erreur(n, "réponse vide : écrire « > » puis le texte de la réponse")
            if len(boite.reponses) >= REPONSES_MAX:
                raise src.erreur(n, f"{REPONSES_MAX + 1}e réponse : {REPONSES_MAX} réponses au plus après {{choix}}")
            if "{" in rep:
                raise src.erreur(n, "pas de code { } dans une réponse")
            octets, visibles, _ = _lire_ligne(rep, police, src, n)
            if visibles > REPONSE_MAX:
                raise src.erreur(n, f"réponse de {visibles} caractères, le maximum est {REPONSE_MAX} : « {rep} »")
            boite.reponses.append((rep, octets))
            continue
        # une ligne de texte
        octets, visibles, est_choix = _lire_ligne(ligne, police, src, n)
        if est_choix:
            if boite is not None and boite.choix:
                raise src.erreur(n, "{choix} deux fois dans la même boîte")
            if boite is None or not boite.lignes:
                raise src.erreur(n, "{choix} doit suivre au moins une ligne de texte, dans la boîte du choix")
            boite.choix = True
            boite.choix_ligne = n
            continue
        if boite is not None and boite.choix:
            raise src.erreur(n, "après {choix}, il ne peut y avoir que des réponses « > réponse » : {choix} reste la dernière ligne de texte")
        if boite is None:
            nouvelle_boite(n)
        if visibles == 0:
            # que des codes (pauses) : pas une ligne de texte
            boite.octets += octets
            continue
        if len(boite.lignes) >= LIGNES_MAX:
            raise src.erreur(n, f"4e ligne dans la boîte : {LIGNES_MAX} lignes au plus par boîte (la boîte a commencé ligne {boite.ligne_fichier} ; "
                                "écrire --- pour passer à la boîte suivante)")
        if visibles > LIGNE_MAX:
            raise src.erreur(n, f"ligne de {visibles} caractères, le maximum est {LIGNE_MAX} : « {ligne} »")
        if boite.lignes:
            boite.octets.append(TXT_LIGNE)
        boite.lignes.append(ligne)
        boite.octets += octets
        boite.nb_car += visibles
    fermer_texte(len(brutes))
    return textes


def _fin_boite(b, derniere):
    """Les octets qui ferment une boite : le code de fin, et pour un choix le nombre de reponses puis les reponses."""
    if b.choix:
        out = bytearray((TXT_CHOIX, len(b.reponses)))
        for _, octets in b.reponses:
            out += octets + bytes((TXT_FIN,))
        return bytes(out)
    return bytes((TXT_FIN if derniere else TXT_ATTENTE,))


def _encoder_texte(t, src):
    """Remplit t.octets, t.nb_boites, apres les controles de {choix}."""
    out = bytearray()
    for k, b in enumerate(t.boites):
        derniere = k == len(t.boites) - 1
        if b.choix and not derniere:
            raise src.erreur(b.choix_ligne, f"{{choix}} dans une boîte qui n'est pas la dernière du texte « {t.nom} »")
        loc = b.locuteur[1] if b.locuteur else b""
        out += loc + bytes((TXT_FIN,))
        out += b.octets
        out += _fin_boite(b, derniere)
    t.octets = bytes(out)


def charger_textes(donnees, dossier=None, police=None):
    """Lit donnees/textes/*.txt (ou `dossier`), controle tout. Rend un objet Textes.
    Leve ErreurDessin au premier fichier faux."""
    racine = os.path.dirname(os.path.abspath(donnees))
    if police is None:
        police = police_mod.charger_police(donnees)
    dossier = dossier or os.path.join(donnees, "textes")
    fichiers = sorted(f for f in os.listdir(dossier) if f.endswith(".txt")) if os.path.isdir(dossier) else []
    res = Textes()
    for f in fichiers:
        chemin = os.path.join(dossier, f)
        for t in lire_fichier(chemin, police, racine):
            if t.nom in res.par_nom:
                avant = res.par_nom[t.nom]
                raise t.src.erreur(t.ligne_fichier, f"le texte « {t.nom} » existe déjà ({avant.src.court} ligne {avant.ligne_fichier})")
            _encoder_texte(t, t.src)
            t.numero = len(res.liste)
            res.liste.append(t)
            res.par_nom[t.nom] = t
    # rangement dans les banques 11 a 20, dans l'ordre des numeros ; un texte ne coupe jamais une banque
    # T64 : la table (3 octets par texte) est rangee au debut de la premiere banque : elle compte dans son remplissage
    # T65 : quand la banque 15 est pleine, on passe a la 16, jusqu'a la 20 (BANQUES_TEXTES)
    rang, reste = 0, BANQUE_TAILLE - 3 * len(res.liste)
    for t in res.liste:
        if len(t.octets) > reste:
            rang += 1
            reste = BANQUE_TAILLE
        if rang >= len(BANQUES_TEXTES) or len(t.octets) > reste:
            total = sum(len(x.octets) for x in res.liste)
            raise ErreurDessin(f"les textes ne tiennent pas dans les banques {BANQUES_TEXTES[0]} à {BANQUES_TEXTES[-1]} "
                               f"({len(res.liste)} textes, {total} octets, {BANQUE_TAILLE} octets par banque)")
        t.banque = BANQUES_TEXTES[rang]
        reste -= len(t.octets)
    return res


# ---------------------------------------------------------------- assembleur
def _octets_asm(octets):
    return ["    db " + ", ".join(f"${b:02X}" for b in octets[i:i + 16]) for i in range(0, len(octets), 16)]


def asm_textes(res):
    o = [ENTETE, "; Les textes (doc 07, section 4.3) : un numero = une banque + une adresse.",
         "; Une boite : nom du locuteur + TXT_FIN, les lignes (TXT_LIGNE entre deux), puis la fin :",
         "; TXT_ATTENTE (une autre boite suit), TXT_FIN (derniere) ou TXT_CHOIX (derniere : puis le nombre de reponses,",
         "; puis chaque reponse suivie de TXT_FIN).", "",
         f"DEF NB_TEXTES EQU {len(res.liste)}",
         f"DEF BANQUE_TEXTES_PREMIERE EQU {BANQUE_PREMIERE}",
         f"DEF BANQUE_TEXTES_DERNIERE EQU {BANQUES_TEXTES[-1]}"]
    for t in res.liste:
        o.append(f"DEF TEXTE_{t.nom.upper()} EQU {t.numero}")
    o += ["", f'SECTION "TableTextes", ROMX, BANK[{BANQUE_PREMIERE}]', "",
          "; Table des textes : 3 octets par numero (banque, adresse basse, adresse haute).",
          "; Entree du texte n : TableTextes + 3 * n. Elle est en banque BANQUE_TEXTES_PREMIERE : on la lit par LireEntreeTexte (banque 0).",
          "EXPORT TableTextes, TableTextesFin   ; visibles dans le fichier .sym (tests)",
          "TableTextes:"]
    for t in res.liste:
        o.append(f"    db BANK({t.symbole})\n    dw {t.symbole}                 ; {t.numero} : {t.nom}")
    o += ["TableTextesFin:", ""]
    par_banque = {}
    for t in res.liste:
        par_banque.setdefault(t.banque, []).append(t)
    for banque, ts in sorted(par_banque.items()):
        o += [f'SECTION "Textes_banque{banque}", ROMX, BANK[{banque}]', ""]
        for t in ts:
            o.append(f"EXPORT {t.symbole}")
            o.append(f"; {t.nom} : {len(t.octets)} octets, {len(t.boites)} boite(s), fichier {_ascii(t.src.court)}")
            o.append(f"{t.symbole}:")
            for k, b in enumerate(t.boites):
                qui = _ascii(b.locuteur[0]) if b.locuteur else "(personne)"
                o.append(f"    ; boite {k + 1} : {qui}" + (" + choix" if b.choix else ""))
                loc = b.locuteur[1] if b.locuteur else b""
                o += _octets_asm(loc + bytes((TXT_FIN,)) + bytes(b.octets) + _fin_boite(b, k == len(t.boites) - 1))
                for rep, _ in b.reponses:
                    o.append(f"    ; reponse : {_ascii(rep)}")
            o.append("")
    return "\n".join(o)


def fabriquer(donnees, sortie):
    res = charger_textes(donnees)
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "textes.inc"), "w", encoding="utf-8") as f:
        f.write(asm_textes(res))
    nb_boites = sum(len(t.boites) for t in res.liste)
    nb_car = sum(b.nb_car for t in res.liste for b in t.boites)
    octets = sum(len(t.octets) for t in res.liste)
    banques = sorted({t.banque for t in res.liste})
    ou = ", ".join(str(b) for b in banques) or "aucune"
    print(f"textes : {len(res.liste)} texte(s), {nb_boites} boîte(s), {nb_car} caractères, {octets} octets (banque(s) {ou})")
    return res


def main(argv):
    if len(argv) != 3:
        print("usage : textes.py <dossier donnees> <dossier de sortie>", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2])
    except ErreurDessin as e:
        print(f"ERREUR (textes) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
