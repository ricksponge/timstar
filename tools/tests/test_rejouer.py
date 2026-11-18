"""T37 : rejouer une mission ou un episode fini (src/rejouer.asm, tools/episodes.py, tools/missions.py).

1. L'outil (sans emulateur) : les lignes « drapeaux » et « depart » des missions, la table fabriquee, tous ses refus.
2. Le jeu (PyBoy) :
   - une mission refusee quand elle ne peut pas l'etre (en cours, pas finie, sans plage, episode pas fini...) : rien ne bouge ;
   - rejouer une mission baisse ses drapeaux et SEULEMENT eux (communs et propres), garde les etapes, appreciations, episodes
     finis, collection ; envoie le heros a son depart ; le script de la mission la fait repartir ;
   - rejouer la vraie mission d'essai en entier (dans le bourg) : la meilleure appreciation est gardee, le coffre donne un JETON
     (la pioche ne bouge pas) et le heros revient la ou il etait parti ;
   - rejouer un episode entier : les missions dans l'ordre, un jeton chacune, retour a la fin.
Aucun numero du jeu n'est recopie : etats, commandes, tailles et numeros de drapeaux sont lus a la source.
"""
import os
import re
import shutil
import sys
import tempfile

from outils import RACINE, ROM, Jeu, lire_constantes, lire_symboles
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import drapeaux as drapeaux_mod  # noqa: E402
import episodes  # noqa: E402
import missions as missions_mod  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
import test_coffre_branchement as tcb  # noqa: E402
import test_episodes as te  # noqa: E402
import test_missions as tm  # noqa: E402
import test_scripts as ts  # noqa: E402
from test_textes import DONNEES, POLICE, demarrer  # noqa: E402

SRC = os.path.join(RACINE, "src")
FABRIQUE = os.path.join(RACINE, "build", "donnees")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_TRANSITION, ETAT_COFFRE, ETAT_SCRIPT = (
    ETATS[n] for n in ("ETAT_EXPLORATION", "ETAT_TRANSITION", "ETAT_COFFRE", "ETAT_SCRIPT"))
RJ = lire_constantes(os.path.join(SRC, "rejouer.asm"), r"RJ_[A-Z]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSION_[A-Z]+|MISSIONS_MAX")
MISSION_AUCUNE, MISSION_FINIE, MISSIONS_MAX = SC["MISSION_AUCUNE"], SC["MISSION_FINIE"], SC["MISSIONS_MAX"]
EP = lire_constantes(os.path.join(SRC, "episode.asm"), r"EPISODE_[A-Z_]+|EPISODES_OCTETS")
EPISODE_AUCUN, EPISODES_OCTETS, EPISODE_RANGS_MAX = EP["EPISODE_AUCUN"], EP["EPISODES_OCTETS"], EP["EPISODE_RANGS_MAX"]
COFFRE_JETON = lire_constantes(os.path.join(SRC, "coffre.asm"), r"COFFRE_JETON")["COFFRE_JETON"]
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVP_DRAPEAUX")
SVP_DRAPEAUX = SV["SVP_DRAPEAUX"]
MAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"MOITIE_PROPRE_DEBUT|X_MAX|Y_MAX|BANQUE_EPISODES")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
DR = lire_constantes(os.path.join(FABRIQUE, "drapeaux.inc"), r"DR_[A-Z0-9_]+")

M_PANNEAU, M_DOUDOU = tm.M, te.M2                      # 24 et 2 (les deux missions qui existent)
MISSIONS = missions_mod.charger_missions(DONNEES, police=POLICE)
PAR_NOM = {m.nom: m for m in MISSIONS}
E04, E06 = tm.numero_ecran("BOURG_04"), tm.numero_ecran("BOURG_06")
TOUTES_LES_ECRANS = None


def ecrans():
    """Les ecrans lus par l'outil (une seule fois : c'est le plus lent)."""
    global TOUTES_LES_ECRANS
    if TOUTES_LES_ECRANS is None:
        TOUTES_LES_ECRANS = cartes.charger_ecrans(DONNEES)
    return TOUTES_LES_ECRANS


# ------------------------------------------------------------------ l'outil
def plage_de(nom_mission):
    """(numeros des drapeaux de la mission) d'apres les lignes « drapeaux premier dernier » et la liste des drapeaux."""
    drap = drapeaux_mod.charger(DONNEES)
    premier, dernier = PAR_NOM[nom_mission].drapeaux
    return list(range(drap[premier].numero, drap[dernier].numero + 1))


