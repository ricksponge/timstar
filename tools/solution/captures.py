#!/usr/bin/env python3
"""Livre solution : rejoue chaque mission de l'eleve A PIED depuis le parvis du college (MOU-05) et range les captures.

Une commande :    python3 tools/solution/captures.py            (toutes les missions ; refait la cartouche avant)
                  python3 tools/solution/captures.py a_l_etang doudou_perdu       (seulement celles-la)
                  python3 tools/solution/captures.py --sans-make ...              (garde la cartouche deja faite)
Sortie : docs/archive/captures-solution/<mission>/*.png (agrandies x3) et docs/archive/captures-solution/parcours.json
(le chemin d'ecrans vraiment marche, ce que chaque page du livre recopie, et les missions « capture a faire »).

Regles :
  - Aucune teleportation entre ecrans : la seule chose posee est la case de depart sur le parvis (comme tools/tests/test_acces_bourg.py).
  - On reutilise les outils de marche des tests (tools/tests/test_doudou.py, test_college.py, test_visite.py, test_acces_bourg.py).
  - Rien n'est ecrit dans docs/captures/ (on remplace la fonction de photo des tests par la notre).
  - Une mission qu'on ne sait pas rejouer n'est pas inventee : elle est notee « capture a faire » avec la raison.
Les numeros (ecrans, missions) sont LUS dans build/donnees/ ; les ecrans, personnages et zones sont LUS dans donnees/.
"""
import argparse
import collections
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import traceback

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "tools", "tests"))
sys.path.insert(0, os.path.join(RACINE, "tools"))

SORTIE = os.path.join(RACINE, "docs", "archive", "captures-solution")
DONNEES = os.path.join(RACINE, "donnees")


def faire_la_cartouche():
    for cmd in (["make", "clean"], ["make"]):
        r = subprocess.run(cmd, cwd=RACINE, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"{' '.join(cmd)} a echoue :\n{r.stdout}\n{r.stderr}")


def lire_arguments():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("missions", nargs="*", help="noms de mission (sans eux : toutes)")
    p.add_argument("--sans-make", action="store_true", help="ne pas refaire la cartouche")
    return p.parse_args()


ARGS = lire_arguments() if __name__ == "__main__" else argparse.Namespace(missions=[], sans_make=True)
if __name__ == "__main__" and not ARGS.sans_make:
    faire_la_cartouche()

import cartes                      # noqa: E402
import test_acces_bourg as ab      # noqa: E402
import test_college as tc          # noqa: E402
import test_doudou as dd           # noqa: E402
import test_missions as tm         # noqa: E402
import test_visite as tv           # noqa: E402

BAS, HAUT, GAUCHE, DROITE = dd.BAS, dd.HAUT, dd.GAUCHE, dd.DROITE
FINIE = tm.FINIE
ECRANS = cartes.charger_ecrans(DONNEES)[0]


# ------------------------------------------------------------------------------------------------ les captures
class Rangement:
    dossier = SORTIE
    vues = []
    interdits = ()      # ecrans qu'on ne photographie pas (une enseigne y porte un nom de rue vrai : voir PLANS["le_bon_chemin"])


def ma_photo(jeu, nom):
    """Remplace tv.photo et tc.prendre_photo : une capture x3 dans le dossier de la mission, et nulle part ailleurs."""
    if nom in Rangement.vues:          # la premiere capture de ce nom est la bonne (le pilote peut la redemander)
        return
    if ecran_courant(jeu) in Rangement.interdits:
        return
    jeu.attendre(3)
    chemin = jeu.photo("solution-" + nom)
    os.makedirs(Rangement.dossier, exist_ok=True)
    shutil.copy(chemin, os.path.join(Rangement.dossier, nom + ".png"))
    Rangement.vues.append(nom)


if __name__ == "__main__":      # seulement quand on lance l'outil : un test qui importe ce fichier (test_fin_a_pied.py) ne doit pas changer les photos des autres tests
    tv.photo = ma_photo
    tc.prendre_photo = ma_photo


# ------------------------------------------------------------------------------------------------ les ecrans
def numeros_des_ecrans():
    with open(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), encoding="utf-8") as f:
        return {int(n): nom for nom, n in re.findall(r"DEF E_([A-Z0-9_]+) EQU (\d+)", f.read()) if nom != "AUCUN"}


