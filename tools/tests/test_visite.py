"""T77 : l'episode 1 de Timothee, « La visite », JOUE EN ENTIER avec les touches, de sa chambre a l'ecran de fin d'episode.

Le test MARCHE pour de vrai (comme test_college.py) : il cherche un chemin au pixel sur la collision lue dans la console, appuie
sur la croix, pousse contre les bords et les portes, parle avec A, repond aux choix avec bas / A. Rien n'est place en memoire
que le heros (Timothee, par HerosPoser, comme le fait le choix du personnage). Un seul pilote (`jouer`) attend les ETATS du
jeu (dialogue, carton, fin de mission, coffre, fin d'episode), jamais un nombre d'images au jugé, et note ce qui s'est passe.

Ce qu'on verifie :
  - le parcours exemplaire : carton, mission 1 (panneau, Samia, Malo), coffre de bois, mission 2 (Karim, le plan, Lila, Malo),
    coffre de bois, scene du bus, ecran de fin d'episode, COFFRE DORE ; l'episode est marque termine ; les captures sont regardees ;
  - se tromper au plan ne coute que du temps : la question revient, et aucun point n'est perdu (cinq points a la fin) ;
  - l'ordre libre : les cinq lieux dans un autre ordre, et un personnage croise avant Louane ouvre la visite ;
  - tous les CM2 decouvrent : Louane, Ryan et Lila le disent ; aucun mot medical ni question sur un service ;
  - apres la visite, les personnages ont retrouve leurs textes de la rentree (un ecran sert a plusieurs epoques) ;
  - la partie est gardee (deux copies) et les drapeaux de chaque mission forment une plage que « Rejouer » sait baisser.
Les numeros d'ecran, de texte, d'etat, de phase et de drapeau sont LUS dans les sources, jamais recopies.
"""
import os
import re
import shutil
import sys

from outils import RACINE, Jeu, lire_constantes, texte_source
import test_college as tc
import test_doudou as dd
import test_drapeaux as td
import test_episodes as te
import test_missions as tm
import test_textes as tt_
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ECE = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_[A-Z_]+")
COF = lire_constantes(os.path.join(SRC, "coffre.asm"), r"COF_[A-Z_0-9]+|COFFRE_[A-Z]+")
FMC = lire_constantes(os.path.join(SRC, "fin_mission.asm"), r"FM_RANGEE_BILAN_ELEVE")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
DLG = lire_constantes(os.path.join(SRC, "dialogue.asm"), r"DLG_[A-Z_]+")
ETAT_EXPLORATION, ETAT_SCRIPT = ETATS["ETAT_EXPLORATION"], ETATS["ETAT_SCRIPT"]
TEXTES = textes.charger_textes(DONNEES)
DR = td.DR
tc.E["INT_10"] = tm.numero_ecran("INT_10")        # la chambre de depart de Timothee chez maman (test_college ne la connait pas)
E = tc.E
BAS, HAUT, GAUCHE, DROITE = dd.BAS, dd.HAUT, dd.GAUCHE, dd.DROITE
M1 = tm.numero_mission("derriere_la_grille")
M2 = tm.numero_mission("cinq_lieux")
EP = te.constante_fabriquee("EP_ELEVE_01_LA_VISITE")
FINIE = tm.FINIE
DRAPEAUX_M1 = ("visite_grille_pris", "visite_panneau", "visite_samia", "visite_grille_fini")
DRAPEAUX_M2 = ("visite_lieux_pris", "visite_vs", "visite_infirmerie", "visite_cdi", "visite_toilettes", "visite_self",
               "visite_lieux_tout", "visite_lieux_fini")
# Les personnages et les zones : (colonne, ligne) du coin haut gauche, lus dans donnees/ecrans/mou-xx.txt (verifie par un test)
LOUANE, RYAN, SAMIA, MALO, KARIM, LILA = (12, 10), (6, 10), (13, 10), (6, 6), (6, 4), (12, 6)
MOTS_INTERDITS = re.compile(r"m[ée]decin|docteur|dossier|suivi|handicap|trouble|diagnostic|th[ée]rapie|infirmi[èe]re|psycholog",
                            re.I)


# ------------------------------------------------------------------ le pilote
class Journal:
    """Ce que le pilote a vu : les boites (lignes lues a l'ecran), les ecrans plein cadre, les coffres."""
    def __init__(self):
        self.boites, self.evenements, self.coffres, self.choix = [], [], [], 0
        self.boites_brutes = []       # M2 : avec les offres (« Tu as un moment ? »), que `boites` ne montre plus
        self.changements = 0          # CINQ-LIEUX : combien de fois « On change de mission ? » a ete posee
        self.offres = 0               # M2 : combien d'offres ont ete acceptees (ou refusees, voir `refus`)
        self.ecrans_de_fin = []       # T94 : toutes les rangees de texte de chaque ecran de fin de mission


def reponses_des_offres():
    """M2 : les reponses des trois « Tu as un moment ? » (Karim, Samia, Louane ; donnees/textes/propositions.txt), lues dans les textes."""
    rep = {}
    for nom in ("offre_karim", "offre_samia", "offre_louane", "offre_malo"):      # CINQ-LIEUX : Malo demande aussi (« Les cinq lieux »)
        rep[nom] = [texte for texte, _ in TEXTES.par_nom[nom].boites[-1].reponses]
    return rep


