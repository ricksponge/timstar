"""T104 (GitHub #231) : la fin du jeu devient FIABLE. Trois defauts mesures par le verificateur (T103) :
  1. Start sur l'ecran du tresor le fermait SANS transporter Timothee dans BOURG-16 ;
  2. eteindre pendant la fin (la lettre, le tresor) laissait Timothee la ou il avait lu son 36e point, la fin consommee, sans etoile ;
  3. B (ou A) en rafale sautait toutes les pages de la fin en ~100 images, et un A en rafale relancait l'etoile en boucle.

Rien du jeu n'est recopie : etats (src/materiel.inc), delais (FIN_GARDE_xxx, src/dialogue.asm), case d'arrivee (ETOILE_ARR_COL / ETOILE_ARR_LIGNE,
src/carnet/page6.asm), ecrans et personnages (build/donnees/ecrans.inc), drapeaux (build/donnees). On attend des ETATS, avec des limites en images.
Les scenes viennent de test_lecture_compteur.py (T102) et test_etoile.py (T103).
"""
import os

from outils import Jeu, RACINE, lire_constantes
from test_textes import DLG_ATTENTE
import test_etoile as te
import test_lecture_compteur as tl
import test_tresor as tt
from test_carnet import ouvrir
from test_carnet_personnages import toucher, HEROS
from test_lecture_compteur import (ETAT, P6, SRC, drapeaux_de_lecture, jouer_la_fin, lancer_script, leve, lire_point, nouveau_jeu,
                                   numero_texte, script_lire, seuil)

GARDES = lire_constantes(os.path.join(SRC, "dialogue.asm"), r"FIN_GARDE_PAGE|FIN_GARDE_ARRIVEE|FIN_GARDE_ECRIT")
PAGE, ARRIVEE, ECRIT = GARDES["FIN_GARDE_PAGE"], GARDES["FIN_GARDE_ARRIVEE"], GARDES["FIN_GARDE_ECRIT"]
DLG = (ETAT["ETAT_SCRIPT"], ETAT["ETAT_DIALOGUE"])
E_JARDIN = te.E_JARDIN
ARR = te.ARR


def vers_la_36e():
    """Un jeu ou 35 points sont lus. Rend (jeu, noms, rang du 36e)."""
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    n = seuil(len(noms))
    for nom in noms[:n - 1]:
        lire_point(jeu, nom, texte=numero_texte("lettre_a"))
    jeu.attendre(60)
    return jeu, noms, n


def lire_le_36e(jeu, noms, n):
    lancer_script(jeu, script_lire(numero_texte("lettre_a"), noms[n - 1]))


def tresor_ouvert(jeu):
    return jeu.lire("hEtat") == ETAT["ETAT_CARNET"] and jeu.lire("wP6Mode") == P6["P6_TRESOR"]


def jusqu_au_tresor(jeu):
    """La fin se joue (A patient) jusqu'a l'ecran du tresor ouvert."""
    jouer_la_fin(jeu)
    assert tresor_ouvert(jeu), "le tresor n'est pas ouvert"


def attendre_jardin(jeu, limite=600):
    for _ in range(limite):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"] and jeu.lire("wEcranNum") == E_JARDIN:
            jeu.attendre(10)
            return True
        jeu.pb.tick(1)
    return False


def tape(jeu, touche, pause=4):
    """Un appui de 2 images puis `pause` images : une rafale de 10 appuis par seconde environ."""
    jeu.pb.button_press(touche)
    jeu.pb.tick(2)
    jeu.pb.button_release(touche)
    jeu.pb.tick(pause)
    return 2 + pause


def pas(jeu, touche, i):
    """Une image de rafale : la touche est enfoncee aux images 0 et 1 de chaque groupe de 6, puis relachee (10 appuis par seconde environ)."""
    if i % 6 == 0:
        jeu.pb.button_press(touche)
    elif i % 6 == 2:
        jeu.pb.button_release(touche)
    jeu.pb.tick(1)


def devant_l_etoile(jeu):
    return (jeu.lire("hEtat"), jeu.lire("wEcranNum"), te.case_des_pieds(jeu), jeu.lire("hDirection"), te.etoile_est_la(jeu))


DEVANT = (ETAT["ETAT_EXPLORATION"], E_JARDIN, (ARR["ETOILE_ARR_COL"], ARR["ETOILE_ARR_LIGNE"]), te.DIR_BAS, True)


