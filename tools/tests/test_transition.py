"""T09 : changer d'ecran par les bords, avec fondu.

- le heros fait l'anneau B1, B2, B4, B6, B1 A PIED (chemin calcule sur la carte de collision lue dans la console,
  touches reellement enfoncees), et revient a son point de depart ;
- a chaque passage : numero d'ecran, grille, collision, memoire video et personnages sont ceux du nouvel ecran ;
- la position d'arrivee suit celle de depart (meme coordonnee le long du bord, ou la place libre la plus proche) ;
- un bord sans voisin bloque, la boite de dialogue bloque, la touche tenue continue le mouvement ;
- le fondu : palettes eclaircies puis rendues, duree courte, personnages de l'ancien ecran retires.
Le calcul « attendu » vient des fichiers de donnees (tools/cartes.py), pas du code assembleur.
"""
import io
import os
import shutil
import sys
from collections import deque

from outils import Jeu, RACINE, SORTIE, lire_constantes
from test_ecran import appeler, lire, lire_oam, verifier_ecran

# Les etats de la boucle sont LUS dans src/materiel.inc (jamais ecrits ici).
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_TRANSITION = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_TRANSITION"]

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
X_MAX, Y_MAX = 144, 128
TOUCHE = {"nord": "up", "est": "right", "sud": "down", "ouest": "left"}
ANNEAU = [("BOURG-01", "est"), ("BOURG-02", "nord"), ("BOURG-04", "ouest"), ("BOURG-06", "sud")]
DEPART = (72, 78)
_PH = lire_constantes(os.path.join(RACINE, "src", "transition.asm"), r"PH_[A-Z]+")
PH_SORTIE, PH_CHARGER, PH_ENTREE = _PH["PH_SORTIE"], _PH["PH_CHARGER"], _PH["PH_ENTREE"]


# ---------- le monde, tel que les donnees le decrivent ----------

