"""T30 et T31 : le heros variable (quatre jeux de dessins) ; la case `bas` et le bouton A du chien.

T30, ce que le test regarde :
  - les quatre heros (gendarme, eleve, educatrice, Rouxy) ont chacun leurs dessins, 4 directions et 3 images ;
  - les trois etages de tuiles de personnages (base, heros, jeu de l'ecran) se suivent sans se recouvrir
    et tiennent dans les 64 tuiles de la memoire video ;
  - les tables de heros de la cartouche suivent les numeros HEROS_ (dessins et numero de personnage) ;
  - HerosPoser charge en memoire video les dessins du heros demande, et eux seuls ;
  - chaque heros marche dans les 4 directions, et les morceaux poses a l'ecran sont bien SES poses.

T31, ce que le test regarde :

Ce que le test regarde, dans l'emulateur avec les vraies touches :
  - sous la grille de BOURG-06 (colonne 8, ligne 13) un bloc `bas` : le gendarme, l'eleve et l'educatrice butent
    dessus, Rouxy passe ; les blocs solides voisins arretent Rouxy aussi ;
  - A devant une personne : un humain lance le script comme avant (ACTION_AUCUNE) ; Rouxy choisit « caresser »
    (gueule vide) ou « donner » (gueule pleine) ; A devant rien : « flairer » ou « poser », et rien ne demarre ;
  - la table de A pour Rouxy est celle du doc 23 (partie 2.4), lue dans la cartouche ;
  - l'outil : un bloc `bas` sans passage (cul-de-sac) ou sous un personnage est refuse, avec l'ecran et la case.
Les numeros (heros, actions, etats) sont lus a la source, jamais recopies.
"""
import atexit
import os
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes, lire_symboles
from test_cartes import Copie, refus
from test_dessins import Copie as CopieDessins, refus as refus_dessins
from test_ecran import appeler, lire
from test_transition import poser

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402

_H = lire_constantes(os.path.join(RACINE, "src", "heros.asm"), r"(?:HEROS|CIBLE|ACTION)_[A-Z]+")
_E = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
_D = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_[A-Z]+")
_T = lire_constantes(os.path.join(RACINE, "build", "donnees", "persos.inc"), r"HEROS_[A-Z_]+")
_P = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"P_[A-Z]+")
DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")

# le fichier de dessins de chaque heros, dans l'ordre des numeros HEROS_ (lus a la source, jamais recopies)
DESSINS = [("HEROS_GENDARME", "gendarme"), ("HEROS_ELEVE", "eleve"),
           ("HEROS_EDUCATRICE", "educatrice"), ("HEROS_ROUXY", "rouxy")]
DEFAUT = dessins.TYPES
ROUXY = _H["HEROS_ROUXY"]
HUMAINS = [_H["HEROS_GENDARME"], _H["HEROS_ELEVE"], _H["HEROS_EDUCATRICE"]]
TOUS = HUMAINS + [ROUXY]

# la case `bas` de BOURG-06 et la place d'ou on l'aborde par le haut : les pieds (x + 4 a x + 11, y + 8 a y + 15)
# couvrent la seule colonne 8 (x = 60) ; y = 80 : pieds dans la ligne 12, juste au-dessus de la ligne 13
COL_BAS, LIGNE_BAS = 8, 13
X_BAS, Y_AU_DESSUS = 8 * COL_BAS - 4, 8 * (LIGNE_BAS - 1) - 8


def ecrire(jeu, nom, valeur):
    jeu.pb.memory[jeu.adresse(nom)] = valeur


def aller_a(jeu, ident, ecrans):
    """Charge l'ecran `ident` (sans l'afficher : la collision et les personnages suffisent) et pose le heros."""
    res = appeler(jeu, "ChargerEcran", A=ecrans[ident].numero)
    assert not res["carry"], f"{ident} ne se charge pas"


# 25 nov. 2026 : Timothee est le seul heros jouable, les passages reserves a Rouxy sont MURES dans les vraies donnees (les trois
# blocs de donnees/tuiles/bourg.txt sont `solide`). Le CODE `bas` du moteur reste, et ces tests de mecanique aussi : ils jouent sur
# une COPIE jetable du jeu ou les trois blocs sont remis en `bas` (la grille de BOURG-06, colonne 8, ligne 13, etait l'un d'eux).
BLOCS_MURES = [("trou_haie        59  0  ", "solide", "bas"), ("dessous_banc     60  2  ", "solide", "bas"),
               ("dessous_barriere 61  2  ", "solide", "bas")]
