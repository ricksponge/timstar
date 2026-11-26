"""T40 : la page « Réglages » du carnet (src/carnet/page6.asm ; elle s'appelait « Personnages » avant CARNET3).

On verifie : le menu s'affiche (prenom du heros joue, curseur sur « Garder » ; T80 : plus de ligne « Changer ») ;
« Garder » ecrit la sauvegarde hors mission et la refuse pendant une mission ; effacer demande DEUX confirmations,
curseur sur « Non » chaque fois, et n'efface jamais la collection (ni les autres personnages quand on en efface un) ;
une option changee (son, eclairs) est relue apres extinction ; le bit des eclairs reste le bit 2 (T45) ;
la page prend gauche, droite et B dans un sous-menu mais laisse la charpente les prendre au menu ; Start n'est
jamais pris.

Les touches sont de VRAIES pressions : le carnet appelle CarnetPage6Touches (crochet de T48), recompose et renvoie la page.
Aucun numero du jeu n'est recopie : etats, touches, octets de sauvegarde, bits d'options et numeros de page sont
lus dans src/ (lire_constantes).
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes
from test_carnet import (CODES, NUMEROS_DE_PAGE, titre_de, onglet, ouvrir, rangee, texte, poser_mission, copier_capture, AUCUNE)

SRC = os.path.join(RACINE, "src")
TOUCHES = lire_constantes(os.path.join(SRC, "materiel.inc"), r"TOUCHE_[A-Z]+")
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SV[CP]_[A-Z_]+|SAUVE_[A-Z_]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
OPT = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"OPT_[A-Z_]+|P6_[A-Z0-9_]+")
ECLAIRS = lire_constantes(os.path.join(SRC, "coffre.asm"), r"COFFRE_OPT_ECLAIRS")["COFFRE_OPT_ECLAIRS"]
SYMBOLES = lire_constantes(os.path.join(RACINE, "build", "donnees", "police.inc"), r"SYMBOLE_[A-Z_]+")
PLAGES = lire_constantes(os.path.join(SRC, "materiel.inc"), r"PLAGE_[A-Z0-9_]+")
HEROS_JOUE_DEFAUT = HEROS["HEROS_GENDARME"]
COPIE_A = SV["SAUVE_COPIE_A"] - 0xA000
COPIE_B = SV["SAUVE_COPIE_B"] - 0xA000


def bit(nom):
    return 1 << TOUCHES[nom]


def appeler(jeu, nom, touches=None, limite=300, **regs):
    """Fait executer la routine `nom` au debut d'un tour de boucle, avec `touches` dans hTouchesNouvelles.
    Rend A et la retenue au retour. (Comme test_ecran.appeler, mais la routine a le temps de faire ses halt.)"""
    pb = jeu.pb
    r = pb.register_file
    m = pb.memory
    point = jeu.adresse("EtatCourant")
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            if touches is not None:
                m[jeu.adresse("hTouchesNouvelles")] = touches
            for k, val in regs.items():
                setattr(r, k, val)
            sp = r.SP - 2
            r.SP = sp
            m[sp] = point & 0xFF
            m[sp + 1] = point >> 8
            r.PC = jeu.adresse(nom)
            etat["phase"] = 1
        elif etat["phase"] == 1:
            etat["res"] = {"A": r.A, "carry": bool(r.F & 0x10)}
            if touches is not None:
                m[jeu.adresse("hTouchesNouvelles")] = 0     # la vraie EtatCarnet, juste apres, ne doit pas la revoir
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(limite):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, f"{nom} n'est pas revenue en {limite} images"
    return etat["res"]


CLES = {"A": "a", "B": "b", "BAS": "down", "HAUT": "up", "GAUCHE": "left", "DROITE": "right", "START": "start"}


def toucher(jeu, nom):
    """Une VRAIE pression sur la touche `nom` : le carnet appelle la page (CarnetTouchesPage), recompose et renvoie
    la page. On attend la fin du redessin : la file d'ecritures video est vide (limite : 90 images)."""
    assert nom in CLES and ("TOUCHE_" + nom) in TOUCHES
    jeu.tenir(CLES[nom], 2)
    for _ in range(90):
        if jeu.lire("hFileLec") == jeu.lire("hFileEcr"):
            # le carnet ne lit pas la manette pendant son redessin : on lui laisse voir la touche relachee
            jeu.pb.tick(3)
            return
        jeu.pb.tick(1)
    raise AssertionError(f"le redessin apres {nom} ne finit pas (file : {jeu.lire('hFileLec')}, {jeu.lire('hFileEcr')})")


