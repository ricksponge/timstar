"""C2 : le mini-jeu « Je respire » (src/respire.asm) et la mission « Je respire » (donnees/scripts/je_respire.asm), JOUES aux vraies touches.

Ce qu'on verifie :
  - la mission se joue de bout en bout, comme un enfant : on marche jusqu'a Lise (MOU-12), elle propose de respirer, on repond oui,
    le mini-jeu se lance (la commande de script `minijeu_ouvre`), on tape A quand le cercle est grand, quatre fois, puis B ; Lise parle,
    l'ecran de fin de mission, le coffre, et on revient a l'exploration. Si la ligne `minijeu_ouvre` du script disparait, ce test echoue
    (il attend l'etat « mini-jeu » lance pour le bon numero) ;
  - le cercle est a l'ecran : petit au depart, grand quand il faut appuyer, le message dit « Appuie sur A » ; le compteur monte ;
  - AUCUN echec, aucun chrono : A trop tot ne compte pas, et le cercle grand attend A aussi longtemps qu'on veut ;
  - B sort a tout moment, sans aucune respiration : Lise dit la meme chose, la mission finit quand meme (on ne reste jamais bloque) ;
  - une memoire pas a zero au demarrage (une vraie console) ne change rien : le mini-jeu met ses variables a zero a l'arrivee ;
  - « Non, pas maintenant » ne commence rien ; apres la mission, Lise propose de respirer encore, sans mission ;
  - les trois premieres visites chez Lise sont celles d'avant ; aucun mot medical dans les textes ; la tuile du cercle est celle de la police.
Aucun numero du jeu n'est recopie : etats, phases, etapes, places, tuiles, missions sont lus a la source.
"""
import os
import re
import sys

from outils import RACINE, lire_constantes
from test_ecran import appeler
import test_college as tc
import test_minijeux as tmj
import test_missions as tm
import test_visite as tv

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
BUILD = os.path.join(RACINE, "build", "donnees")
ETATS = tv.ETATS
ETAT_EXPLORATION, ETAT_SCRIPT, ETAT_MINIJEU = tmj.ETAT_EXPLORATION, tmj.ETAT_SCRIPT, tmj.ETAT_MINIJEU
MJ = tmj.MJ
RESPIRE = lire_constantes(os.path.join(SRC, "minijeux.inc"), r"MJ_RESPIRE")["MJ_RESPIRE"]
R = lire_constantes(os.path.join(SRC, "respire.asm"), r"RS_[A-Z_]+|RE_[A-Z_]+|RM_[A-Z_]+")
TUILES = {**lire_constantes(os.path.join(BUILD, "police.inc"), r"TUILE_DISQUE_[A-Z]+"),
          **lire_constantes(os.path.join(SRC, "dialogue.asm"), r"TUILE_ESPACE")}
TEXTES = textes.charger_textes(DONNEES)
M_RESPIRE = tm.numero_mission("je_respire")
LISE = (12, 7)                          # le coin haut gauche de Lise dans donnees/ecrans/mou-12.txt (verifie par un test)
CENTRE = (9, 7)                         # une case du cercle des que le cercle est la : (colonne, rangee)
COIN = (8, 4)                           # le coin haut gauche du grand cercle : vide quand le cercle est petit, tuile de coin quand il est grand
MOTS_INTERDITS = re.compile(r"m[ée]decin|docteur|dossier|suivi|handicap|trouble|diagnostic|th[ée]rapie|infirmi[èe]re|psycholog|anxi|stress|soin|malade",
                            re.I)
RESP_MAX = 6000                         # tours de pilote (2 images chacun) avant de dire « le jeu ne revient pas »


# ------------------------------------------------------------------ petits outils
def local(jeu, nom):
    return jeu.pb.memory[jeu.adresse("wMjLocal") + R[nom]]


def etape(jeu):
    return local(jeu, "RS_ETAPE")


def a_jour(jeu):
    """Le cercle et le message sont completement dessines (la file a tout recu, puis une image pour la vider)."""
    return local(jeu, "RS_SALE") == 0


