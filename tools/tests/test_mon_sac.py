"""C1 : le mini-jeu « Mon sac » (src/mon_sac.asm) et la mission « Mon sac, tout seul » (donnees/scripts/mon_sac.asm), JOUES aux vraies touches.

Ce qu'on verifie :
  - la mission se joue de bout en bout, comme un enfant : on marche jusqu'au bureau de sa chambre (INT-10), on lit le bureau (A), le
    texte du soir, le mini-jeu se lance (la commande de script `minijeu_ouvre`), on met dans le sac TOUTES les affaires qu'il faut
    (la liste est CALCULEE depuis donnees/emploi-du-temps.txt), on ferme le sac (SELECT), puis B ; le mot de la fin, l'ecran de fin de
    mission, le coffre, retour a l'exploration. Si la ligne `minijeu_ouvre` du script disparait, ce test echoue (il attend l'etat
    « mini-jeu » lance pour le bon numero) ;
  - la planche montre les bonnes affaires, la case claire se deplace, A met ou ote une coche ;
  - un sac incomplet : les affaires qui manquent passent a l'envers avec un « ! », rien n'est perdu, A refait le sac, le jour ne change pas ;
  - un sac complet (avec des affaires en trop : ce n'est pas une faute) : le score monte, le jour suivant s'affiche ;
  - AUCUN chrono ; B sort a tout moment : la mission reste commencee et le bureau dit « Tu peux y revenir » ; on y revient, on finit ;
  - une memoire pas a zero au demarrage (une vraie console) ne change rien ; aucun mot medical dans les textes.
Aucun numero du jeu n'est recopie : etats, phases, places, missions, variables sont lus a la source ; la liste des affaires est relue
dans donnees/emploi-du-temps.txt par l'outil du jeu (tools/sac.py).
"""
import os
import re
import sys

from outils import RACINE, lire_constantes
import test_college as tc
import test_donner_objet as tdo
import test_minijeux as tmj
import test_missions as tm
import test_respire as tr
import test_visite as tv

sys.path.insert(0, os.path.join(RACINE, "tools"))
import sac  # noqa: E402
import textes  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
ETAT_EXPLORATION, ETAT_SCRIPT, ETAT_MINIJEU = tmj.ETAT_EXPLORATION, tmj.ETAT_SCRIPT, tmj.ETAT_MINIJEU
MJ = tmj.MJ
SAC_MJ = lire_constantes(os.path.join(SRC, "minijeux.inc"), r"MJ_SAC")["MJ_SAC"]
A = lire_constantes(os.path.join(SRC, "mon_sac.asm"), r"SA_[A-Z_0-9]+|SE_[A-Z]+|SM_[A-Z0-9]+")
M_SAC = tm.numero_mission("mon_sac")
TEXTES = textes.charger_textes(DONNEES)
BUREAU = tc.pos(5, 6)                     # a pied, devant le bureau de la chambre (INT-10) : le declencheur est au-dessus
MOTS_INTERDITS = tr.MOTS_INTERDITS
LIMITE = 900                              # images avant de dire « le mini-jeu n'a pas fini de dessiner »

# la liste attendue, relue dans le fichier d'emploi du temps (jamais recopiee ici)
TOUJOURS, MATIERES, JOURS = sac.lire(os.path.join(DONNEES, "emploi-du-temps.txt"))
NOMS = TOUJOURS + list(MATIERES.values())
IDS = list(MATIERES)


def requis(jour):
    """Les affaires (leur numero) qu'il faut le jour `jour` (0 = lundi) : celles de toujours, plus les matieres de la journee."""
    _, ids = JOURS[sac.JOURS[jour]]
    return {*range(len(TOUJOURS)), *(len(TOUJOURS) + IDS.index(m) for m in ids)}


# ------------------------------------------------------------------ petits outils
def loc(jeu, nom, n=1):
    base = jeu.adresse("wMjLocal") + A[nom]
    return jeu.pb.memory[base] if n == 1 else jeu.pb.memory[base] | (jeu.pb.memory[base + 1] << 8)


def jour(jeu):
    return loc(jeu, "SA_JOUR")


def coches(jeu):
    return loc(jeu, "SA_COCHES", 2)


def a_jour(jeu):
    """Rien n'est plus a redessiner : ni les affaires ni le texte (la file video est vidée à la fin d'image)."""
    return loc(jeu, "SA_SALE", 2) == 0 and loc(jeu, "SA_TSALE") == 0


