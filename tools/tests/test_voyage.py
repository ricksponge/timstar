"""T54 : le voyage rapide.

Le jeu : src/voyage.asm (VoyageOuvrir, VoyageLieuConnu, VoyageNoterLieu, TablePointsVoyage).
On ouvre la liste comme les futurs appelants le feront (T41, la voiture) : le test fait « appeler » VoyageOuvrir au
debut d'un tour de boucle, puis joue avec les vraies touches pendant que la routine tient la main. Il regarde :
  - seuls les points DECOUVERTS sont proposes (un point inconnu n'apparait pas, meme s'il est dans la table) ;
  - le voyage est propre a chaque personnage (le gendarme et l'eleve n'ont pas les memes lignes) ;
  - le trajet arrive a la bonne case : le bon ecran, les pieds sur la case de la table, une case libre ;
  - B annule : rien ne bouge, l'ecran d'exploration revient identique, le heros n'a pas change de place ;
  - une liste vide ne laisse rien faire d'autre que revenir (A ne fait rien) ;
  - pas d'ouverture pendant un dialogue (rien ne se dessine, rien ne change) ;
  - la sauvegarde des lieux : le bit n = l'ecran n, lu et ecrit par VoyageLieuConnu / VoyageNoterLieu.
Aucun numero du jeu n'est recopie ici : etats, heros, ecrans, touches, constantes du voyage sont lus a la source.
"""
import os
import shutil
import sys

from outils import RACINE, ROM, Jeu, lire_constantes, lire_symboles, SYM
from test_ecran import appeler

SRC = os.path.join(RACINE, "src")
_E = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+|TOUCHE_[A-Z]+")
_V = lire_constantes(os.path.join(SRC, "voyage.asm"), r"VOY_[A-Z_]+|VP_[A-Z]+")
_H = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
_S = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVC_LIEUX")
_L = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"E_BOURG_[0-9]+|E_MOU_[0-9]+|E_AUCUN")
_T = lire_constantes(os.path.join(SRC, "transition.asm"), r"COTE_PORTE")
CAPTURES = os.path.join(RACINE, "docs", "captures")
SYMBOLES = lire_symboles(SYM)

BRIGADE, RUE, ECOLE = _L["E_BOURG_01"], _L["E_BOURG_02"], _L["E_BOURG_06"]
PAPA, MAMAN, COLLEGE, STATION, PARC = (_L[n] for n in ("E_MOU_01", "E_MOU_02", "E_MOU_05", "E_BOURG_12", "E_BOURG_13"))
GENDARME, ELEVE, EDUCATRICE, ROUXY = (_H[n] for n in ("HEROS_GENDARME", "HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY"))
EXPLORATION, TRANSITION, DIALOGUE = _E["ETAT_EXPLORATION"], _E["ETAT_TRANSITION"], _E["ETAT_DIALOGUE"]
LIMITE = 300     # images : un fondu, un chargement, un fondu ; tout est fini bien avant


def ecrire(jeu, nom, valeur, decalage=0):
    jeu.pb.memory[jeu.adresse(nom) + decalage] = valeur