def attendre_etape(jeu, e, limite=900):
    """Attend un ETAT du mini-jeu (jamais un nombre d'images au jugé) : l'etape `e`, ecran a jour. Rend les images prises."""
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_MINIJEU and etape(jeu) == e and a_jour(jeu):
            jeu.pb.tick(2)          # la file video est videe a la fin d'image
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"« Je respire » n'a pas atteint l'etape {e} en {limite} images (etat {jeu.lire('hEtat')}, "
                         f"etape {etape(jeu)}, taille {local(jeu, 'RS_TAILLE')}, sale {local(jeu, 'RS_SALE')})")


def message(jeu):
    return tmj.compact(tmj.texte_rangee(jeu, R["RS_RANGEE_MSG"]))


def nombre(jeu):
    return tmj.compact(tmj.texte_rangee(jeu, R["RS_RANGEE_NB"]))


def tuile(jeu, col_rangee):
    return tmj.carte(jeu, *col_rangee)


def respirer(jeu, fois, photos=None):
    """Joue `fois` respirations aux vraies touches : on attend « grand », on tape A. Les photos : {numero de respiration: nom}."""
    for k in range(fois):
        attendre_etape(jeu, R["RE_GRAND"])
        if photos and k in photos:
            jeu.photo(photos[k])
        jeu.tenir("a", 2)
        attendre_etape(jeu, R["RE_SOUFFLE"])
        if photos and ("s", k) in photos:
            jeu.photo(photos[("s", k)])


def au_bureau(visites=3):
    """Timothee dans le bureau de Lise, a la porte. `visites` : 0 a 3 visites deja faites (les drapeaux de Lise, puis respire_bis)."""
    jeu = tv.eleve_chez_maman()
    if visites >= 1:
        tc.fixer(jeu, "college_lise_vue")
    if visites >= 2:
        tc.fixer(jeu, "college_lise_bureau_vu")
    if visites >= 3:
        tc.fixer(jeu, "respire_bis")
    tc.aller_dans(jeu, "MOU_12", 9, 15)
    return jeu


def pilote(jeu, reponses=(), minijeu=None, jeu_attendu=None, refus=0):
    """Joue tout ce qui se presente jusqu'a l'exploration : boites (A, bas + A pour repondre), ecran de fin de mission, coffre, et le
    mini-jeu : `minijeu(jeu)` le joue (par defaut : quatre respirations puis B ; `jeu_attendu` : le numero du mini-jeu qui doit se lancer,
    par defaut « Je respire »). Rend les boites lues, et ce que le pilote a vu. (Reutilise par test_mon_sac.py.)
    M2 : une offre (« Tu as un moment ? ») est acceptee toute seule, sans compter dans `reponses` ; `refus` = combien d'offres, a la suite,
    on refuse d'abord (« Plus tard »). Ses boites restent dans vu["boites"]."""
    vu = {"boites": [], "minijeux": 0, "fin_mission": 0, "coffres": 0, "choix": 0, "offres": 0}
    faits = 0
    jeu.attendre(3)
    for _ in range(RESP_MAX):
        e = jeu.lire("hEtat")
        if e == ETAT_EXPLORATION:
            break
        if e == ETAT_MINIJEU:
            if jeu.lire("wMjPhase") == MJ["MJ_JEU"] and vu["minijeux"] == 0:
                vu["minijeux"] = 1
                attendu = RESPIRE if jeu_attendu is None else jeu_attendu
                assert jeu.lire("wMjJeu") == attendu, f"le mini-jeu lance n'est pas le numero {attendu}"
                (minijeu or jouer_quatre)(jeu)
        elif e == ETATS["ETAT_FIN_MISSION"]:
            if jeu.lire("wFmPhase") == tm.FM_ATTENTE and jeu.lire("wFmGarde") == 0:
                vu["fin_mission"] += 1
                jeu.tenir("a", 3)
        elif e == ETATS["ETAT_COFFRE"]:
            if tv.COF and jeu.lire("wCoffrePhase") in (tv.COF["COF_ATTENDRE"], tv.COF["COF_FIN"]) and jeu.lire("wCoffreGardeA") == 0:
                vu["coffres"] += 1
                jeu.tenir("a", 2)
        elif e == ETAT_SCRIPT and jeu.lire("hBoite") == 1 and jeu.lire("wDlgPhase") in (tv.DLG["DLG_ATTENTE"], tv.DLG["DLG_CHOIX"]):
            lu = [l for l in tc.lignes(jeu) if l]
            if lu and (not vu["boites"] or vu["boites"][-1] != lu):
                vu["boites"].append(lu)
            if jeu.lire("wDlgPhase") == tv.DLG["DLG_CHOIX"] and tv.est_une_offre(lu):
                jeu.attendre(tm.tc.GARDE + 3)
                if vu["offres"] < refus:
                    tm.tc.presser(jeu, "down")
                tm.tc.presser(jeu, "a")
                vu["offres"] += 1
                for _ in range(60):
                    if jeu.lire("hEtat") != ETAT_SCRIPT or jeu.lire("wDlgPhase") != tv.DLG["DLG_CHOIX"]:
                        break
                    jeu.pb.tick(1)
            elif jeu.lire("wDlgPhase") == tv.DLG["DLG_CHOIX"] and not (lu and lu[0].startswith(">")):
                pass            # la phase « choix » est celle d'avant : le texte suivant n'a pas encore commence (le mini-jeu est passe entre les deux)
            elif jeu.lire("wDlgPhase") == tv.DLG["DLG_CHOIX"]:
                jeu.attendre(tm.tc.GARDE + 3)
                for _ in range(reponses[faits]):
                    tm.tc.presser(jeu, "down")
                tm.tc.presser(jeu, "a")
                faits += 1
                vu["choix"] += 1
                for _ in range(60):             # le choix est pris : on attend qu'il quitte l'ecran (le mini-jeu peut suivre tout de suite)
                    if jeu.lire("hEtat") != ETAT_SCRIPT or jeu.lire("wDlgPhase") != tv.DLG["DLG_CHOIX"]:
                        break
                    jeu.pb.tick(1)
            else:
                jeu.tenir("a", 2)
        jeu.attendre(2)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION, f"le jeu ne revient pas a l'exploration (hEtat={jeu.lire('hEtat')})"
    jeu.attendre(5)
    return vu


