"""Tests des tickets T47 (les objets a collectionner) et T44 (le tirage d'un coffre et le hasard).

1. L'outil, sans emulateur : les vraies donnees passent, chaque erreur d'ecriture est REFUSEE avec un message qui dit
   laquelle (nom trop long, famille, rarete, personnage, doublon, plafond de 256, texte trop long, pioche trop petite...).
2. La cartouche : les donnees fabriquees sont dans gendarme.gbc, a l'adresse donnee par le fichier .sym, en banque
   BANQUE_COLLECTION (lue dans src/materiel.inc, pas ecrite ici).
3. T44, dans l'emulateur : le tirage d'un coffre (jamais de doublon, le compte des rares, le jeton quand la pioche
   est vide, une pioche par personnage) et le hasard (jamais au-dela de la borne, aucune division).
"""
import os
import re
import sys
import tempfile

from outils import Jeu, RACINE, ROM, SYM, lire_constantes, lire_symboles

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


# ============================================================
#  Ticket T44 : le tirage d'un coffre (src/collection.asm) et le hasard (src/hasard.asm)
#
#  Tout se lit a la source : les numeros de rarete et le nombre d'objets dans les constantes de T47
#  (build/donnees/collection.inc), les reponses du tirage dans src/collection.asm, les heros dans src/heros.asm.
#  Les pioches viennent de l'outil de T47 (collection.charger), jamais d'une liste recopiee ici.
# ============================================================

from test_ecran import appeler  # noqa: E402
# On n'importe PAS le `lire` de test_ecran : ce fichier a deja sa fonction `lire` (l'outil de T47). Les octets
# d'un compteur par personnage se lisent avec `compteurs` ci-dessous.

SRC = os.path.join(RACINE, "src")
T44 = lire_constantes(os.path.join(SRC, "collection.asm"),
                      r"TIRAGE_[A-Z_]+|COFFRE_[A-Z_]+|JETONS_MAX|COLL_AUCUN|COLL_BITS")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
RARETE = lire_constantes(os.path.join(RACINE, "build", "donnees", "collection.inc"), r"COLL_RARE_[A-Z]+|COLL_NB")
PIOCHES = None          # rempli a la premiere utilisation : {personnage: {numero: objet}}


def pioches():
    """Les pioches des quatre personnages, telles que l'outil de T47 les calcule."""
    global PIOCHES
    if PIOCHES is None:
        res = collection.charger(DONNEES, police=POLICE)
        PIOCHES = {p: {o.numero: o for o in res.pioche(p)} for p in collection.PERSONNAGES[:4]}
    return PIOCHES


def jeu_pret(limite=150):
    """Une cartouche lancee, et la boucle du jeu qui tourne vraiment.
    On attend le PASSAGE par EtatCourant (le fondu du demarrage le retarde), pas un nombre d'images au juge."""
    jeu = Jeu()
    vu = []
    adr = jeu.adresse("EtatCourant")
    jeu.pb.hook_register(0, adr, lambda _: vu.append(1), None)
    for _ in range(limite):
        jeu.pb.tick(1)
        if vu:
            break
    jeu.pb.hook_deregister(0, adr)
    assert vu, f"la boucle du jeu n'a pas atteint EtatCourant en {limite} images (hEtat = {jeu.lire('hEtat')})"
    return jeu


def compteurs(jeu, nom):
    """Les HEROS_NB octets d'un compteur par personnage (wCollCoffres, wCollRetard)."""
    adr = jeu.adresse(nom)
    return [jeu.pb.memory[adr + i] for i in range(HEROS["HEROS_NB"])]


def heros(jeu, numero):
    """Change le personnage joue (ce que fera T30) : sa pioche et ses compteurs changent avec lui."""
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = numero


def vider_la_pioche(jeu):
    """Marque les 256 objets comme obtenus : plus rien a tirer."""
    adr = jeu.adresse("wCollObtenus")
    for i in range(T44["COLL_BITS"]):
        jeu.pb.memory[adr + i] = 0xFF


def tirer(jeu, avance=1, demande=0):
    """Un coffre. Rend (reponse, numero de l'objet, rarete) ; numero = COLL_AUCUN quand c'est un jeton."""
    res = appeler(jeu, "CollTirage", A=avance, B=demande)
    return res["A"], jeu.lire("wCollDernier"), jeu.lire("wCollRarete")


def suite_de_coffres(jeu, nombre, avance=1, demande=0):
    return [tirer(jeu, avance, demande) for _ in range(nombre)]


