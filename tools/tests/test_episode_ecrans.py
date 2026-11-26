"""T36 : le carton d'episode et l'ecran de fin d'episode (src/episode.asm, partie « Le carton et l'ecran de fin »).

On joue comme le jeu : un script `episode N`, `carton`, les missions, `fin_episode` ; on attend les ETATS du jeu
(ETAT_CARTON, ETAT_FIN_EPISODE) et la PHASE de l'ecran (wEcPhase), jamais un nombre d'images au jugé, et on lit
l'ecran dans la carte de fond de l'emulateur. Captures dans docs/captures/ (T36-*.png).
  - le carton montre « Episode N », le titre (1 ou 2 lignes), la saison, pour les 15 episodes du jeu ;
  - l'ecran de fin liste les missions DANS L'ORDRE de l'episode, avec l'appreciation pour le gendarme et
    l'educatrice, et AUCUNE note pour l'eleve et Rouxy ; « A suivre » seulement s'il y a un episode derriere ;
  - la partie est gardee aux deux moments (les deux copies de la memoire de sauvegarde, lues apres extinction) ;
  - A ne ferme pas avant la garde ; le script reprend derriere la commande ; `fin_episode` refuse sans ecran.
Aucun numero du jeu n'est recopie : etats, phases, commandes, heros, octets de sauvegarde sont lus a la source.
"""
import os
import shutil
import sys

from outils import RACINE, Jeu, lire_constantes, taper_si_coffre, texte_source
from test_ecran import appeler
import test_episodes as te
import test_missions as tm
import test_scripts as ts

SRC = os.path.join(RACINE, "src")
CAPTURES = os.path.join(RACINE, "docs", "captures")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ECE = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_[A-Z_]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
SAUVE = lire_constantes(os.path.join(SRC, "sauvegarde.inc"),
                        r"SAUVE_TAILLE|SAUVE_COPIE_A|SAUVE_COPIE_B|SVC_TAILLE|SVP_TAILLE|SVP_EPISODE_NUM|SVP_EPISODES")
ETAT_CARTON, ETAT_FIN_EPISODE = ETATS["ETAT_CARTON"], ETATS["ETAT_FIN_EPISODE"]
ETAT_EXPLORATION, ETAT_SCRIPT = ETATS["ETAT_EXPLORATION"], ETATS["ETAT_SCRIPT"]
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
SC_CARTON, SC_POINTS = SC["SC_CARTON"], SC["SC_POINTS"]
ECE_ATTENTE, ECE_CARTON, ECE_FIN, ECE_GARDE = ECE["ECE_ATTENTE"], ECE["ECE_CARTON"], ECE["ECE_FIN"], ECE["ECE_GARDE"]
R = {n: ECE[n] for n in ECE if n.startswith("ECE_R_")}
HEROS_SANS_NOTE = ("eleve", "rouxy")        # doc v2/02, 5 et question 6 : pas d'appreciation chiffree pour eux
INVITE = "<BOUTON_A> Continuer"
GARDEE = "Partie gardée."
# PIVOT : les libelles sont lus dans src/episode.asm (plus de copie du texte du jeu)
NIVEAUX = {n: texte_source("episode.asm", f"EcTexteNiveau{n}")[0] for n in (1, 2, 3)}
TEXTE_FINI = texte_source("episode.asm", "EcTexteFini")[0]
TEXTE_SUITE = texte_source("episode.asm", "EcTexteSuite")[0]
VRAIS = [e for e in te.TOUS if not e.nom.startswith("essai")]
TITRE_M1 = next(m.titre for m in te.MISSIONS if m.numero == te.M1)
TITRE_M2 = next(m.titre for m in te.MISSIONS if m.numero == te.M2)


def rangee(jeu, n):
    return tm.texte_rangee(jeu, n).strip()


def attendre_ecran(jeu, etat, images_max=900):
    """Attend l'etat (ETAT_CARTON ou ETAT_FIN_EPISODE) dans la phase d'attente de A. Rend vrai ou faux."""
    for _ in range(images_max):
        if jeu.lire("hEtat") == etat and jeu.lire("wEcPhase") == ECE_ATTENTE:
            return True
        jeu.pb.tick(1)
    return False


