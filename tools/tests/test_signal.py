"""T89 : la fleche qui montre ce qu'on peut toucher, apres un moment sans rien faire (src/signal.asm, GitHub #203).

Ce que le test verifie
  - le delai est UNE constante nommee (DELAI_SIGNAL) : le nombre n'est ecrit qu'une fois dans le code ; le test la lit a la source ;
  - le hall (MOU-08) : rien avant le delai, la fleche apparait au-dessus du plan (le declencheur sur la case de mur), on touche
    le plan, la fleche s'eteint ; apres un nouveau delai elle ne revient PAS sur le plan (il a servi), elle va a Karim ;
  - une touche remet le compte a zero ; un dialogue ne compte pas ;
  - UNE SEULE fleche, a la derniere place de la table fantome, sur chacun des 29 ecrans ; aucun autre objet ne change ;
  - sur l'ecran le plus charge, poser la fleche sur la ligne la plus chargee ne change aucun autre pixel (aucun personnage ne disparait) ;
  - Rouxy n'en a pas ; la palette empruntee est rouge sur tous les ecrans et pour les 4 heros ;
  - captures dans docs/captures/T89-*.png.
Les numeros (etats, constantes) se lisent a la source.
"""
import os
import re
import shutil

from PIL import ImageChops

from outils import RACINE, lire_constantes
import test_college as tc
import test_textes as tt_
from test_ecran import appeler
from test_transition import attendre_fin

SRC = os.path.join(RACINE, "src")
SIG = lire_constantes(os.path.join(SRC, "signal.asm"), r"DELAI_SIGNAL|SIGNAL_PALETTE|SIGNAL_Y_MIN")
DELAI = SIG["DELAI_SIGNAL"]
PALETTE = SIG["SIGNAL_PALETTE"]
TUILE = lire_constantes(os.path.join(RACINE, "build", "donnees", "police.inc"), r"SYMBOLE_SUITE")["SYMBOLE_SUITE"]
ECRANS = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"E_[A-Z0-9_]+")
ECRANS = {k: v for k, v in ECRANS.items() if k != "E_AUCUN" and k not in ("E_INT_04", "E_INT_05", "E_INT_06")}
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
BAS, HAUT = tc.BAS, tc.HAUT
CAPTURES = os.path.join(RACINE, "docs", "captures")


def oam(jeu):
    a = jeu.adresse("wOAM")
    return [tuple(jeu.pb.memory[a + 4 * i + k] for k in range(4)) for i in range(40)]


def fleches(jeu):
    """Les objets qui sont la fleche : la tuile de la police, banque video 1 (bit 3), palette SIGNAL_PALETTE."""
    return [(i, o) for i, o in enumerate(oam(jeu)) if o[2] == TUILE and o[3] & 8 and o[3] & 7 == PALETTE and o[0]]


def compteur(jeu):
    a = jeu.adresse("wSignalCompteur")
    return jeu.pb.memory[a] | (jeu.pb.memory[a + 1] << 8)


def photo(jeu, nom):
    jeu.photo(nom)
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(CAPTURES, nom + ".png"))


def charger(jeu, num, col=9, lig=12):
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")], m[jeu.adresse("wTrArrLigne")] = col, lig
    appeler(jeu, "LancerTransition", A=num, C=4)
    jeu.attendre(2)
    attendre_fin(jeu)
    jeu.attendre(6)


def attendre_fleche(jeu, limite):
    """Attend la fleche, au plus `limite` images. Rend le nombre d'images attendues, ou None."""
    for n in range(limite):
        jeu.attendre(1)
        if fleches(jeu):
            return n + 1
    return None


def test_le_delai_est_une_constante_nommee(v):
    src = open(os.path.join(SRC, "signal.asm"), encoding="utf-8").read()
    code = "\n".join(l.split(";")[0] for l in src.splitlines())
    v.verifier("le delai n'est ecrit qu'une fois (sa definition)", len(re.findall(r"\b%d\b" % DELAI, code)), 1)
    v.verifier("le delai est d'au moins une seconde", DELAI >= 60, True)


