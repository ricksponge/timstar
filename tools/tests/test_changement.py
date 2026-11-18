"""T38 : changer de personnage en cours de jeu (src/changement.asm ; page Personnages de src/carnet/page6.asm).

T80 : la ligne « Changer » n'est plus au menu du carnet (un seul personnage jouable), mais son mecanisme reste : c'est celui
des scenes d'empathie. Le test pose donc la page dans l'etat ou « Changer » la mettait (ouvrir_la_liste) ; tout le reste se
joue avec les VRAIES touches : Start ouvre le carnet, gauche va a la page Personnages (la derniere), haut / bas choisissent,
A valide. Rien n'est appele a la main, sauf pour LIRE (EstLibre).

On verifie :
 - l'aller-retour gendarme -> Rouxy -> gendarme : chacun retrouve SA place, SON episode, SES coffres, SES etapes de
   missions ; les drapeaux (communs) et la collection ne bougent pas ; Rouxy, jamais joue, repart de son point de retour ;
 - le changement est refuse pendant une mission, et ne touche a rien ;
 - un endroit garde devenu inaccessible (ecran inconnu, case bloquee) renvoie au point de retour, SANS perdre l'episode ;
 - un bloc abime dans la copie A est repris dans la copie B ;
 - l'ecran de choix relit l'episode et les coffres du personnage lance (sans cela, les garder les ecraserait).
Aucun numero du jeu n'est recopie : etats, touches, octets de sauvegarde, personnages sont lus dans src/.
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes
from test_carnet import NUMEROS_DE_PAGE, poser_mission, copier_capture, AUCUNE, texte
from test_ecran import appeler

SRC = os.path.join(RACINE, "src")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+|X_MAX|Y_MAX|DIR_[A-Z]+")
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SV[CP]_[A-Z_]+|SAUVE_[A-Z_]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
EPI = lire_constantes(os.path.join(SRC, "episode.asm"), r"EPISODE_AUCUN|EPISODES_OCTETS")
MIS = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSIONS_MAX|MISSION_FINIE")
P6 = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"P6_[A-Z0-9_]+")
CHG = lire_constantes(os.path.join(SRC, "changement.asm"), r"PR_TAILLE")
SAUVE = lire_constantes(os.path.join(SRC, "sauvegarde.asm"), r"DEPART_[XY]")
COPIE_A = SV["SAUVE_COPIE_A"] - 0xA000
COPIE_B = SV["SAUVE_COPIE_B"] - 0xA000
GENDARME, ELEVE, EDUCATRICE, ROUXY = (HEROS[n] for n in ("HEROS_GENDARME", "HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY"))
SV_NB_HEROS = HEROS["HEROS_NB"]
PAGE6 = NUMEROS_DE_PAGE["CARNET_PAGE_PERSONNAGES"]


# ------------------------------------------------------------------ petits outils
def lu(jeu, nom, i=0):
    return jeu.pb.memory[jeu.adresse(nom) + i]


def pose(jeu, nom, valeur, i=0):
    jeu.pb.memory[jeu.adresse(nom) + i] = valeur


def file_vide(jeu, limite=80):
    """Attend que la file d'ecritures video soit vide : la page se redessine par la file (32 cases par image) et le jeu
    ne lit pas les touches tant qu'il attend. Une touche pressee avant serait perdue."""
    for _ in range(limite):
        if lu(jeu, "hFileLec") == lu(jeu, "hFileEcr"):
            return
        jeu.pb.tick(1)
    raise AssertionError("la file d'ecritures video ne se vide pas")


def appuyer(jeu, touche):
    jeu.tenir(touche, 2)
    file_vide(jeu)
    jeu.attendre(3)


def vers_la_page(jeu):
    """Start ouvre le carnet ; gauche depuis la page 1 va a la derniere page (Personnages)."""
    jeu.tenir("start", 3)
    jeu.attendre(40)
    assert lu(jeu, "hEtat") == ETATS["ETAT_CARNET"], "le carnet ne s'est pas ouvert"
    jeu.tenir("left", 2)
    jeu.attendre(40)
    assert lu(jeu, "wCarnetPage") == PAGE6, f"on n'est pas a la page Personnages ({lu(jeu, 'wCarnetPage')})"


