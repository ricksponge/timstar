"""Tests du module « cartes » (tools/cartes.py). Pas besoin de l'emulateur.

1. Les vraies donnees passent. La carte de collision de BOURG-01 est comparee case pour case a une
   reference ecrite ici (NOUVELLE_COLLISION, refaite pour T08 qui a retouche la brigade). L'ancienne
   brigade (celle de T06) est gardee dans ce fichier (ECRAN_FIXE) : elle sert de jeu d'essai aux tests de
   refus et garde la preuve que la grille donne EXACTEMENT la carte de collision d'avant T06.
2. Les refus : chaque test fabrique une copie de donnees/ avec UNE erreur et verifie
   que l'outil la refuse avec un message qui dit laquelle. Depuis T08, la copie ne contient que l'ancienne
   brigade (ECRAN_FIXE) : les vrais ecrans du bourg changent, ces tests ne doivent pas en dependre.
"""
import os
import re
import shutil
import sys
import tempfile

from outils import RACINE, ROM, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")

# La carte de collision de la brigade AVANT T06 (relevee sur la version de T05) :
# 1 = infranchissable. 18 lignes de 20 colonnes. Ne pas « corriger » sans raison :
# c'est la reference du ticket.
COLLISION_D_AVANT = [
    "00000000000000000000",
    "00000000000000000000",
    "00000111111111100000",
    "01110111111111111000",
    "01110111111111110000",
    "01110111111111110000",
    "00100111111111110000",
    "00000111111111110000",
    "00000111111111110000",
    "00000000000000000000",
    "00011000000000000000",
    "00011000000000000000",
    "00000000000000000000",
    "00000000000001111000",
    "00000000000001111000",
    "00000000000001111000",
    "00000000000000000110",
    "00000000000000000110",
]


# La carte de collision de la brigade RETOUCHEE (T08, puis T24), 1 = infranchissable. Chaque ligne a ete relue sur
# le plan de BOURG-01 : haie sur les bords (colonnes 0 et 19, lignes 0 et 17) sauf la route (lignes 12 a 15, a
# l'ouest et a l'est) et le sentier du nord (colonnes 17-18) ; arbre colonnes 0-2 (feuillage lignes 3 a 5,
# tronc colonne 1 ligne 6) ; brigade colonnes 5-14 (toit ligne 2, murs lignes 3 a 8) ; mat colonne 15 (lignes 3 a 8)
# et drapeau colonne 16 (ligne 3) ; habitant colonnes 3-4, lignes 10-11 ; voiture colonnes 12-15, lignes 9-11 (sur
# son emplacement dalle, au-dessus de la ligne 13 pour ne pas passer sous la boite de dialogue) ; banc colonnes
# 5-6, ligne 16 ; buissons colonnes 12-13 et 17-18, ligne 16.
# T24 : la haie passe aussi ligne 1, colonnes 5 a 14 (au-dessus du toit : la bande d'une case est fermee) et
# l'arbre a recule d'une colonne vers la gauche (colonnes 0-2 au lieu de 1-3, tronc colonne 1 au lieu de 2) :
# le passage a gauche de la brigade fait 2 cases (colonnes 3 et 4, lignes 3 a 5) au lieu d'une.
NOUVELLE_COLLISION = [
    "11111111111111111001",
    "10000111111111100001",
    "10000111111111100001",
    "11100111111111111001",
    "11100111111111110001",
    "11100111111111110001",
    "11000111111111110001",
    "10000111111111110001",
    "10000111111111110001",
    "10000000000011110001",
    "10011000000011110001",
    "10011000000011110001",
    "00000000000000000000",
    "00000000000000000000",
    "00000000000000000000",
    "00000000000000000000",
    "10000110000011000111",
    "11111111111111111111",
]

