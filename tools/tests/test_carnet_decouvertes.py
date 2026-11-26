"""CARNET3 : la page DECOUVERTES du carnet (src/carnet/decouvertes.asm, src/carnet/barre.asm).

Decision de l'auteur du 26 novembre 2026 (maquette : docs/archive/maquettes/2026-11-26-carnet-3-pages-decouvertes.md). La page :
  - dit « n sur N » puis « choses apprises » (N = les missions des episodes du heros joue), avec la barre ;
  - montre le repere « l'etoile » (un triangle) sous la case de la barre ou l'on passe FIN_POURCENT (70 %, lu dans src/episode.asm) ;
  - liste les decouvertes (une ligne par mission faite, son TITRE, dans l'ordre des episodes) puis des « ??? » pour celles pas encore
    faites ; six lignes visibles, un curseur sur les lignes faites, haut / bas font defiler ;
  - A sur une decouverte : son titre en haut, « À retenir : » et la phrase retenue (donnees/textes/decouvertes.txt) ; B revient a la liste ;
  - n'ecrit jamais le mot « mission », ni un mot de reussite ou d'echec.

Aucun numero du jeu n'est recopie : les pages, les rangees, les tuiles, le seuil sont lus dans src/ et donnees/ ; les titres et les phrases
sont lus dans donnees/missions et donnees/textes (jamais recopies ici).
Captures de la page : docs/archive/captures-carnet/ (ce qui est montre a l'auteur se range dans docs/archive/).
"""
import os
import re
import shutil
import sys

from outils import Jeu, RACINE, lire_constantes
import test_carnet as tc
import test_episodes as te

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police  # noqa: E402

SRC = os.path.join(RACINE, "src")
P = police.charger_police(os.path.join(RACINE, "donnees"))
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-carnet")
DEC = lire_constantes(os.path.join(SRC, "carnet", "decouvertes.asm"), r"DEC_[A-Z_0-9]+")
BARRE_ASM = lire_constantes(os.path.join(SRC, "carnet", "barre.asm"), r"BARRE_[A-Z_]+")
FIN_POURCENT = lire_constantes(os.path.join(SRC, "episode.asm"), r"FIN_POURCENT")["FIN_POURCENT"]
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
MISSION_FINIE = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSION_FINIE")["MISSION_FINIE"]
PAGE = tc.NUMEROS_DE_PAGE["CARNET_PAGE_DECOUVERTES"]
CHOIX = P.symboles["choix"]
TRIANGLE = P.symboles["pict_haut"]
ESPACE = tc.CODES[" "]
R0, VISIBLES = DEC["DEC_RANGEE_0"], DEC["DEC_VISIBLES"]
R_NOMBRE, R_LIBELLE, R_BARRE, R_MARQUE = (BARRE_ASM[n] for n in ("BARRE_RANGEE_NOMBRE", "BARRE_RANGEE_LIBELLE", "BARRE_RANGEE", "BARRE_RANGEE_MARQUE"))

# les decouvertes de l'eleve, dans l'ordre des episodes : [(nom de la mission, numero, titre)]
TITRES = {m.nom: m.titre for m in te.MISSIONS}
DECOUVERTES = [(nom, numero, TITRES[nom])
               for e in sorted((e for e in te.TOUS if e.heros == "eleve" and e.missions), key=lambda e: e.rang)
               for nom, numero in e.missions]
TOTAL = len(DECOUVERTES)


