"""B3 : « Carnet a signer » (mission 25, « Le carnet de liaison »), « Lire le panneau » (A14, mission 31) et « Aider Louane » (A15, mission 32),
JOUEES aux vraies touches (meme pilote que test_quatre_coin_recre.py : le heros est Timothee, pose dans l'ecran par la vraie transition d'une porte ;
il MARCHE, parle avec A, lit une zone avec A, repond aux choix). On attend des ETATS du jeu, jamais un nombre d'images au juge.
Les numeros d'ecran, de mission, de drapeau sont LUS dans les sources et dans build/donnees.

Ces trois missions sont LIBRES : aucune ne demande une autre mission ni la fin de la visite (sauf que Louane ouvre d'abord la visite si on ne l'a
jamais commencee). Seule regle gardee : une seule mission a la fois.

Controle « on retire la ligne cle, le test echoue » (mesure a la main : voir tools/orchestration/pr/B3.md) :
  - carnet : la ligne `poser DR_CARNET_PRIS` de Script_CarnetEtagere (sans elle, maman et Rouxy n'arrivent jamais) ;
  - panneau : la ligne `poser DR_AFFICHE_FINI` de Script_AffichePorte (sans elle, la mission ne finit pas) ;
  - Louane : la ligne `poser DR_AIDER_FINI` de Script_AiderLouane (sans elle, la mission ne finit pas).
"""
import os
import re

from outils import RACINE
import test_college as tc
import test_donner_objet as tdo
import test_paquet_a as pa
import test_quatre_coin_recre as qc
import test_visite as tv

FINIE = pa.FINIE
HAUT = pa.HAUT
MAMAN, ROUXY = (12, 8), (12, 8)                    # maman : donnees/ecrans/int-09.txt ; Rouxy : donnees/ecrans/int-10.txt
ETAGERE = tc.pos(14, 6)                            # sous l'etagere de la chambre (declencheur 14 4 2 2), face au haut
AFFICHE = tc.pos(10, 4)                            # sous l'affiche du hall (declencheur 9 2 4 2), face au haut
PORTE_A13 = tc.pos(16, 6)                          # sous la plaque A13 (declencheur 15 1 3 5), face au haut
LOUANE = (12, 10)
FLAGS_CARNET, FLAGS_AFFICHE, FLAGS_AIDER = ("carnet_pris", "carnet_fini"), ("affiche_pris", "affiche_fini"), ("aider_pris", "aider_fini")
AUTRES = ("visite_grille", "visite_lieux", "portes", "cahier", "oser", "plateau", "respire", "sac", "retard", "parler", "quatre", "coin", "recre",
          "sport", "chemin")


def photo(k, nom):
    return {"boite": 1, "nom_boite": nom} if k == 0 else None


def nombre_de_textes(fichier):
    with open(os.path.join(RACINE, "donnees", "textes", fichier), encoding="utf-8") as f:
        return len(re.findall(r"^\[", f.read(), re.M))


