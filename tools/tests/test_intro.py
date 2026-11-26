"""INTRO-MUSIQUE : l'intro de la partie neuve (src/intro.asm), entre le titre et la chambre.

- la cartouche dit ce que disent donnees/interface/intro/textes.txt (les textes) et dessins.txt (les dessins) ;
- les textes sont courts (18 caracteres, 3 lignes), 5 a 7 ecrans, sans mot medical ni nom de lieu reel ;
- depuis le titre, Start : l'intro s'ouvre (hEtat reste ETAT_CHOIX, wChPhase = CH_INTRO), A passe d'un ecran au suivant, le
  texte affiche est celui du fichier, l'etoile filante traverse le ciel a l'ecran 2 et y reste, A sur le dernier ecran mene a la chambre ;
- B ou Start passent toute l'intro, des qu'elle est a l'ecran ;
- l'intro n'a lieu qu'UNE fois : une partie gardee (rallumee avec sa sauvegarde) va droit a la chambre.

Aucun numero n'est recopie : etats, phases (CH_INTRO, IN_xxx) et places a l'ecran sont lus dans les sources, les attentes sont des
attentes d'etat avec une limite courte.
"""
import os
import re

from outils import Jeu, RACINE, lire_constantes, intro_attend, jusqu_a_l_exploration
from test_titre import jusqu_a_l_ecran_titre, adresse_rom, rom, codes_police
import test_depart as td
import test_choix_heros as tc

SRC = os.path.join(RACINE, "src")
DOSSIER = os.path.join(RACINE, "donnees", "interface", "intro")
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
CH = lire_constantes(os.path.join(SRC, "choix.asm"), r"CH_[A-Z_0-9]+")
IN = lire_constantes(os.path.join(SRC, "intro.asm"), r"IN_[A-Z_0-9]+")
POLICE_NB_TUILES = lire_constantes(os.path.join(RACINE, "build", "donnees", "police.inc"), r"POLICE_NB_TUILES")["POLICE_NB_TUILES"]
CARTE = 0x9800                  # CARTE_FOND (materiel.inc) : la carte de fond, banque video 0 = les numeros de tuiles
LIMITE = 400                    # images au plus pour qu'un ecran de l'intro soit pret
MOTS_INTERDITS = ("autis", "tdah", "dys", "trouble", "diagnos", "medic", "médic", "hopital", "hôpital", "docteur", "therap", "thérap",
                  "sanofi", "mourenx", "plessis", "fontenay", "romain", "cadeau", "noel", "noël", "brigade")
# PIVOT (26 nov. 2026) : « collège » / « college » ne sont plus interdits : l'ecran 5 dit « Tu vas au collège. » (decision de l'auteur,
# le mot est generique, pas un lieu reel ; « romain » reste interdit : aucun nom d'etablissement)


class _Echec:
    def verifier(self, nom, obtenu, attendu):
        assert obtenu == attendu, f"{nom} : obtenu {obtenu}, attendu {attendu}"


# ---------- les fichiers de donnees ----------

def lire_textes():
    """donnees/interface/intro/textes.txt -> {bloc: [lignes]} (un bloc finit par « fin »)."""
    blocs, nom = {}, None
    for brute in open(os.path.join(DOSSIER, "textes.txt"), encoding="utf-8"):
        ligne = brute.split(";")[0].rstrip("\n")
        if not ligne.strip():
            continue
        if ligne == "fin":
            nom = None
        elif nom is None:
            nom, blocs[ligne.strip()] = ligne.strip(), []
        else:
            blocs[nom].append(ligne)
    return blocs


def lire_dessins():
    """donnees/interface/intro/dessins.txt -> {nom: [lignes de chiffres]}."""
    dessins, nom = {}, None
    for brute in open(os.path.join(DOSSIER, "dessins.txt"), encoding="utf-8"):
        ligne = brute.split(";")[0].strip()
        if not ligne:
            continue
        if ligne.startswith("dessin "):
            nom = ligne.split()[1]
            dessins[nom] = []
        else:
            dessins[nom].append(ligne)
    return dessins


def noms_des_ecrans():
    return sorted((n for n in lire_textes() if re.fullmatch(r"ecran[0-9]+", n)), key=lambda n: int(n[5:]))


def tuiles_du_fichier():
    """Les octets des tuiles dans l'ordre du fichier : etoile, point, puis la grande etoile (haut gauche, haut droite, bas gauche, bas droite)."""
    d = lire_dessins()
    cases = [d["etoile"], d["point"]]
    g = d["grande"]
    for ry, cx in ((0, 0), (0, 8), (8, 0), (8, 8)):
        cases.append([g[ry + y][cx:cx + 8] for y in range(8)])
    octets = bytearray()
    for lignes in cases:
        for ligne in lignes:
            bas = int("".join(str(int(c) & 1) for c in ligne), 2)
            haut = int("".join(str(int(c) >> 1) for c in ligne), 2)
            octets += bytes((bas, haut))
    return bytes(octets)


