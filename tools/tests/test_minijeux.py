"""T55 : le cadre commun des mini-jeux (src/minijeux.asm), essaye avec un VRAI mini-jeu : « Karate » (src/karate.asm).
Le mini-jeu d'essai de T55 (minijeux_essai.asm) a ete retire quand « Foot » a pris la derniere place : le cadre est teste avec Karate, dont on
fixe le score (wMjLocal + KA_COUPS) pour le record. Les mini-jeux eux-memes se testent dans test_karate.py, test_foot.py...

On verifie :
  - un mini-jeu FERME ne s'ouvre pas (bit « ouvert » a zero, numero sans routine, numero hors liste) : le script continue ;
  - un mini-jeu ouvert se lance depuis un lieu (la commande de script `minijeu N`), montre son ecran, et se quitte avec B ;
    B marche a tout moment : pendant les fondus d'entree comme pendant le jeu ;
  - aucun compte a rebours, aucun echec : laisse a lui-meme, le jeu reste la, la phase et le record ne changent pas ;
  - le carnet (Start) ne s'ouvre pas pendant un mini-jeu ;
  - le record est garde dans le bloc commun de la sauvegarde (4 bits par jeu, sans abimer le voisin), ne baisse jamais,
    et revient apres un redemarrage de la console ;
  - cohabitation (ressources-partagees.md, section 4) : apres un mini-jeu, l'etat, la fenetre, les personnages, la file
    et l'image sont ceux d'avant ; le mini-jeu s'enchaine avec le carnet et avec une boite de dialogue, dans les deux sens.
Aucun numero du jeu n'est recopie ici : etats, phases, commandes, octets de sauvegarde et numero du jeu d'essai sont lus
a la source (src/materiel.inc, src/minijeux.inc, src/script.inc, src/sauvegarde.inc, src/karate.asm).
"""
import os

from outils import RACINE, Jeu, lire_constantes
from test_ecran import appeler
import test_choix as tc
import test_missions as tm
import test_scripts as ts
from test_textes import CODE_VERS_CAR, POLICE

SRC = os.path.join(RACINE, "src")
CAPTURES = os.path.join(RACINE, "docs", "captures")      # (test_karate.py y range ses captures)
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_SCRIPT, ETAT_MINIJEU, ETAT_CARNET = (
    ETATS[n] for n in ("ETAT_EXPLORATION", "ETAT_SCRIPT", "ETAT_MINIJEU", "ETAT_CARNET"))
MJ = lire_constantes(os.path.join(SRC, "minijeux.inc"), r"MJ_[A-Z_0-9]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVC_MINIJEUX|SVC_JETONS|SAUVE_TAILLE")
SYMBOLES = {c: "<" + n.upper() + ">" for n, c in POLICE.symboles.items()}

REF = MJ["MJ_KARATE"]                  # le mini-jeu qui sert a essayer le cadre
KA = lire_constantes(os.path.join(SRC, "karate.asm"), r"KA_COUPS")
MAX = MJ["MJ_RECORD_MAX"]
SC_MINIJEU, SC_FIN, SC_POINTS = SC["SC_MINIJEU"], SC["SC_FIN"], SC["SC_POINTS"]
LCDC = 0xFF40
LCDC_FENETRE = 0x20     # bit 5 : la fenetre
LCDC_PERSOS = 0x02      # bit 1 : les personnages
ENTREE_MAX = 300        # du lancement au jeu : quatre fondus de quelques images
RETOUR_MAX = 300        # de B a l'etat de retour


# ------------------------------------------------------------------ petits outils
def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION, "le jeu n'est pas en exploration au demarrage"
    return jeu


