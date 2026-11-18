"""T66 : fermer les trous de la sauvegarde et de la reprise (src/sauvegarde.asm, changement.asm, rejouer.asm, missions.asm).

Chaque test eteint la console (on recupere la memoire de sauvegarde, comme le fichier .ram d'une cartouche a pile), la rallume
avec ce contenu, et regarde ce que le jeu a repris :
  - la fin de mission garde la partie TOUTE SEULE (SauverFinMission), sans SELECT ni commande `sauver` ;
  - une sauvegarde simple (SauverPartie) garde les deux tables des missions, SANS changer de personnage ;
  - l'episode en cours est relu a la reprise : on reprend a la meme mission ;
  - un rejeu en cours est garde : le retour n'est pas perdu et la fin donne un jeton, pas un vrai coffre ;
  - le temps de jeu compte (une seconde = 60 images), pas sur l'ecran titre, et se garde ;
  - une sauvegarde ecrite avant T66 (les deux octets du rejeu a zero) est relue sans rejeu, la version du format ne change pas.
Aucun numero du jeu n'est recopie : etats, commandes, tailles et places des octets sont lus dans src/.
"""
import os

from outils import RACINE, Jeu, lire_constantes
from test_ecran import appeler
import test_changement as tcg
import test_coffre_branchement as tcb
import test_missions as tm
import test_rejouer as tr
import test_episodes as te
import test_sauvegarde as tsv

SRC = os.path.join(RACINE, "src")
SV = tsv.SV
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+|MISSION_[A-Z]+|MISSIONS_MAX")
MISSION_AUCUNE, MISSION_FINIE, MAX = SC["MISSION_AUCUNE"], SC["MISSION_FINIE"], SC["MISSIONS_MAX"]
EPISODE_AUCUN = te.EPISODE_AUCUN
COPIE_A, COPIE_B, TAILLE = tsv.COPIE_A, tsv.COPIE_B, tsv.TAILLE
M1, M2, EP_ESSAI = te.M1, te.M2, te.EP_ESSAI


def poke(jeu, nom, valeur, i=0):
    jeu.pb.memory[jeu.adresse(nom) + i] = valeur


def octets(jeu, nom, n):
    return list(jeu.pb.memory[jeu.adresse(nom):jeu.adresse(nom) + n])


def rallumer(ram, images=200):
    jeu = Jeu(ram=ram)
    jeu.attendre(images)
    return jeu


def attendre_etat(jeu, etat, limite=900):
    for _ in range(limite):
        if jeu.lire("hEtat") == etat:
            return
        jeu.pb.tick(1)
    raise AssertionError(f"l'etat {etat} n'arrive pas (etat {jeu.lire('hEtat')}) apres {limite} images")


def attente_du_bilan(jeu):
    """Fait defiler l'ecran de fin de mission jusqu'a l'attente de A, puis tape A : le coffre prend la main (T46)."""
    assert tm.attendre_ecran(jeu, tm.FM_ATTENTE), "l'ecran de fin n'est jamais arrive a l'attente"
    jeu.attendre(30)
    jeu.tenir("a", 3)
    attendre_etat(jeu, ETATS["ETAT_COFFRE"], 120)


# ---------- 1. la fin de mission garde la partie toute seule ----------

def test_la_fin_de_mission_garde_la_partie_toute_seule(v):
    """Une mission se finit, le joueur appuie sur A sur le bilan : on eteint des que le coffre apparait (avant sa propre
    sauvegarde, avant toute commande `sauver`). La mission finie, son appreciation et le heros sont dans la cartouche."""
    e = tm.essai(SC["SC_MISSION"], M1, SC["SC_POINTS"], 4, SC["SC_FINMISSION"], SC["SC_FIN"])
    jeu = e.jeu
    attente_du_bilan(jeu)
    niveau = tm.lire_tab(jeu, "wMissionNiveaux", M1)
    v.verifier("le bilan vient de se fermer : la mission est finie et notee", (tm.lire_tab(jeu, "wMissionEtapes", M1), niveau > 0),
               (MISSION_FINIE, True))
    ram = jeu.eteindre()
    v.verifier("dans la cartouche, copie A : la signature BRIG est la (une sauvegarde a eu lieu)",
               bytes(ram[COPIE_A:COPIE_A + 4]), b"BRIG")
    jeu2 = rallumer(ram)
    v.verifier("apres extinction : la mission est finie, avec son appreciation",
               (tm.lire_tab(jeu2, "wMissionEtapes", M1), tm.lire_tab(jeu2, "wMissionNiveaux", M1)), (MISSION_FINIE, niveau))
    v.verifier("apres extinction : plus de mission en cours", jeu2.lire("wMissionEnCours"), MISSION_AUCUNE)
    jeu2.fin()