NUM_VERS_ID = numeros_des_ecrans()


def ecran_courant(jeu):
    return NUM_VERS_ID[jeu.lire("wEcranNum")]


def aretes(ident):
    """Les passages d'un ecran, lus dans donnees/ecrans : [(cle, ecran d'arrivee, 'bord'|'porte', detail)]."""
    e = ECRANS[ident.replace("_", "-")]
    out = []
    cotes = {"nord": HAUT, "est": DROITE, "sud": BAS, "ouest": GAUCHE}
    for cote, (_, vers) in e.voisins.items():
        if vers:
            out.append((("bord", cote, vers), vers.replace("-", "_"), "bord", cotes[cote]))
    vus = {}
    for p in e.portes:
        vus.setdefault(p["vers"], []).append(p)
    for vers, ps in vus.items():
        out.append((("porte", vers), vers.replace("-", "_"), "porte", ps))
    return out


def route(depart, but, interdits):
    avant, file = {depart: None}, collections.deque([depart])
    while file:
        ici = file.popleft()
        if ici == but:
            break
        for cle, la, genre, detail in aretes(ici):
            if la in avant or (ici, cle) in interdits or la not in {i.replace("-", "_") for i in ECRANS}:
                continue
            avant[la] = (ici, (cle, la, genre, detail))
            file.append(la)
    if but not in avant:
        return None
    pas, ici = [], but
    while avant[ici]:
        d, arete = avant[ici]
        pas.append((d, arete))
        ici = d
    return pas[::-1]


def franchir_porte(jeu, portes, vers):
    """Marche devant une porte de la liste (la case d'a cote qui regarde la porte), pousse la croix : on doit arriver dans `vers`."""
    coll = dd.collision(jeu)
    cands = []
    for p in portes:
        for dc, dl, d in ((0, 1, HAUT), (0, -1, BAS), (-1, 0, DROITE), (1, 0, GAUCHE)):
            c, l = p["col"] + dc, p["ligne"] + dl
            if not (0 <= c < 20 and 0 <= l < 18) or any(q["col"] == c and q["ligne"] == l for q in portes):
                continue
            pied = tc.pos(c, l)
            if dd.libre(coll, *pied):
                ch = dd.chemin(coll, jeu.position(), pied)
                if ch is not None:
                    cands.append((len(ch), pied, d))
    for _, pied, d in sorted(cands):
        try:
            if not dd.marcher(jeu, pied):
                continue
            dd.pousser(jeu, d, tc.E.setdefault(vers.replace("-", "_"), tm.numero_ecran(vers.replace("-", "_"))))
            return True
        except AssertionError:
            continue
    return False


def aller_a(jeu, but, journal):
    """A pied jusqu'a l'ecran `but` : ecran voisin par ecran voisin, portes et bords lus dans les donnees."""
    interdits = set()
    for _ in range(40):
        ici = ecran_courant(jeu)
        if ici == but:
            return
        r = route(ici, but, interdits)
        assert r, f"aucun chemin de {ici} a {but}"
        _, (cle, la, genre, detail) = r[0]
        tc.E.setdefault(la, tm.numero_ecran(la))
        try:
            if genre == "bord":
                ok = ab.franchir(jeu, detail, la)
            else:
                ok = franchir_porte(jeu, detail, la.replace("_", "-"))
        except AssertionError:
            ok = False
        if ok and ecran_courant(jeu) == la:
            journal.append(la)
        else:
            interdits.add((ici, cle))
            assert ecran_courant(jeu) == ici, f"perdu en route : on est dans {ecran_courant(jeu)}, on voulait passer de {ici} a {la}"
    raise AssertionError(f"on n'arrive pas dans {but}")


