"""Rencontres (25 nov. 2026) : Timothee croise son papa (en civil, rue du college MOU-03) et sa maman (le square MOU-02).
Un court echange, repetable, SANS drapeau : on le fait deux fois de suite, les drapeaux (communs et propres) et la mission en cours ne bougent pas.
Chaque test MARCHE depuis le parvis (MOU-05) : pas de teleportation entre ecrans (seule la case de depart sur le parvis est posee).
Rouxy a sa rencontre au parc : test_parc.py (avec_rouxy, « parc_ordinaire »).
On attend des ETATS du jeu, jamais un nombre d'images au juge. Captures montrees : docs/archive/captures-rencontres/.
"""
import os
import shutil

from outils import RACINE, lire_constantes
import test_acces_bourg as ab
import test_college as tc
import test_visite as tv

BAS, HAUT, GAUCHE, DROITE = ab.BAS, ab.HAUT, ab.GAUCHE, ab.DROITE
ARCHIVE = os.path.join(RACINE, "docs", "archive", "captures-rencontres")
SVC = lire_constantes(os.path.join(RACINE, "src", "sauvegarde.inc"), r"SVC_[A-Z_]+")
PAPA, MAMAN = (6, 8), (11, 7)          # coin haut gauche (lu dans donnees/ecrans/mou-03.txt et mou-02.txt)


def photo(jeu, nom):
    jeu.attendre(3)
    jeu.photo(nom)
    os.makedirs(ARCHIVE, exist_ok=True)
    shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(ARCHIVE, nom + ".png"))


def drapeaux(jeu):
    """Tous les drapeaux : le bloc de l'eleve (32 octets) et le bloc commun (les 32 premiers octets de drapeaux communs)."""
    m = jeu.pb.memory
    propre = jeu.adresse("wSauvePerso") + tc.SV["SVP_DRAPEAUX"]
    commun = jeu.adresse("wSauveCommun") + SVC["SVC_DRAPEAUX"]
    return bytes(m[propre:propre + 32]), bytes(m[commun:commun + 32]), jeu.lire("wMissionEnCours")


def a_pied_a_la_rue_du_college():
    jeu = ab.au_parvis()
    assert ab.franchir(jeu, BAS, "MOU_03"), "pas de chemin du parvis a la rue du college"
    assert jeu.lire("wEcranNum") == tc.E["MOU_03"]
    return jeu


def test_papa_dans_la_rue_du_college_a_pied_depuis_le_parvis(v):
    jeu = a_pied_a_la_rue_du_college()
    avant = drapeaux(jeu)
    photo(jeu, "rencontre-rue-papa")
    j = tv.parler_a(jeu, PAPA, photos={"boite": 1, "nom_boite": "rencontre-papa-boite"})
    v.verifier("papa : sa phrase, puis la reponse de Timothee", tv.commence_par(j, "rencontre_papa", "rencontre_papa_re"), [])
    v.verifier("aucun drapeau ni mission ne bouge", drapeaux(jeu), avant)
    j = tv.parler_a(jeu, PAPA)
    v.verifier("repetable : la meme rencontre une 2e fois", tv.commence_par(j, "rencontre_papa", "rencontre_papa_re"), [])
    v.verifier("toujours aucun drapeau de change", drapeaux(jeu), avant)
    v.verifier("retour a l'exploration", jeu.lire("hEtat"), tv.ETAT_EXPLORATION)
    jeu.fin()


def test_maman_au_square_a_pied_depuis_le_parvis(v):
    jeu = a_pied_a_la_rue_du_college()
    assert ab.franchir(jeu, DROITE, "MOU_02"), "pas de chemin de la rue du college au square"
    assert jeu.lire("wEcranNum") == tc.E["MOU_02"]
    avant = drapeaux(jeu)
    photo(jeu, "rencontre-square-maman")
    j = tv.parler_a(jeu, MAMAN, photos={"boite": 1, "nom_boite": "rencontre-maman-boite"})
    v.verifier("maman : sa phrase, puis la reponse de Timothee", tv.commence_par(j, "rencontre_maman", "rencontre_maman_re"), [])
    v.verifier("aucun drapeau ni mission ne bouge", drapeaux(jeu), avant)
    j = tv.parler_a(jeu, MAMAN)
    v.verifier("repetable : la meme rencontre une 2e fois", tv.commence_par(j, "rencontre_maman", "rencontre_maman_re"), [])
    v.verifier("toujours aucun drapeau de change", drapeaux(jeu), avant)
    jeu.fin()


def test_les_textes_des_rencontres_sont_doux_et_sans_mot_interdit(v):
    with open(os.path.join(RACINE, "donnees", "textes", "rencontres.txt"), encoding="utf-8") as f:
        corps = [l.rstrip("\n") for l in f if not l.startswith(";") and not l.startswith("[") and l.strip() != "---"]
    v.verifier("lignes de 18 caracteres au plus", [l for l in corps if len(l) > 18], [])
    texte = " ".join(corps).lower()
    interdits = ("gendarm", "uniforme", "brigade", "médic", "docteur", "malad", "hôpital", "soin", "séparat", "divorc")
    v.verifier("aucun mot de gendarmerie, de sante ou de vie privee", [m for m in interdits if m in texte], [])