def attendre_fin(jeu, limite=150):
    """Attend la fin du changement : le jeu est en exploration et le carnet est ferme."""
    for _ in range(limite):
        jeu.pb.tick(1)
        if lu(jeu, "hEtat") == ETATS["ETAT_EXPLORATION"] and lu(jeu, "hCarnet") == 0:
            jeu.attendre(10)
            return
    raise AssertionError(f"le changement n'est pas fini apres {limite} images (hEtat = {lu(jeu, 'hEtat')}, hCarnet = {lu(jeu, 'hCarnet')})")


def ouvrir_la_liste(jeu):
    """T80 : la ligne « Changer » n'est plus au menu (un seul personnage jouable). Son mecanisme reste (scenes d'empathie) :
    le test met la page dans l'etat ou « Changer » la mettait (liste des personnages, curseur sur un AUTRE que le joueur)
    puis joue avec les vraies touches."""
    assert lu(jeu, "wP6Mode") == P6["P6_MENU"]
    pose(jeu, "wP6Mode", P6["P6_QUI"])
    pose(jeu, "wP6Cur", (lu(jeu, "wHerosJoue") + 1) & (SV_NB_HEROS - 1))


def changer_vers(jeu, cible):
    """Du jeu en exploration : le carnet, la page Personnages, la liste (T80 : posee a la main), le personnage `cible`, Oui."""
    vers_la_page(jeu)
    ouvrir_la_liste(jeu)
    for _ in range(4):
        if lu(jeu, "wP6Cur") == cible:
            break
        appuyer(jeu, "down")
    assert lu(jeu, "wP6Cur") == cible
    appuyer(jeu, "a")
    assert lu(jeu, "wP6Mode") == P6["P6_JOUER"], "« Jouer avec » ne s'est pas ouvert"
    appuyer(jeu, "a")                                   # le curseur est sur « Oui »
    attendre_fin(jeu)


def somme(bloc):
    n = SV["SVP_SOMME"]
    return sum(bloc[:n]) & 0xFFFF


def poser_somme(ram, copie, num):
    debut = copie + SV["SVC_TAILLE"] + num * SV["SVP_TAILLE"]
    s = somme(ram[debut:debut + SV["SVP_TAILLE"]])
    ram[debut + SV["SVP_SOMME"]] = s & 0xFF
    ram[debut + SV["SVP_SOMME"] + 1] = s >> 8


def ram_de_depart():
    """Une cartouche avec une partie du gendarme gardee (un bloc commun valable dans les deux copies)."""
    jeu = Jeu()
    jeu.attendre(200)
    appeler(jeu, "SauverPartie")
    return bytearray(jeu.eteindre())


def ecrire_bloc(ram, num, copies=(COPIE_A, COPIE_B), **champs):
    """Un bloc de personnage fabrique a la main (etat EN_COURS), somme juste, dans les copies voulues.
    champs : ecran, x, y, regard, episodes (4 octets), coffres."""
    for copie in copies:
        debut = copie + SV["SVC_TAILLE"] + num * SV["SVP_TAILLE"]
        ram[debut:debut + SV["SVP_TAILLE"]] = bytes(SV["SVP_TAILLE"])
        ram[debut + SV["SVP_ETAT"]] = SV["SVP_EN_COURS"]
        ram[debut + SV["SVP_ECRAN"]] = champs.get("ecran", 0)
        ram[debut + SV["SVP_X"]] = champs.get("x", SAUVE["DEPART_X"])
        ram[debut + SV["SVP_Y"]] = champs.get("y", SAUVE["DEPART_Y"])
        ram[debut + SV["SVP_REGARD"]] = champs.get("regard", 0)
        ram[debut + SV["SVP_EPISODE_NUM"]] = EPI["EPISODE_AUCUN"]
        for i, b in enumerate(champs.get("episodes", (0, 0, 0, 0))):
            ram[debut + SV["SVP_EPISODES"] + i] = b
        ram[debut + SV["SVP_COFFRES"]] = champs.get("coffres", 0)
        poser_somme(ram, copie, num)


def lire_point_de_retour(jeu, heros):
    """TablePointsRetour est en banque BANQUE_EPISODES : on la lit dans la cartouche, pas dans la memoire visible."""
    banque, adr = jeu.symboles["TablePointsRetour"]
    rom = open(os.path.join(RACINE, "gendarme.gbc"), "rb").read()
    base = banque * 0x4000 + (adr - 0x4000 if banque else adr)
    return tuple(rom[base + heros * CHG["PR_TAILLE"] + i] for i in range(4))


