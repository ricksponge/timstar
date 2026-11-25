"""T42 : la page « Episodes » du carnet (src/carnet/page5.asm) et le lancement de « Rejouer » (src/rejouer.asm, T37).

On verifie : la liste montre les episodes de l'aventure du personnage joue (titre et avancement : fini, en cours, pas encore ;
jamais de chiffre ni de note) ; seuls les episodes FINIS recoivent le curseur et A les ouvre (rien d'autre n'est propose) ;
le choix propose l'episode entier puis chacune de ses missions, dans l'ordre ; A lance le rejeu (le carnet se ferme, le jeu
part en transition, wRejouerMission / wRejouerEpisode disent quoi) ; un rejeu refuse (une mission pas finie) laisse le carnet
ouvert avec un message ; pendant une mission la page est inerte et le dit ; B revient (choix) ou ferme (liste) ; gauche et
droite tournent toujours ; une liste de 32 episodes defile. Captures dans docs/captures/T42-*.png.

Les touches sont de VRAIES pressions. Aucun numero du jeu n'est recopie : etats, touches, heros, rangs, drapeaux et
numeros de page sont lus a la source (lire_constantes) ; les titres sont lus dans donnees/.
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes
from test_carnet import (CODES, FENETRE, NUMEROS_DE_PAGE, ouvrir, rangee, copier_capture, poser_mission, AUCUNE)
from test_carnet_personnages import toucher, appeler
import test_episodes as te
import test_rejouer as tr

sys.path.insert(0, os.path.join(RACINE, "tools"))

SRC = os.path.join(RACINE, "src")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_CARNET, ETAT_TRANSITION, ETAT_EXPLORATION = ETATS["ETAT_CARNET"], ETATS["ETAT_TRANSITION"], ETATS["ETAT_EXPLORATION"]
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
SYM = lire_constantes(os.path.join(RACINE, "build", "donnees", "police.inc"), r"SYMBOLE_[A-Z_]+")
P5 = lire_constantes(os.path.join(SRC, "carnet", "page5.asm"), r"P5_[A-Z0-9_]+")
PAGE = NUMEROS_DE_PAGE["CARNET_PAGE_EPISODES"]
EP_RANGS = te.EPISODE_RANGS_MAX
M1, M2 = te.M1, te.M2                       # les deux missions de l'episode d'essai, dans l'ordre
RANGEE_0 = P5["P5_RANGEE_0"]
TITRE_MAX = P5["P5_TITRE_MAX"]
MODE_CHOIX = P5["P5_CHOIX"]
BANQUE_CARNET = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_CARNET")["BANQUE_CARNET"]


def titres_du_heros(nom):
    """[(rang, premiere ligne du titre)] des episodes de ce personnage, par rang croissant (lus dans donnees/)."""
    return sorted((e.rang, e.titre.split("|")[0].strip()) for e in te.TOUS if e.heros == nom)


GENDARME = titres_du_heros("gendarme")
RANG_ESSAI = te.ESSAI.rang


def titre_mission(numero):
    return [m.titre for m in te.MISSIONS if m.numero == numero][0]


def pose(jeu, nom, valeur, index=0):
    jeu.pb.memory[jeu.adresse(nom) + index] = valeur


def jeu_page(fini=(RANG_ESSAI,), heros="HEROS_GENDARME", missions_finies=(M1, M2), en_cours=None):
    """Un jeu ou ces rangs sont finis, ces missions aussi, et le carnet est ouvert sur la page Episodes."""
    jeu = Jeu()
    jeu.attendre(200)
    pose(jeu, "wHerosJoue", HEROS[heros])
    for r in fini:
        pose(jeu, "wEpisodesTermines", jeu.pb.memory[jeu.adresse("wEpisodesTermines") + (r - 1) // 8] | (1 << ((r - 1) % 8)),
             (r - 1) // 8)
    for m in missions_finies:
        pose(jeu, "wMissionEtapes", te.MISSION_FINIE, m)
        pose(jeu, "wMissionNiveaux", 3, m)
    if en_cours is not None:
        pose(jeu, "wEpisodeEnCours", en_cours)
    ouvrir(jeu)
    for _ in range(PAGE):
        jeu.tenir("right", 3)
        jeu.attendre(40)
    return jeu


def ligne(jeu, r):
    return rangee(jeu, r)


def case(jeu, r, col):
    return jeu.pb.memory[FENETRE + r * 32 + col]


def rang_de(jeu, rang_episode):
    """La rangee de la fenetre ou est le N-ieme episode (0, 1, ...) de la liste, sans defilement."""
    return RANGEE_0 + rang_episode


def curseur(jeu):
    return [r for r in range(1, 17) if case(jeu, r, 1) == SYM["SYMBOLE_CHOIX"]]


def titre_ligne(jeu, r):
    return rangee(jeu, r)[4:19].rstrip()


def ouvert(jeu):
    return jeu.lire("hCarnet") == 1


def appeler_corps(jeu, nom, **regs):
    """Appelle une routine du corps de la page (banque BANQUE_CARNET) : on rend cette banque visible le temps de l'appel."""
    ancienne = jeu.lire("hBanque")
    jeu.pb.memory[0x2000] = BANQUE_CARNET
    try:
        return appeler(jeu, nom, **regs)
    finally:
        jeu.pb.memory[0x2000] = ancienne


