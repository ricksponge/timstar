"""T33 : l'ecran « Qui veux-tu etre ? » (src/choix.asm, donnees/interface/choix/).

- les portraits et les textes de la cartouche sont ceux des fichiers de donnees ;
- sans sauvegarde : les quatre vignettes disent « Nouveau », le curseur est sur Timothee ;
- avec une sauvegarde : une vignette commencee garde son episode et ses coffres, le curseur est sur le dernier joue ;
- A sur une vignette commencee relance la partie tout de suite (pas de confirmation) ;
- A sur « Nouveau » demande une confirmation ; « Non » revient, « Oui » joue et GARDE la partie ;
- au second lancement, ce personnage est « commence » et la confirmation ne revient pas ;
- B revient au titre.
Les numeros sont lus a la source (materiel.inc, heros.asm, choix.asm, sauvegarde.inc) ; on attend des phases, jamais un nombre d'images au jugé.
"""
import os
import re

from outils import Jeu, RACINE, lire_constantes
from test_sauvegarde import bloc_perso, bloc_vide, copie, bloc_commun, deux_copies, place_perso, SV, COPIE_A
from test_titre import (adresse_rom, codes_police, rom, jusqu_a_l_ecran_titre)

SRC = os.path.join(RACINE, "src")
DOSSIER = os.path.join(RACINE, "donnees", "interface", "choix")
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
CH = lire_constantes(os.path.join(SRC, "choix.asm"), r"CH_[A-Z_0-9]+")
EPI = lire_constantes(os.path.join(SRC, "episode.asm"), r"EPISODE_RANGS_MAX")
GENDARME, ELEVE, EDUCATRICE, ROUXY = (HEROS[n] for n in ("HEROS_GENDARME", "HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY"))
LIMITE = 300


def attendre_phase(jeu, phase, quoi):
    for _ in range(LIMITE):
        jeu.attendre(1)
        if jeu.lire("wChPhase") == phase and jeu.lire("hEtat") == ETAT["ETAT_CHOIX"]:
            jeu.attendre(CH["CH_GARDE"] + 4)
            return True
    return False


def ouvrir_choix(ram=None):
    """Lance le jeu, passe le titre (Start) et attend que le choix soit ouvert (T80 : en rallumant l'ecran, wChMontrer = 1)."""
    j = Jeu(ram=ram, depart="titre")

    class V:
        def verifier(self, nom, obtenu, attendu):
            assert obtenu == attendu, nom
    jusqu_a_l_ecran_titre(j, V())
    j.pb.memory[j.adresse("wChMontrer")] = 1    # T80 : par defaut l'ecran n'est plus montre ; ces tests sont ceux de l'ecran, qu'on rallume
    j.tenir("start", 3)
    assert attendre_phase(j, CH["CH_CHOIX"], "choix ouvert"), f"le choix ne s'ouvre pas (etat {j.lire('hEtat')}, phase {j.lire('wChPhase')})"
    return j


def etats(j):
    m, a = j.pb.memory, j.adresse("wChEtat")
    return [m[a + i] for i in range(4)]


def attendre_etat(j, etat, quoi, v):
    for _ in range(LIMITE):
        j.attendre(1)
        if j.lire("hEtat") == etat:
            return True
    v.verifier(f"{quoi} (etat {j.lire('hEtat')}, phase {j.lire('wChPhase')})", False, True)
    return False


def sauvegarde(persos):
    """Une memoire de sauvegarde : persos = {heros: bloc} ; le dernier joue est le premier de la liste."""
    blocs = [persos.get(i, bloc_vide()) for i in range(4)]
    return deux_copies(copie(bloc_commun(dernier=next(iter(persos))), blocs))