def attendre_sac(jeu, condition=None, limite=LIMITE):
    """Attend un ETAT du mini-jeu, jamais un nombre d'images : l'ecran est a jour (et, si on la donne, la `condition`)."""
    for _ in range(limite):
        if jeu.lire("hEtat") == ETAT_MINIJEU and jeu.lire("wMjPhase") == MJ["MJ_JEU"] and a_jour(jeu) and (condition is None or condition(jeu)):
            jeu.pb.tick(2)
            return
        jeu.pb.tick(1)
    raise AssertionError(f"« Mon sac » n'a pas fini en {limite} images (etat {jeu.lire('hEtat')}, sale {loc(jeu, 'SA_SALE', 2):#x}, "
                         f"texte {loc(jeu, 'SA_TCURS')}, etat du sac {loc(jeu, 'SA_ETAT')})")


def case(jeu, i, k=0):
    """La tuile de la case k de l'affaire i sur la planche (k = 0 : la marque ; 1 a 8 : les lettres)."""
    return tmj.carte(jeu, 1 + 9 * (i & 1) + k, A["SA_RANGEE_ITEMS"] + (i >> 1))


def attribut(jeu, i, k=0):
    """L'attribut de la case : le bit 3 (banque) et la palette, lus dans la banque 1 de la carte."""
    return jeu.pb.memory[1, 0x9800 + (A["SA_RANGEE_ITEMS"] + (i >> 1)) * 32 + 1 + 9 * (i & 1) + k]


def nom_vu(jeu, i):
    return "".join(tmj.CODE_VERS_CAR.get(case(jeu, i, k)) or "?" for k in range(1, 9)).strip()


def car_vers_tuile(c):
    return {v: k for k, v in tmj.CODE_VERS_CAR.items()}[c]


def va(jeu, i):
    """Pousse la croix jusqu'a ce que la case claire soit sur l'affaire i (on lit l'etat, on ne compte pas)."""
    for _ in range(12):
        c = loc(jeu, "SA_CURSEUR")
        if c == i:
            return
        if c >> 1 < i >> 1:
            d = "down"
        elif c >> 1 > i >> 1:
            d = "up"
        else:
            d = "right" if (c & 1) < (i & 1) else "left"
        jeu.tenir(d, 2)
        jeu.pb.tick(2)
    raise AssertionError(f"la case claire n'arrive pas sur l'affaire {i} (elle est sur {loc(jeu, 'SA_CURSEUR')})")


def mettre(jeu, i):
    """Aux vraies touches : va sur l'affaire i et tape A. Attend que la coche ait change."""
    va(jeu, i)
    avant = coches(jeu)
    jeu.tenir("a", 2)
    attendre_sac(jeu, lambda j: coches(j) != avant)


def faire_le_sac(jeu, lesquelles):
    for i in lesquelles:
        mettre(jeu, i)


def fermer(jeu):
    jeu.tenir("select", 2)
    attendre_sac(jeu, lambda j: loc(j, "SA_ETAT") == A["SE_FERME"])


def message(jeu, rangee):
    return tmj.texte_rangee(jeu, rangee)


def completer_le_sac(jeu):
    """Le sac du jour, complet, aux vraies touches, puis on le ferme."""
    faire_le_sac(jeu, sorted(requis(jour(jeu))))
    fermer(jeu)


def au_bureau():
    """Timothee chez maman, dans sa chambre, devant le bureau (une partie neuve)."""
    jeu = tv.eleve_chez_maman()
    assert jeu.lire("wEcranNum") == tc.E["INT_10"]
    return jeu


def lire_le_bureau(jeu):
    tc.lire_zone(jeu, BUREAU, "up")


def mission_en_etape(jeu):
    return tm.lire_tab(jeu, "wMissionEtapes", M_SAC)


