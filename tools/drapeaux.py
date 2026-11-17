#!/usr/bin/env python3
"""Module « drapeaux » (ticket T17) : la liste des drapeaux d'avancement devient des constantes assembleur.

Un drapeau est un fait que le jeu retient (« on a deja parle a Lea », « le boulanger est venu sur la
place »). L'auteur les declare dans UN seul fichier, donnees/drapeaux.txt, une ligne par drapeau :

    ; une ligne qui commence par « ; » est un commentaire (les lignes vides sont ignorees)
    bourg04_lea_vue    On a deja parle a Lea sur la place de la Mairie.
    ^ nom              ^ commentaire : une phrase qui dit ce que le drapeau retient (obligatoire)

Le NOM : lettres minuscules sans accent, chiffres et _ (il commence par une lettre). Il devient la
constante DR_<NOM> (en majuscules) : `poser DR_BOURG04_LEA_VUE` dans un script, `presence=bourg04_lea_vue`
ou `drapeau=bourg04_lea_vue` dans un fichier d'ecran (ecrits sans le DR_).

Le NUMERO d'un drapeau est son rang dans le fichier, a partir de 0. REGLE : on AJOUTE les nouveaux drapeaux
a la FIN du fichier, on n'en retire pas et on ne change pas l'ordre, parce que la sauvegarde (T21) range les
drapeaux par numero.

Ce que l'outil ECRIT dans le dossier de sortie (jamais suivi par git) :
  drapeaux.inc   DEF DR_<NOM> EQU numero pour chaque drapeau, et DR_NB (leur nombre)

Il REFUSE (message en francais : fichier, ligne) : un nom invalide, un nom en double, un nom reserve
(toujours, aucun, nb), un drapeau sans commentaire, plus de 255 drapeaux (la memoire en garde 256 bits :
les numeros vont de 0 a 254, le numero 255 veut dire « toujours » ou « aucun »), et, quand on lui donne le
dossier des sources, un symbole DR_xxx ecrit dans un fichier de src/ qui n'est pas un drapeau declare.
Les ecrans (tools/cartes.py) font la meme verification pour presence= et drapeau=.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dessins import ErreurDessin, Source  # noqa: E402

FICHIER = "drapeaux.txt"
NB_MAX = 255             # numeros 0 a 254 ; $FF (255) = « toujours » / « aucun », pas un drapeau
RESERVES = ("toujours", "aucun", "nb", "max")
NOM_DRAPEAU = re.compile(r"^[a-z][a-z0-9_]*$")
# les symboles DR_ qui existent sans etre des drapeaux (definis dans ecrans.inc ou ici)
SYMBOLES_SPECIAUX = ("DR_TOUJOURS", "DR_AUCUN", "DR_NB", "DR_MAX")
ENTETE = "; Fichier fabrique par tools/drapeaux.py - ne pas modifier a la main.\n"


class Drapeau:
    def __init__(self, nom, numero, commentaire, ligne):
        self.nom = nom
        self.numero = numero
        self.commentaire = commentaire
        self.ligne = ligne

    @property
    def symbole(self):
        return "DR_" + self.nom.upper()


def charger(donnees):
    """Lit donnees/drapeaux.txt et rend {nom: Drapeau}, dans l'ordre du fichier. Fichier absent = aucun drapeau."""
    chemin = os.path.join(donnees, FICHIER)
    if not os.path.isfile(chemin):
        return {}
    src = Source(chemin, os.path.dirname(os.path.abspath(donnees)))
    out = {}
    with open(chemin, encoding="utf-8") as f:
        for n, ligne in enumerate(f, 1):
            ligne = ligne.strip()
            if not ligne or ligne.startswith(";"):
                continue
            mots = ligne.split(None, 1)
            nom = mots[0]
            if not NOM_DRAPEAU.match(nom):
                raise src.erreur(n, f"drapeau « {nom} » : lettres minuscules sans accent, chiffres et _ seulement, "
                                    "en commençant par une lettre")
            if nom in RESERVES:
                raise src.erreur(n, f"« {nom} » est un nom réservé (DR_{nom.upper()} existe déjà avec un autre sens)")
            if nom in out:
                raise src.erreur(n, f"le drapeau « {nom} » est déjà déclaré ligne {out[nom].ligne}")
            if len(mots) < 2:
                raise src.erreur(n, f"le drapeau « {nom} » n'a pas de commentaire : écrire, après le nom, "
                                    "une phrase qui dit ce qu'il retient")
            if len(out) >= NB_MAX:
                raise src.erreur(n, f"trop de drapeaux : {NB_MAX} au plus (numéros 0 à {NB_MAX - 1} ; "
                                    "la mémoire en garde 256 bits et le numéro 255 veut dire « toujours »)")
            out[nom] = Drapeau(nom, len(out), mots[1].strip(), n)
    return out