def ecrire(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def marquer(jeu, score):
    """Le score du mini-jeu de reference (le cadre le lit chaque image et en garde le record) : on le fixe, comme si on avait joue."""
    ecrire(jeu, "wMjLocal", score, KA["KA_COUPS"])
    jeu.attendre(4)


def ouvrir_le_jeu(jeu, n=REF):
    appeler(jeu, "MiniJeuOuvrir", A=n)


def lancer(jeu, n=REF, retour=ETAT_EXPLORATION):
    """Lance comme le fera un autre chantier : LancerMiniJeu (A = le numero, B = l'etat ou revenir). Rend la retenue."""
    return appeler(jeu, "LancerMiniJeu", A=n, B=retour)["carry"]


def attendre_phase(jeu, phase, limite=ENTREE_MAX):
    """Attend un ETAT du jeu : l'etat mini-jeu, dans cette phase, avec une limite. Rend les images prises."""
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_MINIJEU and jeu.lire("wMjPhase") == phase:
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"le mini-jeu n'a pas atteint la phase {phase} en {limite} images "
                         f"(etat {jeu.lire('hEtat')}, phase {jeu.lire('wMjPhase')})")


def attendre_etat(jeu, etat, limite=RETOUR_MAX):
    for i in range(limite):
        if jeu.lire("hEtat") == etat and (etat == ETAT_MINIJEU or jeu.lire("wMjActif") == 0):
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"l'etat {etat} n'est pas venu en {limite} images (etat {jeu.lire('hEtat')}, "
                         f"phase {jeu.lire('wMjPhase')})")


def quitter(jeu):
    jeu.tenir("b", 2)


def taper_a(jeu, fois):
    for _ in range(fois):
        jeu.tenir("a", 2)
    jeu.attendre(6)


def carte(jeu, col, rangee):
    return jeu.pb.memory[0x9800 + rangee * 32 + col]


def texte_rangee(jeu, rangee):
    """Le texte de la rangee (colonnes 1 a 18, sans le cadre), espaces de bord retires."""
    return "".join(CODE_VERS_CAR.get(carte(jeu, c, rangee)) or SYMBOLES.get(carte(jeu, c, rangee), "?")
                   for c in range(1, 19)).strip()


def compact(texte):
    return "".join(texte.split())


def image(jeu):
    m = jeu.pb.memory
    return ([m[0x9800 + r * 32 + c] for r in range(18) for c in range(20)],
            [m[1, 0x9800 + r * 32 + c] for r in range(18) for c in range(20)])


def record(jeu, n=REF):
    return appeler(jeu, "MiniJeuRecord", A=n)["A"]


def est_ouvert(jeu, n=REF):
    return appeler(jeu, "MiniJeuEstOuvert", A=n)["carry"]


def octet_sauvegarde(jeu, k):
    """L'octet k du champ SVC_MINIJEUX, dans le bloc commun en memoire vive."""
    return jeu.pb.memory[jeu.adresse("wSauveCommun") + SV["SVC_MINIJEUX"] + k]


def un_tour_de_jeu(jeu, n=REF, retour=ETAT_EXPLORATION, score=0):
    """Lance, attend le jeu, fixe le score (si > 0), quitte avec B, attend le retour."""
    assert lancer(jeu, n, retour) is False, "le mini-jeu ouvert a ete refuse"
    attendre_phase(jeu, MJ["MJ_JEU"])
    if score:
        marquer(jeu, score)
    quitter(jeu)
    attendre_etat(jeu, retour)
    jeu.attendre(10)


def essai_script(*items):
    """Un jeu ou l'habitant de l'ecran d'essai (des tests) a ce script. Rend l'essai ; A n'est PAS encore tape."""
    return tc.essai_habitant(tm.octets(*items))