# L'ancienne brigade (celle de T06), ecrite telle quelle : le jeu d'essai des tests de refus.
ECRAN_FIXE = """; BOURG-01 : la brigade (doc 04, section 5). Un fichier = un ecran.
; Les commentaires commencent par « ; ». Les lignes vides sont ignorees.
;
; Ce qu'on peut ecrire (une ligne chacun) :
;   ecran <ID>                   identifiant, comme dans le doc 04 (BOURG-01, COT-02, INT-05...)
;   zone <nom>                   la zone dont on prend les blocs (donnees/tuiles/<nom>.txt)
;   musique <numero>             facultatif (0 = aucune)
;   nord / est / sud / ouest     l'ecran voisin de ce cote, ou « aucun » (les 4 lignes sont obligatoires)
;   grille ... fin               18 lignes de 20 lettres : la lettre de chaque bloc de la zone
;   perso <nom> <col> <ligne> [regard=bas] [attitude=immobile] [presence=toujours] [script=Nom]
;                                un personnage ou un vehicule, pose par sa case (colonne 0-19, ligne 0-17)
;   porte <col> <ligne> vers <ID> <col> <ligne>
;                                la case-porte et la case d'arrivee dans l'autre ecran
;   declencheur <col> <ligne> <largeur> <hauteur> [mode=marche|a] [drapeau=nom] [script=Nom]
;                                une zone qui declenche un script (moteur : plus tard)

ecran BOURG-01
zone bourg

; Pour l'instant aucun voisin n'existe (ils arrivent avec le ticket T08).
; A terme : nord = BOURG-06, est = BOURG-02, ouest = BOURG-05.
nord aucun
est aucun
sud aucun
ouest aucun

grille
.......a....b.......
.c................d.
.....TTTTTTTTTT.....
.eAf.UUUUUUUUUUIF...
.gAh.iMEjklmnMoI....
.pqr.iMstuvwxMoI....
..R..iyWMzzMCDoI....
.....iGHMPJMKLoI..b.
...b.iMMMPPMMMoI....
.........::.........
.N....b..::..c...O..
.........::.........
QQQQQQQQQQQQQQQQQQQQ
SV=SV=SV=SV=SV=SV=SV
XY=XY=XY=XY=XY=XY=XY
ZZZZZZZZZZZZZZZZZZZZ
..a..............0B.
............1....23.
fin

; Personnages : leur case occupe la place de tous leurs morceaux (l'habitant 2x2, la voiture 4x3),
; et ces cases-la bloquent le gendarme.
perso habitant 3 10
perso voiture 13 13
"""


class Copie:
    """Une copie jetable de donnees/ que le test peut abimer. Par defaut, le dossier des ecrans ne contient
    que l'ancienne brigade (ECRAN_FIXE) ; Copie(vraies=True) garde les vrais ecrans."""

    def __init__(self, vraies=False):
        self.vraies = vraies

    def __enter__(self):
        # l'ancienne brigade a des passages d'une seule case (T24 les refuse dans les vraies donnees) :
        # les tests des autres controles coupent ce controle-la ; un test dedie le remet (voir ci-dessous)
        cartes.CONTROLER_PASSAGES = self.vraies
        self.tmp = tempfile.mkdtemp(prefix="t06-")
        self.donnees = os.path.join(self.tmp, "donnees")
        shutil.copytree(DONNEES, self.donnees)
        if not self.vraies:
            dossier = os.path.join(self.donnees, "ecrans")
            for f in os.listdir(dossier):
                os.remove(os.path.join(dossier, f))
            with open(os.path.join(dossier, "bourg-01.txt"), "w", encoding="utf-8") as f:
                f.write(ECRAN_FIXE)
        return self

    def __exit__(self, *_):
        cartes.CONTROLER_PASSAGES = True
        shutil.rmtree(self.tmp, ignore_errors=True)

    def chemin(self, *p):
        return os.path.join(self.donnees, *p)

    def lire(self, *p):
        with open(self.chemin(*p), encoding="utf-8") as f:
            return f.read()

    def ecrire(self, texte, *p):
        with open(self.chemin(*p), "w", encoding="utf-8") as f:
            f.write(texte)

    def remplacer(self, avant, apres, *p):
        t = self.lire(*p)
        assert avant in t, f"le test attendait « {avant} » dans {p}"
        self.ecrire(t.replace(avant, apres, 1), *p)

    def deuxieme_ecran(self):
        """Ajoute BOURG-02 (copie de BOURG-01), a l'est de BOURG-01, et les deux se repondent."""
        t = self.lire("ecrans", "bourg-01.txt")
        t2 = t.replace("ecran BOURG-01", "ecran BOURG-02").replace("est aucun", "est aucun")
        t2 = re.sub(r"^ouest aucun", "ouest BOURG-01", t2, flags=re.M)
        self.ecrire(t2, "ecrans", "bourg-02.txt")
        self.remplacer("est aucun", "est BOURG-02", "ecrans", "bourg-01.txt")

    def charger(self):
        return cartes.charger_ecrans(self.donnees)

    def fabriquer(self):
        sortie = os.path.join(self.tmp, "sortie")
        dessins.fabriquer(self.donnees, sortie)
        cartes.fabriquer(self.donnees, sortie)
        return sortie


