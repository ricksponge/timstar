"""T61 : le son SORT en jeu (avant T61, aucune voie ne sonnait jamais : personne n'appelait LancerMusique
et les trois bruitages de T56 n'etaient branches nulle part).

Ici on MESURE avec le son emule (Jeu(son=True) = PyBoy(sound_emulated=True)) : les 4 bits bas de rNR52 disent
quelles voies sonnent vraiment. Aucun numero du jeu n'est recopie : tout est lu dans les sources.
  - la vraie partie, depuis le titre (Start) : une voie sonne au titre et a l'intro, plus aucune en exploration (INTRO-MUSIQUE) ;
  - un bruitage sort quand on valide un dialogue, quand on ouvre le carnet, quand on ouvre un coffre
    (les bruitages prennent les voies 2 et 4 ; la musique, les voies 1 et 3 : on coupe la musique avant).
"""
import os

from outils import Jeu, RACINE, lire_constantes, intro_attend
from test_ecran import appeler
from test_titre import jusqu_a_l_ecran_titre, jusqu_a_l_etat
import test_textes as tt
import test_coffre as tc

SRC = os.path.join(RACINE, "src")
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
SON = lire_constantes(os.path.join(SRC, "son.inc"), r"VOIE_[A-Z]+|NR52_VOIE[0-9]")
MUS_ARRET = lire_constantes(os.path.join(SRC, "musique.asm"), r"MUS_ARRET")["MUS_ARRET"]
DLG = lire_constantes(os.path.join(SRC, "dialogue.asm"), r"DLG_ATTENTE")
COF = lire_constantes(os.path.join(SRC, "coffre.asm"), r"COF_LEVE|COF_ATTENDRE")
NR52 = lire_constantes(os.path.join(SRC, "materiel.inc"), r"rNR52")["rNR52"]
TOUTES = SON["NR52_VOIE1"] | SON["NR52_VOIE2"] | SON["NR52_VOIE3"] | SON["NR52_VOIE4"]
BRUITAGES = SON["NR52_VOIE2"] | SON["NR52_VOIE4"]
LIMITE = 400            # images au plus pour atteindre un etat
LIMITE_BRUIT = 30       # images au plus entre le geste et le premier son (un bruitage part a la fin d'image)


class _Echec:
    def verifier(self, nom, obtenu, attendu):
        assert obtenu == attendu, f"{nom} : obtenu {obtenu}, attendu {attendu}"


def voies(jeu):
    return jeu.pb.memory[NR52] & TOUTES


def attendre_une_voie(jeu, masque, limite):
    """Avance image par image jusqu'a ce qu'une voie du masque sonne. Rend le nombre d'images, ou None."""
    for n in range(limite):
        if voies(jeu) & masque:
            return n
        jeu.attendre(1)
    return None


def attendre_etat(jeu, etat, quoi):
    assert jusqu_a_l_etat_long(jeu, etat), f"{quoi} : etat {jeu.lire('hEtat')} apres {LIMITE} images"


def jusqu_a_l_etat_long(jeu, etat):
    for _ in range(LIMITE):
        jeu.attendre(1)
        if jeu.lire("hEtat") == etat:
            return True
    return False


def se_taire(jeu):
    """Coupe la musique (comme le fera une commande `musique 255`) et attend le silence complet."""
    appeler(jeu, "LancerMusique", A=MUS_ARRET)
    for _ in range(LIMITE_BRUIT * 4):
        jeu.attendre(1)
        if voies(jeu) == 0:
            return
    raise AssertionError(f"la musique ne se tait pas : rNR52 = {jeu.pb.memory[NR52]:#04x}")


def jeu_en_exploration():
    jeu = Jeu(son=True)
    jeu.attendre(180)
    assert jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]
    se_taire(jeu)
    return jeu