def vues(nom):
    """Les boites que l'enfant voit pour le texte `nom` : ses boites, puis (s'il pose une question) la boite des reponses, la premiere marquee « > »."""
    boites = [[re.sub(r"<[A-Z_]+>", ">", l) for l in b] for b in tc.attendues(nom)]   # un symbole de la police se lit « > » a l'ecran
    b = TEXTES.par_nom[nom].boites[-1]
    if b.choix:
        rep = [texte for texte, _ in b.reponses]
        boites = boites + [[">" + rep[0]] + rep[1:]]
    return boites


def jouer_quatre(jeu):
    """Quatre respirations, puis B quand « C'est fait » est a l'ecran."""
    respirer(jeu, R["RS_RESPIRATIONS"])
    attendre_etape(jeu, R["RE_FINI"])
    jeu.tenir("b", 2)


def lise_parle(jeu):
    tv.aborder(jeu, *LISE)


# ------------------------------------------------------------------ les numeros et les donnees
def test_les_numeros_de_je_respire_sont_ceux_des_sources(v):
    v.verifier("la mission « Je respire » a le numero 18 (reserve a ce lot)", M_RESPIRE, 18)
    v.verifier("le mini-jeu a une place libre dans la liste, qui n'est ni 0 ni celle de l'essai",
               0 < RESPIRE < MJ["MJ_NB"] and RESPIRE != MJ["MJ_ESSAI"], True)
    jeu = tmj.demarrer()
    banque = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_MINIJEUX")["BANQUE_MINIJEUX"]
    v.verifier("le corps du mini-jeu est en banque du chantier, jamais en banque 0",
               (jeu.symboles["RespireArrivee"][0], jeu.symboles["RespireTour"][0]), (banque, banque))
    v.verifier("MiniJeuxTable a ses deux routines a la place MJ_RESPIRE",
               jeu_table(jeu, RESPIRE)[:2] == [jeu.symboles["RespireArrivee"][1], jeu.symboles["RespireTour"][1]], True)
    v.verifier("les tuiles du cercle sont dans la zone de la police, pas de tuile de plus (numeros < 160)",
               all(t < 160 for t in TUILES.values()), True)
    v.verifier("quatre respirations", R["RS_RESPIRATIONS"], 4)
    jeu.fin()