_ESSAI_BAS = {}


def remettre_bas(texte):
    """Le texte de donnees/tuiles/bourg.txt avec les trois blocs murés remis en `bas`."""
    for debut, mur, bas in BLOCS_MURES:
        assert debut + mur in texte, f"le test attendait « {debut}{mur} » dans donnees/tuiles/bourg.txt"
        texte = texte.replace(debut + mur, debut + bas, 1)
    return texte


def jeu_avec_passages_bas():
    """(rom, sym) d'une copie du jeu ou les trois blocs sont `bas` : copie de l'arbre (sans build/), `make`, une seule fois."""
    if "essai" in _ESSAI_BAS:
        return _ESSAI_BAS["essai"]
    tmp = tempfile.mkdtemp(prefix="t31-bas-")
    atexit.register(shutil.rmtree, tmp, True)
    arbre = os.path.join(tmp, "jeu")
    shutil.copytree(RACINE, arbre, ignore=shutil.ignore_patterns("build", ".git", "*.gbc", "__pycache__", "captures"))
    chemin = os.path.join(arbre, "donnees", "tuiles", "bourg.txt")
    with open(chemin, encoding="utf-8") as f:
        texte = f.read()
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(remettre_bas(texte))
    r = subprocess.run(["make", "-C", arbre], capture_output=True, text=True)
    assert r.returncode == 0, f"make de la copie avec passages bas : {r.stderr.strip()[-400:]}"
    _ESSAI_BAS["essai"] = (os.path.join(arbre, "gendarme.gbc"), os.path.join(arbre, "build", "gendarme.sym"))
    return _ESSAI_BAS["essai"]


def test_les_passages_bas_sont_mures_dans_les_vraies_donnees(v):
    """Les trois blocs murés sont `solide` (donnees/tuiles/bourg.txt) : plus aucune case `bas` dans le jeu, et Rouxy bute
    comme un humain sur la grille de BOURG-06 et sur le trou de la haie de BOURG-16."""
    ecrans, _, _, persos = cartes.charger_ecrans(DONNEES)
    types = {}
    for e in ecrans.values():
        for rang in e.blocs:
            for b in rang:
                types.setdefault(b.nom, set()).add(b.collision)
    for nom in ("trou_haie", "dessous_banc", "dessous_barriere"):
        v.verifier(f"le bloc {nom} est `solide`", types.get(nom, {"absent"}), {"solide"})
    v.verifier("aucune case `bas` dans les ecrans du jeu", sorted(n for n, t in types.items() if "bas" in t), [])
    for ident, (col, lig) in (("BOURG-06", (COL_BAS, LIGNE_BAS)), ("BOURG-16", (12, 4))):
        v.verifier(f"{ident} : la case ({col}, {lig}) est pleine pour tout le monde",
                   cartes.collision(ecrans[ident], persos)[lig][col], 1)
    for heros in (HUMAINS[1], ROUXY):          # l'eleve, et Rouxy (qui ne joue plus mais dont le code reste)
        jeu = Jeu()
        jeu.attendre(180)
        aller_a(jeu, "BOURG-06", ecrans)
        ecrire(jeu, "wHerosJoue", heros)
        poser(jeu, X_BAS, Y_AU_DESSUS)
        jeu.tenir("down", 24)
        v.verifier(f"heros {heros} bute sur la grille de BOURG-06 (murée)", jeu.position(), (X_BAS, Y_AU_DESSUS))
        jeu.fin()


