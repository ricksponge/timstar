"""T103 (GitHub #230) : l'etoile du jardin de papi Jacques (BOURG-16). Apres la fin du jeu, Timothee est transporte devant l'etoile ;
A dessus rejoue toute la fin (fin douce, lettre, tresor) et le ramene devant elle.

Rien du jeu n'est recopie : etats (src/materiel.inc), pages du carnet (src/carnet/page6.asm), case d'arrivee (ETOILE_ARR_COL / ETOILE_ARR_LIGNE,
src/carnet/page6.asm), ecrans (build/donnees/ecrans.inc), personnages (P_ETOILE), drapeaux et textes (build/donnees). On attend des ETATS, avec
des limites en images. Les scenes de lecture et de fin viennent de test_lecture_compteur.py (T102).
Captures : docs/archive/captures-t103/.
"""
import os
import shutil

from outils import RACINE, Jeu, lire_constantes
from test_ecran import appeler
from test_textes import DLG_ATTENTE
import test_lecture_compteur as tl
from test_lecture_compteur import (ETAT, P6, SRC, drapeaux_de_lecture, jouer_la_fin, lancer_script, leve, lire_point, nouveau_jeu,
                                   numero_texte, poser, script_lire, seuil)

CAPTURES = os.path.join(RACINE, "docs", "archive", "captures-t103")
ECRANS = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"E_BOURG_16|P_ETOILE|P_JACQUES")
E_JARDIN = ECRANS["E_BOURG_16"]
P_ETOILE, P_JACQUES = ECRANS["P_ETOILE"], ECRANS["P_JACQUES"]
ARR = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"ETOILE_ARR_COL|ETOILE_ARR_LIGNE")
COTE_PORTE = lire_constantes(os.path.join(SRC, "transition.asm"), r"COTE_PORTE")["COTE_PORTE"]
DIR_BAS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"DIR_BAS")["DIR_BAS"]
PRESENT_TAILLE = lire_constantes(os.path.join(SRC, "ecran.asm"), r"PRESENT_TAILLE")["PRESENT_TAILLE"]
GARDES = lire_constantes(os.path.join(SRC, "dialogue.asm"), r"FIN_GARDE_PAGE|FIN_GARDE_ARRIVEE")   # T104 : les delais de la fin


def boites_du_texte(nom):
    """Le nombre de boites du texte [nom], lu dans donnees/textes/*.txt (les boites sont separees par une ligne « --- »)."""
    dossier = os.path.join(RACINE, "donnees", "textes")
    for f in sorted(os.listdir(dossier)):
        if not f.endswith(".txt"):
            continue
        lignes = open(os.path.join(dossier, f), encoding="utf-8").read().splitlines()
        for i, l in enumerate(lignes):
            if l.strip() == f"[{nom}]":
                n = 1
                for x in lignes[i + 1:]:
                    if x.startswith("["):
                        break
                    if x.strip() == "---":
                        n += 1
                return n
    raise AssertionError(f"texte inconnu : {nom}")


def presents(jeu):
    """Les personnages de l'ecran (wPresents) : liste de (code, colonne, ligne)."""
    a = jeu.adresse("wPresents")
    return [tuple(jeu.pb.memory[a + PRESENT_TAILLE * i: a + PRESENT_TAILLE * i + 3]) for i in range(jeu.lire("wNbPresents"))]


def etoile_est_la(jeu):
    return any(p[0] == P_ETOILE for p in presents(jeu))


def attendre_exploration_au_jardin(jeu, limite=240):
    for _ in range(limite):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"] and jeu.lire("wEcranNum") == E_JARDIN:
            jeu.attendre(10)
            return True
        jeu.pb.tick(1)
    return False


def aller_au_jardin(jeu):
    """Comme une porte : le fondu, puis BOURG-16 sur la case d'arrivee de l'etoile."""
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")] = ARR["ETOILE_ARR_COL"]
    m[jeu.adresse("wTrArrLigne")] = ARR["ETOILE_ARR_LIGNE"]
    appeler(jeu, "LancerTransition", A=E_JARDIN, C=COTE_PORTE)
    assert attendre_exploration_au_jardin(jeu), f"BOURG-16 n'arrive pas : etat {jeu.lire('hEtat')}, ecran {jeu.lire('wEcranNum')}"