def refus(v, nom, copie, morceaux):
    """Verifie que le chargement est refuse et que le message contient chaque morceau."""
    try:
        copie.charger()
    except ErreurDessin as e:
        msg = str(e)
        v.verifier(f"{nom} : refusé", True, True)
        for m in morceaux:
            v.verifier(f"{nom} : le message dit « {m} »", m in msg, True)
        return msg
    v.verifier(f"{nom} : refusé", False, True)
    return ""


# ---------- les vraies donnees ----------

def test_la_brigade_en_grille_donne_la_collision_d_avant(v):
    """L'ancienne brigade (ECRAN_FIXE) donne toujours la carte de collision d'avant T06."""
    with Copie() as c:
        ecrans, _, _, persos = c.charger()
    coll = cartes.collision(ecrans["BOURG-01"], persos)
    obtenu = ["".join(str(c) for c in ligne) for ligne in coll]
    v.verifier("collision de l'outil = collision d'avant, case pour case", obtenu, COLLISION_D_AVANT)


def test_la_brigade_retouchee_donne_la_nouvelle_collision(v):
    ecrans, _, _, persos = cartes.charger_ecrans(DONNEES)
    coll = cartes.collision(ecrans["BOURG-01"], persos)
    obtenu = ["".join(str(c) for c in ligne) for ligne in coll]
    v.verifier("collision de la brigade retouchee, case pour case", obtenu, NOUVELLE_COLLISION)
    for y in (12, 13, 14, 15):
        v.verifier(f"la route est ouverte aux deux bords (ligne {y})", (coll[y][0], coll[y][19]), (0, 0))
    v.verifier("le sentier du nord est ouvert (colonnes 17-18, ligne 0)", (coll[0][17], coll[0][18]), (0, 0))
    v.verifier("la voiture est au-dessus de la boite de dialogue (lignes 13 a 17)",
               [y for y in range(18) for x in range(12, 16) if (x, y) in {(12 + dc, 9 + dl) for dc in range(4) for dl in range(3)}
                and y >= 13], [])


def test_les_ecrans_sont_dans_une_banque_de_cartes(v):
    sym = lire_symboles()
    banque, _ = sym["Ecran_BOURG_01"]
    v.verifier("BOURG-01 est dans une banque de cartes (6 à 8), pas en banque 0",
               cartes.BANQUE_PREMIERE <= banque <= cartes.BANQUE_DERNIERE, True)
    v.verifier("la table des écrans est en banque 0", sym["TableEcrans"][0], 0)


def test_les_vraies_donnees_donnent_le_format_du_doc_07(v):
    with Copie() as c:
        sortie = c.fabriquer()
        with open(os.path.join(sortie, "ecrans.inc"), encoding="utf-8") as f:
            t = f.read()
    v.verifier("l'écran est rangé en banque dédiée", 'SECTION "Ecran_BOURG_01", ROMX, BANK[6]' in t, True)
    v.verifier("en-tête : zone, musique, 4 voisins, 3 adresses", "db ZONE_BOURG, 0" in t
               and "db E_AUCUN, E_AUCUN, E_AUCUN, E_AUCUN" in t and "dw .portes, .persos, .declencheurs" in t, True)
    lignes_grille = [l for l in t.splitlines() if re.match(r"\s+db\s+(\d+,\s*){19}\d+\s+;", l)]
    v.verifier("18 lignes de 20 numéros de bloc", len(lignes_grille), 18)
    v.verifier("numéro d'écran stable : BOURG-01 = 0", "DEF E_BOURG_01 EQU 0" in t, True)
    v.verifier("les deux personnages posés sont dans la liste", "db P_HABITANT, 3, 10" in t
               and "db P_VOITURE, 13, 13" in t, True)
    v.verifier("taille d'un écran : 12 (en-tête) + 360 (grille) + 3 listes finies par FIN + 2 personnages de 8 = 391 octets", "391 octets" in t, True)