def test_la_case_bas_laisse_passer_rouxy_seul(v):
    rom, sym = jeu_avec_passages_bas()
    with Copie(vraies=True) as c:                    # les donnees, avec les trois blocs remis en `bas`
        c.ecrire(remettre_bas(c.lire("tuiles", "bourg.txt")), "tuiles", "bourg.txt")
        ecrans, _, _, persos = cartes.charger_ecrans(c.donnees)
        pleine = cartes.collision(ecrans["BOURG-06"], persos)[LIGNE_BAS][COL_BAS]
    v.verifier("le type `bas` est le cinquieme", DEFAUT["bas"], 4)
    v.verifier("l'outil la compte pleine pour un humain", pleine, 1)
    for heros in TOUS:
        jeu = Jeu(rom=rom, sym=sym)
        jeu.attendre(180)
        aller_a(jeu, "BOURG-06", ecrans)
        v.verifier(f"heros {heros} : la case bas est dans la carte de collision",
                   lire(jeu, "wCollision", 360)[LIGNE_BAS * 20 + COL_BAS], DEFAUT["bas"])
        ecrire(jeu, "wHerosJoue", heros)
        poser(jeu, X_BAS, Y_AU_DESSUS)
        jeu.tenir("down", 24)
        x, y = jeu.position()
        if heros == ROUXY:
            v.verifier("Rouxy traverse la case bas (pieds sous la grille)", (x, y > Y_AU_DESSUS + 16), (X_BAS, True))
        else:
            v.verifier(f"heros {heros} bute sur la case bas", (x, y), (X_BAS, Y_AU_DESSUS))
        # a gauche de la case bas, la grille est un bloc solide : Rouxy ne la traverse pas
        poser(jeu, X_BAS - 8, Y_AU_DESSUS)
        jeu.tenir("down", 24)
        v.verifier(f"heros {heros} bute sur la grille pleine voisine", jeu.position(), (X_BAS - 8, Y_AU_DESSUS))
        jeu.fin()


def devant_l_habitant(jeu):
    """BOURG-01 : on marche comme dans test_marche jusqu'a l'habitant, le regard vers lui."""
    jeu.attendre(180)
    jeu.fermer_les_portes()
    jeu.pb.memory[jeu.adresse("wVoisinNord")] = 0xFF
    jeu.pb.memory[jeu.adresse("wVoisinEst")] = 0xFF
    jeu.tenir("up", 60)
    jeu.tenir("down", 10)
    jeu.tenir("left", 200)
    assert jeu.position() == (36, 74), f"le heros n'est pas contre l'habitant : {jeu.position()}"


def appuyer_sur_a(jeu):
    jeu.pb.button_press("a")
    jeu.attendre(2)
    jeu.pb.button_release("a")
    jeu.attendre(2)


def test_a_devant_une_personne_selon_le_heros(v):
    for heros, gueule, action in [(HUMAINS[0], 0, "ACTION_AUCUNE"), (HUMAINS[1], 0, "ACTION_AUCUNE"),
                                  (HUMAINS[2], 0, "ACTION_AUCUNE"), (ROUXY, 0, "ACTION_CARESSER"),
                                  (ROUXY, 1, "ACTION_DONNER")]:
        jeu = Jeu()
        devant_l_habitant(jeu)
        ecrire(jeu, "wHerosJoue", heros)
        ecrire(jeu, "wHerosGueule", gueule)
        jeu.attendre(2)
        v.verifier(f"heros {heros}, gueule {gueule} : l'action choisie devant la personne",
                   jeu.lire("wHerosAction"), _H[action])
        appuyer_sur_a(jeu)
        v.verifier(f"heros {heros}, gueule {gueule} : la personne repond (son script demarre)",
                   jeu.lire("hEtat"), _E["ETAT_SCRIPT"])
        jeu.fin()


def test_a_devant_rien_selon_la_gueule(v):
    for gueule, action in [(0, "ACTION_FLAIRER"), (1, "ACTION_POSER")]:
        jeu = Jeu()
        jeu.attendre(180)
        jeu.fermer_les_portes()
        poser(jeu, 100, 100)                      # la route, loin de tout habitant
        ecrire(jeu, "wHerosJoue", ROUXY)
        ecrire(jeu, "wHerosGueule", gueule)
        jeu.attendre(2)
        v.verifier(f"Rouxy, gueule {gueule}, devant rien : {action}", jeu.lire("wHerosAction"), _H[action])
        appuyer_sur_a(jeu)
        v.verifier("rien ne demarre (pas d'effet avant les tickets suivants)", jeu.lire("hEtat"), _E["ETAT_EXPLORATION"])
        jeu.fin()
    jeu = Jeu()
    jeu.attendre(180)
    poser(jeu, 100, 100)
    jeu.attendre(2)
    v.verifier("un humain devant rien : ACTION_AUCUNE", jeu.lire("wHerosAction"), _H["ACTION_AUCUNE"])
    jeu.fin()