def test_outil_les_deux_missions_declarent_leur_plage_et_leur_depart(v):
    lignes = episodes.table_rejouer(MISSIONS, te.TOUS, DONNEES, ecrans())
    # T77 : chaque mission qui declare une plage se rejoue (« La visite » en ajoute deux : test_visite.py les joue)
    v.verifier("les missions qui declarent leur plage se rejouent, et elles seules", sorted(lignes),
               sorted(m.numero for m in MISSIONS if m.drapeaux))
    v.verifier("... dont le panneau et le doudou", {M_PANNEAU, M_DOUDOU} <= set(lignes), True)
    for nom, num, e_attendu in (("panneau_ecole", M_PANNEAU, E06), ("doudou_perdu", M_DOUDOU, E04)):
        nb, moitie, debut, ecran, col, ligne = lignes[num]
        plage = plage_de(nom)
        v.verifier(f"{nom} : la plage de drapeaux (nombre, moitie, premier)", (nb, moitie, debut), (len(plage), 0, plage[0]))
        v.verifier(f"{nom} : les drapeaux se suivent", plage, list(range(plage[0], plage[0] + nb)))
        v.verifier(f"{nom} : l'ecran du depart", ecran, e_attendu)
    v.verifier("panneau : ses trois drapeaux", [n for n in plage_de("panneau_ecole")],
               [DR["DR_PANNEAU_PRIS"], DR["DR_PANNEAU_SOPHIE_VUE"], DR["DR_PANNEAU_RENDU"]])
    v.verifier("doudou : du premier au dernier", (plage_de("doudou_perdu")[0], plage_de("doudou_perdu")[-1]),
               (DR["DR_DOUDOU_PRIS"], DR["DR_DOUDOU_FINI"]))


def test_la_table_fabriquee_est_dans_la_cartouche(v):
    sym = lire_symboles()
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()
    banque, adr = sym["TableRejouer"]
    v.verifier("la table est dans la banque des episodes", banque, MAT["BANQUE_EPISODES"])
    base = banque * 0x4000 + (adr - 0x4000)
    v.verifier("une entree par numero de mission (jusqu'au dernier)", sym["TableRejouerFin"][1] - adr,
               (max(m.numero for m in MISSIONS) + 1) * RJ["RJ_TAILLE"])
    lignes = episodes.table_rejouer(MISSIONS, te.TOUS, DONNEES, ecrans())
    for num, (nb, moitie, debut, ecran, col, ligne) in lignes.items():
        e = base + RJ["RJ_TAILLE"] * num
        v.verifier(f"mission {num} : l'entree de la cartouche",
                   list(rom[e:e + RJ["RJ_TAILLE"]]), [nb, moitie, debut, ecran, col, ligne])
    v.verifier("une mission sans plage est a zero", list(rom[base:base + RJ["RJ_TAILLE"]]), [0] * RJ["RJ_TAILLE"])


# --- les refus de l'outil : un dossier de donnees d'essai (un fichier de drapeaux a nous) ---
DRAPEAUX_ESSAI = """\
a_un    premier drapeau commun
a_deux  deuxieme drapeau commun
a_trois troisieme drapeau commun
b_un    quatrieme drapeau commun
@propre tous
m_un    drapeau du moteur
@propre gendarme
g_un    propre au gendarme
g_deux  propre au gendarme
@propre eleve
e_un    propre a l'eleve
@commun
"""
MISSION_ESSAI = """[{nom}]
numero {numero}
titre Essai
points 4
script PanneauNadia
etape 1 Premiere
bilan 1 un
bilan 2 deux
bilan 3 trois
{reste}
"""