def _b(jeu):
    """B, et le carnet est resté ouvert ?"""
    toucher(jeu, "B")
    return ouvert(jeu)


def ouvert(jeu):
    return jeu.lire("hCarnet") == 1


def ouvrir_page(jeu, ram=None):
    """Ouvre le carnet puis affiche la page Reglages (comme quand on tourne les pages)."""
    ouvrir(jeu)
    appeler(jeu, "CarnetTourner", A=NUMEROS_DE_PAGE["CARNET_PAGE_REGLAGES"])


def demarrer(ram=None, mission=None):
    jeu = Jeu(ram=ram)
    jeu.attendre(200)
    if mission is not None:
        poser_mission(jeu, mission, 1, 0)
    ouvrir_page(jeu)
    return jeu


def lu(jeu, nom):
    return jeu.lire(nom)


def pose(jeu, nom, valeur):
    jeu.pb.memory[jeu.adresse(nom)] = valeur


def ligne(jeu, r):
    return texte(jeu, r, 1)


def curseur(jeu):
    """Les rangees (de la fenetre) ou le curseur est affiche, colonne 1."""
    m = jeu.pb.memory
    return [r for r in range(1, 17) if m[0x9C00 + r * 32 + 1] == SYMBOLES["SYMBOLE_CHOIX"]]


def bloc_perso(ram, copie, num):
    debut = copie + SV["SVC_TAILLE"] + num * SV["SVP_TAILLE"]
    return bytes(ram[debut:debut + SV["SVP_TAILLE"]])


def commun(ram, copie):
    return bytes(ram[copie:copie + SV["SVC_TAILLE"]])


def test_le_menu_s_affiche(v):
    jeu = demarrer()
    v.verifier("page Reglages affichee", lu(jeu, "wCarnetPage"), NUMEROS_DE_PAGE["CARNET_PAGE_REGLAGES"])
    v.verifier("le prenom du heros joue", ligne(jeu, 2).strip(), "Tu es Maximilien")
    v.verifier("Garder, en haut de la liste (T80 : plus de « Changer »)", ligne(jeu, 4)[2:], "Garder la partie")
    v.verifier("Options", ligne(jeu, 6)[2:], "Options")
    v.verifier("Effacer", ligne(jeu, 8)[2:], "Effacer")
    v.verifier("« Changer » n'est plus affiche", [ligne(jeu, r)[2:] for r in range(4, 12)].count("Changer"), 0)
    v.verifier("le curseur est sur « Garder »", curseur(jeu), [4])
    copier_capture(jeu, "T40-carnet-personnages-menu")
    jeu.fin()


def test_la_page_s_appelle_reglages_et_ne_propose_pas_de_changer_de_personnage(v):
    """CARNET3 : la derniere page du carnet s'appelle « Réglages » (son titre est lu dans src/carnet/page6.asm) ; ni le menu ni les
    options ne parlent de changer de personnage ; le son se regle (« Son : oui / non »)."""
    jeu = demarrer()
    titre = titre_de("CARNET_PAGE_REGLAGES")
    v.verifier("le titre de la page est Reglages", titre.strip(), "Réglages")
    v.verifier("l'onglet affiche ce titre", onglet(jeu).strip(), titre.strip())
    menu = " ".join(ligne(jeu, r) for r in range(1, 17)).lower()
    v.verifier("le menu : ni « changer » ni « personnage »", ("changer" in menu, "personnage" in menu), (False, False))
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    options = " ".join(ligne(jeu, r) for r in range(1, 17)).lower()
    v.verifier("les options : le son se regle", "son :" in options, True)
    v.verifier("les options : ni « changer » ni « personnage »", ("changer" in options, "personnage" in options), (False, False))
    copier_capture(jeu, "CARNET3-reglages-options")
    jeu.fin()