OFFRES = reponses_des_offres()
# CINQ-LIEUX : « Tu as deja une mission. On change de mission ? » (propositions.txt) : posee a qui parle a un personnage qui propose une
# mission pendant qu'une autre est en cours. Ce n'est PAS une offre (j.offres ne la compte pas) ; le pilote repond « Non » sauf `changer=True`.
CHANGER = {"changer_mission": [texte for texte, _ in TEXTES.par_nom["changer_mission"].boites[-1].reponses]}


def est_la_question_du_changement(lu):
    texte = " ".join(lu)
    return all(r in texte for r in CHANGER["changer_mission"])


def est_une_offre(lu):
    """La boite des reponses a l'ecran est-elle celle d'une offre (« Oui, je t'ecoute » / « Plus tard »...) ? `lu` : les lignes lues."""
    texte = " ".join(lu)
    return any(all(r in texte for r in rep) for rep in OFFRES.values())


def retirer_les_offres(boites):
    """Les boites vues, sans les offres (leur texte, puis la boite des reponses ; si la question est courte, la boite des reponses la
    contient deja) : une offre accueille chaque mission d'un personnage qui en a plusieurs ; les tests anterieurs a M2 parlent de la
    mission, pas de l'offre. Les tests de l'offre lisent `j.boites_brutes`."""
    sans, i = [], 0
    voulus = []
    for nom in list(OFFRES) + list(CHANGER):
        q, rep = boites_du_texte(nom), {**OFFRES, **CHANGER}[nom]
        voulus.append((q, [">" + rep[0]] + rep[1:]))
    echos = [boites_du_texte(n) for n in ("offre_louane_oui", "offre_malo_oui")]   # TEXTES : Timothee redit « Oui » apres l'offre
    while i < len(boites):
        for e in echos:
            if boites[i:i + len(e)] == e:
                i += len(e)
                break
        else:
            e = None
        if e:
            continue
        for q, reps in voulus:
            if boites[i:i + len(q)] == q:                                   # la question, puis une boite des reponses a part
                if boites[i + len(q):i + len(q) + 1] == [reps]:
                    i += len(q) + 1
                    break
            if boites[i:i + len(q) - 1] == q[:-1] and boites[i + len(q) - 1:i + len(q)] == [q[-1] + reps]:   # question et reponses ensemble
                i += len(q)
                break
        else:
            sans.append(boites[i])
            i += 1
    return sans


def boites_du_texte(nom):
    return [[l.strip() for l in b.lignes if l.strip()] for b in TEXTES.par_nom[nom].boites]


def photo(jeu, nom):
    jeu.attendre(3)
    tc.prendre_photo(jeu, nom)