# ---------- 2. une sauvegarde simple garde les tables des missions ----------

def test_une_sauvegarde_simple_garde_les_tables_sans_changer_de_personnage(v):
    jeu = tr.demarrer()
    tr.ecrire(jeu, "wMissionEtapes", MISSION_FINIE, 0)
    tr.ecrire(jeu, "wMissionEtapes", MISSION_FINIE, MAX - 1)
    tr.ecrire(jeu, "wMissionNiveaux", 2, 0)
    tr.ecrire(jeu, "wMissionNiveaux", 3, MAX - 1)
    tr.ecrire(jeu, "wMissionEtapes", 5, 7)                       # une mission laissee a l'etape 5
    appeler(jeu, "SauverPartie")
    etapes, niveaux = octets(jeu, "wMissionEtapes", MAX), octets(jeu, "wMissionNiveaux", MAX)
    ram = jeu.eteindre()
    bloc = COPIE_A + SV["SVC_TAILLE"]
    v.verifier("copie A : les 40 etapes puis les 40 niveaux, a la suite (SVP_ETAPES + SVP_APPRECIATIONS)",
               list(ram[bloc + SV["SVP_ETAPES"]:bloc + SV["SVP_ETAPES"] + 2 * MAX]), etapes + niveaux)
    jeu2 = rallumer(ram)
    v.verifier("apres extinction : les etapes sont relues", octets(jeu2, "wMissionEtapes", MAX), etapes)
    v.verifier("apres extinction : les appreciations sont relues", octets(jeu2, "wMissionNiveaux", MAX), niveaux)
    jeu2.fin()


# ---------- 3. l'episode en cours est relu ----------

def test_l_episode_en_cours_est_relu_a_la_reprise(v):
    """Un episode en cours avec sa premiere mission finie : apres extinction, il est toujours en cours et attend la seconde.
    Puis la seconde est finie aussi : il attend plus rien (etape = nombre de missions)."""
    jeu = tr.demarrer()
    poke(jeu, "wEpisodeEnCours", EP_ESSAI)
    poke(jeu, "wMissionEtapes", MISSION_FINIE, M1)
    appeler(jeu, "EpisodeMettreAJour")
    avant = te.etat_episode(jeu)
    v.verifier("avant l'extinction : l'episode attend sa seconde mission", avant, {"en_cours": EP_ESSAI, "etape": 1, "attendue": M2})
    appeler(jeu, "SauverPartie")
    ram = jeu.eteindre()
    v.verifier("dans la cartouche : le numero d'episode est range (SVP_EPISODE_NUM)",
               ram[COPIE_A + SV["SVC_TAILLE"] + SV["SVP_EPISODE_NUM"]], EP_ESSAI)
    jeu2 = rallumer(ram)
    v.verifier("apres extinction : meme episode, meme mission attendue", te.etat_episode(jeu2), avant)
    # la partie est reprise pour de bon : la mission attendue est permise, l'autre non
    v.verifier("la seconde mission est permise", appeler(jeu2, "EpisodeMissionPermise", A=M2)["carry"], False)
    v.verifier("la premiere (finie) n'est plus son tour", appeler(jeu2, "EpisodeMissionPermise", A=M1)["carry"], True)
    # un episode termine se retrouve aussi
    poke(jeu2, "wEpisodeEnCours", EPISODE_AUCUN)
    for i, octet in enumerate(te.bits_du_rang(te.ESSAI.rang)):
        poke(jeu2, "wEpisodesTermines", octet, i)
    appeler(jeu2, "SauverPartie")
    ram2 = jeu2.eteindre()
    jeu3 = rallumer(ram2)
    v.verifier("apres une seconde extinction : plus d'episode en cours, l'episode termine est garde",
               (te.etat_episode(jeu3)["en_cours"], te.termines(jeu3)), (EPISODE_AUCUN, te.bits_du_rang(te.ESSAI.rang)))
    jeu3.fin()


# ---------- 4. un rejeu en cours est garde ----------

def avec_les_deux_octets_du_rejeu_a_zero(ram):
    """Une sauvegarde d'avant T66 : la reserve du bloc est a zero (donc aucun rejeu). Les sommes sont refaites."""
    ram = bytearray(ram)
    for copie in (COPIE_A, COPIE_B):
        debut = copie + SV["SVC_TAILLE"] + tcg.GENDARME * SV["SVP_TAILLE"]
        ram[debut + SV["SVP_REJEU_MISSION"]] = 0
        ram[debut + SV["SVP_REJEU_EPISODE"]] = 0
        tcg.poser_somme(ram, copie, tcg.GENDARME)
    return bytes(ram)