def test_les_touches_du_menu(v):
    jeu = demarrer()
    toucher(jeu, "BAS")
    v.verifier("le curseur descend sur Options", curseur(jeu), [6])
    toucher(jeu, "HAUT")
    v.verifier("haut revient a Garder", curseur(jeu), [4])
    toucher(jeu, "HAUT")
    v.verifier("haut depuis Garder : on boucle sur Effacer (T80 : plus de « Changer »)", curseur(jeu), [8])
    toucher(jeu, "BAS")
    v.verifier("bas depuis Effacer : on boucle sur Garder", curseur(jeu), [4])
    page = lu(jeu, "wCarnetPage")
    toucher(jeu, "GAUCHE")
    v.verifier("au menu, gauche tourne la page (charpente)", lu(jeu, "wCarnetPage"), page - 1)
    toucher(jeu, "DROITE")
    v.verifier("au menu, droite la remet (charpente)", lu(jeu, "wCarnetPage"), page)
    toucher(jeu, "B")
    v.verifier("au menu, B ferme le carnet (charpente)", ouvert(jeu), False)
    jeu.fin()


def test_garder_ecrit_la_sauvegarde_hors_mission(v):
    jeu = demarrer()
    toucher(jeu, "A")
    v.verifier("le message", ligne(jeu, 13).strip(), "Partie gardée.")
    ram = jeu.eteindre()
    v.verifier("la signature est dans la copie A", bytes(ram[COPIE_A:COPIE_A + 4]), b"BRIG")
    v.verifier("et dans la copie B", bytes(ram[COPIE_B:COPIE_B + 4]), b"BRIG")
    # pendant une mission : refuse, rien n'est ecrit
    jeu = demarrer(mission=0)
    toucher(jeu, "A")
    v.verifier("mission en cours : le message", (ligne(jeu, 13).strip(), ligne(jeu, 14).strip()), ("Finis d'abord", "ta mission."))
    ram = jeu.eteindre()
    v.verifier("mission en cours : rien n'est ecrit", bytes(ram[COPIE_A:COPIE_A + 4]), b"\0\0\0\0")


def _sauvegarde_riche():
    """Une cartouche avec une partie du gendarme, une collection, et trois autres personnages remplis."""
    jeu = Jeu()
    jeu.attendre(200)
    m = jeu.pb.memory
    for i in range(32):
        m[jeu.adresse("wCollObtenus") + i] = 0xA5     # depuis T28, SauverPartie recopie la collection VIVANTE
    ouvrir_page(jeu)
    toucher(jeu, "A")           # Garder
    ram = bytearray(jeu.eteindre())
    for copie in (COPIE_A, COPIE_B):
        for num in (1, 2, 3):
            debut = copie + SV["SVC_TAILLE"] + num * SV["SVP_TAILLE"]
            ram[debut:debut + SV["SVP_TAILLE"]] = bytes([0x30 + num]) * SV["SVP_TAILLE"]
    return bytes(ram)


def _aller_a(jeu, cible):
    """Descend le curseur de la liste jusqu'a la ligne `cible` (au plus 5 pressions : sinon la ligne n'existe pas)."""
    for _ in range(5):
        if lu(jeu, "wP6Cur") == cible:
            return
        toucher(jeu, "BAS")
    raise AssertionError(f"la ligne {cible} n'existe pas dans cet ecran (mode {lu(jeu, 'wP6Mode')})")


def _vers_effacer(jeu, cible):
    """Du menu : Effacer, puis le personnage `cible`, jusqu'a la premiere confirmation."""
    _aller_a(jeu, 2)                        # la ligne « Effacer » (T80 : Garder 0, Options 1, Effacer 2)
    toucher(jeu, "A")
    _aller_a(jeu, cible)
    toucher(jeu, "A")


