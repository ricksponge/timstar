"""T49 : porter un accessoire, en couleurs (src/accessoire.asm, donnees/collection/).

CARNET3 (26 nov. 2026) : la page Collection du carnet est RETIREE, et avec elle le seul geste qui portait un accessoire (A dans le
detail d'un objet). Ces tests posent donc l'octet de sauvegarde de l'accessoire A LA MAIN (ce que AccBasculer ecrivait), puis rechargent
l'ecran (ce que fait le jeu : AccessoirePoser). Ce qui est retire : test_accessoire_a_ferme_toujours_le_detail_des_autres_objets (il ne
testait que la page), les verifications « A Porter / A Enlever » et « le detail se referme », et le chemin « porte avec succes » de
AccBasculer (la routine n'est plus appelee par aucun geste du jeu ; son chemin « refuse » reste teste). Un joueur ne peut plus porter
d'accessoire tant qu'un autre geste n'existe pas (voir CARNET3.md).

Un accessoire ne coute aucun dessin : il change UNE couleur de la palette de personnage du heros joue.

Ce que le test verifie
  - l'outil : l'option `teinte=` est lue, refusee quand elle est fausse (zone, couleur, famille), et les tables de la
    cartouche (TableAccessoires, TableTenues) sont celles des donnees ; les tenues disent bien quelles palettes chaque
    heros utilise (elles sont relues dans donnees/persos/<heros>.txt) ;
  - le choix, par AccBasculer : un accessoire obtenu se porte, un second appel l'enleve et la palette revient OCTET POUR OCTET
    a l'identique ; un objet pas obtenu ou qui ne se porte pas ne change rien ;
  - seul le heros joue : un autre heros croise sur le meme ecran garde ses couleurs ; chaque heros a son accessoire
    (changer de personnage : chacun retrouve le sien) ;
  - la memoire : l'accessoire est garde dans les deux copies de la cartouche, et relu apres extinction ;
  - la tenue : il survit a un changement d'ecran, a une boite de dialogue, au carnet, et au passage jour / nuit
    (la nuit l'assombrit comme le reste, il reste visible) ;
  - captures agrandies x3 dans docs/captures/T49-*.png.
Les numeros (objets, heros, etats, commandes) se lisent a la source, jamais recopies.
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes, lire_symboles
from test_ecran import appeler
from test_croisements import aller_a, cartouche_d_essai, ligne as ligne_croise, presents, LIGNES_ESSAI
import test_carnet as tc
import test_changement as tch
import test_saisons as tsa
import test_scripts as ts

sys.path.insert(0, os.path.join(RACINE, "tools"))
import collection  # noqa: E402
import dessins  # noqa: E402
import police as police_mod  # noqa: E402
from dessins import ErreurDessin, rgb555  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
BUILD = os.path.join(RACINE, "build", "donnees")
POLICE = police_mod.charger_police(DONNEES)
RES = collection.charger(DONNEES, police=POLICE)
OBJ = lire_constantes(os.path.join(BUILD, "collection.inc"), r"OBJET_[A-Z0-9_]+|ACC_[A-Z_]+|COLL_PAGE_[A-Z]+")
SV = lire_constantes(os.path.join(RACINE, "src", "sauvegarde.inc"), r"SV[CP]_[A-Z_]+|SAUVE_[A-Z_]+")
H = lire_constantes(os.path.join(RACINE, "src", "heros.asm"), r"HEROS_[A-Z]+")
E = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+|BANQUE_[A-Z]+")
SC = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"SC_[A-Z]+")
S = lire_constantes(os.path.join(RACINE, "src", "saisons.inc"), r"MOMENT_[A-Z]+")
N = lire_constantes(os.path.join(BUILD, "ecrans.inc"), r"E_[A-Z0-9_]+|P_[A-Z_]+")
SVA = SV["SVP_ACCESSOIRES"]

GILET, CASQUETTE, TABLIER = OBJ["OBJET_GE_ACC_GILET"], OBJ["OBJET_GE_ACC_CASQUETTE"], OBJ["OBJET_ED_ACC_TABLIER"]
BADGE = OBJ["OBJET_GE_EP01"]
GEND, ELEVE, EDUC, ROUXY = H["HEROS_GENDARME"], H["HEROS_ELEVE"], H["HEROS_EDUCATRICE"], H["HEROS_ROUXY"]


# ------------------------------------------------------------------------------------------ petits outils
def lire(jeu, nom, n=1, decalage=0):
    a = jeu.adresse(nom) + decalage
    return bytes(jeu.pb.memory[a + k] for k in range(n))


def palettes_d_origine():
    """Les 64 octets de PalettesPersos, lus dans la cartouche (banque 0 : l'adresse est le decalage dans le fichier)."""
    adresse = lire_symboles()["PalettesPersos"][1]
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        f.seek(adresse)
        return f.read(64)


def couleur(octets, palette, n):
    return octets[palette * 8 + n * 2] | (octets[palette * 8 + n * 2 + 1] << 8)


def attendu(heros, *objets, jeu=None):
    """Les palettes de personnages d'un heros qui porte ces objets : l'origine, plus la couleur de chaque objet.
    T68 : si `jeu` est donne, le heros joue est dans ses emplacements A LUI (wAccSlotTete, wAccSlotCorps) : ses couleurs
    d'origine y sont copiees, et c'est la que chaque accessoire change une couleur. Sans `jeu` : ses emplacements d'origine
    (le gendarme sur un ecran ou personne n'utilise les siens)."""
    origine = palettes_d_origine()
    pal = bytearray(origine)
    prives = {0: RES.tenues[heros][0], 1: RES.tenues[heros][1]}
    if jeu is not None:
        prives = {0: jeu.lire("wAccSlotTete"), 1: jeu.lire("wAccSlotCorps")}
        for zone in (0, 1):
            nat = RES.tenues[heros][zone]
            pal[prives[zone] * 8:prives[zone] * 8 + 8] = origine[nat * 8:nat * 8 + 8]
    for num in objets:
        x = RES.objets[num]
        zone, col, rgb = x.teinte
        slot = prives[zone]
        w = rgb555(rgb)
        pal[slot * 8 + col * 2], pal[slot * 8 + col * 2 + 1] = w & 255, w >> 8
    return bytes(pal)


def appeler_en_banque(jeu, nom, **regs):
    """appeler (test_ecran) pour une routine de la banque BANQUE_COLLECTION : on montre cette banque le temps de l'appel
    (AppelLointain ne rend pas la retenue), puis on remet celle d'avant."""
    avant = jeu.lire("hBanque")
    # le registre ET hBanque : en exploration le jeu remet la banque que hBanque annonce (avant CARNET3 ces appels se faisaient carnet ouvert)
    jeu.pb.memory[jeu.adresse("hBanque")] = E["BANQUE_COLLECTION"]
    jeu.pb.memory[0x2000] = E["BANQUE_COLLECTION"]
    try:
        return appeler(jeu, nom, **regs)
    finally:
        jeu.pb.memory[jeu.adresse("hBanque")] = avant
        jeu.pb.memory[0x2000] = avant


def obtenir(jeu, *objets):
    m = jeu.pb.memory
    for o in objets:
        m[jeu.adresse("wCollObtenus") + o // 8] |= 1 << (o % 8)


def porte(jeu):
    """Les deux octets de sauvegarde : l'accessoire de la tete, celui du corps (numero + 1, 0 = rien)."""
    return tuple(lire(jeu, "wSauvePerso", 2, SVA))


def porter(jeu, objet, sauver=False):
    """Porte (ou enleve, s'il l'etait deja) l'objet comme le faisait AccBasculer : l'octet de sa zone (SVP_ACCESSOIRES + zone) vaut
    numero + 1 (0 = rien) ; puis le jeu recharge l'ecran, qui applique l'accessoire (AccessoirePoser) avec la saison et le moment.
    `sauver` : garde la partie (SauverPartie), pour les tests qui eteignent la console."""
    octet = jeu.adresse("wSauvePerso") + SVA + RES.objets[objet].teinte[0]
    jeu.pb.memory[octet] = 0 if jeu.pb.memory[octet] == objet + 1 else objet + 1
    jeu.attendre(10)                    # la transition d'avant (s'il y en a eu une) est finie
    aller_a(jeu, N["E_BOURG_01"])
    if sauver:
        appeler(jeu, "SauverPartie", limite=200)


def jeu_en_exploration(heros=GEND, obtenus=()):
    jeu = Jeu()
    jeu.attendre(200)
    appeler(jeu, "HerosPoser", A=heros)
    obtenir(jeu, *obtenus)
    return jeu


def pixels_proches(jeu, rgb, ecart=14):
    """Combien de pixels du HEROS (le carre de 16 x 16 ou il est dessine) sont de cette couleur (au cran de 5 bits pres)."""
    im = jeu.pb.screen.ndarray
    x, y = jeu.position()
    r0, g0, b0 = rgb
    n = 0
    for ligne in im[y:y + 16, x:x + 16]:
        for p in ligne:
            if abs(int(p[0]) - r0) <= ecart and abs(int(p[1]) - g0) <= ecart and abs(int(p[2]) - b0) <= ecart:
                n += 1
    return n


def capture(jeu, nom):
    tc.copier_capture(jeu, nom)


# ------------------------------------------------------------------------------------------- l'outil
BASE = "a_un accessoire rare gendarme {} : Un objet\n"


def refus(v, nom, option, *morceaux, famille=None):
    contenu = BASE.format(option)
    if famille:
        contenu = contenu.replace(" accessoire ", f" {famille} ")
    try:
        tcl.lire(contenu)
    except ErreurDessin as e:
        msg = str(e)
        ok = all(m in msg for m in morceaux)
        v.verifier(f"refus : {nom}", ok, True)
        if not ok:
            print(f"      message obtenu : {msg}")
        return
    v.verifier(f"refus : {nom}", "accepte a tort", "refuse")


import test_collection as tcl  # noqa: E402  (apres les constantes : il relit les memes donnees)


def test_accessoire_l_outil_lit_et_refuse_la_teinte(v):
    # d'abord les vraies donnees, puis les refus sur de fausses lignes
    gilet = RES.objets[GILET]
    v.verifier("le gilet fluo : zone corps, couleur 2, E6E23A", (gilet.teinte[0], gilet.teinte[1], gilet.teinte[2]),
               (collection.ZONES.index("corps"), 2, (0xE6, 0xE2, 0x3A)))
    v.verifier("la casquette : zone tete, couleur 3", RES.objets[CASQUETTE].teinte[:2], (collection.ZONES.index("tete"), 3))
    v.verifier("un objet sans teinte ne se porte pas", RES.objets[BADGE].teinte, None)
    v.verifier("les objets deja ecrits n'ont pas change de numero (le gilet reste le 177e)", GILET, 177)
    v.verifier("ACC_NB est le nombre d'objets a teinte", OBJ["ACC_NB"], len(RES.accessoires()))
    refus(v, "une zone inconnue", "teinte=pied,2,E6E23A", "zone « pied » inconnue")
    refus(v, "une couleur 0 (la transparente)", "teinte=corps,0,E6E23A", "hors limites")
    refus(v, "une couleur 4", "teinte=corps,4,E6E23A", "hors limites")
    refus(v, "une couleur pas en hexadecimal", "teinte=corps,2,ZZZZZZ", "n'est pas une couleur")
    refus(v, "il manque un morceau", "teinte=corps,2", "teinte=zone,n,RRGGBB")
    refus(v, "un badge ne se porte pas", "teinte=corps,2,E6E23A", "seuls les objets de la page Accessoires", famille="badge")


def test_accessoire_les_tables_de_la_cartouche_sont_celles_des_donnees(v):
    sym = lire_symboles()
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()

    def octets(nom, n):
        banque, adresse = sym[nom]
        debut = banque * 0x4000 + (adresse - 0x4000 if banque else adresse)
        return rom[debut:debut + n]

    v.verifier("TableAccessoires est en banque BANQUE_COLLECTION", sym["TableAccessoires"][0], E["BANQUE_COLLECTION"])
    t = octets("TableAccessoires", OBJ["ACC_NB"] * OBJ["ACC_REC_TAILLE"])
    for k, x in enumerate(RES.accessoires()):
        rec = t[k * OBJ["ACC_REC_TAILLE"]:(k + 1) * OBJ["ACC_REC_TAILLE"]]
        zone, col, rgb = x.teinte
        w = rgb555(rgb)
        v.verifier(f"{x.ident} : objet, zone, couleur, mot", tuple(rec), (x.numero, zone, col, w & 255, w >> 8))
    tenues = octets("TableTenues", 2 * len(RES.tenues))
    v.verifier("TableTenues : tete et corps de chaque heros", [tuple(tenues[2 * h:2 * h + 2]) for h in range(4)], RES.tenues)


def test_accessoire_les_tenues_sont_les_palettes_que_chaque_heros_utilise(v):
    """tenues.txt n'est pas une copie qui peut deriver : elle doit dire ce que donne la grille de chaque heros."""
    palettes, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}
    for h, nom in enumerate(collection.PERSONNAGES[:4]):
        p = par_nom[nom]
        haut = palettes.persos[p.poses[("bas", 0)][0][1] & 7][0]        # le morceau de la tete (en haut a gauche)
        bas = palettes.persos[p.poses[("bas", 0)][2][1] & 7][0]         # le morceau du corps (en bas a gauche)
        v.verifier(f"{nom} : la tete utilise {haut}", palettes.persos[RES.tenues[h][0]][0], haut)
        v.verifier(f"{nom} : le corps utilise {bas}", palettes.persos[RES.tenues[h][1]][0], bas)
    v.verifier("les numeros de tenues.txt sont ceux de palettes.txt d'aujourd'hui (sinon : make clean && make)",
               RES.tenues, collection.charger(DONNEES, police=POLICE).tenues)


# ------------------------------------------------------------------------------- porter, enlever
def test_accessoire_porter_puis_enlever(v):
    jeu = jeu_en_exploration(GEND, obtenus=[GILET])
    avant = lire(jeu, "wPalPersos", 64)
    v.verifier("au depart, les palettes sont celles d'origine (matin, automne)", avant, palettes_d_origine())
    v.verifier("rien n'est porte", porte(jeu), (0, 0))
    porter(jeu, GILET)
    v.verifier("le gilet est porte sur le CORPS (octet 1 = numero + 1), la tete est libre", porte(jeu), (0, GILET + 1))
    porte_ = lire(jeu, "wPalPersos", 64)
    v.verifier("la palette change, et seulement la couleur du gilet", porte_, attendu(GEND, GILET))
    diff = [i for i in range(64) if porte_[i] != avant[i]]
    v.verifier("deux octets changent : une couleur de la palette du corps (uniforme)", len(diff), 2)
    v.verifier("la copie de jour de la saison (wTempsBase) la porte aussi", lire(jeu, "wTempsBase", 64, 64), attendu(GEND, GILET))
    porter(jeu, GILET)
    v.verifier("on l'enleve", porte(jeu), (0, 0))
    v.verifier("la palette revient OCTET POUR OCTET a l'identique", lire(jeu, "wPalPersos", 64), avant)
    v.verifier("la copie de jour aussi", lire(jeu, "wTempsBase", 64, 64), avant)
    porter(jeu, GILET)
    v.verifier("on peut la reporter", porte(jeu), (0, GILET + 1))
    jeu.fin()


def test_accessoire_accetat_dit_porter_ou_enlever(v):
    """AccEtat (la routine qui dit ce que « A » ferait) : 1 = porter, 2 = enlever, 0 = rien. Un appel par partie : un appel de routine
    par le test avant un rechargement d'ecran empeche le suivant (mesure : LancerTransition n'est plus rendue)."""
    jeu = jeu_en_exploration(GEND, obtenus=[GILET])
    v.verifier("obtenu, pas porte : 1 (porter)", appeler_en_banque(jeu, "AccEtat", A=GILET)["A"], 1)
    jeu.fin()
    jeu = jeu_en_exploration(GEND, obtenus=[GILET])
    jeu.pb.memory[jeu.adresse("wSauvePerso") + SVA + RES.objets[GILET].teinte[0]] = GILET + 1
    v.verifier("obtenu et porte : 2 (enlever)", appeler_en_banque(jeu, "AccEtat", A=GILET)["A"], 2)
    jeu.fin()


def test_accessoire_la_casquette_et_le_gilet_se_portent_ensemble(v):
    jeu = jeu_en_exploration(GEND, obtenus=[GILET, CASQUETTE])
    porter(jeu, GILET)
    porter(jeu, CASQUETTE)
    v.verifier("la tete porte la casquette, le corps le gilet", porte(jeu), (CASQUETTE + 1, GILET + 1))
    v.verifier("les deux couleurs sont dans la palette", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET, CASQUETTE))
    porter(jeu, CASQUETTE)
    v.verifier("enlever la casquette garde le gilet", porte(jeu), (0, GILET + 1))
    v.verifier("... et la palette aussi", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    jeu.fin()


def test_accessoire_un_objet_pas_obtenu_ne_se_porte_pas(v):
    jeu = jeu_en_exploration(GEND, obtenus=[])
    avant = lire(jeu, "wPalPersos", 64)
    v.verifier("pas obtenu : AccEtat dit « rien » (0)", appeler_en_banque(jeu, "AccEtat", A=GILET)["A"], 0)
    r = appeler_en_banque(jeu, "AccBasculer", A=GILET)
    v.verifier("AccBasculer refuse un objet pas obtenu (retenue 1)", r["carry"], True)
    v.verifier("... et ne change rien", (porte(jeu), lire(jeu, "wPalPersos", 64)), ((0, 0), avant))
    obtenir(jeu, BADGE)
    r = appeler_en_banque(jeu, "AccBasculer", A=BADGE)
    v.verifier("AccBasculer refuse un objet obtenu qui ne se porte pas (un badge)", (r["carry"], porte(jeu)), (True, (0, 0)))
    jeu.fin()


def test_accessoire_seul_le_heros_joue_le_porte(v):
    """Un autre heros croise sur le meme ecran garde ses couleurs : on lit les palettes que SON dessin utilise."""
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    palettes, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}

    def palettes_du_dessin(nom):
        p = par_nom[nom]
        return sorted({m[1] & 7 for pose in p.poses.values() for m in pose})

    for joueur, objets, moment, croise in ((GEND, [GILET, CASQUETTE], "CRO_MATIN", "P_CROISE_ELEVE"),
                                           (EDUC, [TABLIER], "CRO_JOUR", "P_CROISE_ROUXY")):
        nom_j = collection.PERSONNAGES[joueur]
        jeu = Jeu(rom=rom, sym=sym)
        jeu.attendre(180)
        appeler(jeu, "HerosPoser", A=joueur)
        jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = lire_constantes(
            os.path.join(RACINE, "src", "croisements.asm"), r"CRO_[A-Z]+")[moment]
        obtenir(jeu, *objets)
        m = jeu.pb.memory
        for o in objets:
            x = RES.objets[o]
            m[jeu.adresse("wSauvePerso") + SVA + x.teinte[0]] = o + 1
        aller_a(jeu, N["E_BOURG_01"])
        autres = [p for p in presents(jeu) if p[0] == N[croise]]
        v.verifier(f"{nom_j} joue : un autre heros est croise a l'ecran ({croise})", len(autres), 1)
        pal = lire(jeu, "wPalPersos", 64)
        origine = palettes_d_origine()
        v.verifier(f"{nom_j} joue : ses palettes portent {len(objets)} accessoire(s)", pal, attendu(joueur, *objets, jeu=jeu))
        nom_croise = croise.replace("P_CROISE_", "croise_").lower()
        slots = palettes_du_dessin(nom_croise)
        v.verifier(f"{nom_j} joue : le heros croise ({nom_croise}) garde les couleurs de ses palettes {slots}",
                   [pal[s * 8:s * 8 + 8] for s in slots], [origine[s * 8:s * 8 + 8] for s in slots])
        changees = {jeu.lire("wAccSlotTete") if RES.objets[o].teinte[0] == 0 else jeu.lire("wAccSlotCorps") for o in objets}
        v.verifier(f"{nom_j} joue : aucune palette changee par l'accessoire ({sorted(changees)}) n'est utilisee par le croise",
                   set(slots) & changees, set())
        if joueur == GEND:
            capture(jeu, "T49-gendarme-avec-un-autre-heros")
        jeu.fin()