def test_le_hall_la_fleche_sur_le_plan_puis_elle_s_eteint(v):
    jeu = tc.demarrer_dans("MOU_08", 9, 15)
    v.verifier("au depart : pas de fleche", fleches(jeu), [])
    jeu.attendre(DELAI - 40)
    v.verifier("juste avant le delai : pas de fleche", fleches(jeu), [])
    photo(jeu, "T89-hall-avant")
    n = attendre_fleche(jeu, 80)
    v.verifier("la fleche apparait apres le delai", n is not None and 30 <= n <= 60, True)
    f = fleches(jeu)
    v.verifier("une seule fleche", len(f), 1)
    # le plan : declencheur 12 8 2 2 (donnees/ecrans/mou-08.txt) : centre X = 12 * 8 + 8 = 104, haut = 8 * 8 = 64
    x, y = f[0][1][1], f[0][1][0]
    v.verifier("la fleche est au-dessus du milieu du plan (X)", abs((x - 8 + 4) - 104) <= 1, True)
    v.verifier("la fleche est juste au-dessus du plan (Y)", 64 - 16 <= (y - 16) <= 64, True)
    jeu.attendre(2)             # (l'image affichee a une image de retard sur la table des objets)
    photo(jeu, "T89-hall-fleche")
    v.verifier("la fleche est la derniere place utilisee", f[0][0] > max(i for i, o in enumerate(oam(jeu)) if o[0] and o[2] != TUILE), True)
    # elle rebondit : sa hauteur change avec le temps
    hauteurs = set()
    for _ in range(40):
        jeu.attendre(1)
        hauteurs.add(fleches(jeu)[0][1][0])
    v.verifier("elle rebondit (4 hauteurs)", len(hauteurs), 4)
    # on touche le plan : elle s'eteint
    tc.lire_zone(jeu, tc.pos(12, 10), HAUT)
    v.verifier("le plan se lit : plus de fleche", fleches(jeu), [])
    jeu.attendre(DELAI + 90)
    v.verifier("pendant le dialogue : jamais de fleche", fleches(jeu), [])
    v.verifier("pendant le dialogue : le compte reste plein", compteur(jeu), DELAI)
    tc.parcourir(jeu)
    v.verifier("apres le dialogue : pas de fleche", fleches(jeu), [])
    n = attendre_fleche(jeu, DELAI + 60)
    v.verifier("un nouveau delai la rallume", n is not None and DELAI - 40 <= n <= DELAI + 5, True)
    f = fleches(jeu)
    # le plan a servi : elle va a la chose jouable la plus proche qui n'a pas servi. Depuis le correctif de Karim (reprise.md, section 5),
    # c'est le guichet (declencheur 4 6 6 2 : centre X = 4 * 8 + 24 = 56, haut = 48), plus proche du plan que l'affiche (declencheur 9 2 4 2) et que Karim.
    v.verifier("le plan a servi : la fleche est sur le guichet (le plus proche)", abs((f[0][1][1] - 8 + 4) - 56) <= 1 and f[0][1][0] - 16 <= 48, True)
    jeu.attendre(2)
    photo(jeu, "T89-hall-karim")
    # on quitte le hall et on y revient : le plan est toujours « servi »
    charger(jeu, ECRANS["E_MOU_07"])
    charger(jeu, ECRANS["E_MOU_08"], 9, 15)
    n = attendre_fleche(jeu, DELAI + 60)
    f = fleches(jeu)
    v.verifier("apres un aller-retour : toujours sur Karim (le plus proche depuis l'entree), pas sur le plan", n is not None and abs((f[0][1][1] - 8 + 4) - 56) <= 1, True)
    jeu.fin()


def test_une_touche_remet_le_compte_a_zero(v):
    jeu = tc.demarrer_dans("MOU_08", 9, 15)
    jeu.attendre(DELAI - 20)
    jeu.tenir("b", 2)
    v.verifier("une touche remet le compte au delai", compteur(jeu) >= DELAI - 4, True)
    jeu.attendre(60)
    v.verifier("apres la touche et 60 images : pas de fleche", fleches(jeu), [])
    n = attendre_fleche(jeu, DELAI + 30)
    v.verifier("elle revient un delai plus tard", n is not None, True)
    jeu.tenir("b", 2)
    v.verifier("une touche l'eteint a l'instant", fleches(jeu), [])
    jeu.fin()


