"""T92 (#206) : « Rallumer la console doit rendre la partie la ou on l'a laissee ».

AVANT T92, la partie n'etait gardee qu'a la fin d'une mission, aux ecrans d'episode, au coffre, a un changement de personnage ou
sur SELECT. Un drapeau pose, une etape franchie, un lieu trouve : rien n'etait garde. Maintenant LancerScript note un repere de
l'avancement (NoterRepere) et la fin du script (CmdFin) le relit (SauverSiChange) : s'il a change, SauverPartie est appelee.

Chaque test JOUE pour de vrai (comme test_visite.py : on marche, on parle, on lit le plan), ETEINT la console au bon moment
(on recupere la memoire de sauvegarde, comme le fichier .ram d'une cartouche a pile), la RALLUME avec ce contenu, et compare ce que
le jeu a repris avec ce qu'il avait juste avant d'eteindre : l'ecran, la place, le regard, la mission en cours, son etape, ses
points, les tables des etapes, les drapeaux de la visite. Trois moments :
  1. PENDANT la mission 1 : Samia a accueilli l'eleve (etape 3, deux points) (SIMPL-A : le panneau n'est plus une etape) ;
  2. ENTRE les deux missions : la mission 1 est finie, Malo vient de donner la mission 2 (etape 1) ;
  3. APRES 4 LIEUX SUR 5 : la vie scolaire et les trois lieux du plan sont trouves, il manque le self.
Un quatrieme test COMPTE les ecritures dans la cartouche (OuvrirSauvegarde) : parler sans rien changer n'ecrit rien, lire le panneau
n'ecrit rien non plus (SIMPL-A : il ne change plus rien), parler a Samia une premiere fois ecrit une fois, lui reparler n'ecrit plus.
Aucun numero du jeu n'est recopie : etats, drapeaux, missions, places d'octets sont lus dans les sources et dans le fichier .sym.
"""
import os

from outils import RACINE, Jeu, lire_constantes
import test_college as tc
import test_visite as tv

SRC = os.path.join(RACINE, "src")
MAX = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
TOUS_LES_DRAPEAUX = tv.DRAPEAUX_M1 + tv.DRAPEAUX_M2


def octets(jeu, nom, n):
    return list(jeu.pb.memory[jeu.adresse(nom):jeu.adresse(nom) + n])


def etat(jeu):
    """Tout ce que la reprise doit rendre : ou l'on est, et ou l'on en est de la mission."""
    return {
        "ecran": jeu.lire("wEcranNum"),
        "episode": jeu.lire("wEpisodeEnCours"),
        "mission": jeu.lire("wMissionEnCours"),
        "etape": jeu.lire("wMissionEtape"),
        "points": jeu.lire("wPointsMission"),
        "etapes": octets(jeu, "wMissionEtapes", MAX),
        "drapeaux": {n: tv.propre(jeu, n) for n in TOUS_LES_DRAPEAUX},
    }


def place(jeu):
    return {"position": jeu.position(), "regard": jeu.lire("hDirection")}


def eteindre_et_rallumer(jeu):
    """On eteint la console (la memoire de sauvegarde est recuperee), on la rallume avec ce contenu, on laisse le demarrage finir."""
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    return jeu2


def comparer(v, moment, avant, place_avant, jeu2):
    v.verifier(f"{moment} : apres extinction, meme ecran, meme mission, meme etape, memes points, memes tables, memes drapeaux",
               etat(jeu2), avant)
    v.verifier(f"{moment} : apres extinction, meme place et meme regard", place(jeu2), place_avant)


def jeu_apres_la_mission_1_et_la_mission_2_donnee():
    """Un eleve dans la cour, mission 1 finie (posee comme test_visite le fait), puis Malo donne la mission 2 en parlant."""
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    tv.etat_apres_la_mission_1(jeu)
    tv.parler_a(jeu, tv.MALO)
    return jeu


# ---------- 1. pendant la mission 1 ----------

