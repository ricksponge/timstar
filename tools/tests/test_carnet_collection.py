"""T48 : la page « Collection » du carnet (src/carnet/page4.asm) et le crochet des touches (src/carnet.asm).

On verifie : les dessins du .inc suivent le fichier source et sont bien en memoire video ; la grille montre ce qu'on a
(l'icone) et ce qu'on n'a pas (la silhouette) ; la page ne montre que les objets du heros joue et les communs ; Select,
A, B, haut et bas ; le detail ; une famille complete leve son drapeau UNE seule fois ; les autres pages ne reagissent
pas aux touches de la page. Les numeros viennent des sources (collection.inc, page4_tuiles.inc, drapeaux.inc), jamais d'ici.
"""
import os
import re
import sys

from outils import RACINE, lire_constantes
import test_carnet as tc

sys.path.insert(0, os.path.join(RACINE, "tools"))
import carnet_tuiles  # noqa: E402
import collection  # noqa: E402
import police as police_mod  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
RES = collection.charger(DONNEES, police=police_mod.charger_police(DONNEES))
IMG = lire_constantes(os.path.join(RACINE, "src", "carnet", "page4_tuiles.inc"), r"CC_[A-Z_]+")
TUILE0 = lire_constantes(os.path.join(RACINE, "src", "carnet", "page4.asm"), r"CC_TUILE0")["CC_TUILE0"]
DR = lire_constantes(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), r"DR_[A-Z0-9_]+")
PAGES = ["badges", "autocollants", "habitants", "accessoires", "trophees"]     # l'ordre des COLL_PAGE_xxx
HEROS = {n: i for i, n in enumerate(collection.PERSONNAGES[:4])}
NB_FAMILLES = len(collection.FAMILLES)
CAPTURES = tc.CAPTURES


