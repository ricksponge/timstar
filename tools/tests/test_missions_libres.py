"""M1 (25 novembre 2026) : missions libres et fin du jeu a 70 %.

Decisions de l'auteur que ce fichier garde :
  1. Le joueur choisit ses missions DANS L'ORDRE QU'IL VEUT : le moteur n'en refuse aucune « pas a son tour ».
  2. La fin se gagne quand missions_finies x 100 >= FIN_POURCENT x total (toutes les missions de l'eleve pesent pareil ; le total est
     CALCULE depuis les donnees). Sur 15 missions : la 11e ; sur les 19 d'aujourd'hui : la 14e.
  3. La scene finale (ecran de fin de mission, coffre, fin douce, lettre, etoile) se joue juste apres le script de la mission qui franchit
     le seuil. Pas avant. Une fois gagnee, elle reste gagnee et ne se rejoue pas.
  4. Une mission de plus dans les donnees RECULE la fin (le seuil vient du total, jamais ecrit en dur).

Comment on joue : un habitant dont le script contient une mission par morceau (`si jeton, morceau suivant` / `poser jeton` /
`mission N` / `fin_mission` / `fin`). Chaque appui sur A joue le premier morceau pas encore fait : UNE mission, avec ses vrais ecrans
(fin de mission, coffre), ses vraies sauvegardes, et le vrai `fin` qui appelle le moteur (CmdFin, point d'accroche unique). Aucune
variable du moteur n'est ecrite a la main, sauf « on joue Timothee » (wHerosJoue) au debut. Les numeros viennent des sources.
Les missions jouees sont les VRAIES missions de l'eleve (donnees/episodes), jouees dans 3 ordres : celui des episodes, l'inverse, un melange.
"""
import os
import shutil
import sys
import tempfile

from outils import Jeu, ROM, SYM, RACINE, lire_constantes, lire_symboles, taper_si_coffre

sys.path.insert(0, os.path.join(RACINE, "tools"))
import test_choix as tc  # noqa: E402
import test_drapeaux as td  # noqa: E402
import test_episodes as te  # noqa: E402
import test_fin_jeu as tfj  # noqa: E402
import test_habitants as th  # noqa: E402
import test_missions as tm  # noqa: E402
import test_scripts as ts  # noqa: E402
from test_lettre import a_l_objet, objet  # noqa: E402
from test_textes import DLG_ATTENTE, ligne_boite  # noqa: E402

SRC = os.path.join(RACINE, "src")
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+|PLAGE_RESERVE_COMMUN_[A-Z]+|PLAGE_EVENEMENTS_DEBUT")
P6 = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"P6_[A-Z]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
FIN_POURCENT = lire_constantes(os.path.join(SRC, "episode.asm"), r"FIN_POURCENT")["FIN_POURCENT"]
HEROS_ELEVE = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_ELEVE")["HEROS_ELEVE"]
DR_FINIE = td.DR["DR_ELEVE_AVENTURE_FINIE"]
JETON = ETAT["PLAGE_RESERVE_COMMUN_DEBUT"]         # des drapeaux communs que rien dans le jeu n'utilise : un jeton par mission jouee
JETON_SUITE = ETAT["PLAGE_EVENEMENTS_DEBUT"] + 64    # au-dela de 16 missions : des numeros de la plage des evenements, loin du seul evenement ecrit (le premier)
TAILLE_MORCEAU = 10                                # si (4 octets) + poser (2) + mission (2) + fin_mission (1) + fin (1)
LIMITE = 4000                                      # images pour une mission (ecran de fin et coffre compris)
ATTENTE_SCENE = 60                                # images laissees a la scene pour partir apres la fin d'un script (la sauvegarde en prend 3)
LIMITE_SCENE = 9000                                # images pour la scene finale (fin douce, lettre, etoile)

# Les missions de l'eleve, dans l'ordre des episodes (donnees/episodes), et le seuil calcule comme le moteur.
MISSIONS_ELEVE = [n for e in sorted((e for e in te.TOUS if e.heros == "eleve"), key=lambda e: e.rang) for _, n in e.missions]


def jeton(i):
    """Le drapeau-jeton de la i-eme mission jouee : la reserve commune (16 numeros), puis la plage des evenements (19 missions depuis M1 + karate)."""
    return JETON + i if i < ETAT["PLAGE_RESERVE_COMMUN_NB"] else JETON_SUITE + i - ETAT["PLAGE_RESERVE_COMMUN_NB"]


def seuil(total):
    """Le plus petit nombre de missions finies qui gagne la fin : n x 100 >= FIN_POURCENT x total."""
    n = 0
    while n * 100 < FIN_POURCENT * total:
        n += 1
    return n