# =====================================================================================================================
#  « Carnet a signer » (25) : INT-10 (l'etagere) puis INT-09 (maman et Rouxy)
# =====================================================================================================================
def test_le_carnet_trois_reponses_trois_bonnes(v):
    M = pa.mission("carnet_de_liaison")
    for k, (texte, note) in enumerate((("carnet_maman_mot", 2), ("carnet_maman_rien", 2), ("carnet_maman_ensemble", 3))):
        jeu = qc.debut("INT_10", 9, 15, visite=False)           # libre : la visite n'est pas finie, elle n'est meme pas commencee
        v.verifier("avant : rien n'est commence", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_CARNET)), (0, (False, False)))
        j = tv.lire_a(jeu, ETAGERE, HAUT, photos=photo(k, "B3-carnet-etagere"))
        v.verifier("l'etagere : le carnet, puis maman", tv.commence_par(j, "carnet_etagere"), [])
        v.verifier("mission commencee, etape 2, un point", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 1))
        v.verifier("drapeau carnet_pris leve", pa.flags(jeu, FLAGS_CARNET), (True, False))
        if k == 0:
            pa.agenda(jeu, "B3-carnet-agenda")
        j = tv.lire_a(jeu, ETAGERE, HAUT)
        v.verifier("l'etagere, en cours : le rappel", tv.commence_par(j, "carnet_etagere_rappel"), [])
        # Rouxy : dans la chambre, quand on y revient (presence=carnet_pris) ; maman : dans la piece de vie
        tc.aller_dans(jeu, "INT_10", 9, 15)
        j = tv.parler_a(jeu, ROUXY, photos=photo(k, "B3-carnet-rouxy"))
        v.verifier("Rouxy est la : ouaf", tv.commence_par(j, "carnet_rouxy"), [])
        v.verifier("... Rouxy ne change rien a la mission", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
        tc.aller_dans(jeu, "INT_09", 9, 15)
        j = tv.parler_a(jeu, MAMAN, reponses=[k], photos=photo(k, "B3-carnet-maman"))
        v.verifier(f"maman, reponse {k} : la question, sa reponse, la signature", tv.commence_par(j, "carnet_maman_question", texte, "carnet_maman_fin"), [])
        v.verifier("mission finie, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_CARNET)), (FINIE, 3, (True, True)))
        v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        j = tv.parler_a(jeu, MAMAN)
        v.verifier("apres la mission : bonne nuit", tv.commence_par(j, "carnet_maman_fini"), [])
        tc.aller_dans(jeu, "INT_10", 9, 15)
        j = tv.lire_a(jeu, ETAGERE, HAUT)
        v.verifier("apres la mission : l'etagere", tv.commence_par(j, "carnet_etagere_fini"), [])
        jeu.fin()


def test_le_carnet_sans_la_mission_maman_et_rouxy_ne_sont_pas_la_et_une_seule_mission_a_la_fois(v):
    M = pa.mission("carnet_de_liaison")
    jeu = qc.debut("INT_09", 9, 15, visite=False)
    try:
        tv.aborder(jeu, *MAMAN)
        v.verifier("maman n'est pas dans la piece de vie avant la mission", "elle a parle", "elle ne parle pas")
    except AssertionError:
        v.verifier("maman n'est pas dans la piece de vie avant la mission", True, True)
    tc.aller_dans(jeu, "INT_10", 9, 15)
    try:
        tv.aborder(jeu, *ROUXY)
        v.verifier("Rouxy n'est pas dans la chambre avant la mission", "il a parle", "il ne parle pas")
    except AssertionError:
        v.verifier("Rouxy n'est pas dans la chambre avant la mission", True, True)
    jeu.fin()
    for autre in AUTRES + ("affiche", "aider"):
        jeu = qc.debut("INT_10", 9, 15, visite=False)
        tc.fixer(jeu, autre + "_pris")
        j = tv.lire_a(jeu, ETAGERE, HAUT)
        v.verifier(f"{autre} en cours : l'etagere ne commence rien", tv.commence_par(j, "carnet_occupe"), [])
        v.verifier("... la mission n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_CARNET)), (0, (False, False)))
        jeu.fin()


# =====================================================================================================================
#  « Lire le panneau » (31) : MOU-08 (l'affiche) puis MOU-09 (la porte A13)
# =====================================================================================================================
def test_lire_le_panneau_parcours_et_trois_facons_de_saluer(v):
    M = pa.mission("lire_le_panneau")
    for k, texte in enumerate(("affiche_porte_bonjour", "affiche_porte_merci", "affiche_porte_arrive")):
        jeu = qc.debut("MOU_08", 9, 15, visite=False)           # libre : sans la visite
        j = tv.lire_a(jeu, AFFICHE, HAUT, photos=photo(k, "B3-affiche"))
        v.verifier("OBJETS2 : lire l'affiche ne donne pas encore l'autocollant", tdo.a_l_objet(jeu, tdo.objet("OBJET_EL_AFFICHE")), False)
        v.verifier("l'affiche : le texte, puis la salle", tv.commence_par(j, "affiche_mur"), [])
        v.verifier("mission commencee, etape 2, deux points", (pa.etat(jeu, M), jeu.lire("wMissionEnCours"), jeu.lire("wPointsMission")), (2, M, 2))
        v.verifier("drapeau affiche_pris leve", pa.flags(jeu, FLAGS_AFFICHE), (True, False))
        j = tv.lire_a(jeu, AFFICHE, HAUT)
        v.verifier("l'affiche, en cours : le rappel", tv.commence_par(j, "affiche_mur_rappel"), [])
        if k == 0:
            pa.agenda(jeu, "B3-affiche-agenda")
        tc.aller_dans(jeu, "MOU_09", 16, 15)
        j = tv.lire_a(jeu, PORTE_A13, HAUT, reponses=[k], photos=photo(k, "B3-porte-a13"))
        v.verifier(f"la porte A13, reponse {k} : la voix, la reponse, la fin", tv.commence_par(j, "affiche_porte", texte, "affiche_porte_fin", "affiche_retenir", "objet_recu"), [])
        v.verifier("OBJETS2 : l'autocollant « l'affiche couloir » est dans la collection", tdo.a_l_objet(jeu, tdo.objet("OBJET_EL_AFFICHE")), True)
        v.verifier("mission finie, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_AFFICHE)), (FINIE, 3, (True, True)))
        v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        v.verifier("aucun ecran de plus : on est toujours dans MOU-09", jeu.lire("wEcranNum"), tc.E["MOU_09"])
        j = tv.lire_a(jeu, PORTE_A13, HAUT)
        v.verifier("apres la mission : la plaque A13 d'avant", tv.commence_par(j, "portes_a13"), [])
        tc.aller_dans(jeu, "MOU_08", 9, 15)
        j = tv.lire_a(jeu, AFFICHE, HAUT)
        v.verifier("apres la mission : l'affiche se relit", tv.commence_par(j, "affiche_mur_fini"), [])
        jeu.fin()


def test_lire_le_panneau_la_plaque_a13_reste_celle_des_trois_portes_sans_la_mission(v):
    jeu = qc.debut("MOU_09", 16, 15, visite=False)
    j = tv.lire_a(jeu, PORTE_A13, HAUT)
    v.verifier("sans mission : la plaque A13 d'avant", tv.commence_par(j, "portes_a13"), [])
    v.verifier("... rien n'est commence", pa.flags(jeu, FLAGS_AFFICHE), (False, False))
    tc.fixer(jeu, "portes_pris")                                # « Les trois portes » en cours : la plaque dit sa version de la mission
    j = tv.lire_a(jeu, PORTE_A13, HAUT)
    v.verifier("« Les trois portes » en cours : la plaque de cette mission", tv.commence_par(j, "portes_a13_mission"), [])
    v.verifier("... « Lire le panneau » n'est pas commencee", pa.flags(jeu, FLAGS_AFFICHE), (False, False))
    jeu.fin()


def test_lire_le_panneau_une_seule_mission_a_la_fois(v):
    M = pa.mission("lire_le_panneau")
    for autre in AUTRES + ("carnet", "aider"):
        jeu = qc.debut("MOU_08", 9, 15, visite=False)
        tc.fixer(jeu, autre + "_pris")
        j = tv.lire_a(jeu, AFFICHE, HAUT)
        v.verifier(f"{autre} en cours : l'affiche ne commence rien", tv.commence_par(j, "affiche_occupe"), [])
        v.verifier("... la mission n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_AFFICHE)), (0, (False, False)))
        jeu.fin()


# =====================================================================================================================
#  « Aider Louane » (32) : MOU-05, Louane et son aiguillage
# =====================================================================================================================
def test_aider_louane_trois_reponses_trois_bonnes(v):
    M = pa.mission("aider_louane")
    for k, texte in enumerate(("aider_louane_grille", "aider_louane_cour", "aider_louane_hall")):
        jeu = qc.debut("MOU_05", 9, 13)                       # la visite est finie ici : Louane est « libre »
        v.verifier("avant : rien n'est commence", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_AIDER)), (0, (False, False)))
        v.verifier("OBJETS2 : avant, pas de carte de Louane", tdo.a_l_objet(jeu, tdo.objet("OBJET_ED_CARTE_MASSON")), False)
        j = tv.parler_a(jeu, LOUANE, reponses=[k], photos={"boite": 1, "nom_boite": "B3-louane-peur"} if k == 0 else
                        ({"boite": 3, "nom_boite": "B3-louane-reponse"} if k == 1 else None))
        v.verifier(f"Louane, reponse {k} : la peur, la question, l'explication, le merci",
                   tv.commence_par(j, "aider_louane_debut", "aider_louane_question", texte, "aider_louane_merci", "objet_recu"), [])
        v.verifier("OBJETS2 : la carte de Louane est dans la collection", tdo.a_l_objet(jeu, tdo.objet("OBJET_ED_CARTE_MASSON")), True)
        v.verifier("mission finie, niveau 3, quatre points donnes", (pa.etat(jeu, M), pa.niveau(jeu, M), pa.flags(jeu, FLAGS_AIDER)), (FINIE, 3, (True, True)))
        v.verifier("l'ecran de fin, puis le coffre", j.evenements[:2], ["fin_mission", "coffre"])
        tc.fixer(jeu, "rythme_fini")        # 25 nov. 2026 (episode 9) : « A son rythme » est la derniere offre de Louane ; elle se joue dans test_episode9.py
        j = tv.parler_a(jeu, LOUANE, reponses=[0])
        v.verifier("apres la mission : la Louane d'avant", tv.commence_par(j, "college_louane_parvis", "college_louane_moi_aussi"), [])
        jeu.fin()


def test_aider_louane_libre_la_visite_commencee_suffit_et_la_visite_a_sa_place(v):
    M = pa.mission("aider_louane")
    # visite jamais commencee : Louane l'ouvre, comme avant (script de src/, inchange)
    jeu = qc.debut("MOU_05", 9, 13, visite=False)
    j = tv.parler_a(jeu, LOUANE)
    v.verifier("visite jamais commencee : Louane ouvre la visite", tv.commence_par(j, "visite_louane_debut"), [])
    v.verifier("... et « Aider Louane » n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_AIDER)), (0, (False, False)))
    j = tv.parler_a(jeu, LOUANE)
    v.verifier("visite en cours : Louane parle de la visite (et dit d'aller voir Samia)", tv.commence_par(j, "visite_louane_grille"), [])
    v.verifier("... toujours pas « Aider Louane »", pa.flags(jeu, FLAGS_AIDER), (False, False))
    jeu.fin()
    # visite commencee, premiere mission finie, seconde pas commencee : aucune mission en cours, Louane propose (la fin de la visite n'est pas requise)
    jeu = tv.eleve_chez_maman()
    for n in tv.DRAPEAUX_M1:
        tc.fixer(jeu, n)
    jeu.pb.memory[jeu.adresse("wMissionEtapes") + tv.M1] = FINIE
    tc.aller_dans(jeu, "MOU_05", 9, 13)
    j = tv.parler_a(jeu, LOUANE, reponses=[0])
    v.verifier("visite a mi-chemin, rien en cours : Louane propose « Aider Louane »", tv.commence_par(j, "aider_louane_debut", "aider_louane_question", "aider_louane_grille", "aider_louane_merci", "objet_recu"), [])
    v.verifier("... la mission est finie", (pa.etat(jeu, M), pa.niveau(jeu, M)), (FINIE, 3))
    jeu.fin()


def test_aider_louane_une_seule_mission_a_la_fois_et_on_ne_reste_jamais_bloque(v):
    M = pa.mission("aider_louane")
    for autre in AUTRES + ("carnet", "affiche"):
        jeu = qc.debut("MOU_05", 9, 13, visite=False)           # la visite n'est pas posee finie : le drapeau « pris » de l'autre mission est bien « en cours »
        tc.fixer(jeu, autre + "_pris")
        if autre.startswith("visite_"):                         # la visite elle-meme est en cours : Louane en parle (son script de src/, inchange)
            if autre == "visite_lieux":                         # la seconde mission n'existe qu'apres la premiere
                tc.fixer(jeu, "visite_grille_pris")
                tc.fixer(jeu, "visite_grille_fini")
            j = tv.parler_a(jeu, LOUANE)
            v.verifier(f"{autre} en cours : Louane parle de la visite", tv.commence_par(j, "visite_louane_grille" if autre == "visite_grille" else "visite_louane_apres"), [])
        else:
            j = tv.parler_a(jeu, LOUANE, reponses=[0])           # une autre mission est en cours : la Louane d'avant, la visite n'est pas ouverte non plus
            v.verifier(f"{autre} en cours : Louane ne commence rien, c'est la Louane d'avant", tv.commence_par(j, "college_louane_parvis", "college_louane_moi_aussi"), [])
            v.verifier("... la visite n'est pas ouverte non plus", tc.drapeau(jeu, "visite_grille_pris"), False)
        v.verifier("... « Aider Louane » n'est pas commencee", (pa.etat(jeu, M), pa.flags(jeu, FLAGS_AIDER)), (0, (False, False)))
        jeu.fin()
    # le jeu s'arrete entre la peur et la reponse : « Aider Louane » est prise, pas finie ; Louane repose la question
    jeu = qc.debut("MOU_05", 9, 13)
    tc.fixer(jeu, "aider_pris")
    j = tv.parler_a(jeu, LOUANE, reponses=[2])
    v.verifier("mission prise sans reponse : la question, puis la reponse, puis la fin", tv.commence_par(j, "aider_louane_question", "aider_louane_hall", "aider_louane_merci", "objet_recu"), [])
    jeu.fin()


# =====================================================================================================================
#  Textes, plages, reprise
# =====================================================================================================================
def test_b3_les_textes_les_plages_et_les_titres(v):
    pa.verifier_textes(v, "carnet_", nombre_de_textes("carnet_de_liaison.txt"))
    pa.verifier_textes(v, "affiche_", nombre_de_textes("lire_le_panneau.txt"))
    pa.verifier_textes(v, "aider_louane_", nombre_de_textes("aider_louane.txt"))
    for fichier, attendu in (("carnet_de_liaison", ["carnet_pris", "carnet_fini"]), ("lire_le_panneau", ["affiche_pris", "affiche_fini"]),
                             ("aider_louane", ["aider_pris", "aider_fini"])):
        with open(os.path.join(RACINE, "donnees", "missions", fichier + ".txt"), encoding="utf-8") as f:
            lignes = f.read().splitlines()
        plage = [l for l in lignes if l.startswith("drapeaux ")][0].split()[1:]
        titre = [l for l in lignes if l.startswith("titre ")][0][6:]
        v.verifier(f"{fichier} : la plage", plage, attendu)
        v.verifier(f"{fichier} : le titre tient en 16 caracteres", len(titre) <= 16, True)
    jeu = qc.debut("MOU_05", 9, 13)
    for n in FLAGS_CARNET + FLAGS_AFFICHE + FLAGS_AIDER:
        tc.fixer(jeu, n)
    for n in FLAGS_CARNET + FLAGS_AFFICHE + FLAGS_AIDER:
        tc.fixer(jeu, n, leve=False)
    v.verifier("les drapeaux se baissent un a un", pa.flags(jeu, FLAGS_CARNET + FLAGS_AFFICHE + FLAGS_AIDER), (False,) * 6)
    jeu.fin()