def test_portraits_et_textes_sont_ceux_des_fichiers(v):
    txt = open(os.path.join(DOSSIER, "portraits.txt"), encoding="utf-8").read()
    attendu = bytearray()
    blocs = re.findall(r"(?:portrait \w+|icone coffre)\n(.*?)\nfin", txt, re.S)
    v.verifier("quatre portraits et une icone", len(blocs), 5)
    for i, b in enumerate(blocs):
        rows = b.split("\n")
        tailles = (16, 16) if i < 4 else (8, 8)
        v.verifier(f"dessin {i} : taille", (len(rows), {len(r) for r in rows}), (tailles[0], {tailles[1]}))
        for rg in range(tailles[0] // 8):
            for cs in range(tailles[1] // 8):
                for y in range(8):
                    l = rows[rg * 8 + y][cs * 8:cs * 8 + 8]
                    attendu += bytes((int("".join(str(int(c) & 1) for c in l), 2), int("".join(str(int(c) >> 1) for c in l), 2)))
    d = adresse_rom("Tuiles_Choix")
    v.verifier("les dessins de la cartouche sont ceux du fichier", bytes(rom()[d:d + len(attendu)]), bytes(attendu))
    v.verifier("il y en a CH_NB_TUILES", len(attendu), CH["CH_NB_TUILES"] * 16)
    # les textes
    codes, blocs, nom = codes_police(), {}, None
    for brute in open(os.path.join(DOSSIER, "textes.txt"), encoding="utf-8"):
        l = brute.split(";")[0].rstrip("\n")
        if not l.strip():
            continue
        if l == "fin":
            nom = None
        elif nom is None:
            nom = l.strip()
            blocs[nom] = []
        else:
            blocs[nom].append(l)
    codes.update({"<BOUTON_A>": 0x9A, "<BOUTON_B>": 0x9B})

    def octets(ligne):
        out, i = [], 0
        while i < len(ligne):
            if ligne[i] == "<":
                s = ligne[i:ligne.index(">", i) + 1]
                out.append(codes[s]); i += len(s)
            else:
                out.append(codes[ligne[i]]); i += 1
        return bytes(out) + b"\x00"
    symboles = {"titre": "ChTexteTitre", "astuce": "ChTexteAstuce", "question": "ChTexteQuestion", "oui": "ChTexteOui",
                "non": "ChTexteNon", "nouveau": "ChTexteNouveau", "episode": "ChTexteEpisode", "termine": "ChTexteTermine"}
    r = rom()
    for k, s in symboles.items():
        a = adresse_rom(s)
        o = octets(blocs[k][0])
        v.verifier(f"texte « {k} »", bytes(r[a:a + len(o)]), o)
    for ligne, s in zip(blocs["prenoms"], ("HerosPrenomGendarme", "HerosPrenomEleve", "HerosPrenomEducatrice", "HerosPrenomRouxy")):
        a = adresse_rom(s)
        v.verifier(f"prenom {ligne} tient dans une vignette", len(ligne) <= CH["CH_LARGEUR"], True)
        v.verifier(f"prenom {ligne}", bytes(r[a:a + len(ligne) + 1]), octets(ligne))
    v.verifier("32 rangs d'episode comme episode.asm", CH["CH_RANGS_MAX"], EPI["EPISODE_RANGS_MAX"])


def test_sans_sauvegarde_tout_est_nouveau(v):
    j = ouvrir_choix()
    v.verifier("les quatre vignettes sont « Nouveau »", etats(j), [SV["SVP_JAMAIS"]] * 4)
    v.verifier("le curseur est sur Timothee (place 0)", j.lire("wChSlot"), 0)
    j.photo("T33-choix-nouveau")
    j.fin()


def test_une_vignette_commencee_garde_episode_et_coffres(v):
    rang, coffres = 3, 12
    motif = {SV["SVP_EPISODE_NUM"]: [GENDARME * EPI["EPISODE_RANGS_MAX"] + rang - 1], SV["SVP_COFFRES"]: [coffres]}
    ram = sauvegarde({GENDARME: bloc_perso(0, 72, 78, 0, motif=motif),
                      ROUXY: bloc_perso(0, 72, 78, 0, etat=SV["SVP_FINI"])})
    j = ouvrir_choix(ram)
    e = etats(j)
    v.verifier("Maximilien est commence, Rouxy est fini, les deux autres sont neufs",
               (e[GENDARME], e[ELEVE], e[EDUCATRICE], e[ROUXY]), (SV["SVP_EN_COURS"], 0, 0, SV["SVP_FINI"]))
    a = j.adresse("wChEpisode")
    v.verifier("son episode", j.pb.memory[a + GENDARME], rang)
    v.verifier("ses coffres", j.pb.memory[j.adresse("wChCoffres") + GENDARME], coffres)
    v.verifier("le curseur est sur le dernier personnage joue (Maximilien : place 2)", j.lire("wChSlot"), 2)
    j.photo("T33-choix-commence")
    # A : la partie reprend tout de suite, sans confirmation
    j.tenir("a", 3)
    v.verifier("pas de confirmation sur une partie commencee",
               attendre_etat(j, ETAT["ETAT_EXPLORATION"], "l'exploration reprend", v), True)
    v.verifier("le heros joue est Maximilien", j.lire("wHerosJoue"), GENDARME)
    v.verifier("il est a sa place sauvegardee", j.position(), (72, 78))
    j.fin()


def test_nouveau_demande_confirmation_puis_garde_la_partie(v):
    j = ouvrir_choix()
    j.tenir("right", 3)
    v.verifier("le curseur va sur Emilie (place 1)", j.lire("wChSlot"), 1)
    j.tenir("a", 3)
    v.verifier("la confirmation s'affiche", j.lire("wChPhase"), CH["CH_CONFIRME"])
    j.attendre(4)
    j.photo("T33-choix-confirmation")
    j.tenir("right", 3)
    v.verifier("le curseur est sur Non", j.lire("wChOui"), 1)
    j.tenir("a", 3)
    v.verifier("Non : retour au choix", j.lire("wChPhase"), CH["CH_CHOIX"])
    j.attendre(4)
    j.tenir("a", 3)
    v.verifier("A rouvre la confirmation", j.lire("wChPhase"), CH["CH_CONFIRME"])
    j.tenir("b", 3)
    v.verifier("B = Non", j.lire("wChPhase"), CH["CH_CHOIX"])
    j.attendre(4)
    j.tenir("a", 3)
    j.tenir("a", 3)                    # Oui
    v.verifier("Oui : on joue", attendre_etat(j, ETAT["ETAT_EXPLORATION"], "l'exploration commence", v), True)
    v.verifier("le heros joue est Emilie", j.lire("wHerosJoue"), EDUCATRICE)
    ram = j.eteindre()
    # second lancement
    j2 = ouvrir_choix(ram)
    e = etats(j2)
    v.verifier("Emilie est maintenant commencee", e[EDUCATRICE], SV["SVP_EN_COURS"])
    v.verifier("les autres restent neufs", (e[GENDARME], e[ELEVE], e[ROUXY]), (0, 0, 0))
    v.verifier("le curseur est sur Emilie", j2.lire("wChSlot"), 1)
    j2.tenir("a", 3)
    j2.attendre(2)
    v.verifier("la confirmation ne revient pas : A relance la partie",
               j2.lire("wChPhase") != CH["CH_CONFIRME"], True)
    v.verifier("l'exploration reprend", attendre_etat(j2, ETAT["ETAT_EXPLORATION"], "l'exploration reprend", v), True)
    j2.fin()


def test_b_revient_au_titre(v):
    j = ouvrir_choix()
    j.tenir("b", 3)
    v.verifier("B ramene au titre", attendre_etat(j, ETAT["ETAT_TITRE"], "le titre revient", v), True)
    j.fin()
