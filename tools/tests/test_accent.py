"""T58 : une palette d'accent par ecran.

1. L'outil (tools/cartes.py, tools/dessins.py) accepte « accent <nom> » dans un ecran et refuse : un nom inconnu,
   un numero de palette (la 7 est reservee a l'interface), la ligne ecrite deux fois ou sans nom.
2. Les vrais ecrans sortent comme avant : aucun n'a d'accent propre, donc aucun octet de zone ne change.
3. Dans l'emulateur : deux ecrans de la meme zone montrent deux accents differents. Les vraies donnees ne
   declarent aucun accent d'ecran : le test copie la cartouche et change UN octet (le haut de l'octet de zone de
   BOURG-02), exactement ce que l'outil ecrirait pour « accent tuiles ».
"""
import os
import sys
import tempfile

import numpy as np
from PIL import Image

from outils import RACINE, ROM, SYM, Jeu, lire_constantes, lire_symboles
from test_cartes import Copie, refus
import test_transition as tr

sys.path.insert(0, os.path.join(RACINE, "tools"))
import dessins  # noqa: E402

ECRANS_INC = os.path.join(RACINE, "build", "donnees", "ecrans.inc")
ACCENTS = lire_constantes(ECRANS_INC, r"ACCENT_[A-Z_]+")
DEFAUT = "drapeau"          # accent de la zone du bourg (donnees/tuiles/bourg.txt)


def couleurs_octets(palettes, nom):
    """Les 8 octets d'un accent comme la console les recoit (4 couleurs de 15 bits, petit bout d'abord)."""
    out = []
    for c in palettes.accents[nom]:
        out += [dessins.rgb555(c) & 255, dessins.rgb555(c) >> 8]
    return bytes(out)


# ---------- l'outil ----------

def test_l_outil_accepte_un_accent_par_ecran(v):
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent eau\n", "ecrans", "bourg-01.txt")
        ecrans, palettes, zones, persos = c.charger()
        e = ecrans["BOURG-01"]
        v.verifier("l'ecran garde son accent", e.accent, "eau")
        v.verifier("la zone garde le sien", zones["bourg"].accent, DEFAUT)
        pal = dessins.couleurs_bg(palettes, zones["bourg"], e.accent)
        v.verifier("palette 6 de l'ecran = eau", pal[dessins.PAL_ACCENT], palettes.accents["eau"])
        v.verifier("les autres palettes ne bougent pas", pal[:6] + pal[7:],
                   dessins.couleurs_bg(palettes, zones["bourg"])[:6] + dessins.couleurs_bg(palettes, zones["bourg"])[7:])
        texte = open(os.path.join(c.fabriquer(), "ecrans.inc"), encoding="utf-8").read()
        v.verifier("l'octet de zone porte l'accent", "db ZONE_BOURG | (ACCENT_EAU << 4), 0" in texte, True)
        v.verifier("la table AccentsEcran est ecrite", "AccentsEcran:" in texte, True)


def test_un_ecran_sans_accent_garde_celui_de_la_zone(v):
    with Copie() as c:
        ecrans, palettes, zones, _ = c.charger()
        v.verifier("pas d'accent propre", ecrans["BOURG-01"].accent, None)
        texte = open(os.path.join(c.fabriquer(), "ecrans.inc"), encoding="utf-8").read()
        v.verifier("octet de zone inchange", "    db ZONE_BOURG, 0 " in texte, True)
        v.verifier("aucun ecran n'utilise ACCENT_ dans son en-tete", "db ZONE_BOURG | " in texte, False)


def test_l_outil_refuse_les_accents_faux(v):
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent violet\n", "ecrans", "bourg-01.txt")
        refus(v, "accent inconnu", c, ["violet", "inconnu", "drapeau"])
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent 7\n", "ecrans", "bourg-01.txt")
        refus(v, "palette 7", c, ["palette 7", "réservée à l'interface"])
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent 6\n", "ecrans", "bourg-01.txt")
        refus(v, "numero de palette 6", c, ["NOM de l'accent"])
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent 2\n", "ecrans", "bourg-01.txt")
        refus(v, "autre palette", c, ["seule la palette 6"])
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent eau\naccent eau\n", "ecrans", "bourg-01.txt")
        refus(v, "ligne deux fois", c, ["deux fois"])
    with Copie() as c:
        c.remplacer("zone bourg\n", "zone bourg\naccent\n", "ecrans", "bourg-01.txt")
        refus(v, "ligne sans nom", c, ["accent"])
    with Copie() as c:       # la meme regle pour la ligne « accent » d'un fichier de zone
        c.remplacer("accent drapeau", "accent 7", "tuiles", "bourg.txt")
        refus(v, "zone : palette 7", c, ["réservée à l'interface"])


def test_trop_d_accents_pour_l_octet_de_zone(v):
    with Copie() as c:
        t = c.lire("palettes.txt")
        extra = "".join(f"extra{i:02d}  111111 222222 333333 444444\n" for i in range(dessins.ACCENTS_ECRAN_MAX))
        c.ecrire(t.replace("plancher ", extra + "plancher ", 1), "palettes.txt")
        c.remplacer("zone bourg\n", "zone bourg\naccent plancher\n", "ecrans", "bourg-01.txt")
        refus(v, "16e accent", c, ["plancher", "15 premiers"])