def table_d_essai(*missions, episodes_liste=()):
    """Fait calculer la table de rejeu pour ces missions (chacune : (nom, numero, lignes en plus)), avec NOS drapeaux."""
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "missions"))
        with open(os.path.join(tmp, "drapeaux.txt"), "w", encoding="utf-8") as f:
            f.write(DRAPEAUX_ESSAI)
        with open(os.path.join(tmp, "missions", "x.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(MISSION_ESSAI.format(nom=n, numero=k, reste=r) for n, k, r in missions))
        liste = missions_mod.lire_fichier(os.path.join(tmp, "missions", "x.txt"), POLICE, tmp)
        return episodes.table_rejouer(liste, list(episodes_liste), tmp, ecrans())


def refus_table(v, nom, missions, *morceaux, episodes_liste=()):
    try:
        table_d_essai(*missions, episodes_liste=episodes_liste)
    except ErreurDessin as e:
        msg = str(e)
        bon = all(m in msg for m in morceaux)
        v.verifier(f"refus : {nom}", bon, True)
        if not bon:
            print(f"      message obtenu : {msg}")
        return
    v.verifier(f"refus : {nom}", "accepte a tort", "refuse")


def test_outil_accepte_une_plage_de_communs_ou_de_propres(v):
    r = table_d_essai(("un", 0, "drapeaux a_un a_trois"), ("deux", 1, "drapeaux g_un g_deux"))
    v.verifier("communs : 3 drapeaux, moitie 0, a partir du numero 0", r[0][:3], (3, 0, 0))
    v.verifier("propres : 2 drapeaux, moitie 1, a partir du decalage du premier propre du gendarme",
               r[1][:2], (2, 1))
    v.verifier("un depart est ecrit en toutes lettres", table_d_essai(("un", 0, "drapeaux a_un a_un\ndepart BOURG-06 12 10"))[0][3:],
               (E06, 12, 10))
    v.verifier("sans depart : E_AUCUN", table_d_essai(("un", 0, "drapeaux a_un a_un"))[0][3:], (episodes.E_AUCUN, 0, 0))


def test_outil_refuse_une_plage_mal_formee(v):
    refus_table(v, "drapeau inconnu", [("un", 0, "drapeaux a_un la_lune")], "la_lune", "n'existe pas")
    refus_table(v, "le premier apres le dernier", [("un", 0, "drapeaux a_trois a_un")], "vient après")
    refus_table(v, "a cheval sur communs et propres", [("un", 0, "drapeaux a_un g_un")], "même moitié")
    refus_table(v, "a cheval sur deux personnages", [("un", 0, "drapeaux g_un e_un")], "même moitié")
    refus_table(v, "drapeaux du moteur", [("un", 0, "drapeaux m_un m_un")], "moteur")
    refus_table(v, "deux missions se partagent un drapeau", [("un", 0, "drapeaux a_un a_deux"), ("deux", 1, "drapeaux a_deux a_trois")],
                "déjà dans la plage", "un")
    refus_table(v, "depart sans plage", [("un", 0, "depart BOURG-06 12 10")], "depart", "drapeaux")
    refus_table(v, "ligne drapeaux avec un seul nom", [("un", 0, "drapeaux a_un")], "deux noms")
    refus_table(v, "ligne depart incomplete", [("un", 0, "drapeaux a_un a_un\ndepart BOURG-06 12")], "depart")
    refus_table(v, "depart sur un ecran inconnu", [("un", 0, "drapeaux a_un a_un\ndepart BOURG-99 12 10")], "BOURG-99", "n'existe pas")
    refus_table(v, "depart hors de l'ecran", [("un", 0, "drapeaux a_un a_un\ndepart BOURG-06 20 10")], "hors de l'écran")
    refus_table(v, "depart sur une case bloquee (Nadia)", [("un", 0, "drapeaux a_un a_un\ndepart BOURG-06 12 11")], "bloquée")
    refus_table(v, "depart sur une porte", [("un", 0, "drapeaux a_un a_un\ndepart BOURG-06 9 7")], "bloquée")
    refus_table(v, "la ligne drapeaux ecrite deux fois", [("un", 0, "drapeaux a_un a_un\ndrapeaux a_deux a_deux")], "deux fois")
    # un drapeau propre d'un autre personnage que celui de l'episode
    ep = episodes.Episode("ep", missions_mod.Source(os.path.join(DONNEES, "drapeaux.txt"), RACINE), 1)
    ep.heros, ep.missions = "eleve", [("un", 0)]
    refus_table(v, "drapeaux propres au gendarme dans un episode de l'eleve", [("un", 0, "drapeaux g_un g_deux")],
                "propres à « gendarme »", "eleve", episodes_liste=[ep])


# ------------------------------------------------------------------ le jeu
def octets(jeu, nom, n, decalage=0):
    a = jeu.adresse(nom) + decalage
    return bytes(jeu.pb.memory[a:a + n])


def propres(jeu):
    a = jeu.adresse("wSauvePerso") + SVP_DRAPEAUX
    return bytes(jeu.pb.memory[a:a + 32])


def poser_commun(jeu, numero, leve=True):
    a = jeu.adresse("wDrapeaux") + numero // 8
    b = 1 << (numero % 8)
    jeu.pb.memory[a] = (jeu.pb.memory[a] | b) if leve else (jeu.pb.memory[a] & ~b & 255)


def commun_leve(jeu, numero):
    return bool(jeu.pb.memory[jeu.adresse("wDrapeaux") + numero // 8] & (1 << (numero % 8)))


def ecrire(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def instantane(jeu):
    """Tout ce que rejouer n'a pas le droit de changer, sauf les drapeaux de la mission."""
    return {"drapeaux": octets(jeu, "wDrapeaux", 32), "propres": propres(jeu),
            "etapes": octets(jeu, "wMissionEtapes", MISSIONS_MAX), "niveaux": octets(jeu, "wMissionNiveaux", MISSIONS_MAX),
            "termines": octets(jeu, "wEpisodesTermines", EPISODES_OCTETS), "ep_en_cours": jeu.lire("wEpisodeEnCours"),
            "obtenus": octets(jeu, "wCollObtenus", 32), "jetons": jeu.lire("wCollJetons"),
            "heros": jeu.lire("wHerosJoue"), "mission": jeu.lire("wMissionEnCours")}


def sans_plage(instant, plage):
    """L'instantane attendu apres rejouer : la meme chose, sauf les drapeaux COMMUNS de la plage, baisses."""
    d = bytearray(instant["drapeaux"])
    for n in plage:
        d[n // 8] &= ~(1 << (n % 8)) & 255
    return dict(instant, drapeaux=bytes(d))


def pret_pour(jeu, mission, niveau=3, drapeaux=()):
    """Une mission finie : sa case d'etapes, son appreciation, et ces drapeaux leves."""
    ecrire(jeu, "wMissionEtapes", MISSION_FINIE, mission)
    ecrire(jeu, "wMissionNiveaux", niveau, mission)
    for n in drapeaux:
        poser_commun(jeu, n)


def attendre_exploration(jeu, limite=400):
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"l'exploration ne revient pas (etat {jeu.lire('hEtat')} apres {limite} images)")


def position_du_depart(col, ligne):
    """Ou PlacerHeros pose les pieds du heros pour cette case (transition.asm, mode « par une porte »)."""
    x = max(0, min(MAT["X_MAX"], 8 * col - 4))
    y = max(0, min(MAT["Y_MAX"], 8 * ligne - 8))
    return x, y


def test_rejouer_refuse_ce_qui_ne_se_rejoue_pas(v):
    jeu = demarrer()
    pret_pour(jeu, M_DOUDOU, 2, plage_de("doudou_perdu"))
    avant = instantane(jeu)
    # une mission qui n'est pas finie
    ecrire(jeu, "wMissionEtapes", 3, M_PANNEAU)
    v.verifier("mission pas finie : refusee", appeler(jeu, "RejouerMission", A=M_PANNEAU)["carry"], True)
    # le numero n'a pas de plage (la mission 0 n'existe pas), ni de mission
    for nom, n in (("mission sans plage", 3), ("numero hors de la table", MISSIONS_MAX), ("numero enorme", 200)):
        v.verifier(f"{nom} : refusee", appeler(jeu, "RejouerMission", A=n)["carry"], True)
    # pendant une mission
    ecrire(jeu, "wMissionEnCours", M_PANNEAU)
    v.verifier("pendant une mission : refusee", appeler(jeu, "RejouerMission", A=M_DOUDOU)["carry"], True)
    v.verifier("... et l'episode aussi", appeler(jeu, "RejouerEpisode", A=te.EP_ESSAI)["carry"], True)
    ecrire(jeu, "wMissionEnCours", MISSION_AUCUNE)
    # un episode pas fini, un numero inconnu, un episode sans mission, un episode d'un autre personnage
    v.verifier("episode pas fini : refuse", appeler(jeu, "RejouerEpisode", A=te.EP_ESSAI)["carry"], True)
    v.verifier("numero d'episode hors table : refuse", appeler(jeu, "RejouerEpisode", A=te.NB_EPISODES)["carry"], True)
    ecrire(jeu, "wEpisodesTermines", 0xFF, 0)           # (le gendarme 1 a 8 « finis » : il n'a aucune mission ecrite)
    v.verifier("episode sans mission : refuse", appeler(jeu, "RejouerEpisode", A=0)["carry"], True)
    ecrire(jeu, "wEpisodesTermines", 0xFF, 3)           # le dernier octet : le rang 32, l'episode d'essai
    ecrire(jeu, "wHerosJoue", HEROS["HEROS_ELEVE"])
    v.verifier("episode d'une autre aventure : refuse", appeler(jeu, "RejouerEpisode", A=te.EP_ESSAI)["carry"], True)
    ecrire(jeu, "wHerosJoue", HEROS["HEROS_GENDARME"])
    jeu.attendre(2)
    apres = instantane(jeu)
    gardes = ("drapeaux", "propres", "niveaux", "ep_en_cours", "obtenus", "jetons")
    v.verifier("aucun refus n'a rien change (drapeaux, niveaux, episode en cours, collection, jetons)",
               {k: apres[k] for k in gardes}, {k: avant[k] for k in gardes})
    v.verifier("... et aucun fondu n'est parti", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("... aucun rejeu retenu", (jeu.lire("wRejouerMission"), jeu.lire("wRejouerEpisode")), (MISSION_AUCUNE, EPISODE_AUCUN))
    jeu.fin()


def test_rejouer_une_mission_ne_baisse_que_ses_drapeaux(v):
    """« Le doudou perdu » : ses 8 drapeaux tombent, tous les autres restent (communs, propres, episodes, appreciations)."""
    jeu = demarrer()
    plage = plage_de("doudou_perdu")
    voisins = [DR["DR_BOURG04_LEA_VUE"], DR["DR_PANNEAU_PRIS"], DR["DR_PANNEAU_RENDU"], DR["DR_BOURG01_HABITANT_VU"]]
    pret_pour(jeu, M_DOUDOU, 2, plage + voisins)
    pret_pour(jeu, M_PANNEAU, 3)                                    # une autre mission finie : elle reste finie
    ecrire(jeu, "wEpisodesTermines", 0b00100001, 1)                 # deux episodes finis (d'une autre aventure ou non)
    ecrire(jeu, "wEpisodeEnCours", 5)                               # un episode en cours : il le reste
    ecrire(jeu, "wCollObtenus", 0b1010, 0)                          # quelques objets obtenus
    jeu.pb.memory[jeu.adresse("wSauvePerso") + SVP_DRAPEAUX + DR["DR_MOTEUR_PROPRE_ESSAI"] - 128] |= 1   # un drapeau PROPRE
    pos = (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection"))
    avant = instantane(jeu)
    v.verifier("avant : les 8 drapeaux du doudou sont leves", all(commun_leve(jeu, n) for n in plage), True)
    r = appeler(jeu, "RejouerMission", A=M_DOUDOU)
    v.verifier("rejouer le doudou : accepte (retenue 0)", r["carry"], False)
    v.verifier("le heros part : un fondu de transition", jeu.lire("hEtat"), ETAT_TRANSITION)
    attendre_exploration(jeu)
    jeu.attendre(8)
    apres = instantane(jeu)
    v.verifier("apres : AUCUN drapeau du doudou n'est leve", [commun_leve(jeu, n) for n in plage], [False] * len(plage))
    v.verifier("le reste n'a pas bouge d'un bit (drapeaux, propres, etapes, niveaux, episodes, collection, jetons)",
               apres, sans_plage(avant, plage))
    v.verifier("les voisins sont toujours leves (autres missions et scenes)", [commun_leve(jeu, n) for n in voisins], [True] * len(voisins))
    v.verifier("la mission reste finie et garde son appreciation", (jeu.pb.memory[jeu.adresse("wMissionEtapes") + M_DOUDOU],
                                                                  jeu.pb.memory[jeu.adresse("wMissionNiveaux") + M_DOUDOU]),
               (MISSION_FINIE, 2))
    x, y = position_du_depart(6, 8)
    v.verifier("le heros est au depart de la mission : ecran, X, Y (pieds sur la case), regard vers le bas",
               (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection")), (E04, x, y, 0))
    v.verifier("le retour est retenu", (jeu.lire("wRejouerMission"), octets(jeu, "wRejouerRetour", 4)),
               (M_DOUDOU, bytes(pos)))
    v.verifier("aucun episode, aucune mission en cours : on joue en liberte", (jeu.lire("wMissionEnCours"), jeu.lire("hEtat")),
               (MISSION_AUCUNE, ETAT_EXPLORATION))
    # Lea, juste en dessous, donne la mission comme la premiere fois : le script repart de zero
    ts.appuyer_a(jeu)
    jeu.attendre(8)
    v.verifier("A devant Lea : le script de la mission repart (mission en cours, etape 1)",
               (jeu.lire("hEtat"), jeu.lire("wMissionEnCours"), jeu.lire("wMissionEtape")), (ETAT_SCRIPT, M_DOUDOU, 1))
    v.verifier("... et il a leve doudou_pris", commun_leve(jeu, DR["DR_DOUDOU_PRIS"]), True)
    jeu.fin()


def rom_modifiee(patch):
    """Une copie de la cartouche dont des octets sont changes : {(banque, adresse): octets}. Rend le chemin."""
    dossier = tempfile.mkdtemp(prefix="essai-t37-")
    chemin = os.path.join(dossier, "gendarme.gbc")
    with open(ROM, "rb") as f:
        rom = bytearray(f.read())
    for (banque, adr), octs in patch.items():
        base = banque * 0x4000 + (adr - 0x4000)
        rom[base:base + len(octs)] = bytes(octs)
    with open(chemin, "wb") as f:
        f.write(rom)
    return dossier, chemin


def test_rejouer_baisse_aussi_des_drapeaux_propres(v):
    """Les missions des aventures auront des drapeaux PROPRES au personnage : la table de la cartouche est changee pour que
    la mission d'essai en declare un (moitie 1, le drapeau d'essai du moteur) ; les communs de la mission, eux, ne bougent plus."""
    sym = lire_symboles()
    banque, adr = sym["TableRejouer"]
    entree = adr + RJ["RJ_TAILLE"] * M_PANNEAU
    decalage = DR["DR_MOTEUR_PROPRE_ESSAI"] - 128
    dossier, chemin = rom_modifiee({(banque, entree): [1, 1, decalage, 255, 0, 0]})      # 1 propre ; E_AUCUN : on reste ici
    try:
        jeu = Jeu(rom=chemin)
        jeu.attendre(180)
        pret_pour(jeu, M_PANNEAU, 1, plage_de("panneau_ecole"))
        a = jeu.adresse("wSauvePerso") + SVP_DRAPEAUX
        jeu.pb.memory[a + decalage // 8] |= 1 << (decalage % 8)
        autre = (decalage + 1)                                                             # un voisin propre : doit rester
        jeu.pb.memory[a + autre // 8] |= 1 << (autre % 8)
        avant = propres(jeu)
        ecran = jeu.lire("wEcranNum")
        v.verifier("rejouer : accepte", appeler(jeu, "RejouerMission", A=M_PANNEAU)["carry"], False)
        apres = propres(jeu)
        attendu = bytearray(avant)
        attendu[decalage // 8] &= ~(1 << (decalage % 8)) & 255
        v.verifier("le drapeau propre de la mission est baisse, son voisin propre reste", apres, bytes(attendu))
        v.verifier("les drapeaux COMMUNS du panneau n'ont pas ete touches (la plage est propre)",
                   [commun_leve(jeu, n) for n in plage_de("panneau_ecole")], [True] * 3)
        v.verifier("sans depart : le heros reste ou il est, pas de fondu", (jeu.lire("hEtat"), jeu.lire("wEcranNum")),
                   (ETAT_EXPLORATION, ecran))
        jeu.fin()
    finally:
        shutil.rmtree(dossier, ignore_errors=True)


# --- la vraie mission d'essai, rejouee en entier ---
def jouer_le_panneau(jeu, sophie, nadia):
    """Depuis l'ecole (BOURG-06, le depart du rejeu) : Nadia donne la mission, Sophie (BOURG-04), retour chez Nadia, bilan.
    S'arrete sur l'ecran de fin de mission, a l'attente de A (meme parcours que test_missions.parcours_complet)."""
    tm.parler_a(jeu, 112, 88, 2)
    tm.jouer_dialogue(jeu, [])
    jeu.attendre(5)
    tm.traverser(jeu, (144, 80), "right", E04)
    tm.parler_a(jeu, 80, 72, 3)
    tm.jouer_dialogue(jeu, sophie)
    jeu.attendre(5)
    tm.traverser(jeu, (0, 80), "left", E06)
    tm.parler_a(jeu, 112, 88, 2)
    tm.jouer_dialogue(jeu, nadia)
    assert jeu.lire("hEtat") == tm.ETAT_FIN_MISSION, "l'ecran de fin de mission n'est pas la"
    assert tm.attendre_ecran(jeu, tm.FM_ATTENTE), "l'ecran de fin n'arrive pas a l'attente de A"


def rejouer_le_panneau(v, nom, niveau_avant, sophie, nadia, niveau_de_cette_fois, niveau_garde):
    jeu = demarrer()
    plage = plage_de("panneau_ecole")
    pret_pour(jeu, M_PANNEAU, niveau_avant, plage)
    ecrire(jeu, "wEpisodesTermines", 0b00000110, 0)
    ecrire(jeu, "wCollObtenus", 0b0110, 3)
    retour = (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection"))
    avant = instantane(jeu)
    v.verifier(f"{nom} : accepte", appeler(jeu, "RejouerMission", A=M_PANNEAU)["carry"], False)
    attendre_exploration(jeu)
    jeu.attendre(8)
    v.verifier(f"{nom} : arrive a l'ecole, drapeaux baisses", (jeu.lire("wEcranNum"), [commun_leve(jeu, n) for n in plage]),
               (E06, [False] * 3))
    jouer_le_panneau(jeu, sophie, nadia)
    v.verifier(f"{nom} : le niveau de CETTE fois, et la meilleure appreciation gardee",
               (jeu.lire("wMissionNiveau"), jeu.pb.memory[jeu.adresse("wMissionNiveaux") + M_PANNEAU]),
               (niveau_de_cette_fois, niveau_garde))
    jeu.attendre(30)
    jeu.tenir("a", 3)
    for _ in range(120):
        if jeu.lire("hEtat") == ETAT_COFFRE:
            break
        jeu.pb.tick(1)
    v.verifier(f"{nom} : le coffre prend la main", jeu.lire("hEtat"), ETAT_COFFRE)
    v.verifier(f"{nom} : et il montre un JETON, pas un objet", jeu.lire("wCoffreObjet"), COFFRE_JETON)
    v.verifier(f"{nom} : un jeton de plus", jeu.lire("wCollJetons"), avant["jetons"] + 1)
    tcb.jouer_le_coffre(jeu)
    assert tm.attendre_exploration(jeu), "le script n'est pas revenu a l'exploration"
    jeu.attendre(10)
    apres = instantane(jeu)
    v.verifier(f"{nom} : la pioche n'a pas bougé (objets obtenus), l'episode et les etapes d'avant non plus",
               (apres["obtenus"], apres["termines"], apres["ep_en_cours"], apres["heros"]),
               (avant["obtenus"], avant["termines"], avant["ep_en_cours"], avant["heros"]))
    v.verifier(f"{nom} : la mission est de nouveau finie, plus de mission en cours",
               (jeu.pb.memory[jeu.adresse("wMissionEtapes") + M_PANNEAU], jeu.lire("wMissionEnCours")), (MISSION_FINIE, MISSION_AUCUNE))
    v.verifier(f"{nom} : on est revenu la ou l'on etait parti (ecran, X, Y, regard)",
               (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection")), retour)
    v.verifier(f"{nom} : le rejeu est termine", (jeu.lire("wRejouerMission"), jeu.lire("wRejouerEpisode")),
               (MISSION_AUCUNE, EPISODE_AUCUN))
    v.verifier(f"{nom} : on peut marcher, la boite est fermee", (jeu.lire("hBoite"), jeu.lire("hEtat")), (0, ETAT_EXPLORATION))
    jeu.fin()


def test_rejouer_la_vraie_mission_garde_la_meilleure_appreciation(v):
    """Excellent travail une premiere fois, puis une mission ratee : l'appreciation reste a 3."""
    rejouer_le_panneau(v, "rejeu rate", 3, [0, 1], [0, 0], 1, 3)


def test_rejouer_la_vraie_mission_peut_monter_l_appreciation(v):
    """Travail correct une premiere fois, puis un sans-faute : elle monte a 3. (Toujours un jeton, jamais un objet.)"""
    rejouer_le_panneau(v, "rejeu reussi", 1, [2, 0], [1, 2], 3, 3)


# --- un episode entier ---
def finir_le_coffre_sans_script(jeu):
    """Le coffre du rejeu a pris la main hors de tout script : on joue la scene, puis on remet l'exploration
    (le script qui devrait reprendre n'existe pas ici)."""
    retour = tcb.jouer_le_coffre(jeu)
    assert retour == ETAT_SCRIPT, f"le coffre doit rendre la main au script (etat {retour})"
    jeu.pb.memory[jeu.adresse("hEtat")] = ETAT_EXPLORATION
    jeu.attendre(8)


def test_rejouer_un_episode_entier(v):
    """L'episode d'essai : panneau (24) puis doudou (2), dans l'ordre de sa liste. Un jeton apres chacune, retour a la fin."""
    jeu = demarrer()
    plage_p, plage_d = plage_de("panneau_ecole"), plage_de("doudou_perdu")
    pret_pour(jeu, M_PANNEAU, 2, plage_p)
    pret_pour(jeu, M_DOUDOU, 3, plage_d)
    ecrire(jeu, "wEpisodesTermines", 0x80, 3)                 # le rang 32 : l'episode d'essai est fini
    ecrire(jeu, "wEpisodeEnCours", 1)                         # et un autre episode est en cours : il le reste
    voisin = DR["DR_BOURG04_LEA_VUE"]
    poser_commun(jeu, voisin)
    retour = (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection"))
    avant = instantane(jeu)
    v.verifier("l'episode d'essai se rejoue", appeler(jeu, "RejouerEpisode", A=te.EP_ESSAI)["carry"], False)
    attendre_exploration(jeu)
    jeu.attendre(8)
    v.verifier("les drapeaux des DEUX missions sont tombes",
               [commun_leve(jeu, n) for n in plage_p + plage_d], [False] * (len(plage_p) + len(plage_d)))
    v.verifier("le voisin est reste", commun_leve(jeu, voisin), True)
    v.verifier("on commence par la premiere mission de la liste (le panneau : l'ecole)",
               (jeu.lire("wRejouerMission"), jeu.lire("wRejouerEpisode"), jeu.lire("wEcranNum")), (M_PANNEAU, te.EP_ESSAI, E06))
    # fin de la premiere : un jeton, et le heros est mene au depart de la seconde
    ecrire(jeu, "wFmMission", M_PANNEAU)
    v.verifier("la fin de la 1re mission rejouee : le coffre-jeton prend la main", appeler(jeu, "RejouerFinMission")["carry"], True)
    v.verifier("... c'est un jeton", (jeu.lire("hEtat"), jeu.lire("wCoffreObjet")), (ETAT_COFFRE, COFFRE_JETON))
    v.verifier("... la mission qu'on rejoue est maintenant la seconde", jeu.lire("wRejouerMission"), M_DOUDOU)
    finir_le_coffre_sans_script(jeu)
    x, y = position_du_depart(6, 8)
    v.verifier("apres le coffre : le heros est au depart de la seconde (Lea, la place)",
               (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY")), (E04, x, y))
    v.verifier("un jeton", jeu.lire("wCollJetons"), avant["jetons"] + 1)
    # fin de la seconde : un jeton, et retour a l'endroit d'ou l'on est parti
    ecrire(jeu, "wFmMission", M_DOUDOU)
    v.verifier("la fin de la 2e mission : le coffre-jeton", appeler(jeu, "RejouerFinMission")["carry"], True)
    finir_le_coffre_sans_script(jeu)
    apres = instantane(jeu)
    v.verifier("deux jetons en tout, et la pioche intacte", (apres["jetons"], apres["obtenus"]), (avant["jetons"] + 2, avant["obtenus"]))
    v.verifier("l'episode en cours, les episodes finis, les etapes, les niveaux : comme avant",
               (apres["ep_en_cours"], apres["termines"], apres["etapes"], apres["niveaux"]),
               (avant["ep_en_cours"], avant["termines"], avant["etapes"], avant["niveaux"]))
    v.verifier("on est revenu la ou l'on etait parti",
               (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection")), retour)
    v.verifier("plus de rejeu", (jeu.lire("wRejouerMission"), jeu.lire("wRejouerEpisode")), (MISSION_AUCUNE, EPISODE_AUCUN))
    # une mission qu'on ne rejoue pas ne donne PAS un jeton : un vrai coffre (la fonction ne fait rien et dit non)
    ecrire(jeu, "wFmMission", M_PANNEAU)
    v.verifier("hors rejeu : RejouerFinMission dit non (le coffre normal continue)", appeler(jeu, "RejouerFinMission")["carry"], False)
    jeu.fin()


def test_une_autre_mission_finie_pendant_un_rejeu_donne_un_vrai_coffre(v):
    """On rejoue le panneau mais c'est le doudou qui se termine : ce n'est pas le rejeu, le coffre est le coffre normal."""
    jeu = demarrer()
    pret_pour(jeu, M_PANNEAU, 2, plage_de("panneau_ecole"))
    v.verifier("rejouer le panneau", appeler(jeu, "RejouerMission", A=M_PANNEAU)["carry"], False)
    attendre_exploration(jeu)
    ecrire(jeu, "wFmMission", M_DOUDOU)
    v.verifier("une autre mission : pas un rejeu", appeler(jeu, "RejouerFinMission")["carry"], False)
    v.verifier("le rejeu du panneau est toujours en route", jeu.lire("wRejouerMission"), M_PANNEAU)
    jeu.fin()