# ------------------------------------------------------------------ defaut 1 : Start
def test_start_ferme_le_tresor_et_transporte_dans_bourg_16(v):
    jeu, noms, n = vers_la_36e()
    sombre = tt.palette7(jeu)
    lire_le_36e(jeu, noms, n)
    jusqu_au_tresor(jeu)
    v.verifier("le tresor est ouvert, la palette 7 est sombre", tt.palette7(jeu) != sombre, True)
    jeu.tenir("start", 3)               # Start n'attend jamais le delai des pages : il ferme tout de suite
    v.verifier("Start : BOURG-16 en exploration, devant l'etoile, regard vers le bas", attendre_jardin(jeu, 300), True)
    v.verifier("... (etat, ecran, case des pieds, regard, etoile presente)", devant_l_etoile(jeu), DEVANT)
    v.verifier("... le carnet est ferme et le tresor est sorti (mode, carnet)", (jeu.lire("wP6Mode"), jeu.lire("hCarnet")), (0, 0))
    v.verifier("... la palette 7 est remise", tt.palette7(jeu), sombre)
    v.verifier("... le drapeau « aventure finie » est leve (la fin ne se rejoue pas toute seule)", leve(jeu, "DR_ELEVE_AVENTURE_FINIE"), True)
    jeu.fin()


def test_select_ne_fait_rien_dans_le_tresor(v):
    jeu, noms, n = vers_la_36e()
    lire_le_36e(jeu, noms, n)
    jusqu_au_tresor(jeu)
    jeu.attendre(PAGE + 5)
    jeu.tenir("select", 3)
    jeu.attendre(20)
    v.verifier("Select : le tresor est toujours ouvert, a la meme page", (tresor_ouvert(jeu), jeu.lire("wP6Boite")), (True, 0))
    jeu.fin()


def test_start_du_tresor_ouvert_par_le_menu_ferme_sans_transport(v):
    """Le tresor relu par le menu du carnet (wP6Direct = 0) : Start ferme le carnet, Timothee ne bouge pas."""
    jeu = tt.demarrer()
    tt.poser(jeu, "ELEVE_AVENTURE_FINIE")
    avant = tt.palette7(jeu)
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = HEROS["HEROS_ROUXY"]
    ecran, pos = jeu.lire("wEcranNum"), jeu.position()
    ouvrir(jeu)
    toucher(jeu, "GAUCHE")
    for _ in range(3):
        toucher(jeu, "BAS")
    toucher(jeu, "A")
    v.verifier("le tresor est ouvert par le menu (mode tresor, pas lance par la fin)", (jeu.lire("wP6Mode"), jeu.lire("wP6Direct")), (P6["P6_TRESOR"], 0))
    jeu.tenir("start", 3)
    jeu.attendre(60)
    v.verifier("Start : exploration, carnet ferme, mode remis", (jeu.lire("hEtat"), jeu.lire("hCarnet"), jeu.lire("wP6Mode")), (ETAT["ETAT_EXPLORATION"], 0, 0))
    v.verifier("... meme ecran, meme place (aucun transport)", (jeu.lire("wEcranNum"), jeu.position()), (ecran, pos))
    v.verifier("... la palette 7 est remise", tt.palette7(jeu), avant)
    jeu.fin()


# ------------------------------------------------------------------ defaut 2 : eteindre pendant la fin
def test_eteindre_pendant_le_tresor_rallume_dans_bourg_16_avec_l_etoile(v):
    jeu, noms, n = vers_la_36e()
    ecran0, pos0 = jeu.lire("wEcranNum"), jeu.position()
    lire_le_36e(jeu, noms, n)
    jusqu_au_tresor(jeu)
    jeu.attendre(PAGE + 5)
    v.verifier("pendant le tresor : le jeu n'a pas bouge (meme ecran, meme place : la sauvegarde ne deplace rien)",
               (jeu.lire("wEcranNum"), jeu.position()), (ecran0, pos0))
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("rallumage : 36 lus, l'aventure est finie", (tl.compter(jeu2)[0], leve(jeu2, "DR_ELEVE_AVENTURE_FINIE")), (n, True))
    v.verifier("... on est dans BOURG-16, devant l'etoile, regard vers le bas", devant_l_etoile(jeu2), DEVANT)
    # la fin ne se rejoue pas toute seule, mais l'etoile la rejoue
    te.rejouer_depuis_l_etoile(jeu2)
    v.verifier("... et A sur l'etoile rejoue la fin, puis on revient devant elle", devant_l_etoile(jeu2), DEVANT)
    jeu2.fin()


