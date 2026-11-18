"""T46 : les trois sortes de coffres sont branchees dans le jeu.

  - mission : l'ecran de fin de mission, puis le coffre de bois, puis le script reprend (pas de second ecran de fin) ;
  - cache   : la commande de script `coffre N` ouvre le coffre bleu UNE fois pour les quatre personnages ;
  - episode : CoffreEpisode (appelee par l ecran de fin d episode, T70) donne un coffre dore et un rare ;
  - l'avance du compteur du rare : 2 pour l'eleve, pour Rouxy et au niveau 3, sinon 1.
Aucun numero du jeu n'est recopie : etats, phases, sortes, commandes et drapeaux sont lus a la source.
"""
import os

from outils import RACINE, lire_constantes, taper_si_coffre
from test_ecran import appeler
import test_coffre as tcof
import test_missions as tm
import test_scripts as ts

SRC = os.path.join(RACINE, "src")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_COFFRE, ETAT_SCRIPT, ETAT_EXPLORATION, ETAT_FIN_MISSION = (
    ETATS[n] for n in ("ETAT_COFFRE", "ETAT_SCRIPT", "ETAT_EXPLORATION", "ETAT_FIN_MISSION"))
COF = tcof.COF
ETATS_TOUS = ETATS
ECE_GARDE_CARTON = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_GARDE")["ECE_GARDE"]
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
PLAGE = lire_constantes(os.path.join(SRC, "materiel.inc"), r"PLAGE_COFFRES_[A-Z]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
RARES = tcof.COLL
LIMITE = 12 * 60        # une scene entiere tient en moins de 10 secondes


def ecrire(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def jouer_le_coffre(jeu, limite=LIMITE):
    """Le coffre est lance : tape A quand la scene l'attend (ouvrir, puis continuer) jusqu'a ce qu'elle rende la main.
    Rend l'etat ou le jeu revient."""
    appuyes = 0
    for _ in range(limite):
        if jeu.lire("hEtat") != ETAT_COFFRE:
            return jeu.lire("hEtat")
        if jeu.lire("wCoffrePhase") in (COF["COF_ATTENDRE"], COF["COF_FIN"]) and jeu.lire("wCoffreGardeA") == 0 and appuyes < 2:
            jeu.tenir("a", 2)
            appuyes += 1
            continue
        jeu.pb.tick(1)
    raise AssertionError(f"le coffre ne rend pas la main (etat {jeu.lire('hEtat')}, phase {jeu.lire('wCoffrePhase')})")


def attendre_etat(jeu, etat, limite=600):
    for i in range(limite):
        if jeu.lire("hEtat") == etat:
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"l'etat {etat} n'arrive pas (etat {jeu.lire('hEtat')})")


def test_le_coffre_de_mission_suit_l_ecran_de_fin(v):
    e = tm.essai(SC["SC_MISSION"], tm.M, SC["SC_POINTS"], 4, SC["SC_FINMISSION"], SC["SC_POINTS"], 7, SC["SC_FIN"])
    jeu = e.jeu
    assert tm.attendre_ecran(jeu, tm.FM_ATTENTE), "l'ecran de fin n'est jamais arrive a l'attente"
    v.verifier("pendant l'ecran de fin : pas de coffre encore", jeu.lire("hEtat"), ETAT_FIN_MISSION)
    jeu.attendre(30)
    jeu.tenir("a", 3)
    attendre_etat(jeu, ETAT_COFFRE, 60)
    v.verifier("A sur le bilan : le coffre prend la main", jeu.lire("hEtat"), ETAT_COFFRE)
    v.verifier("c'est le coffre de bois, avec un retour vers le script",
               (jeu.lire("wCoffreSorte"), jeu.lire("wCoffreRetour")), (tcof.COF["COFFRE_BOIS"], ETAT_SCRIPT))
    v.verifier("la commande suivante du script n'a pas encore eu lieu", jeu.lire("wPointsMission"), 4)
    for _ in range(LIMITE):
        if jeu.lire("wCoffrePhase") == COF["COF_ATTENDRE"]:
            break
        jeu.pb.tick(1)
    jeu.attendre(10)
    jeu.photo("T46-coffre-apres-mission")
    objet = jeu.lire("wCoffreObjet")
    retour = jouer_le_coffre(jeu)
    v.verifier("la scene rend la main au script", retour, ETAT_SCRIPT)
    ecran_fin_revu = False
    for _ in range(300):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            break
        if jeu.lire("hEtat") == ETAT_FIN_MISSION:
            ecran_fin_revu = True
        jeu.pb.tick(1)
    jeu.attendre(5)
    v.verifier("on revient a l'exploration, sans repasser par l'ecran de fin", (jeu.lire("hEtat"), ecran_fin_revu), (ETAT_EXPLORATION, False))
    v.verifier("le script reprend : `points 7` a eu lieu (4 + 7)", jeu.lire("wPointsMission"), 11)
    v.verifier("plus de parleur", jeu.lire("wScriptParleur"), 0xFF)
    v.verifier("l'objet montre est marque obtenu, et le coffre est compte",
               (objet != tcof.COF["COFFRE_JETON"], jeu.lire("wCollCoffres")), (True, 1))
    jeu.photo("T46-retour-exploration")
    e.fin()


def test_le_coffre_cache_s_ouvre_une_fois_pour_les_quatre(v):
    n = 3
    e = tm.essai(SC["SC_COFFRE"], n, SC["SC_POINTS"], 7, SC["SC_FIN"])
    jeu = e.jeu
    drapeau = PLAGE["PLAGE_COFFRES_DEBUT"] + n
    base = jeu.adresse("wDrapeaux")
    leve = lambda: bool(jeu.pb.memory[base + drapeau // 8] & (1 << (drapeau % 8)))
    ecrire(jeu, "wHerosJoue", HEROS["HEROS_GENDARME"])
    attendre_etat(jeu, ETAT_COFFRE, 60)
    v.verifier("le coffre cache est bleu, retour vers le script", (jeu.lire("wCoffreSorte"), jeu.lire("wCoffreRetour")),
               (COF["COFFRE_BLEU"], ETAT_SCRIPT))
    v.verifier("son drapeau est leve des l'ouverture", leve(), True)
    jouer_le_coffre(jeu)
    attendre_etat(jeu, ETAT_EXPLORATION, 300)
    jeu.attendre(5)
    v.verifier("le script reprend derriere le coffre (`points 7`)", jeu.lire("wPointsMission"), 7)
    pris = jeu.lire("wCollCoffres")
    v.verifier("le gendarme a un coffre de plus", pris, 1)
    # un autre personnage rejoue le meme script : le coffre est deja ouvert
    for h in ("HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY"):
        ecrire(jeu, "wHerosJoue", HEROS[h])
        ecrire(jeu, "wPointsMission", 0)
        ts.appuyer_a(jeu)
        jeu.attendre(40)
        v.verifier(f"{h} : le coffre est deja ouvert, la scene ne revient pas et le script continue",
                   (jeu.lire("hEtat"), jeu.lire("wPointsMission")), (ETAT_EXPLORATION, 7))
        v.verifier(f"{h} : aucun coffre compte pour lui", jeu.pb.memory[jeu.adresse("wCollCoffres") + HEROS[h]], 0)
    e.fin()


def test_un_numero_de_coffre_cache_hors_plage_ne_fait_rien(v):
    e = tm.essai(SC["SC_COFFRE"], PLAGE["PLAGE_COFFRES_NB"], SC["SC_POINTS"], 7, SC["SC_FIN"])
    jeu = e.jeu
    jeu.attendre(60)
    v.verifier("pas de coffre, le script va au bout", (jeu.lire("hEtat"), jeu.lire("wPointsMission")), (ETAT_EXPLORATION, 7))
    e.fin()


def test_le_coffre_d_episode_est_dore_et_donne_un_rare(v):
    jeu = tcof.demarrer()
    ecrire(jeu, "wHerosJoue", HEROS["HEROS_EDUCATRICE"])
    # un coffre de mission d'abord : le prochain ne serait pas forcement rare
    appeler(jeu, "CoffreEpisode", A=ETAT_EXPLORATION)
    v.verifier("la scene est lancee", jeu.lire("hEtat"), ETAT_COFFRE)
    v.verifier("coffre dore, retour demande", (jeu.lire("wCoffreSorte"), jeu.lire("wCoffreRetour")),
               (COF["COFFRE_DORE"], ETAT_EXPLORATION))
    v.verifier("l'objet tire est un rare", jeu.lire("wCollRarete"), RARES["COLL_RARE_RARE"])
    retour = jouer_le_coffre(jeu)
    v.verifier("la scene rend la main a l'etat demande", retour, ETAT_EXPLORATION)
    # un second coffre d'episode : rare lui aussi, meme quand le compteur est a zero
    appeler(jeu, "CoffreEpisode", A=ETAT_EXPLORATION)
    v.verifier("deuxieme coffre d'episode : encore un rare", jeu.lire("wCollRarete"), RARES["COLL_RARE_RARE"])
    jeu.fin()


def avance_mesuree(jeu, heros, niveau3):
    """L'avance du compteur du rare pour un coffre courant : on part d'un compteur a zero et d'un coffre deja compte
    (sinon le premier coffre est rare et remet tout a zero), on retente tant que le tirage donne un rare."""
    ecrire(jeu, "wHerosJoue", heros)
    for _ in range(40):
        ecrire(jeu, "wCollCoffres", 1, heros)
        ecrire(jeu, "wCollRetard", 0, heros)
        appeler(jeu, "CoffreOuvrir", B=0, C=COF["COFFRE_BOIS"], D=ETAT_EXPLORATION, E=1 if niveau3 else 0)
        if jeu.lire("wCollRarete") == RARES["COLL_RARE_COURANT"]:
            return jeu.pb.memory[jeu.adresse("wCollRetard") + heros]
        jeu.pb.memory[jeu.adresse("hEtat")] = ETAT_EXPLORATION
    raise AssertionError("aucun coffre courant en 40 tirages")


def test_l_avance_du_compteur_du_rare(v):
    jeu = tcof.demarrer()
    v.verifier("gendarme, niveau 1 ou 2 : 1", avance_mesuree(jeu, HEROS["HEROS_GENDARME"], False), 1)
    v.verifier("gendarme, niveau 3 : 2", avance_mesuree(jeu, HEROS["HEROS_GENDARME"], True), 2)
    v.verifier("educatrice, niveau 1 ou 2 : 1", avance_mesuree(jeu, HEROS["HEROS_EDUCATRICE"], False), 1)
    v.verifier("eleve : toujours 2", avance_mesuree(jeu, HEROS["HEROS_ELEVE"], False), 2)
    v.verifier("Rouxy : toujours 2", avance_mesuree(jeu, HEROS["HEROS_ROUXY"], False), 2)
    jeu.fin()


# ------------------------------------------------------------------ T70 : le coffre dore de fin d'episode
import test_episodes as te        # noqa: E402
import test_episode_ecrans as tee  # noqa: E402


def test_le_coffre_dore_s_ouvre_a_la_fin_d_un_episode_joue(v):
    """T70 : on JOUE un episode entier par ses scripts (carton, deux missions, `fin_episode`) et sur A de l'ecran de fin
    le coffre DORE s'ouvre, avec un rare. Echoue si la ligne de EcFermer (episode.asm) est retiree."""
    e = tm.essai(te.SC_EPISODE, te.EP_ESSAI, tm.SC_MISSION, te.M1, SC["SC_POINTS"], 4, SC["SC_FINMISSION"],
                 te.SC_EPISODE, te.EP_ESSAI, tm.SC_MISSION, te.M2, SC["SC_FINMISSION"],
                 te.SC_EPISODE, te.EP_ESSAI, te.SC_FINEPISODE, SC["SC_POINTS"], 9, SC["SC_FIN"])
    jeu = e.jeu
    tm.fermer_l_ecran(jeu)
    tm.fermer_l_ecran(jeu)
    ece = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_ATTENTE|ECE_GARDE")
    ETAT_FIN_EPISODE = ETATS_TOUS["ETAT_FIN_EPISODE"]
    for _ in range(1800):
        if jeu.lire("hEtat") == ETAT_FIN_EPISODE and jeu.lire("wEcPhase") == ece["ECE_ATTENTE"]:
            break
        taper_si_coffre(jeu)     # les coffres de bois des deux missions
        jeu.pb.tick(1)
    else:
        raise AssertionError(f"l'ecran de fin d'episode n'arrive pas a l'attente (etat {jeu.lire('hEtat')})")
    v.verifier("avant A : deux coffres de bois pris (missions)", jeu.lire("wCollCoffres"), 2)
    jeu.attendre(ece["ECE_GARDE"] + 4)
    jeu.tenir("a", 3)
    attendre_etat(jeu, ETAT_COFFRE, 60)
    v.verifier("A sur l'ecran de fin : le coffre prend la main", jeu.lire("hEtat"), ETAT_COFFRE)
    v.verifier("c'est le coffre DORE, retour vers le script", (jeu.lire("wCoffreSorte"), jeu.lire("wCoffreRetour")),
               (COF["COFFRE_DORE"], ETAT_SCRIPT))
    v.verifier("l'objet est un rare", jeu.lire("wCollRarete"), RARES["COLL_RARE_RARE"])
    for _ in range(LIMITE):
        if jeu.lire("wCoffrePhase") == COF["COF_ATTENDRE"]:
            break
        jeu.pb.tick(1)
    jeu.attendre(10)
    jeu.photo("T70-coffre-dore-fin-episode")
    revu = False
    retour = None
    appuyes = 0
    for _ in range(LIMITE):
        etat = jeu.lire("hEtat")
        if etat == ETAT_FIN_EPISODE:
            revu = True
        if etat != ETAT_COFFRE:
            retour = etat
            break
        if jeu.lire("wCoffrePhase") in (COF["COF_ATTENDRE"], COF["COF_FIN"]) and jeu.lire("wCoffreGardeA") == 0 and appuyes < 2:
            jeu.tenir("a", 2)
            appuyes += 1
            continue
        jeu.pb.tick(1)
    v.verifier("la scene rend la main au script", retour, ETAT_SCRIPT)
    for _ in range(300):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            break
        revu = revu or jeu.lire("hEtat") == ETAT_FIN_EPISODE
        jeu.pb.tick(1)
    jeu.attendre(5)
    v.verifier("exploration, l'ecran de fin n'est pas revenu", (jeu.lire("hEtat"), revu), (ETAT_EXPLORATION, False))
    v.verifier("le script reprend derriere `fin_episode` (`points 9`)", jeu.lire("wPointsMission"), 9)
    v.verifier("troisieme coffre compte", jeu.lire("wCollCoffres"), 3)
    v.verifier("l'episode est bien termine", te.termines(jeu), te.bits_du_rang(te.ESSAI.rang))
    jeu.photo("T70-retour-exploration")
    e.fin()


def test_le_carton_d_episode_n_ouvre_aucun_coffre(v):
    e = tm.essai(te.SC_EPISODE, te.EP_ESSAI, tee.SC_CARTON, SC["SC_POINTS"], 5, SC["SC_FIN"])
    jeu = e.jeu
    assert tee.attendre_ecran(jeu, ETATS_TOUS["ETAT_CARTON"]), "le carton n'arrive pas"
    jeu.attendre(ECE_GARDE_CARTON + 4)
    jeu.tenir("a", 3)
    coffre = False
    for _ in range(400):
        coffre = coffre or jeu.lire("hEtat") == ETAT_COFFRE
        if jeu.lire("wPointsMission") == 5 and jeu.lire("hEtat") == ETAT_EXPLORATION:
            break
        jeu.pb.tick(1)
    v.verifier("le script a repris, sans coffre", (jeu.lire("wPointsMission"), coffre), (5, False))
    e.fin()
