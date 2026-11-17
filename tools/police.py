#!/usr/bin/env python3
"""Module « police » (ticket T14) : la police et le cadre de la boite de dialogue.

Lit donnees/interface/police.txt et sa planche PNG (16 colonnes de tuiles 8x8).
La tuile de la ligne L, colonne C porte le numero L*16+C. Ce numero est aussi
l'OCTET du caractere dans les textes : l'afficheur n'a aucune table a lire.

Ecrit dans le dossier de sortie :
  police.inc    les tuiles (a mettre en memoire video, banque 1, des $8000),
                les constantes TUILE_xxx, SYMBOLE_xxx et POLICE_NB_TUILES
  charmap.inc   CHARMAP de RGBDS : `db "Bonjour"` ecrit les bons octets
                (a inclure AVANT tout `db "..."`), et les codes de controle TXT_xxx
  planche_police.png   image de controle agrandie

Pour le module « textes » (T15) : `charger_police(dossier donnees)` rend une
Police dont `.codes` est la table {caractere: octet} et `.encoder(texte)` rend
les octets (erreur claire pour un caractere inconnu).

Il REFUSE : une couleur hors palette d'interface (decor 7), une tuile dessinee
mais non declaree, une tuile declaree mais vide, un caractere ou un numero
declare deux fois, un caractere dont le numero est dans la zone de controle
($00-$1F), un numero hors de la planche.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402
from dessins import ErreurDessin, Source, TRANSPARENT  # noqa: E402

COLONNES = 16
CONTROLE_MAX = 0x1F       # octets reserves aux codes de controle et au cadre
# codes de controle des textes (doc 07, section 4.3)
CONTROLES = (("FIN", 0x00), ("LIGNE", 0x01), ("ATTENTE", 0x02), ("PRENOM", 0x03),
             ("MOT_HEROS", 0x04), ("PAUSE", 0x05),
             ("CHOIX", 0x06))   # CHOIX : fin de boite, un choix de reponse suit (T15, utilise par T18)


class Police:
    def __init__(self):
        self.planche = None
        self.cols = self.lignes = 0
        self.tuiles = []       # motifs (8 chaines de 8 chiffres), un par numero
        self.dessinee = []     # la tuile est-elle dessinee ?
        self.codes = {}        # caractere -> octet
        self.symboles = {}     # nom -> octet (flèche, boutons...)
        self.noms = {}         # nom de tuile du cadre -> octet

    def encoder(self, texte):
        out = bytearray()
        for ch in texte:
            if ch not in self.codes:
                raise ErreurDessin(f"caractère « {ch} » (U+{ord(ch):04X}) absent de la police")
            out.append(self.codes[ch])
        return bytes(out)


def lire_car(mot, src, n):
    m = re.fullmatch(r"U\+([0-9A-Fa-f]{4,6})", mot)
    if m:
        return chr(int(m.group(1), 16))
    if len(mot) != 1:
        raise src.erreur(n, f"« {mot} » : un seul caractère (ou U+XXXX)")
    return mot


def lire_hexa(mot, src, n):
    if not re.fullmatch(r"[0-9A-Fa-f]{1,2}", mot):
        raise src.erreur(n, f"« {mot} » n'est pas un numéro en hexadécimal (00 à FF)")
    return int(mot, 16)


def charger_police(donnees):
    racine = os.path.dirname(os.path.abspath(donnees))
    palettes = dessins.charger_palettes(os.path.join(donnees, "palettes.txt"), racine)
    couleurs = palettes.decor[dessins.PAL_INTERFACE][1]
    chemin = os.path.join(donnees, "interface", "police.txt")
    if not os.path.exists(chemin):
        raise ErreurDessin(f"{os.path.relpath(chemin, racine)} : fichier absent")
    src = Source(chemin, racine)
    p = Police()
    declares = {}       # numero -> description
    lignes = list(dessins.lignes_utiles(chemin))

    def declarer(n, code, quoi):
        if code in declares:
            raise src.erreur(n, f"le numéro {code:02X} est déjà pris par {declares[code]}")
        declares[code] = quoi

    for n, ligne in lignes:
        mots = ligne.split()
        if mots[0] == "planche":
            if len(mots) != 2:
                raise src.erreur(n, "« planche » attend un seul mot")
            p.planche = os.path.join(os.path.dirname(chemin), mots[1])
    if p.planche is None:
        raise ErreurDessin(f"{src.court} : il manque la ligne « planche <fichier.png> »")
    p.cols, p.lignes, brut = dessins.charger_planche(p.planche, racine)
    nom_img = Source(p.planche, racine).court
    if p.cols != COLONNES:
        raise ErreurDessin(f"{nom_img} : {p.cols} colonnes de tuiles, il en faut {COLONNES}")
    for i, t in enumerate(brut):
        if dessins.tuile_vide(t):
            p.tuiles.append(("00000000",) * 8)
            p.dessinee.append(False)
            continue
        if any(c == TRANSPARENT for row in t for c in row):
            raise ErreurDessin(f"{nom_img} : tuile {i:02X} : contient du transparent (#FF00FF) ; "
                               "une case vide est une tuile entièrement #FF00FF")
        cs = dessins.couleurs_tuile(t)
        absentes = [c for c in cs if c not in couleurs]
        if absentes:
            raise ErreurDessin(f"{nom_img} : tuile {i:02X} (ligne {i // COLONNES}, colonne {i % COLONNES}) : "
                               f"{dessins.explique_couleurs(absentes)} est absente de la palette d'interface "
                               f"({dessins.explique_couleurs(couleurs)})")
        p.tuiles.append(dessins.motif_indices(t, couleurs, False))
        p.dessinee.append(True)
    total = len(brut)

    def verifier_code(n, code, quoi):
        if code >= total:
            raise src.erreur(n, f"{quoi} : numéro {code:02X} hors de la planche ({total} tuiles, 00 à {total - 1:02X})")

    for n, ligne in lignes:
        mots = ligne.split()
        mot = mots[0]
        if mot == "planche":
            continue
        if mot in ("car", "symbole", "tuile") and len(mots) == 3:
            code = lire_hexa(mots[2], src, n)
            if mot == "car":
                ch = lire_car(mots[1], src, n)
                if ch in p.codes:
                    raise src.erreur(n, f"le caractère « {ch} » est déjà déclaré")
                if code <= CONTROLE_MAX:
                    raise src.erreur(n, f"« {ch} » : les numéros 00 à {CONTROLE_MAX:02X} sont réservés (contrôle et cadre)")
                verifier_code(n, code, f"« {ch} »")
                declarer(n, code, f"« {ch} »")
                p.codes[ch] = code
            else:
                nom = dessins.lire_nom(mots[1], src, n, "nom")
                table = p.symboles if mot == "symbole" else p.noms
                if nom in p.symboles or nom in p.noms:
                    raise src.erreur(n, f"le nom « {nom} » est déjà pris")
                if mot == "symbole" and code <= CONTROLE_MAX:
                    raise src.erreur(n, f"symbole « {nom} » : numéro {code:02X} réservé")
                verifier_code(n, code, f"« {nom} »")
                declarer(n, code, f"« {nom} »")
                table[nom] = code
        elif mot == "plage" and len(mots) == 4:
            a, b = lire_car(mots[1], src, n), lire_car(mots[2], src, n)
            debut = lire_hexa(mots[3], src, n)
            for k in range(ord(b) - ord(a) + 1):
                ch, code = chr(ord(a) + k), debut + k
                if ch in p.codes:
                    raise src.erreur(n, f"le caractère « {ch} » est déjà déclaré")
                if code <= CONTROLE_MAX:
                    raise src.erreur(n, f"« {ch} » : numéro {code:02X} réservé")
                verifier_code(n, code, f"« {ch} »")
                declarer(n, code, f"« {ch} »")
                p.codes[ch] = code
        else:
            raise src.erreur(n, f"ligne incomprise : « {ligne} » (planche, tuile, car, plage, symbole)")
    for code, d in sorted(declares.items()):
        if not p.dessinee[code]:
            raise ErreurDessin(f"{nom_img} : la tuile {code:02X} ({d}) est déclarée mais vide (#FF00FF)")
    for code in range(total):
        if p.dessinee[code] and code not in declares:
            raise ErreurDessin(f"{nom_img} : la tuile {code:02X} (ligne {code // COLONNES}, colonne {code % COLONNES}) "
                               f"est dessinée mais absente de {src.court}")
    return p


def asm_police(p):
    o = [dessins.ENTETE, f"; Police et cadre : {len(p.tuiles)} tuiles, a copier en memoire video BANQUE 1 des $8000.",
         "; Le numero de tuile d'un caractere est l'octet qui le represente dans les textes.", "",
         f"DEF POLICE_NB_TUILES EQU {len(p.tuiles)}"]
    for nom, code in p.noms.items():
        o.append(f"DEF TUILE_{nom.upper()} EQU ${code:02X}")
    for nom, code in p.symboles.items():
        o.append(f"DEF SYMBOLE_{nom.upper()} EQU ${code:02X}")
    o += ["", f"; T23 : en banque BANQUE_TUILES_FIXES (copiee une fois au demarrage, jamais relue ensuite).",
          f'SECTION "DessinsPolice", ROMX, BANK[BANQUE_TUILES_FIXES]', "", "Tuiles_Police:"]
    for i, m in enumerate(p.tuiles):
        o += dessins.motif_asm(i, m)
    o += ["Tuiles_PoliceFin:", ""]
    return "\n".join(o)


def asm_charmap(p):
    o = [dessins.ENTETE, "; Table de caracteres : `db \"Bonjour\"` ecrit les octets de la police.",
         "; A inclure avant tout `db \"...\"`. Un caractere inconnu fait echouer l'assemblage.", ""]
    for ch, code in sorted(p.codes.items(), key=lambda kv: kv[1]):
        lit = '\\"' if ch == '"' else ch
        o.append(f'CHARMAP "{lit}", ${code:02X}')
    for nom, code in p.symboles.items():
        o.append(f'CHARMAP "<{nom.upper()}>", ${code:02X}')
    o.append("")
    o.append("; codes de controle des textes (doc 07, 4.3) ; pas des caracteres de la police")
    for nom, code in CONTROLES:
        o.append(f"DEF TXT_{nom} EQU ${code:02X}")
    o.append("")
    return "\n".join(o)


def fabriquer(donnees, sortie):
    from PIL import Image
    p = charger_police(donnees)
    racine = os.path.dirname(os.path.abspath(donnees))
    palettes = dessins.charger_palettes(os.path.join(donnees, "palettes.txt"), racine)
    couleurs = palettes.decor[dessins.PAL_INTERFACE][1]
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "police.inc"), "w", encoding="utf-8") as f:
        f.write(asm_police(p))
    with open(os.path.join(sortie, "charmap.inc"), "w", encoding="utf-8") as f:
        f.write(asm_charmap(p))
    # image de controle : planche agrandie, palette appliquee
    e = 6
    img = Image.new("RGB", (p.cols * 8 * e, len(p.tuiles) // p.cols * 8 * e), (0x20, 0x20, 0x28))
    for i, m in enumerate(p.tuiles):
        if not p.dessinee[i]:
            continue
        x0, y0 = (i % p.cols) * 8 * e, (i // p.cols) * 8 * e
        for y, row in enumerate(m):
            for x, c in enumerate(row):
                couleur = dessins.rgb_console(couleurs[int(c)])
                for dy in range(e):
                    for dx in range(e):
                        img.putpixel((x0 + x * e + dx, y0 + y * e + dy), couleur)
    img.save(os.path.join(sortie, "planche_police.png"))
    print(f"police : {len(p.codes)} caractères, {len(p.symboles)} symboles, {len(p.noms)} tuiles de cadre")
    return p
