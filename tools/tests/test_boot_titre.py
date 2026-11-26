"""FIX-BOOT : le titre est la premiere image du jeu. Avant lui, aucune image de la carte (facade de la brigade de BOURG-01).

Cause mesuree : Demarrage chargeait l'ecran de depart et rallumait l'ecran ; le titre n'attendait que 8 images (TI_DELAI_DEBUT)
avant de s'eteindre pour dessiner. Ces ~8 images montraient la carte. Correction : TitreVoile (titre.asm) met les couleurs de la
console au blanc avant de rallumer ; le titre pose les siennes en se dessinant.

Le test regarde, image apres image, tant que le jeu a la main (ecran allume) et que le titre n'est pas dessine (phase avant
TI_ATTENTE) : l'image doit etre d'une seule couleur. Il attend un ETAT (phase TI_ATTENTE), avec une limite, pas un nombre d'images.
"""
import os

from outils import Jeu, RACINE, lire_constantes
import test_depart as td

_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
_TI = lire_constantes(os.path.join(RACINE, "src", "titre.asm"), r"TI_[A-Z_0-9]+")
LIMITE = 300    # images au plus pour que le titre soit pret (mesure : 92, logo de la console compris)


def images_montrees_avant_le_titre(jeu):
    """Rend (nombre d'images non unies montrees avant le titre, titre atteint ?)."""
    phase = jeu.adresse("wTitrePhase")
    dessinees = 0
    for _ in range(LIMITE):
        jeu.pb.tick(1, True)
        etat, p, lcdc = jeu.lire("hEtat"), jeu.pb.memory[phase], jeu.pb.memory[0xFF40]
        if etat == _ETATS["ETAT_TITRE"] and p == _TI["TI_ATTENTE"]:
            return dessinees, True
        if etat == _ETATS["ETAT_TITRE"] and lcdc & 0x80 and p < _TI["TI_ATTENTE"]:
            if len(set(jeu.pb.screen.image.convert("RGB").get_flattened_data())) > 1:
                dessinees += 1
    return dessinees, False


def test_partie_neuve_aucune_image_de_carte_avant_le_titre(v):
    j = Jeu(depart="titre")
    n, atteint = images_montrees_avant_le_titre(j)
    v.verifier("le titre est atteint (phase TI_ATTENTE)", atteint, True)
    v.verifier("images de carte montrees avant le titre", n, 0)
    j.fin()


def test_reprise_aucune_image_de_carte_avant_le_titre(v):
    j = Jeu(depart="titre", ram=td.ram_avec(td.bloc_perso(0, 72, 78, 0)))
    n, atteint = images_montrees_avant_le_titre(j)
    v.verifier("(reprise) le titre est atteint (phase TI_ATTENTE)", atteint, True)
    v.verifier("(reprise) images de carte montrees avant le titre", n, 0)
    j.fin()
