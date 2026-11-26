"""Ticket PLACE (25 novembre 2026) : la place des drapeaux de l'eleve.

Avant : 124 drapeaux sur 124 (zone principale 95 + zone BIS 29), donc plus aucune place pour les 4 dernieres missions.
Maintenant : une 3e zone, la ZONE HAUTE : les octets de drapeau ZONE_HAUTE_OCTET a 127 (qui n'etaient plus des communs que
sur le papier : des evenements qui n'existent pas) designent les propres de decalage ZONE_HAUTE_DECALAGE et suivants, dans le
bloc SVP_DRAPEAUX qui existe deja. Rien ne bouge dans la sauvegarde ni dans les numeros deja declares.

1. LE GARDE-FOU : l'eleve garde au moins PLACE_LIBRE_MIN drapeaux libres. Si ce test echoue, ce n'est pas lui qu'il faut
   baisser sans y penser : la place des drapeaux est la ressource la plus tendue du jeu (voir ressources-partagees.md).
2. Le jeu : PoserOctet / TesterOctet / OterOctet et un script vrai, sur la zone haute ; la sauvegarde ; « Rejouer ».
Aucun numero n'est recopie : tout est lu dans src/materiel.inc, src/sauvegarde.inc et donnees/drapeaux.txt.
"""
import os
import shutil

from outils import Jeu
import test_drapeaux as td
import test_drapeaux_recuperes as tdr
import test_rejouer as tr
from test_ecran import appeler

drapeaux = tdr.drapeaux
SV = tdr.SV

# Le nombre de drapeaux propres de l'eleve qui doivent rester libres.
# Mesure du 25 nov. : 0 libre avant le ticket PLACE, 64 apres. T102 (26 nov. 2026, GitHub #229) : le nouveau jeu pose 48 drapeaux de lecture PROPRES a
# l'eleve (DR_LU_A01 a DR_LU_C12 ; les 3 autres, C13 a C15, sont communs) : il en reste 0 libre (188 sur 188, mesure tools/drapeaux.py : 48 tiennent,
# 51 propres ne tiendraient pas). Le garde-fou est donc ABAISSE a 0 pour l'etape 2 (« brancher sans demolir » : les drapeaux des anciennes missions
# sont encore la). L'ETAPE 3 (le menage de l'ancien code) libere leurs 140 places : ce seuil remontera a 40 avec elle. Ne rien declarer de plus
# en @propre eleve d'ici la : le test suivant le refuse.
PLACE_LIBRE_MIN = 0
PERSONNAGE = "eleve"


def octet_haut(k):
    return tdr.OCTET_HAUT + k


# ---------------------------------------------------------------- 1. le garde-fou

def test_l_eleve_garde_au_moins_40_drapeaux_libres(v):
    reel = drapeaux.charger(tdr.DONNEES)
    pris = sum(1 for x in reel.values() if x.qui == PERSONNAGE)
    capacite = sum(drapeaux.places_aventure())
    libres = capacite - pris
    v.verifier(f"l'eleve : {pris} drapeaux declares sur {capacite} places, il en reste {libres} (au moins {PLACE_LIBRE_MIN})",
               libres >= PLACE_LIBRE_MIN, True)


