"""Jalon 6 : LA FIN DU JEU, jouee A PIED depuis une partie neuve (l'auteur la testera a la main : ce fichier la joue avant lui).

Une seule partie, aux vraies touches : titre (Start), la chambre de Timothee, le parvis du college, puis les missions de l'eleve JOUEES A PIED,
dans un ordre libre (pas l'ordre des episodes : de 7 en 7), chacune avec le parcours de `tools/solution/captures.py` (PLANS : ou aller, qui
parler, quelle zone lire) et les outils de marche des tests. Aucune mission n'est posee a la main ; la seule chose ecrite dans la memoire du jeu
est un drapeau « Plus tard » de PLANS[...]["avant"] (pour que le bon personnage propose la bonne mission), remis a zero apres.

Ce que le test garde (aucun nombre de missions, aucun pourcentage n'est ecrit ici : tout est LU dans les sources et les donnees) :
  - le total (missions de l'eleve dans les episodes) et le seuil de fin sont calcules : seuil = plus petit n avec n x 100 >= FIN_POURCENT x total
    (src/episode.asm). Aujourd'hui : 31 missions, seuil 22 ;
  - apres chaque mission avant le seuil : exploration, drapeau « aventure finie » baisse, pas d'etoile, pas de lettre ;
  - la mission du seuil (la 22e) : fin de mission, coffre, fin douce, lettre, drapeau leve, etoile (le cadeau), puis l'exploration ;
  - apres : les missions suivantes jusqu'a la derniere (31/31) se jouent, la scene ne se rejoue pas (ni etoile, ni fin douce, ni lettre une 2e fois) ;
  - le compteur du carnet (page Decouvertes, « n sur N » et la barre) montre la bonne valeur a 21, a 22 et a la fin (reutilise test_barre.verifier_page).
Captures : docs/archive/captures-fin/ (a regarder ; elles sont rangees, pas jetees).
"""
import os
import shutil
import sys
import time
import types

from outils import Jeu, RACINE, lire_constantes

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402
import test_barre as tb  # noqa: E402
import test_college as tc  # noqa: E402
import test_drapeaux as td  # noqa: E402
import test_episodes as te  # noqa: E402
import test_fin_jeu as tfj  # noqa: E402
import test_mon_sac as tms  # noqa: E402
import test_visite as tv  # noqa: E402
from test_musique_moments import morceau_en_cours  # noqa: E402
from test_lettre import a_l_objet, boites_du_fichier, objet  # noqa: E402

# `tools/solution/captures.py` : ses PLANS et ses outils de marche. Il y a aussi un `tools/captures.py` (les images d'ecrans) : on charge
# celui du livre solution PAR SON CHEMIN, sous un autre nom, pour ne pas prendre l'autre.
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("captures_livre_solution", os.path.join(RACINE, "tools", "solution", "captures.py"))
cap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cap)

SRC = os.path.join(RACINE, "src")
SORTIE = os.path.join(RACINE, "docs", "archive", "captures-fin")
ETAT = tfj.ETAT
P6 = tfj.P6
DR_FINIE = td.DR["DR_ELEVE_AVENTURE_FINIE"]
FIN_POURCENT = lire_constantes(os.path.join(SRC, "episode.asm"), r"FIN_POURCENT")["FIN_POURCENT"]
FM = tv.tm
TRESOR_BOITES = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"TRESOR_BOITES")["TRESOR_BOITES"]
DOUCE_1 = [l.strip() for l in textes.charger_textes(os.path.join(RACINE, "donnees")).par_nom["fin_douce"].boites[0].lignes if l.strip()]   # la 1re boite de la fin douce
LARGEUR_BARRE = tb.LARGEUR


# ------------------------------------------------------------------ ce que les donnees disent
def missions_de_l_eleve():
    """[(nom, numero)] des missions des episodes de l'eleve, dans l'ordre des episodes : ce que le moteur compte (BarreCompter)."""
    return [(nom, n) for e in sorted((e for e in te.TOUS if e.heros == "eleve" and e.missions), key=lambda e: e.rang) for nom, n in e.missions]


def seuil(total):
    n = 0
    while n * 100 < FIN_POURCENT * total:
        n += 1
    return n


def ordre_libre(missions):
    """Un ordre qui n'est PAS celui des episodes : les parcours de PLANS (sans ceux qu'un autre plan enchaine : `apres`), de 7 en 7.
    Rend la liste des noms de plan « de depart » ; la suite d'un plan (`apres`) se joue juste apres lui."""
    suites = {p["apres"] for p in cap.PLANS.values() if p.get("apres")}
    departs = [nom for nom, _ in missions if nom not in suites]
    n = len(departs)
    pas = next(p for p in (7, 5, 3, 11, 1) if n % p)
    return [departs[(i * pas) % n] for i in range(n)]