def phrases():
    """{nom de la mission: [lignes]} lu dans donnees/textes/decouvertes.txt (un texte dec_<mission>, une boite)."""
    out, cur = {}, None
    with open(os.path.join(RACINE, "donnees", "textes", "decouvertes.txt"), encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.rstrip("\n")
            m = re.match(r"\[dec_(\w+)\]\s*$", ligne)
            if m:
                cur = out.setdefault(m.group(1), [])
            elif cur is not None and ligne.strip() and not ligne.startswith(";"):
                cur.append(ligne.strip())
    return out


PHRASES = phrases()


def pose(jeu, nom, valeur, index=0):
    jeu.pb.memory[jeu.adresse(nom) + index] = valeur


def tuile(jeu, r, c):
    return jeu.pb.memory[tc.FENETRE + r * 32 + c]


def ouvrir(finies=(), heros="HEROS_ELEVE"):
    """Un jeu neuf ; les missions `finies` (des numeros) sont marquees finies ; le carnet est ouvert sur la page Decouvertes."""
    jeu = tc.demarrer()
    pose(jeu, "wHerosJoue", HEROS[heros])
    for m in finies:
        pose(jeu, "wMissionEtapes", MISSION_FINIE, m)
        pose(jeu, "wMissionNiveaux", 3, m)
    tc.ouvrir(jeu)
    return jeu


def numeros(n):
    """Les n premieres decouvertes (dans l'ordre des episodes) : leurs numeros de mission."""
    return [numero for _, numero, _ in DECOUVERTES[:n]]


def liste(jeu):
    """Les six lignes de la liste : [(curseur ?, texte de la colonne 3)]."""
    return [(tuile(jeu, R0 + i, 1) == CHOIX, tc.texte(jeu, R0 + i, DEC["DEC_COL_TEXTE"])) for i in range(VISIBLES)]


def toucher(jeu, touche):
    """Une vraie pression ; on attend la fin du redessin (la file video vide), limite 90 images."""
    jeu.tenir(touche, 2)
    for _ in range(90):
        if jeu.lire("hFileLec") == jeu.lire("hFileEcr"):
            jeu.pb.tick(3)
            return
        jeu.pb.tick(1)
    raise AssertionError("le redessin apres %s ne finit pas" % touche)


def tout_l_ecran(jeu):
    return " ".join(tc.rangee(jeu, r) for r in range(18)).lower()


def capture(jeu, nom):
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


# ------------------------------------------------------------------------------------------------------------------ les donnees
def test_chaque_decouverte_a_sa_phrase_et_sa_ligne(v):
    """La liste vient des episodes de l'eleve : chaque mission d'episode a une phrase (donnees/textes/decouvertes.txt : UNE boite de
    3 lignes de 18 caracteres au plus, sans le mot « mission ») ET une ligne de TableDecouvertes. Une mission ajoutee a un episode sans
    phrase fait tomber ce test (sinon A ne ferait rien sur sa ligne)."""
    v.verifier("l'eleve a 31 decouvertes dans les donnees (si ca change, la maquette change aussi)", TOTAL, 31)
    manque = [nom for nom, _, _ in DECOUVERTES if nom not in PHRASES]
    v.verifier("une phrase par decouverte", manque, [])
    en_trop = [nom for nom in PHRASES if nom not in {n for n, _, _ in DECOUVERTES}]
    v.verifier("aucune phrase pour une mission qui n'est pas dans un episode de l'eleve", en_trop, [])
    mauvaises = {n: l for n, l in PHRASES.items() if not (1 <= len(l) <= 3 and all(len(x) <= 18 for x in l))}
    v.verifier("chaque phrase : 1 a 3 lignes de 18 caracteres au plus", mauvaises, {})
    mots = [n for n, l in PHRASES.items() if re.search(r"mission|r[ée]ussi|[ée]chec|bravo|perdu", " ".join(l), re.I)]
    v.verifier("aucune phrase ne dit « mission », ni un mot de reussite ou d'echec", mots, [])
    with open(os.path.join(SRC, "carnet", "decouvertes.asm"), encoding="utf-8") as f:
        table = re.findall(r"^\s+DECOUVERTE\s+(\w+)\s*$", f.read(), re.M)
    v.verifier("TableDecouvertes : une ligne par decouverte, dans l'ordre des episodes",
               [t.lower() for t in table], [nom for nom, _, _ in DECOUVERTES])
    longs = [t for _, _, t in DECOUVERTES if len(t) > DEC["DEC_TITRE_MAX"]]
    v.verifier("chaque titre tient sur la liste (16 caracteres)", longs, [])
    v.verifier("aucun titre ne dit « mission »", [t for _, _, t in DECOUVERTES if "mission" in t.lower()], [])


# ------------------------------------------------------------------------------------------------------------------ la page
def test_partie_neuve_zero_sur_n_et_que_des_points_d_interrogation(v):
    jeu = ouvrir()
    v.verifier("le carnet s'ouvre sur la page Decouvertes", (jeu.lire("wCarnetPage"), tc.onglet(jeu).strip()),
               (PAGE, tc.titre_de("CARNET_PAGE_DECOUVERTES").strip()))
    v.verifier("« 0 sur 31 » puis « choses apprises »",
               (tc.texte(jeu, R_NOMBRE, 2), tc.texte(jeu, R_LIBELLE, 2)), ("0 sur %d" % TOTAL, "choses apprises"))
    v.verifier("six lignes, toutes « ??? », aucun curseur", liste(jeu), [(False, "???")] * VISIBLES)
    v.verifier("les compteurs du jeu : 0 faites, N au total", (jeu.lire("wBarreFaites"), jeu.lire("wBarreTotal")), (0, TOTAL))
    ecran = tout_l_ecran(jeu)
    v.verifier("le mot « mission » n'est pas a l'ecran", "mission" in ecran, False)
    # haut, bas et A ne font rien quand il n'y a rien a lire
    for t in ("down", "up", "a"):
        toucher(jeu, t)
    v.verifier("0 sur N : haut, bas et A ne font rien", (jeu.lire("wDecMode"), jeu.lire("wDecCur"), liste(jeu)),
               (0, 0, [(False, "???")] * VISIBLES))
    capture(jeu, "CARNET3-decouvertes-vide")
    jeu.fin()


def test_une_decouverte_de_plus_une_ligne_de_plus_et_le_compteur_monte(v):
    vu = []
    for n in (1, 2, 3):
        jeu = ouvrir(numeros(n))
        titres = [t for _, _, t in DECOUVERTES[:n]]
        attendu = [(i == 0, titres[i]) for i in range(n)] + [(False, "???")] * (VISIBLES - n)
        v.verifier("%d decouverte(s) : %d sur %d" % (n, n, TOTAL), tc.texte(jeu, R_NOMBRE, 2), "%d sur %d" % (n, TOTAL))
        v.verifier("%d decouverte(s) : les titres puis des ???, le curseur sur la premiere" % n, liste(jeu), attendu)
        v.verifier("%d decouverte(s) : le mot « mission » n'est pas a l'ecran" % n, "mission" in tout_l_ecran(jeu), False)
        vu.append(jeu.lire("wBarreFaites"))
        if n == 3:
            capture(jeu, "CARNET3-decouvertes-3-faites")
        jeu.fin()
    v.verifier("le compteur monte de un en un", vu, [1, 2, 3])


def test_l_ordre_est_celui_des_episodes_pas_celui_des_numeros(v):
    """Les missions faites s'affichent dans l'ordre des episodes, meme si on les a faites dans un autre ordre (ou si leurs numeros sont
    dans un autre ordre : « Passer la grille » est la 10, « Le doudou perdu » la 2)."""
    choisies = [DECOUVERTES[10], DECOUVERTES[0], DECOUVERTES[26]]       # « A qui parler ? » (16), la grille (10), le doudou (2)
    jeu = ouvrir([numero for _, numero, _ in choisies])
    attendu = [t for _, _, t in sorted(choisies, key=lambda d: [x[0] for x in DECOUVERTES].index(d[0]))]
    v.verifier("l'ordre des episodes", [t for c, t in liste(jeu)[:3]], attendu)
    v.verifier("les numeros ne sont PAS dans cet ordre (le test a un sens)",
               [n for _, n, _ in sorted(choisies, key=lambda d: [x[0] for x in DECOUVERTES].index(d[0]))] == sorted(n for _, n, _ in choisies), False)
    jeu.fin()


def test_la_rejouee_reste_apprise_et_la_commencee_ne_compte_pas(v):
    """La meme definition de « faite » que la barre : appreciation gardee (mission rejouee) = apprise ; commencee seulement = pas apprise."""
    jeu = tc.demarrer()
    pose(jeu, "wHerosJoue", HEROS["HEROS_ELEVE"])
    pose(jeu, "wMissionEtapes", 1, DECOUVERTES[0][1])      # rejouee : repasse a l'etape 1
    pose(jeu, "wMissionNiveaux", 2, DECOUVERTES[0][1])     # ... mais garde son appreciation
    pose(jeu, "wMissionEtapes", 3, DECOUVERTES[1][1])      # commencee, jamais finie
    tc.ouvrir(jeu)
    v.verifier("une apprise (la rejouee), la commencee reste « ??? »", liste(jeu)[:2], [(True, DECOUVERTES[0][2]), (False, "???")])
    jeu.fin()


def test_le_repere_de_l_etoile_est_a_la_case_de_70_pour_cent(v):
    jeu = ouvrir()
    largeur = BARRE_ASM["BARRE_LARGEUR"]
    pixel = largeur * FIN_POURCENT // 100
    colonne = 2 + pixel // 8                    # les cases de la barre commencent a la colonne 2 (le bord est en colonne 1)
    v.verifier("FIN_POURCENT est lu dans src/episode.asm (70 aujourd'hui)", FIN_POURCENT, 70)
    ligne = [tuile(jeu, R_MARQUE, c) for c in range(1, 19)]
    v.verifier("un seul triangle sur la rangee du repere, a la bonne colonne",
               [c + 1 for c, t in enumerate(ligne) if t == TRIANGLE], [colonne])
    v.verifier("le repere est juste sous la barre", R_MARQUE, R_BARRE + 1)
    texte = tc.rangee(jeu, R_MARQUE)
    v.verifier("le mot « l'étoile » est a gauche du triangle", "l'étoile" in texte[:colonne], True)
    # ce que la barre montre sous le repere : avec 22 faites sur 31 (la fin), la barre passe le repere ; avec 21 elle ne le passe pas
    seuil = -(-TOTAL * FIN_POURCENT // 100)          # le plus petit n avec n x 100 >= FIN_POURCENT x total
    for faites, passe in ((seuil - 1, False), (seuil, True)):
        jeu2 = ouvrir(numeros(faites))
        pixels = jeu2.lire("wBarrePixels")
        v.verifier("%d sur %d : la barre %s le repere (pixels %d, repere %d)" % (faites, TOTAL, "passe" if passe else "ne passe pas encore", pixels, pixel),
                   pixels >= pixel, passe)
        jeu2.fin()
    jeu.fin()


def test_le_curseur_defile_sur_les_lignes_faites(v):
    n = 9                                            # plus de six : la liste defile
    jeu = ouvrir(numeros(n))
    titres = [t for _, _, t in DECOUVERTES]
    v.verifier("9 faites : le curseur est sur la premiere, six titres visibles", ([c for c, _ in liste(jeu)], [t for _, t in liste(jeu)]),
               ([True] + [False] * 5, titres[:VISIBLES]))
    for i in range(1, n):
        toucher(jeu, "down")
        lignes = liste(jeu)
        sur = [k for k, (c, _) in enumerate(lignes) if c]
        v.verifier("bas %d : un seul curseur, sur la ligne %d (jeu : wDecCur)" % (i, i), (len(sur), jeu.lire("wDecCur")), (1, i))
        haut = jeu.lire("wDecHaut")
        v.verifier("bas %d : la ligne choisie est visible et c'est la bonne" % i,
                   (lignes[sur[0]][1], haut <= i < haut + VISIBLES), (titres[i], True))
        v.verifier("bas %d : le curseur n'est jamais sur un « ??? »" % i, lignes[sur[0]][1] != "???", True)
    v.verifier("apres 8 fois bas, la liste a defile (la premiere ligne n'est plus la 1re decouverte)", jeu.lire("wDecHaut") > 0, True)
    capture(jeu, "CARNET3-decouvertes-defile")
    toucher(jeu, "down")
    v.verifier("bas sur la derniere : retour a la premiere (la liste boucle)", (jeu.lire("wDecCur"), jeu.lire("wDecHaut")), (0, 0))
    toucher(jeu, "up")
    v.verifier("haut sur la premiere : la derniere", jeu.lire("wDecCur"), n - 1)
    jeu.fin()


def test_a_ouvre_le_detail_et_b_revient(v):
    jeu = ouvrir(numeros(3))
    toucher(jeu, "down")                              # la deuxieme decouverte
    nom, numero, titre = DECOUVERTES[1]
    avant = liste(jeu)
    toucher(jeu, "a")
    v.verifier("A : le detail (mode, curseur gardes)", (jeu.lire("wDecMode"), jeu.lire("wDecCur")), (DEC["DEC_DETAIL"], 1))
    v.verifier("le titre de la decouverte en haut", tc.rangee(jeu, 0)[1:19].replace("#", "").strip(), titre)
    v.verifier("« À retenir : »", tc.texte(jeu, DEC["DEC_RANGEE_RETENIR"], 1), "À retenir :")
    phrase = PHRASES[nom]
    v.verifier("la phrase retenue, ligne par ligne (lue dans donnees/textes/decouvertes.txt)",
               [tc.texte(jeu, DEC["DEC_RANGEE_PHRASE"] + i, 1) for i in range(3)], phrase + [""] * (3 - len(phrase)))
    v.verifier("« B Retour » en bas", tc.texte(jeu, DEC["DEC_RANGEE_RETOUR"], 1).endswith("Retour"), True)
    v.verifier("le detail ne montre pas le compteur ni la barre", ("sur" in tc.rangee(jeu, R_NOMBRE), P.noms["barre_debut"] in [tuile(jeu, R_BARRE, c) for c in range(1, 19)]), (False, False))
    v.verifier("le detail n'a plus de liste", [tuile(jeu, R0 + i, 1) == CHOIX for i in range(VISIBLES)], [False] * VISIBLES)
    v.verifier("le mot « mission » n'est pas a l'ecran", "mission" in tout_l_ecran(jeu), False)
    capture(jeu, "CARNET3-decouvertes-detail")
    toucher(jeu, "b")
    v.verifier("B : retour a la liste, SANS fermer le carnet", (jeu.lire("wDecMode"), jeu.lire("hCarnet")), (0, 1))
    v.verifier("B : la liste est comme avant, le curseur sur la meme ligne", liste(jeu), [(i == 1, avant[i][1]) for i in range(VISIBLES)])
    toucher(jeu, "b")
    v.verifier("B sur la liste : le carnet se ferme", jeu.lire("hCarnet"), 0)
    jeu.fin()


def test_les_31_details_ont_leur_phrase_sans_le_mot_mission(v):
    """Toutes les decouvertes faites : on ouvre chaque detail et on le compare a decouvertes.txt."""
    jeu = ouvrir(numeros(TOTAL))
    v.verifier("31 sur 31", tc.texte(jeu, R_NOMBRE, 2), "%d sur %d" % (TOTAL, TOTAL))
    v.verifier("aucun « ??? » quand tout est appris", ["???" in t for _, t in liste(jeu)], [False] * VISIBLES)
    faux = []
    for i, (nom, _, titre) in enumerate(DECOUVERTES):
        if i:
            toucher(jeu, "down")
        toucher(jeu, "a")
        lu = [tc.texte(jeu, DEC["DEC_RANGEE_PHRASE"] + k, 1) for k in range(3)]
        attendu = PHRASES[nom] + [""] * (3 - len(PHRASES[nom]))
        titre_lu = tc.rangee(jeu, 0)[1:19].replace("#", "").strip()
        if lu != attendu or titre_lu != titre or "mission" in tout_l_ecran(jeu):
            faux.append((nom, titre_lu, lu))
        toucher(jeu, "b")
    v.verifier("les 31 details : titre, phrase, pas de « mission »", faux, [])
    jeu.fin()


def test_tourner_la_page_depuis_le_detail_remet_la_liste(v):
    jeu = ouvrir(numeros(2))
    toucher(jeu, "down")
    toucher(jeu, "a")
    v.verifier("le detail est ouvert", jeu.lire("wDecMode"), DEC["DEC_DETAIL"])
    tc.tourner(jeu, "right")
    v.verifier("droite depuis le detail : la page Carte", jeu.lire("wCarnetPage"), tc.NUMEROS_DE_PAGE["CARNET_PAGE_CARTE"])
    tc.tourner(jeu, "left")
    v.verifier("retour : la liste, curseur au debut", (jeu.lire("wDecMode"), jeu.lire("wDecCur"), liste(jeu)[0][0]), (0, 0, True))
    jeu.fin()


def test_la_page_se_compose_quand_la_memoire_n_est_pas_videe(v):
    """Une vraie console ne met pas la memoire de travail a zero : un mode, un curseur ou un haut de liste absurdes ne plantent pas
    la page (comme P6Init, T96)."""
    jeu = tc.demarrer()
    pose(jeu, "wHerosJoue", HEROS["HEROS_ELEVE"])
    for m in numeros(4):
        pose(jeu, "wMissionEtapes", MISSION_FINIE, m)
        pose(jeu, "wMissionNiveaux", 3, m)
    for nom in ("wDecMode", "wDecCur", "wDecHaut"):
        pose(jeu, nom, 0xFF)
    tc.ouvrir(jeu)
    v.verifier("mode, curseur et haut remis dans la liste", (jeu.lire("wDecMode"), jeu.lire("wDecCur"), jeu.lire("wDecHaut")), (0, 0, 0))
    v.verifier("la liste est la bonne", [t for _, t in liste(jeu)[:4]], [t for _, _, t in DECOUVERTES[:4]])
    jeu.fin()