def attendre_etat(jeu, etat, limite=200):
    for _ in range(limite):
        if jeu.lire("hEtat") == etat:
            return
        jeu.pb.tick(1)
    raise AssertionError(f"hEtat vaut {jeu.lire('hEtat')} apres {limite} images, on attendait {etat}")


# ------------------------------------------------------------------ la liste
def test_la_liste_montre_les_episodes_du_heros_et_leur_avancement(v):
    jeu = jeu_page()
    v.verifier("le titre de la page", rangee(jeu, 0)[1:19].rstrip("#").strip(), "Épisodes")
    attendu = [t[:TITRE_MAX] for _, t in GENDARME]
    obtenu = [titre_ligne(jeu, RANGEE_0 + i) for i in range(len(attendu))]
    v.verifier("un episode par rangee, du rang 1 au dernier, avec son titre", obtenu, attendu)
    v.verifier("la rangee d'apres est vide", titre_ligne(jeu, RANGEE_0 + len(attendu)), "")
    # l'avancement : seul l'episode d'essai (le dernier) est fini
    symboles = [case(jeu, RANGEE_0 + i, 2) for i in range(len(attendu))]
    v.verifier("fini = coche, pas encore = case vide",
               symboles, [SYM["SYMBOLE_PICT_CASE"]] * (len(attendu) - 1) + [SYM["SYMBOLE_COCHE"]])
    v.verifier("le curseur est sur l'episode fini", curseur(jeu), [RANGEE_0 + len(attendu) - 1])
    # ni note ni appreciation : aucun chiffre dans la page (hors le « n/6 » du bas)
    chiffres = [r for r in range(1, 17) if any(chr(c) in "0123456789" for c in
                                               [jeu.pb.memory[FENETRE + r * 32 + k] for k in range(1, 19)])]
    v.verifier("aucun chiffre (ni note, ni appreciation) dans la page", chiffres, [])
    copier_capture(jeu, "T42-liste")


def test_un_episode_en_cours_a_son_signe(v):
    jeu = jeu_page(fini=(), en_cours=te.EP_ESSAI)
    n = len(GENDARME)
    v.verifier("en cours : la fleche sur l'episode d'essai",
               case(jeu, RANGEE_0 + n - 1, 2), SYM["SYMBOLE_SUITE"])
    v.verifier("un episode en cours n'est pas rejouable : pas de curseur", curseur(jeu), [])