def test_la_table_de_a_pour_rouxy_est_celle_du_doc_23(v):
    """Doc 23, partie 2.4 : [cible][gueule vide, gueule pleine]. Lue dans la cartouche, pas dans le code."""
    sym = lire_symboles()
    banque, adresse = sym["TableActionsRouxy"]
    v.verifier("la table est en banque 0", banque, 0)
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        f.seek(adresse)
        octets = list(f.read(2 * _H["CIBLE_NB"]))
    A, C = (lambda n: _H["ACTION_" + n]), (lambda n: _H["CIBLE_" + n])
    attendu = {C("PERSONNE"): (A("CARESSER"), A("DONNER")),     # personne, gueule vide / pleine
               C("ANIMAL"): (A("ABOYER"), A("ABOYER")),         # un animal : aboyer doucement
               C("PORTE"): (A("ABOYER"), A("ABOYER")),          # une porte fermee : aboyer doucement
               C("OBJET"): (A("PRENDRE"), A("PRENDRE")),        # un objet : le prendre (un 2e pose le 1er)
               C("ODEUR"): (A("RENIFLER"), A("RENIFLER")),      # une source d'odeur : renifler
               C("TERRE"): (A("CREUSER"), A("CREUSER")),        # de la terre meuble : creuser
               C("RIEN"): (A("FLAIRER"), A("POSER"))}           # rien : flairer, ou poser si la gueule est pleine
    obtenu = {c: (octets[2 * c], octets[2 * c + 1]) for c in range(_H["CIBLE_NB"])}
    v.verifier("les 7 cibles, gueule vide et pleine", obtenu, attendu)
    v.verifier("aucune action hors de la liste", all(o < _H["ACTION_NB"] for o in octets), True)


def test_l_outil_refuse_une_case_bas_sans_passage(v):
    """Une case `bas` doit se traverser (case libre de chaque cote sur un axe) et ne porte aucun personnage."""
    with Copie(vraies=True) as c:
        c.ecrire(remettre_bas(c.lire("tuiles", "bourg.txt")), "tuiles", "bourg.txt")
        c.charger()
        v.verifier("la case bas de BOURG-06 (blocs remis en `bas`) est acceptee", True, True)
    # cul-de-sac : on bouche la case sous la case bas (colonne 8, ligne 14), il ne reste que le haut
    with Copie(vraies=True) as c:
        c.ecrire(remettre_bas(c.lire("tuiles", "bourg.txt")), "tuiles", "bourg.txt")
        c.remplacer("5.()cBB..BBB.().b::5", "5.()cBB.BBBB.().b::5", "ecrans", "bourg-06.txt")
        msg = refus(v, "case bas sans passage", c, ["BOURG-06", "case « bas » sans passage",
                                                    f"colonne {COL_BAS}, ligne {LIGNE_BAS}"])
        v.verifier("le message cite le fichier", "bourg-06.txt" in (msg or ""), True)
    # un habitant pose sur la case bas : refuse comme sur une case solide
    with Copie(vraies=True) as c:
        c.ecrire(remettre_bas(c.lire("tuiles", "bourg.txt")), "tuiles", "bourg.txt")
        t = c.lire("ecrans", "bourg-06.txt")
        c.ecrire(t.replace("\nfin\n", "\nfin\n", 1) + f"\nperso habitant {COL_BAS} {LIGNE_BAS}\n", "ecrans", "bourg-06.txt")
        refus(v, "personnage sur une case bas", c, ["bourg-06.txt", "case bas", "colonne 8, ligne 13"])


# ============================================================
#  T30 : les quatre jeux de dessins
# ============================================================

def octets_du_heros(pe, nom):
    """Les octets que ChargerTuilesHeros doit mettre en memoire video : 16 par tuile, deux plans de bits."""
    out = []
    for motif in pe.heros[nom]:
        for ligne in motif:
            out += [sum(((int(c) >> 0) & 1) << (7 - i) for i, c in enumerate(ligne)),
                    sum(((int(c) >> 1) & 1) << (7 - i) for i, c in enumerate(ligne))]
    return out


def lire_video(jeu, debut, n):
    return [jeu.pb.memory[debut + k] for k in range(n)]