# ------------------------------------------------------------------------------------------------ les interactions
def lire_zone_proche(jeu, d):
    """Se tient a cote de la zone (declencheur mode=a), la regarde, tape A. Essaie les cases voisines, la plus proche d'abord."""
    coll = dd.collision(jeu)
    zone = {(c, l) for c in range(d["col"], d["col"] + d["larg"]) for l in range(d["ligne"], d["ligne"] + d["haut"])}
    cands = []
    for (c, l) in zone:
        for dc, dl, reg in ((-1, 0, DROITE), (1, 0, GAUCHE), (0, -1, BAS), (0, 1, HAUT)):
            sc, sl = c + dc, l + dl
            if (sc, sl) in zone or not (0 <= sc < 20 and 0 <= sl < 18):
                continue
            pied = tc.pos(sc, sl)
            if dd.libre(coll, *pied):
                ch = dd.chemin(coll, jeu.position(), pied)
                if ch is not None:
                    cands.append((len(ch), pied, reg))
    assert cands, f"aucune case libre a cote de la zone {d['col']},{d['ligne']}"
    for _, pied, reg in sorted(cands):
        try:
            tc.lire_zone(jeu, pied, reg)
            return
        except AssertionError:
            continue
    raise AssertionError(f"la zone {d['col']},{d['ligne']} ne se lit d'aucune case voisine")


def aborder_perso(jeu, p):
    tv.aborder(jeu, p["col"], p["ligne"])


# ------------------------------------------------------------------------------------------------ les missions
def lire_missions():
    """{nom : dict(numero, titre, script, pris, fini, depart, etapes, fichier)} d'apres donnees/missions/*.txt."""
    out = {}
    for chemin in sorted(glob.glob(os.path.join(DONNEES, "missions", "*.txt"))):
        cur = None
        for ligne in open(chemin, encoding="utf-8"):
            ligne = ligne.split(";")[0].strip()
            if not ligne:
                continue
            m = re.match(r"\[(\w+)\]", ligne)
            if m:
                cur = out[m.group(1)] = {"nom": m.group(1), "etapes": {}, "fichier": os.path.basename(chemin), "notes": {}}
                continue
            mots = ligne.split(None, 1)
            if cur is None or len(mots) < 2:
                continue
            k, v = mots
            if k == "numero":
                cur["numero"] = int(v)
            elif k in ("titre", "script", "depart", "points"):
                cur[k] = v
            elif k == "drapeaux":
                cur["drapeaux"] = v.split()
            elif k in ("etape", "note"):
                n, t = v.split(None, 1)
                cur[k + "s"][int(n)] = t
    return out


def lire_episodes():
    """[(rang, titre, [missions])] pour l'eleve, d'apres donnees/episodes/aventures.txt."""
    eps, cur = [], None
    for ligne in open(os.path.join(DONNEES, "episodes", "aventures.txt"), encoding="utf-8"):
        ligne = ligne.split(";")[0].strip()
        if ligne.startswith("["):
            cur = {"id": ligne.strip("[]"), "missions": []}
            eps.append(cur)
        elif cur is not None and ligne:
            mots = ligne.split(None, 1)
            if mots[0] == "heros":
                cur["heros"] = mots[1]
            elif mots[0] in ("rang", "saison", "titre") and len(mots) > 1:
                cur[mots[0]] = mots[1].replace(" | ", " ")
            elif mots[0] == "missions":
                cur["missions"] = [x.strip() for x in mots[1].split(",")]
    return [e for e in eps if e.get("heros") == "eleve"]


def fichiers_de_scripts():
    """{etiquette sans Script_ : (fichier, texte du fichier)} pour donnees/scripts/ et src/."""
    out, textes = {}, {}
    for chemin in sorted(glob.glob(os.path.join(DONNEES, "scripts", "*.asm")) + glob.glob(os.path.join(RACINE, "src", "*.asm"))):
        t = open(chemin, encoding="utf-8").read()
        textes[chemin] = t
        for m in re.finditer(r"^Script_(\w+):", t, re.M):
            out.setdefault(m.group(1), chemin)
    return out, textes


ETIQ, TEXTES_ASM = fichiers_de_scripts()