def test_eteindre_apres_samia_reprend_a_l_etape_3(v):
    jeu = tv.eleve_chez_maman()
    tv.aller_au_parvis(jeu)
    tv.parler_a(jeu, tv.LOUANE)
    v.verifier("Louane a ouvert la visite : etape 2 (Samia), un point", (tv.etat_mission(jeu, tv.M1), jeu.lire("wPointsMission")), (2, 1))
    tc.par_le_bord(jeu, tv.HAUT, 68, "MOU_06")
    tv.parler_a(jeu, tv.SAMIA)
    v.verifier("Samia a accueilli : etape 3 (Malo), deux points",
               (tv.etat_mission(jeu, tv.M1), jeu.lire("wPointsMission")), (3, 2))
    avant, ou = etat(jeu), place(jeu)
    jeu2 = eteindre_et_rallumer(jeu)
    comparer(v, "pendant la mission 1", avant, ou, jeu2)
    v.verifier("pendant la mission 1 : le drapeau de Samia est toujours leve, l'etape est toujours la 3",
               (tv.propre(jeu2, "visite_samia"), tv.etat_mission(jeu2, tv.M1)), (True, 3))
    jeu2.fin()


# ---------- 2. entre les deux missions ----------

def test_eteindre_quand_la_mission_2_vient_de_commencer_la_reprend(v):
    jeu = jeu_apres_la_mission_1_et_la_mission_2_donnee()
    v.verifier("Malo a donne la mission 2 : etape 1, mission 1 finie",
               (tv.etat_mission(jeu, tv.M2), tv.propre(jeu, "visite_lieux_pris"), tv.etat_mission(jeu, tv.M1)), (1, True, tv.FINIE))
    avant, ou = etat(jeu), place(jeu)
    jeu2 = eteindre_et_rallumer(jeu)
    comparer(v, "entre les deux missions", avant, ou, jeu2)
    v.verifier("entre les deux missions : la mission 2 est commencee, la mission 1 reste finie",
               (tv.etat_mission(jeu2, tv.M2), tv.etat_mission(jeu2, tv.M1)), (1, tv.FINIE))
    jeu2.fin()


# ---------- 3. apres 4 lieux sur 5 ----------

def test_eteindre_apres_quatre_lieux_sur_cinq_les_garde(v):
    jeu = jeu_apres_la_mission_1_et_la_mission_2_donnee()
    tv.au_hall(jeu)
    tv.parler_a(jeu, tv.KARIM)
    tv.lire_a(jeu, tc.pos(12, 10), tv.HAUT, reponses=[1, 0, 0, 0])
    lieux = ("visite_vs", "visite_infirmerie", "visite_cdi", "visite_toilettes", "visite_self")
    v.verifier("quatre lieux sur cinq : la vie scolaire et les trois du plan, pas le self",
               [tv.propre(jeu, n) for n in lieux], [True, True, True, True, False])
    v.verifier("quatre points, mission 2 a l etape 3 (T95 : l agenda nomme Lila, au self)", (jeu.lire("wPointsMission"), tv.etat_mission(jeu, tv.M2)), (4, 3))
    avant, ou = etat(jeu), place(jeu)
    jeu2 = eteindre_et_rallumer(jeu)
    comparer(v, "apres 4 lieux sur 5", avant, ou, jeu2)
    v.verifier("apres 4 lieux sur 5 : les quatre lieux sont gardes, le self reste a trouver",
               [tv.propre(jeu2, n) for n in lieux], [True, True, True, True, False])
    v.verifier("apres 4 lieux sur 5 : quatre points", jeu2.lire("wPointsMission"), 4)
    jeu2.fin()


# ---------- 4. on n'ecrit que quand quelque chose a avance ----------

def test_on_n_ecrit_dans_la_cartouche_que_si_la_partie_a_avance(v):
    jeu = tv.eleve_chez_maman()
    tv.aller_au_parvis(jeu)
    tv.parler_a(jeu, tv.LOUANE)
    compte = {"n": 0}

    def ouvre(_):
        compte["n"] += 1

    jeu.pb.hook_register(*jeu.symboles["OuvrirSauvegarde"], ouvre, None)
    tv.parler_a(jeu, tv.RYAN)
    v.verifier("parler a Ryan ne change rien : aucune ecriture dans la cartouche", compte["n"], 0)
    tv.lire_a(jeu, tc.pos(9, 9), tv.HAUT)
    v.verifier("lire le panneau ne change plus rien (SIMPL-A) : aucune ecriture", compte["n"], 0)
    tc.par_le_bord(jeu, tv.HAUT, 68, "MOU_06")
    tv.parler_a(jeu, tv.SAMIA)
    v.verifier("parler a Samia (drapeau, etape, point) : une ecriture, et une seule", compte["n"], 1)
    tv.parler_a(jeu, tv.SAMIA)
    v.verifier("lui reparler ne change rien : toujours une seule ecriture", compte["n"], 1)
    jeu.fin()