def test_les_quatre_heros_ont_leur_jeu_de_dessins(v):
    """L'outil : quatre planches de heros, 4 directions x 3 images, et trois etages de tuiles qui tiennent."""
    _, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}
    v.verifier("quatre heros declares « heros oui »", sorted(pe.heros), sorted(n for _, n in DESSINS))
    attendu = sorted((d, i) for d in dessins.DIRECTIONS for i in range(3))
    for _, nom in DESSINS:
        p = par_nom[nom]
        v.verifier(f"{nom} : 4 directions x 3 images", sorted(p.poses), attendu)
        v.verifier(f"{nom} : ses tuiles sont hors de la base", (p.heros, p.jeu), (True, "base"))
        v.verifier(f"{nom} : ses poses pointent dans la plage des heros",
                   all(pe.heros_tuile <= t < pe.jeux_tuile for pose in p.poses.values() for t, _ in pose), True)
    gros = max(len(m) for m in pe.heros.values())
    v.verifier("les heros commencent juste apres la base", pe.heros_tuile, 192 + len(pe.tuiles))
    v.verifier("les jeux d'ecran commencent apres la place des heros", pe.jeux_tuile, pe.heros_tuile + gros)
    v.verifier("les trois etages tiennent dans les 64 tuiles de personnages",
               pe.jeux_tuile + max(len(m) for m in pe.jeux.values()) <= 256, True)
    v.verifier("persos.inc dit la meme chose que l'outil",
               (_T["HEROS_TUILE"], _T["HEROS_NB_TUILES_MAX"]), (pe.heros_tuile, gros))


def test_l_outil_refuse_un_heros_mal_declare(v):
    with CopieDessins() as c:
        c.remplacer("\nheros oui\n", "\nheros oui\njeu place\n", "persos", "eleve.txt")
        refus_dessins(v, "heros dans un jeu d'ecran", c, ["heros oui", "jeu place", "eleve.txt"])
    with CopieDessins() as c:
        c.remplacer("\nheros oui\n", "\nheros peut-etre\n", "persos", "rouxy.txt")
        refus_dessins(v, "heros mal ecrit", c, ["heros", "oui"])
    with CopieDessins() as c:   # un heros sans poses ne pourrait ni se tourner ni marcher
        t = c.lire("persos", "educatrice.txt")
        c.ecrire("\n".join(l for l in t.split("\n") if not l.startswith("pose ")), "persos", "educatrice.txt")
        refus_dessins(v, "heros sans poses", c, ["educatrice.txt", "pose"])


def test_les_tables_de_heros_suivent_les_numeros(v):
    """Les deux tables de la cartouche, lues dans le fichier .gbc : dessins et numero de personnage."""
    _, _, pe = dessins.charger_tout(DONNEES)
    sym = lire_symboles()
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        for nom_table, banque_attendue in (("TableTuilesHeros", 0), ("TableHerosPerso", 0)):
            v.verifier(f"{nom_table} est en banque 0", sym[nom_table][0], banque_attendue)
        f.seek(sym["TableTuilesHeros"][1])
        tuiles = list(f.read(4 * _H["HEROS_NB"]))
        f.seek(sym["TableHerosPerso"][1])
        persos = list(f.read(_H["HEROS_NB"]))
    for const, nom in DESSINS:
        n = _H[const]
        v.verifier(f"{const} : la table pointe sur les dessins de « {nom} »",
                   tuiles[4 * n] | (tuiles[4 * n + 1] << 8), sym[f"Tuiles_Heros_{nom}"][1])
        v.verifier(f"{const} : la taille = ses {len(pe.heros[nom])} tuiles",
                   tuiles[4 * n + 2] | (tuiles[4 * n + 3] << 8), 16 * len(pe.heros[nom]))
        v.verifier(f"{const} : le personnage dessine est « {nom} »", persos[n], _P["P_" + nom.upper()])