def lieux(jeu, *ecrans):
    """Remplace les lieux decouverts de la sauvegarde commune par ceux-la (le bit n = l'ecran n)."""
    for i in range(16):
        ecrire(jeu, "wSauveCommun", 0, _S["SVC_LIEUX"] + i)
    for n in ecrans:
        ecrire(jeu, "wSauveCommun", jeu.pb.memory[jeu.adresse("wSauveCommun") + _S["SVC_LIEUX"] + n // 8] | (1 << (n % 8)),
               _S["SVC_LIEUX"] + n // 8)


def partie(heros, *connus):
    """Une partie en exploration, a la brigade, avec ce heros et ces lieux decouverts."""
    jeu = Jeu()
    jeu.attendre(300)
    assert jeu.lire("hEtat") == EXPLORATION, "le jeu devrait etre en exploration"
    appeler(jeu, "HerosPoser", A=heros)
    lieux(jeu, *connus)
    jeu.attendre(5)
    return jeu


class Voyage:
    """VoyageOuvrir lancee au debut d'un tour de boucle ; elle garde la main jusqu'a son retour."""

    def __init__(self, jeu):
        self.jeu = jeu
        self.phase = 0
        self.carry = None
        self.point = jeu.adresse("EtatCourant")
        pb = jeu.pb
        r = pb.register_file

        def au_point(_):
            if self.phase == 0:
                sp = r.SP - 2
                r.SP = sp
                pb.memory[sp] = self.point & 0xFF
                pb.memory[sp + 1] = self.point >> 8
                r.PC = jeu.adresse("VoyageOuvrir")
                self.phase = 1
            elif self.phase == 1:
                self.carry = bool(r.F & 0x10)
                self.phase = 2

        pb.hook_register(0, self.point, au_point, None)
        pb.tick(2)

    def fermer(self):
        self.jeu.pb.hook_deregister(0, self.point)


def ouvrir(jeu):
    """Lance VoyageOuvrir et laisse la liste apparaitre. Rend l'objet Voyage (a fermer)."""
    vg = Voyage(jeu)
    tr = jeu.adresse("wTrNiveau")
    plein = False
    for _ in range(LIMITE):
        jeu.pb.tick(1)
        if jeu.pb.memory[tr] == 4:
            plein = True
        if plein and jeu.pb.memory[tr] == 0:
            break
        if vg.phase == 2:
            break
    jeu.pb.tick(3)
    return vg


def appuyer(jeu, touche, images=2):
    jeu.pb.button_press(touche)
    jeu.pb.tick(images)
    jeu.pb.button_release(touche)
    jeu.pb.tick(2)


def touche(jeu, nom):
    return {"A": "a", "B": "b", "HAUT": "up", "BAS": "down"}[nom]


def attendre_retour(vg, limite=LIMITE):
    """Attend le retour de VoyageOuvrir (phase 2) : rend True s'il revient dans la limite."""
    for _ in range(limite):
        if vg.phase == 2:
            return True
        vg.jeu.pb.tick(1)
    return vg.phase == 2


def attendre_etat(jeu, etat, limite=LIMITE):
    for _ in range(limite):
        if jeu.lire("hEtat") == etat:
            return True
        jeu.pb.tick(1)
    return jeu.lire("hEtat") == etat


def case_des_pieds(jeu):
    x, y = jeu.position()
    return (x + 4) // 8, (y + 8) // 8


def liste(jeu):
    n = jeu.lire("wVoyNb")
    base = jeu.adresse("wVoyListe")
    return [jeu.pb.memory[base + i] for i in range(n)]


def ligne_table(jeu, n):
    """Les octets de la ligne n de TablePointsVoyage, lus dans la cartouche (banque et adresse du fichier .sym)."""
    banque, adr = SYMBOLES["TablePointsVoyage"]
    with open(ROM, "rb") as f:
        rom = f.read()
    debut = banque * 0x4000 + (adr - 0x4000 if banque else adr) + n * _V["VP_TAILLE"]
    return list(rom[debut:debut + _V["VP_TAILLE"]])


def ecrans_de(jeu, places):
    return [ligne_table(jeu, n)[_V["VP_ECRAN"]] for n in places]


def image(jeu):
    return jeu.pb.screen.image.convert("RGB").tobytes()


def test_les_lieux_se_notent_et_se_lisent_par_ecran(v):
    jeu = partie(GENDARME)
    lieux(jeu)
    for n in (0, 7, 8, 127, 128, 200):
        res = appeler(jeu, "VoyageLieuConnu", A=n)
        v.verifier(f"rien n'est decouvert au depart (ecran {n})", res["carry"], False)
    for n in (0, 9, 127):
        appeler(jeu, "VoyageNoterLieu", A=n)
    appeler(jeu, "VoyageNoterLieu", A=128)         # hors des 128 ecrans : ne fait rien
    base = jeu.adresse("wSauveCommun") + _S["SVC_LIEUX"]
    octets = [jeu.pb.memory[base + i] for i in range(16)]
    attendu = [0] * 16
    attendu[0], attendu[1], attendu[15] = 0b00000001, 0b00000010, 0b10000000
    v.verifier("le bit n de l'octet n / 8, le bit 0 en premier", octets, attendu)
    for n, connu in ((0, True), (9, True), (127, True), (1, False), (8, False), (10, False), (128, False)):
        v.verifier(f"VoyageLieuConnu({n})", appeler(jeu, "VoyageLieuConnu", A=n)["carry"], connu)
    jeu.fin()


def test_seuls_les_points_decouverts_sont_proposes(v):
    # le gendarme a deux points dans la table : la brigade et la rue ; l'ecole n'est pas a lui
    jeu = partie(GENDARME)
    lieux(jeu)                                   # rien de decouvert : mais l'ouverture note l'ecran ou l'on est
    vg = ouvrir(jeu)
    v.verifier("rien de decouvert : la brigade (ecran de depart) seule est proposee", ecrans_de(jeu, liste(jeu)), [BRIGADE])
    v.verifier("la rue, jamais vue, n'est pas proposee", RUE in ecrans_de(jeu, liste(jeu)), False)
    appuyer(jeu, touche(jeu, "B"))
    v.verifier("B : la routine revient", attendre_retour(vg), True)
    vg.fermer()
    jeu.fin()

    jeu = partie(GENDARME, RUE, ECOLE)           # la rue et l'ecole sont decouvertes
    vg = ouvrir(jeu)
    v.verifier("brigade et rue, dans l'ordre de la table ; l'ecole n'est pas au gendarme",
               ecrans_de(jeu, liste(jeu)), [BRIGADE, RUE])
    jeu.photo("T54-voyage-liste")
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", "T54-voyage-liste.png"), os.path.join(CAPTURES, "T54-voyage-liste.png"))
    appuyer(jeu, touche(jeu, "B"))
    attendre_retour(vg)
    vg.fermer()
    jeu.fin()


def test_le_voyage_est_propre_a_chaque_personnage(v):
    connus = (BRIGADE, RUE, ECOLE, PAPA, MAMAN, COLLEGE, PARC)
    res = {}
    for nom, heros in (("gendarme", GENDARME), ("eleve", ELEVE), ("educatrice", EDUCATRICE), ("rouxy", ROUXY)):
        jeu = partie(heros, *connus)
        vg = ouvrir(jeu)
        res[nom] = ecrans_de(jeu, liste(jeu))
        appuyer(jeu, touche(jeu, "B"))
        attendre_retour(vg)
        vg.fermer()
        jeu.fin()
    v.verifier("le gendarme : la brigade et la rue", res["gendarme"], [BRIGADE, RUE])
    v.verifier("l'eleve : la brigade et la rue (village voisin a pied, 25 nov. 2026), chez papa, chez maman, le college",
               res["eleve"], [BRIGADE, RUE, PAPA, MAMAN, COLLEGE])
    v.verifier("l'educatrice : rien (son service n'a pas encore d'ecran)", res["educatrice"], [])
    v.verifier("Rouxy : chez maman et le parc", res["rouxy"], [MAMAN, PARC])


def test_l_eleve_voyage_jusqu_au_village_voisin(v):
    """25 nov. 2026 : le village du gendarme est un village voisin a pied pour Timothee. Il le voit dans le voyage rapide
    (la brigade, la rue) des qu'il y est passe, et le voyage l'y amene, dans le bon ecran, a la case de la table."""
    jeu = partie(ELEVE, BRIGADE, RUE, COLLEGE)
    vg = ouvrir(jeu)
    v.verifier("la liste de l'eleve : brigade, rue, college", ecrans_de(jeu, liste(jeu)), [BRIGADE, RUE, COLLEGE])
    appuyer(jeu, touche(jeu, "BAS"))                  # la rue
    appuyer(jeu, touche(jeu, "A"))
    v.verifier("A part en voyage", attendre_retour(vg), True)
    v.verifier("retenue 1 : le voyage est parti", vg.carry, True)
    for _ in range(LIMITE):
        jeu.pb.tick(1)
        if jeu.lire("hEtat") == EXPLORATION:
            break
    v.verifier("l'eleve arrive dans la rue du village (hEtat, ecran, heros)",
               (jeu.lire("hEtat"), jeu.lire("wEcranNum"), jeu.lire("wHerosJoue")), (EXPLORATION, RUE, ELEVE))
    vg.fermer()
    jeu.fin()


def test_le_trajet_arrive_a_la_bonne_case(v):
    jeu = partie(GENDARME, RUE)
    avant = jeu.lire("wEcranNum")
    v.verifier("on part de la brigade", avant, BRIGADE)
    vg = ouvrir(jeu)
    v.verifier("deux points", len(liste(jeu)), 2)
    appuyer(jeu, touche(jeu, "BAS"))
    v.verifier("le curseur est sur le deuxieme", jeu.lire("wVoyCurseur"), 1)
    appuyer(jeu, touche(jeu, "BAS"))
    v.verifier("il ne depasse pas le dernier", jeu.lire("wVoyCurseur"), 1)
    appuyer(jeu, touche(jeu, "A"))
    v.verifier("A : la routine revient (le voyage est parti)", attendre_retour(vg), True)
    v.verifier("retenue 1 = parti", vg.carry, True)
    v.verifier("l'etat est la transition", jeu.lire("hEtat"), TRANSITION)
    v.verifier("le heros revient en exploration", attendre_etat(jeu, EXPLORATION), True)
    ligne = ligne_table(jeu, liste(jeu)[1])
    v.verifier("il est dans l'ecran voulu", jeu.lire("wEcranNum"), ligne[_V["VP_ECRAN"]])
    v.verifier("ses pieds sont sur la case de la table", case_des_pieds(jeu), (ligne[_V["VP_COL"]], ligne[_V["VP_LIGNE"]]))
    col, lig = case_des_pieds(jeu)
    v.verifier("cette case est libre", jeu.pb.memory[jeu.adresse("wCollision") + lig * 20 + col], 0)
    v.verifier("il regarde vers le bas", jeu.lire("hDirection"), 0)
    v.verifier("la liste ne laisse rien : plus de curseur d'ecran, aucun etat de boite", jeu.lire("hBoite"), 0)
    vg.fermer()
    jeu.photo("T54-voyage-arrivee")
    # l'arrivee compte comme une visite : le lieu reste decouvert
    v.verifier("l'ecran d'arrivee est connu", appeler(jeu, "VoyageLieuConnu", A=ligne[_V["VP_ECRAN"]])["carry"], True)
    # il marche encore
    x0, y0 = jeu.position()
    jeu.tenir("right", 8)
    v.verifier("il peut marcher apres le voyage", jeu.position() != (x0, y0), True)
    jeu.fin()


def test_b_annule_et_rien_ne_bouge(v):
    jeu = partie(GENDARME, RUE)
    jeu.attendre(30)
    pos, ecran = jeu.position(), jeu.lire("wEcranNum")
    avant = image(jeu)
    vg = ouvrir(jeu)
    v.verifier("la liste n'est pas l'ecran d'exploration", image(jeu) != avant, True)
    appuyer(jeu, touche(jeu, "BAS"))
    appuyer(jeu, touche(jeu, "B"))
    v.verifier("B : la routine revient", attendre_retour(vg), True)
    v.verifier("retenue 0 = rien n'a bouge", vg.carry, False)
    v.verifier("resultat du jeu : VOY_RIEN", jeu.lire("wVoyResultat"), _V["VOY_RIEN"])
    jeu.pb.tick(6)
    v.verifier("toujours en exploration", jeu.lire("hEtat"), EXPLORATION)
    v.verifier("meme ecran", jeu.lire("wEcranNum"), ecran)
    v.verifier("meme place", jeu.position(), pos)
    v.verifier("l'ecran d'exploration revient, image pour image", image(jeu) == avant, True)
    jeu.photo("T54-voyage-annule")
    vg.fermer()
    jeu.fin()


def test_une_liste_vide_ne_laisse_que_le_retour(v):
    jeu = partie(EDUCATRICE)                      # l'educatrice n'a aucune ligne dans la table (son service n'a pas d'ecran)
    jeu.attendre(10)
    pos = jeu.position()
    vg = ouvrir(jeu)
    v.verifier("aucun point", jeu.lire("wVoyNb"), 0)
    jeu.photo("T54-voyage-vide")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T54-voyage-vide.png"), os.path.join(CAPTURES, "T54-voyage-vide.png"))
    appuyer(jeu, touche(jeu, "A"))
    jeu.pb.tick(10)
    v.verifier("A ne fait rien : la liste reste ouverte", vg.phase, 1)
    appuyer(jeu, touche(jeu, "BAS"))
    appuyer(jeu, touche(jeu, "HAUT"))
    v.verifier("la croix ne fait rien non plus", vg.phase, 1)
    appuyer(jeu, touche(jeu, "B"))
    v.verifier("B revient", attendre_retour(vg), True)
    v.verifier("sans voyager", vg.carry, False)
    jeu.pb.tick(6)
    v.verifier("toujours en exploration, a la meme place", (jeu.lire("hEtat"), jeu.position()), (EXPLORATION, pos))
    vg.fermer()
    jeu.fin()


def test_pas_d_ouverture_pendant_un_dialogue(v):
    jeu = partie(GENDARME, RUE)
    ecrire(jeu, "hEtat", DIALOGUE)
    pos = jeu.position()
    niveau = jeu.lire("wTrNiveau")      # T97 : pas « 0 » en dur : avec la memoire pre-remplie (TIMSTAR_WRAM) il ne l'est pas au depart
    vg = Voyage(jeu)
    v.verifier("la routine revient tout de suite", attendre_retour(vg, 20), True)
    v.verifier("retenue 0", vg.carry, False)
    v.verifier("l'etat n'a pas change", jeu.lire("hEtat"), DIALOGUE)
    v.verifier("rien n'a ete eteint ni fondu (le niveau de fondu n'a pas bouge)", jeu.lire("wTrNiveau"), niveau)
    vg.fermer()
    jeu.fin()


def table_complete():
    """Toutes les lignes de TablePointsVoyage, lues dans la cartouche jusqu'a VP_FIN."""
    lignes, n = [], 0
    while True:
        ligne = ligne_table(None, n)
        if ligne[_V["VP_MASQUE"]] == _V["VP_FIN"]:
            return lignes
        lignes.append(ligne)
        n += 1


def test_chaque_point_de_la_table_arrive_sur_une_case_libre(v):
    from test_transition import Monde
    monde = Monde()
    lignes = table_complete()
    v.verifier("la table a des points", len(lignes) >= 7, True)
    for ligne in lignes:
        ecran, col, lig = ligne[_V["VP_ECRAN"]], ligne[_V["VP_COL"]], ligne[_V["VP_LIGNE"]]
        ident = monde.par_numero.get(ecran)
        v.verifier(f"l'ecran {ecran} du point existe dans les donnees", ident is not None, True)
        if ident is None:
            continue
        x, y = max(0, min(144, 8 * col - 4)), max(0, min(128, 8 * lig - 8))
        v.verifier(f"{ident} case ({col},{lig}) : les pieds y tiennent", monde.libre(ident, x, y), True)
        masque = ligne[_V["VP_MASQUE"]]
        v.verifier(f"{ident} : le point est a un heros connu", masque != 0 and masque & ~0b1111 == 0, True)


def appuyer_carnet(jeu, nom, images=2):
    jeu.pb.button_press(nom)
    jeu.pb.tick(images)
    jeu.pb.button_release(nom)
    jeu.pb.tick(3)


def aller_a_pied_au_college(v, jeu):
    """Met l'eleve devant la porte de la station (BOURG-12) par la vraie transition, puis marche vers le haut :
    c'est la vraie porte qui mene au parvis du college (MOU-05)."""
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")], m[jeu.adresse("wTrArrLigne")] = 8, 7
    appeler(jeu, "LancerTransition", A=STATION, C=_T["COTE_PORTE"])
    attendre_etat(jeu, EXPLORATION)
    v.verifier("on est a la station", jeu.lire("wEcranNum"), STATION)
    for _ in range(LIMITE):
        jeu.tenir("up", 1)
        if jeu.lire("wEcranNum") == COLLEGE and jeu.lire("hEtat") == EXPLORATION:
            break
    jeu.attendre(10)


def test_marcher_jusqu_au_college_puis_y_voyager_par_le_carnet(v):
    _C = lire_constantes(os.path.join(SRC, "carnet.asm"), r"CARNET_PAGE_CARTE")
    jeu = Jeu()
    jeu.attendre(300)
    appeler(jeu, "HerosPoser", A=ELEVE)
    lieux(jeu)
    jeu.attendre(5)
    v.verifier("avant de marcher, le college n'est pas connu", appeler(jeu, "VoyageLieuConnu", A=COLLEGE)["carry"], False)
    aller_a_pied_au_college(v, jeu)
    v.verifier("on est arrive au college A PIED", jeu.lire("wEcranNum"), COLLEGE)
    v.verifier("l'arrivee a note le college", appeler(jeu, "VoyageLieuConnu", A=COLLEGE)["carry"], True)
    # l'autre bout de la ville : la rue devant chez papa (arrivee par la vraie transition, qui note l'ecran)
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")], m[jeu.adresse("wTrArrLigne")] = 4, 8
    appeler(jeu, "LancerTransition", A=PAPA, C=_T["COTE_PORTE"])
    jeu.attendre(2)
    attendre_etat(jeu, EXPLORATION)
    v.verifier("on est devant chez papa", jeu.lire("wEcranNum"), PAPA)
    # le carnet, avec les vraies touches : Start, puis a droite jusqu'a la page Carte
    from test_carnet import start as start_carnet
    start_carnet(jeu)
    jeu.attendre(40)
    v.verifier("Start ouvre le carnet", jeu.lire("hCarnet"), 1)
    for _ in range(8):
        if jeu.lire("wCarnetPage") == _C["CARNET_PAGE_CARTE"]:
            break
        appuyer_carnet(jeu, "right")
    v.verifier("on est sur la page Carte", jeu.lire("wCarnetPage"), _C["CARNET_PAGE_CARTE"])
    jeu.attendre(40)                           # la page se dessine
    appuyer_carnet(jeu, "a")                   # A sur la carte : la liste du voyage doit s'ouvrir
    for _ in range(300):
        jeu.pb.tick(1)
        if jeu.lire("wVoyNb") > 0:
            break
    jeu.pb.tick(60)
    v.verifier("la liste s'est ouverte depuis le carnet : chez papa et le college", ecrans_de(jeu, liste(jeu)), [PAPA, COLLEGE])
    jeu.photo("T74-voyage-college-liste")
    os.makedirs(CAPTURES, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", "T74-voyage-college-liste.png"), os.path.join(CAPTURES, "T74-voyage-college-liste.png"))
    appuyer_carnet(jeu, "down")
    appuyer_carnet(jeu, "a")
    v.verifier("A : le voyage part", attendre_etat(jeu, TRANSITION), True)
    v.verifier("on arrive en exploration", attendre_etat(jeu, EXPLORATION), True)
    jeu.attendre(10)
    v.verifier("on est au college", jeu.lire("wEcranNum"), COLLEGE)
    v.verifier("sur la case de la table", case_des_pieds(jeu), (9, 10))
    jeu.photo("T74-voyage-college-arrivee")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T74-voyage-college-arrivee.png"), os.path.join(CAPTURES, "T74-voyage-college-arrivee.png"))
    jeu.fin()