def verifier_nom(drapeaux, nom, src, n, quoi="drapeau"):
    """Refuse un nom de drapeau (celui d'un ecran) qui n'est pas declare."""
    if nom not in drapeaux:
        raise src.erreur(n, f"{quoi} « {nom} » inconnu : le déclarer dans donnees/{FICHIER} "
                            "(une ligne : le nom, puis un commentaire)")


def verifier_sources(drapeaux, dossier_src, racine=None):
    """Refuse un symbole DR_xxx ecrit dans src/**/*.asm ou src/**/*.inc sans drapeau declare. Rend le nombre de fichiers lus."""
    connus = {d.symbole for d in drapeaux.values()} | set(SYMBOLES_SPECIAUX)
    nb = 0
    if not os.path.isdir(dossier_src):
        return nb
    # T25 : aussi les sous-dossiers de src/ (les pages du carnet : src/carnet/page1.asm ...)
    fichiers = sorted(os.path.relpath(os.path.join(r, f), dossier_src)
                      for r, _, noms in os.walk(dossier_src) for f in noms if f.endswith((".asm", ".inc")))
    for f in fichiers:
        nb += 1
        chemin = os.path.join(dossier_src, f)
        src = Source(chemin, racine)
        with open(chemin, encoding="utf-8") as fh:
            for n, ligne in enumerate(fh, 1):
                code = ligne.split(";")[0]
                for m in re.finditer(r"\bDR_[A-Z0-9_]+\b", code):
                    if m.group(0) not in connus:
                        nom = m.group(0)[3:].lower()
                        raise src.erreur(n, f"le drapeau {m.group(0)} n'existe pas : le déclarer dans donnees/{FICHIER} "
                                            f"(une ligne : « {nom} » puis un commentaire)")
    return nb


def asm_drapeaux(drapeaux):
    o = [ENTETE, "; Un drapeau = un numero (son rang dans donnees/drapeaux.txt). Voir tools/drapeaux.py.", ""]
    for d in drapeaux.values():
        o.append(f"DEF {d.symbole} EQU {d.numero}".ljust(44) + f"; {d.commentaire}")
    o += ["", f"DEF DR_NB EQU {len(drapeaux)}".ljust(44) + "; nombre de drapeaux declares", ""]
    return "\n".join(o)


def fabriquer(donnees, sortie, dossier_src=None):
    drapeaux = charger(donnees)
    racine = os.path.dirname(os.path.abspath(donnees))
    if dossier_src:
        verifier_sources(drapeaux, dossier_src, racine)
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(sortie, "drapeaux.inc"), "w", encoding="utf-8") as f:
        f.write(asm_drapeaux(drapeaux))
    print(f"drapeaux : {len(drapeaux)} drapeau(x) sur {NB_MAX} possibles")
    return drapeaux


def main(argv):
    if len(argv) not in (3, 4):
        print("usage : drapeaux.py <dossier donnees> <dossier de sortie> [<dossier src>]", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2], argv[3] if len(argv) == 4 else None)
    except ErreurDessin as e:
        print(f"ERREUR (drapeaux) : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