def case_des_pieds(jeu):
    """(colonne, ligne) des pieds de Timothee : mesure : X = 8 x colonne - 4, Y = 8 x (ligne - 1) quand on arrive par une porte."""
    x, y = jeu.position()
    return (x + 4) // 8, y // 8 + 1


def fermer_le_tresor_et_attendre_le_jardin(jeu, limite=200):
    """A jusqu'a la derniere boite du tresor, puis le fondu, puis l'exploration dans BOURG-16 (T104 : puis le delai devant l'etoile, pour que le
    A suivant compte). Chaque page du tresor ignore A pendant FIN_GARDE_PAGE images : on tape toutes les 10 images, comme un joueur patient."""
    for _ in range(limite):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"] and jeu.lire("wEcranNum") == E_JARDIN:
            jeu.attendre(GARDES["FIN_GARDE_ARRIVEE"] + 10)
            return True
        if jeu.lire("hEtat") == ETAT["ETAT_CARNET"]:
            jeu.tenir("a", 2)
        jeu.attendre(6)
    return False


def jouer_la_fin_complete(jeu, noms, n_seuil):
    """La 36e lecture, la fin, le tresor, le transport. Rend le nombre de boites vues avant le tresor."""
    lancer_script(jeu, script_lire(numero_texte("lettre_a"), noms[n_seuil - 1]))
    vus, boites = jouer_la_fin(jeu)
    ok = fermer_le_tresor_et_attendre_le_jardin(jeu)
    assert ok, f"apres le tresor on n'arrive pas dans BOURG-16 (etat {jeu.lire('hEtat')}, ecran {jeu.lire('wEcranNum')})"
    return boites


def capture(jeu, nom):
    os.makedirs(CAPTURES, exist_ok=True)
    jeu.photo(f"t103-{nom}")
    shutil.copyfile(os.path.join(RACINE, "build", "tests", f"t103-{nom}.png"), os.path.join(CAPTURES, f"{nom}.png"))


def rejouer_depuis_l_etoile(jeu):
    """A devant l'etoile : la fin se rejoue, puis le tresor, puis on revient. Rend le nombre de boites vues avant le tresor."""
    jeu.tenir("a", 2)
    vus, boites = jouer_la_fin(jeu, limite=3000)
    assert fermer_le_tresor_et_attendre_le_jardin(jeu), "le rejeu ne ramene pas dans BOURG-16"
    return boites


# ------------------------------------------------------------------ 1. avant la fin
def test_avant_la_fin_l_etoile_est_absente(v):
    jeu = nouveau_jeu()
    aller_au_jardin(jeu)
    v.verifier("BOURG-16 est charge, papi Jacques y est", (jeu.lire("wEcranNum"), any(p[0] == P_JACQUES for p in presents(jeu))), (E_JARDIN, True))
    v.verifier("le drapeau « aventure finie » est baisse", leve(jeu, "DR_ELEVE_AVENTURE_FINIE"), False)
    v.verifier("... l'etoile n'est pas la", etoile_est_la(jeu), False)
    capture(jeu, "avant-la-fin")
    jeu.tenir("a", 2)
    jeu.attendre(60)
    v.verifier("A en face de la case ou elle sera ne lance rien (exploration, pas de boite)", (jeu.lire("hEtat"), jeu.lire("hBoite")),
               (ETAT["ETAT_EXPLORATION"], 0))
    jeu.fin()


