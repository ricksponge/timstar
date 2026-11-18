"""T53 : le repos fait avancer le moment et le jour de la semaine (src/saisons.asm, tools/episodes.py).

Ce que le test verifie :
  - les numeros des jours (saisons.inc) et leurs noms (tools/saisons.py) ;
  - l'outil : la ligne `jour` d'un episode (lundi par defaut, un nom inconnu est refuse), et la table fabriquee
    (TableEpisodesJour) retrouvee dans la cartouche ;
  - dans l'emulateur, avec la VRAIE touche A sur le point de retour : chaque repos avance le moment (matin, jour, soir,
    nuit) ; apres la nuit, le matin du jour suivant ; le compteur boucle sur sept jours ; les couleurs de l'ecran
    changent avec le moment ; hors du point de retour, A ne fait rien ;
  - pendant un episode, c'est l'episode qui impose son jour (le compteur n'est pas touche) et le repos est refuse ;
    pendant une mission aussi ;
  - le jour et le moment sont relus apres extinction de la console (la partie est gardee par le repos).
Les numeros se lisent a la source (saisons.inc, materiel.inc, script.inc, episode.asm, les fichiers fabriques), jamais
recopies.
"""
import os
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes

sys.path.insert(0, os.path.join(RACINE, "tools"))
import episodes as outil_ep  # noqa: E402
import saisons as outil_sai  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

SRC = os.path.join(RACINE, "src")
FABRIQUE = os.path.join(RACINE, "build", "donnees")
_S = lire_constantes(os.path.join(SRC, "saisons.inc"), r"JOUR_[A-Z]+|MOMENT_[A-Z]+")
_E = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
_EP = lire_constantes(os.path.join(SRC, "episode.asm"), r"EPISODE_AUCUN")
_M = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSION_AUCUNE")
_SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVC_JOUR|SVP_SAISON")
_EPI = lire_constantes(os.path.join(FABRIQUE, "episodes.inc"), r"EP_[A-Z0-9_]+")
JOURS = ["JOUR_LUNDI", "JOUR_MARDI", "JOUR_MERCREDI", "JOUR_JEUDI", "JOUR_VENDREDI", "JOUR_SAMEDI", "JOUR_DIMANCHE"]
NB_JOURS = _S["JOUR_NB"]
NB_MOMENTS = _S["MOMENT_NB"]
LIMITE = 200          # images au plus pour un repos (il en dure environ 30)


def octet(jeu, nom, decalage=0):
    return jeu.pb.memory[jeu.adresse(nom) + decalage]