def test_accessoire_chaque_heros_a_le_sien(v):
    """Le gendarme porte le gilet ; Emilie le tablier ; changer de personnage : chacun retrouve le sien, et pas celui de l'autre."""
    jeu = jeu_en_exploration(GEND, obtenus=[GILET, TABLIER])
    porter(jeu, GILET)
    v.verifier("le gendarme porte le gilet", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    tch.changer_vers(jeu, EDUC)
    jeu.attendre(10)
    v.verifier("on joue Emilie", jeu.lire("wHerosJoue"), EDUC)
    v.verifier("Emilie ne porte rien (c'est un autre bloc de sauvegarde)", porte(jeu), (0, 0))
    v.verifier("... ses palettes sont celles d'origine, sans le gilet du gendarme", lire(jeu, "wPalPersos", 64), attendu(EDUC, jeu=jeu))
    porter(jeu, TABLIER)
    v.verifier("Emilie porte le tablier", porte(jeu), (0, TABLIER + 1))
    v.verifier("... ses palettes le montrent", lire(jeu, "wPalPersos", 64), attendu(EDUC, TABLIER, jeu=jeu))
    tch.changer_vers(jeu, GEND)
    jeu.attendre(10)
    v.verifier("on rejoue le gendarme", jeu.lire("wHerosJoue"), GEND)
    v.verifier("il retrouve SON gilet", porte(jeu), (0, GILET + 1))
    v.verifier("... ses palettes le montrent, sans le tablier", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    tch.changer_vers(jeu, EDUC)
    jeu.attendre(10)
    v.verifier("Emilie retrouve son tablier", (porte(jeu), lire(jeu, "wPalPersos", 64)), ((0, TABLIER + 1), attendu(EDUC, TABLIER, jeu=jeu)))
    jeu.fin()


# ------------------------------------------------------------------------------ la memoire
def test_accessoire_est_relu_apres_extinction(v):
    jeu = jeu_en_exploration(GEND, obtenus=[GILET, CASQUETTE])
    porter(jeu, GILET)
    porter(jeu, CASQUETTE, sauver=True)
    avant = lire(jeu, "wPalPersos", 64)
    v.verifier("avant l'extinction : les deux accessoires sont portes", porte(jeu), (CASQUETTE + 1, GILET + 1))
    ram = jeu.eteindre()
    for nom, copie in (("A", SV["SAUVE_COPIE_A"] - 0xA000), ("B", SV["SAUVE_COPIE_B"] - 0xA000)):
        bloc = copie + SV["SVC_TAILLE"] + GEND * SV["SVP_TAILLE"]
        v.verifier(f"copie {nom} de la cartouche : les deux octets sont ecrits",
                   tuple(ram[bloc + SVA:bloc + SVA + 2]), (CASQUETTE + 1, GILET + 1))
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(220)
    v.verifier("console rallumee : l'accessoire est relu", porte(jeu2), (CASQUETTE + 1, GILET + 1))
    v.verifier("... la collection aussi (objets obtenus)", tuple(lire(jeu2, "wCollObtenus", 32)[o // 8] >> (o % 8) & 1 for o in (GILET, CASQUETTE)), (1, 1))
    v.verifier("... et les palettes de l'ecran sont les memes qu'avant l'extinction",
               lire(jeu2, "wPalPersos", 64), avant)
    capture(jeu2, "T49-apres-extinction")
    jeu2.fin()


def test_accessoire_un_objet_pas_obtenu_n_est_pas_applique_meme_s_il_est_ecrit(v):
    """Une sauvegarde abimee ou changee a la main : un octet d'accessoire sans l'objet obtenu ne colore rien."""
    jeu = jeu_en_exploration(GEND)
    jeu.pb.memory[jeu.adresse("wSauvePerso") + SVA + 1] = GILET + 1
    jeu.pb.memory[jeu.adresse("wSauvePerso") + SVA] = 200            # un numero qui n'est pas un accessoire
    aller_a(jeu, N["E_BOURG_01"])
    v.verifier("ni l'un ni l'autre ne change une couleur", lire(jeu, "wPalPersos", 64), palettes_d_origine())
    jeu.fin()


# ------------------------------------------------------------------------- il survit a tout
def test_accessoire_survit_au_changement_d_ecran_au_dialogue_au_carnet(v):
    jeu = jeu_en_exploration(GEND, obtenus=[GILET])
    porter(jeu, GILET)
    v.verifier("porte", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    # un changement d'ecran : deux ecrans de suite
    for nom in ("E_BOURG_02", "E_BOURG_01"):
        aller_a(jeu, N[nom])
        v.verifier(f"apres le changement d'ecran vers {nom}", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    # une boite de dialogue
    adr = jeu.adresse("wTempsBloc")
    for k, o in enumerate(ts.dire("essai_court") + [SC["SC_FIN"]]):
        jeu.pb.memory[adr + k] = o
    appeler(jeu, "LancerScript", A=1, HL=adr)
    jeu.attendre(60)
    v.verifier("la boite est ouverte", (jeu.lire("hEtat"), jeu.lire("hBoite")), (E["ETAT_SCRIPT"], 1))
    v.verifier("pendant la boite de dialogue", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    ts.finir_script(jeu)
    v.verifier("apres la boite de dialogue", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    # le carnet ouvert puis ferme sans toucher a rien
    tc.ouvrir(jeu)
    v.verifier("carnet ouvert", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    tc.start(jeu)
    jeu.attendre(20)
    v.verifier("carnet referme", lire(jeu, "wPalPersos", 64), attendu(GEND, GILET))
    jeu.fin()


def test_accessoire_reste_visible_de_jour_comme_de_nuit(v):
    """AppliquerTemps (saisons.asm) assombrit les palettes de personnages la nuit : l'accessoire est pose AVANT, donc
    il est assombri comme le reste, et il reste different du personnage sans accessoire."""
    moment = {n: S[n] for n in ("MOMENT_JOUR", "MOMENT_SOIR", "MOMENT_NUIT")}

    def palettes_a(porte_un, mom, apres_ecran):
        jeu = jeu_en_exploration(GEND, obtenus=[GILET])
        if porte_un:
            porter(jeu, GILET)
        tsa.jouer_commande(jeu, "SC_MOMENT", mom)
        if apres_ecran:
            aller_a(jeu, N["E_BOURG_02"])
        pal = lire(jeu, "wPalPersos", 64)
        jeu.fin()
        return pal

    slot, col = RES.tenues[GEND][1], 2
    jour_sans = palettes_a(False, moment["MOMENT_JOUR"], False)
    jour_avec = palettes_a(True, moment["MOMENT_JOUR"], False)
    v.verifier("de jour : seule la couleur du gilet change", [i for i in range(64) if jour_sans[i] != jour_avec[i]],
               [slot * 8 + col * 2, slot * 8 + col * 2 + 1])
    for mom in ("MOMENT_SOIR", "MOMENT_NUIT"):
        sans = palettes_a(False, moment[mom], False)
        avec = palettes_a(True, moment[mom], False)
        v.verifier(f"{mom} : les palettes sans accessoire sont assombries", sans != jour_sans, True)
        diff = [i for i in range(64) if sans[i] != avec[i]]
        v.verifier(f"{mom} : l'accessoire est encore la : seule sa couleur differe du personnage sans accessoire",
                   diff, [slot * 8 + col * 2, slot * 8 + col * 2 + 1])
        v.verifier(f"{mom} : sa couleur est assombrie (ce n'est plus celle de jour)",
                   couleur(avec, slot, col) != couleur(jour_avec, slot, col), True)
        apres = palettes_a(True, moment[mom], True)
        v.verifier(f"{mom} : apres un changement d'ecran il est le meme (la saison passe APRES l'accessoire)", apres, avec)
    # puis le retour au jour : exactement les couleurs de jour
    jeu = jeu_en_exploration(GEND, obtenus=[GILET])
    porter(jeu, GILET)
    tsa.jouer_commande(jeu, "SC_MOMENT", moment["MOMENT_NUIT"])
    nuit_apres_chargement = lire(jeu, "wPalPersos", 64)
    tsa.jouer_commande(jeu, "SC_MOMENT", moment["MOMENT_JOUR"])
    v.verifier("nuit puis jour : l'accessoire est revenu a sa couleur de jour", lire(jeu, "wPalPersos", 64), jour_avec)
    jeu.fin()
    # le porter ou l'enlever EN PLEINE NUIT donne les memes couleurs que de le porter avant
    jeu = jeu_en_exploration(GEND, obtenus=[GILET])
    tsa.jouer_commande(jeu, "SC_MOMENT", moment["MOMENT_NUIT"])
    porter(jeu, GILET)
    v.verifier("porte en pleine nuit : les couleurs sont celles de la nuit avec accessoire", lire(jeu, "wPalPersos", 64), nuit_apres_chargement)
    porter(jeu, GILET)
    v.verifier("enleve en pleine nuit : les couleurs sont celles de la nuit sans accessoire",
               lire(jeu, "wPalPersos", 64), palettes_a(False, moment["MOMENT_NUIT"], False))
    jeu.fin()


# -------------------------------------------------------------------------------------- les captures
def test_accessoire_captures_avant_et_apres(v):
    """Les captures du ticket (x3), a regarder : le gendarme avant et apres son gilet fluo et sa casquette, de jour et
    de nuit ; Emilie avant et apres son tablier."""
    gilet_rgb = RES.objets[GILET].teinte[2]
    for joueur, nom, objets, cap in ((GEND, "gendarme", [GILET, CASQUETTE], "gendarme"), (EDUC, "educatrice", [TABLIER], "educatrice")):
        jeu = jeu_en_exploration(joueur, obtenus=objets)
        aller_a(jeu, N["E_BOURG_01"])
        jeu.attendre(10)
        avant = pixels_proches(jeu, RES.objets[objets[0]].teinte[2])
        capture(jeu, f"T49-{cap}-avant")
        for o in objets:
            porter(jeu, o)
        jeu.attendre(10)
        apres = pixels_proches(jeu, RES.objets[objets[0]].teinte[2])
        capture(jeu, f"T49-{cap}-apres")
        v.verifier(f"{nom} : la couleur du premier accessoire n'etait pas a l'ecran avant, elle y est apres",
                   (avant == 0, apres > 10), (True, True))
        if joueur == GEND:
            tsa.jouer_commande(jeu, "SC_MOMENT", S["MOMENT_NUIT"])
            jeu.attendre(10)
            capture(jeu, "T49-gendarme-nuit")
        jeu.fin()