def chaine(depart):
    """Un plan, puis ceux qu'il enchaine (`apres`)."""
    out = []
    while depart:
        out.append(depart)
        depart = cap.PLANS[depart].get("apres")
    return out


# ------------------------------------------------------------------ captures
def photographier(j, nom):
    """Une capture de l'ecran, rangee dans docs/archive/captures-fin/ (une seule fois par nom)."""
    chemin = os.path.join(SORTIE, nom + ".png")
    if os.path.exists(chemin) and nom in VUES:
        return
    j.attendre(3)
    os.makedirs(SORTIE, exist_ok=True)
    shutil.copy(j.photo("fin-a-pied-" + nom), chemin)
    VUES.append(nom)


VUES = []


# ------------------------------------------------------------------ jouer une mission a pied
def regle_minijeu(nom):
    def b_tout_de_suite(jeu):
        jeu.attendre(10)
        jeu.tenir("b", 2)

    def sac_complet(jeu):
        tms.attendre_sac(jeu)
        tms.completer_le_sac(jeu)
        jeu.tenir("b", 2)
    return sac_complet if nom == "sac" else b_tout_de_suite


def lignes_de_boite(j):
    return [l.strip() for l in tc.lignes(j)]


class Guetteur:
    """Pendant la mission qui franchit le seuil : prend une capture de chaque temps de la scene finale (jeu.attendre est appele a chaque
    tour du pilote des dialogues, tv.jouer : on s'y accroche, sans toucher au pilote)."""

    def __init__(self, j):
        t = textes.charger_textes(os.path.join(RACINE, "donnees"))
        self.douce = [[l.strip() for l in b.lignes if l.strip()] for b in t.par_nom["fin_douce"].boites]
        self.lettre = [[l.strip() for l in b if l.strip()] for b in boites_du_fichier()]
        self.vu = []                    # (nom de capture) dans l'ordre ou on les a prises
        self.boites = []                # les boites de la scene, dans l'ordre
        self.j = j
        avant_attendre, avant_tenir = j.attendre, j.tenir

        def attendre(images):
            self.regarder()
            avant_attendre(images)

        def tenir(touche, images=3):
            self.regarder()                 # le pilote lit la boite puis tape A tout de suite : on regarde AVANT la touche
            avant_tenir(touche, images)
        j.attendre, j.tenir = attendre, tenir

        def rendre():
            j.attendre, j.tenir = avant_attendre, avant_tenir
        self.rendre = rendre

    def regarder(self):
        j = self.j
        e = j.lire("hEtat")
        if e == ETAT["ETAT_FIN_MISSION"] and j.lire("wFmPhase") == FM.FM_ATTENTE and j.lire("wFmGarde") == 0 and "02-fin-de-mission" not in self.vu:
            self.vu.append("02-fin-de-mission")
            photographier(j, "02-fin-de-mission")
        elif e == ETAT["ETAT_COFFRE"] and "03-coffre" not in self.vu and j.lire("wCoffreGardeA") == 0 and j.lire("wCoffrePhase") in (tv.COF["COF_ATTENDRE"], tv.COF["COF_FIN"]):
            self.vu.append("03-coffre")
            photographier(j, "03-coffre")
        elif e == ETAT["ETAT_SCRIPT"] and j.lire("hBoite") == 1 and j.lire("wDlgPhase") == tv.DLG["DLG_ATTENTE"]:
            lu = [l for l in lignes_de_boite(j) if l]
            if lu and (not self.boites or self.boites[-1] != lu):
                self.boites.append(lu)
                if lu == self.douce[0] and "04-fin-douce" not in self.vu:
                    self.vu.append("04-fin-douce")
                    photographier(j, "04-fin-douce")
                elif lu == self.lettre[0] and "05-lettre-debut" not in self.vu:
                    self.vu.append("05-lettre-debut")
                    photographier(j, "05-lettre-debut")
                elif lu == self.lettre[-1] and "06-lettre-fin" not in self.vu:
                    self.vu.append("06-lettre-fin")
                    photographier(j, "06-lettre-fin")