def candidats(mission):
    """Les personnages et zones que la mission utilise, dans l'ordre : le premier est celui qui la propose.
    Un personnage compte si son script est dans le fichier de la mission, ou si c'est un aiguillage (perso_*.asm) qui l'appelle."""
    fichier = ETIQ[mission["script"]]
    mes = {e for e, f in ETIQ.items() if f == fichier}
    ordre = [e for e in re.findall(r"^Script_(\w+):", TEXTES_ASM[fichier], re.M)]
    porteurs = {}
    for e, f in ETIQ.items():
        if os.path.basename(f).startswith("perso_") and any(re.search(r"\bScript_%s\b" % x, TEXTES_ASM[f]) for x in mes):
            porteurs[e] = f
    out = []
    for ident, ecran in sorted(ECRANS.items()):
        i = ident.replace("-", "_")
        for p in ecran.persos:
            s = p["script"]
            if s and (s in mes or s in porteurs):
                out.append({"genre": "perso", "ecran": i, "obj": p, "script": s, "rang": -1 if s == mission["script"] or s in porteurs else ordre.index(s)})
        for d in ecran.declencheurs:
            s = d["script"]
            if s and d["mode"] == "a" and (s in mes or s in porteurs):
                out.append({"genre": "zone", "ecran": i, "obj": d, "script": s, "rang": -1 if s == mission["script"] or s in porteurs else ordre.index(s)})
    out.sort(key=lambda c: c["rang"])
    return out, porteurs


def reports_avant(mission, porteur):
    """Les drapeaux « plus tard » des offres qu'un personnage fait AVANT celle de la mission (pour que ce soit elle qui soit proposee)."""
    t = TEXTES_ASM[porteur]
    mes = {e for e, f in ETIQ.items() if f == ETIQ[mission["script"]]}
    offres = re.findall(r"proposer_(?:offre|reporte)\s+DR_(\w+),\s*DR_(\w+),\s*DR_(\w+),\s*Script_(\w+)", t)
    avant = []
    for pris, fini, plus_tard, script in offres:
        if script in mes:
            return avant
        avant.append(plus_tard.lower())
    return avant


def objets_de(mission):
    t = TEXTES_ASM[ETIQ[mission["script"]]]
    return re.findall(r"^\s*donner_objet\s+OBJET_(\w+)", t, re.M)