def jouer(jeu, reponses=(), photos=None, journal=None, refus=0, changer=False):
    """Joue tout ce qui se presente jusqu'au retour a l'exploration : boites (A pour continuer, bas puis A pour repondre),
    carton, ecran de fin de mission, coffre, ecran de fin d'episode. `photos` : {evenement: nom de capture}.
    M2 : une offre (« Tu as un moment ? ») est ACCEPTEE toute seule (Oui) sans compter dans `reponses`, et ses boites ne sont pas dans
    `j.boites` (mais dans `j.boites_brutes`) ; `refus` = combien d'offres, a la suite, on refuse (« Plus tard ») avant d'accepter."""
    j = journal or Journal()
    photos = photos or {}
    faits = 0
    dans_un_coffre = False
    jeu.attendre(3)
    for _ in range(9000):
        e = jeu.lire("hEtat")
        if e != ETATS["ETAT_COFFRE"]:
            dans_un_coffre = False
        if e == ETAT_EXPLORATION:
            # M1 : `fin` pose l'exploration, GARDE la partie (quelques images), puis le moteur peut lancer la scene finale (FinJeuControler) :
            # une exploration qui ne dure pas n'est pas la fin du script. On laisse a la scene le temps de partir avant de conclure.
            jeu.attendre(10)
            if jeu.lire("hEtat") == ETAT_EXPLORATION:
                break
            continue
        if e == ETATS["ETAT_CARNET"]:
            break                       # l'etoile du tresor (commande `tresor`) : l'appelant la lit et la ferme
        if e == ETATS["ETAT_CARTON"]:
            if jeu.lire("wEcPhase") == ECE["ECE_ATTENTE"]:
                j.evenements.append("carton")
                jeu.attendre(ECE["ECE_GARDE"] + 4)
                while jeu.lire("wEcVisible") != 1:
                    jeu.attendre(1)
                if "carton" in photos:
                    photo(jeu, photos["carton"])
                jeu.tenir("a", 3)
        elif e == ETATS["ETAT_FIN_MISSION"]:
            if jeu.lire("wFmPhase") == tm.FM_ATTENTE and jeu.lire("wFmGarde") == 0:
                j.evenements.append("fin_mission")
                j.ecrans_de_fin.append([tm.texte_rangee(jeu, r) for r in range(18)])
                if "fin_mission" in photos and photos["fin_mission"] and len(j.evenements) <= 3:
                    photo(jeu, photos["fin_mission"])
                    photos["fin_mission"] = None
                jeu.tenir("a", 3)
        elif e == ETATS["ETAT_COFFRE"]:
            sorte = jeu.lire("wCoffreSorte")
            if jeu.lire("wCoffrePhase") in (COF["COF_ATTENDRE"], COF["COF_FIN"]) and jeu.lire("wCoffreGardeA") == 0:
                if not dans_un_coffre:                  # un coffre = une fois, meme s'il attend A pendant plusieurs phases
                    dans_un_coffre = True
                    j.evenements.append("coffre")
                    j.coffres.append(sorte)
                if "coffre" in photos and photos["coffre"] and sorte == COF["COFFRE_BOIS"]:
                    photo(jeu, photos["coffre"])
                    photos["coffre"] = None
                if "coffre_dore" in photos and sorte == COF["COFFRE_DORE"]:
                    photo(jeu, photos["coffre_dore"])
                jeu.tenir("a", 2)
        elif e == ETATS["ETAT_FIN_EPISODE"]:
            if jeu.lire("wEcPhase") == ECE["ECE_ATTENTE"]:
                j.evenements.append("fin_episode")
                jeu.attendre(ECE["ECE_GARDE"] + 4)
                while jeu.lire("wEcVisible") != 1:
                    jeu.attendre(1)
                if "fin_episode" in photos:
                    photo(jeu, photos["fin_episode"])
                jeu.tenir("a", 3)
        elif e == ETAT_SCRIPT and jeu.lire("hBoite") == 1 and jeu.lire("wDlgPhase") in (DLG["DLG_ATTENTE"], DLG["DLG_CHOIX"]):
            lu = [l for l in tc.lignes(jeu) if l]
            if lu and (not j.boites_brutes or j.boites_brutes[-1] != lu):
                j.boites_brutes.append(lu)
                j.boites = retirer_les_offres(j.boites_brutes)
                if "boite" in photos and photos["boite"] == len(j.boites):
                    photo(jeu, photos["nom_boite"])
            if jeu.lire("wDlgPhase") == DLG["DLG_CHOIX"] and not lu:
                pass                                # la boite des reponses vient d'etre validee : deja effacee, on attend la suite
            elif jeu.lire("wDlgPhase") == DLG["DLG_CHOIX"] and est_la_question_du_changement(lu):
                jeu.attendre(tm.tc.GARDE + 3)
                if not changer:
                    tm.tc.presser(jeu, "down")      # « Non, je continue »
                tm.tc.presser(jeu, "a")
                j.changements += 1
            elif jeu.lire("wDlgPhase") == DLG["DLG_CHOIX"] and est_une_offre(lu):
                jeu.attendre(tm.tc.GARDE + 3)
                if j.offres < refus:
                    tm.tc.presser(jeu, "down")      # « Plus tard »
                tm.tc.presser(jeu, "a")
                j.offres += 1
            elif jeu.lire("wDlgPhase") == DLG["DLG_CHOIX"]:
                jeu.attendre(tm.tc.GARDE + 3)
                for _ in range(reponses[faits]):
                    tm.tc.presser(jeu, "down")
                tm.tc.presser(jeu, "a")
                faits += 1
                j.choix += 1
            else:
                jeu.tenir("a", 2)
        jeu.attendre(2)
    assert jeu.lire("hEtat") in (ETAT_EXPLORATION, ETATS["ETAT_CARNET"]), f"le jeu ne revient pas a l'exploration (hEtat={jeu.lire('hEtat')})"
    jeu.attendre(5)
    return j


def aborder(jeu, col, ligne):
    """Comme dd.parler (se tient contre le personnage dont le coin haut gauche est (col, ligne), le regarde, tape A), mais le script
    peut demarrer par un ecran plein cadre (le carton de l'episode) : on accepte aussi ETAT_CARTON."""
    x0, y0, t = col * 8, ligne * 8, 16
    candidats = [((x0 + t - 4, y0), GAUCHE), ((x0 - 12, y0), DROITE), ((x0, y0 + t - 8), HAUT), ((x0, y0 - 16), BAS)]
    coll = dd.collision(jeu)
    for but, regard in candidats:
        dx, dy = dd.DELTA[regard]
        avant = (but[0] - 4 * dx, but[1] - 4 * dy)
        if dd.libre(coll, *but) and dd.chemin(coll, jeu.position(), avant) is not None:
            assert dd.marcher(jeu, avant)
            assert dd.marcher(jeu, but)
            tc.ts.appuyer_a(jeu)
            jeu.attendre(5)
            assert jeu.lire("hEtat") in (ETAT_SCRIPT, ETATS["ETAT_CARTON"]), f"le personnage ({col}, {ligne}) n'a pas parle"
            return
    raise AssertionError(f"personne ne peut etre approche en ({col}, {ligne})")


def parler_a(jeu, perso, reponses=(), photos=None, refus=0, changer=False):
    aborder(jeu, *perso)
    return jouer(jeu, reponses, photos, refus=refus, changer=changer)


def lire_a(jeu, a_pied, d, reponses=(), photos=None):
    """Se tient sur `a_pied`, regarde vers d, tape A : un panneau ou le plan (declencheur mode=a) se lit."""
    tc.lire_zone(jeu, a_pied, d)
    return jouer(jeu, reponses, photos)


def boites(nom):
    return tc.attendues(nom)