def test_eteindre_pendant_la_lettre_la_fin_se_rejoue_entierement_puis_bourg_16(v):
    jeu, noms, n = vers_la_36e()
    lire_le_36e(jeu, noms, n)
    for _ in range(4000):               # la 1re boite de la lettre est a l'ecran (lettre_a montree)
        if jeu.lire("wLettrePart") == 1 and jeu.lire("wDlgPhase") == DLG_ATTENTE:
            break
        if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1 and jeu.lire("hEtat") in DLG:
            jeu.tenir("a", 2)
        else:
            jeu.pb.tick(1)
    v.verifier("on eteint pendant la lettre (la fin n'est pas gagnee)", (jeu.lire("wLettrePart"), leve(jeu, "DR_ELEVE_AVENTURE_FINIE")), (1, False))
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("rallumage : 36 lus, la fin n'est PAS consommee", (tl.compter(jeu2)[0], leve(jeu2, "DR_ELEVE_AVENTURE_FINIE")), (n, False))
    # le premier script qui finit rejoue la fin, ENTIEREMENT : fin douce, lettre, tresor, puis BOURG-16
    lancer_script(jeu2, script_lire(numero_texte("lettre_a"), noms[0]))
    vus, boites = jouer_la_fin(jeu2)
    v.verifier("la fin se rejoue : on arrive a l'ecran du tresor, apres plus de boites que le seul point", boites > 3 + 2, True)
    v.verifier("... on ferme le tresor et on arrive dans BOURG-16", te.fermer_le_tresor_et_attendre_le_jardin(jeu2), True)
    v.verifier("... devant l'etoile, drapeau leve", (devant_l_etoile(jeu2), leve(jeu2, "DR_ELEVE_AVENTURE_FINIE")), (DEVANT, True))
    jeu2.fin()


# ------------------------------------------------------------------ defaut 3 : rafales
def test_b_en_rafale_ne_saute_aucune_page_avant_le_delai(v):
    jeu, noms, n = vers_la_36e()
    lire_le_36e(jeu, noms, n)
    # le 36e point (3 boites, avant la fin) se lit avec A, patiemment ; la fin commence quand wFinGarde se leve
    for _ in range(3000):
        if jeu.lire("wFinGarde") and jeu.lire("hEtat") in DLG:
            break
        if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1 and jeu.lire("hEtat") in DLG:
            jeu.tenir("a", 2)
        else:
            jeu.pb.tick(1)
    v.verifier("la fin commence : la 1re page de la fin est gardee (wFinGarde leve)", jeu.lire("wFinGarde") != 0, True)
    # a partir d'ici B en rafale (un appui toutes les 6 images), jusqu'au jardin. On note la duree de chaque texte (de son apparition a sa fermeture)
    images = 0
    durees = []
    debut = None
    t_tresor = t_ferme = None
    for i in range(6000):
        pas(jeu, "b", i)
        images += 1
        e = jeu.lire("hEtat")
        dans = e in DLG and jeu.lire("hBoite") == 1
        if dans and debut is None:
            debut = images
        if not dans and debut is not None:
            durees.append(images - debut)
            debut = None
        if tresor_ouvert(jeu) and t_tresor is None:
            t_tresor = images
        if t_tresor is not None and t_ferme is None and e != ETAT["ETAT_CARNET"]:
            t_ferme = images
        if e == ETAT["ETAT_EXPLORATION"] and jeu.lire("wEcranNum") == E_JARDIN and t_ferme is not None:
            break
    # (la 1re duree est deja commencee quand on arrive : la fin douce ; les suivantes : lettre_a, lettre_b)
    v.verifier(f"chaque texte de la fin dure au moins {PAGE} images (B en rafale ne le ferme pas avant le delai) : durees mesurees", min(durees) >= PAGE,
               True)
    v.verifier("au moins trois textes (fin douce, lettre_a, lettre_b) ont ete traverses", len(durees) >= 3, True)
    v.verifier(f"le tresor reste ouvert au moins {PAGE} images (B sur la 1re page ne le ferme pas avant)", t_ferme is not None and t_ferme - t_tresor >= PAGE, True)
    v.verifier("... puis B le ferme : BOURG-16, devant l'etoile", attendre_jardin(jeu, 300) and devant_l_etoile(jeu) == DEVANT, True)
    jeu.fin()


def test_a_en_rafale_chaque_page_attend_et_la_fin_n_est_jouee_qu_une_fois(v):
    jeu, noms, n = vers_la_36e()
    lire_le_36e(jeu, noms, n)
    images = 0
    ouvertures = 0
    ouvert = False
    attentes = []                       # images d'une page de la fin en attente, avec A en rafale
    pleine = None
    t_jardin = None
    for i in range(9000):
        pas(jeu, "a", i)
        images += 1
        att = jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1 and jeu.lire("hEtat") in DLG
        if att and pleine is None and jeu.lire("wFinGarde") != 0:
            pleine = images
        if not att and pleine is not None:
            attentes.append(images - pleine)
            pleine = None
        t = tresor_ouvert(jeu)
        if t and not ouvert:
            ouvertures += 1
        ouvert = t
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"] and jeu.lire("wEcranNum") == E_JARDIN:
            t_jardin = images
            break
    v.verifier("A en rafale : on arrive dans BOURG-16", t_jardin is not None, True)
    v.verifier(f"chaque page de la fin est restee au moins {PAGE} images apres s'etre remplie (A en rafale) : mesure", min(attentes) >= PAGE, True)
    # la rafale continue 800 images de plus devant l'etoile : A ne la rejoue pas (le compte recommence a chaque appui)
    scenes = 0
    dedans = False
    for i in range(i + 1, i + 1 + 800):
        pas(jeu, "a", i)
        d = jeu.lire("hEtat") in DLG or jeu.lire("hEtat") == ETAT["ETAT_CARNET"]
        if d and not dedans:
            scenes += 1
        dedans = d
    v.verifier("A en rafale 800 images devant l'etoile : aucune scene ne demarre", scenes, 0)
    v.verifier("le tresor s'est ouvert une seule fois", ouvertures, 1)
    jeu.fin()