# ------------------------------------------------------------------------------------------------ le plan de chaque mission
# Une etape = (ecran, genre, script) ; genre : "p" = parler au personnage, "z" = lire la zone (A face a elle). On les enchaine dans
# l'ordre, A PIED (aller_a), jusqu'a ce que la mission soit finie ; si elle ne l'est pas, on refait un tour (3 tours au plus).
# Les elements de la suite viennent des tests joues aux vraies touches (tools/tests/test_*.py) et des scripts de donnees/scripts/.
# `avant`  : drapeaux « plus tard » a lever pour que le personnage propose CETTE mission et pas une autre (voir reports_avant).
# `reponses` : les choix (numero de la reponse, dans l'ordre) ; sans cela, toujours la premiere.
PLANS = {
    # ----- episode 1 : la visite (les deux missions s'enchainent dans la meme partie : la seconde est donnee par Malo a la fin de la premiere)
    "derriere_la_grille": dict(reponses=[1], apres="cinq_lieux", pas=[
        ("MOU_05", "p", "LouaneAiguillage"), ("MOU_06", "p", "SamiaAiguillage"), ("MOU_07", "p", "MaloAiguillage")]),     # SIMPL-A : trois etapes (plus de panneau)
    "cinq_lieux": dict(avant=["foot_plus_tard", "vest_plus_tard"], reponses=[0] * 40, pas=[
        ("MOU_07", "p", "MaloAiguillage"), ("MOU_08", "p", "KarimAiguillage"), ("MOU_08", "z", "VisitePlan"), ("MOU_11", "p", "LilaAiguillage")]),     # CINQ-LIEUX : la mission finit au self (plus de retour chez Malo)
    # ----- episode 2 : la veille
    "mon_sac": dict(minijeu="sac", pas=[("INT_10", "z", "SacChambre")]),
    "le_sac_de_sport": dict(pas=[("INT_11", "z", "SportBureau"), ("INT_11", "p", "SportPapa"), ("INT_11", "z", "SportSac")]),
    "je_respire": dict(minijeu="b", pas=[("MOU_12", "p", "LiseAiguillage")] * 5),
    # ----- episode 3 : le jour de la rentree
    "le_bon_chemin": dict(sans_photo=("MOU_01", "MOU_02"), sans_lieu=True, photos=[(1, "03-passage"), (2, "03-panneau")], pas=[("MOU_01", "z", "ChemDepartPapa"), ("MOU_03", "z", "ChemPassage"), ("MOU_05", "z", "ChemPanneau"), ("MOU_06", "z", "ChemGrille")]),
    "les_trois_portes": dict(reponses=[2], pas=[("MOU_09", "p", "PortesHugo"), ("MOU_09", "z", "PortesA11"), ("MOU_09", "z", "PortesA12"), ("MOU_09", "p", "PortesHugo")]),
    "quatre_adultes": dict(avant=["visite_grille_plus_tard"], pas=[
        ("MOU_06", "p", "SamiaAiguillage"), ("MOU_08", "p", "KarimAiguillage"), ("MOU_12", "p", "LiseAiguillage"), ("MOU_10", "p", "ChartierAiguillage")]),
    "mot_de_retard": dict(avant=["visite_grille_plus_tard", "quatre_plus_tard"], pas=[
        ("MOU_06", "p", "SamiaAiguillage"), ("MOU_08", "p", "KarimAiguillage"), ("MOU_10", "p", "ChartierAiguillage")]),
    # ----- episode 4 : mercredi matin
    "oser_demander": dict(pas=[("MOU_08", "p", "KarimAiguillage")] * 2),
    "a_qui_parler": dict(avant=["oser_plus_tard"], pas=[("MOU_08", "p", "KarimAiguillage")] * 5),
    "carnet_de_liaison": dict(pas=[("INT_10", "z", "CarnetEtagere"), ("INT_09", "p", "CarnetMaman")]),
    # ----- episode 5 : jeudi
    "cahier_oublie": dict(pas=[("MOU_10", "p", "ChartierAiguillage")] * 2),
    "premier_plateau": dict(pas=[("MOU_11", "p", "LilaAiguillage")] * 2),
    "lire_le_panneau": dict(pas=[("MOU_08", "z", "AfficheMur"), ("MOU_09", "z", "AfficheA13")]),
    # ----- episode 6 : vendredi
    "la_recreation": dict(pas=[("MOU_07", "p", "RecreKarim"), ("MOU_07", "p", "AgatheAiguillage")]),
    "un_coin_calme": dict(pas=[("MOU_10", "p", "OctaveAiguillage"), ("MOU_08", "p", "CoinOctaveHall"), ("MOU_12", "p", "LiseAiguillage"), ("MOU_12", "p", "LiseAiguillage")]),
    "aider_louane": dict(avant=["visite_grille_plus_tard"], pas=[("MOU_05", "p", "LouaneAiguillage")] * 2),
    "karate": dict(avant=["oser_plus_tard", "parler_plus_tard"], minijeu="b", pas=[("MOU_08", "p", "KarimAiguillage")]),
    # ----- episode 7 : les lieux calmes
    "le_cdi": dict(pas=[("MOU_13", "p", "CdiLise"), ("MOU_13", "z", "CdiEtagere"), ("MOU_13", "p", "CdiLise")]),
    "ma_permanence": dict(pas=[("MOU_14", "p", "PermKarim"), ("MOU_14", "z", "PermTable"), ("MOU_14", "p", "PermKarim")]),
    "un_livre_court": dict(pas=[("INT_14", "p", "LivreMyriam"), ("INT_14", "z", "LivreRayon"), ("INT_14", "p", "LivreMyriam")]),
    "le_vestiaire": dict(avant=["foot_plus_tard"], pas=[("MOU_07", "p", "MaloAiguillage"), ("MOU_15", "p", "VestMalo"), ("MOU_15", "z", "VestBanc")]),     # SIMPL-A : trois etapes, la mission finit au banc
    # ----- episode 8 : au grand air
    "a_l_etang": dict(pas=[("BOURG_14", "p", "EtangPierre"), ("BOURG_14", "z", "EtangCanards"), ("BOURG_14", "p", "EtangPierre")]),
    "aux_jardins": dict(pas=[("BOURG_16", "p", "JardinsJacques"), ("BOURG_16", "z", "JardinsPousses"), ("BOURG_16", "p", "JardinsJacques")]),
    "avec_rouxy": dict(pas=[("BOURG_13", "p", "ParcRouxy"), ("BOURG_13", "z", "ParcBanc"), ("BOURG_13", "p", "ParcRouxy")]),
    "doudou_perdu": dict(pas=[("BOURG_04", "p", "DoudouLea"), ("BOURG_02", "p", "GirardAiguillage"), ("BOURG_01", "d", "DoudouPompon"), ("BOURG_04", "p", "DoudouLea")]),
    # ----- episode 9 : un coup de main
    "le_plan_du_hall": dict(avant=["oser_plus_tard", "parler_plus_tard", "karate_plus_tard"], pas=[
        ("MOU_08", "p", "KarimAiguillage"), ("MOU_12", "z", "PlanBureau"), ("MOU_10", "z", "PlanSalle"), ("MOU_11", "z", "PlanSelf"), ("MOU_08", "p", "KarimAiguillage")]),
    "a_son_rythme": dict(avant=["visite_grille_plus_tard", "aider_plus_tard"], pas=[("MOU_05", "p", "LouaneAiguillage")]),
    "le_jeu_de_roles": dict(pas=[("MOU_07", "p", "AgatheAiguillage")]),
    "un_pain_merci": dict(pas=[("BOURG_04", "p", "SophieAiguillage"), ("BOURG_02", "p", "GirardAiguillage"), ("BOURG_04", "p", "SophieAiguillage")]),
    # ----- hors episode
    "foot": dict(minijeu="b", pas=[("MOU_07", "p", "MaloAiguillage")]),
}