def test_les_dessins_de_la_cartouche_sont_ceux_du_fichier(v):
    d = lire_dessins()
    v.verifier("le fichier dessine l'etoile, le point et la grande etoile", sorted(d), ["etoile", "grande", "point"])
    v.verifier("tailles : 8 x 8, 8 x 8 et 16 x 16", (len(d["etoile"]), {len(l) for l in d["etoile"]}, len(d["point"]),
               {len(l) for l in d["point"]}, len(d["grande"]), {len(l) for l in d["grande"]}), (8, {8}, 8, {8}, 16, {16}))
    v.verifier("quatre couleurs au plus par pixel (chiffres de 0 a 3)", set("".join("".join(l) for l in d.values())) <= set("0123"), True)
    attendu = tuiles_du_fichier()
    debut = adresse_rom("Tuiles_Intro")
    v.verifier("taille des dessins dans la cartouche", adresse_rom("Tuiles_IntroFin") - debut, len(attendu))
    v.verifier("les dessins de la cartouche sont ceux du fichier", bytes(rom()[debut:debut + len(attendu)]), attendu)
    v.verifier("IN_NB_TUILES est le nombre de tuiles du fichier", IN["IN_NB_TUILES"], len(attendu) // 16)
    v.verifier("la grande etoile est symetrique (gauche/droite et haut/bas)",
               (d["grande"] == d["grande"][::-1], all(l == l[::-1] for l in d["grande"])), (True, True))


def test_les_textes_de_la_cartouche_sont_ceux_du_fichier(v):
    blocs, codes, octets = lire_textes(), codes_police(), rom()
    ecrans = noms_des_ecrans()
    v.verifier("le fichier a de 5 a 7 ecrans (decision de l'auteur)", 5 <= len(ecrans) <= 7, True)
    v.verifier("IN_NB_ECRANS est le nombre d'ecrans du fichier", IN["IN_NB_ECRANS"], len(ecrans))
    v.verifier("les ecrans se suivent sans trou : ecran1, ecran2...", ecrans, [f"ecran{i + 1}" for i in range(len(ecrans))])
    v.verifier("le fichier donne aussi la ligne d'aide et celle du dernier ecran", sorted(set(blocs) - set(ecrans)), ["aide", "aide_fin"])
    for nom, symbole in [(n, f"InTexteEcran{n[5:]}") for n in ecrans] + [("aide", "InTexteAide"), ("aide_fin", "InTexteAideFin")]:
        lignes = blocs[nom]
        v.verifier(f"{nom} : trois lignes au plus", len(lignes) <= 3, True)
        for l in lignes:
            v.verifier(f"{nom} : « {l} » tient en 18 caracteres", len(l) <= 18, True)
            v.verifier(f"{nom} : « {l} » n'emploie que des caracteres de la police", all(c in codes for c in l), True)
        debut = adresse_rom(symbole)
        voulu = bytearray()
        for i, l in enumerate(lignes):
            if i:
                voulu.append(0x01)              # TXT_LIGNE
            voulu += bytes(codes[c] for c in l)
        voulu.append(0)
        v.verifier(f"{nom} : la cartouche dit ce que dit le fichier", bytes(octets[debut:debut + len(voulu)]), bytes(voulu))
    tout = " ".join(" ".join(l) for l in blocs.values()).lower()
    for mot in MOTS_INTERDITS:
        v.verifier(f"aucun « {mot} » dans l'intro (ni mot medical, ni lieu reel, ni indice sur un cadeau)", mot in tout, False)


# ---------- l'intro dans la console ----------

def vers_l_intro(ram=None, son=False):
    """Allume, passe le titre (Start) et attend que le premier ecran de l'intro soit pret. Rend le jeu."""
    j = Jeu(depart="titre", ram=ram, son=son)
    jusqu_a_l_ecran_titre(j, _Echec())
    j.tenir("start", 3)
    for _ in range(LIMITE):
        if intro_attend(j):
            return j
        j.attendre(1)
    raise AssertionError(f"l'intro n'est pas la (etat {j.lire('hEtat')}, phase du choix {j.lire('wChPhase')}, phase de l'intro {j.lire('wInPhase')})")


def attendre_ecran_pret(j, ecran, quoi):
    """Attend que l'ecran `ecran` (0 a ...) soit ecrit en entier et attende une touche."""
    for _ in range(LIMITE):
        if intro_attend(j) and j.lire("wInEcran") == ecran:
            return
        j.attendre(1)
    raise AssertionError(f"{quoi} : l'ecran {ecran + 1} n'est pas pret (ecran {j.lire('wInEcran')}, phase {j.lire('wInPhase')})")


def case(j, col, rangee):
    return j.pb.memory[CARTE + rangee * 32 + col]


def rangee_du_texte(j, rangee):
    """Les 20 numeros de tuile d'une rangee de la carte de fond."""
    return [case(j, c, rangee) for c in range(20)]


def rangee_attendue(texte, codes):
    ESPACE = codes[" "]
    cases = [ESPACE] * 20
    debut = (20 - len(texte)) // 2
    for i, c in enumerate(texte):
        cases[debut + i] = codes[c]
    return cases


def test_start_ouvre_l_intro_et_elle_garde_l_etat_du_choix(v):
    j = vers_l_intro()
    v.verifier("l'etat est toujours ETAT_CHOIX (aucun etat de plus)", j.lire("hEtat"), ETAT["ETAT_CHOIX"])
    v.verifier("la phase du choix dit « intro »", j.lire("wChPhase"), CH["CH_INTRO"])
    v.verifier("on commence au premier ecran", j.lire("wInEcran"), 0)
    v.verifier("ni boite ni carnet", (j.lire("hBoite"), j.lire("hCarnet")), (0, 0))
    j.fin()


def test_chaque_ecran_montre_son_texte_et_A_passe_au_suivant(v):
    blocs, codes = lire_textes(), codes_police()
    ecrans = noms_des_ecrans()
    j = vers_l_intro()
    for i, nom in enumerate(ecrans):
        attendre_ecran_pret(j, i, nom)
        lignes = blocs[nom]
        vu = [rangee_du_texte(j, IN["IN_RANGEE_TEXTE"] + k) for k in range(3)]
        voulu = [rangee_attendue(lignes[k] if k < len(lignes) else "", codes) for k in range(3)]
        v.verifier(f"ecran {i + 1} : les trois rangees de texte sont celles du fichier", vu, voulu)
        aide = blocs["aide_fin"] if i == len(ecrans) - 1 else blocs["aide"]
        v.verifier(f"ecran {i + 1} : la ligne d'aide", rangee_du_texte(j, IN["IN_RANGEE_AIDE"]), rangee_attendue(aide[0], codes))
        v.verifier(f"ecran {i + 1} : toujours dans l'intro", (j.lire("hEtat"), j.lire("wChPhase")), (ETAT["ETAT_CHOIX"], CH["CH_INTRO"]))
        j.photo(f"INTRO-{i + 1}")
        if i < len(ecrans) - 1:
            j.tenir("a", 3)
    j.tenir("a", 3)         # A sur le dernier ecran : la partie commence
    v.verifier("A sur le dernier ecran mene a l'exploration", jusqu_a_l_exploration(j, passer_l_intro=False) is not None, True)
    j.attendre(20)
    v.verifier("c'est Timothee, dans sa chambre, a sa place", td.lire_pos(j), td.attendu(td.ELEVE))
    v.verifier("la phase de l'intro est remise a son debut", j.lire("wInPhase"), IN["IN_CHARGE"])
    j.fin()


def test_pendant_que_le_texte_s_ecrit_et_que_l_etoile_passe_A_est_ignore(v):
    ecrans = noms_des_ecrans()
    v.verifier("l'etoile filante est a l'ecran 2", IN["IN_ECRAN_FILANTE"], 1)
    j = vers_l_intro()
    j.tenir("a", 3)                                     # ecran 2 : le texte s'ecrit, puis l'etoile traverse
    v.verifier("on est sur l'ecran 2", j.lire("wInEcran"), 1)
    for _ in range(3):
        j.tenir("a", 2)                                 # des A pendant l'ecriture et l'animation
        v.verifier("pas d'ecran saute : toujours l'ecran 2", j.lire("wInEcran"), 1)
    v.verifier("l'etoile est en train de passer", j.lire("wInPhase") in (IN["IN_TEXTE"], IN["IN_ANIM"]), True)
    attendre_ecran_pret(j, 1, "apres l'etoile")
    j.tenir("a", 3)
    v.verifier("A a l'ecran pret : l'ecran 3", j.lire("wInEcran"), 2)
    j.fin()


def test_l_etoile_filante_traverse_le_ciel_et_reste(v):
    grande = POLICE_NB_TUILES + 2                       # l'ordre des tuiles est celui du fichier de dessins : etoile, point, grande x 4
    point = POLICE_NB_TUILES + 1
    espace = codes_police()[" "]
    j = vers_l_intro()
    v.verifier("ecran 1 : pas d'etoile filante, ni a son depart ni a son arrivee",
               [case(j, 15, 0), case(j, 8, 7)], [espace, espace])
    j.tenir("a", 3)
    vue_en_vol = []
    for _ in range(LIMITE):
        if intro_attend(j) and j.lire("wInEcran") == 1:
            break
        ou = [(c, r) for r in range(12) for c in range(20) if case(j, c, r) == grande]
        if ou and (not vue_en_vol or vue_en_vol[-1] != ou[0]):
            vue_en_vol.append(ou[0])                    # la case ou est le coin haut gauche de l'etoile
        j.attendre(1)
    v.verifier("l'etoile est passee par les huit cases du chemin, une a la fois, dans l'ordre",
               vue_en_vol, [(15 - k, k) for k in range(IN["IN_PAS_ANIM"])])
    v.verifier("a l'arrivee : la grande etoile (2 x 2 cases) est en (8, 7)",
               [case(j, 8, 7), case(j, 9, 7), case(j, 8, 8), case(j, 9, 8)], [grande, grande + 1, grande + 2, grande + 3])
    v.verifier("son depart est redevenu du ciel, la traine est un point", (case(j, 15, 0), case(j, 16, 0)), (espace, point))
    v.verifier("une seule grande etoile a l'ecran (pas de copie laissee en route)",
               sum(1 for r in range(18) for c in range(20) if case(j, c, r) == grande), 1)
    j.photo("INTRO-2-etoile-posee")
    for _ in range(3):
        j.tenir("a", 3)                                 # ecrans 3, 4, 5 : l'etoile reste
        attendre_ecran_pret(j, j.lire("wInEcran"), "suite")
    v.verifier("l'etoile est encore la au 5e ecran", case(j, 8, 7), grande)
    j.fin()


def test_B_passe_toute_l_intro_des_le_premier_ecran(v):
    j = vers_l_intro()
    j.tenir("b", 3)
    v.verifier("B : le fondu de sortie", j.lire("wInPhase"), IN["IN_SORTIE"])
    v.verifier("on arrive en exploration", jusqu_a_l_exploration(j, passer_l_intro=False) is not None, True)
    v.verifier("aucun autre ecran n'a ete montre", j.lire("wInEcran"), 0)
    j.attendre(20)
    v.verifier("c'est Timothee, dans sa chambre, a sa place", td.lire_pos(j), td.attendu(td.ELEVE))
    j.fin()


def test_Start_passe_aussi_l_intro_en_cours_de_route(v):
    j = vers_l_intro()
    j.tenir("a", 3)
    attendre_ecran_pret(j, 1, "etoile")
    j.tenir("a", 3)
    attendre_ecran_pret(j, 2, "ecran 3")
    j.tenir("start", 3)
    v.verifier("Start : le fondu de sortie", j.lire("wInPhase"), IN["IN_SORTIE"])
    v.verifier("on arrive en exploration", jusqu_a_l_exploration(j, passer_l_intro=False) is not None, True)
    j.attendre(20)
    v.verifier("c'est Timothee, dans sa chambre, a sa place", td.lire_pos(j), td.attendu(td.ELEVE))
    j.fin()


def test_l_intro_n_a_lieu_qu_une_fois_une_partie_gardee_va_droit_a_la_chambre(v):
    j = vers_l_intro()
    j.tenir("b", 3)
    v.verifier("la premiere partie arrive en exploration", jusqu_a_l_exploration(j, passer_l_intro=False) is not None, True)
    j.attendre(20)
    chambre = td.lire_pos(j)
    ram = j.eteindre()                                  # la partie neuve a ete gardee tout de suite (ChLancer)
    j2 = Jeu(depart="titre", ram=ram)
    jusqu_a_l_ecran_titre(j2, _Echec())
    j2.tenir("start", 3)
    vues = set()
    for _ in range(LIMITE * 2):
        vues.add(j2.lire("wChPhase") if j2.lire("hEtat") == ETAT["ETAT_CHOIX"] else None)
        if j2.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        j2.attendre(1)
    v.verifier("la partie gardee arrive en exploration sans toucher a rien", j2.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    v.verifier("l'intro n'a pas ete montree (CH_INTRO jamais vue)", CH["CH_INTRO"] in vues, False)
    j2.attendre(20)
    v.verifier("il est la ou la partie gardee l'avait laisse (sa chambre)", td.lire_pos(j2), chambre)
    j2.fin()