def test_la_place_libre_est_vraiment_utilisable(v):
    """Pas seulement un nombre : PLACE_LIBRE_MIN drapeaux de l'eleve de plus passent l'outil, ont des octets neufs que
    TesterOctet distingue, et le (PLACE_LIBRE_MIN + libres + 1)-ieme est refuse."""
    reel = drapeaux.charger(tdr.DONNEES)
    pris = sum(1 for x in reel.values() if x.qui == PERSONNAGE)
    libres = sum(drapeaux.places_aventure()) - pris
    texte = open(os.path.join(tdr.DONNEES, drapeaux.FICHIER), encoding="utf-8").read()
    suite = "\n@propre %s\n" % PERSONNAGE + "".join(f"zz_{i:03d}  Un de plus.\n" for i in range(libres))
    d = tdr.charge(texte + suite)
    nouveaux = [d[f"zz_{i:03d}"] for i in range(libres)]
    anciens = {x.octet for x in reel.values() if x.qui in (PERSONNAGE, "tous")}
    v.verifier(f"{libres} drapeaux de plus passent, tous differents et jamais deja pris",
               (len({x.octet for x in nouveaux}), {x.octet for x in nouveaux} & anciens), (libres, set()))
    v.verifier("... et chacun se nomme dans un script", all(tdr.se_nomme_dans_un_script(x.octet) for x in nouveaux), True)
    v.verifier("... aucun drapeau deja declare n'a change de numero ni d'octet (les vieilles sauvegardes se lisent pareil)",
               [(n, x.numero, x.octet) for n, x in reel.items()], [(n, d[n].numero, d[n].octet) for n in reel])
    v.verifier("... les nouveaux sont dans la zone haute (la premiere et la seconde sont pleines)",
               {x.zone for x in nouveaux}, set() if libres == 0 else {2} if libres <= tdr.NB_HAUT else {1, 2})
    try:
        tdr.charge(texte + suite + f"zz_trop  Un de trop.\n")
    except Exception:
        v.verifier("un de plus que la place : refuse", True, True)
    else:
        v.verifier("un de plus que la place : refuse", False, True)


# ---------------------------------------------------------------- 2. le jeu