def test_effacer_demande_deux_confirmations_curseur_sur_non(v):
    ram = _sauvegarde_riche()
    jeu = demarrer(ram=ram)
    _aller_a(jeu, 2)
    toucher(jeu, "A")
    v.verifier("« Effacer lequel ? »", ligne(jeu, 2).strip(), "Effacer lequel ?")
    v.verifier("le curseur part sur le personnage joue", lu(jeu, "wP6Cur"), HEROS_JOUE_DEFAUT)
    copier_capture(jeu, "T40-carnet-personnages-effacer-choix")
    toucher(jeu, "GAUCHE")
    v.verifier("gauche est prise (la page ne tourne pas)", lu(jeu, "wCarnetPage"), NUMEROS_DE_PAGE["CARNET_PAGE_REGLAGES"])
    v.verifier("le sous-menu est toujours la", lu(jeu, "wP6Mode"), OPT["P6_CHOIX"])
    _aller_a(jeu, HEROS["HEROS_ROUXY"])
    toucher(jeu, "A")
    v.verifier("1re confirmation", lu(jeu, "wP6Mode"), OPT["P6_CONF1"])
    v.verifier("1re confirmation : curseur sur Non", lu(jeu, "wP6Cur"), 0)
    v.verifier("elle nomme le personnage", ligne(jeu, 5)[2:], "Rouxy")
    copier_capture(jeu, "T40-carnet-personnages-confirmation-1")
    toucher(jeu, "BAS")
    toucher(jeu, "A")           # Oui
    v.verifier("2e confirmation", lu(jeu, "wP6Mode"), OPT["P6_CONF2"])
    v.verifier("2e confirmation : curseur de nouveau sur Non", lu(jeu, "wP6Cur"), 0)
    v.verifier("elle dit « C'est definitif »", ligne(jeu, 2).strip(), "C'est définitif !")
    copier_capture(jeu, "T40-carnet-personnages-confirmation-2")
    toucher(jeu, "A")           # Non
    v.verifier("Non : retour au menu", lu(jeu, "wP6Mode"), OPT["P6_MENU"])
    v.verifier("... sur la ligne Effacer", curseur(jeu), [8])
    ram2 = jeu.eteindre()
    v.verifier("rien n'a ete efface (copie A)", bytes(ram2[COPIE_A:COPIE_A + SV["SAUVE_TAILLE"]]),
               ram[COPIE_A:COPIE_A + SV["SAUVE_TAILLE"]])
    v.verifier("rien n'a ete efface (copie B)", bytes(ram2[COPIE_B:COPIE_B + SV["SAUVE_TAILLE"]]),
               ram[COPIE_B:COPIE_B + SV["SAUVE_TAILLE"]])


def test_B_annule_chaque_confirmation(v):
    ram = _sauvegarde_riche()
    jeu = demarrer(ram=ram)
    _vers_effacer(jeu, HEROS["HEROS_ROUXY"])
    v.verifier("B depuis la 1re confirmation : le menu", (_b(jeu), lu(jeu, "wP6Mode")), (True, OPT["P6_MENU"]))
    _vers_effacer(jeu, HEROS["HEROS_ROUXY"])
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    v.verifier("B depuis la 2e confirmation : le menu", (_b(jeu), lu(jeu, "wP6Mode")), (True, OPT["P6_MENU"]))
    toucher(jeu, "B")
    v.verifier("B depuis le menu : a la charpente, qui ferme", ouvert(jeu), False)
    ram2 = jeu.eteindre()
    v.verifier("rien n'a ete efface", bytes(ram2[COPIE_A:COPIE_A + SV["SAUVE_TAILLE"]]),
               ram[COPIE_A:COPIE_A + SV["SAUVE_TAILLE"]])


def test_effacer_un_autre_personnage_garde_la_collection_et_les_autres(v):
    ram = _sauvegarde_riche()
    jeu = demarrer(ram=ram)
    _vers_effacer(jeu, HEROS["HEROS_EDUCATRICE"])
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    v.verifier("apres le oui : le menu", lu(jeu, "wP6Mode"), OPT["P6_MENU"])
    v.verifier("le message", ligne(jeu, 13).strip(), "Aventure effacée.")
    ram2 = jeu.eteindre()
    for nom, copie in (("A", COPIE_A), ("B", COPIE_B)):
        v.verifier(f"copie {nom} : le personnage efface est a zero",
                   bloc_perso(ram2, copie, HEROS["HEROS_EDUCATRICE"]), bytes(SV["SVP_TAILLE"]))
        v.verifier(f"copie {nom} : le bloc commun (la collection) est intact",
                   commun(ram2, copie), commun(ram, copie))
        for autre in (HEROS["HEROS_GENDARME"], HEROS["HEROS_ELEVE"], HEROS["HEROS_ROUXY"]):
            v.verifier(f"copie {nom} : le personnage {autre} est intact",
                       bloc_perso(ram2, copie, autre), bloc_perso(ram, copie, autre))
    # et la partie se relit encore (la collection est la)
    jeu = Jeu(ram=ram2)
    jeu.attendre(200)
    v.verifier("apres extinction : la collection se relit",
               jeu.pb.memory[jeu.adresse("wCollObtenus")], 0xA5)
    jeu.fin()