def test_les_tuiles_chargees_sont_celles_du_heros_joue(v):
    """HerosPoser met en memoire video les dessins du heros demande, et ne touche a rien d'autre."""
    _, _, pe = dessins.charger_tout(DONNEES)
    debut = 0x8000 + 16 * _T["HEROS_TUILE"]
    place = 16 * _T["HEROS_NB_TUILES_MAX"]
    jeu = Jeu()
    jeu.attendre(180)
    base_avant = lire_video(jeu, 0x8000 + 16 * 192, 16 * (_T["HEROS_TUILE"] - 192))
    ecran_avant = lire_video(jeu, 0x8000, 16 * 192)
    v.verifier("au demarrage, c'est le gendarme qui est joue", jeu.lire("wHerosJoue"), _H["HEROS_GENDARME"])
    for const, nom in [("HEROS_GENDARME", "gendarme")] + DESSINS:
        if const != "HEROS_GENDARME" or nom != "gendarme" or jeu.lire("wHerosJoue") != _H[const]:
            appeler(jeu, "HerosPoser", A=_H[const])
        attendu = octets_du_heros(pe, nom)
        v.verifier(f"{nom} : wHerosJoue", jeu.lire("wHerosJoue"), _H[const])
        v.verifier(f"{nom} : ses dessins sont a la tuile {_T['HEROS_TUILE']}",
                   lire_video(jeu, debut, len(attendu)), attendu)
        v.verifier(f"{nom} : rien n'est ecrit au-dela de ses tuiles",
                   len(attendu) <= place, True)
    v.verifier("les tuiles de la base n'ont pas bouge", lire_video(jeu, 0x8000 + 16 * 192, len(base_avant)), base_avant)
    v.verifier("les tuiles de la zone n'ont pas bouge", lire_video(jeu, 0x8000, len(ecran_avant)), ecran_avant)
    appeler(jeu, "HerosPoser", A=_H["HEROS_NB"] + 7)
    v.verifier("un numero inconnu rend le gendarme (jamais de dessins au hasard)",
               jeu.lire("wHerosJoue"), _H["HEROS_GENDARME"])
    v.verifier("le jeu tourne encore apres les changements", jeu.lire("hEtat"), _E["ETAT_EXPLORATION"])
    jeu.attendre(10)
    v.verifier("l'ecran est rallume comme avant", jeu.pb.memory[0xFF40] & 0x80, 0x80)
    jeu.fin()


def test_chaque_heros_marche_dans_les_quatre_directions(v):
    """Les 4 directions pour les 4 heros : le regard suit la croix, le heros avance, et les morceaux
    poses dans la table fantome sont ceux de SA pose (lus dans l'outil, jamais recopies)."""
    _, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}
    touches = [("down", "DIR_BAS"), ("up", "DIR_HAUT"), ("left", "DIR_GAUCHE"), ("right", "DIR_DROITE")]
    for const, nom in DESSINS:
        jeu = Jeu()
        jeu.attendre(180)
        jeu.fermer_les_portes()
        appeler(jeu, "HerosPoser", A=_H[const])
        for touche, dir_nom in touches:
            poser(jeu, 72, 96)                    # la route devant la brigade : de la place dans les 4 sens
            jeu.attendre(2)
            depart = jeu.position()
            # on regarde PENDANT que la touche est tenue : des qu'on la lache, le heros reprend sa pose immobile
            jeu.pb.button_press(touche)
            jeu.attendre(16)
            arrivee, direction, image = jeu.position(), jeu.lire("hDirection"), jeu.lire("hImage")
            morceaux = [(jeu.pb.memory[jeu.adresse("wOAM") + 4 * k + 2],
                         jeu.pb.memory[jeu.adresse("wOAM") + 4 * k + 3]) for k in range(4)]
            jeu.pb.button_release(touche)
            jeu.attendre(2)
            v.verifier(f"{nom} : {touche} : il regarde {dir_nom[4:].lower()}", direction, _D[dir_nom])
            v.verifier(f"{nom} : {touche} : il a avance", arrivee != depart, True)
            v.verifier(f"{nom} : {touche} : il est en train de marcher (image 1 ou 2)", image in (1, 2), True)
            pose = par_nom[nom].poses[(dessins.DIRECTIONS[_D[dir_nom]], image)]
            v.verifier(f"{nom} : {touche} : les 4 morceaux poses sont ceux de sa pose", morceaux, pose)
            v.verifier(f"{nom} : {touche} : ses tuiles sont celles du heros joue",
                       all(pe.heros_tuile <= tuile < pe.jeux_tuile for tuile, _ in morceaux), True)
        jeu.fin()


def test_capture_des_quatre_heros(v):
    """Une capture de chaque heros, debout devant la brigade, pour les regarder (ticket T30)."""
    os.makedirs(CAPTURES, exist_ok=True)
    for const, nom in DESSINS:
        jeu = Jeu()
        jeu.attendre(180)
        jeu.fermer_les_portes()
        appeler(jeu, "HerosPoser", A=_H[const])
        poser(jeu, 72, 96)
        jeu.tenir("down", 4)
        jeu.attendre(4)
        chemin = jeu.photo(f"T30-{nom}")
        shutil.copy(chemin, os.path.join(CAPTURES, f"T30-{nom}.png"))
        v.verifier(f"capture de {nom}", os.path.exists(os.path.join(CAPTURES, f"T30-{nom}.png")), True)
        jeu.fin()