def test_a_maintenu_devant_l_etoile_ne_rejoue_pas_il_faut_relacher_puis_appuyer(v):
    jeu, noms, n = vers_la_36e()
    lire_le_36e(jeu, noms, n)
    jusqu_au_tresor(jeu)
    te.fermer_le_tresor_et_attendre_le_jardin(jeu)         # (le delai d'arrivee est passe)
    v.verifier("on est devant l'etoile", devant_l_etoile(jeu), DEVANT)
    jeu.tenir("a", 2)                                       # l'etoile rejoue la fin
    jouer_la_fin(jeu, limite=4000)
    derniere = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"TRESOR_BOITES")["TRESOR_BOITES"] - 1
    for _ in range(3000):                                   # les pages du tresor, avec des appuis patients, jusqu'a la derniere
        if tresor_ouvert(jeu) and jeu.lire("wP6Boite") == derniere and jeu.lire("wFinGarde") == 0:
            break
        if tresor_ouvert(jeu) and jeu.lire("wFinGarde") == 0:
            jeu.tenir("a", 2)
        else:
            jeu.pb.tick(1)
    v.verifier("derniere page du tresor, lisible", (tresor_ouvert(jeu), jeu.lire("wP6Boite")), (True, derniere))
    jeu.pb.button_press("a")                                # A ferme le tresor... et on ne lache plus A
    v.verifier("on arrive devant l'etoile, A toujours tenu", attendre_jardin(jeu, 600), True)
    scenes = 0
    dedans = False
    for _ in range(1500):
        jeu.pb.tick(1)
        d = jeu.lire("hEtat") in DLG or jeu.lire("hEtat") == ETAT["ETAT_CARNET"]
        if d and not dedans:
            scenes += 1
        dedans = d
    v.verifier("A tenu 1500 images devant l'etoile : la fin ne se relance pas", scenes, 0)
    jeu.pb.button_release("a")
    jeu.attendre(ARRIVEE + 10)
    jeu.tenir("a", 2)
    jeu.attendre(30)
    v.verifier("on relache, on appuie : la scene demarre", jeu.lire("hEtat") in DLG, True)
    jeu.fin()


def test_la_fin_ne_se_joue_qu_une_fois_dans_une_partie_normale(v):
    jeu, noms, n = vers_la_36e()
    lire_le_36e(jeu, noms, n)
    jusqu_au_tresor(jeu)
    v.verifier("la fin est jouee (le tresor s'ouvre)", tresor_ouvert(jeu), True)
    te.fermer_le_tresor_et_attendre_le_jardin(jeu)
    jeu.attendre(60)
    for nom in noms[n:n + 2]:
        lancer_script(jeu, script_lire(numero_texte("lettre_a"), nom))
        etats = set()
        for _ in range(900):
            e = jeu.lire("hEtat")
            etats.add(e)
            if e == ETAT["ETAT_EXPLORATION"]:
                break
            if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1:
                jeu.tenir("a", 2)
            else:
                jeu.pb.tick(1)
        jeu.attendre(60)
        v.verifier(f"{nom} lu apres la fin : ni carnet ni tresor ne s'ouvrent", ETAT["ETAT_CARNET"] in etats, False)
    jeu.fin()


# ------------------------------------------------------------------ « ne pas ralentir le reste du jeu »
def test_les_dialogues_normaux_ne_sont_pas_retardes(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    lancer_script(jeu, script_lire(numero_texte("lettre_a"), noms[0]))
    images = 0
    garde = set()
    for _ in range(900):
        garde.add(jeu.lire("wFinGarde"))
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1:
            jeu.tenir("a", 2)
            images += 4
        else:
            jeu.pb.tick(1)
            images += 1
    v.verifier("un point ordinaire (3 boites) : wFinGarde reste a 0 d'un bout a l'autre", garde, {0})
    # mesure : 242 images avant T104 comme apres (la duree vient de l'ecriture des lettres, pas d'un delai ; un delai de PAGE x 3 la porterait a plus de 420)
    v.verifier("... et il se lit en moins de 300 images (aucun delai ajoute : 242 mesure avant et apres T104)", images < 300, True)
    jeu.fin()