# ------------------------------------------------------------------ les numeros et les donnees
def test_les_numeros_et_les_donnees_de_mon_sac(v):
    v.verifier("la mission « Mon sac, tout seul » a le numero 19 (reserve a ce lot)", M_SAC, 19)
    jeu = tmj.demarrer()
    banque = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_MINIJEUX")["BANQUE_MINIJEUX"]
    v.verifier("le corps du mini-jeu est en banque du chantier, jamais en banque 0",
               (jeu.symboles["SacArrivee"][0], jeu.symboles["SacTour"][0]), (banque, banque))
    v.verifier("MiniJeuxTable a ses deux routines a la place MJ_SAC",
               tr.jeu_table(jeu, SAC_MJ)[:2] == [jeu.symboles["SacArrivee"][1], jeu.symboles["SacTour"][1]], True)
    v.verifier("la place est libre dans la liste : ni 0 ni celle de « Foot » ni celle de « Je respire »",
               (0 < SAC_MJ < MJ["MJ_NB"], SAC_MJ not in (MJ["MJ_FOOT"], tr.RESPIRE)), (True, True))
    sac_inc = open(os.path.join(RACINE, "build", "donnees", "sac.inc"), encoding="utf-8").read()
    v.verifier("la liste du jeu (SAC_NB) est celle du fichier d'emploi du temps",
               int(re.search(r"DEF SAC_NB EQU (\d+)", sac_inc)[1]), len(NOMS))
    v.verifier("cinq jours, de lundi a vendredi", int(re.search(r"DEF SAC_JOURS EQU (\d+)", sac_inc)[1]), len(sac.JOURS))
    v.verifier("toute matiere d'un jour est declaree, chaque jour a au moins une matiere",
               all(m in MATIERES for _, ids in JOURS.values() for m in ids) and all(len(ids) >= 1 for _, ids in JOURS.values()), True)
    jeu.fin()


def test_les_textes_de_mon_sac_sont_simples_et_sans_mot_medical(v):
    noms = [n for n in TEXTES.par_nom if n.startswith("sac_")]
    v.verifier("six textes du bureau (M2 : + « une autre mission est en cours »)", len(noms), 6)
    for n in noms:
        t = TEXTES.par_nom[n]
        corps = " ".join(l for b in t.boites for l in b.lignes)
        v.verifier(f"{n} : aucun mot medical", MOTS_INTERDITS.search(corps) is None, True)
    mission = open(os.path.join(DONNEES, "missions", "mon_sac.txt"), encoding="utf-8").read().split("[mon_sac]")[1]
    v.verifier("la mission : titre, etapes et bilan sans mot medical", MOTS_INTERDITS.search(mission) is None, True)
    liste = open(os.path.join(DONNEES, "emploi-du-temps.txt"), encoding="utf-8").read()
    v.verifier("l'emploi du temps : aucun mot medical", MOTS_INTERDITS.search(liste) is None, True)
    msgs = re.findall(r'^\s+ligne18sac \w+,\s*"([^"]*)"', open(os.path.join(SRC, "mon_sac.asm"), encoding="utf-8").read(), re.M)
    v.verifier("six messages du sac, sans mot medical", (len(msgs), MOTS_INTERDITS.search(" ".join(msgs)) is None), (6, True))


def test_le_bureau_porte_le_script_au_dessus_de_la_case_du_test(v):
    texte = open(os.path.join(DONNEES, "ecrans", "int-10.txt"), encoding="utf-8").read()
    m = re.search(r"declencheur (\d+) (\d+) (\d+) (\d+) mode=a script=SacChambre", texte)
    v.verifier("l'ecran de la chambre porte un declencheur « SacChambre »", m is not None, True)
    col, ligne = (BUREAU[0] + 4) // 8, (BUREAU[1] + 8) // 8
    x, y, l, h = (int(g) for g in m.groups())
    v.verifier("la case ou ce test se tient est juste sous le declencheur, dans ses colonnes",
               (x <= col < x + l, ligne == y + h), (True, True))