def trois_ordres(missions):
    """Trois ordres differents des memes missions : celui des episodes, l'inverse, un melange (de 7 en 7, premier avec n si n n'est pas multiple de 7)."""
    n = len(missions)
    pas = 7 if n % 7 else 5
    return {"dans l'ordre des episodes": list(missions),
            "a l'envers": list(reversed(missions)),
            "en melange": [missions[(i * pas) % n] for i in range(n)]}


def script_des_missions(ordre):
    """Les octets du script : un morceau par mission, dans cet ordre. Un A joue le premier morceau pas encore fait."""
    octets = []
    for i, m in enumerate(ordre):
        suite = tc.ADR + TAILLE_MORCEAU * (i + 1)
        octets += [SC["SC_SI"], jeton(i), suite & 255, suite >> 8, SC["SC_POSER"], jeton(i),
                   SC["SC_MISSION"], m, SC["SC_FINMISSION"], SC["SC_FIN"]]
    return octets + [SC["SC_FIN"]]


class Partie:
    """Un jeu (la cartouche d'origine, ou une copie) dont l'habitant joue les missions de `ordre`, Timothee aux commandes."""

    def __init__(self, ordre, rom=ROM, sym=SYM):
        self.dossier = tempfile.mkdtemp(prefix="m1_")
        ancien = th.ROM, th.lire_symboles
        th.ROM, th.lire_symboles = rom, lambda *a: lire_symboles(sym)       # fabriquer_rom lit la cartouche et les symboles ICI
        try:
            chemin = th.fabriquer_rom(self.dossier, [th.entree(th.P_HABITANT, 9, 12, script=tc.ADR)])
        finally:
            th.ROM, th.lire_symboles = ancien
        with open(chemin, "rb") as f:
            image = bytearray(f.read())
        base = ts.BANQUE_SCRIPTS * 0x4000 + (tc.ADR - 0x4000)
        assert len(set(image[base:base + 0x200])) == 1, "place de script non libre"      # 25 nov. 2026 : 0x200 (26 missions de l'eleve x 10 octets > 0x100)   # 0x7E00 a 0x7FFF : 10 octets par mission de l'eleve (26 missions avec le vestiaire, 27 avec Lea)
        octets = script_des_missions(ordre)
        assert len(octets) < 0x200
        image[base:base + len(octets)] = bytes(octets)
        with open(chemin, "wb") as f:
            f.write(image)
        self.jeu = Jeu(rom=chemin, sym=sym)
        self.jeu.attendre(180)
        self.jeu.pb.memory[self.jeu.adresse("wHerosJoue")] = HEROS_ELEVE       # on joue Timothee
        self.ordre = ordre
        self.sym = lire_symboles(sym)
        self.joues = 0
        self.boites = []

    def fin(self):
        self.jeu.fin()
        shutil.rmtree(self.dossier, ignore_errors=True)

    # -- lecture
    def scene_en_cours(self):
        """Le script qui tourne est-il Script_FinDuJeu ? (son curseur est entre son debut et sa fin : dire 3 + lettre 1 + poser 2 + tresor 1 octets)"""
        adr = self.sym["Script_FinDuJeu"][1]
        m = self.jeu.pb.memory
        ptr = m[self.jeu.adresse("wScriptPtr")] | m[self.jeu.adresse("wScriptPtr") + 1] << 8
        return self.jeu.lire("hEtat") == ETAT["ETAT_SCRIPT"] and adr <= ptr <= adr + 7

    def gagnee(self):
        return td.leve(self.jeu, DR_FINIE)

    # -- jeu
    def une_mission(self):
        """Joue la mission suivante de la liste. Rend True si la scene finale a pris la main apres elle, False si le jeu est revenu a l'exploration."""
        jeu = self.jeu
        m = self.ordre[self.joues]
        self.joues += 1
        ts.appuyer_a(jeu)
        fini = False
        for _ in range(LIMITE):
            e = jeu.lire("hEtat")
            fini = fini or tm.lire_tab(jeu, "wMissionEtapes", m) == tm.FINIE
            if fini and self.scene_en_cours():
                return True
            if fini and e == ETAT["ETAT_EXPLORATION"]:
                # CmdFin pose l'exploration PUIS garde la partie (quelques images) PUIS appelle le moteur : l'exploration peut n'etre que
                # transitoire. On laisse a la scene le temps de partir ; sinon, c'est que le jeu est vraiment revenu a l'exploration.
                for _ in range(ATTENTE_SCENE):
                    jeu.pb.tick(1)
                    if self.scene_en_cours():
                        return True
                return False
            if e == ETAT["ETAT_FIN_MISSION"] and jeu.lire("wFmPhase") == tm.FM_ATTENTE and jeu.lire("wFmGarde") == 0:
                jeu.tenir("a", 2)
            taper_si_coffre(jeu)
            jeu.pb.tick(1)
        raise AssertionError(f"la mission {m} (la {self.joues}e) n'arrive pas a son terme en {LIMITE} images : etat {jeu.lire('hEtat')}")

    def jouer_la_scene(self):
        """De la fin douce a l'etoile, puis jusqu'a l'exploration. Rend les boites vues."""
        jeu = self.jeu
        etoile, derniere, boites = False, None, []
        for _ in range(LIMITE_SCENE):
            e = jeu.lire("hEtat")
            if e == ETAT["ETAT_CARNET"] and jeu.lire("wP6Mode") == P6["P6_TRESOR"]:
                etoile = True
            if etoile and e == ETAT["ETAT_EXPLORATION"]:
                self.boites = boites
                return boites
            if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1 and e in (ETAT["ETAT_SCRIPT"], ETAT["ETAT_DIALOGUE"]):
                lues = [ligne_boite(jeu, k).rstrip() for k in range(3)]
                if any(lues) and lues != derniere:
                    derniere = lues
                    boites.append(lues)
                    jeu.attendre(2)
                    jeu.tenir("a", 2)
            elif e == ETAT["ETAT_CARNET"] and jeu.lire("wP6Mode") == P6["P6_TRESOR"]:
                jeu.attendre(20)
                jeu.tenir("a", 2)
            taper_si_coffre(jeu)
            jeu.pb.tick(1)
        raise AssertionError(f"la scene finale n'arrive pas a son terme en {LIMITE_SCENE} images (etat {jeu.lire('hEtat')}, boites {boites})")