def jouer_une_mission(j, nom, numero, journal, guetteur=None):
    """Joue le plan `nom` (PLANS) A PIED jusqu'a ce que la mission soit finie. Rend le journal des interactions."""
    plan = cap.PLANS[nom]
    posees = list(plan.get("avant", []))
    for f in posees:
        tc.fixer(j, f)
    if plan.get("minijeu"):
        cap.brancher_minijeu(j, regle_minijeu(plan["minijeu"]), types.SimpleNamespace())
    reponses = plan.get("reponses", [0] * 40)
    for tour in range(3):
        for ecran, genre, script, *reste in plan["pas"]:
            cap.aller_a(j, ecran, journal)
            cible = cap.trouver(genre, ecran, script, reste[0] if reste else 0)
            if genre == "p":
                cap.aborder_perso(j, cible)
            elif genre == "d":
                cap.aborder_doudou(j, cible)
            else:
                cap.lire_zone_proche(j, cible)
            vu = tv.jouer(j, reponses)
            journal.append((nom, ecran, script))
            if tv.etat_mission(j, numero) == tv.FINIE:
                for f in posees:                      # on rend la memoire comme le jeu l'avait
                    tc.fixer(j, f, leve=False)
                return vu
    raise AssertionError(f"{nom} (mission {numero}) n'est pas finie apres 3 tours a pied (etat {tv.etat_mission(j, numero)})")


def l_etoile_est_ouverte(j):
    return j.lire("hEtat") == ETAT["ETAT_CARNET"] and j.lire("wP6Mode") == P6["P6_TRESOR"]