# ------------------------------------------------------------------ le mini-jeu seul
def test_la_planche_les_coches_et_le_sac_complet(v):
    jeu = tmj.demarrer()
    for k in range(16):                                    # une console ne met pas la memoire a zero : on la salit avant de lancer
        jeu.pb.memory[jeu.adresse("wMjLocal") + k] = 0xA5
    tmj.ouvrir_le_jeu(jeu, SAC_MJ)
    v.verifier("« Mon sac » s'ouvre", tmj.lancer(jeu, SAC_MJ), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_sac(jeu)
    v.verifier("l'arrivee met ses variables a zero malgre la memoire sale (curseur, coches, score)",
               (loc(jeu, "SA_CURSEUR"), coches(jeu), loc(jeu, "SA_TOURS"), loc(jeu, "SA_ETAT")), (0, 0, 0, A["SE_CHOISIR"]))
    j = jour(jeu)
    v.verifier("le jour est un jour de la liste", 0 <= j < len(sac.JOURS), True)
    v.verifier("le titre", tmj.texte_rangee(jeu, MJ["MJ_RANGEE_TITRE"]), "Mon sac")
    v.verifier("l'en-tete dit le jour", tmj.texte_rangee(jeu, A["SA_RANGEE_JOUR"]), "Pour : " + sac.JOURS[j].capitalize())
    v.verifier("la planche montre les affaires du fichier, dans l'ordre", [nom_vu(jeu, i) for i in range(len(NOMS))], NOMS)
    v.verifier("rien n'est coche au depart (la marque est un blanc)",
               {case(jeu, i) for i in range(len(NOMS))}, {car_vers_tuile(" ")})
    v.verifier("la case claire est sur la premiere affaire (palette 5), les autres sont normales",
               [attribut(jeu, i, 1) & 7 for i in range(len(NOMS))], [5] + [attribut(jeu, 1, 1) & 7] * (len(NOMS) - 1))
    os.makedirs(tmj.CAPTURES, exist_ok=True)
    jeu.photo("C1-sac-depart")
    # la croix deplace la case claire, sans sortir de la planche
    jeu.tenir("down", 2)
    jeu.tenir("right", 2)
    jeu.pb.tick(4)
    v.verifier("bas puis droite : la case claire est sur l'affaire 3", loc(jeu, "SA_CURSEUR"), 3)
    jeu.tenir("left", 2)
    jeu.tenir("left", 2)
    jeu.tenir("up", 2)
    jeu.tenir("up", 2)
    jeu.pb.tick(4)
    v.verifier("gauche, gauche, haut, haut : elle est revenue sur la premiere sans sortir de la planche", loc(jeu, "SA_CURSEUR"), 0)
    # A met, A ote
    mettre(jeu, 0)
    attendre_sac(jeu)
    v.verifier("A : la premiere affaire est dans le sac (coche a l'ecran)", (coches(jeu), case(jeu, 0) != car_vers_tuile(" ")), (1, True))
    jeu.tenir("a", 2)
    attendre_sac(jeu, lambda j: coches(j) == 0)
    v.verifier("A encore : elle en sort (la marque redevient un blanc)", (coches(jeu), case(jeu, 0)), (0, car_vers_tuile(" ")))
    # un sac incomplet : on ne met que le necessaire moins une affaire
    il_faut = sorted(requis(j))
    oubliee = il_faut[-1]
    faire_le_sac(jeu, il_faut[:-1])
    jeu.photo("C1-sac-presque")
    fermer(jeu)
    v.verifier("sac incomplet : on voit ce qui manque, le score reste a 0, la mission n'est pas dite finie",
               (case(jeu, oubliee) == car_vers_tuile("!"), loc(jeu, "SA_TOURS"), tc.drapeau(jeu, "sac_fait")), (True, 0, False))
    v.verifier("... les affaires qu'il ne fallait pas, elles, ne sont pas marquees d'un « ! »",
               [i for i in range(len(NOMS)) if case(jeu, i) == car_vers_tuile("!")], [oubliee])
    v.verifier("... le message dit qu'il manque quelque chose, et comment refaire",
               (message(jeu, A["SA_RANGEE_MSG1"]).startswith("Il manque"), "refaire" in message(jeu, A["SA_RANGEE_MSG2"])), (True, True))
    jeu.photo("C1-sac-manque")
    jeu.tenir("a", 2)
    attendre_sac(jeu, lambda j: loc(j, "SA_ETAT") == A["SE_CHOISIR"])
    v.verifier("A : on refait le sac, le meme jour, tout est vide, rien n'est perdu",
               (jour(jeu), coches(jeu), loc(jeu, "SA_TOURS"), loc(jeu, "SA_CURSEUR")), (j, 0, 0, 0))
    # un sac complet, avec une affaire en trop : pas une faute
    en_trop = [i for i in range(len(NOMS)) if i not in requis(j)]
    faire_le_sac(jeu, sorted(requis(j)) + en_trop[:1])
    fermer(jeu)
    v.verifier("sac complet (avec une affaire en trop) : le score monte, rien ne manque, le drapeau de la mission est leve",
               ([i for i in range(len(NOMS)) if case(jeu, i) == car_vers_tuile("!")], loc(jeu, "SA_TOURS"), tc.drapeau(jeu, "sac_fait")),
               ([], 1, True))
    v.verifier("... le message le dit", message(jeu, A["SA_RANGEE_MSG1"]), "Ton sac est prêt !")
    jeu.photo("C1-sac-pret")
    jeu.pb.tick(600)
    v.verifier("pas de chrono : 600 images sans toucher, il attend toujours", (loc(jeu, "SA_ETAT"), loc(jeu, "SA_TOURS")),
               (A["SE_FERME"], 1))
    jeu.tenir("a", 2)
    attendre_sac(jeu, lambda j: loc(j, "SA_ETAT") == A["SE_CHOISIR"])
    j2 = (j + 1) % len(sac.JOURS)
    v.verifier("A : le jour suivant", (jour(jeu), tmj.texte_rangee(jeu, A["SA_RANGEE_JOUR"])), (j2, "Pour : " + sac.JOURS[j2].capitalize()))
    tmj.quitter(jeu)
    tmj.attendre_etat(jeu, ETAT_EXPLORATION)
    v.verifier("B sort : retour a l'exploration, le record (un sac) est garde", tmj.record(jeu, SAC_MJ), 1)
    jeu.fin()


def test_b_sort_sans_rien_et_on_peut_rejouer(v):
    jeu = tmj.demarrer()
    tmj.ouvrir_le_jeu(jeu, SAC_MJ)
    tmj.un_tour_de_jeu(jeu, SAC_MJ)
    v.verifier("B tout de suite : retour a l'exploration, record 0", (jeu.lire("hEtat"), tmj.record(jeu, SAC_MJ)), (ETAT_EXPLORATION, 0))
    v.verifier("on peut y rejouer", tmj.lancer(jeu, SAC_MJ), False)
    tmj.attendre_phase(jeu, MJ["MJ_JEU"])
    attendre_sac(jeu)
    v.verifier("la deuxieme partie repart de zero", (coches(jeu), loc(jeu, "SA_TOURS")), (0, 0))
    jeu.fin()


# ------------------------------------------------------------------ la mission, aux vraies touches
def jouer_sac_complet(jeu):
    attendre_sac(jeu)
    completer_le_sac(jeu)
    jeu.tenir("b", 2)


def jouer_sac_incomplet(jeu):
    attendre_sac(jeu)
    faire_le_sac(jeu, sorted(requis(jour(jeu)))[:1])
    fermer(jeu)
    jeu.tenir("b", 2)


def test_parcours_en_trois_etapes_au_plus_lire_le_bureau_suffit(v):
    """SIMPL-C : lire le bureau lance la mission ET le mini-jeu ; le sac fini = mission gagnee (une seule etape, 3 au plus)."""
    texte = open(os.path.join(tr.DONNEES, "missions", "mon_sac.txt"), encoding="utf-8").read()
    etapes = re.findall(r"^etape (\d+) (.*)$", texte, re.M)
    v.verifier("le carnet : 3 etapes au plus, 18 caracteres au plus chacune", (0 < len(etapes) <= 3, all(len(t) <= 18 for _, t in etapes)), (True, True))
    jeu = au_bureau()
    lire_le_bureau(jeu)                                   # UNE lecture, aucune question
    vu = tr.pilote(jeu, minijeu=jouer_sac_complet, jeu_attendu=SAC_MJ)
    v.verifier("lire le bureau a lance le mini-jeu, sans offre ni choix", (vu["minijeux"], vu["offres"], vu["choix"]), (1, 0, 0))
    v.verifier("le sac fini : mission gagnee", mission_en_etape(jeu), tm.FINIE)
    jeu.fin()


def test_la_mission_se_joue_au_bureau_aux_vraies_touches(v):
    jeu = au_bureau_neuf = au_bureau()
    avant = (tc.drapeau(jeu, "sac_pris"), tc.drapeau(jeu, "sac_fini"), tmj.est_ouvert(jeu, SAC_MJ))
    v.verifier("avant : ni mission, ni mini-jeu ouvert", avant, (False, False, False))
    PORTE_CLES = tdo.objet("OBJET_EL_ACC_PORTE_CLES")
    v.verifier("OBJETS2 : avant, pas de porte-cles", tdo.a_l_objet(jeu, PORTE_CLES), False)
    lire_le_bureau(jeu)
    vu = tr.pilote(jeu, minijeu=jouer_sac_complet, jeu_attendu=SAC_MJ)
    attendues = [tr.vues("sac_chambre_debut"), tr.vues("sac_chambre_fin"), tr.vues("objet_recu")]
    v.verifier("le bureau a dit le texte du soir, puis le mot de la fin, puis « Tu as recu un objet ! » (les boites lues a l'ecran)",
               vu["boites"], [b for t in attendues for b in t])
    v.verifier("OBJETS2 : le porte-cles de sac est dans la collection", tdo.a_l_objet(jeu, PORTE_CLES), True)
    v.verifier("le mini-jeu s'est lance une fois", vu["minijeux"], 1)
    v.verifier("l'ecran de fin de mission est venu, puis le coffre", (vu["fin_mission"] >= 1, vu["coffres"] >= 1), (True, True))
    v.verifier("apres : mission commencee et finie, mini-jeu ouvert, record 1",
               (tc.drapeau(jeu, "sac_pris"), tc.drapeau(jeu, "sac_fini"), tmj.est_ouvert(jeu, SAC_MJ), tmj.record(jeu, SAC_MJ)),
               (True, True, True, 1))
    v.verifier("la mission est marquee finie", mission_en_etape(jeu), tm.FINIE)
    v.verifier("le jeu est revenu en exploration, dans la chambre", (jeu.lire("hEtat"), jeu.lire("wEcranNum"), jeu.lire("wMjActif")),
               (ETAT_EXPLORATION, tc.E["INT_10"], 0))
    jeu.photo("C1-sac-retour")
    # apres la mission : le bureau propose un autre sac, sans mission
    lire_le_bureau(jeu)
    vu = tr.pilote(jeu, minijeu=jouer_sac_complet, jeu_attendu=SAC_MJ)
    v.verifier("un autre sac : le bureau le propose, le mini-jeu se relance, aucune nouvelle mission",
               (vu["boites"], vu["minijeux"], vu["fin_mission"]), (tr.vues("sac_chambre_encore"), 1, 0))
    v.verifier("le record monte a 1 (un sac) : un seul sac complet par partie ici", tmj.record(jeu, SAC_MJ), 1)
    jeu.fin()


def test_sortir_sans_finir_ne_perd_rien_et_on_y_revient(v):
    jeu = au_bureau()
    lire_le_bureau(jeu)
    vu = tr.pilote(jeu, minijeu=lambda j: j.tenir("b", 2), jeu_attendu=SAC_MJ)    # B des l'arrivee
    v.verifier("B tout de suite : le bureau dit « tu peux y revenir »", vu["boites"][-1], tr.vues("sac_chambre_pas_fini")[-1])
    v.verifier("la mission est commencee mais pas finie, et la porte reste ouverte (pas de coffre, pas d'ecran de fin)",
               (tc.drapeau(jeu, "sac_pris"), tc.drapeau(jeu, "sac_fini"), vu["fin_mission"], vu["coffres"]), (True, False, 0, 0))
    v.verifier("OBJETS2 : pas de porte-cles tant que le sac n'est pas fini", tdo.a_l_objet(jeu, tdo.objet("OBJET_EL_ACC_PORTE_CLES")), False)
    v.verifier("... elle est a l'etape 1, la seule (SIMPL-C : lire le bureau lance la mission ET le mini-jeu)", mission_en_etape(jeu), 1)
    # un sac fermé mais incomplet n'est pas un sac prêt : meme chose
    lire_le_bureau(jeu)
    vu = tr.pilote(jeu, minijeu=jouer_sac_incomplet, jeu_attendu=SAC_MJ)
    v.verifier("on revient : « Ton sac t'attend », un sac incomplet ferme, B : toujours « tu peux y revenir »",
               [b for t in (tr.vues("sac_chambre_reprise"), tr.vues("sac_chambre_pas_fini")) for b in t], vu["boites"])
    v.verifier("... la mission n'est toujours pas finie", tc.drapeau(jeu, "sac_fini"), False)
    # on y revient et on finit
    lire_le_bureau(jeu)
    vu = tr.pilote(jeu, minijeu=jouer_sac_complet, jeu_attendu=SAC_MJ)
    v.verifier("on revient et on finit : le mot de la fin, la mission est finie",
               (vu["boites"], tc.drapeau(jeu, "sac_fini"), mission_en_etape(jeu)), ([b for b in tr.vues("sac_chambre_reprise") + tr.vues("sac_chambre_fin") + tr.vues("objet_recu")], True, tm.FINIE))
    v.verifier("OBJETS2 : le sac fini, le porte-cles est la", tdo.a_l_objet(jeu, tdo.objet("OBJET_EL_ACC_PORTE_CLES")), True)
    jeu.fin()