# ------------------------------------------------------------------ les numeros
def test_les_numeros_du_cadre_sont_ceux_des_sources(v):
    v.verifier("14 mini-jeux (SVC_MINIJEUX : 9 octets = 16 bits « ouvert » + 14 records de 4 bits ; la liste n'a pas grandi avec « Foot »)", MJ["MJ_NB"], 14)
    v.verifier("le mini-jeu de reference (Karate) a une place dans la liste, et « Foot » la derniere (13) : plus de mini-jeu d'essai",
               (REF < MJ["MJ_NB"], MJ["MJ_FOOT"], "MJ_ESSAI" in MJ), (True, MJ["MJ_NB"] - 1, False))
    v.verifier("le record tient sur 4 bits", MAX, 15)
    v.verifier("l'etat des mini-jeux est celui de materiel.inc (12 d'apres T25)", ETAT_MINIJEU, 12)
    v.verifier("la commande de script est `minijeu` (20 d'apres T25)", SC_MINIJEU, 20)
    banques = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_MINIJEUX")
    jeu = demarrer()
    banque, adresse = jeu.symboles["MiniJeuTour"]
    v.verifier("le corps du cadre est dans la banque du chantier, pas en banque 0", banque, banques["BANQUE_MINIJEUX"])
    v.verifier("EtatMiniJeu et CmdMiniJeu restent en banque 0", (jeu.symboles["EtatMiniJeu"][0], jeu.symboles["CmdMiniJeu"][0]), (0, 0))
    jeu.fin()


# ------------------------------------------------------------------ un mini-jeu ferme ne s'ouvre pas
def test_un_mini_jeu_ferme_ne_s_ouvre_pas(v):
    jeu = demarrer()
    v.verifier("au depart, le mini-jeu de reference est ferme", est_ouvert(jeu), False)
    v.verifier("fermé : LancerMiniJeu le refuse (retenue 1)", lancer(jeu), True)
    jeu.attendre(30)
    v.verifier("fermé : rien ne s'est lance (etat exploration, aucun mini-jeu actif)",
               (jeu.lire("hEtat"), jeu.lire("wMjActif")), (ETAT_EXPLORATION, 0))
    ouvrir_le_jeu(jeu)
    v.verifier("MiniJeuOuvrir leve le bit de ce jeu", est_ouvert(jeu), True)
    autres = [n for n in range(MJ["MJ_NB"]) if n != REF and est_ouvert(jeu, n)]
    v.verifier("... et seulement le sien", autres, [])
    v.verifier("un numero hors liste n'est jamais ouvert", est_ouvert(jeu, MJ["MJ_NB"]), False)
    avant = [octet_sauvegarde(jeu, k) for k in range(9)]
    ouvrir_le_jeu(jeu, MJ["MJ_NB"] + 3)
    v.verifier("MiniJeuOuvrir avec un numero hors liste ne change aucun octet du champ",
               [octet_sauvegarde(jeu, k) for k in range(9)], avant)
    ouvrir_le_jeu(jeu, 0)
    v.verifier("ouvert mais sans routine d'arrivee (pas encore ecrit) : refuse", lancer(jeu, 0), True)
    v.verifier("un numero hors liste est refuse", lancer(jeu, MJ["MJ_NB"]), True)
    jeu.attendre(10)
    v.verifier("toujours en exploration", (jeu.lire("hEtat"), jeu.lire("wMjActif")), (ETAT_EXPLORATION, 0))
    jeu.fin()


def test_la_commande_minijeu_d_un_jeu_ferme_laisse_le_script_continuer(v):
    for n in (REF, 0, 200):
        e = essai_script(SC_MINIJEU, n, SC_POINTS, 7, SC_FIN)
        jeu = e.jeu
        ts.appuyer_a(jeu)
        vu = False
        for _ in range(90):
            vu = vu or jeu.lire("hEtat") == ETAT_MINIJEU
            jeu.pb.tick(1)
        v.verifier(f"`minijeu {n}` ferme : l'ecran ne s'ouvre jamais", vu, False)
        v.verifier(f"`minijeu {n}` ferme : le script continue (points 7) et finit en exploration",
                   (jeu.lire("wPointsMission"), jeu.lire("hEtat")), (7, ETAT_EXPLORATION))
        e.fin()
    # le meme pour un mini-jeu ouvert quand un autre est deja lance : un seul a la fois
    jeu = demarrer()
    ouvrir_le_jeu(jeu)
    lancer(jeu)
    attendre_phase(jeu, MJ["MJ_JEU"])
    v.verifier("un second lancement pendant le jeu est refuse", lancer(jeu), True)
    v.verifier("... et ne dérange rien", (jeu.lire("hEtat"), jeu.lire("wMjPhase")), (ETAT_MINIJEU, MJ["MJ_JEU"]))
    jeu.fin()