def test_un_rejeu_en_cours_survit_a_l_extinction(v):
    jeu = tr.demarrer()
    plage = tr.plage_de("panneau_ecole")
    tr.pret_pour(jeu, tr.M_PANNEAU, 2, plage)
    retour = (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection"))
    v.verifier("on rejoue le panneau", appeler(jeu, "RejouerMission", A=tr.M_PANNEAU)["carry"], False)
    tr.attendre_exploration(jeu)
    jeu.attendre(8)
    v.verifier("le rejeu est en route, le heros est ailleurs que son retour", (jeu.lire("wRejouerMission"), jeu.lire("wEcranNum") != retour[0]),
               (tr.M_PANNEAU, True))
    jetons = jeu.lire("wCollJetons")
    appeler(jeu, "SauverPartie")
    ram = jeu.eteindre()
    bloc = COPIE_A + SV["SVC_TAILLE"]
    v.verifier("dans la cartouche : le rejeu (mission + 1, episode + 1 = 0 pour une mission seule)",
               (ram[bloc + SV["SVP_REJEU_MISSION"]], ram[bloc + SV["SVP_REJEU_EPISODE"]]), (tr.M_PANNEAU + 1, 0))
    v.verifier("dans la cartouche : la position est le RETOUR (ecran, X, Y, regard)",
               tuple(ram[bloc + SV[n]] for n in ("SVP_ECRAN", "SVP_X", "SVP_Y", "SVP_REGARD")), retour)
    jeu2 = rallumer(ram)
    v.verifier("apres extinction : le rejeu est toujours en route", (jeu2.lire("wRejouerMission"), jeu2.lire("wRejouerEpisode")),
               (tr.M_PANNEAU, EPISODE_AUCUN))
    v.verifier("apres extinction : le retour n'est pas perdu", tuple(octets(jeu2, "wRejouerRetour", 4)), retour)
    v.verifier("apres extinction : le heros est au retour",
               (jeu2.lire("wEcranNum"), jeu2.lire("hJoueurX"), jeu2.lire("hJoueurY"), jeu2.lire("hDirection")), retour)
    # la fin de la mission : un JETON (pas un objet tire), et on revient au retour
    tr.ecrire(jeu2, "wFmMission", tr.M_PANNEAU)
    v.verifier("la fin de la mission rejouee : le coffre-jeton prend la main", appeler(jeu2, "RejouerFinMission")["carry"], True)
    v.verifier("... c'est un jeton, pas un vrai coffre", (jeu2.lire("hEtat"), jeu2.lire("wCoffreObjet")),
               (ETATS["ETAT_COFFRE"], tr.COFFRE_JETON))
    tr.finir_le_coffre_sans_script(jeu2)
    v.verifier("un jeton de plus, aucun coffre normal compte", (jeu2.lire("wCollJetons"), jeu2.lire("wCollCoffres")), (jetons + 1, 0))
    v.verifier("plus de rejeu", (jeu2.lire("wRejouerMission"), jeu2.lire("wRejouerEpisode")), (MISSION_AUCUNE, EPISODE_AUCUN))
    # une sauvegarde d'avant T66 (les deux octets a zero) n'a aucun rejeu, la version du format est la meme
    v.verifier("la version du format est inchangee (3)", SV["SAUVE_VERSION"], 3)
    jeu3 = rallumer(avec_les_deux_octets_du_rejeu_a_zero(ram))
    v.verifier("une sauvegarde sans rejeu (reserve a zero) est relue sans rejeu",
               (jeu3.lire("wRejouerMission"), jeu3.lire("wRejouerEpisode")), (MISSION_AUCUNE, EPISODE_AUCUN))
    jeu3.fin()


def test_un_rejeu_d_episode_est_garde_avec_son_episode(v):
    jeu = tr.demarrer()
    tr.pret_pour(jeu, tr.M_PANNEAU, 2, tr.plage_de("panneau_ecole"))
    tr.pret_pour(jeu, tr.M_DOUDOU, 3, tr.plage_de("doudou_perdu"))
    for i, octet in enumerate(te.bits_du_rang(te.ESSAI.rang)):
        poke(jeu, "wEpisodesTermines", octet, i)             # l'episode d'essai est fini : il se rejoue
    retour = (jeu.lire("wEcranNum"), jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection"))
    v.verifier("on rejoue l'episode d'essai", appeler(jeu, "RejouerEpisode", A=EP_ESSAI)["carry"], False)
    tr.attendre_exploration(jeu)
    jeu.attendre(8)
    # la premiere mission est rejouee ; on passe a la seconde (un jeton, le coffre, le depart de la seconde)
    tr.ecrire(jeu, "wFmMission", tr.M_PANNEAU)
    v.verifier("fin de la premiere : coffre-jeton", appeler(jeu, "RejouerFinMission")["carry"], True)
    tr.finir_le_coffre_sans_script(jeu)
    v.verifier("la seconde est rejouee", jeu.lire("wRejouerMission"), tr.M_DOUDOU)
    appeler(jeu, "SauverPartie")
    ram = jeu.eteindre()
    jeu2 = rallumer(ram)
    v.verifier("apres extinction : la seconde mission de l'episode, l'episode et le retour de DEPART sont gardes",
               (jeu2.lire("wRejouerMission"), jeu2.lire("wRejouerEpisode"), tuple(octets(jeu2, "wRejouerRetour", 4))),
               (tr.M_DOUDOU, EP_ESSAI, retour))
    jeu2.fin()


# ---------- 5. le temps de jeu ----------

def temps(jeu):
    """(temps total, temps du personnage joue) en secondes, lus dans les deux tampons."""
    c = jeu.adresse("wSauveCommun") + SV["SVC_TEMPS"]
    p = jeu.adresse("wSauvePerso") + SV["SVP_TEMPS"]
    m = jeu.pb.memory
    return int.from_bytes(bytes(m[c:c + 4]), "little"), int.from_bytes(bytes(m[p:p + 3]), "little")


def test_le_temps_de_jeu_compte_et_se_garde(v):
    jeu = tr.demarrer()
    t0 = temps(jeu)
    jeu.attendre(60 * 5)
    t1 = temps(jeu)
    v.verifier("cinq secondes de jeu : entre 4 et 5 secondes de plus, au total comme pour le personnage",
               (4 <= t1[0] - t0[0] <= 5, t1[1] - t0[1] == t1[0] - t0[0]), (True, True))
    # une retenue : l'octet bas a 255 passe a 0 et l'octet suivant monte
    m = jeu.pb.memory
    m[jeu.adresse("wSauveCommun") + SV["SVC_TEMPS"]] = 255
    m[jeu.adresse("wSauvePerso") + SV["SVP_TEMPS"]] = 255
    base = temps(jeu)
    jeu.attendre(60 * 2)
    t2 = temps(jeu)
    v.verifier("la retenue passe d'un octet a l'autre (255 + 1 secondes = 256)", (t2[0] >= base[0] + 1, (t2[0] >> 8) >= (base[0] >> 8) + 1),
               (True, True))
    v.verifier("... pour le personnage aussi", (t2[1] >> 8) >= (base[1] >> 8) + 1, True)
    appeler(jeu, "SauverPartie")
    garde = temps(jeu)
    ram = jeu.eteindre()
    jeu2 = rallumer(ram)
    t3 = temps(jeu2)
    v.verifier("apres extinction : le temps est celui de la sauvegarde, plus 5 secondes au plus (le demarrage)",
               (garde[0] <= t3[0] <= garde[0] + 5, garde[1] <= t3[1] <= garde[1] + 5), (True, True))
    jeu2.fin()


def test_le_temps_ne_compte_pas_a_l_ecran_titre(v):
    jeu = Jeu(depart="titre")
    attendre_etat(jeu, ETATS["ETAT_TITRE"], 1500)
    t0 = temps(jeu)
    jeu.attendre(60 * 3)
    v.verifier("l'ecran titre est toujours la", jeu.lire("hEtat"), ETATS["ETAT_TITRE"])
    v.verifier("trois secondes d'ecran titre : le temps n'a pas bouge", temps(jeu), t0)
    jeu.fin()


# ---------- 6. le format ----------

def test_les_deux_octets_du_rejeu_sont_pris_dans_la_reserve_sans_rien_agrandir(v):
    v.verifier("tailles inchangees : bloc commun, bloc de personnage, une copie", (SV["SVC_TAILLE"], SV["SVP_TAILLE"], SV["SAUVE_TAILLE"]),
               (112, 158, 744))
    v.verifier("les deux octets du rejeu sont les deux premiers de l'ancienne reserve (apres les notes)",
               (SV["SVP_REJEU_MISSION"], SV["SVP_REJEU_EPISODE"]), (SV["SVP_NOTES"] + 1, SV["SVP_NOTES"] + 2))
    v.verifier("il reste deux octets de reserve", SV["SVP_SOMME"] - SV["SVP_RESERVE"], 2)