def poser(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def jour_garde(jeu):
    return octet(jeu, "wSauveCommun", _SV["SVC_JOUR"])


def moment(jeu):
    return octet(jeu, "wCroisementsMoment")


def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    assert jeu.lire("hEtat") == _E["ETAT_EXPLORATION"], "le jeu n'est pas en exploration au demarrage"
    return jeu


def point_de_retour(jeu):
    """(ecran, X, Y, regard) du personnage joue, lus dans la table de changement.asm (banque de la cartouche)."""
    banque, adresse = jeu.symboles["TablePointsRetour"]
    n = jeu.lire("wHerosJoue")
    return tuple(jeu.pb.memory[banque, adresse + 4 * n + k] for k in range(4))


def se_poser_sur_le_retour(jeu):
    ecran, x, y, regard = point_de_retour(jeu)
    assert jeu.lire("wEcranNum") == ecran, "le test attend d'etre sur l'ecran du point de retour"
    poser(jeu, "hJoueurX", x)
    poser(jeu, "hJoueurY", y)
    poser(jeu, "hDirection", regard)


def reposer(jeu):
    """La vraie touche A. Rend True si le repos a eu lieu : le moment a change ET le repos est fini (le fondu est
    revenu a 0 et wTempsRefus est retombe a 0)."""
    avant = (moment(jeu), jour_garde(jeu))
    jeu.tenir("a", 2)
    for _ in range(LIMITE):
        if (moment(jeu), jour_garde(jeu)) != avant and jeu.lire("wTrNiveau") == 0 and jeu.lire("wTempsRefus") == 0:
            jeu.attendre(2)
            return True
        jeu.attendre(1)
    return False


def appeler_long(jeu, nom, limite=LIMITE, **regs):
    """Comme test_ecran.appeler, mais attend longtemps (le repos dure une trentaine d'images). Rend la retenue."""
    pb = jeu.pb
    r = pb.register_file
    m = pb.memory
    point = jeu.adresse("EtatCourant")
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            for k, val in regs.items():
                setattr(r, k, val)
            sp = r.SP - 2
            r.SP = sp
            m[sp] = point & 0xFF
            m[sp + 1] = point >> 8
            r.PC = jeu.adresse(nom)
            etat["phase"] = 1
        elif etat["phase"] == 1:
            etat["carry"] = bool(r.F & 0x10)
            etat["A"] = r.A
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(limite):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, f"{nom} n'est pas revenue en {limite} images"
    return etat


# ------------------------------------------------------------------------------------- les numeros
def test_les_jours_sont_ceux_du_plan(v):
    v.verifier("les sept jours se suivent depuis 0 (lundi)", [_S[n] for n in JOURS], list(range(7)))
    v.verifier("JOUR_NB", NB_JOURS, 7)
    v.verifier("les noms de l'outil suivent les JOUR_ de saisons.inc",
               list(outil_sai.JOURS), [n[len("JOUR_"):].lower() for n in JOURS])
    v.verifier("le moment suivant la nuit n'existe pas : 4 moments", NB_MOMENTS, 4)


# ------------------------------------------------------------------------------------- l'outil
def test_la_ligne_jour_des_episodes(v):
    donnees = os.path.join(RACINE, "donnees")
    liste = outil_ep.charger_episodes(donnees, dossier_src=SRC)
    par_nom = {e.nom: e for e in liste}
    v.verifier("l'episode d'essai impose le samedi", par_nom["essai_moteur"].jour, _S["JOUR_SAMEDI"])
    v.verifier("un episode sans ligne `jour` : lundi (la valeur par defaut)",
               {e.jour for e in liste if e.nom != "essai_moteur"}, {_S["JOUR_LUNDI"]})
    texte = outil_ep.asm_jours(liste)
    v.verifier("la table dit samedi a la place de l'episode d'essai",
               f"db {_S['JOUR_SAMEDI']}  " in "\n".join(l for l in texte.splitlines() if "essai_moteur" in l), True)

    def refuse(nom, contenu):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "episodes"))
            with open(os.path.join(d, "episodes", "t.txt"), "w", encoding="utf-8") as f:
                f.write(contenu)
            try:
                outil_ep.lire_fichier(os.path.join(d, "episodes", "t.txt"), outil_ep.police_mod.charger_police(donnees),
                                      RACINE, outil_ep.reglages(SRC), {})
                v.verifier(nom, "accepte", "refuse")
            except ErreurDessin:
                v.verifier(nom, "refuse", "refuse")

    base = "[e_test]\nheros gendarme\nrang 1\ntitre Essai\nsaison essai\n"
    refuse("un jour inconnu est refuse", base + "jour jeudiche\n")
    refuse("la ligne `jour` ecrite deux fois est refusee", base + "jour lundi\njour mardi\n")
    # un jour valide est accepte
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, "t.txt")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(base + "jour Dimanche\n")
        ep = outil_ep.lire_fichier(chemin, outil_ep.police_mod.charger_police(donnees), RACINE, outil_ep.reglages(SRC), {})
        v.verifier("`jour dimanche` : 6", ep[0].jour, _S["JOUR_DIMANCHE"])