def test_la_vraie_partie_fait_du_bruit_du_titre_a_l_intro_puis_se_tait_en_exploration(v):
    """Titre, Start : au titre une voie sonne, a l'intro aussi (INTRO-MUSIQUE : la musique n'a lieu que le titre, l'intro et la fin) ;
    B passe l'intro, et en exploration plus rien ne sonne (seuls les bruitages jouent : test_musique_moments.py mesure le detail)."""
    jeu = Jeu(depart="titre", son=True)
    jusqu_a_l_ecran_titre(jeu, _Echec())
    vues = {"titre": 0}
    for _ in range(60):                         # un peu de titre : la musique est partie
        vues["titre"] |= voies(jeu)
        jeu.attendre(1)
    v.verifier("au titre : une voie sonne (4 bits bas de rNR52 non nuls)", vues["titre"] != 0, True)

    jeu.tenir("start", 3)                       # T80 : Start mene droit a la partie (plus d'ecran de choix) ; une partie neuve passe par l'intro
    for _ in range(LIMITE):
        if intro_attend(jeu):
            break
        jeu.attendre(1)
    v.verifier("l'intro est a l'ecran", intro_attend(jeu), True)
    intro = 0
    for _ in range(60):
        intro |= voies(jeu)
        jeu.attendre(1)
    v.verifier("a l'intro : une voie sonne", intro != 0, True)
    jeu.tenir("b", 3)
    for _ in range(LIMITE):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        jeu.attendre(1)
    v.verifier("on arrive en exploration", jeu.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    jeu.attendre(60)
    expl = 0
    for _ in range(120):
        expl |= voies(jeu)
        jeu.attendre(1)
    v.verifier("en exploration : silence (la musique s'est tue)", expl, 0)
    jeu.fin()


def test_sans_le_son_emule_on_ne_mesure_rien(v):
    """Le piege : PyBoy(sound_emulated=False) rend 0 pour NR52. Le test ci-dessus ne vaut que parce que son=True."""
    from pyboy import PyBoy
    j = Jeu(son=True)
    j.attendre(180)
    v.verifier("avec le son emule, rNR52 a son bit 7 (puce allumee)", j.pb.memory[NR52] & 0x80, 0x80)
    j.fin()
    sourd = PyBoy(os.path.join(RACINE, "gendarme.gbc"), window="null", cgb=True, sound_emulated=False)
    sourd.tick(30, False)
    v.verifier("sans le son emule, rNR52 rend 0", sourd.memory[NR52], 0)
    sourd.stop(save=False)


def test_valider_un_dialogue_fait_un_bruitage(v):
    jeu = jeu_en_exploration()
    tt.lancer(jeu, "essai_accueil")
    for _ in range(LIMITE):
        if jeu.lire("hEtat") == ETAT["ETAT_DIALOGUE"] and jeu.lire("wDlgPhase") == DLG["DLG_ATTENTE"]:
            break
        jeu.attendre(1)
    else:
        raise AssertionError("la boite n'attend pas le joueur")
    jeu.attendre(2)
    v.verifier("avant A : aucune voie de bruitage", voies(jeu) & BRUITAGES, 0)
    jeu.pb.button_press("a")
    jeu.pb.tick(2)
    jeu.pb.button_release("a")
    v.verifier("apres A : un bruitage sonne", attendre_une_voie(jeu, BRUITAGES, LIMITE_BRUIT) is not None, True)
    jeu.fin()


def test_ouvrir_le_carnet_fait_un_bruitage(v):
    jeu = jeu_en_exploration()
    v.verifier("avant Start : aucune voie", voies(jeu), 0)
    jeu.pb.button_press("start")
    entendu = attendre_une_voie(jeu, BRUITAGES, LIMITE_BRUIT)   # Start tenu : le bruitage part pendant l'appui
    jeu.pb.button_release("start")
    jeu.attendre(40)                            # le dessin du carnet prend ~12 images
    v.verifier("le carnet est ouvert", jeu.lire("hEtat"), ETAT["ETAT_CARNET"])
    v.verifier("apres Start : un bruitage sonne", entendu is not None, True)
    jeu.fin()


def test_ouvrir_un_coffre_fait_un_bruitage(v):
    jeu = jeu_en_exploration()
    tc.lancer(jeu, 0)
    tc.attendre_phase(jeu, COF["COF_ATTENDRE"])
    v.verifier("avant le geste : aucune voie de bruitage", voies(jeu) & BRUITAGES, 0)
    tc.taper_a(jeu)                             # A ouvre le coffre : le couvercle se leve
    v.verifier("le couvercle se leve : un bruitage sonne", attendre_une_voie(jeu, BRUITAGES, LIMITE_BRUIT) is not None, True)
    jeu.fin()