def compteur(v, j, nom, faites, total, capture=None):
    """Ouvre la page Decouvertes du carnet (le compteur), verifie le texte et la barre (test_barre.verifier_page), la photographie, la referme."""
    tb.ouvrir_page(j)
    for _ in range(4):
        if j.lire("wCarnetPage") == tb.PAGE:
            break
        tb.tc.tourner(j, "right")
    v.verifier(nom + " : le carnet est sur la page Decouvertes", j.lire("wCarnetPage"), tb.PAGE)
    tb.verifier_page(v, j, nom, faites, total)
    if capture:
        photographier(j, capture)
    j.tenir("start", 3)
    for _ in range(60):
        if j.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        j.attendre(2)
    v.verifier(nom + " : on est revenu a l'exploration", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    j.attendre(10)


def test_la_fin_du_jeu_se_joue_a_pied_du_titre_a_la_derniere_mission(v):
    missions = missions_de_l_eleve()
    noms = [n for n, _ in missions]
    numero = dict(missions)
    total = len(missions)
    but = seuil(total)
    v.verifier("l'eleve a des missions, toutes differentes ; le seuil est atteignable", (total > 1, len(set(noms)) == total, 0 < but <= total), (True, True, True))
    v.verifier("chaque mission de l'eleve a un parcours a pied (PLANS de tools/solution/captures.py) : sinon on ne sait pas la rejouer",
               [n for n in noms if n not in cap.PLANS], [])
    manque = [n for n in noms if n not in cap.PLANS]
    assert not manque, f"missions sans parcours a pied : {manque}"
    departs = ordre_libre(missions)
    joue = [m for d in departs for m in chaine(d)]
    v.verifier("l'ordre libre joue chaque mission de l'eleve une fois", sorted(joue), sorted(noms))
    v.verifier("... et n'est pas l'ordre des episodes", joue != noms, True)
    os.makedirs(SORTIE, exist_ok=True)
    for vieux in os.listdir(SORTIE):
        if vieux.endswith(".png"):
            os.remove(os.path.join(SORTIE, vieux))
    VUES.clear()

    j = Jeu(depart="titre")
    tfj.du_titre_a_la_chambre(j, v, avec_captures=False)
    tv.aller_au_parvis(j)
    v.verifier("on arrive sur le parvis du college, a pied", j.lire("wEcranNum"), tv.E["MOU_05"])
    compteur(v, j, "partie neuve", 0, total)

    journal, duree, sans_scene = [], [], True
    fin_vue_a = None
    douce_vue = 0
    for i, nom in enumerate(joue):
        n = i + 1
        debut = time.time()
        guetteur = Guetteur(j) if n == but else None
        try:
            vu = jouer_une_mission(j, nom, numero[nom], journal)
        finally:
            if guetteur:
                guetteur.rendre()
        duree.append(round(time.time() - debut))
        etoile = l_etoile_est_ouverte(j)
        boites_brutes = [[l for l in b if l] for b in vu.boites_brutes]
        a_dit_la_fin = DOUCE_1 in [[l.strip() for l in b] for b in boites_brutes]
        douce_vue += a_dit_la_fin
        print(f"   mission {n}/{total} {nom} : {duree[-1]} s, etoile={etoile}, fin_douce={a_dit_la_fin}", flush=True)
        v.verifier(f"{n}e mission ({nom}) : finie", tv.etat_mission(j, numero[nom]), tv.FINIE)
        if n < but:
            v.verifier(f"{n}e mission ({nom}) : INTRO-MUSIQUE, pendant les missions la musique est arretee (silence, bruitages seuls)", morceau_en_cours(j), None)
            v.verifier(f"{n}e mission ({nom}) : avant le seuil ({but}), PAS de fin (pas d'etoile, pas de fin douce, drapeau baisse, pas de lettre)",
                       (etoile, a_dit_la_fin, td.leve(j, DR_FINIE), a_l_objet(j, objet()[1].numero)), (False, False, False, False))
            if n == but - 1:
                v.verifier(f"apres la {n}e : exploration", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
                compteur(v, j, f"apres {n} missions", n, total, capture="01-compteur-avant-le-seuil")
        elif n == but:
            fin_vue_a = n
            v.verifier(f"{n}e mission ({nom}) : elle franchit le seuil ({but} sur {total}) : la scene finale est jouee (fin douce vue, etoile ouverte, drapeau leve)",
                       (a_dit_la_fin, etoile, td.leve(j, DR_FINIE)), (True, True, True))
            v.verifier("la scene a montre, dans l'ordre : fin de mission, coffre, fin douce, lettre (6 boites)",
                       (guetteur.vu[:2], guetteur.boites[-(len(guetteur.douce) + 6):] == guetteur.douce + guetteur.lettre),
                       (["02-fin-de-mission", "03-coffre"], True))
            v.verifier("l'objet « La lettre » est donne", a_l_objet(j, objet()[1].numero), True)
            j.attendre(120)                                # l'etoile se dessine : on laisse le temps de la voir
            boites_du_tresor = []
            for _ in range(60):
                if j.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
                    break
                if l_etoile_est_ouverte(j) and j.lire("wP6Boite") not in boites_du_tresor:
                    boites_du_tresor.append(j.lire("wP6Boite"))
                    if len(boites_du_tresor) == 1:
                        j.attendre(2)
                        v.verifier("INTRO-MUSIQUE : l'ecran du tresor joue le theme de la fin", morceau_en_cours(j), "fin")
                    photographier(j, f"07-cadeau-{len(boites_du_tresor)}-sur-{TRESOR_BOITES}")
                    if len(boites_du_tresor) < TRESOR_BOITES:
                        v.verifier(f"cadeau, boite {len(boites_du_tresor)} : le tresor n'est pas encore marque lu", td.leve(j, td.DR["DR_TRESOR_VU"]), False)
                j.tenir("a", 2)
                j.attendre(10)
            v.verifier("le cadeau (l'ecran du tresor) montre ses boites, dans l'ordre, une par appui sur A", boites_du_tresor, list(range(TRESOR_BOITES)))
            v.verifier("apres l'etoile : l'exploration", j.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
            v.verifier("INTRO-MUSIQUE : apres l'etoile, la musique est arretee (silence)", morceau_en_cours(j), None)
            v.verifier("le tresor est marque lu", td.leve(j, td.DR["DR_TRESOR_VU"]), True)
            compteur(v, j, f"a la {n}e (fin gagnee)", n, total, capture="08-compteur-a-la-fin")
        else:
            v.verifier(f"{n}e mission ({nom}), apres la fin : la scene ne se rejoue pas (ni etoile, ni fin douce) et le drapeau reste leve",
                       (etoile, a_dit_la_fin, td.leve(j, DR_FINIE), j.lire("hEtat")), (False, False, True, ETAT["ETAT_EXPLORATION"]))
            v.verifier(f"{n}e mission : la lettre n'est pas redonnee (compteur de la scene a zero)", j.lire("wLettrePart"), 0)
            v.verifier(f"{n}e mission : INTRO-MUSIQUE, la musique de la fin ne revient pas", morceau_en_cours(j), None)
    v.verifier("la fin douce n'a ete dite qu'une fois dans toute la partie", douce_vue, 1)
    v.verifier("la fin est venue a la mission du seuil", fin_vue_a, but)
    v.verifier("toutes les missions de l'eleve sont finies", all(tv.etat_mission(j, m) == tv.FINIE for _, m in missions), True)
    compteur(v, j, f"a la derniere ({total} sur {total})", total, total, capture="09-compteur-complet")
    # la barre pleine : 120 pixels seulement quand tout est fait
    v.verifier("la barre est pleine quand tout est fait", j.lire("wBarrePixels"), LARGEUR_BARRE)
    print(f"   duree des missions (s) : {duree} ; total {sum(duree)} s", flush=True)
    j.fin()