def jouer_jusqu_au_seuil(v, p, nom, seuil_attendu):
    """Joue les missions une a une. Verifie : pas de scene avant la `seuil_attendu`e, la scene juste apres elle, jouee en entier."""
    for i in range(seuil_attendu):
        scene = p.une_mission()
        n = i + 1
        if n < seuil_attendu:
            v.verifier(f"{nom} : apres la {n}e mission, pas de fin (exploration, drapeau baisse)",
                       (scene, p.jeu.lire("hEtat"), p.gagnee()), (False, ETAT["ETAT_EXPLORATION"], False))
        else:
            v.verifier(f"{nom} : la {n}e mission fait passer le seuil : la scene finale prend la main", scene, True)
    return p.jouer_la_scene()


def verifier_la_scene(v, p, nom, boites):
    t = tfj.textes.charger_textes(os.path.join(RACINE, "donnees"))
    douce = [b.lignes + [""] * (3 - len(b.lignes)) for b in t.par_nom["fin_douce"].boites]
    v.verifier(f"{nom} : la scene commence par la fin douce", boites[:len(douce)], douce)
    v.verifier(f"{nom} : puis la lettre (six boites)", len(boites) - len(douce), 6)
    v.verifier(f"{nom} : le drapeau « aventure finie » est leve", p.gagnee(), True)
    v.verifier(f"{nom} : la lettre est donnee", a_l_objet(p.jeu, objet()[1].numero), True)
    v.verifier(f"{nom} : le tresor est lu", td.leve(p.jeu, td.DR["DR_TRESOR_VU"]), True)
    v.verifier(f"{nom} : on est revenu a l'exploration", p.jeu.lire("hEtat"), ETAT["ETAT_EXPLORATION"])


# ------------------------------------------------------------------ 1. l'ordre libre, la 11e mission
def test_le_seuil_se_calcule_depuis_les_donnees(v):
    total = len(MISSIONS_ELEVE)
    v.verifier("l'eleve a des missions, toutes differentes", (total > 0, len(set(MISSIONS_ELEVE)) == total), (True, True))
    n = seuil(total)
    v.verifier("le seuil est le plus petit n qui verifie n x 100 >= FIN_POURCENT x total", (n * 100 >= FIN_POURCENT * total, (n - 1) * 100 < FIN_POURCENT * total), (True, True))
    v.verifier("ce seuil ne depasse pas le nombre de missions : la fin est atteignable", 0 < n <= total, True)