# ------------------------------------------------------------------ les tests
def test_aller_retour_gendarme_rouxy_gendarme(v):
    jeu = Jeu()
    jeu.attendre(200)
    v.verifier("on commence par le gendarme", lu(jeu, "wHerosJoue"), GENDARME)
    # ce qui est a TOUT LE MONDE
    pose(jeu, "wDrapeaux", 0x5A, 0)
    pose(jeu, "wDrapeaux", 0x81, 1)
    pose(jeu, "wCollObtenus", 0xA5, 0)
    pose(jeu, "wCollObtenus", 0x3C, 31)
    pose(jeu, "wCollJetons", 7)
    # ce qui est PROPRE au gendarme
    pose(jeu, "wEpisodesTermines", 0x05, 0)
    pose(jeu, "wCollCoffres", 3, GENDARME)
    pose(jeu, "wCollRetard", 2, GENDARME)
    pose(jeu, "wMissionEtapes", MIS["MISSION_FINIE"], 1)
    pose(jeu, "wMissionNiveaux", 3, 1)
    jeu.tenir("left", 12)
    jeu.attendre(5)
    place_g = jeu.position()
    regard_g = lu(jeu, "hDirection")
    v.verifier("le gendarme a bouge de son depart", place_g != (SAUVE["DEPART_X"], SAUVE["DEPART_Y"]), True)

    changer_vers(jeu, ROUXY)
    v.verifier("Rouxy est joue", lu(jeu, "wHerosJoue"), ROUXY)
    v.verifier("son bloc est charge", lu(jeu, "wSauveNum"), ROUXY)
    v.verifier("exploration, carnet ferme", (lu(jeu, "hEtat"), lu(jeu, "hCarnet")), (ETATS["ETAT_EXPLORATION"], 0))
    v.verifier("jamais joue : il repart de son point de retour", lu(jeu, "wChgRetour"), 1)
    v.verifier("sa place est celle du point de retour (ecran, x, y, regard)",
               (lu(jeu, "wEcranNum"), *jeu.position(), lu(jeu, "hDirection")), lire_point_de_retour(jeu, ROUXY))
    v.verifier("les drapeaux communs sont gardes", (lu(jeu, "wDrapeaux", 0), lu(jeu, "wDrapeaux", 1)), (0x5A, 0x81))
    v.verifier("la collection est gardee", (lu(jeu, "wCollObtenus", 0), lu(jeu, "wCollObtenus", 31), lu(jeu, "wCollJetons")), (0xA5, 0x3C, 7))
    v.verifier("Rouxy n'a pas les episodes du gendarme",
               [lu(jeu, "wEpisodesTermines", i) for i in range(EPI["EPISODES_OCTETS"])], [0] * EPI["EPISODES_OCTETS"])
    v.verifier("... ni son episode en cours", lu(jeu, "wEpisodeEnCours"), EPI["EPISODE_AUCUN"])
    v.verifier("... ni ses coffres", (lu(jeu, "wCollCoffres", ROUXY), lu(jeu, "wCollRetard", ROUXY)), (0, 0))
    v.verifier("... ni ses etapes de missions", (lu(jeu, "wMissionEtapes", 1), lu(jeu, "wMissionNiveaux", 1)), (0, 0))
    v.verifier("les coffres du gendarme restent a sa place", (lu(jeu, "wCollCoffres", GENDARME), lu(jeu, "wCollRetard", GENDARME)), (3, 2))
    jeu.photo("T38-rouxy-apres-changement")
    copier_capture(jeu, "T38-changement-rouxy")
    # Rouxy joue un peu : il bouge, et a SES marques
    jeu.tenir("right", 10)
    jeu.attendre(5)
    place_r = jeu.position()
    regard_r = lu(jeu, "hDirection")
    pose(jeu, "wEpisodesTermines", 0x0A, 1)
    pose(jeu, "wCollCoffres", 2, ROUXY)
    pose(jeu, "wMissionEtapes", MIS["MISSION_FINIE"], 5)
    pose(jeu, "wDrapeaux", 0x11, 2)

    changer_vers(jeu, GENDARME)
    v.verifier("le gendarme est de retour", (lu(jeu, "wHerosJoue"), lu(jeu, "wSauveNum")), (GENDARME, GENDARME))
    v.verifier("il revient la ou on l'avait laisse (endroit garde, pas le point de retour)", lu(jeu, "wChgRetour"), 0)
    v.verifier("... a sa place", jeu.position(), place_g)
    v.verifier("... et il regarde du meme cote", lu(jeu, "hDirection"), regard_g)
    v.verifier("ses episodes termines", lu(jeu, "wEpisodesTermines", 0), 0x05)
    v.verifier("ses coffres", (lu(jeu, "wCollCoffres", GENDARME), lu(jeu, "wCollRetard", GENDARME)), (3, 2))
    v.verifier("ses etapes de missions, pas celles de Rouxy",
               (lu(jeu, "wMissionEtapes", 1), lu(jeu, "wMissionEtapes", 5), lu(jeu, "wMissionNiveaux", 1)),
               (MIS["MISSION_FINIE"], 0, 3))
    v.verifier("les drapeaux communs : ceux du gendarme ET ceux de Rouxy",
               (lu(jeu, "wDrapeaux", 0), lu(jeu, "wDrapeaux", 1), lu(jeu, "wDrapeaux", 2)), (0x5A, 0x81, 0x11))
    v.verifier("la collection est la", (lu(jeu, "wCollObtenus", 0), lu(jeu, "wCollObtenus", 31), lu(jeu, "wCollJetons")), (0xA5, 0x3C, 7))
    jeu.photo("T38-gendarme-retour")
    copier_capture(jeu, "T38-changement-retour-gendarme")

    # et Rouxy, une seconde fois : il retrouve SA place cette fois
    changer_vers(jeu, ROUXY)
    v.verifier("Rouxy revient a sa place", (jeu.position(), lu(jeu, "hDirection"), lu(jeu, "wChgRetour")), (place_r, regard_r, 0))
    v.verifier("... avec ses episodes, ses coffres, ses etapes",
               (lu(jeu, "wEpisodesTermines", 1), lu(jeu, "wCollCoffres", ROUXY), lu(jeu, "wMissionEtapes", 5), lu(jeu, "wMissionEtapes", 1)),
               (0x0A, 2, MIS["MISSION_FINIE"], 0))
    # la cartouche : les deux blocs et le commun sont la, chacun a sa place
    ram = jeu.eteindre()
    for nom, copie in (("A", COPIE_A), ("B", COPIE_B)):
        b0 = copie + SV["SVC_TAILLE"] + GENDARME * SV["SVP_TAILLE"]
        b3 = copie + SV["SVC_TAILLE"] + ROUXY * SV["SVP_TAILLE"]
        v.verifier(f"copie {nom} : coffres du gendarme", ram[b0 + SV["SVP_COFFRES"]], 3)
        v.verifier(f"copie {nom} : coffres de Rouxy", ram[b3 + SV["SVP_COFFRES"]], 2)
        v.verifier(f"copie {nom} : le dernier joue est Rouxy", ram[copie + SV["SVC_DERNIER"]], ROUXY)
        v.verifier(f"copie {nom} : l'endroit du gendarme", (ram[b0 + SV["SVP_X"]], ram[b0 + SV["SVP_Y"]]), place_g)
        v.verifier(f"copie {nom} : la collection (bloc commun)", ram[copie + SV["SVC_COLLECTION"]], 0xA5)