def test_rien_n_est_propose_quand_aucun_episode_n_est_fini(v):
    jeu = jeu_page(fini=())
    v.verifier("aucun curseur", curseur(jeu), [])
    v.verifier("le texte le dit", rangee(jeu, P5["P5_RANGEE_AIDE"])[1:18].rstrip(), "Rien à rejouer.")
    toucher(jeu, "A")
    toucher(jeu, "BAS")
    v.verifier("A et bas ne font rien : toujours la liste", (jeu.lire("wP5Mode"), ouvert(jeu), jeu.lire("hEtat")), (0, True, ETAT_CARNET))
    v.verifier("rien n'a ete lance", jeu.lire("wRejouerMission"), AUCUNE)


def test_les_autres_aventures_ont_leur_liste(v):
    jeu = jeu_page(heros="HEROS_ELEVE", fini=(), missions_finies=())
    attendu = [t[:TITRE_MAX] for _, t in titres_du_heros("eleve")]
    v.verifier("les episodes de l'eleve, pas ceux du gendarme", [titre_ligne(jeu, RANGEE_0 + i) for i in range(len(attendu))], attendu)
    jeu2 = jeu_page(heros="HEROS_ELEVE", fini=(1,), missions_finies=())
    v.verifier("l'episode 1 de l'eleve fini : coche, curseur", (case(jeu2, RANGEE_0, 2), curseur(jeu2)),
               (SYM["SYMBOLE_COCHE"], [RANGEE_0]))


# ------------------------------------------------------------------ le choix
def test_le_choix_propose_l_episode_entier_puis_chaque_mission(v):
    jeu = jeu_page()
    toucher(jeu, "A")
    v.verifier("on est au choix", jeu.lire("wP5Mode"), MODE_CHOIX)
    v.verifier("le titre de l'episode", rangee(jeu, 2)[2:19].rstrip(), GENDARME[-1][1][:TITRE_MAX])
    v.verifier("l'episode entier", rangee(jeu, 4)[3:19].rstrip(), "Tout l'épisode")
    v.verifier("la premiere mission de la liste", rangee(jeu, 5)[3:19].rstrip(), titre_mission(M1)[:16])
    v.verifier("la seconde", rangee(jeu, 6)[3:19].rstrip(), titre_mission(M2)[:16])
    v.verifier("le curseur est sur l'episode entier", curseur(jeu), [4])
    copier_capture(jeu, "T42-choix")
    toucher(jeu, "BAS")
    v.verifier("bas : la premiere mission", curseur(jeu), [5])
    toucher(jeu, "BAS")
    toucher(jeu, "BAS")
    v.verifier("bas encore : on boucle sur l'episode entier", curseur(jeu), [4])
    toucher(jeu, "HAUT")
    v.verifier("haut : on boucle sur la derniere mission", curseur(jeu), [6])


def test_b_revient_du_choix_puis_ferme(v):
    jeu = jeu_page()
    toucher(jeu, "A")
    toucher(jeu, "B")
    v.verifier("B au choix : la liste, carnet ouvert", (jeu.lire("wP5Mode"), ouvert(jeu)), (0, True))
    v.verifier("... avec son curseur", curseur(jeu), [RANGEE_0 + len(GENDARME) - 1])
    toucher(jeu, "B")
    v.verifier("B a la liste : le carnet se ferme", ouvert(jeu), False)


def test_gauche_et_droite_tournent_et_la_page_repart_en_liste(v):
    jeu = jeu_page()
    toucher(jeu, "A")
    toucher(jeu, "DROITE")
    jeu.attendre(40)
    v.verifier("droite au choix : la page d'apres", jeu.lire("wCarnetPage"), (PAGE + 1) % len(NUMEROS_DE_PAGE))
    toucher(jeu, "GAUCHE")
    jeu.attendre(40)
    v.verifier("gauche : de retour a la page Episodes, en liste", (jeu.lire("wCarnetPage"), jeu.lire("wP5Mode")), (PAGE, 0))
    toucher(jeu, "GAUCHE")
    jeu.attendre(40)
    v.verifier("gauche a la liste : la page d'avant", jeu.lire("wCarnetPage"), PAGE - 1)