def attendre_etat(jeu, etat, images_max=900):
    for _ in range(images_max):
        if jeu.lire("hEtat") == etat:
            return True
        jeu.pb.tick(1)
    return False


def fermer(jeu):
    """Tout est visible : on laisse passer la garde puis on tape A."""
    jeu.attendre(ECE_GARDE + 4)
    jeu.tenir("a", 3)


def invite_visible(jeu):
    while jeu.lire("wEcVisible") != 1:
        jeu.attendre(1)


def photo(jeu, nom):
    jeu.attendre(3)                 # les palettes demandees partent a la fin de l image : on laisse passer quelques images
    os.makedirs(CAPTURES, exist_ok=True)
    jeu.photo(nom)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(CAPTURES, nom + ".png"))


def ecrire(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def montrer(jeu, mode, numero, heros="gendarme"):
    """Lance l'ecran directement (comme la commande de script le fait), l'episode et le heros etant poses."""
    ecrire(jeu, "wHerosJoue", HEROS["HEROS_" + heros.upper()])
    ecrire(jeu, "wEcNumero", numero)
    appeler(jeu, "LancerEcranEpisode", A=mode)
    return attendre_ecran(jeu, ETAT_CARTON if mode == ECE_CARTON else ETAT_FIN_EPISODE)


def lignes_attendues_carton(e):
    return {R["ECE_R_NUMERO"]: f"Épisode {e.rang}",
            R["ECE_R_SAISON"]: e.saison}


# ------------------------------------------------------------------ le carton
def test_le_carton_montre_numero_titre_et_saison(v):
    """Par le script, comme le jeu le fera : `episode`, `carton`, puis une commande qui prouve que le script reprend."""
    e = tm.essai(te.SC_EPISODE, te.EP_ESSAI, SC_CARTON, tm.SC_MISSION, te.M1, te.SC_FIN)
    jeu = e.jeu
    v.verifier("le carton arrive et attend A", attendre_ecran(jeu, ETAT_CARTON), True)
    invite_visible(jeu)
    v.verifier("« Episode N » : N est le rang dans l'aventure", rangee(jeu, R["ECE_R_NUMERO"]), f"Épisode {te.ESSAI.rang}")
    v.verifier("le titre", rangee(jeu, R["ECE_R_TITRE"]), te.ESSAI.titre)
    v.verifier("la saison", rangee(jeu, R["ECE_R_SAISON"]), te.ESSAI.saison)
    v.verifier("« Partie gardee. » est montree", rangee(jeu, R["ECE_R_GARDEE"]), GARDEE)
    v.verifier("l'invite", rangee(jeu, R["ECE_R_INVITE"]), INVITE)
    v.verifier("le cadre (coins)", [tm.carte(jeu, 0, 0), tm.carte(jeu, 19, 0), tm.carte(jeu, 0, 17), tm.carte(jeu, 19, 17)],
               [tm.POLICE.noms[n] for n in ("cadre_hg", "cadre_hd", "cadre_bg", "cadre_bd")])
    r0 = R["ECE_R_ETOILE"]
    v.verifier("l'etoile doree, en haut, au milieu",
               [tm.carte(jeu, 9, r0), tm.carte(jeu, 10, r0), tm.carte(jeu, 9, r0 + 1), tm.carte(jeu, 10, r0 + 1)],
               [tm.POLICE.noms[n] for n in ("etoile_hg", "etoile_hd", "etoile_bg", "etoile_bd")])
    v.verifier("palette de l'etoile (or) et du texte (interface)", (tm.palette(jeu, 0), tm.palette(jeu, 7)),
               (tm.OR, tm.INTERFACE))
    v.verifier("les personnages ne sont pas affiches, la boite est eteinte",
               (jeu.pb.memory[0xFF40] & 2, jeu.lire("hBoite")), (0, 0))
    photo(jeu, "T36-carton")
    # A tape trop tot est ignore (la garde), puis A ferme
    jeu.tenir("a", 2)
    v.verifier("A tape tout de suite ne ferme pas", (jeu.lire("hEtat"), jeu.lire("wEcPhase")), (ETAT_CARTON, ECE_ATTENTE))
    fermer(jeu)
    v.verifier("l'exploration revient", tm.attendre_exploration(jeu), True)
    v.verifier("le script a repris derriere `carton` : la mission commence", jeu.lire("wMissionEnCours"), te.M1)
    v.verifier("l'episode est toujours en cours", jeu.lire("wEpisodeEnCours"), te.EP_ESSAI)
    v.verifier("les personnages sont revenus", jeu.pb.memory[0xFF40] & 2, 2)
    e.fin()


def test_le_carton_de_chaque_episode(v):
    """Les 14 episodes du jeu et l'episode d'essai : « Episode N », le titre sur 1 ou 2 lignes, la saison.
    Quatre titres des documents font 21 a 22 caracteres : ils sont ecrits sur deux lignes."""
    jeu = te.demarrer()
    deux_lignes = 0
    for ep in te.TOUS:
        ok = montrer(jeu, ECE_CARTON, ep.numero, ep.heros)
        v.verifier(f"{ep.nom} : le carton arrive", ok, True)
        if not ok:
            continue
        lignes = [t for t, _ in ep.titre_lignes]
        deux_lignes += len(lignes) == 2
        v.verifier(f"{ep.nom} : « Episode N »", rangee(jeu, R["ECE_R_NUMERO"]), f"Épisode {ep.rang}")
        v.verifier(f"{ep.nom} : le titre", [rangee(jeu, R["ECE_R_TITRE"] + i) for i in range(2)],
                   lignes + [""] * (2 - len(lignes)))
        v.verifier(f"{ep.nom} : la saison", rangee(jeu, R["ECE_R_SAISON"]), ep.saison)
        if len(lignes) == 2 and deux_lignes == 1:
            photo(jeu, "T36-carton-2-lignes")
    v.verifier("au moins un titre sur deux lignes dans les donnees", deux_lignes >= 1, True)
    jeu.fin()


# ------------------------------------------------------------------ l'ecran de fin
def jouer_l_episode_d_essai():
    """Les deux missions dans l'ordre, puis `fin_episode`. Rend l'Essai, l'ecran de fin etant a l'attente de A."""
    e = tm.essai(te.SC_EPISODE, te.EP_ESSAI, tm.SC_MISSION, te.M1, SC_POINTS, 4, tm.SC_FINMISSION,
                 te.SC_EPISODE, te.EP_ESSAI, tm.SC_MISSION, te.M2, tm.SC_FINMISSION,
                 te.SC_EPISODE, te.EP_ESSAI, te.SC_FINEPISODE, te.SC_FIN)
    jeu = e.jeu
    tm.fermer_l_ecran(jeu)
    tm.fermer_l_ecran(jeu)
    # T46 : chaque mission finie ouvre un coffre ; il faut le fermer avant que la suite du script reprenne.
    for _ in range(1200):
        if jeu.lire("hEtat") == ETAT_FIN_EPISODE:
            break
        taper_si_coffre(jeu)
        jeu.pb.tick(1)
    assert attendre_ecran(jeu, ETAT_FIN_EPISODE), \
        f"l'ecran de fin d'episode n'est jamais arrive (hEtat={jeu.lire('hEtat')}, phase={jeu.lire('wEcPhase')})"
    return e


def test_l_ecran_de_fin_liste_les_missions_avec_leur_appreciation(v):
    e = jouer_l_episode_d_essai()
    jeu = e.jeu
    invite_visible(jeu)
    r = R["ECE_R_MISSIONS"]
    v.verifier("l'en-tete", rangee(jeu, R["ECE_R_ENTETE"]), TEXTE_FINI)
    v.verifier("le titre de l'episode", rangee(jeu, R["ECE_R_FIN_TITRE"]), te.ESSAI.titre)
    v.verifier("1re mission de la liste, puis son appreciation (4 points : niveau 3)",
               [rangee(jeu, r), rangee(jeu, r + 1)], [TITRE_M1, NIVEAUX[3]])
    v.verifier("2e mission de la liste, puis son appreciation (aucun point : niveau 1)",
               [rangee(jeu, r + 2), rangee(jeu, r + 3)], [TITRE_M2, NIVEAUX[1]])
    v.verifier("rien d'autre sous la liste jusqu'a « Partie gardee. »",
               [rangee(jeu, n) for n in range(r + 4, R["ECE_R_GARDEE"])], [""] * (R["ECE_R_GARDEE"] - r - 4))
    v.verifier("« Partie gardee. »", rangee(jeu, R["ECE_R_GARDEE"]), GARDEE)
    v.verifier("l'invite", rangee(jeu, R["ECE_R_INVITE"]), INVITE)
    v.verifier("l'episode d'essai est le dernier rang : pas de « A suivre »", rangee(jeu, R["ECE_R_SUITE"]), "")
    v.verifier("l'episode est bien termine et plus en cours",
               (te.termines(jeu), jeu.lire("wEpisodeEnCours")), (te.bits_du_rang(te.ESSAI.rang), te.EPISODE_AUCUN))
    v.verifier("palettes : appreciation en brun, textes en interface", (tm.palette(jeu, 3), tm.palette(jeu, 4)),
               (tm.BRUN, tm.INTERFACE))
    photo(jeu, "T36-fin-gendarme")
    # la partie est gardee : on eteint comme une vraie console et on relit les deux copies
    ram = jeu.eteindre()
    taille = SAUVE["SAUVE_TAILLE"]
    copie_b = SAUVE["SAUVE_COPIE_B"] - SAUVE["SAUVE_COPIE_A"]
    v.verifier("les deux copies sont les memes et non vides", (any(ram[:taille]), list(ram[:taille]) == list(ram[copie_b:copie_b + taille])),
               (True, True))
    bloc = SAUVE["SVC_TAILLE"] + HEROS["HEROS_GENDARME"] * SAUVE["SVP_TAILLE"]
    o = SAUVE["SVP_EPISODES"]
    v.verifier("la partie gardee dit : episode termine (son bit)", list(ram[bloc + o:bloc + o + te.EPISODES_OCTETS]),
               te.bits_du_rang(te.ESSAI.rang))
    v.verifier("... et plus d'episode en cours", ram[bloc + SAUVE["SVP_EPISODE_NUM"]], te.EPISODE_AUCUN)
    shutil.rmtree(e.dossier, ignore_errors=True)


def test_la_partie_est_gardee_au_carton(v):
    e = tm.essai(te.SC_EPISODE, te.EP_ESSAI, SC_CARTON, te.SC_FIN)
    jeu = e.jeu
    v.verifier("le carton arrive", attendre_ecran(jeu, ETAT_CARTON), True)
    ram = jeu.eteindre()
    taille = SAUVE["SAUVE_TAILLE"]
    copie_b = SAUVE["SAUVE_COPIE_B"] - SAUVE["SAUVE_COPIE_A"]
    v.verifier("les deux copies sont les memes et non vides", (any(ram[:taille]), list(ram[:taille]) == list(ram[copie_b:copie_b + taille])),
               (True, True))
    bloc = SAUVE["SVC_TAILLE"] + HEROS["HEROS_GENDARME"] * SAUVE["SVP_TAILLE"]
    v.verifier("la partie gardee dit : l'episode d'essai est en cours", ram[bloc + SAUVE["SVP_EPISODE_NUM"]], te.EP_ESSAI)
    shutil.rmtree(e.dossier, ignore_errors=True)


def test_aucune_note_pour_l_eleve_et_rouxy(v):
    """Les quatre heros voient la meme liste de missions ; seuls le gendarme et l'educatrice voient une appreciation."""
    jeu = te.demarrer()
    for h in ("gendarme", "eleve", "educatrice", "rouxy"):
        ecrire(jeu, "wEpisodeEnCours", te.EPISODE_AUCUN)
        ecrire(jeu, "wMissionEtapes", te.MISSION_FINIE, te.M1)
        ecrire(jeu, "wMissionEtapes", te.MISSION_FINIE, te.M2)
        ecrire(jeu, "wMissionNiveaux", 3, te.M1)
        ecrire(jeu, "wMissionNiveaux", 2, te.M2)
        ok = montrer(jeu, ECE_FIN, te.EP_ESSAI, h)
        v.verifier(f"{h} : l'ecran de fin arrive", ok, True)
        r = R["ECE_R_MISSIONS"]
        textes = [rangee(jeu, n) for n in range(r, R["ECE_R_GARDEE"])]
        mots_note = [t for t in textes if "travail" in t.lower()]
        if h in HEROS_SANS_NOTE:
            v.verifier(f"{h} : la liste tient sur une rangee par mission",
                       [rangee_a(jeu, r, 3), rangee_a(jeu, r + 1, 3)], [TITRE_M1, TITRE_M2])
            v.verifier(f"{h} : la coche devant chaque titre",
                       [tm.SYMBOLES.get(tm.carte(jeu, 1, r)), tm.SYMBOLES.get(tm.carte(jeu, 1, r + 1))], ["<COCHE>", "<COCHE>"])
            v.verifier(f"{h} : aucun mot « travail » a l'ecran", mots_note, [])
            if h == "eleve":
                photo(jeu, "T36-fin-eleve")
        else:
            v.verifier(f"{h} : les appreciations sont la", [rangee(jeu, r + 1), rangee(jeu, r + 3)],
                       [NIVEAUX[3], NIVEAUX[2]])
    jeu.fin()


def rangee_a(jeu, n, debut):
    return tm.texte_rangee(jeu, n, debut=debut).strip()


def test_a_suivre_seulement_s_il_y_a_un_episode_derriere(v):
    """T81 : « A suivre » vient de la MEME definition que la fin du jeu (EpisodeSuivant) : un episode du heros qui n'est pas fini
    ET qui a au moins une mission. Un episode declare sans mission (titre seulement) ne dit pas « A suivre ». Ici, l'episode montre
    est marque fini (comme `fin_episode` le fait avant l'ecran) ; les autres ne le sont pas."""
    jeu = te.demarrer()
    for ep in sorted(VRAIS, key=lambda x: x.numero):
        suivant = any(o.heros == ep.heros and o.numero != ep.numero and o.missions for o in te.TOUS)
        for k in range(te.EPISODES_OCTETS):
            jeu.pb.memory[jeu.adresse("wEpisodesTermines") + k] = 0
        n = ep.rang - 1
        jeu.pb.memory[jeu.adresse("wEpisodesTermines") + n // 8] = 1 << (n % 8)
        ok = montrer(jeu, ECE_FIN, ep.numero, ep.heros)
        v.verifier(f"{ep.nom} : l'ecran de fin arrive", ok, True)
        v.verifier(f"{ep.nom} : « A suivre » {'present' if suivant else 'absent'}",
                   rangee(jeu, R["ECE_R_SUITE"]), TEXTE_SUITE if suivant else "")
        v.verifier(f"{ep.nom} : le titre", [rangee(jeu, R["ECE_R_FIN_TITRE"] + i) for i in range(2)],
                   [t for t, _ in ep.titre_lignes] + [""] * (2 - len(ep.titre_lignes)))
    jeu.fin()


def test_fin_episode_refuse_sans_ecran_et_carton_hors_episode(v):
    """Une mission reste a faire : `fin_episode` ne marque rien et n'affiche rien. Hors episode : `carton` aussi."""
    e = tm.essai(te.SC_EPISODE, te.EP_ESSAI, te.SC_FINEPISODE, te.SC_FIN)
    jeu = e.jeu
    vu = False
    for _ in range(120):
        jeu.pb.tick(1)
        vu = vu or jeu.lire("hEtat") in (ETAT_FIN_EPISODE, ETAT_CARTON)
    v.verifier("aucun ecran n'a ete montre", vu, False)
    v.verifier("rien n'est termine, l'episode reste en cours", (te.termines(jeu), jeu.lire("wEpisodeEnCours")),
               ([0] * te.EPISODES_OCTETS, te.EP_ESSAI))
    e.fin()
    e = tm.essai(SC_CARTON, tm.SC_MISSION, te.M1, te.SC_FIN)
    jeu = e.jeu
    vu = False
    for _ in range(120):
        jeu.pb.tick(1)
        vu = vu or jeu.lire("hEtat") == ETAT_CARTON
    v.verifier("`carton` hors episode : aucun ecran", vu, False)
    v.verifier("... et le script a continue", jeu.lire("wMissionEnCours"), te.M1)
    e.fin()