def test_les_accents_des_vrais_ecrans_sont_valables(v):
    """Les ecrans du Plessis-Robinson declarent des accents (etang, guinguette, tram, fresque, marche).
    Ce test ne compte donc plus « zero accent » : il verifie que chaque accent declare existe et tient dans
    l'octet de zone, et qu'un ecran sans ligne `accent` garde bien ses bits hauts a zero. La liste des accents
    se lit dans les donnees, jamais en dur (regle de CLAUDE.md)."""
    with Copie(vraies=True) as c:
        ecrans, *_ = c.charger()
        declares = {i: e.accent for i, e in ecrans.items() if e.accent}
        inconnus = sorted(i for i, a in declares.items() if f"ACCENT_{a.upper()}" not in ACCENTS)
        v.verifier("tout accent declare existe dans palettes.txt", inconnus, [])
        trop = sorted(i for i, a in declares.items()
                      if ACCENTS[f"ACCENT_{a.upper()}"] >= dessins.ACCENTS_ECRAN_MAX)
        v.verifier("tout accent declare tient dans l'octet de zone", trop, [])
    # l'octet de zone de chaque ecran de la cartouche : les bits hauts valent son accent, 0 s'il n'en a pas
    sym, rom = lire_symboles(), open(ROM, "rb").read()
    for nom, (banque, adr) in sorted(sym.items()):
        if nom.startswith("Ecran_") and "." not in nom and banque:
            cle = nom[len("Ecran_"):].replace("_", "-")
            accent = declares.get(cle)
            attendu = ACCENTS[f"ACCENT_{accent.upper()}"] if accent else 0
            v.verifier(f"{nom} : bits hauts de l'octet de zone", rom[banque * 0x4000 + adr - 0x4000] >> 4, attendu)


# ---------- l'emulateur ----------

def cartouche_avec_accent(ident, accent, chemin):
    """Copie la cartouche dans `chemin` en posant `accent` dans le haut de l'octet de zone de l'ecran `ident`."""
    banque, adr = lire_symboles()["Ecran_" + ident.replace("-", "_")]
    rom = bytearray(open(ROM, "rb").read())
    rom[banque * 0x4000 + adr - 0x4000] |= ACCENTS["ACCENT_" + accent.upper()] << 4
    open(chemin, "wb").write(rom)


def aller_a_bourg_02(jeu, monde):
    jeu.attendre(120)
    pas = tr.chemin(monde, "BOURG-01", tr.coll_console(jeu), jeu.position(), lambda x, y: x == tr.X_MAX)
    tr.marcher(jeu, pas)
    tr.sortir(jeu, "est")
    jeu.attendre(40)          # le fondu d'entree est fini


def pal6(jeu):
    a = jeu.adresse("wPalDecor") + 6 * 8
    return bytes(jeu.pb.memory[a:a + 8])


def test_deux_ecrans_de_la_meme_zone_ont_deux_accents(v):
    monde = tr.Monde()
    attendu = {n: couleurs_octets(monde.palettes, n) for n in ("drapeau", "tuiles")}
    v.verifier("les deux accents sont differents", attendu["drapeau"] != attendu["tuiles"], True)
    with tempfile.TemporaryDirectory(prefix="t58-") as tmp:
        rom = os.path.join(tmp, "accent.gbc")
        cartouche_avec_accent("BOURG-02", "tuiles", rom)
        images = {}
        for nom, chemin in (("normale", ROM), ("accent", rom)):
            jeu = Jeu(rom=chemin, sym=SYM)
            jeu.attendre(120)
            depart = (pal6(jeu), jeu.lire("wEcranZone"))
            images[nom + "-depart"] = np.array(Image.open(jeu.photo(f"T58-depart-{nom}")).convert("RGB"))
            aller_a_bourg_02(jeu, monde)
            v.verifier(f"{nom} : on est dans BOURG-02", jeu.lire("wEcranNum"), monde.ecrans["BOURG-02"].numero)
            v.verifier(f"{nom} : meme zone que le depart", jeu.lire("wEcranZone"), depart[1])
            images[nom] = np.array(Image.open(jeu.photo(f"T58-bourg-02-{nom}")).convert("RGB"))
            if nom == "normale":
                v.verifier("normale : depart = accent de la zone", depart[0], attendu["drapeau"])
                v.verifier("normale : BOURG-02 = accent de la zone", pal6(jeu), attendu["drapeau"])
            else:
                v.verifier("accent : le depart garde l'accent de la zone", depart[0], attendu["drapeau"])
                v.verifier("accent : BOURG-02 a l'accent tuiles", pal6(jeu), attendu["tuiles"])
            jeu.fin()
        v.verifier("la capture de depart est la meme pixel pour pixel",
                   bool((images["normale-depart"] == images["accent-depart"]).all()), True)
        v.verifier("la capture de BOURG-02 change", bool((images["normale"] != images["accent"]).any()), True)