# ------------------------------------------------------------------ rejouer
def test_a_sur_une_mission_lance_le_rejeu(v):
    jeu = jeu_page()
    toucher(jeu, "A")
    toucher(jeu, "BAS")
    toucher(jeu, "BAS")
    v.verifier("le curseur est sur la seconde mission", curseur(jeu), [6])
    jeu.tenir("a", 2)
    attendre_etat(jeu, ETAT_TRANSITION)
    v.verifier("le carnet est ferme", ouvert(jeu), False)
    v.verifier("la mission rejouee est la seconde de l'episode", jeu.lire("wRejouerMission"), M2)
    v.verifier("... seule (pas d'episode entier)", jeu.lire("wRejouerEpisode"), te.EPISODE_AUCUN)
    tr.attendre_exploration(jeu)
    v.verifier("le jeu est revenu a l'exploration, carnet ferme", (ouvert(jeu), jeu.lire("wRejouerMission")), (False, M2))


def test_a_sur_l_episode_entier_lance_le_rejeu_de_l_episode(v):
    jeu = jeu_page()
    toucher(jeu, "A")
    jeu.tenir("a", 2)
    attendre_etat(jeu, ETAT_TRANSITION)
    v.verifier("le carnet est ferme", ouvert(jeu), False)
    v.verifier("l'episode rejoue est celui d'essai, on commence par sa premiere mission",
               (jeu.lire("wRejouerEpisode"), jeu.lire("wRejouerMission")), (te.EP_ESSAI, M1))
    jeu.attendre(30)
    v.verifier("(la page repart de zero pour la prochaine fois)", jeu.lire("wP5Mode"), 0)


def test_un_rejeu_refuse_laisse_le_carnet_ouvert_avec_un_message(v):
    # l'episode est fini mais la seconde mission ne l'est pas : T37 refuse cette mission, rien ne bouge
    jeu = jeu_page(missions_finies=(M1,))
    toucher(jeu, "A")
    toucher(jeu, "BAS")
    toucher(jeu, "BAS")
    v.verifier("le curseur est sur la mission pas finie", curseur(jeu), [6])
    jeu.tenir("a", 2)
    jeu.attendre(12)
    v.verifier("le carnet est reste ouvert", (ouvert(jeu), jeu.lire("hEtat")), (True, ETAT_CARNET))
    v.verifier("rien n'est lance", (jeu.lire("wRejouerMission"), jeu.lire("wRejouerEpisode")), (AUCUNE, te.EPISODE_AUCUN))
    v.verifier("le message", rangee(jeu, P5["P5_RANGEE_MSG"])[1:19].rstrip(), "Rejeu impossible.")
    v.verifier("on est toujours au choix", jeu.lire("wP5Mode"), MODE_CHOIX)
    toucher(jeu, "BAS")
    v.verifier("le message disparait quand on bouge", rangee(jeu, P5["P5_RANGEE_MSG"])[1:19].rstrip(), "")


# ------------------------------------------------------------------ pendant une mission
def test_pendant_une_mission_la_page_est_inerte(v):
    jeu = jeu_page()
    poser_mission(jeu, M1, 1, 0)
    jeu.tenir("b", 2)           # (on ferme, puis on rouvre : la page se recompose avec la mission en cours)
    jeu.attendre(10)
    v.verifier("B ferme", ouvert(jeu), False)
    ouvrir(jeu)
    for _ in range(PAGE):
        jeu.tenir("right", 3)
        jeu.attendre(40)
    v.verifier("la page le dit", rangee(jeu, P5["P5_RANGEE_AIDE"])[1:19].rstrip(), "Mission en cours.")
    v.verifier("pas de curseur, pas de « A Rejouer »", (curseur(jeu), "Rejouer" in rangee(jeu, P5["P5_RANGEE_AIDE"])), ([], False))
    attendu = [t[:TITRE_MAX] for _, t in GENDARME]
    v.verifier("la liste reste lisible", [titre_ligne(jeu, RANGEE_0 + i) for i in range(len(attendu))], attendu)
    for nom in ("A", "BAS", "HAUT", "A"):
        toucher(jeu, nom)
    v.verifier("A, haut et bas ne font rien", (jeu.lire("wP5Mode"), ouvert(jeu), jeu.lire("hEtat"), jeu.lire("wMissionEnCours"),
                                              jeu.lire("wRejouerMission")), (0, True, ETAT_CARNET, M1, AUCUNE))
    copier_capture(jeu, "T42-mission")
    toucher(jeu, "DROITE")
    jeu.attendre(40)
    v.verifier("droite tourne toujours", jeu.lire("wCarnetPage"), PAGE + 1)
    toucher(jeu, "GAUCHE")
    jeu.attendre(40)
    toucher(jeu, "B")
    v.verifier("B ferme toujours", ouvert(jeu), False)