# ------------------------------------------------------------------ 2. 35 lectures, puis la 36e
def test_35_lectures_pas_d_etoile_la_36e_joue_la_fin_puis_transporte_devant_l_etoile(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    n_seuil = seuil(len(noms))
    for nom in noms[:n_seuil - 1]:
        lire_point(jeu, nom, texte=numero_texte("lettre_a"))
    jeu.attendre(60)
    aller_au_jardin(jeu)
    v.verifier(f"{n_seuil - 1} lectures : pas de fin (drapeau baisse) et pas d'etoile", (leve(jeu, "DR_ELEVE_AVENTURE_FINIE"), etoile_est_la(jeu)),
               (False, False))
    boites = jouer_la_fin_complete(jeu, noms, n_seuil)
    v.verifier(f"la {n_seuil}e lecture : la fin s'est jouee (plus de boites que le seul point de 3 boites)", boites > 3, True)
    v.verifier("apres le tresor : on est dans BOURG-16, en exploration", (jeu.lire("wEcranNum"), jeu.lire("hEtat")), (E_JARDIN, ETAT["ETAT_EXPLORATION"]))
    v.verifier("... sur la case prevue, devant l'etoile", case_des_pieds(jeu), (ARR["ETOILE_ARR_COL"], ARR["ETOILE_ARR_LIGNE"]))
    v.verifier("... regard vers le bas, vers l'etoile", jeu.lire("hDirection"), DIR_BAS)
    v.verifier("... le drapeau « aventure finie » est leve", leve(jeu, "DR_ELEVE_AVENTURE_FINIE"), True)
    v.verifier("... l'etoile est la, juste sous Timothee", [p for p in presents(jeu) if p[0] == P_ETOILE],
               [(P_ETOILE, ARR["ETOILE_ARR_COL"], ARR["ETOILE_ARR_LIGNE"] + 1)])
    v.verifier("... la musique du tresor est arretee et rien d'autre ne se joue (pas de boite)", jeu.lire("hBoite"), 0)
    capture(jeu, "apres-la-fin")
    jeu.fin()


# ------------------------------------------------------------------ 3. le rejeu
def test_a_sur_l_etoile_rejoue_toute_la_fin_trois_fois(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    n_seuil = seuil(len(noms))
    for nom in noms[:n_seuil - 1]:
        lire_point(jeu, nom, texte=numero_texte("lettre_a"))
    premiere = jouer_la_fin_complete(jeu, noms, n_seuil)
    attendu = sum(boites_du_texte(t) for t in ("fin_douce", "lettre_a", "lettre_b"))
    v.verifier("la 1re fois la scene montre au moins les boites de la fin douce et de la lettre (lues dans donnees/textes) plus celles du point",
               premiere >= attendu + 3, True)
    compte = tl.compter(jeu)
    pris = []
    for k in range(3):
        n = rejouer_depuis_l_etoile(jeu)
        pris.append(n)
        v.verifier(f"rejeu {k + 1} : on revient en exploration dans BOURG-16, devant l'etoile, regard vers le bas",
                   (jeu.lire("hEtat"), jeu.lire("wEcranNum"), case_des_pieds(jeu), jeu.lire("hDirection")),
                   (ETAT["ETAT_EXPLORATION"], E_JARDIN, (ARR["ETOILE_ARR_COL"], ARR["ETOILE_ARR_LIGNE"]), DIR_BAS))
        v.verifier(f"rejeu {k + 1} : l'etoile est toujours la", etoile_est_la(jeu), True)
        if k == 0:
            capture(jeu, "apres-un-rejeu")
    v.verifier("chaque rejeu montre la meme scene que les autres (le meme nombre de boites vues)", len(set(pris)), 1)
    v.verifier("... et au moins les boites de la fin douce, de lettre_a et de lettre_b (comptees dans donnees/textes ; le compteur d'attente "
               "en voit parfois une de plus entre deux boites : mesure 12 ou 13 pour 10)", pris[0] >= attendu, True)
    v.verifier("rejouer ne change pas le compte des lectures et ne relance pas la fin (le drapeau reste leve, la lettre est reprise a zero)",
               (tl.compter(jeu), leve(jeu, "DR_ELEVE_AVENTURE_FINIE"), jeu.lire("wLettrePart")), (compte, True, 0))
    jeu.fin()


# ------------------------------------------------------------------ 4. l'extinction
def test_apres_extinction_l_etoile_est_toujours_la(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    n_seuil = seuil(len(noms))
    for nom in noms[:n_seuil - 1]:
        lire_point(jeu, nom, texte=numero_texte("lettre_a"))
    jouer_la_fin_complete(jeu, noms, n_seuil)
    jeu.attendre(120)
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("apres l'extinction : le drapeau « aventure finie » est leve, Timothee est le heros joue",
               (leve(jeu2, "DR_ELEVE_AVENTURE_FINIE"), jeu2.lire("wHerosJoue")), (True, tl.HEROS_ELEVE))
    aller_au_jardin(jeu2)
    v.verifier("... l'etoile est dans BOURG-16", etoile_est_la(jeu2), True)
    rejouer_depuis_l_etoile(jeu2)
    v.verifier("... et A dessus rejoue la fin : retour devant l'etoile", (case_des_pieds(jeu2), etoile_est_la(jeu2)),
               ((ARR["ETOILE_ARR_COL"], ARR["ETOILE_ARR_LIGNE"]), True))
    jeu2.fin()