def test_coffre_cent_coffres_sans_doublon(v):
    """Mesure : 100 coffres d'affilee. Aucun objet deux fois, aucun objet d'un autre personnage, et quand la
    pioche est vide le coffre donne un jeton."""
    jeu = jeu_pret()
    pioche = pioches()["gendarme"]
    tires = suite_de_coffres(jeu, 100)
    objets = [num for rep, num, _ in tires if rep == T44["TIRAGE_OBJET"]]
    jetons = [1 for rep, _, _ in tires if rep == T44["TIRAGE_JETON"]]
    v.verifier("100 coffres : aucun doublon", len(set(objets)), len(objets))
    v.verifier("tous les objets sortent de la pioche du gendarme", [n for n in objets if n not in pioche], [])
    v.verifier("la pioche entiere est sortie", len(objets), len(pioche))
    v.verifier("les coffres suivants donnent un jeton", len(jetons), 100 - len(pioche))
    v.verifier("le compte des jetons", jeu.lire("wCollJetons"), min(100 - len(pioche), T44["JETONS_MAX"]))
    v.verifier("un coffre d'un jeton compte aussi", compteurs(jeu, "wCollCoffres"),
               [100, 0, 0, 0])
    v.verifier("le dernier coffre n'a donne aucun objet", jeu.lire("wCollDernier"), T44["COLL_AUCUN"])
    jeu.fin()


def test_coffre_le_rare_arrive_au_premier_puis_au_plus_tard_au_cinquieme(v):
    """Mesure : le premier coffre d'un personnage donne un rare, et tant qu'il reste un rare dans la pioche on ne
    voit jamais COFFRE_RARE_LIMITE coffres courants de suite."""
    jeu = jeu_pret()
    rares_de_la_pioche = sum(1 for o in pioches()["gendarme"].values() if o.rarete == RARETE["COLL_RARE_RARE"])
    tires = suite_de_coffres(jeu, 100)
    v.verifier("le premier coffre donne un rare", tires[0][2], RARETE["COLL_RARE_RARE"])
    # on ne regarde que les coffres tires AVANT que le dernier rare de la pioche soit sorti
    vus, pire, suite = 0, 0, 0
    for rep, _, rarete in tires:
        if vus >= rares_de_la_pioche:
            break
        if rarete == RARETE["COLL_RARE_RARE"]:
            vus += 1
            suite = 0
        else:
            suite += 1
            pire = max(pire, suite)
    v.verifier(f"les {rares_de_la_pioche} rares de la pioche sont tous sortis", vus, rares_de_la_pioche)
    v.verifier("jamais plus de COFFRE_RARE_LIMITE coffres courants de suite", pire <= T44["COFFRE_RARE_LIMITE"], True)
    v.verifier("le compteur du rare est remis a zero par un rare, et avance sinon",
               compteurs(jeu, "wCollRetard")[0] > 0, True)
    jeu.fin()


def test_coffre_le_rare_arrive_deux_fois_plus_vite_avec_une_avance_de_deux(v):
    """L'eleve et Rouxy (et une appreciation de niveau 3) font avancer le compteur de 2 : le rare arrive donc au
    plus tard a la moitie du retard."""
    jeu = jeu_pret()
    heros(jeu, HEROS["HEROS_ELEVE"])
    pioche = pioches()["eleve"]
    rares_de_la_pioche = sum(1 for o in pioche.values() if o.rarete == RARETE["COLL_RARE_RARE"])
    tires = suite_de_coffres(jeu, 60, avance=2)
    v.verifier("les objets sortent de la pioche de l'eleve",
               [n for rep, n, _ in tires if rep == T44["TIRAGE_OBJET"] and n not in pioche], [])
    vus, pire, suite = 0, 0, 0
    for rep, _, rarete in tires:
        if vus >= rares_de_la_pioche:
            break
        if rarete == RARETE["COLL_RARE_RARE"]:
            vus += 1
            suite = 0
        else:
            suite += 1
            pire = max(pire, suite)
    limite = (T44["COFFRE_RARE_LIMITE"] + 1) // 2
    v.verifier(f"jamais plus de {limite} coffres courants de suite (avance de 2)", pire <= limite, True)
    v.verifier("les compteurs de l'eleve ont bouge, pas ceux des autres",
               [1 if n else 0 for n in compteurs(jeu, "wCollCoffres")], [0, 1, 0, 0])
    jeu.fin()


def test_coffre_rare_garanti_sur_demande(v):
    """Le coffre d'episode (T46) demande un rare : TIRAGE_RARE_GARANTI."""
    jeu = jeu_pret()
    rares = sum(1 for o in pioches()["gendarme"].values() if o.rarete == RARETE["COLL_RARE_RARE"])
    tires = suite_de_coffres(jeu, rares, demande=T44["TIRAGE_RARE_GARANTI"])
    v.verifier("chaque coffre demande en rare donne un rare",
               [rarete for _, _, rarete in tires], [RARETE["COLL_RARE_RARE"]] * rares)
    v.verifier("et aucun doublon", len({n for _, n, _ in tires}), rares)
    # plus aucun rare : le coffre donne un courant, il n'est jamais vide pour autant
    rep, num, rarete = tirer(jeu, demande=T44["TIRAGE_RARE_GARANTI"])
    v.verifier("plus de rare : un courant, jamais rien", (rep, rarete),
               (T44["TIRAGE_OBJET"], RARETE["COLL_RARE_COURANT"]))
    jeu.fin()