def jeu_collection(heros="eleve", obtenus=()):
    """Un jeu ou le heros est celui demande, ces objets sont obtenus, et le carnet est ouvert sur la page Collection."""
    jeu = tc.demarrer()
    m = jeu.pb.memory
    m[jeu.adresse("wHerosJoue")] = HEROS[heros]
    for o in obtenus:
        m[jeu.adresse("wCollObtenus") + o // 8] |= 1 << (o % 8)
    tc.ouvrir(jeu)
    for _ in range(tc.NUMEROS_DE_PAGE["CARNET_PAGE_COLLECTION"]):
        tc.tourner(jeu, "right")
    return jeu


def touche(jeu, nom):
    jeu.tenir(nom, 3)
    jeu.attendre(40)        # la page se redessine en ~12 images


def objets_visibles(heros, page):
    """Les numeros des objets que le heros voit dans la liste `page` (a lui ou communs), dans l'ordre du fichier."""
    p = PAGES.index(page)
    return [o.numero for o in RES.objets
            if PAGES.index(collection.FAMILLES[o.famille][2]) == p
            and collection.PERSONNAGES[o.perso] in (heros, "commun")]


def case(jeu, k):
    """Les 4 numeros de tuile de la case k de la grille (2 x 2 tuiles), lus dans la fenetre."""
    m = jeu.pb.memory
    col, rang = 2 + 4 * (k % 4), 3 + 3 * (k // 4)
    f = tc.FENETRE
    return [m[f + r * 32 + c] for r, c in ((rang, col), (rang, col + 1), (rang + 1, col), (rang + 1, col + 1))]


def tuiles_image(nom):
    base = TUILE0 + 4 * IMG["CC_IMG_" + nom.upper()]
    return [base, base + 1, base + 2, base + 3]


def icones_par_famille():
    """Le nom de l'image de chaque famille, lu dans la table C4TabImage de page4.asm (une ligne db CC_IMG_xxx par numero)."""
    with open(os.path.join(RACINE, "src", "carnet", "page4.asm"), encoding="utf-8") as f:
        texte = f.read()
    bloc = texte[texte.index("C4TabImage:"):texte.index("ASSERT @ - C4TabImage == COLL_FAM_NB")]
    return [m.lower() for m in re.findall(r"CC_IMG_([A-Z_]+)", bloc)]


def famille_numero(nom):
    return [f[0] for f in collection.FAMILLES].index(nom)


def test_les_dessins_sont_a_jour_et_en_memoire_video(v):
    v.verifier("page4_tuiles.inc suit tuiles.txt (sinon : python3 tools/carnet_tuiles.py)", carnet_tuiles.generer(carnet_tuiles.lire()) ==
               open(os.path.join(RACINE, "src", "carnet", "page4_tuiles.inc"), encoding="utf-8").read(), True)
    images = carnet_tuiles.lire()
    noms = [n for n, _ in images]
    table = icones_par_famille()
    v.verifier("la table des icones a une ligne par famille", len(table), NB_FAMILLES)
    v.verifier("la silhouette existe", "silhouette" in noms, True)
    v.verifier("chaque famille qui a des objets a une vraie icone (pas la silhouette)",
               all(table[o.famille] in noms and table[o.famille] != "silhouette" for o in RES.objets), True)
    jeu = tc.demarrer()
    attendu = carnet_tuiles.octets_de(images)
    debut = 0x8000 + 16 * TUILE0
    lu = [jeu.pb.memory[1, a] for a in range(debut, debut + len(attendu))]
    v.verifier("les tuiles du carnet sont en banque video 1 a partir de CC_TUILE0", lu == attendu, True)
    v.verifier("elles tiennent apres le titre, dans la banque", TUILE0 + 4 * len(images) <= 256, True)
    jeu.fin()


def test_la_grille_montre_l_icone_ou_la_silhouette(v):
    badges = objets_visibles("eleve", "badges")
    jeu = jeu_collection("eleve", obtenus=badges[:2])
    v.verifier("onglet Collection", tc.onglet(jeu).strip(), "Collection")
    v.verifier("objet obtenu : l'icone de sa famille", case(jeu, 0), tuiles_image("badge"))
    v.verifier("deuxieme objet obtenu : l'icone aussi", case(jeu, 1), tuiles_image("badge"))
    v.verifier("objet pas obtenu : la silhouette", case(jeu, 2), tuiles_image("silhouette"))
    v.verifier("12 cases par ecran : la 12e est dessinee (il y a assez de badges)", len(badges) >= 12 and
               case(jeu, 11) == tuiles_image("silhouette"), True)
    v.verifier("le curseur marque la premiere case", tc.rangee(jeu, 3)[1] != " ", True)
    tc.copier_capture(jeu, "T48-collection-grille")
    jeu.fin()


def test_seuls_les_objets_du_heros_et_les_communs(v):
    for heros in ("eleve", "gendarme", "educatrice", "rouxy"):
        jeu = jeu_collection(heros)
        n = len(objets_visibles(heros, "badges"))
        v.verifier("%s : le compteur de la liste Badges est 0/%d" % (heros, n), tc.rangee(jeu, 1)[1:19].strip().endswith("0/%d" % n), True)
        v.verifier("%s : n et wC4N sont les memes" % heros, jeu.lire("wC4N"), n)
        jeu.fin()
    v.verifier("les badges ne sont pas les memes pour deux heros", objets_visibles("eleve", "badges") != objets_visibles("gendarme", "badges"), True)


def test_les_touches_select_a_b_haut_bas(v):
    badges = objets_visibles("eleve", "badges")
    jeu = jeu_collection("eleve", obtenus=badges[:3])
    v.verifier("au depart : liste 0, curseur 0, pas de detail", (jeu.lire("wC4Sous"), jeu.lire("wC4Curseur"), jeu.lire("wC4Detail")), (0, 0, 0))
    touche(jeu, "select")
    v.verifier("Select : la case suivante", jeu.lire("wC4Curseur"), 1)
    v.verifier("le carnet est resté sur la page 4 (Select n'est pas gauche/droite)", jeu.lire("wCarnetPage"), tc.NUMEROS_DE_PAGE["CARNET_PAGE_COLLECTION"])
    touche(jeu, "a")
    v.verifier("A : le detail s'ouvre", jeu.lire("wC4Detail"), 1)
    nom = RES.objets[badges[1]].nom
    v.verifier("le detail montre le nom de l'objet obtenu", tc.rangee(jeu, 6)[1:19].strip(), nom)
    v.verifier("« B Retour » remplace « B Fermer »", "Retour" in tc.rangee(jeu, 17), True)
    tc.copier_capture(jeu, "T48-collection-detail")
    touche(jeu, "select")
    v.verifier("Select dans le detail : l'objet suivant", jeu.lire("wC4Curseur"), 2)
    touche(jeu, "select")
    v.verifier("objet pas obtenu : « ??? » et pas son nom", tc.rangee(jeu, 6)[1:19].strip(), "???")
    v.verifier("objet pas obtenu : « Pas encore trouvé. »", tc.rangee(jeu, 8)[1:19].strip(), "Pas encore trouvé.")
    tc.copier_capture(jeu, "T48-collection-detail-cache")
    touche(jeu, "b")
    v.verifier("B ferme le detail d'abord", (jeu.lire("wC4Detail"), tc.etat(jeu)), (0, tc.ETAT_CARNET))
    touche(jeu, "b")
    v.verifier("B encore : le carnet se ferme", tc.etat(jeu), tc.ETAT_EXPLORATION)
    jeu.fin()
    jeu = jeu_collection("eleve")
    touche(jeu, "down")
    v.verifier("Bas : la liste Autocollants, curseur au debut", (jeu.lire("wC4Sous"), jeu.lire("wC4Curseur")), (1, 0))
    v.verifier("la liste Autocollants s'appelle ainsi", tc.rangee(jeu, 1)[1:13].strip(), "Autocollants")
    touche(jeu, "up")
    touche(jeu, "up")
    v.verifier("Haut deux fois depuis la premiere : la derniere liste (en boucle)", jeu.lire("wC4Sous"), len(PAGES) - 1)
    for _ in range(1):
        touche(jeu, "down")
    v.verifier("Bas depuis la derniere : la premiere", jeu.lire("wC4Sous"), 0)
    touche(jeu, "right")
    v.verifier("Droite tourne toujours le carnet (page Episodes)", jeu.lire("wCarnetPage"), tc.NUMEROS_DE_PAGE["CARNET_PAGE_EPISODES"])
    touche(jeu, "left")
    touche(jeu, "left")
    v.verifier("Gauche aussi (page Carte)", jeu.lire("wCarnetPage"), tc.NUMEROS_DE_PAGE["CARNET_PAGE_CARTE"])
    touche(jeu, "select")
    v.verifier("Select n'a aucun effet sur les autres pages", jeu.lire("wC4Curseur"), 0)
    jeu.fin()


def test_une_famille_complete_donne_sa_recompense_une_seule_fois(v):
    famille = famille_numero("badge_club")
    dr = DR["DR_COLL_BADGE_CLUB_ELEVE"]
    siens = [o.numero for o in RES.objets if o.famille == famille and collection.PERSONNAGES[o.perso] in ("eleve", "commun")]
    v.verifier("la famille a des objets", len(siens) > 0, True)
    m_sans = siens[:-1]
    jeu = jeu_collection("eleve", obtenus=m_sans)
    drap = jeu.adresse("wDrapeaux")
    v.verifier("il en manque un : pas de drapeau, pas de message", (jeu.pb.memory[drap + dr // 8] >> (dr % 8)) & 1 | jeu.lire("wC4Msg"), 0)
    jeu.fin()
    jeu = jeu_collection("eleve", obtenus=siens)
    drap = jeu.adresse("wDrapeaux")
    v.verifier("tout y est : le drapeau est leve", (jeu.pb.memory[drap + dr // 8] >> (dr % 8)) & 1, 1)
    v.verifier("et la page dit la famille", jeu.lire("wC4Msg"), famille + 1)
    v.verifier("« Bravo »", tc.rangee(jeu, 12)[1:19].strip().startswith("Bravo"), True)
    v.verifier("le nom de la famille est ecrit", tc.rangee(jeu, 14)[1:19].strip(), collection.FAMILLES[famille][1])
    tc.copier_capture(jeu, "T48-collection-bravo")
    touche(jeu, "select")
    v.verifier("tant qu'on reste dans la page, le message reste", jeu.lire("wC4Msg"), famille + 1)
    touche(jeu, "right")
    touche(jeu, "left")
    v.verifier("on tourne la page et on revient : plus de message", jeu.lire("wC4Msg"), 0)
    v.verifier("mais le drapeau reste leve : la recompense ne sera plus redonnee", (jeu.pb.memory[drap + dr // 8] >> (dr % 8)) & 1, 1)
    jeu.fin()
    # un autre heros ne reçoit pas le drapeau de l'eleve
    jeu = jeu_collection("gendarme", obtenus=siens)
    drap = jeu.adresse("wDrapeaux")
    v.verifier("le gendarme n'a pas le drapeau de l'eleve", (jeu.pb.memory[drap + dr // 8] >> (dr % 8)) & 1, 0)
    jeu.fin()


def test_une_liste_vide_et_les_captures(v):
    # une liste vide, cherchee dans les donnees : un heros et une liste ou il n'a (et n'a jamais de commun) aucun objet
    vides = [(h, p) for h in HEROS for p in PAGES if not objets_visibles(h, p)]
    if not vides:
        print("      (aucune liste vide dans les donnees : le cas vide n'est pas essaye)")
    else:
        heros, page = vides[0]
        jeu = jeu_collection(heros)
        for _ in range(PAGES.index(page)):
            touche(jeu, "down")
        v.verifier("on est bien sur la liste %s" % page, jeu.lire("wC4Sous"), PAGES.index(page))
        v.verifier("%s / %s : la liste est vide" % (heros, page), jeu.lire("wC4N"), 0)
        v.verifier("la liste vide le dit", tc.rangee(jeu, 5)[3:16].strip(), "Rien ici pour")
        v.verifier("le compteur dit 0/0", tc.rangee(jeu, 1)[1:19].strip().endswith("0/0"), True)
        touche(jeu, "a")
        v.verifier("A sur une liste vide n'ouvre rien", jeu.lire("wC4Detail"), 0)
        touche(jeu, "select")
        v.verifier("Select sur une liste vide : le curseur reste a 0", jeu.lire("wC4Curseur"), 0)
        tc.copier_capture(jeu, "T48-collection-vide")
        jeu.fin()
    gen = objets_visibles("gendarme", "autocollants")
    jeu = jeu_collection("gendarme", obtenus=gen[::2])
    touche(jeu, "down")
    v.verifier("autre heros, autre liste : le compteur suit", jeu.lire("wC4N"), len(gen))
    tc.copier_capture(jeu, "T48-collection-autocollants")
    jeu.fin()


def test_les_familles_complete_ont_un_drapeau_pour_chaque_heros_qui_les_voit(v):
    """Si un objet (commun ou non) arrive dans une famille, chaque heros qui la voit doit avoir un drapeau : sinon sa
    recompense ne se donnerait jamais. Lit C4TabDrap dans page4.asm (4 entrees par famille), les noms dans drapeaux.inc."""
    with open(os.path.join(RACINE, "src", "carnet", "page4.asm"), encoding="utf-8") as f:
        texte = f.read()
    bloc = texte[texte.index("C4TabDrap:"):texte.index("ASSERT @ - C4TabDrap == COLL_FAM_NB * 4")]
    entrees = re.findall(r"FAMDR ([^;\n]+)", bloc)
    v.verifier("une ligne FAMDR par famille", len(entrees), NB_FAMILLES)
    manque = []
    for h in HEROS:
        for f in range(NB_FAMILLES):
            if any(o.famille == f and collection.PERSONNAGES[o.perso] in (h, "commun") for o in RES.objets):
                nom = [x.strip() for x in entrees[f].split(",")][HEROS[h]]
                if nom == "AUCUN_DR" or nom not in DR:
                    manque.append((h, collection.FAMILLES[f][0]))
    v.verifier("aucun couple (heros, famille) avec des objets n'est sans drapeau : %s" % manque, manque, [])