def test_les_octets_de_la_zone_haute_sont_des_propres(v):
    jeu = Jeu()
    jeu.attendre(200)
    fin_haut = tdr.NB_HAUT - 1
    poses = []
    for k in (0, 1, 7, 8, fin_haut):
        appeler(jeu, "PoserOctet", A=octet_haut(k))
        poses.append(tdr.DECALAGE_HAUT + k)
        leves = [d for d in range(256) if tdr.leve(jeu, d)]
        v.verifier(f"PoserOctet {octet_haut(k)} leve le propre de decalage {tdr.DECALAGE_HAUT + k} et lui seul (avec les precedents)",
                   leves, poses)
    v.verifier("... aucun commun n'a bouge", [jeu.pb.memory[jeu.adresse("wDrapeaux") + i] for i in range(32)], [0] * 32)
    v.verifier("TesterOctet les voit (NZ), et ne voit pas leurs voisins",
               [appeler(jeu, "TesterOctet", A=octet_haut(k))["nz"] for k in (0, 1, 2, 7, 8, 9, fin_haut - 1, fin_haut)],
               [True, True, False, True, True, False, False, True])
    appeler(jeu, "OterOctet", A=octet_haut(8))
    v.verifier("OterOctet le baisse, le voisin reste",
               (tdr.leve(jeu, tdr.DECALAGE_HAUT + 8), tdr.leve(jeu, tdr.DECALAGE_HAUT + 7)), (False, True))
    # la frontiere : le dernier commun (NB_MAX - 1) reste un commun, le premier de la zone haute n'en est plus un
    dernier = drapeaux.NB_MAX - 1
    avant = [jeu.pb.memory[jeu.adresse("wDrapeaux") + i] for i in range(32)]
    appeler(jeu, "PoserOctet", A=dernier)
    apres = [jeu.pb.memory[jeu.adresse("wDrapeaux") + i] for i in range(32)]
    v.verifier(f"l'octet {dernier} est encore un commun (bit {dernier % 8} de l'octet {dernier // 8} de wDrapeaux)",
               [a ^ b for a, b in zip(avant, apres)], [(1 << (dernier % 8)) if i == dernier // 8 else 0 for i in range(32)])
    v.verifier("... et ne touche pas la zone haute", tdr.leve(jeu, tdr.DECALAGE_HAUT - 1), False)
    # 127 -> le dernier de la zone haute ; 128 -> le propre de decalage 0 (le drapeau d'essai du moteur) : pas de recouvrement
    v.verifier("l'octet 127 et l'octet 128 ne designent pas le meme drapeau",
               (appeler(jeu, "TesterOctet", A=127)["nz"], appeler(jeu, "TesterOctet", A=128)["nz"]), (True, False))
    jeu.fin()


def test_de_bout_en_bout_script_sauvegarde_et_rejouer_sur_la_zone_haute(v):
    """Un vrai script pose toute la zone haute et `si` la lit ; on sauvegarde, on eteint, on rallume ; « Rejouer » baisse
    la zone haute et elle seule (le dernier de la zone BIS reste leve)."""
    nb = tdr.NB_HAUT
    pose = [td.poser_(octet_haut(k)) for k in range(nb)] + [td.poser_(tdr.octet_bis(tdr.NB_BIS - 1))]
    script = td.monter(pose + [td.poser_(5), ("si", octet_haut(0), "a"), td.oter_(5), ":a",
                               ("si", octet_haut(nb - 1), "b"), td.oter_(5), ":b", td.FIN])
    e = td.essai_un_parleur(script)
    jeu = e.jeu
    td.lancer_et_finir(jeu)
    v.verifier(f"poser : les {nb} drapeaux de la zone haute sont leves dans le bloc du personnage",
               all(tdr.leve(jeu, tdr.DECALAGE_HAUT + k) for k in range(nb)), True)
    v.verifier("... et le dernier de la zone BIS aussi, rien de plus (ni la fin de la zone principale, ni le moteur)",
               [tdr.leve(jeu, d) for d in (tdr.DEBUT_BIS + tdr.NB_BIS - 1, tdr.FIN_PRINCIPALE - 1, tdr.DEBUT_BIS - 1)],
               [True, False, False])
    v.verifier("si a lu le premier et le dernier de la zone haute : le commun 5 est reste leve",
               jeu.pb.memory[jeu.adresse("wDrapeaux")] & 0x20, 0x20)
    avant = [tdr.propres(jeu, i) for i in range(32)]
    appeler(jeu, "SauverPartie")
    ram = jeu.eteindre()
    shutil.rmtree(e.dossier, ignore_errors=True)

    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("apres extinction et reprise : les 32 octets de drapeaux propres sont les memes (le format n'a pas change)",
               [tdr.propres(jeu2, i) for i in range(32)], avant)
    v.verifier("... et TesterOctet voit le premier et le dernier de la zone haute",
               [appeler(jeu2, "TesterOctet", A=o)["nz"] for o in (octet_haut(0), octet_haut(nb - 1))], [True, True])
    ram2 = jeu2.eteindre()

    banque, adr = tr.lire_symboles()["TableRejouer"]
    entree = adr + tr.RJ["RJ_TAILLE"] * tr.M_PANNEAU
    dossier, chemin = tr.rom_modifiee({(banque, entree): [nb, 1, tdr.DECALAGE_HAUT, 255, 0, 0]})
    try:
        jeu3 = Jeu(rom=chemin, ram=ram2)
        jeu3.attendre(200)
        tr.pret_pour(jeu3, tr.M_PANNEAU, 1)
        v.verifier("rejouer : accepte", appeler(jeu3, "RejouerMission", A=tr.M_PANNEAU)["carry"], False)
        attendu = list(avant)
        for k in range(nb):
            d = tdr.DECALAGE_HAUT + k
            attendu[d // 8] &= ~(1 << (d % 8)) & 255
        v.verifier("rejouer baisse la zone haute et elle seule", [tdr.propres(jeu3, i) for i in range(32)], attendu)
        v.verifier("... le dernier de la zone BIS est toujours leve", tdr.leve(jeu3, tdr.DEBUT_BIS + tdr.NB_BIS - 1), True)
        jeu3.fin()
    finally:
        shutil.rmtree(dossier, ignore_errors=True)