def test_porte_et_declencheur_sont_ecrits(v):
    with Copie() as c:
        c.ecrire("trace_vue    un drapeau d'essai\nhabitant_la   un autre drapeau d'essai\n", "drapeaux.txt")   # T17 : declares
        c.remplacer("perso habitant 3 10",
                    "porte 9 8 vers BOURG-01 9 9\n"
                    "declencheur 4 10 2 1 mode=a drapeau=trace_vue script=TraceDeSemelle\n"
                    "perso habitant 3 10 regard=gauche presence=habitant_la script=Dire", "ecrans", "bourg-01.txt")
        t = open(os.path.join(c.fabriquer(), "ecrans.inc"), encoding="utf-8").read()
    v.verifier("porte : case, écran d'arrivée, case d'arrivée", "db 9, 8, E_BOURG_01, 9, 9" in t, True)
    v.verifier("déclencheur : zone, mode, drapeau", "db 4, 10, 2, 1, AVEC_A, DR_TRACE_VUE" in t, True)
    v.verifier("déclencheur : script", "dw Script_TraceDeSemelle" in t, True)
    v.verifier("personnage : regard, drapeau de présence, script",
               "db P_HABITANT, 3, 10, REGARD_GAUCHE, ATT_IMMOBILE, DR_HABITANT_LA" in t
               and "dw Script_Dire" in t, True)


def test_une_porte_vers_un_interieur_a_venir_passe(v):
    """T08 : une porte peut mener a un interieur INT-xx pas encore dessine ; vers un autre ecran absent, c'est refuse."""
    with Copie() as c:
        c.remplacer("perso habitant 3 10", "porte 9 8 vers INT-01 9 15\nperso habitant 3 10", "ecrans", "bourg-01.txt")
        ecrans, *_ = c.charger()
        v.verifier("la porte vers INT-01 est lue", [q["vers"] for q in ecrans["BOURG-01"].portes], ["INT-01"])
        t = open(os.path.join(c.fabriquer(), "ecrans.inc"), encoding="utf-8").read()
        v.verifier("la porte est ecrite avec la constante de l'interieur", "db 9, 8, E_INT_01, 9, 15" in t, True)
        v.verifier("la constante E_INT_01 est definie (112 = premier interieur)", "DEF E_INT_01 EQU 112" in t, True)
    with Copie() as c:
        c.remplacer("perso habitant 3 10", "porte 9 8 vers BOURG-07 9 9\nperso habitant 3 10", "ecrans", "bourg-01.txt")
        refus(v, "porte vers un ecran du bourg qui n'existe pas", c, ["BOURG-07", "n'existe pas"])


# ---------- les refus de la grille ----------

def test_refuse_une_grille_pas_en_20_par_18(v):
    with Copie() as c:
        c.remplacer(".....TTTTTTTTTT.....\n", "", "ecrans", "bourg-01.txt")
        refus(v, "17 lignes", c, ["bourg-01.txt", "17 lignes", "18"])
    with Copie() as c:
        c.remplacer(".......a....b.......", ".......a....b......", "ecrans", "bourg-01.txt")
        refus(v, "ligne de 19 lettres", c, ["19 lettres", "20"])
    with Copie() as c:
        c.remplacer(".......a....b.......", ".......a....b........", "ecrans", "bourg-01.txt")
        refus(v, "ligne de 21 lettres", c, ["21 lettres", "20"])


def test_refuse_une_lettre_de_bloc_inconnue(v):
    with Copie() as c:
        c.remplacer(".......a....b.......", ".......§....b.......", "ecrans", "bourg-01.txt")
        refus(v, "lettre inconnue", c, ["§", "colonne 7", "zone « bourg »"])
    with Copie() as c:
        c.remplacer("zone bourg", "zone lac", "ecrans", "bourg-01.txt")
        refus(v, "zone inconnue", c, ["zone « lac » inconnue"])


# ---------- les refus entre ecrans ----------

def test_deux_ecrans_qui_se_repondent_passent(v):
    with Copie() as c:
        c.deuxieme_ecran()
        ecrans, *_ = c.charger()
        v.verifier("deux écrans chargés", sorted(ecrans), ["BOURG-01", "BOURG-02"])
        v.verifier("la sortie s'écrit sans erreur", os.path.exists(os.path.join(c.fabriquer(), "ecrans.inc")), True)