def jouer_un_ordre(v, nom, ordre, apres=1):
    """Joue `ordre` jusqu'a la scene finale (la 11e mission sur 15), verifie la scene, puis joue `apres` missions de plus : une fois gagnee,
    la fin RESTE gagnee (pas de scene de plus, drapeau leve, lettre donnee une fois)."""
    p = Partie(ordre)
    n = seuil(len(ordre))
    boites = jouer_jusqu_au_seuil(v, p, nom, n)
    verifier_la_scene(v, p, nom, boites)
    assert n + apres <= len(ordre), "il faut assez de missions apres le seuil pour ce test"
    for k in range(1, apres + 1):
        scene = p.une_mission()
        v.verifier(f"{nom} : la mission {n + k} (apres la fin) ne rejoue pas la scene", (scene, p.jeu.lire("hEtat")), (False, ETAT["ETAT_EXPLORATION"]))
        v.verifier(f"{nom} : la fin reste gagnee apres la mission {n + k}", p.gagnee(), True)
    return p


def test_les_missions_se_jouent_dans_l_ordre_des_episodes_la_fin_vient_a_la_11e_et_reste_gagnee(v):
    p = jouer_un_ordre(v, "dans l'ordre des episodes", trois_ordres(MISSIONS_ELEVE)["dans l'ordre des episodes"], apres=2)
    # on recalcule l'episode comme le faisait `mission N` avant M1 (EpisodeMettreAJour), dans un episode qui a encore des missions a jouer :
    # le drapeau ne bouge pas (T81 le baissait a chaque recalcul)
    p.jeu.pb.memory[p.jeu.adresse("wEpisodeEnCours")] = te.constante_fabriquee("EP_ELEVE_06_VENDREDI")
    te.appeler(p.jeu, "EpisodeMettreAJour")
    v.verifier("apres un recalcul dans un episode inacheve : elle reste gagnee", p.gagnee(), True)
    p.fin()


def test_les_missions_se_jouent_a_l_envers_et_la_fin_vient_au_meme_nombre(v):
    p = jouer_un_ordre(v, "a l'envers", trois_ordres(MISSIONS_ELEVE)["a l'envers"])
    p.fin()


def test_les_missions_se_jouent_en_melange_et_la_fin_vient_au_meme_nombre(v):
    ordres = trois_ordres(MISSIONS_ELEVE)
    v.verifier("les trois ordres sont differents", len({tuple(o) for o in ordres.values()}), 3)
    v.verifier("... et jouent les memes missions", {tuple(sorted(o)) for o in ordres.values()}, {tuple(sorted(MISSIONS_ELEVE))})
    p = jouer_un_ordre(v, "en melange", ordres["en melange"])
    p.fin()


# ------------------------------------------------------------------ 3. une mission de plus recule la fin
def test_une_mission_de_plus_dans_les_donnees_recule_la_fin(v):
    """Une COPIE du jeu (dossier temporaire) ou l'episode 2 de l'eleve a une mission de plus : un fichier de donnees et une ligne
    `missions`, aucune ligne de code. Le total passe de 19 a 21 (une de plus ne suffit plus : 14 et 14) : la fin n'est plus a la 14e mission mais a la 15e. On joue les memes
    missions dans le meme ordre."""
    total = len(MISSIONS_ELEVE)
    plus = 1
    while seuil(total + plus) <= seuil(total):        # a 19 missions, UNE de plus ne bouge pas le seuil (14 et 14) : on en ajoute jusqu'a ce qu'il bouge
        plus += 1
    avant, apres = seuil(total), seuil(total + plus)
    v.verifier("sur ces donnees, quelques missions de plus reculent bien le seuil (sinon ce test ne prouve rien)", apres > avant, True)
    v.verifier("... et il n'en faut que deux (une dans l'episode 2, une dans l'episode 4 : la copie sait en ajouter autant)", plus <= 2, True)
    with tempfile.TemporaryDirectory(prefix="m1c_") as dossier:
        rom, sym = tfj.fabriquer_une_copie_avec_une_mission_a_l_episode_2(dossier, en_plus=plus - 1)
        p = Partie(MISSIONS_ELEVE, rom=rom, sym=sym)
        for i in range(avant):
            scene = p.une_mission()
            v.verifier(f"copie a {total + plus} missions : apres la {i + 1}e, pas de fin", (scene, p.gagnee()), (False, False))
        v.verifier(f"copie a {total + plus} missions : la {avant}e (seuil d'avant) ne gagne plus la fin", p.jeu.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
        for i in range(avant, apres - 1):
            scene = p.une_mission()
            v.verifier(f"copie a {total + plus} missions : apres la {i + 1}e, pas de fin", (scene, p.gagnee()), (False, False))
        scene = p.une_mission()
        v.verifier(f"copie a {total + plus} missions : la {apres}e mission gagne la fin", scene, True)
        verifier_la_scene(v, p, f"copie a {total + plus} missions", p.jouer_la_scene())
        p.fin()