def jeu_table(jeu, n):
    """Les trois mots (arrivee, tour, titre) de la ligne n de MiniJeuxTable."""
    banque, adr = jeu.symboles["MiniJeuxTable"]
    m = jeu.pb.memory
    base = adr + n * MJ["MJ_E_TAILLE"]
    return [m[banque, base + 2 * k] | (m[banque, base + 2 * k + 1] << 8) for k in range(3)]


def test_les_textes_de_lise_sont_simples_et_sans_mot_medical(v):
    noms = [n for n in TEXTES.par_nom if n.startswith("respire_")]
    v.verifier("six textes de Lise", len(noms), 6)
    for n in noms:
        t = TEXTES.par_nom[n]
        corps = " ".join(l for b in t.boites for l in b.lignes)
        v.verifier(f"{n} : aucun mot medical", MOTS_INTERDITS.search(corps) is None, True)
    v.verifier("la mission : titre, etapes et bilan sans mot medical",
               MOTS_INTERDITS.search(open(os.path.join(DONNEES, "missions", "respire.txt"), encoding="utf-8").read().split("[je_respire]")[1])
               is None, True)
    msgs = re.findall(r'^\s+ligne18 \w+,\s*"([^"]*)"', open(os.path.join(SRC, "respire.asm"), encoding="utf-8").read(), re.M)
    v.verifier("cinq messages du cercle, sans mot medical", (len(msgs), MOTS_INTERDITS.search(" ".join(msgs)) is None), (5, True))


def test_lise_est_ou_la_donnee_la_met(v):
    texte = open(os.path.join(DONNEES, "ecrans", "mou-12.txt"), encoding="utf-8").read()
    m = re.search(r"perso lise (\d+) (\d+) .*script=(?:RespireLise|LiseAiguillage)", texte)   # A8 : depuis « Quatre adultes », l'ecran nomme l'aiguillage de Lise
    v.verifier("Lise de MOU-12 porte le script RespireLise, a la case prevue par ce test", (m is not None) and (int(m[1]), int(m[2])), LISE)