def test_le_changement_est_refuse_pendant_une_mission(v):
    jeu = Jeu()
    jeu.attendre(200)
    poser_mission(jeu, 0, 1, 0)
    vers_la_page(jeu)
    ouvrir_la_liste(jeu)
    appuyer(jeu, "a")                                   # la liste : un autre personnage
    appuyer(jeu, "a")                                   # « Jouer avec » : Oui (curseur pose sur Oui par le jeu)
    v.verifier("on reste au menu", lu(jeu, "wP6Mode"), P6["P6_MENU"])
    v.verifier("le message", (texte(jeu, 13, 1).strip(), texte(jeu, 14, 1).strip()), ("Finis d'abord", "ta mission."))
    v.verifier("le personnage ne change pas", lu(jeu, "wHerosJoue"), GENDARME)
    v.verifier("le carnet est toujours ouvert", (lu(jeu, "hEtat"), lu(jeu, "hCarnet")), (ETATS["ETAT_CARNET"], 1))
    v.verifier("la mission est toujours la", lu(jeu, "wMissionEnCours") != AUCUNE, True)
    ram = jeu.eteindre()
    v.verifier("rien n'est ecrit dans la cartouche", bytes(ram[COPIE_A:COPIE_A + 4]), b"\0\0\0\0")
    # ChangerHeros elle-meme refuse aussi (retenue 1) : meme si on l'appelle sans passer par la page
    jeu = Jeu()
    jeu.attendre(200)
    poser_mission(jeu, 0, 1, 0)
    r = appeler(jeu, "ChangerHeros", A=ROUXY)
    v.verifier("ChangerHeros refuse pendant une mission (retenue 1)", r["carry"], True)
    v.verifier("... et ne touche a rien", (lu(jeu, "wHerosJoue"), lu(jeu, "hEtat")), (GENDARME, ETATS["ETAT_EXPLORATION"]))
    jeu.fin()