def test_la_table_des_jours_est_dans_la_cartouche(v):
    jeu = demarrer()
    banque, adresse = jeu.symboles["TableEpisodesJour"]
    numero = _EPI["EP_ESSAI_MOTEUR"]
    v.verifier("TableEpisodesJour : l'episode d'essai est au samedi dans la cartouche",
               jeu.pb.memory[banque, adresse + numero], _S["JOUR_SAMEDI"])
    jeu.fin()


# ------------------------------------------------------------------------------------- le repos
def test_se_reposer_fait_avancer_le_moment_puis_le_jour(v):
    jeu = demarrer()
    v.verifier("au depart : le compteur est lundi", jour_garde(jeu), _S["JOUR_LUNDI"])
    v.verifier("... le moment est le matin", moment(jeu), _S["MOMENT_MATIN"])
    appel = appeler_long(jeu, "JourCourant")
    v.verifier("JourCourant : le lundi (le compteur, aucun episode)", appel["A"], _S["JOUR_LUNDI"])
    matin = bytes(jeu.pb.memory[jeu.adresse("wPalDecor") + k] for k in range(64))

    attendu = [(_S["MOMENT_JOUR"], 0), (_S["MOMENT_SOIR"], 0), (_S["MOMENT_NUIT"], 0), (_S["MOMENT_MATIN"], 1)]
    soir = None
    for moment_voulu, jour_voulu in attendu:
        se_poser_sur_le_retour(jeu)
        fait = reposer(jeu)
        v.verifier(f"un repos a eu lieu (moment {moment_voulu}, jour {jour_voulu})", fait, True)
        v.verifier(f"... le moment est {moment_voulu}", moment(jeu), moment_voulu)
        v.verifier(f"... gardé aussi dans la sauvegarde (SVP_SAISON + 1)",
                   octet(jeu, "wSauvePerso", _SV["SVP_SAISON"] + 1), moment_voulu)
        v.verifier(f"... le jour est {jour_voulu}", jour_garde(jeu), jour_voulu)
        v.verifier("... l'exploration continue", jeu.lire("hEtat"), _E["ETAT_EXPLORATION"])
        if moment_voulu == _S["MOMENT_SOIR"]:
            soir = bytes(jeu.pb.memory[jeu.adresse("wPalDecor") + k] for k in range(64))
    v.verifier("le soir, les couleurs de l'ecran ne sont pas celles du matin", soir != matin, True)
    nouveau_matin = bytes(jeu.pb.memory[jeu.adresse("wPalDecor") + k] for k in range(64))
    v.verifier("le matin suivant, elles sont revenues", nouveau_matin, matin)
    appel = appeler_long(jeu, "JourCourant")
    v.verifier("JourCourant : le mardi", appel["A"], _S["JOUR_MARDI"])
    jeu.fin()


def test_le_compteur_boucle_sur_sept_jours(v):
    jeu = demarrer()
    for pas in range(NB_JOURS * NB_MOMENTS):
        se_poser_sur_le_retour(jeu)
        if not reposer(jeu):
            v.verifier(f"repos numero {pas + 1} : fait", False, True)
            break
    v.verifier("apres sept jours de quatre moments : le compteur est revenu au lundi", jour_garde(jeu), _S["JOUR_LUNDI"])
    v.verifier("... au matin", moment(jeu), _S["MOMENT_MATIN"])
    for jour in range(1, NB_JOURS):
        for _ in range(NB_MOMENTS):
            se_poser_sur_le_retour(jeu)
            reposer(jeu)
        v.verifier(f"le jour {jour} est atteint apres {jour} jours de repos", jour_garde(jeu), jour)
    # un octet abime (hors limites) n'est jamais un jour : lundi
    poser(jeu, "wSauveCommun", 200, _SV["SVC_JOUR"])
    appel = appeler_long(jeu, "JourCourant")
    v.verifier("un compteur abime (200) se lit comme lundi", appel["A"], _S["JOUR_LUNDI"])
    jeu.fin()