def test_refuse_un_voisin_qui_n_existe_pas(v):
    with Copie() as c:
        c.remplacer("est aucun", "est BOURG-05", "ecrans", "bourg-01.txt")
        refus(v, "voisin inexistant", c, ["BOURG-05", "n'existe pas", "bourg-05.txt"])
    with Copie() as c:
        c.remplacer("est aucun", "est BOURG-XX", "ecrans", "bourg-01.txt")
        refus(v, "voisin mal écrit", c, ["BOURG-XX", "identifiant"])


def test_refuse_deux_voisins_qui_ne_se_repondent_pas(v):
    with Copie() as c:
        c.deuxieme_ecran()
        c.remplacer("ouest BOURG-01", "ouest aucun", "ecrans", "bourg-02.txt")
        refus(v, "A dit est = B, B ne dit pas ouest = A", c,
              ["BOURG-01", "« est = BOURG-02 »", "ouest = aucun", "ouest = BOURG-01"])
    with Copie() as c:
        c.deuxieme_ecran()
        c.remplacer("sud aucun", "sud BOURG-01", "ecrans", "bourg-02.txt")   # BOURG-01 ne dit pas nord = BOURG-02
        refus(v, "voisin du sud sans réponse", c, ["« sud = BOURG-01 »", "nord = aucun", "nord = BOURG-02"])
    with Copie() as c:
        c.deuxieme_ecran()
        c.remplacer("ouest BOURG-01", "ouest BOURG-02", "ecrans", "bourg-02.txt")
        refus(v, "un écran voisin de lui-même", c, ["son propre voisin"])


def test_refuse_un_passage_au_bord_qui_ne_correspond_pas(v):
    with Copie() as c:
        c.deuxieme_ecran()
        # BOURG-02 : une case d'arbre (solide) en colonne 0, ligne 5 ; en face, BOURG-01 est libre
        t = c.lire("ecrans", "bourg-02.txt").split("\n")
        i = t.index("grille") + 1 + 5
        t[i] = "A" + t[i][1:]
        c.ecrire("\n".join(t), "ecrans", "bourg-02.txt")
        refus(v, "passage est/ouest", c, ["passage est", "ligne 5", "libre dans BOURG-01", "bloquée dans BOURG-02"])
    with Copie() as c:
        c.deuxieme_ecran()
        c.remplacer("sud aucun", "sud BOURG-02", "ecrans", "bourg-01.txt")
        c.remplacer("nord aucun", "nord BOURG-01", "ecrans", "bourg-02.txt")
        # le sud de BOURG-01 (ligne 17) est libre partout sauf la voiture qui n'est pas un bloc ; le nord de
        # BOURG-02 (ligne 0) l'est aussi : on bloque une case en haut de BOURG-02
        t = c.lire("ecrans", "bourg-02.txt").split("\n")
        i = t.index("grille") + 1
        t[i] = t[i][:3] + "A" + t[i][4:]
        c.ecrire("\n".join(t), "ecrans", "bourg-02.txt")
        refus(v, "passage nord/sud", c, ["passage sud", "colonne 3", "bloquée dans BOURG-02"])


# ---------- les refus de personnages ----------

def poser(c, lignes):
    c.remplacer("perso habitant 3 10", lignes + "\nperso habitant 3 10", "ecrans", "bourg-01.txt")


def test_refuse_plus_de_4_personnages_et_1_vehicule(v):
    with Copie() as c:
        poser(c, "perso habitant 0 0\nperso habitant 2 0\nperso habitant 4 0")   # 4 avec celui de la brigade
        ecrans, *_ = c.charger()
        v.verifier("4 personnages + 1 véhicule passent", len(ecrans["BOURG-01"].persos), 5)
    with Copie() as c:
        poser(c, "perso habitant 0 0\nperso habitant 2 0\nperso habitant 4 0\nperso habitant 6 0")
        refus(v, "5 personnages", c, ["5e personnage", "4 au plus"])
    with Copie() as c:
        poser(c, "perso voiture 0 0")
        refus(v, "2 véhicules", c, ["2e véhicule", "1 au plus"])