def commence_par(j, *noms):
    """Les boites vues commencent par celles des textes `noms`, dans l'ordre (un texte a choix : sa derniere boite est suivie
    de la boite des reponses, qu'on saute). Rend les boites qui restent."""
    reste = list(j.boites)
    for nom in noms:
        voulu = boites(nom)
        assert reste[:len(voulu)] == voulu, f"{nom} : on attendait {voulu}, on a vu {reste[:len(voulu)]}"
        reste = reste[len(voulu):]
        if TEXTES.par_nom[nom].boites[-1].choix:
            reste = reste[1:]
    return reste


def propre(jeu, nom):
    return tc.drapeau(jeu, nom)


def etat_mission(jeu, m):
    return tm.lire_tab(jeu, "wMissionEtapes", m)


def eleve_chez_maman(rom=None, sym=None):
    """Un jeu neuf ou l'on joue Timothee, a SA place de depart (T72 : sa chambre chez maman). Les drapeaux sont ceux d'une partie neuve.
    On fait comme choix.asm : HerosPoser, puis ChgPoserRetour (la place), puis on charge l'ecran par une vraie transition."""
    if rom:
        jeu = Jeu(rom=rom, sym=sym)
        jeu.attendre(180)
    else:
        jeu = tt_.demarrer()
    appeler(jeu, "HerosPoser", A=HEROS["HEROS_ELEVE"])
    appeler(jeu, "ChgPoserRetour")      # pose hJoueurX, hJoueurY et le regard ; A = l'ecran (INT-10 chez maman)
    x, y = jeu.position()
    col, ligne = (x + 4) // 8, (y + 8) // 8
    tc.aller_dans(jeu, "INT_10", col, ligne)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION
    assert jeu.lire("wHerosJoue") == HEROS["HEROS_ELEVE"]
    return jeu


def aller_au_parvis(jeu):
    """De la chambre chez maman au parvis (MOU-05), a pied : la porte de la chambre, la piece de vie, la porte, le square, la rue."""
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "INT_09")
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "MOU_02")
    tc.par_le_bord(jeu, GAUCHE, 8, "MOU_03")
    tc.par_le_bord(jeu, HAUT, 68, "MOU_05")


def vers_la_cour(jeu):
    tc.par_le_bord(jeu, HAUT, 68, "MOU_06")
    tc.par_le_bord(jeu, HAUT, 68, "MOU_07")


def au_hall(jeu):
    tc.par_la_porte(jeu, tc.pos(4, 5), HAUT, "MOU_08")


def du_hall_a_la_cour(jeu):
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "MOU_07")


def au_self(jeu):
    tc.par_la_porte(jeu, tc.pos(14, 5), HAUT, "MOU_11")


def du_self_a_la_cour(jeu):
    tc.par_la_porte(jeu, tc.pos(9, 15), BAS, "MOU_07")


