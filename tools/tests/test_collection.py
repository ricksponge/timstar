"""Tests du ticket T47 : les objets a collectionner (tools/collection.py, donnees/collection/objets.txt).

1. L'outil, sans emulateur : les vraies donnees passent, chaque erreur d'ecriture est REFUSEE avec un message qui dit
   laquelle (nom trop long, famille, rarete, personnage, doublon, plafond de 256, texte trop long, pioche trop petite...).
2. La cartouche : les donnees fabriquees sont dans gendarme.gbc, a l'adresse donnee par le fichier .sym, en banque
   BANQUE_COLLECTION (lue dans src/materiel.inc, pas ecrite ici).
"""
import os
import sys
import tempfile

from outils import RACINE, ROM, SYM, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import collection  # noqa: E402
import police as police_mod  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
POLICE = police_mod.charger_police(DONNEES)
BANQUE = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"BANQUE_COLLECTION")["BANQUE_COLLECTION"]
BASE = "a_un autocollant courant gendarme : Un objet\n"


def lire(contenu, avec_dessins=None):
    """Ecrit `contenu` dans un dossier temporaire et le fait lire par l'outil. `avec_dessins` : {nom: (largeur, hauteur)}."""
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "collection", "dessins"))
        chemin = os.path.join(tmp, "collection", "objets.txt")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(contenu)
        for nom, taille in (avec_dessins or {}).items():
            from PIL import Image
            Image.new("RGB", taille, (255, 255, 255)).save(os.path.join(tmp, "collection", "dessins", nom + ".png"))
        return collection.charger(tmp, chemin=chemin, police=POLICE)


def refus(v, nom, contenu, *morceaux, **kw):
    try:
        lire(contenu, **kw)
    except ErreurDessin as e:
        msg = str(e)
        ok = all(m in msg for m in morceaux)
        v.verifier(f"refus : {nom}", ok, True)
        if not ok:
            print(f"      message obtenu : {msg}")
        return
    v.verifier(f"refus : {nom}", "accepte a tort", "refuse")


def test_collection_les_vraies_donnees_passent(v):
    res = collection.charger(DONNEES, police=POLICE)
    v.verifier("au moins une famille complete : les 14 objets du metier", sum(1 for o in res.objets if collection.FAMILLES[o.famille][0] == "metier"), 14)
    v.verifier("au plus 256 objets", 0 < len(res.objets) <= collection.OBJETS_MAX, True)
    v.verifier("les numeros sont les rangs", [o.numero for o in res.objets], list(range(len(res.objets))))
    v.verifier("chaque badge et chaque trophee est « fixe » (jamais tire au sort)",
               all(o.tirage == 0 for o in res.objets if collection.FAMILLES[o.famille][0] in ("badge", "trophee")), True)
    v.verifier("tous les noms tiennent en 18 caracteres", all(len(o.nom) <= 18 for o in res.objets), True)
    pages = res.par_page()
    v.verifier("chaque objet est dans une page", sum(len(p) for p in pages.values()), len(res.objets))


def test_collection_refuse_un_nom_trop_long(v):
    refus(v, "nom de 19 caracteres", "a_un autocollant courant gendarme : " + "x" * 19 + "\n", "19 caractères", "18")
    lire("a_un autocollant courant gendarme : " + "x" * 18 + "\n")
    v.verifier("un nom de 18 caracteres passe", True, True)


def test_collection_refuse_une_famille_inconnue(v):
    refus(v, "famille inconnue", "a_un truc courant gendarme : Un objet\n", "famille « truc » inconnue", "objets.txt ligne 1")


def test_collection_refuse_une_rarete_inconnue(v):
    refus(v, "rarete inconnue", "a_un autocollant legendaire gendarme : Un objet\n", "rareté « legendaire » inconnue")
    r = lire("a_un autocollant tresor gendarme : Un objet\na_deux autocollant trésor gendarme : Deux\n")
    v.verifier("« tresor » et « trésor » sont acceptes", [o.rarete for o in r.objets], [2, 2])