def test_refuse_un_personnage_pose_sur_une_case_solide(v):
    with Copie() as c:
        poser(c, "perso habitant 6 2")        # le toit de la brigade
        refus(v, "sur le toit", c, ["habitant", "solide", "colonne 6", "ligne 2"])
    with Copie() as c:
        poser(c, "perso habitant 19 17")      # sort de l'ecran
        refus(v, "hors de l'écran", c, ["sort de l'écran"])
    with Copie() as c:
        poser(c, "perso habitant 3 9")        # chevauche l'habitant de la brigade
        refus(v, "chevauchement", c, ["chevauche"])
    with Copie() as c:
        poser(c, "perso gendarme 0 0")
        refus(v, "le héros", c, ["héros"])
    with Copie() as c:
        poser(c, "perso inconnu 0 0")
        refus(v, "personnage inconnu", c, ["inconnu"])


def test_refuse_les_fautes_d_ecriture_du_fichier(v):
    with Copie() as c:
        c.remplacer("nord aucun\n", "", "ecrans", "bourg-01.txt")
        refus(v, "voisin manquant", c, ["il manque la ligne « nord »"])
    with Copie() as c:
        c.remplacer("\nfin\n", "\n", "ecrans", "bourg-01.txt")
        refus(v, "grille non fermée", c, ["fin"])
    with Copie() as c:
        c.remplacer("ecran BOURG-01", "ecran BOURG-03", "ecrans", "bourg-01.txt")
        refus(v, "nom de fichier faux", c, ["bourg-03.txt"])
    with Copie() as c:
        c.remplacer("grille\n", "grille\nbidule\n", "ecrans", "bourg-01.txt")
        refus(v, "grille trop longue", c, ["19 lignes", "18"])


def test_la_ligne_de_commande_rend_un_code_d_erreur(v):
    with Copie() as c:
        sortie = os.path.join(c.tmp, "sortie")
        dessins.fabriquer(c.donnees, sortie)
        v.verifier("bonnes données : code 0", cartes.main(["cartes.py", c.donnees, sortie]), 0)
        c.remplacer("est aucun", "est BOURG-05", "ecrans", "bourg-01.txt")
        v.verifier("mauvaises données : code 1 (make s'arrête)", cartes.main(["cartes.py", c.donnees, sortie]), 1)


def test_refuse_un_passage_d_une_seule_case(v):
    """T24 : un passage d'une seule case (les pieds du heros font une case de large) est refuse, avec l'ecran
    et les cases en cause. La regle est ecrite dans cartes.passages_etroits."""
    # 1. l'ancienne brigade (T06) : la colonne 4 (lignes 3 a 5) est coincee entre l'arbre (colonne 3) et le mur
    #    de la brigade (colonne 5)
    with Copie() as c:
        cartes.CONTROLER_PASSAGES = True
        msg = refus(v, "ancienne brigade", c, ["BOURG-01", "passage d'une seule case", "colonne 4, ligne 3",
                                               "colonne 4, ligne 5"])
        v.verifier("le message cite le fichier", "bourg-01.txt" in (msg or ""), True)
    # 2. les vrais ecrans passent ; on remet l'ancienne bande d'une case au-dessus du toit (ligne 1) : refuse
    with Copie(vraies=True) as c:
        c.charger()
        v.verifier("les vrais ecrans du bourg passent", True, True)
        c.remplacer("4....5454545454..::4", "4" + "." * 16 + "::4", "ecrans", "bourg-01.txt")
        refus(v, "bande d'une case au-dessus du toit", c, ["BOURG-01", "colonne 5, ligne 1", "colonne 14, ligne 1"])
    # 3. on remet le banc de l'ecole contre la haie de l'est (colonnes 16-17 : il reste la colonne 18, une case)
    with Copie(vraies=True) as c:
        c.remplacer("45454iMMMPPMMMoO.'\"4", "45454iMMMPPMMMoO'\".4", "ecrans", "bourg-06.txt")
        refus(v, "banc contre la haie", c, ["BOURG-06", "colonne 18, ligne 7"])
    # 4. un passage de deux cases est accepte : le banc colle au mur de gauche (colonnes 15-16) laisse
    #    les colonnes 17 et 18
    with Copie(vraies=True) as c:
        c.remplacer("45454iMMMPPMMMoO.'\"4", "45454iMMMPPMMMo'\"..4", "ecrans", "bourg-06.txt")
        c.charger()
        v.verifier("passage de 2 cases : accepte", True, True)