class Monde:
    def __init__(self):
        self.ecrans, self.palettes, self.zones, self.persos = cartes.charger_ecrans(DONNEES)
        self.coll = {i: cartes.collision(e, self.persos) for i, e in self.ecrans.items()}
        self.par_numero = {e.numero: i for i, e in self.ecrans.items()}

    def libre(self, i, x, y):
        """Meme regle que EstLibre : les 4 coins des pieds (x + 4 / x + 11, y + 8 / y + 15)."""
        c = self.coll[i]
        return all(c[py // 8][px // 8] == 0
                   for px in (x + 4, x + 11) for py in (y + 8, y + 15))

    def arrivee_attendue(self, i, cote, v0):
        """Ou le heros doit arriver dans l'ecran i apres une sortie par `cote`, depuis la position v0 le long
        du bord : (x, y, ecart) avec la place libre la plus proche (ecart minimal), ou None."""
        if cote in ("est", "ouest"):
            x = 0 if cote == "est" else X_MAX
            libres = [y for y in range(Y_MAX + 1) if self.libre(i, x, y)]
            return x, libres, v0
        y = 0 if cote == "sud" else Y_MAX
        libres = [x for x in range(X_MAX + 1) if self.libre(i, x, y)]
        return libres, y, v0


def chemin(monde, i, coll, depart, but):
    """Plus court chemin (en pixels, une direction par pas) de `depart` a une position satisfaisant `but`.
    La collision est celle LUE DANS LA CONSOLE (wCollision), avec la regle d'EstLibre."""
    def libre(x, y):
        return all(coll[py // 8 * 20 + px // 8] & 1 == 0 for px in (x + 4, x + 11) for py in (y + 8, y + 15))
    vus = {depart: None}
    file = deque([depart])
    while file:
        p = file.popleft()
        if but(*p):
            pas = []
            while vus[p] is not None:
                p, d = vus[p]
                pas.append(d)
            return pas[::-1]
        x, y = p
        for d, (dx, dy) in (("right", (1, 0)), ("left", (-1, 0)), ("up", (0, -1)), ("down", (0, 1))):
            n = (x + dx, y + dy)
            if 0 <= n[0] <= X_MAX and 0 <= n[1] <= Y_MAX and n not in vus and libre(*n):
                vus[n] = (p, d)
                file.append(n)
    return None


# ---------- petits outils ----------

def attendre_fin(jeu, maxi=150):
    """Tick jusqu'a ce que la transition soit finie. Rend le nombre d'images."""
    n = 0
    while jeu.lire("hEtat") != 0 and n < maxi:
        jeu.attendre(1)
        n += 1
    assert jeu.lire("hEtat") == 0, "la transition ne finit pas"
    return n


def marcher(jeu, pas):
    """Marche pas a pas (1 pixel par image), en tenant la touche par series."""
    i = 0
    while i < len(pas):
        j = i
        while j < len(pas) and pas[j] == pas[i]:
            j += 1
        jeu.tenir(pas[i], j - i)
        i = j


def poser(jeu, x, y, direction=None):
    m = jeu.pb.memory
    m[jeu.adresse("hJoueurX")] = x
    m[jeu.adresse("hJoueurY")] = y


def coll_console(jeu):
    return lire(jeu, "wCollision", 360)


def numero_ecran(jeu):
    return jeu.lire("wEcranNum")


def sortir(jeu, cote, images=3):
    """Pousse la croix vers `cote` assez longtemps pour que le bord declenche, puis relache et attend la fin."""
    k = TOUCHE[cote]
    jeu.pb.button_press(k)
    jeu.attendre(images)
    jeu.pb.button_release(k)
    return attendre_fin(jeu)


def faire_l_anneau(v, jeu, monde, au_bord=None):
    """Le heros part de la brigade et fait B1 > B2 > B4 > B6 > B1 a pied, puis revient a son point de depart.
    Rend {identifiant: etat de la console juste apres l'arrivee dans cet ecran}."""
    etats = {}
    v.verifier("depart : ecran de la brigade", numero_ecran(jeu), monde.ecrans["BOURG-01"].numero)
    v.verifier("depart : position", jeu.position(), DEPART)
    e = io.BytesIO()
    jeu.pb.save_state(e)
    etats["BOURG-01"] = e
    for i, cote in ANNEAU:
        voisin = monde.ecrans[i].voisins[cote][1]
        assert numero_ecran(jeu) == monde.ecrans[i].numero
        # le but : etre au bord de ce cote
        if cote == "est":
            but = lambda x, y: x == X_MAX
        elif cote == "ouest":
            but = lambda x, y: x == 0
        elif cote == "nord":
            but = lambda x, y: y == 0
        else:
            but = lambda x, y: y == Y_MAX
        pas = chemin(monde, i, coll_console(jeu), jeu.position(), but)
        v.verifier(f"{i} : un chemin a pied mene au bord {cote}", pas is not None, True)
        marcher(jeu, pas)
        v.verifier(f"{i} : le heros est au bord {cote} (avant de continuer)", but(*jeu.position()), True)
        depart = jeu.position()
        v.verifier(f"{i} : toujours dans {i} au bord", numero_ecran(jeu), monde.ecrans[i].numero)
        sortir(jeu, cote)
        arrivee = jeu.position()
        v.verifier(f"{i} -> {voisin} par {cote} : on est dans {voisin}", numero_ecran(jeu), monde.ecrans[voisin].numero)
        etat = io.BytesIO()
        jeu.pb.save_state(etat)
        etats[voisin if voisin != "BOURG-01" or len(etats) < 4 else "BOURG-01-retour"] = etat
        if au_bord:
            au_bord(i, cote, voisin, depart, arrivee)
    # retour a pied au point de depart
    pas = chemin(monde, "BOURG-01", coll_console(jeu), jeu.position(), lambda x, y: (x, y) == DEPART)
    v.verifier("retour au point de depart : un chemin existe", pas is not None, True)
    marcher(jeu, pas)
    v.verifier("l'anneau est fait : le heros est revenu a son point de depart", jeu.position(), DEPART)
    return etats


def oam_attendue(monde, i):
    """(y, x) des morceaux de personnages poses dans l'ecran i, d'apres les donnees."""
    e = monde.ecrans[i]
    par_nom = {p.nom: p for p in monde.persos.liste}
    pos = []
    for p in e.persos:
        if p["presence"] != "toujours":
            continue            # T17 : un personnage a drapeau est absent tant que son drapeau est baisse (au demarrage : tous)
        for dc, dl in cartes.emprise(par_nom[p["nom"]]):
            pos.append((8 * (p["ligne"] + dl) + 16, 8 * (p["col"] + dc) + 8))
    return sorted(pos)


def verifier_nouvel_ecran(v, jeu, monde, i, nom):
    e = monde.ecrans[i]
    v.verifier(f"{nom} : numero d'ecran", numero_ecran(jeu), e.numero)
    verifier_ecran(v, jeu, e, monde.zones, monde.persos, nom)     # grille, collision, memoire video
    voisins = [0xFF if e.voisins[c][1] is None else monde.ecrans[e.voisins[c][1]].numero for c in cartes.COTES]
    v.verifier(f"{nom} : les 4 voisins", lire(jeu, "wVoisinNord", 4), voisins)
    oam = [(y, x) for (y, x, t, a) in lire_oam(jeu, 4, 36) if y != 0 or x != 0]
    v.verifier(f"{nom} : personnages = ceux de ce seul ecran", sorted(oam), oam_attendue(monde, i))
    v.verifier(f"{nom} : le heros est libre", monde.libre(i, *jeu.position()), True)
    v.verifier(f"{nom} : la boucle repart (etat exploration)", jeu.lire("hEtat"), 0)


# ---------- les tests ----------

def test_l_anneau_a_pied(v):
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    cas = []

    def au_bord(i, cote, voisin, depart, arrivee):
        # meme coordonnee le long du bord, cote oppose
        if cote in ("est", "ouest"):
            v.verifier(f"{i} -> {voisin} ({cote}) : arrivee du cote oppose",
                       arrivee[0], 0 if cote == "est" else X_MAX)
            libres = [y for y in range(Y_MAX + 1) if monde.libre(voisin, arrivee[0], y)]
            attendu = depart[1] if depart[1] in libres else min(libres, key=lambda y: abs(y - depart[1]))
            v.verifier(f"{i} -> {voisin} ({cote}) : meme hauteur que le depart ({depart[1]}), ou la place libre "
                       f"la plus proche", abs(arrivee[1] - depart[1]), abs(attendu - depart[1]))
        else:
            v.verifier(f"{i} -> {voisin} ({cote}) : arrivee du cote oppose",
                       arrivee[1], Y_MAX if cote == "nord" else 0)
            libres = [x for x in range(X_MAX + 1) if monde.libre(voisin, x, arrivee[1])]
            attendu = depart[0] if depart[0] in libres else min(libres, key=lambda x: abs(x - depart[0]))
            v.verifier(f"{i} -> {voisin} ({cote}) : meme colonne que le depart ({depart[0]}), ou la place libre "
                       f"la plus proche", abs(arrivee[0] - depart[0]), abs(attendu - depart[0]))
        verifier_nouvel_ecran(v, jeu, monde, voisin, f"{i} -> {voisin}")
        cas.append((i, voisin))
        jeu.photo(f"T09-bourg-{voisin[-2:]}-arrivee")

    faire_l_anneau(v, jeu, monde, au_bord)
    v.verifier("les quatre passages ont eu lieu, dans l'ordre",
               [c[1] for c in cas], ["BOURG-02", "BOURG-04", "BOURG-06", "BOURG-01"])
    verifier_nouvel_ecran(v, jeu, monde, "BOURG-01", "retour a la brigade")
    for i in ("01", "02", "04", "06"):
        src = jeu.photo(f"T09-bourg-{i}") if i == "01" else os.path.join(SORTIE, f"T09-bourg-{i}-arrivee.png")
        if i != "01":
            shutil.copy(src, os.path.join(SORTIE, f"T09-bourg-{i}.png"))
    jeu.fin()


def test_les_arrivees_sur_tout_le_bord(v):
    """Depuis chacun des huit passages, sur toute la longueur du bord : le heros arrive du cote oppose, jamais dans
    un mur, a la meme coordonnee si la place est libre, sinon a la place libre la plus proche le long du bord."""
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    etats = faire_l_anneau(Verif_muet(), jeu, monde)
    n_cas = 0
    pb_cas = []
    ecrans_de = {"BOURG-01": etats["BOURG-01"], "BOURG-02": etats["BOURG-02"], "BOURG-04": etats["BOURG-04"],
                 "BOURG-06": etats["BOURG-06"]}
    for i, cote in ANNEAU + [("BOURG-01", "nord"), ("BOURG-02", "ouest"), ("BOURG-04", "sud"), ("BOURG-06", "est")]:
        voisin = monde.ecrans[i].voisins[cote][1]
        horizontal = cote in ("est", "ouest")
        fixe = {"est": X_MAX, "ouest": 0, "nord": 0, "sud": Y_MAX}[cote]
        arr_fixe = {"est": 0, "ouest": X_MAX, "nord": Y_MAX, "sud": 0}[cote]
        maxi = Y_MAX if horizontal else X_MAX
        for v0 in list(range(0, maxi + 1, 3)) + [maxi]:
            x, y = (fixe, v0) if horizontal else (v0, fixe)
            if not monde.libre(i, x, y):
                continue
            ecrans_de[i].seek(0)
            jeu.pb.load_state(ecrans_de[i])
            poser(jeu, x, y)
            sortir(jeu, cote)
            n_cas += 1
            ax, ay = jeu.position()
            a_fixe, a_v = (ax, ay) if horizontal else (ay, ax)
            libres = [t for t in range(maxi + 1)
                      if monde.libre(voisin, *((arr_fixe, t) if horizontal else (t, arr_fixe)))]
            proche = min(abs(t - v0) for t in libres)
            ok = (numero_ecran(jeu) == monde.ecrans[voisin].numero and a_fixe == arr_fixe
                  and monde.libre(voisin, ax, ay) and abs(a_v - v0) == proche
                  and (a_v == v0 if v0 in libres else True))
            if not ok:
                pb_cas.append((i, cote, v0, (ax, ay), proche))
    v.verifier(f"{n_cas} sorties essayees sur les 8 passages : toutes arrivent du bon cote, libres, au plus pres",
               pb_cas, [])
    print(f"      ({n_cas} sorties essayees)")
    v.verifier("une trentaine de sorties au moins essayees", n_cas >= 30, True)
    jeu.fin()


class Verif_muet:
    """Un verificateur qui ne compte ni n'affiche rien (le test qui s'en sert regarde autre chose)."""
    def verifier(self, nom, obtenu, attendu):
        assert obtenu == attendu, f"{nom} : obtenu {obtenu}, attendu {attendu}"


def test_arrivee_sur_une_case_bloquee_cherche_le_long_du_bord(v):
    """Cas force : on bloque en memoire les cases d'arrivee, le heros doit prendre la place libre la plus proche
    le long du bord, puis (si tout le bord est bloque) reculer vers l'interieur. Jamais dans un mur."""
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    etat = io.BytesIO()
    jeu.pb.save_state(etat)
    # B1 > B2 par l'est a la hauteur de la route (y = 112) : on cherche ce qui est libre a l'arrivee dans B2
    y0 = 112
    libres_b2 = [y for y in range(Y_MAX + 1) if monde.libre("BOURG-02", 0, y)]
    v.verifier("la route est libre a l'arrivee dans B2", y0 in libres_b2, True)
    # on charge d'abord B2 en memoire pour pouvoir ecrire dans sa collision : impossible avant le chargement.
    # On utilise donc un point d'arret : au moment ou PlacerHeros est appele, on bloque les cases autour de y0.
    adresse_placer = jeu.adresse("PlacerHeros")
    coll = jeu.adresse("wCollision")

    def bloquer(_):
        for ligne in range(12, 16):       # tout le passage de la route : lignes 12 a 15, colonnes 0 a 3
            for col in range(0, 4):
                jeu.pb.memory[coll + ligne * 20 + col] = 1
    jeu.pb.hook_register(0, adresse_placer, bloquer, None)
    poser(jeu, X_MAX, y0)
    sortir(jeu, "est")
    jeu.pb.hook_deregister(0, adresse_placer)
    ax, ay = jeu.position()
    cases = lire(jeu, "wCollision", 360)
    def libre(x, y):
        return all(cases[py // 8 * 20 + px // 8] & 1 == 0 for px in (x + 4, x + 11) for py in (y + 8, y + 15))
    v.verifier("route bloquee a l'arrivee : le heros est sur une place libre (jamais dans un mur)", libre(ax, ay), True)
    v.verifier("... du cote gauche de l'ecran", ax <= 4 * 7, True)
    proches = [y for y in range(Y_MAX + 1) if libre(0, y)]
    if ax == 0:
        v.verifier("... et c'est la place libre la plus proche le long du bord",
                   abs(ay - y0), min(abs(y - y0) for y in proches))
    jeu.fin()


def test_un_bord_sans_voisin_bloque(v):
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    etats = faire_l_anneau(Verif_muet(), jeu, monde)
    ferme = {"BOURG-01": ("sud", "ouest"), "BOURG-02": ("sud",),     # (son bord est mene a BOURG-16 depuis la liaison du 25 nov. 2026)
             "BOURG-04": ("nord", "est"), "BOURG-06": ("nord", "ouest")}
    n = 0
    for i, cotes in ferme.items():
        for cote in cotes:
            horizontal = cote in ("est", "ouest")
            fixe = {"est": X_MAX, "ouest": 0, "nord": 0, "sud": Y_MAX}[cote]
            maxi = Y_MAX if horizontal else X_MAX
            essais = [t for t in range(0, maxi + 1, 12) if monde.libre(i, *((fixe, t) if horizontal else (t, fixe)))]
            # et, pour que le bord soit toujours teste meme s'il est ferme par une haie : on ouvre en memoire
            # tout le bord (3 cases de profondeur) comme si une case libre y donnait sur le vide
            for ouvert in (False, True):
                for t in (essais if not ouvert else list(range(0, maxi + 1, 24))):
                    etats[i].seek(0)
                    jeu.pb.load_state(etats[i])
                    if ouvert:
                        coll = jeu.adresse("wCollision")
                        for ligne in range(18):
                            for col in range(20):
                                prof = {"est": 19 - col, "ouest": col, "nord": ligne, "sud": 17 - ligne}[cote]
                                if prof < 3:
                                    jeu.pb.memory[coll + ligne * 20 + col] = 0
                    x, y = (fixe, t) if horizontal else (t, fixe)
                    poser(jeu, x, y)
                    jeu.pb.button_press(TOUCHE[cote])
                    etat_vu = 0
                    for _ in range(12):
                        jeu.attendre(1)
                        etat_vu |= jeu.lire("hEtat")
                    jeu.pb.button_release(TOUCHE[cote])
                    jeu.attendre(2)
                    n += 1
                    if (jeu.position() != (x, y) or etat_vu or numero_ecran(jeu) != monde.ecrans[i].numero):
                        v.verifier(f"{i} : bord {cote} sans voisin bloque (depart {(x, y)}, ouvert={ouvert})",
                                   (jeu.position(), etat_vu, numero_ecran(jeu)),
                                   ((x, y), 0, monde.ecrans[i].numero))
    v.verifier(f"{n} essais contre un bord sans voisin : le heros ne bouge pas, l'ecran ne change pas", True, True)
    jeu.fin()


def test_ecran_absent_et_boite_ouverte_bloquent(v):
    jeu = Jeu()
    jeu.attendre(180)
    for numero, existe in [(0, True), (1, True), (3, True), (5, True), (2, False), (4, False), (6, False),
                           (112, True), (113, True), (114, False), (115, False), (0xFF, False)]:   # T10 : INT-01 et INT-02 existent
        res = appeler(jeu, "EcranExiste", A=numero)
        v.verifier(f"EcranExiste({numero})", res["carry"], existe)
    # boite de dialogue ouverte : on ne change pas d'ecran, meme au bord
    jeu.pb.memory[jeu.adresse("hBoite")] = 1
    poser(jeu, X_MAX, 112)
    jeu.pb.button_press("right")
    jeu.attendre(10)
    jeu.pb.button_release("right")
    jeu.attendre(2)
    v.verifier("boite ouverte : pas de transition", (jeu.lire("hEtat"), jeu.position(), numero_ecran(jeu)),
               (0, (X_MAX, 112), 0))
    jeu.fin()


def test_la_touche_tenue_continue_le_mouvement(v):
    """Le heros tient « droite » en traversant : il continue sa route dans le nouvel ecran, sans a-coup."""
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    poser(jeu, X_MAX - 5, 112)
    jeu.pb.button_press("right")
    jeu.attendre(5 + 1)
    vu = False
    for _ in range(80):
        jeu.attendre(1)
        if jeu.lire("hEtat") == ETAT_TRANSITION:
            vu = True
        if vu and jeu.lire("hEtat") == 0:
            break
    jeu.attendre(10)
    x, y = jeu.position()
    jeu.attendre(10)
    x2, y2 = jeu.position()
    jeu.pb.button_release("right")
    v.verifier("on est dans B2", numero_ecran(jeu), monde.ecrans["BOURG-02"].numero)
    # (T10 : la phase entre les images du test et celles de la console depend de la duree du chargement ;
    # on compte donc le chemin parcouru entre deux mesures, pas la position absolue.)
    v.verifier("il est reparti du bord gauche, sur la meme ligne", (0 < x <= 12, y), (True, 112))
    v.verifier("il a marche vers la droite d'un pixel par image (10 pixels en 10 images, sans a-coup)",
               (x2 - x, y2), (10, 112))
    jeu.fin()


def attendu_fondu(sauve, niveau):
    out = []
    for k in range(0, 128, 2):
        c = sauve[k] | (sauve[k + 1] << 8)
        ch = [(c >> s) & 31 for s in (0, 5, 10)]
        ch = [31 - (((31 - a) * (4 - niveau)) >> 2) for a in ch]
        n = ch[0] | (ch[1] << 5) | (ch[2] << 10)
        out += [n & 255, n >> 8]
    return out


def test_le_fondu(v):
    monde = Monde()
    jeu = Jeu()
    jeu.attendre(180)
    poser(jeu, X_MAX, 112)
    ancien = oam_attendue(monde, "BOURG-01")
    nouveau = oam_attendue(monde, "BOURG-02")
    v.verifier("les personnages des deux ecrans different", ancien != nouveau, True)

    # a chaque envoi de palettes demande (juste apres FondrePalettes) : le niveau et les 128 octets
    envois = []

    def au_envoi(_):
        envois.append((jeu.lire("wTrPhase"), jeu.lire("wTrNiveau"),
                       lire(jeu, "wPalDecor", 64) + lire(jeu, "wPalPersos", 64), lire(jeu, "wPalSauve", 128)))
    jeu.pb.hook_register(0, jeu.adresse("DemanderPalettes"), au_envoi, None)

    jeu.pb.button_press("right")
    jeu.attendre(3)
    jeu.pb.button_release("right")
    images = 3
    mauvais = []
    pos_sortie = set()
    while jeu.lire("hEtat") == ETAT_TRANSITION and images < 150:
        phase = jeu.lire("wTrPhase")
        oam = sorted((y, x) for (y, x, t, a) in lire_oam(jeu, 4, 36) if (y, x) != (0, 0))
        if phase == PH_SORTIE:
            pos_sortie.add(jeu.position())
            if oam != ancien:
                mauvais.append(("oam sortie", oam))
        if phase == PH_ENTREE and oam != nouveau:
            mauvais.append(("oam entree", oam))
        jeu.attendre(1)
        images += 1
    jeu.pb.hook_deregister(0, jeu.adresse("DemanderPalettes"))
    v.verifier("personnages : ceux de l'ancien ecran pendant la sortie, ceux du nouveau des l'entree", mauvais, [])
    v.verifier("le heros ne bouge pas pendant la sortie", len(pos_sortie) <= 1, True)
    v.verifier("niveaux demandes : 1 2 3 4 (sortie) puis 3 2 1 0 (entree)",
               [(p, n) for p, n, _, _ in envois],
               [(PH_SORTIE, 1), (PH_SORTIE, 2), (PH_SORTIE, 3), (PH_SORTIE, 4),
                (PH_ENTREE, 3), (PH_ENTREE, 2), (PH_ENTREE, 1), (PH_ENTREE, 0)])
    faux = [(p, n) for p, n, pal, sauve in envois if pal != attendu_fondu(sauve, n)]
    v.verifier("palettes = formule (31 - (31 - canal) x (4 - niveau) / 4) a chaque pas", faux, [])
    v.verifier("au niveau 4 : tout est blanc ($7FFF)", envois[3][2], [0xFF, 0x7F] * 64)
    v.verifier("au niveau 0 : les vraies couleurs", envois[-1][2], envois[-1][3])
    v.verifier(f"duree totale ({images} images) : entre 0,2 et 0,6 seconde", 12 <= images <= 36, True)
    pal = lire(jeu, "wPalDecor", 64) + lire(jeu, "wPalPersos", 64)
    v.verifier("a la fin, les vraies couleurs sont dans les copies de travail", pal, envois[-1][3])
    v.verifier("la file d'ecritures est vide", jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
    jeu.fin()


def test_captures_du_fondu(v):
    """Une image au milieu du fondu de sortie et une au milieu de l'entree : pour les regarder."""
    jeu = Jeu()
    jeu.attendre(180)
    poser(jeu, X_MAX, 112)
    jeu.pb.button_press("right")
    jeu.attendre(3)
    jeu.pb.button_release("right")
    jeu.attendre(3)
    jeu.photo("T09-fondu-sortie")
    while jeu.lire("wTrPhase") != PH_ENTREE:
        jeu.attendre(1)
    jeu.attendre(3)
    jeu.photo("T09-fondu-entree")
    attendre_fin(jeu)
    jeu.photo("T09-fondu-fini")
    v.verifier("images faites", os.path.exists(os.path.join(SORTIE, "T09-fondu-fini.png")), True)
    jeu.fin()