def test_collection_refuse_un_personnage_inconnu(v):
    refus(v, "personnage inconnu", "a_un autocollant courant maire : Un objet\n", "personnage « maire » inconnu")


def test_collection_refuse_un_doublon(v):
    refus(v, "meme id deux fois", BASE + "a_un autocollant rare eleve : Autre\n", "« a_un » existe déjà", "ligne 1")
    refus(v, "meme nom, meme famille, meme personnage", BASE + "a_deux autocollant rare gendarme : Un objet\n",
          "« Un objet » existe déjà", "ligne 1")
    r = lire(BASE + "a_deux autocollant rare eleve : Un objet\n")
    v.verifier("meme nom pour un autre personnage : accepte", len(r.objets), 2)


def test_collection_refuse_le_depassement_du_plafond(v):
    fam = ("autocollant", "carte", "accessoire", "badge")     # reparties : une page n'a jamais 256 objets
    ok = "".join(f"o{k} {fam[k % 4]} courant commun : Objet {k}\n" for k in range(256))
    v.verifier("256 objets passent", len(lire(ok).objets), 256)
    refus(v, "257 objets", ok + "o256 carte courant commun : Objet 256\n", "trop d'objets", "256", "32 octets")


def test_collection_refuse_un_texte_trop_long(v):
    refus(v, "4 lignes de texte", BASE.rstrip() + " | a | b | c | d\n", "4 lignes de texte", "3")
    refus(v, "une ligne de 19 caracteres", BASE.rstrip() + " | " + "y" * 19 + "\n", "19 caractères", "18 par ligne")
    refus(v, "une ligne de texte vide", BASE.rstrip() + " | a | | c\n", "vide")
    r = lire(BASE.rstrip() + " | " + "y" * 18 + " | b | c\n")
    v.verifier("3 lignes de 18 caracteres passent", r.objets[0].texte.count("|"), 2)


def test_collection_refuse_une_page_de_256_objets(v):
    contenu = "".join(f"o{k} autocollant courant commun : Objet {k}\n" for k in range(256))
    refus(v, "256 objets dans une seule page", contenu, "page « autocollants »", "255")


def test_collection_refuse_les_ecritures_fausses(v):
    refus(v, "un « : » oublie", "a_un autocollant courant gendarme Un objet\n", "il manque « : »")
    refus(v, "un champ manquant", "a_un autocollant courant : Un objet\n", "la rareté et le personnage")
    refus(v, "un nom vide", "a_un autocollant courant gendarme :\n", "n'a pas de nom affiché")
    refus(v, "un id avec une majuscule", "Un autocollant courant gendarme : Un objet\n", "id « Un »")
    refus(v, "une option inconnue", "a_un autocollant courant gendarme volant : Un objet\n", "option « volant » inconnue")
    refus(v, "un caractere absent de la police", "a_un autocollant courant gendarme : Un ☃\n", "absent de la police")
    r = lire("a_un autocollant courant gendarme fixe : Un objet\na_deux autocollant courant gendarme : Deux\n")
    v.verifier("« fixe » ote l'objet du tirage", [o.tirage for o in r.objets], [0, 1])


def test_collection_refuse_un_dessin_faux(v):
    refus(v, "dessin absent", "a_un autocollant courant gendarme dessin=cle : Un objet\n", "dessin « cle »", "n'existe pas")
    refus(v, "dessin pas en 16 x 16", "a_un autocollant courant gendarme dessin=cle : Un objet\n", "16 x 16 attendu", "24 x 16",
          avec_dessins={"cle": (24, 16)})
    r = lire("a_un autocollant courant gendarme dessin=cle : A\na_deux autocollant courant gendarme dessin=cle : B\n"
             "a_trois autocollant courant gendarme : C\n", avec_dessins={"cle": (16, 16)})
    v.verifier("numeros de dessin (partage, puis aucun)", [o.num_dessin for o in r.objets], [0, 0, 0xFF])