def test_effacer_le_personnage_joue_repart_de_zero_sans_perdre_la_collection(v):
    ram = _sauvegarde_riche()
    jeu = demarrer(ram=ram)
    m = jeu.pb.memory
    drap = jeu.adresse("wDrapeaux")
    nb_perdus = (PLAGES["PLAGE_MOTEUR_COMMUN_DEBUT"] + PLAGES["PLAGE_MOTEUR_COMMUN_NB"]) // 8
    m[drap] = 0xFF                      # T71 : un drapeau du jalon 1 est COMMUN aux quatre : il doit rester aussi
    m[drap + nb_perdus] = 0xFF          # un drapeau commun (evenements, coffres) : doit rester
    pose(jeu, "wPointsMission", 7)
    poser_mission(jeu, 0, 1, 0)
    _vers_effacer(jeu, HEROS_JOUE_DEFAUT)
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    v.verifier("T71 : les drapeaux du jalon 1 (communs) restent", m[drap], 0xFF)
    v.verifier("les drapeaux communs restent", m[drap + nb_perdus], 0xFF)
    v.verifier("plus de mission", lu(jeu, "wMissionEnCours"), AUCUNE)
    v.verifier("plus de points", lu(jeu, "wPointsMission"), 0)
    ram2 = jeu.eteindre()
    v.verifier("la collection est intacte (copie A)", bytes(ram2[COPIE_A + SV["SVC_COLLECTION"]:COPIE_A + SV["SVC_COLLECTION"] + 32]),
               bytes([0xA5]) * 32)
    v.verifier("la collection est intacte (copie B)", bytes(ram2[COPIE_B + SV["SVC_COLLECTION"]:COPIE_B + SV["SVC_COLLECTION"] + 32]),
               bytes([0xA5]) * 32)
    for num in (1, 2, 3):
        v.verifier(f"le personnage {num} n'est pas touche", bloc_perso(ram2, COPIE_A, num), bloc_perso(ram, COPIE_A, num))
    jeu = Jeu(ram=ram2)
    jeu.attendre(200)
    v.verifier("la partie se relit : la collection est la",
               jeu.pb.memory[jeu.adresse("wCollObtenus")], 0xA5)
    v.verifier("... et rien de la mission d'avant", lu(jeu, "wMissionEnCours"), AUCUNE)
    jeu.fin()


def _page_options(jeu):
    toucher(jeu, "BAS")
    toucher(jeu, "A")


def test_options_son_et_eclairs_sont_relus_apres_extinction(v):
    v.verifier("T45 garde le bit 2 pour les eclairs", ECLAIRS, 2)
    jeu = demarrer()
    v.verifier("au demarrage : son oui", lu(jeu, "wSonCoupe"), 0)
    v.verifier("au demarrage : eclairs oui", lu(jeu, "wCoffreEclairs"), 1)
    _page_options(jeu)
    v.verifier("l'ecran des options", lu(jeu, "wP6Mode"), OPT["P6_OPTIONS"])
    v.verifier("ligne son", ligne(jeu, 5)[2:], "Son : oui")
    v.verifier("ligne eclairs", ligne(jeu, 7)[2:], "Éclairs : oui")
    copier_capture(jeu, "T40-carnet-personnages-options")
    toucher(jeu, "A")           # son : non
    v.verifier("A sur Son : le son est coupe", lu(jeu, "wSonCoupe"), 1)
    v.verifier("la ligne suit", ligne(jeu, 5)[2:], "Son : non")
    toucher(jeu, "BAS")
    toucher(jeu, "DROITE")      # eclairs : non (droite change aussi)
    v.verifier("droite sur Eclairs : plus d'eclairs", lu(jeu, "wCoffreEclairs"), 0)
    v.verifier("la ligne suit", ligne(jeu, 7)[2:], "Éclairs : non")
    ram = jeu.eteindre()
    octet = ram[COPIE_A + SV["SVC_OPTIONS"]]
    v.verifier("SVC_OPTIONS : son coupe, plus d'eclairs, deja regle",
               octet, (1 << OPT["OPT_BIT_SON_COUPE"]) | (1 << OPT["OPT_BIT_POSEES"]))
    v.verifier("le bit des eclairs est a 0 (bit 2)", octet & (1 << ECLAIRS), 0)
    jeu = Jeu(ram=ram)
    jeu.attendre(200)
    v.verifier("apres extinction : son coupe", lu(jeu, "wSonCoupe"), 1)
    v.verifier("apres extinction : plus d'eclairs", lu(jeu, "wCoffreEclairs"), 0)
    # on remet les eclairs : le bit 2 se leve
    ouvrir_page(jeu)
    _page_options(jeu)
    toucher(jeu, "BAS")
    toucher(jeu, "A")
    ram = jeu.eteindre()
    v.verifier("eclairs remis : le bit 2 est leve", ram[COPIE_A + SV["SVC_OPTIONS"]] & (1 << ECLAIRS), 1 << ECLAIRS)
    jeu = Jeu(ram=ram)
    jeu.attendre(200)
    v.verifier("relu : eclairs oui, son non", (lu(jeu, "wCoffreEclairs"), lu(jeu, "wSonCoupe")), (1, 1))
    jeu.fin()