# ------------------------------------------------------------------ depuis un lieu, B, record
def test_le_mini_jeu_s_ouvre_depuis_un_script_et_se_quitte_avec_b(v):
    e = essai_script(SC_MINIJEU, REF, SC_POINTS, 7, SC_FIN)
    jeu = e.jeu
    ouvrir_le_jeu(jeu)
    avant = image(jeu)
    ts.appuyer_a(jeu)                   # l'habitant lance son script : `minijeu N`
    attendre_phase(jeu, MJ["MJ_JEU"])
    v.verifier("la commande a lance le mini-jeu (etat, jeu, retour au script)",
               (jeu.lire("hEtat"), jeu.lire("wMjJeu"), jeu.lire("wMjRetour")), (ETAT_MINIJEU, REF, ETAT_SCRIPT))
    v.verifier("le script attend : `points 7` n'a pas encore eu lieu", jeu.lire("wPointsMission"), 0)
    jeu.attendre(5)
    v.verifier("pas de fenetre : ni boite ni carnet, la fenetre est eteinte, les personnages ne s'affichent pas",
               (jeu.lire("hBoite"), jeu.lire("hCarnet"), jeu.pb.memory[LCDC] & (LCDC_FENETRE | LCDC_PERSOS)), (0, 0, 0))
    v.verifier("le titre est celui de la table (Karaté)", texte_rangee(jeu, MJ["MJ_RANGEE_TITRE"]), "Karaté")
    v.verifier("l'invite dit que B quitte", "Quitter" in texte_rangee(jeu, MJ["MJ_RANGEE_INVITE"]), True)
    v.verifier("le record du depart est 0", compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:0")
    marquer(jeu, 7)
    v.verifier("le jeu rend 7 : le record suit (il vient d'etre battu) : 7", compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:7")
    marquer(jeu, 12)
    v.verifier("douze : deux chiffres", compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:12")
    quitter(jeu)
    attendre_etat(jeu, ETAT_SCRIPT)
    v.verifier("B : le cadre rend la main au script (etat script, plus de parleur)",
               (jeu.lire("hEtat"), jeu.lire("wScriptParleur")), (ETAT_SCRIPT, ts.RIEN))
    for _ in range(RETOUR_MAX):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            break
        jeu.pb.tick(1)
    jeu.attendre(10)
    v.verifier("le script reprend a la commande suivante (`points 7`) et finit : exploration",
               (jeu.lire("wPointsMission"), jeu.lire("hEtat"), jeu.lire("wMjActif")), (7, ETAT_EXPLORATION, 0))
    v.verifier("l'ecran d'exploration est revenu entier (les 360 cases, tuiles et palettes)", image(jeu) == avant, True)
    v.verifier("le record est garde : 12", record(jeu), 12)
    e.fin()


def test_b_quitte_a_tout_moment(v):
    for phase_nom in ("MJ_SORTIE", "MJ_ENTREE", "MJ_JEU"):
        jeu = demarrer()
        ouvrir_le_jeu(jeu)
        avant = image(jeu)
        lancer(jeu)
        if phase_nom == "MJ_ENTREE":
            attendre_phase(jeu, MJ["MJ_ENTREE"])
            jeu.pb.tick(2)      # le fondu d'entree est commence, pas fini
        elif phase_nom == "MJ_JEU":
            attendre_phase(jeu, MJ["MJ_JEU"])
        else:
            attendre_phase(jeu, MJ["MJ_SORTIE"])
        phase_vue = jeu.lire("wMjPhase")
        quitter(jeu)
        try:
            attendre_etat(jeu, ETAT_EXPLORATION)
            ok = True
        except AssertionError:
            ok = False
        jeu.attendre(10)
        v.verifier(f"B tape pendant {phase_nom} (phase {phase_vue}) : retour a l'exploration, plus de mini-jeu",
                   (ok, jeu.lire("hEtat"), jeu.lire("wMjActif")), (True, ETAT_EXPLORATION, 0))
        v.verifier(f"B tape pendant {phase_nom} : l'ecran d'exploration est entier", image(jeu) == avant, True)
        v.verifier(f"B tape pendant {phase_nom} : fenetre eteinte, personnages revenus",
                   (jeu.lire("hBoite"), jeu.lire("hCarnet"), jeu.pb.memory[LCDC] & (LCDC_FENETRE | LCDC_PERSOS)),
                   (0, 0, LCDC_PERSOS))
        v.verifier(f"B tape pendant {phase_nom} : le heros marche de nouveau", True, True)
        x0 = jeu.position()[0]
        jeu.tenir("right", 8)
        v.verifier(f"B tape pendant {phase_nom} : le gendarme marche de nouveau", jeu.position()[0] != x0, True)
        jeu.fin()


def test_aucun_compte_a_rebours_et_aucun_echec(v):
    jeu = demarrer()
    ouvrir_le_jeu(jeu)
    lancer(jeu)
    attendre_phase(jeu, MJ["MJ_JEU"])
    marquer(jeu, 4)
    avant = (jeu.lire("wMjPhase"), jeu.lire("wMjMeilleur"), compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])))
    jeu.attendre(60 * 40)       # quarante secondes sans toucher a rien
    apres = (jeu.lire("wMjPhase"), jeu.lire("wMjMeilleur"), compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])))
    v.verifier("40 secondes sans toucher : le jeu est toujours la, ni fin, ni perte (phase, record)",
               (jeu.lire("hEtat"), apres == avant), (ETAT_MINIJEU, True))
    marquer(jeu, MAX)
    v.verifier("le maximum du record (15) s'ecrit, et rien ne se passe de mal",
               (jeu.lire("hEtat"), compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"]))), (ETAT_MINIJEU, f"Record:{MAX}"))
    # il n'y a aucune phase « perdu » : le cadre n'a que ces phases-la
    phases = sorted(n for n in MJ if n in ("MJ_SORTIE", "MJ_CHARGE", "MJ_ENTREE", "MJ_JEU", "MJ_FERME", "MJ_RECHARGE", "MJ_REENTREE"))
    v.verifier("sept phases, dont aucune de defaite ou de temps ecoule",
               sorted(MJ[n] for n in phases), list(range(7)))
    jeu.fin()


def test_le_carnet_ne_s_ouvre_pas_pendant_un_mini_jeu(v):
    jeu = demarrer()
    ouvrir_le_jeu(jeu)
    lancer(jeu)
    for phase_nom in ("MJ_ENTREE", "MJ_JEU"):
        attendre_phase(jeu, MJ[phase_nom])
        for touche in ("start", "select"):
            jeu.tenir(touche, 3)
            jeu.attendre(30)
            v.verifier(f"{touche} pendant {phase_nom} : ni carnet, ni boite, le mini-jeu continue",
                       (jeu.lire("hEtat"), jeu.lire("hCarnet"), jeu.lire("hBoite"),
                        jeu.pb.memory[LCDC] & LCDC_FENETRE), (ETAT_MINIJEU, 0, 0, 0))
    v.verifier("le carnet n'est pas l'etat courant", jeu.lire("hEtat") != ETAT_CARNET, True)
    quitter(jeu)
    attendre_etat(jeu, ETAT_EXPLORATION)
    jeu.attendre(10)
    jeu.tenir("start", 3)
    jeu.attendre(40)
    v.verifier("apres le mini-jeu, Start ouvre le carnet comme avant", jeu.lire("hEtat"), ETAT_CARNET)
    jeu.fin()


# ------------------------------------------------------------------ le record, dans la sauvegarde commune
def nibble(jeu, n):
    """Le record du mini-jeu n, lu dans le bloc commun (octet 2 + n / 2 ; bits hauts si n est impair)."""
    return (octet_sauvegarde(jeu, 2 + n // 2) >> (4 if n % 2 else 0)) & 15


def poser_nibble(jeu, n, valeur):
    k = 2 + n // 2
    decalage = 4 if n % 2 else 0
    octet = octet_sauvegarde(jeu, k) & ~(15 << decalage) & 255
    ecrire(jeu, "wSauveCommun", octet | (valeur << decalage), SV["SVC_MINIJEUX"] + k)


def test_le_record_est_garde_dans_la_sauvegarde_commune(v):
    jeu = demarrer()
    ouvrir_le_jeu(jeu)
    voisin, autre_cote = REF - 1, REF + 1       # des records voisins, dans le meme octet ou pas
    ouvrir_le_jeu(jeu, voisin)
    poser_nibble(jeu, voisin, 7)
    if autre_cote < MJ["MJ_NB"]:
        poser_nibble(jeu, autre_cote, 9)
    v.verifier("(depart) le record du mini-jeu de reference est 0", record(jeu), 0)
    un_tour_de_jeu(jeu, score=5)
    v.verifier("premier passage, 5 : le record est 5", record(jeu), 5)
    v.verifier("il est range dans l'octet 2 + N / 2, du bon cote", nibble(jeu, REF), 5)
    v.verifier("le record du voisin n'a pas bouge", nibble(jeu, voisin), 7)
    if autre_cote < MJ["MJ_NB"]:
        v.verifier("l'autre record voisin n'a pas bouge", nibble(jeu, autre_cote), 9)
    v.verifier("les deux jeux sont toujours ouverts", (est_ouvert(jeu), est_ouvert(jeu, voisin)), (True, True))
    un_tour_de_jeu(jeu, score=3)
    v.verifier("un score plus faible (3) ne baisse jamais le record", record(jeu), 5)
    un_tour_de_jeu(jeu)
    v.verifier("quitter sans rien faire ne le baisse pas non plus", record(jeu), 5)
    lancer(jeu)
    attendre_phase(jeu, MJ["MJ_JEU"])
    v.verifier("a l'ouverture suivante, l'ecran montre le record garde : 5",
               compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:5")
    marquer(jeu, 4)
    v.verifier("4 < 5 : l'ecran garde 5", compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:5")
    marquer(jeu, 8)
    v.verifier("8 > 5 : l'ecran montre 8", compact(texte_rangee(jeu, MJ["MJ_RANGEE_RECORD"])), "Record:8")
    quitter(jeu)
    attendre_etat(jeu, ETAT_EXPLORATION)
    jeu.attendre(10)
    v.verifier("le meilleur : 8", record(jeu), 8)
    # la partie a ete gardee : on eteint la console et on la rallume avec la meme memoire de sauvegarde
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(180)
    v.verifier("apres un redemarrage de la console : le record est toujours 8", record(jeu2), 8)
    v.verifier("... le mini-jeu est toujours ouvert", est_ouvert(jeu2), True)
    v.verifier("... le record du voisin a survecu : 7", nibble(jeu2, voisin), 7)
    if autre_cote < MJ["MJ_NB"]:
        v.verifier("... et l'autre : 9", nibble(jeu2, autre_cote), 9)
    jeu2.fin()


def test_le_record_maximum_tient_sur_quatre_bits(v):
    jeu = demarrer()
    ouvrir_le_jeu(jeu)
    un_tour_de_jeu(jeu, score=MAX)
    v.verifier("record maximum : 15", record(jeu), MAX)
    jeu.fin()


# ------------------------------------------------------------------ cohabitation (ressources-partagees.md, section 4)
def etat_du_jeu(jeu):
    m = jeu.pb.memory
    oam = jeu.adresse("wOAM")
    return {"etat": jeu.lire("hEtat"), "boite": jeu.lire("hBoite"), "carnet": jeu.lire("hCarnet"),
            "fenetre": m[LCDC] & LCDC_FENETRE, "persos": m[LCDC] & LCDC_PERSOS,
            "file_vide": jeu.lire("hFileLec") == jeu.lire("hFileEcr"),
            "heros": (jeu.lire("hJoueurX"), jeu.lire("hJoueurY"), jeu.lire("hDirection")),
            "ecran": jeu.lire("wEcranNum"), "zone": jeu.lire("wZoneTuiles"),
            "oam": bytes(m[oam + i] for i in range(160)), "image": image(jeu)}


def test_cohabitation_apres_le_mini_jeu_tout_est_comme_avant(v):
    e = essai_script(SC_MINIJEU, REF, *ts.dire("essai_court"), SC_FIN)
    jeu = e.jeu
    ouvrir_le_jeu(jeu)
    avant = etat_du_jeu(jeu)
    pixels = bytes(jeu.pb.screen.ndarray.tobytes())
    v.verifier("(depart) exploration, ni boite ni carnet, personnages allumes, file vide",
               (avant["etat"], avant["boite"], avant["carnet"], avant["fenetre"], avant["persos"], avant["file_vide"]),
               (ETAT_EXPLORATION, 0, 0, 0, LCDC_PERSOS, True))

    def verifier_retour(nom, attendu):
        apres = etat_du_jeu(jeu)
        pour_comparer = {k: val for k, val in apres.items() if k != "etat"}
        ref = {k: val for k, val in avant.items() if k != "etat"}
        v.verifier(f"{nom} : etat attendu", apres["etat"], attendu)
        v.verifier(f"{nom} : fenetre, carnet, boite, personnages, file, heros, ecran, tuiles, OAM et cases : comme avant",
                   [k for k in ref if ref[k] != pour_comparer[k]], [])

    # 1. depuis un script : le mini-jeu, puis le script reprend et parle
    ts.appuyer_a(jeu)
    attendre_phase(jeu, MJ["MJ_JEU"])
    marquer(jeu, 2)
    quitter(jeu)
    for _ in range(RETOUR_MAX):
        if jeu.lire("hBoite") == 1:
            break
        jeu.pb.tick(1)
    v.verifier("apres le mini-jeu, le script reprend et la boite s'ouvre (`dire`) : le parleur est bien remis a zero",
               (jeu.lire("hEtat"), jeu.lire("hBoite"), jeu.lire("wMjActif")), (ETAT_SCRIPT, 1, 0))
    ts.finir_script(jeu)
    jeu.attendre(10)
    verifier_retour("mini-jeu puis boite", ETAT_EXPLORATION)
    v.verifier("l'image (pixels) est celle d'avant", bytes(jeu.pb.screen.ndarray.tobytes()) == pixels, True)

    # 2. le carnet par-dessus, puis un autre mini-jeu, puis le carnet encore (les deux sens)
    jeu.tenir("start", 3)
    jeu.attendre(40)
    v.verifier("carnet ouvert entre deux mini-jeux", jeu.lire("hEtat"), ETAT_CARNET)
    jeu.tenir("b", 3)
    jeu.attendre(30)
    verifier_retour("mini-jeu puis carnet", ETAT_EXPLORATION)
    assert lancer(jeu) is False
    attendre_phase(jeu, MJ["MJ_JEU"])
    quitter(jeu)
    attendre_etat(jeu, ETAT_EXPLORATION)
    jeu.attendre(10)
    verifier_retour("carnet puis mini-jeu", ETAT_EXPLORATION)
    jeu.tenir("start", 3)
    jeu.attendre(40)
    v.verifier("le carnet s'ouvre encore apres le deuxieme mini-jeu", jeu.lire("hEtat"), ETAT_CARNET)
    jeu.tenir("b", 3)
    jeu.attendre(30)
    verifier_retour("mini-jeu, carnet, mini-jeu, carnet", ETAT_EXPLORATION)
    v.verifier("l'image (pixels) est toujours celle d'avant", bytes(jeu.pb.screen.ndarray.tobytes()) == pixels, True)
    e.fin()