def test_on_ne_change_pas_pour_soi_meme(v):
    jeu = Jeu()
    jeu.attendre(200)
    vers_la_page(jeu)
    ouvrir_la_liste(jeu)
    v.verifier("le curseur part sur un AUTRE personnage", lu(jeu, "wP6Cur") != GENDARME, True)
    while lu(jeu, "wP6Cur") != GENDARME:
        appuyer(jeu, "down")
    appuyer(jeu, "a")
    v.verifier("A sur soi-meme : retour au menu, rien ne change", (lu(jeu, "wP6Mode"), lu(jeu, "wHerosJoue"), lu(jeu, "hEtat")),
               (P6["P6_MENU"], GENDARME, ETATS["ETAT_CARNET"]))
    # B revient d'un cran
    ouvrir_la_liste(jeu)                                # (T80 : la liste est posee a la main)
    appuyer(jeu, "down")
    appuyer(jeu, "a")                                   # un autre personnage : « Jouer avec »
    v.verifier("« Jouer avec »", lu(jeu, "wP6Mode"), P6["P6_JOUER"])
    appuyer(jeu, "b")
    v.verifier("B : la liste, sur le personnage choisi", (lu(jeu, "wP6Mode"), lu(jeu, "wP6Cur")), (P6["P6_QUI"], lu(jeu, "wP6Cible")))
    appuyer(jeu, "b")
    v.verifier("B : le menu, sur sa premiere ligne (« Garder »)", (lu(jeu, "wP6Mode"), lu(jeu, "wP6Cur")), (P6["P6_MENU"], 0))
    ouvrir_la_liste(jeu)
    appuyer(jeu, "down")
    appuyer(jeu, "a")
    appuyer(jeu, "up")                                  # « Non »
    appuyer(jeu, "a")
    v.verifier("Non : retour a la liste, rien ne change", (lu(jeu, "wP6Mode"), lu(jeu, "wHerosJoue")), (P6["P6_QUI"], GENDARME))
    jeu.fin()


def test_un_endroit_garde_inaccessible_renvoie_au_point_de_retour(v):
    ram0 = ram_de_depart()
    jeu = Jeu()
    jeu.attendre(200)
    ecran_inconnu = 255                     # NB_ECRANS_TABLE est bien plus petit : EcranExiste dit non
    v.verifier("l'ecran 255 n'existe pas", appeler(jeu, "EcranExiste", A=ecran_inconnu)["carry"], False)
    jeu.fin()
    # 1. l'ecran n'existe plus : l'eleve repart du point de retour, mais GARDE son episode termine
    ram = bytearray(ram0)
    ecrire_bloc(ram, ELEVE, ecran=ecran_inconnu, x=40, y=40, episodes=(0x07, 0, 0, 0), coffres=4)
    jeu = Jeu(ram=bytes(ram))
    jeu.attendre(200)
    pr = lire_point_de_retour(jeu, ELEVE)
    changer_vers(jeu, ELEVE)
    v.verifier("ecran inconnu : le point de retour", (lu(jeu, "wChgRetour"), lu(jeu, "wEcranNum"), *jeu.position(), lu(jeu, "hDirection")), (1, *pr))
    v.verifier("... et l'episode termine est garde", lu(jeu, "wEpisodesTermines", 0), 0x07)
    v.verifier("... et ses coffres aussi", lu(jeu, "wCollCoffres", ELEVE), 4)
    jeu.fin()
    # 2. l'ecran existe, la case est BLOQUEE : meme chose. On cherche une case bloquee dans l'ecran du point de retour.
    jeu = Jeu(ram=bytes(ram0))
    jeu.attendre(200)
    ecran = pr[0]
    bloquee = None
    for y in range(0, ETATS["Y_MAX"] + 1, 8):
        for x in range(0, ETATS["X_MAX"] + 1, 8):
            r = appeler(jeu, "EstLibre", B=x, C=y)
            if not r["nz"] is False:        # Z = libre ; nz = bloque
                bloquee = (x, y)
                break
        if bloquee:
            break
    v.verifier("on a trouve une case bloquee dans l'ecran du point de retour", bloquee is not None, True)
    jeu.fin()
    ram = bytearray(ram0)
    ecrire_bloc(ram, EDUCATRICE, ecran=ecran, x=bloquee[0], y=bloquee[1], episodes=(0x09, 0, 0, 0))
    jeu = Jeu(ram=bytes(ram))
    jeu.attendre(200)
    pr2 = lire_point_de_retour(jeu, EDUCATRICE)
    changer_vers(jeu, EDUCATRICE)
    v.verifier("case bloquee : le point de retour", (lu(jeu, "wChgRetour"), *jeu.position()), (1, pr2[1], pr2[2]))
    v.verifier("... et l'episode termine est garde", lu(jeu, "wEpisodesTermines", 0), 0x09)
    # 3. un endroit bon : on y est, sans passer par le point de retour
    jeu.fin()
    ram = bytearray(ram0)
    ecrire_bloc(ram, EDUCATRICE, ecran=ecran, x=pr2[1], y=pr2[2], regard=ETATS["DIR_DROITE"], episodes=(0x09, 0, 0, 0))
    jeu = Jeu(ram=bytes(ram))
    jeu.attendre(200)
    changer_vers(jeu, EDUCATRICE)
    v.verifier("endroit libre : on y est, du bon cote",
               (lu(jeu, "wChgRetour"), *jeu.position(), lu(jeu, "hDirection")), (0, pr2[1], pr2[2], ETATS["DIR_DROITE"]))
    jeu.fin()