class Parcours:
    """Ce qui s'est vraiment passe pendant le rejeu d'une mission."""

    def __init__(self, nom):
        self.nom = nom
        self.ecrans = []        # tous les ecrans traverses, dans l'ordre
        self.rencontres = []    # (ecran, genre, script) dans l'ordre
        self.captures = []
        self.fini = False
        self.erreur = None
        self.fin_ecrans = self.fin_rencontres = None


def trouver(genre, ecran, script, n=0):
    ec = ECRANS[ecran.replace("_", "-")]
    cs = [x for x in (ec.persos if genre in ("p", "d") else ec.declencheurs) if x["script"] == script and (genre != "z" or x["mode"] == "a")]
    assert len(cs) > n, f"{script} : introuvable dans {ecran}"
    return cs[n]


def brancher_minijeu(jeu, regle, P):
    """Quand la mission ouvre un mini-jeu, on le joue avec `regle` (une capture, puis B ou un sac complet). Le pilote des dialogues
    (tv.jouer) appelle jeu.attendre a chaque tour : on s'y accroche, sans toucher au pilote."""
    import test_respire as tr
    avant = jeu.attendre
    fait = []

    def attendre(images):
        if not fait and jeu.lire("hEtat") == tr.ETAT_MINIJEU and jeu.lire("wMjPhase") == tr.MJ["MJ_JEU"]:
            fait.append(1)
            regle(jeu)
            P.minijeu = True
        avant(images)
    jeu.attendre = attendre


def regle_minijeu(nom):
    import test_mon_sac as tms

    def b_tout_de_suite(jeu):
        jeu.attendre(10)
        ma_photo(jeu, "03-minijeu")
        jeu.tenir("b", 2)

    def sac_complet(jeu):
        tms.attendre_sac(jeu)
        ma_photo(jeu, "03-minijeu")
        tms.completer_le_sac(jeu)
        jeu.tenir("b", 2)
    return sac_complet if nom == "sac" else b_tout_de_suite


def aborder_doudou(jeu, p):
    dd.parler(jeu, p["col"], p["ligne"], taille=1)       # le doudou n'occupe qu'une case