# ------------------------------------------------------------------ le mini-jeu seul
def test_le_cercle_grandit_attend_a_et_compte_quatre(v):
    jeu = tmj.demarrer()
    # une console ne met pas la memoire a zero : on la salit avant de lancer
    for k in range(16):
        jeu.pb.memory[jeu.adresse("wMjLocal") + k] = 0xA5
    tmj.ouvrir_le_jeu(jeu, RESPIRE)
    v.verifier("« Je respire » s'ouvre (il est ouvert, il a une routine)", tmj.lancer(jeu, RESPIRE), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    v.verifier("l'arrivee met ses variables a zero malgre la memoire sale (etape, faites)",
               (etape(jeu), local(jeu, "RS_FAITES")), (R["RE_PAUSE"], 0))
    v.verifier("le titre", tmj.texte_rangee(jeu, MJ["MJ_RANGEE_TITRE"]), "Je respire")
    v.verifier("le nombre de respirations commence a 0", nombre(jeu), "Respirations:0")
    jeu.pb.tick(3)
    v.verifier("au depart le cercle est petit : le centre est un coin arrondi, la place du grand cercle est vide",
               (tuile(jeu, CENTRE), tuile(jeu, COIN)), (TUILES["TUILE_DISQUE_COIN"], TUILES["TUILE_ESPACE"]))
    # A trop tot : rien ne compte
    for _ in range(3):
        jeu.tenir("a", 2)
    v.verifier("A tape trop tot (pendant la pause ou l'inspiration) ne compte pas", (local(jeu, "RS_FAITES"), nombre(jeu)), (0, "Respirations:0"))
    attendre_etape(jeu, R["RE_INSPIRE"])
    v.verifier("le message de l'inspiration", message(jeu), "Inspiredoucement")
    attendre_etape(jeu, R["RE_GRAND"])
    v.verifier("quand il est grand, le message dit d'appuyer sur A", message(jeu), "Appuiesur<BOUTON_A>")
    v.verifier("le cercle est grand : taille 4, le centre est plein et son coin haut gauche est arrondi",
               (local(jeu, "RS_TAILLE"), tuile(jeu, CENTRE), tuile(jeu, COIN)),
               (4, TUILES["TUILE_DISQUE_PLEIN"], TUILES["TUILE_DISQUE_COIN"]))
    os.makedirs(tmj.CAPTURES, exist_ok=True)
    jeu.photo("C2-respire-grand")
    # AUCUN chrono : il attend, tant qu'on veut. (Attente voulue de 600 images : on prouve qu'il ne se passe RIEN.)
    jeu.pb.tick(600)
    v.verifier("pas de chrono : 600 images sans toucher, il attend toujours A, rien n'est compte",
               (etape(jeu), local(jeu, "RS_FAITES")), (R["RE_GRAND"], 0))
    jeu.tenir("a", 2)
    attendre_etape(jeu, R["RE_SOUFFLE"])
    v.verifier("A : une respiration de plus (compteur et record)", (local(jeu, "RS_FAITES"), nombre(jeu)), (1, "Respirations:1"))
    v.verifier("le message du souffle", message(jeu), "Souffledoucement")
    jeu.photo("C2-respire-souffle")
    attendre_etape(jeu, R["RE_PAUSE"])
    v.verifier("le cercle est redevenu petit", (local(jeu, "RS_TAILLE"), tuile(jeu, COIN)), (1, TUILES["TUILE_ESPACE"]))
    respirer(jeu, 3)                    # deuxieme, troisieme, quatrieme
    attendre_etape(jeu, R["RE_FINI"])
    v.verifier("quatre respirations : « C'est fait », le cercle reste petit", (message(jeu), local(jeu, "RS_FAITES"), local(jeu, "RS_TAILLE")),
               ("C'estfait.Merci", 4, 1))
    v.verifier("le record du cadre montre 4", tmj.compact(tmj.texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:4")
    jeu.photo("C2-respire-fini")
    jeu.tenir("a", 2)
    jeu.pb.tick(30)
    v.verifier("A apres la quatrieme ne change plus rien", (etape(jeu), local(jeu, "RS_FAITES")), (R["RE_FINI"], 4))
    tmj.quitter(jeu)
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("B sort : retour a l'exploration, le record 4 est garde", tmj.record(jeu, RESPIRE), 4)
    jeu.fin()


def test_b_sort_sans_une_seule_respiration_et_le_cercle_se_relance(v):
    jeu = tmj.demarrer()
    tmj.ouvrir_le_jeu(jeu, RESPIRE)
    tmj.un_tour_de_jeu(jeu, RESPIRE)
    v.verifier("B tout de suite : retour a l'exploration, record 0", (jeu.lire("hEtat"), tmj.record(jeu, RESPIRE)), (ETAT_EXPLORATION, 0))
    v.verifier("on peut y rejouer (rien n'est ferme apres une sortie)", tmj.lancer(jeu, RESPIRE), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    v.verifier("la deuxieme partie repart de zero", (etape(jeu), local(jeu, "RS_FAITES")), (R["RE_PAUSE"], 0))
    jeu.fin()


# ------------------------------------------------------------------ la mission, aux vraies touches
def test_la_mission_se_joue_chez_lise_aux_vraies_touches(v):
    jeu = au_bureau(visites=3)
    v.verifier("on est dans le bureau de Lise", jeu.lire("wEcranNum"), tc.E["MOU_12"])
    avant = (tc.drapeau(jeu, "respire_pris"), tc.drapeau(jeu, "respire_fini"), tmj.est_ouvert(jeu, RESPIRE))
    v.verifier("avant : ni mission, ni mini-jeu ouvert", avant, (False, False, False))
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(0,))             # « Oui, d'accord » ; le pilote joue ensuite quatre respirations puis B
    attendues = [vues("respire_lise_offre"), vues("respire_lise_debut"), vues("respire_lise_fin")]
    v.verifier("Lise a dit son offre, puis comment faire, puis son mot de la fin (les boites lues a l'ecran)",
               vu["boites"], [b for t in attendues for b in t])
    v.verifier("le mini-jeu s'est lance une fois", vu["minijeux"], 1)
    v.verifier("l'ecran de fin de mission est venu, puis le coffre", (vu["fin_mission"] >= 1, vu["coffres"] >= 1), (True, True))
    v.verifier("apres : mission commencee et finie, mini-jeu ouvert, record 4",
               (tc.drapeau(jeu, "respire_pris"), tc.drapeau(jeu, "respire_fini"), tmj.est_ouvert(jeu, RESPIRE), tmj.record(jeu, RESPIRE)),
               (True, True, True, 4))
    v.verifier("la mission est marquee finie", tm.lire_tab(jeu, "wMissionEtapes", M_RESPIRE), tm.FINIE)
    v.verifier("le jeu est revenu en exploration, dans le bureau de Lise", (jeu.lire("hEtat"), jeu.lire("wEcranNum"), jeu.lire("wMjActif")),
               (ETAT_EXPLORATION, tc.E["MOU_12"], 0))
    jeu.photo("C2-respire-retour")
    # apres la mission : Lise propose d'en refaire, sans mission
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(0,))
    v.verifier("Lise propose de respirer encore (« Oui, encore »), le mini-jeu se relance, puis elle remercie",
               (vu["boites"], vu["minijeux"], vu["fin_mission"]),
               ([b for t in (vues("respire_lise_encore"), vues("respire_lise_merci")) for b in t], 1, 0))
    jeu.fin()


def test_on_ne_perd_pas_et_on_ne_reste_pas_bloque_en_sortant_tout_de_suite(v):
    jeu = au_bureau(visites=3)
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(0,), minijeu=lambda j: j.tenir("b", 2))     # B des l'arrivee : aucune respiration
    v.verifier("sans une respiration, Lise dit la meme chose et la mission finit quand meme",
               (tc.drapeau(jeu, "respire_fini"), tm.lire_tab(jeu, "wMissionEtapes", M_RESPIRE), tmj.record(jeu, RESPIRE)),
               (True, tm.FINIE, 0))
    v.verifier("... les memes boites de fin", vu["boites"][-len(vues("respire_lise_fin")):], vues("respire_lise_fin"))
    jeu.fin()


def test_non_merci_ne_commence_rien_et_la_porte_reste_ouverte(v):
    jeu = au_bureau(visites=3)
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(1,))             # « Pas maintenant »
    v.verifier("Lise dit « ma porte est ouverte » ; aucun mini-jeu, aucune mission",
               (vu["boites"][-1], vu["minijeux"], tc.drapeau(jeu, "respire_pris"), tmj.est_ouvert(jeu, RESPIRE)),
               (vues("respire_lise_non")[-1], 0, False, False))
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(0,))
    v.verifier("elle redemande la fois suivante : on peut dire oui ensuite", (vu["minijeux"], tc.drapeau(jeu, "respire_fini")), (1, True))
    jeu.fin()


def test_les_trois_premieres_visites_chez_lise_sont_celles_d_avant(v):
    jeu = au_bureau(visites=0)
    lise_parle(jeu)
    vu = pilote(jeu)
    v.verifier("1re visite : elle se presente (le texte d'avant), aucune proposition", (vu["boites"], vu["minijeux"]),
               (vues("college_lise_visite"), 0))
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(0,))             # « Je suis perdu »
    v.verifier("2e visite : « Tu veux me dire quelque chose ? » comme avant", vu["boites"][0], vues("college_lise_bureau")[0])
    v.verifier("... et toujours aucun mini-jeu ni mission", (vu["minijeux"], tc.drapeau(jeu, "respire_pris")), (0, False))
    lise_parle(jeu)
    vu = pilote(jeu)
    v.verifier("3e visite : « Re-bonjour » comme avant (test_college), toujours rien de nouveau",
               (vu["boites"], vu["minijeux"], tc.drapeau(jeu, "respire_bis")), (vues("college_lise_bis"), 0, True))
    lise_parle(jeu)
    vu = pilote(jeu, reponses=(1,))
    v.verifier("4e visite : la proposition de respirer (et on dit non)", vu["boites"][0], vues("respire_lise_offre")[0])
    jeu.fin()