def test_une_seule_fleche_a_la_derniere_place_sur_tous_les_ecrans(v):
    jeu = tt_.demarrer()
    avec_fleche = 0
    for nom, num in sorted(ECRANS.items(), key=lambda kv: kv[1]):
        charger(jeu, num)
        jeu.attendre(DELAI - 30)
        avant = [o for o in oam(jeu)]
        jeu.attendre(60)
        apres = oam(jeu)
        f = fleches(jeu)
        v.verifier(f"{nom} : au plus une fleche", len(f) <= 1, True)
        if f:
            avec_fleche += 1
            i = f[0][0]
            v.verifier(f"{nom} : aucun autre objet ne change", [o for k, o in enumerate(apres) if k != i] == [o for k, o in enumerate(avant) if k != i], True)
            v.verifier(f"{nom} : la fleche est apres tous les autres", all(o[0] == 0 for o in apres[i + 1:]), True)
        lignes = {}
        for o in apres:
            if o[0]:
                for l in range(o[0] - 16, o[0] - 8):
                    lignes[l] = lignes.get(l, 0) + 1
        v.verifier(f"{nom} : au plus 10 objets sur une ligne, fleche comprise", max(lignes.values()) <= 10, True)
    v.verifier("beaucoup d'ecrans ont une chose a montrer (le test n'est pas vide)", avec_fleche >= 15, True)
    jeu.fin()


def test_la_fleche_ne_fait_disparaitre_personne_sur_l_ecran_le_plus_charge(v):
    jeu = tt_.demarrer()
    charger(jeu, ECRANS["E_BOURG_01"])
    lignes = {}
    for o in oam(jeu):
        if o[0]:
            for l in range(o[0] - 16, o[0] - 8):
                lignes[l] = lignes.get(l, 0) + 1
    pire = max(lignes, key=lambda l: (lignes[l], -l))
    m = jeu.pb.memory
    # on pose la fleche a la main sur la ligne la plus chargee
    m[jeu.adresse("wSignalX")] = 60
    m[jeu.adresse("wSignalY")] = pire + 16 + 3
    m[jeu.adresse("wSignalActif")] = 1
    jeu.attendre(3)
    avec = jeu.pb.screen.image.convert("RGB").copy()
    nb = lignes[pire] + 1
    v.verifier("la ligne la plus chargee garde 10 objets au plus avec la fleche", nb <= 10, True)
    m[jeu.adresse("wSignalActif")] = 0
    m[jeu.adresse("wSignalCompteur")] = 0
    m[jeu.adresse("wSignalCompteur") + 1] = 0
    jeu.attendre(3)
    sans = jeu.pb.screen.image.convert("RGB").copy()
    boite = ImageChops.difference(avec, sans).getbbox()
    v.verifier("la fleche change des pixels", boite is not None, True)
    if boite:
        x0, y0, x1, y1 = boite
        v.verifier("et seulement dans son carre de 8 x 8 (aucun personnage ne disparait)",
                   (52 <= x0 and x1 <= 60 and pire - 3 <= y0 and y1 <= pire + 8 + 3), True)
    photo(jeu, "T89-bourg-sans")
    jeu.fin()


def test_rouxy_n_a_pas_de_fleche(v):
    jeu = tc.demarrer_dans("MOU_08", 9, 15)
    appeler(jeu, "HerosPoser", A=HEROS["HEROS_ROUXY"])
    charger(jeu, ECRANS["E_MOU_08"], 9, 15)
    jeu.attendre(DELAI + 90)
    v.verifier("Rouxy : pas de fleche", fleches(jeu), [])
    jeu.fin()


def rouge(c):
    r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
    return r >= 20 and g <= 16 and b <= 12


def test_la_palette_empruntee_est_rouge_partout(v):
    jeu = tt_.demarrer()
    m = jeu.pb.memory
    pal = jeu.adresse("wPalPersos")
    for h_nom, h in sorted(HEROS.items(), key=lambda kv: kv[1]):
        if h_nom == "HEROS_NB":
            continue
        appeler(jeu, "HerosPoser", A=h)
        for nom, num in sorted(ECRANS.items(), key=lambda kv: kv[1]):
            charger(jeu, num)
            c = m[pal + 8 * PALETTE + 4] | (m[pal + 8 * PALETTE + 5] << 8)
            v.verifier(f"{h_nom} dans {nom} : la couleur 2 de la palette {PALETTE} est rouge", rouge(c), True)
    jeu.fin()