def jouer_pas(jeu, mission, plan, P, missions):
    """Joue le plan d'une mission dans la partie `jeu` (qui peut deja avoir une mission derriere elle). Rend True si elle est finie."""
    M = mission["numero"]
    Rangement.dossier = os.path.join(SORTIE, mission["nom"])
    shutil.rmtree(Rangement.dossier, ignore_errors=True)
    Rangement.vues = []
    Rangement.interdits = tuple(plan.get("sans_photo", ()))
    photos_voulues = dict(plan.get("photos", [(0, "02-offre"), (1, "03-etape")]))
    for f in plan.get("avant", []):
        tc.fixer(jeu, f)
    if plan.get("minijeu"):
        brancher_minijeu(jeu, regle_minijeu(plan["minijeu"]), P)
    reponses = plan.get("reponses", [0] * 40)
    dernier = None
    for tour in range(3):
        for k, (ecran, genre, script, *reste) in enumerate(plan["pas"]):
            aller_a(jeu, ecran, P.ecrans)
            if dernier != ecran and "01-lieu" not in Rangement.vues and not plan.get("sans_lieu"):
                ma_photo(jeu, "01-lieu")
            dernier = ecran
            cible = trouver(genre, ecran, script, reste[0] if reste else 0)
            photos = {"fin_mission": "04-fin"}
            if tour == 0 and k in photos_voulues:
                photos.update({"boite": 1, "nom_boite": photos_voulues[k]})
            if genre == "p":
                aborder_perso(jeu, cible)
            elif genre == "d":
                aborder_doudou(jeu, cible)
            else:
                lire_zone_proche(jeu, cible)
            tv.jouer(jeu, reponses, photos)
            P.rencontres.append((ecran, genre, script))
            if tv.etat_mission(jeu, M) == FINIE:
                return True
    P.erreur = f"{mission['nom']} : pas finie apres 3 tours (etat {tv.etat_mission(jeu, M)})"
    return False


def jouer_une_mission(nom, missions):
    """Une partie neuve sur le parvis ; on joue la mission `nom`, puis celle qui la suit dans le meme plan (`apres`), s'il y en a une."""
    P = Parcours(nom)
    jeu = ab.au_parvis()
    P.ecrans.append(ecran_courant(jeu))
    suite = []
    try:
        courant = nom
        while courant:
            plan = PLANS[courant]
            if courant != nom:
                suite.append(courant)
                P.ecrans_suite = P.ecrans[:]
            debut_e, debut_r = len(P.ecrans), len(P.rencontres)
            ok = jouer_pas(jeu, missions[courant], plan, P, missions)
            if courant == nom:
                P.captures = list(Rangement.vues)
                P.fini = ok
                P.fin_ecrans, P.fin_rencontres = len(P.ecrans), len(P.rencontres)
            else:
                P.suite = {courant: {"fini": ok, "captures": list(Rangement.vues), "debut_ecrans": debut_e - 1, "debut_rencontres": debut_r}}
            if not ok:
                break
            courant = plan.get("apres")
    except Exception as e:      # noqa: BLE001  (on garde la raison, on n'invente rien)
        P.erreur = f"{type(e).__name__}: {e}"
        traceback.print_exc()
    finally:
        jeu.fin()
    return P


def chemin_jusqu_au_proposeur(P, plan):
    """Les ecrans vraiment traverses, du parvis jusqu'a l'ecran du premier pas du plan (la premiere fois qu'on y arrive)."""
    premier = plan["pas"][0][0]
    return P.ecrans[:P.ecrans.index(premier) + 1] if premier in P.ecrans else P.ecrans


def main():
    missions = lire_missions()
    voulues = ARGS.missions or [n for n in PLANS if not any(p.get("apres") == n for p in PLANS.values())]
    resultats = {}
    for nom in voulues:
        print(f"== {nom}", flush=True)
        P = jouer_une_mission(nom, missions)
        resultats[nom] = {"fini": P.fini, "erreur": P.erreur, "chemin": chemin_jusqu_au_proposeur(P, PLANS[nom]), "ecrans": P.ecrans[:P.fin_ecrans],
                          "rencontres": P.rencontres[:P.fin_rencontres], "captures": P.captures, "minijeu": getattr(P, "minijeu", False)}
        print("   ", "OK" if P.fini else "ECHEC", P.erreur or "", P.captures, flush=True)
        for suite, r in getattr(P, "suite", {}).items():
            resultats[suite] = {"fini": r["fini"], "erreur": P.erreur, "chemin": chemin_jusqu_au_proposeur(P, PLANS[suite]), "ecrans": P.ecrans[r["debut_ecrans"]:], "rencontres": P.rencontres[r["debut_rencontres"]:], "captures": r["captures"],
                                "minijeu": False, "enchaine_apres": nom}
            print("    suite", suite, "OK" if r["fini"] else "ECHEC", r["captures"], flush=True)
    os.makedirs(SORTIE, exist_ok=True)
    chemin = os.path.join(SORTIE, "parcours.json")
    ancien = json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else {}
    ancien.update(resultats)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(ancien, f, ensure_ascii=False, indent=1, sort_keys=True)
    return 0 if all(r["fini"] for r in resultats.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