def test_coffre_pioche_vide_donne_un_jeton(v):
    """Pioche vide (tout est obtenu) : un jeton, et les jetons s'arretent a JETONS_MAX."""
    jeu = jeu_pret()
    vider_la_pioche(jeu)
    rep, num, rarete = tirer(jeu)
    v.verifier("pioche vide : un jeton", (rep, num), (T44["TIRAGE_JETON"], T44["COLL_AUCUN"]))
    v.verifier("un jeton de plus", jeu.lire("wCollJetons"), 1)
    jeu.pb.memory[jeu.adresse("wCollJetons")] = T44["JETONS_MAX"]
    tirer(jeu)
    v.verifier(f"les jetons s'arretent a {T44['JETONS_MAX']}", jeu.lire("wCollJetons"), T44["JETONS_MAX"])
    jeu.fin()


def test_coffre_chaque_personnage_a_sa_pioche(v):
    """Rouxy ne tire que des objets de Rouxy (et les communs), et ses compteurs sont les siens."""
    jeu = jeu_pret()
    heros(jeu, HEROS["HEROS_ROUXY"])
    pioche = pioches()["rouxy"]
    tires = suite_de_coffres(jeu, len(pioche) + 3)
    objets = [n for rep, n, _ in tires if rep == T44["TIRAGE_OBJET"]]
    v.verifier("tous les objets sont ceux de Rouxy", [n for n in objets if n not in pioche], [])
    v.verifier("la pioche de Rouxy est sortie en entier, sans doublon", sorted(objets), sorted(pioche))
    v.verifier("les 3 coffres suivants donnent un jeton", jeu.lire("wCollJetons"), 3)
    v.verifier("ce sont les compteurs de Rouxy qui ont bouge",
               compteurs(jeu, "wCollCoffres"), [0, 0, 0, len(pioche) + 3])
    jeu.fin()


def test_hasard_tire_sous_la_borne_et_ne_s_arrete_jamais(v):
    """HasardSousBorne : jamais la borne ni plus, toutes les valeurs sortent, et la graine n'est jamais 0."""
    jeu = jeu_pret()
    graine = jeu.adresse("wGraine")
    for borne in (1, 2, 5, 6, 40, RARETE["COLL_NB"]):
        tires = [appeler(jeu, "HasardSousBorne", A=borne)["A"] for _ in range(200)]
        # On verifie ce que la routine promet : jamais la borne ni plus. L'ancienne version exigeait que le
        # maximum TIRE vaille exactement borne - 1, ce qui tient a la chance : avec une borne de 255, atteindre
        # 254 en 200 tirages a une chance sur deux. Le test tombait des qu'on ajoutait un objet.
        v.verifier(f"borne {borne} : rien n'atteint la borne", max(tires) < borne, True)
        attendu = min(borne, 20)
        v.verifier(f"borne {borne} : au moins {attendu} valeurs differentes en 200 tirages",
                   len(set(tires)) >= attendu, True)
        v.verifier(f"borne {borne} : la graine n'est jamais 0",
                   jeu.pb.memory[graine] | jeu.pb.memory[graine + 1] != 0, True)
    v.verifier("borne 0 : rend 0 et ne tourne pas sans fin", appeler(jeu, "HasardSousBorne", A=0)["A"], 0)
    jeu.fin()


def test_hasard_une_graine_zero_est_resemee(v):
    """Une sauvegarde neuve (ou abimee) met la graine a 0 : le registre a decalage tournerait a vide."""
    jeu = jeu_pret()
    graine = jeu.adresse("wGraine")
    jeu.pb.memory[graine] = 0
    jeu.pb.memory[graine + 1] = 0
    appeler(jeu, "HasardProchain")
    v.verifier("la graine a 0 est resemee", jeu.pb.memory[graine] | jeu.pb.memory[graine + 1] != 0, True)
    jeu.fin()


def test_coffre_aucune_division_dans_le_code(v):
    """Le ticket demande un tirage sans division : la Game Boy ne sait pas diviser, et une division ecrite a la
    main coute cher. On relit les deux fichiers du ticket."""
    fautes = []
    for nom in ("collection.asm", "hasard.asm"):
        with open(os.path.join(SRC, nom), encoding="utf-8") as f:
            for n, ligne in enumerate(f, 1):
                code = ligne.split(";")[0]
                if "/" in code or re.search(r"\b(call|jp|jr)\s+\w*[Dd]ivis", code):
                    fautes.append(f"{nom} ligne {n}")
    v.verifier("aucune division (ni « / », ni appel a une routine de division)", fautes, [])