# ------------------------------------------------------------------ plusieurs episodes, defilement
def test_une_liste_de_trente_deux_episodes_defile(v):
    """La table prevoit 32 episodes par aventure, le jalon 2 en a 6 au plus : on fabrique une liste de 32 episodes finis en memoire
    (wP5Nb, wP5Etat) et on appelle P5Ajuster et P5Deplacer a la main. La fenetre doit suivre le curseur, qui boucle."""
    nb = len(titres_du_heros("eleve"))
    jeu = jeu_page(heros="HEROS_ELEVE", fini=tuple(range(1, nb + 1)), missions_finies=())     # jalon 6 : 7 episodes pour l'eleve (plus 6 en dur)
    v.verifier("six episodes finis, tous dans la liste, et rien de plus (T85 : l'essai de la fin est retire)", jeu.lire("wP5Nb"), nb)
    v.verifier("curseur sur le premier", curseur(jeu), [RANGEE_0])
    for k in range(1, nb):
        toucher(jeu, "BAS")
        v.verifier(f"bas {k} : le curseur descend", jeu.lire("wP5Cur"), k)
    toucher(jeu, "BAS")
    v.verifier("bas apres le dernier : on boucle", (jeu.lire("wP5Cur"), curseur(jeu)), (0, [RANGEE_0]))
    toucher(jeu, "HAUT")
    v.verifier("haut depuis le premier : le dernier", jeu.lire("wP5Cur"), nb - 1)
    # 32 episodes finis
    visibles = P5["P5_VISIBLES"]
    for i in range(EP_RANGS):
        pose(jeu, "wP5Etat", P5["P5_FINI"], i)
    pose(jeu, "wP5Nb", EP_RANGS)
    pose(jeu, "wP5Haut", 0)
    pose(jeu, "wP5Cur", 20)
    appeler_corps(jeu, "P5Ajuster")
    v.verifier("le curseur a l'index 20 : la fenetre descend pour le montrer (il est sa derniere ligne)",
               (jeu.lire("wP5Cur"), jeu.lire("wP5Haut")), (20, 20 - (visibles - 1)))
    pose(jeu, "wP5Cur", 3)
    appeler_corps(jeu, "P5Ajuster")
    v.verifier("l'index 3, au-dessus de la fenetre : elle remonte", (jeu.lire("wP5Cur"), jeu.lire("wP5Haut")), (3, 3))
    pose(jeu, "wP5Cur", EP_RANGS - 1)
    appeler_corps(jeu, "P5Deplacer", B=1)
    v.verifier("bas depuis le 32e : le premier", jeu.lire("wP5Cur"), 0)
    appeler_corps(jeu, "P5Deplacer", B=0xFF)
    v.verifier("haut depuis le premier : le 32e", jeu.lire("wP5Cur"), EP_RANGS - 1)
    pose(jeu, "wP5Etat", 0, EP_RANGS - 1)
    appeler_corps(jeu, "P5Deplacer", B=0xFF)
    v.verifier("haut depuis le premier : le 32e n'est pas fini, on saute au 31e", jeu.lire("wP5Cur"), EP_RANGS - 2)