def test_les_options_ne_cassent_pas_les_autres_bits_et_retour_revient_au_menu(v):
    jeu = demarrer()
    pose(jeu, "wSauveCommun", 0)        # (le tampon est ecrit par OptionsRanger : on prepare un bit de vitesse)
    jeu.pb.memory[jeu.adresse("wSauveCommun") + SV["SVC_OPTIONS"]] = 0b01000011
    _page_options(jeu)
    toucher(jeu, "A")
    octet = jeu.pb.memory[jeu.adresse("wSauveCommun") + SV["SVC_OPTIONS"]]
    v.verifier("les bits de vitesse et les bits libres ne bougent pas", octet & 0b01110011, 0b01000011)
    toucher(jeu, "BAS")
    toucher(jeu, "BAS")
    v.verifier("Retour : le curseur y est", curseur(jeu), [9])
    toucher(jeu, "A")
    v.verifier("A sur Retour : le menu, sur la ligne Options", (lu(jeu, "wP6Mode"), curseur(jeu)), (OPT["P6_MENU"], [6]))
    _page_options(jeu)
    v.verifier("B dans les options : le menu", (_b(jeu), lu(jeu, "wP6Mode")), (True, OPT["P6_MENU"]))
    jeu.fin()


def test_start_ferme_toujours_le_carnet_et_la_page_repart_du_menu(v):
    jeu = demarrer()
    for etape in ("menu", "options", "choix", "confirmation"):
        if etape == "options":
            _aller_a(jeu, 1)
            toucher(jeu, "A")
        elif etape in ("choix", "confirmation"):
            _aller_a(jeu, 2)
            toucher(jeu, "A")
            if etape == "confirmation":
                toucher(jeu, "A")
        mode = lu(jeu, "wP6Mode")
        toucher(jeu, "START")
        v.verifier(f"Start ferme le carnet ({etape}, mode {mode})", ouvert(jeu), False)
        v.verifier(f"la page est remise au menu ({etape})", (lu(jeu, "wP6Mode"), lu(jeu, "wP6Cur")), (OPT["P6_MENU"], 0))   # T80 : ligne 0 = « Garder »
        ouvrir_page(jeu)
    jeu.fin()


def test_la_partie_neuve_garde_ses_valeurs_d_origine(v):
    jeu = Jeu()
    jeu.attendre(200)
    v.verifier("son oui", lu(jeu, "wSonCoupe"), 0)
    v.verifier("eclairs oui", lu(jeu, "wCoffreEclairs"), 1)
    jeu.fin()


def test_la_page_se_compose_quand_la_memoire_n_est_pas_videe_au_demarrage(v):
    """T96 : PyBoy remplit la memoire de travail de zeros, mais une vraie console et mGBA y laissent un motif ($FF
    en partie). La page Personnages ne mettait pas ses variables a zero : wP6Mode valait $FF, la page sautait dans une
    table de 8 entrees et le jeu partait dans la memoire de travail (mesure dans mGBA). Ici la memoire est REMPLIE de
    $FF avant le premier tour : apres le demarrage, la page doit etre au menu et se dessiner."""
    from outils import Jeu as _Jeu
    jeu = _Jeu()
    m = jeu.pb.memory
    for adresse in range(0xC000, 0xE000):
        m[adresse] = 0xFF
    jeu.attendre(200)
    for nom in ("wP6Mode", "wP6Cur", "wP6Cible", "wP6Msg", "wP6Rendu", "wP6Boite", "wP6Direct", "wP6PalDark"):
        v.verifier(f"{nom} est a zero apres le demarrage", lu(jeu, nom), 0)
    ouvrir_page(jeu)
    v.verifier("page Reglages affichee", lu(jeu, "wCarnetPage"), NUMEROS_DE_PAGE["CARNET_PAGE_REGLAGES"])
    v.verifier("le menu est dessine", ligne(jeu, 2).strip().startswith("Tu es"), True)
    v.verifier("le carnet est toujours ouvert", ouvert(jeu), True)
    jeu.fin()