def test_collection_refuse_une_pioche_trop_petite(v):
    contenu = "".join(f"o{k} autocollant courant gendarme : Objet {k}\n" for k in range(3))
    refus(v, "3 objets pour 4 missions", "@missions gendarme 4\n" + contenu, "pioche", "gendarme", "3 objets", "4 missions")
    v.verifier("3 objets pour 3 missions : accepte", len(lire("@missions gendarme 3\n" + contenu).objets), 3)
    r = lire("@missions rouxy 2\n" + contenu.replace("gendarme", "commun") + "z_x autocollant courant rouxy fixe : Z\n")
    v.verifier("les communs comptent, un « fixe » ne compte pas", len(r.pioche("rouxy")), 3)
    refus(v, "directive fausse", "@missions rouxy beaucoup\n", "@missions")
    refus(v, "personnage inconnu dans @missions", "@missions maire 3\n", "personnage « maire » inconnu")


def test_collection_les_donnees_sont_dans_la_cartouche(v):
    """Lit gendarme.gbc (pas la memoire de PyBoy : une table peut etre rangee sous $0100) a l'adresse du .sym."""
    res = collection.charger(DONNEES, police=POLICE)
    sym = lire_symboles(SYM)
    with open(ROM, "rb") as f:
        rom = f.read()
    for nom in ("TableObjets", "TableFamilles", "TablePages"):
        v.verifier(f"{nom} est en banque BANQUE_COLLECTION", sym[nom][0], BANQUE)

    def octets(nom, n):
        banque, adr = sym[nom]
        debut = banque * 0x4000 + (adr - 0x4000)
        return rom[debut:debut + n]

    def lire_texte(adr):
        debut = BANQUE * 0x4000 + (adr - 0x4000)
        fin = rom.index(bytes((collection.TXT_FIN,)), rom.index(bytes((collection.TXT_FIN,)), debut) + 1)
        return rom[debut:fin + 1]

    c = lire_constantes(os.path.join(RACINE, "build", "donnees", "collection.inc"), r"COLL_[A-Z_]+|OBJET_[A-Z0-9_]+")
    v.verifier("COLL_NB = nombre d'objets", c["COLL_NB"], len(res.objets))
    v.verifier("taille de TableObjets", sym["TableObjetsFin"][1] - sym["TableObjets"][1], c["COLL_NB"] * c["COLL_REC_TAILLE"])
    v.verifier("taille de TableFamilles", sym["TableFamillesFin"][1] - sym["TableFamilles"][1], c["COLL_FAM_NB"] * c["COLL_FAMTAILLE"])
    t = octets("TableObjets", c["COLL_NB"] * c["COLL_REC_TAILLE"])
    faux = []
    for o in res.objets:
        rec = t[o.numero * c["COLL_REC_TAILLE"]:(o.numero + 1) * c["COLL_REC_TAILLE"]]
        attendu = bytes((o.famille, o.rarete, o.perso, o.tirage, o.num_dessin, 0))
        adr = rec[c["COLL_REC_TEXTE"]] | (rec[c["COLL_REC_TEXTE"] + 1] << 8)
        if rec[:6] != attendu or lire_texte(adr) != o.octets:
            faux.append(o.ident)
    v.verifier("chaque objet (famille, rarete, personnage, tirage, dessin, texte) est dans la cartouche", faux, [])
    v.verifier("OBJET_<ID> = le numero", all(c[o.symbole] == o.numero for o in res.objets), True)
    pages = octets("TablePages", c["COLL_PAGE_NB"] * 3)
    comptes = [pages[3 * k] for k in range(c["COLL_PAGE_NB"])]
    v.verifier("nombre d'objets de chaque page", comptes, [len(p) for p in res.par_page().values()])
    k = c["COLL_PAGE_ACCESSOIRES"]
    adr = pages[3 * k + 1] | (pages[3 * k + 2] << 8)
    debut = BANQUE * 0x4000 + (adr - 0x4000)
    v.verifier("la liste de la page Accessoires", list(rom[debut:debut + comptes[k]]),
               [o.numero for o in res.par_page()[k]])