def test_un_bloc_abime_dans_la_copie_a_est_repris_dans_la_copie_b(v):
    ram = ram_de_depart()
    ecrire_bloc(ram, ELEVE, x=48, y=48, episodes=(0x21, 0, 0, 0), coffres=6)
    debut_a = COPIE_A + SV["SVC_TAILLE"] + ELEVE * SV["SVP_TAILLE"]
    ram[debut_a + SV["SVP_COFFRES"]] ^= 0xFF            # un octet change : la somme de la copie A ne colle plus
    jeu = Jeu(ram=bytes(ram))
    jeu.attendre(200)
    changer_vers(jeu, ELEVE)
    v.verifier("repris dans la copie B : episodes et coffres", (lu(jeu, "wEpisodesTermines", 0), lu(jeu, "wCollCoffres", ELEVE)), (0x21, 6))
    # abime des DEUX cotes : « jamais joue », sans toucher aux autres
    for copie in (COPIE_A, COPIE_B):
        d = copie + SV["SVC_TAILLE"] + ELEVE * SV["SVP_TAILLE"]
        ram[d + SV["SVP_COFFRES"]] ^= 0x55
    jeu.fin()
    jeu = Jeu(ram=bytes(ram))
    jeu.attendre(200)
    changer_vers(jeu, ELEVE)
    v.verifier("abime des deux cotes : jamais joue, au point de retour",
               (lu(jeu, "wChgRetour"), lu(jeu, "wEpisodesTermines", 0), lu(jeu, "wCollCoffres", ELEVE)), (1, 0, 0))
    jeu.fin()


def test_l_ecran_de_choix_relit_l_episode_et_les_coffres(v):
    """Sans ChgApresLecture dans ChLancer, un personnage lance depuis l'ecran de choix a zero coffre et aucun episode
    en memoire : le garder ECRASERAIT ceux de la cartouche."""
    from test_choix_heros import ouvrir_choix, attendre_etat
    ram = ram_de_depart()
    ecrire_bloc(ram, ELEVE, episodes=(0x21, 0, 0, 0), coffres=6)
    for copie in (COPIE_A, COPIE_B):                    # le dernier joue est l'eleve : le curseur du choix part sur lui
        ram[copie + SV["SVC_DERNIER"]] = ELEVE
        n = SV["SVC_SOMME"]
        s = sum(ram[copie:copie + n]) & 0xFFFF
        ram[copie + n], ram[copie + n + 1] = s & 0xFF, s >> 8
    jeu = ouvrir_choix(bytes(ram))
    jeu.tenir("a", 3)
    attendre_etat(jeu, ETATS["ETAT_EXPLORATION"], "l'exploration reprend", v)
    jeu.attendre(20)
    v.verifier("le personnage est joue", lu(jeu, "wHerosJoue"), ELEVE)
    v.verifier("ses coffres sont en memoire", lu(jeu, "wCollCoffres", ELEVE), 6)
    v.verifier("ses episodes termines sont en memoire", lu(jeu, "wEpisodesTermines", 0), 0x21)
    jeu.fin()