# ------------------------------------------------------------------ le grand test : tout l'episode
def test_l_episode_se_joue_en_entier(v):
    # jalon 4 : les episodes 2 a 6 ont leurs missions, la fin du jeu vient bien plus tard. Ce test rejoue la fin apres l'episode 1 sur
    # une COPIE ou ils n'en ont pas (le meme choix que test_fin_jeu.py).
    import atexit
    import shutil
    import tempfile
    import test_fin_jeu as tfj
    dossier = tempfile.mkdtemp(prefix="t77c_")
    atexit.register(shutil.rmtree, dossier, True)
    rom, sym = tfj.fabriquer_la_copie_de_l_aventure_courte(dossier)
    jeu = eleve_chez_maman(rom, sym)
    v.verifier("on commence chez maman, dans la chambre", jeu.lire("wEcranNum"), E["INT_10"])
    v.verifier("aucun episode en cours au depart", jeu.lire("wEpisodeEnCours"), te.EPISODE_AUCUN)
    aller_au_parvis(jeu)
    v.verifier("on est sur le parvis", jeu.lire("wEcranNum"), E["MOU_05"])

    # --- le panneau d'abord : la mission n'est pas commencee, c'est le panneau ordinaire (sans point)
    j = lire_a(jeu, tc.pos(9, 9), HAUT)
    v.verifier("avant l'episode, le panneau est l'ordinaire (rien n'est commence)", etat_mission(jeu, M1), 0)

    # --- Louane ouvre l'episode : carton, puis ses boites, puis la mission 1
    j = parler_a(jeu, LOUANE, photos={"carton": "T77-carton", "boite": 3, "nom_boite": "T77-parvis-louane"})
    v.verifier("Louane : le carton s'est montre", "carton" in j.evenements, True)
    v.verifier("Louane : ses boites, sans aucune question (SIMPL-A : parler lance la mission)", (commence_par(j, "visite_louane_debut"), j.offres, j.choix), ([], 0, 0))
    v.verifier("l'episode est en cours", jeu.lire("wEpisodeEnCours"), EP)
    v.verifier("la mission 1 est a l'etape 2 (Samia), un point : Louane a accueilli", (etat_mission(jeu, M1), jeu.lire("wPointsMission")), (2, 1))
    v.verifier("la mission 1 est commencee (drapeau)", propre(jeu, "visite_grille_pris"), True)

    # --- Ryan decouvre aussi
    j = parler_a(jeu, RYAN)
    v.verifier("Ryan decouvre le college lui aussi", commence_par(j, "visite_ryan"), [])

    # --- le panneau : on le lit, ce n'est plus une etape (SIMPL-A) : ni point, ni etape
    j = lire_a(jeu, tc.pos(9, 9), HAUT, photos={"boite": 1, "nom_boite": "T77-parvis-panneau"})
    v.verifier("le panneau : son texte seulement", commence_par(j, "visite_panneau"), [])
    v.verifier("le panneau ne change ni l'etape ni les points", (etat_mission(jeu, M1), jeu.lire("wPointsMission")), (2, 1))

    # --- Samia, a la grille
    vers_la_cour_depuis_parvis = tc.par_le_bord(jeu, HAUT, 68, "MOU_06")
    j = parler_a(jeu, SAMIA, photos={"boite": 1, "nom_boite": "T77-grille-samia"})
    v.verifier("Samia", commence_par(j, "visite_samia", "visite_samia_malo"), [])
    v.verifier("etape 3 apres Samia", etat_mission(jeu, M1), 3)
    v.verifier("deux points apres Samia", jeu.lire("wPointsMission"), 2)

    # --- Malo, dans la cour : une question (la reponse 1, « deux portes »), la fin de la mission 1, le coffre de bois
    tc.fixer(jeu, "foot_fini")          # « Tir au but » (Malo le propose d'abord a qui n'a aucune mission en cours) : fait, ce test parle de la visite
    tc.fixer(jeu, "vest_fini")          # « Le vestiaire » (Malo le propose ensuite) : fait aussi
    tc.par_le_bord(jeu, HAUT, 68, "MOU_07")
    j = parler_a(jeu, MALO, reponses=[1], photos={"boite": 3, "nom_boite": "T77-cour-malo", "fin_mission": "T77-fin-mission-1",
                                                  "coffre": "T77-coffre-mission-1"})
    v.verifier("Malo : la question, la reponse, la fin, puis « Partie gardee. »",
               commence_par(j, "visite_malo_cour", "visite_cour_portes", "visite_cour_fin"), [["Partie gardée."]])
    v.verifier("la mission 1 est finie", etat_mission(jeu, M1), FINIE)
    # T94 : l'ecran de fin de l'eleve ne note pas : ni etoiles (donc aucune palette or), ni niveau, ni signature d'adulte ;
    # il dit CE QU'IL A FAIT (le bilan de donnees/missions/visite.txt), a la rangee de l'eleve
    ecran = " ".join(j.ecrans_de_fin[0])
    v.verifier("fin de mission de l'eleve : ni « Cheffe », ni « Marchand », ni niveau, ni « travail »",
               [m for m in ("Cheffe", "Marchand", "Excellent", "Bon travail", "correct", "travail") if m in ecran], [])
    v.verifier("fin de mission de l'eleve : l'en-tete et le titre restent", (j.ecrans_de_fin[0][1].strip(), j.ecrans_de_fin[0][3].strip()),
               (texte_source("fin_mission.asm", "FmTexteEntete")[0], "Passer la grille"))
    v.verifier("fin de mission de l'eleve : son bilan (ce qu'il a fait), a la rangee de l'eleve",
               [j.ecrans_de_fin[0][FMC["FM_RANGEE_BILAN_ELEVE"] + i].strip() for i in range(3)],
               ["Tu as tout vu :", "le collège est", "un vrai lieu."])
    v.verifier("fin de mission de l'eleve : aucune etoile (rangees 5 et 6 vides)", (j.ecrans_de_fin[0][5].strip(), j.ecrans_de_fin[0][6].strip()),
               ("", ""))
    v.verifier("mission 1 : niveau 3 (trois points donnes, aucun retire)", tm.lire_tab(jeu, "wMissionNiveaux", M1), 3)
    v.verifier("l'ecran de fin de mission puis le coffre", [e for e in j.evenements if e != "carton"][:2], ["fin_mission", "coffre"])
    v.verifier("le coffre de la mission est de bois", j.coffres, [COF["COFFRE_BOIS"]])

    # --- Malo donne la mission 2
    j = parler_a(jeu, MALO)
    v.verifier("Malo donne les cinq lieux", commence_par(j, "visite_malo_lieux"), [])
    v.verifier("la mission 2 est commencee, etape 1", (etat_mission(jeu, M2), propre(jeu, "visite_lieux_pris")), (1, True))
    v.verifier("les points de la mission 2 repartent de zero", jeu.lire("wPointsMission"), 0)

    # --- le hall : Karim (vie scolaire), puis le plan : on le lit, aucune question
    au_hall(jeu)
    j = parler_a(jeu, KARIM, photos={"boite": 1, "nom_boite": "T77-hall-karim"})
    v.verifier("Karim", commence_par(j, "visite_karim"), [])
    v.verifier("lieu 1 : la vie scolaire", propre(jeu, "visite_vs"), True)
    v.verifier("agenda : apres Karim, le plan (etape 2)", etat_mission(jeu, M2), 2)
    j = lire_a(jeu, tc.pos(12, 10), HAUT, photos={"boite": 3, "nom_boite": "T77-hall-plan"})
    v.verifier("le plan : on le lit, aucune question, aucune reponse a donner", (commence_par(j, "visite_plan"), j.choix), ([], 0))
    v.verifier("les trois lieux du plan", [propre(jeu, n) for n in ("visite_infirmerie", "visite_cdi", "visite_toilettes")],
               [True, True, True])
    v.verifier("4 points (vie scolaire + 3 lieux du plan)", jeu.lire("wPointsMission"), 4)
    v.verifier("agenda : apres le plan, Lila au self (etape 3)", etat_mission(jeu, M2), 3)
    v.verifier("il reste le self : la mission n'est pas finie", (propre(jeu, "visite_lieux_tout"), propre(jeu, "visite_lieux_fini")), (False, False))

    # --- le self : Lila, lieu 5 : la mission FINIT ICI (plus de retour chez Malo) : le plan plie, la fin de mission, le coffre de bois,
    #     la scene du bus, la fin d'episode, le coffre DORE
    du_hall_a_la_cour(jeu)
    au_self(jeu)
    j = parler_a(jeu, LILA, photos={"fin_mission": "T77-fin-mission-2", "coffre": "T77-coffre-mission-2",
                                    "fin_episode": "T77-fin-episode", "coffre_dore": "T77-coffre-dore",
                                    "boite": 5, "nom_boite": "T77-cour-bus"})
    # T85 : l'episode 1 est le seul de l'eleve avec des missions : apres lui, la fin du jeu (fin douce, lettre en six boites, puis l'etoile)
    fin_du_jeu = [b for b in boites("fin_douce")] + [b for b in tc.attendues("lettre_a") + tc.attendues("lettre_b")]
    v.verifier("Lila, le plan plie, la scene du bus, puis la fin douce et la lettre (T85)",
               commence_par(j, "visite_lila", "visite_tout_trouve", "visite_fin_bus"), fin_du_jeu)
    v.verifier("cinq points", jeu.lire("wPointsMission"), 5)
    etoile = False                              # la commande `tresor` ferme le script, PUIS ouvre l'etoile : on la lit jusqu'au bout
    for _ in range(400):
        if jeu.lire("hEtat") == ETATS["ETAT_CARNET"]:
            etoile = True
            jeu.tenir("a", 2)
        elif etoile and jeu.lire("hEtat") == ETAT_EXPLORATION:
            break
        jeu.attendre(2)
    v.verifier("l'etoile s'est ouverte puis fermee", etoile, True)
    v.verifier("l'ordre : fin de mission, coffre, (scene du bus), fin d'episode, coffre",
               j.evenements, ["fin_mission", "coffre", "fin_episode", "coffre"])
    v.verifier("le premier coffre est de bois, le dernier est DORE", j.coffres, [COF["COFFRE_BOIS"], COF["COFFRE_DORE"]])
    v.verifier("la mission 2 est finie", etat_mission(jeu, M2), FINIE)
    v.verifier("mission 2 : niveau 3 (cinq points, une erreur au plan n'en a retire aucun)",
               tm.lire_tab(jeu, "wMissionNiveaux", M2), 3)
    v.verifier("l'episode est termine : plus d'episode en cours", jeu.lire("wEpisodeEnCours"), te.EPISODE_AUCUN)
    v.verifier("l'episode est marque termine (le bit de son rang)", te.termines(jeu), te.bits_du_rang(1))
    v.verifier("le jeu est revenu a l'exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    # la partie est gardee : on eteint comme une vraie console et on relit la memoire de sauvegarde
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(10)
    jeu2.fin()
    v.verifier("la memoire de sauvegarde n'est pas vide", any(ram), True)
    jeu.fin()


# ------------------------------------------------------------------ se tromper, et l'ordre libre
def etat_apres_la_mission_1(jeu):
    """Pose, sans jouer, ce que la mission 1 laisse derriere elle : ses drapeaux, sa mission finie, l'episode en cours."""
    for n in DRAPEAUX_M1:
        tc.fixer(jeu, n)
    m = jeu.pb.memory
    m[jeu.adresse("wMissionEtapes") + M1] = FINIE
    m[jeu.adresse("wMissionNiveaux") + M1] = 3
    m[jeu.adresse("wEpisodeEnCours")] = EP
    tc.fixer(jeu, "foot_fini")          # « Tir au but » : Malo ne le propose pas ici (ces tests parlent de la visite)
    tc.fixer(jeu, "vest_fini")          # « Le vestiaire » : idem


def test_les_cinq_lieux_vont_dans_n_importe_quel_ordre_sans_aucune_question(v):
    """CINQ-LIEUX : aucune question, aucune mauvaise reponse possible ; Malo demande « Oui / Plus tard » ; la mission finit sur place."""
    jeu = eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    etat_apres_la_mission_1(jeu)
    j = parler_a(jeu, MALO, refus=1)
    v.verifier("Malo DEMANDE : « Plus tard » ne commence rien", (j.offres, propre(jeu, "visite_lieux_pris"), etat_mission(jeu, M2)), (1, False, 0))
    v.verifier("... il dit « Pas de souci »", [b for b in j.boites_brutes if b[0] == "Pas de souci."] != [], True)
    j = parler_a(jeu, MALO)
    v.verifier("Malo redemande, on dit oui : il donne la mission 2", commence_par(j, "visite_malo_lieux"), [])
    v.verifier("mission 2 commencee", etat_mission(jeu, M2), 1)
    j = parler_a(jeu, MALO)
    v.verifier("Malo redit ou est le plan tant que tout n'est pas trouve", commence_par(j, "visite_malo_rappel"), [])
    # le self D'ABORD
    au_self(jeu)
    j = parler_a(jeu, LILA)
    v.verifier("Lila", commence_par(j, "visite_lila"), [])
    j = parler_a(jeu, LILA)
    v.verifier("Lila, une 2e fois : elle ne redonne rien", commence_par(j, "visite_lila_deja"), [])
    v.verifier("un seul point pour le self", jeu.lire("wPointsMission"), 1)
    v.verifier("agenda : le self d'abord, l'agenda nomme encore Karim (etape 1)", etat_mission(jeu, M2), 1)
    du_self_a_la_cour(jeu)
    au_hall(jeu)
    # le plan AVANT Karim : on le lit, aucune question
    j = lire_a(jeu, tc.pos(12, 10), HAUT)
    v.verifier("le plan : la lecture seulement, aucune question", (commence_par(j, "visite_plan"), j.choix), ([], 0))
    v.verifier("quatre points : le self et les trois lieux du plan", jeu.lire("wPointsMission"), 4)
    v.verifier("il manque Karim : la mission attend encore", (propre(jeu, "visite_lieux_tout"), etat_mission(jeu, M2)), (False, 1))
    j = lire_a(jeu, tc.pos(12, 10), HAUT)
    v.verifier("relire le plan : la lecture seulement, aucun point de plus", (commence_par(j, "visite_plan"), jeu.lire("wPointsMission")), ([], 4))
    # Karim EN DERNIER : les cinq sont trouves, la mission finit ICI
    j = parler_a(jeu, KARIM)
    v.verifier("Karim, puis la fin de la mission, le bus, la fin d'episode (d'autres episodes existent : pas la fin du jeu)",
               (commence_par(j, "visite_karim", "visite_tout_trouve", "visite_fin_bus"), j.evenements[:4]),
               ([], ["fin_mission", "coffre", "fin_episode", "coffre"]))
    v.verifier("les cinq lieux : mission finie, niveau 3", (etat_mission(jeu, M2), tm.lire_tab(jeu, "wMissionNiveaux", M2)), (FINIE, 3))
    jeu.fin()


def test_un_personnage_croise_avant_louane_ouvre_la_visite_et_l_ordre_est_libre(v):
    jeu = eleve_chez_maman()
    tc.fixer(jeu, "foot_fini")          # « Tir au but » (test_foot.py) : Malo ne le propose pas ici
    tc.fixer(jeu, "vest_fini")          # « Le vestiaire » (test_vestiaire.py) : idem
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    j = parler_a(jeu, MALO)
    v.verifier("Malo, croise le premier, ouvre l'episode : le carton se montre", "carton" in j.evenements, True)
    v.verifier("... puis il dit d'aller voir Samia (pas de question avant)", (commence_par(j, "visite_malo_manque_samia"), j.offres, j.choix), ([], 0, 0))
    v.verifier("l'episode et la mission 1 sont commences : etape 2 (Samia), un point", (jeu.lire("wEpisodeEnCours"), etat_mission(jeu, M1), jeu.lire("wPointsMission")), (EP, 2, 1))
    j = parler_a(jeu, MALO)
    v.verifier("Malo, une 2e fois : toujours Samia d'abord, aucun point de plus", (commence_par(j, "visite_malo_manque_samia"), jeu.lire("wPointsMission")), ([], 1))
    tc.par_le_bord(jeu, BAS, 68, "MOU_06")
    j = parler_a(jeu, SAMIA)
    v.verifier("Samia, avant Louane : son texte, qui dit d'aller voir Malo ; deux points, etape 3", (commence_par(j, "visite_samia", "visite_samia_malo"), jeu.lire("wPointsMission"),
                                                                        etat_mission(jeu, M1)), ([], 2, 3))
    tc.par_le_bord(jeu, HAUT, 68, "MOU_07")
    j = parler_a(jeu, MALO, reponses=[2])
    v.verifier("Malo : la question, la 3e reponse, la fin", commence_par(j, "visite_malo_cour", "visite_cour_grand", "visite_cour_fin"),
               [["Partie gardée."]])
    v.verifier("mission 1 finie, niveau 3", (etat_mission(jeu, M1), tm.lire_tab(jeu, "wMissionNiveaux", M1)), (FINIE, 3))
    jeu.fin()


# ------------------------------------------------------------------ un ecran, plusieurs epoques
def test_la_visite_finie_les_personnages_reprennent_leurs_textes_de_la_rentree(v):
    jeu = eleve_chez_maman()
    for n in DRAPEAUX_M1 + DRAPEAUX_M2 + ("oser_fini", "plateau_fini", "parler_fini", "retard_fini", "quatre_fini", "aider_fini", "karate_fini", "foot_fini", "vest_fini",
          "plan_fini", "rythme_fini", "roles_fini", "pain_fini"):     # episode 9 (25 nov. 2026) : leurs offres sont finies ici aussi ; paquet A : Karim, Lila et Samia portent une mission, finie ici
        tc.fixer(jeu, n)
    m = jeu.pb.memory
    for k in (M1, M2):
        m[jeu.adresse("wMissionEtapes") + k] = FINIE
    tc.aller_dans(jeu, "MOU_05", 9, 13)
    tc.dit(v, "apres la visite : Louane", jeu, LOUANE[0], LOUANE[1], "college_louane_parvis", reponse=0, suite="college_louane_moi_aussi")
    tc.dit(v, "apres la visite : Ryan", jeu, RYAN[0], RYAN[1], "college_ryan_parvis")
    tc.lu_a_la_zone(v, "apres la visite : le panneau", jeu, tc.pos(9, 9), HAUT, "college_panneau")
    tc.aller_dans(jeu, "MOU_06", 9, 15)
    tc.dit(v, "apres la visite : Samia", jeu, SAMIA[0], SAMIA[1], "college_samia_grille")
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    tc.dit(v, "apres la visite : Malo", jeu, MALO[0], MALO[1], "college_malo_cour")
    tc.aller_dans(jeu, "MOU_08", 9, 15)
    tc.dit(v, "apres la visite : Karim", jeu, KARIM[0], KARIM[1], "college_karim_hall")
    tc.lu_a_la_zone(v, "apres la visite : le plan", jeu, tc.pos(12, 10), HAUT, "college_plan")
    tc.aller_dans(jeu, "MOU_11", 9, 15)
    tc.dit(v, "apres la visite : Lila", jeu, LILA[0], LILA[1], "college_lila_self")
    v.verifier("aucun episode ne s'est ouvert tout seul", jeu.lire("wEpisodeEnCours"), te.EPISODE_AUCUN)
    jeu.fin()


# ------------------------------------------------------------------ les textes
def test_les_textes_de_la_visite_respectent_les_regles_d_ecriture(v):
    mes_textes = [t for t in TEXTES.par_nom if t.startswith("visite_")]
    v.verifier("les textes de la visite existent", len(mes_textes) >= 20, True)
    medicaux = []
    chronos = []
    for nom in mes_textes:
        for b in TEXTES.par_nom[nom].boites:
            plat = " ".join(b.lignes)
            if MOTS_INTERDITS.search(plat):
                medicaux.append((nom, plat))
            if re.search(r"vite|d[ée]p[êe]che|chrono|temps limit|secondes", plat, re.I):
                chronos.append((nom, plat))
    v.verifier("aucun mot medical, aucun service, aucune question sur le suivi", medicaux, [])
    v.verifier("aucun chronometre, aucune pression", chronos, [])
    # « tous les CM2 decouvrent » : Louane, Ryan, Lila le disent, pas Timothee seul
    for nom in ("visite_louane_debut", "visite_ryan", "visite_lila"):
        plat = " ".join(" ".join(b.lignes) for b in TEXTES.par_nom[nom].boites).lower()
        v.verifier(f"{nom} : un autre CM2 decouvre aussi", bool(re.search(r"jamais|premi[èe]re fois|tout le monde|personne", plat)), True)
    # CINQ-LIEUX : plus aucune question au plan du hall (le plan se lit, c'est tout)
    v.verifier("aucun texte « visite_q_ » : le plan ne pose plus de question", [n for n in mes_textes if n.startswith("visite_q_")], [])
    for nom in mes_textes:
        v.verifier(f"{nom} : aucune boite de choix (seul Malo, dans la cour, demande, via propositions.txt)",
                   [b for b in TEXTES.par_nom[nom].boites if b.choix and nom not in ("visite_malo_cour",)], [])
    # lignes de 18 caracteres au plus
    for nom in mes_textes + ["offre_malo", "offre_malo_non", "changer_mission"]:
        v.verifier(f"{nom} : lignes de 18 caracteres au plus",
                   [l for b in TEXTES.par_nom[nom].boites for l in b.lignes if len(l) > 18], [])


# ------------------------------------------------------------------ « Refaire une journee »
def test_refaire_la_visite_la_remet_au_depart_et_se_rejoue_avec_les_memes_scripts(v):
    """Une visite finie se rejoue : « Rejouer » baisse les drapeaux des deux missions, pose le heros a leur `depart`, et Louane
    recommence la mission 1 par le MEME script (les drapeaux seuls disent ou l'on en est : aucun drapeau « a part »)."""
    jeu = eleve_chez_maman()
    for n in DRAPEAUX_M1 + DRAPEAUX_M2:
        tc.fixer(jeu, n)
    m = jeu.pb.memory
    for k in (M1, M2):
        m[jeu.adresse("wMissionEtapes") + k] = FINIE
        m[jeu.adresse("wMissionNiveaux") + k] = 3
    m[jeu.adresse("wEpisodesTermines")] |= 1                    # le rang 1 : l'episode est fini
    r = appeler(jeu, "RejouerEpisode", A=EP)
    v.verifier("l'episode se rejoue", r["carry"], False)
    for _ in range(600):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            break
        jeu.pb.tick(1)
    jeu.attendre(8)
    v.verifier("tous les drapeaux des deux missions sont tombes",
               [propre(jeu, n) for n in DRAPEAUX_M1 + DRAPEAUX_M2], [False] * (len(DRAPEAUX_M1) + len(DRAPEAUX_M2)))
    v.verifier("on recommence sur le parvis, a la case de depart de la mission 1 (donnees/missions/visite.txt)",
               (jeu.lire("wEcranNum"), jeu.position()), (E["MOU_05"], tc.pos(9, 12)))
    j = parler_a(jeu, LOUANE)
    v.verifier("Louane recommence la mission 1 comme la premiere fois", commence_par(j, "visite_louane_debut"), [])
    v.verifier("la mission 1 est de nouveau en cours (etape 2 : Samia)", (etat_mission(jeu, M1), propre(jeu, "visite_grille_pris")), (2, True))
    jeu.fin()