def test_hors_du_point_de_retour_a_ne_repose_pas(v):
    jeu = demarrer()
    se_poser_sur_le_retour(jeu)
    poser(jeu, "hJoueurX", jeu.lire("hJoueurX") + 24)
    jeu.tenir("a", 2)
    jeu.attendre(40)
    v.verifier("A loin du point de retour : le moment ne change pas", moment(jeu), _S["MOMENT_MATIN"])
    v.verifier("... ni le jour", jour_garde(jeu), _S["JOUR_LUNDI"])
    jeu.fin()


def test_pendant_un_episode_c_est_l_episode_qui_impose_le_jour(v):
    jeu = demarrer()
    for _ in range(2):      # un repos et demi : le compteur est au lundi, le moment au soir
        se_poser_sur_le_retour(jeu)
        reposer(jeu)
    compteur = jour_garde(jeu)
    moment_avant = moment(jeu)
    poser(jeu, "wEpisodeEnCours", _EPI["EP_ESSAI_MOTEUR"])
    appel = appeler_long(jeu, "JourCourant")
    v.verifier("episode d'essai en cours : JourCourant = samedi (le sien)", appel["A"], _S["JOUR_SAMEDI"])
    v.verifier("... le compteur commun n'a pas bouge", jour_garde(jeu), compteur)
    se_poser_sur_le_retour(jeu)
    v.verifier("A sur le point de retour pendant un episode : pas de repos", reposer(jeu), False)
    v.verifier("... le moment est le meme", moment(jeu), moment_avant)
    v.verifier("... le compteur aussi", jour_garde(jeu), compteur)
    v.verifier("SeReposer pendant un episode : refuse (retenue 1)", appeler_long(jeu, "SeReposer")["carry"], True)
    v.verifier("... et rien n'a change", (moment(jeu), jour_garde(jeu)), (moment_avant, compteur))
    poser(jeu, "wEpisodeEnCours", _EP["EPISODE_AUCUN"])
    appel = appeler_long(jeu, "JourCourant")
    v.verifier("l'episode fini : JourCourant relit le compteur", appel["A"], compteur)
    v.verifier("... et on peut se reposer", reposer(jeu), True)
    jeu.fin()


def test_pendant_une_mission_on_ne_se_repose_pas(v):
    jeu = demarrer()
    poser(jeu, "wMissionEnCours", 0)
    se_poser_sur_le_retour(jeu)
    v.verifier("mission en cours : SeReposer est refuse", appeler_long(jeu, "SeReposer")["carry"], True)
    v.verifier("... le moment est le meme", moment(jeu), _S["MOMENT_MATIN"])
    poser(jeu, "wMissionEnCours", _M["MISSION_AUCUNE"])
    v.verifier("plus de mission : SeReposer est accepte (retenue 0)", appeler_long(jeu, "SeReposer")["carry"], False)
    v.verifier("... le moment a avance", moment(jeu), _S["MOMENT_JOUR"])
    jeu.fin()


def test_le_jour_et_le_moment_survivent_a_l_extinction(v):
    jeu = demarrer()
    for _ in range(NB_MOMENTS + 2):         # un jour entier et deux moments : mardi, soir
        se_poser_sur_le_retour(jeu)
        reposer(jeu)
    v.verifier("avant l'extinction : mardi", jour_garde(jeu), _S["JOUR_MARDI"])
    v.verifier("... soir", moment(jeu), _S["MOMENT_SOIR"])
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(180)
    v.verifier("apres l'extinction : le compteur de jour est relu (mardi)", jour_garde(jeu2), _S["JOUR_MARDI"])
    v.verifier("... le moment est relu (soir)", moment(jeu2), _S["MOMENT_SOIR"])
    appel = appeler_long(jeu2, "JourCourant")
    v.verifier("... JourCourant dit mardi", appel["A"], _S["JOUR_MARDI"])
    jeu2.fin()
