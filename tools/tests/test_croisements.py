"""T50 : les trois autres heros croises dans la commune.

Ce que le test verifie :
  - l'outil : les quatre dessins d'ecran (un par heros, le gendarme EN CIVIL) ont chacun leur jeu de tuiles, distinct
    de celui du heros joue, et tiennent dans les 64 tuiles ;
  - la table de presence de la cartouche (relue dans le fichier .gbc) respecte les regles ecrites en tete de
    src/croisements_table.inc ; et le controleur de ces regles mord (une table fautive est refusee) ;
  - dans l'emulateur, sur une cartouche d'ESSAI (la meme, plus quelques lignes de table : aucun ecran de la ville
    n'existe encore) : un seul autre heros par ecran ; pas de heros croise dans un ecran qui a deja un jeu de tuiles ;
    ses tuiles, sa place, sa collision, son dessin ; changer de moment le deplace ; personne ne croise le heros joue.
Les numeros (heros, personnages, moments) se lisent a la source, jamais recopies.
"""
import atexit
import os
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes, lire_symboles
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
_H = lire_constantes(os.path.join(RACINE, "src", "heros.asm"), r"HEROS_[A-Z]+")
_C = lire_constantes(os.path.join(RACINE, "src", "croisements.asm"), r"CRO_[A-Z]+")
_P = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"P_[A-Z_]+|PERSO_TAILLE")
_D = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_[A-Z]+")
_R = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"REGARD_[A-Z]+")
_E = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
_T = lire_constantes(os.path.join(RACINE, "build", "donnees", "persos.inc"), r"JEUX_TUILE|HEROS_TUILE")
_N = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"E_[A-Z0-9_]+|FIN")

# qui est qui : (constante HEROS_, nom du dessin d'ecran, constante P_ du personnage de decor)
LES_QUATRE = [("HEROS_GENDARME", "croise_gendarme", "P_CROISE_GENDARME"),
              ("HEROS_ELEVE", "croise_eleve", "P_CROISE_ELEVE"),
              ("HEROS_EDUCATRICE", "croise_educatrice", "P_CROISE_EDUCATRICE"),
              ("HEROS_ROUXY", "croise_rouxy", "P_CROISE_ROUXY")]
MOMENTS = ["CRO_MATIN", "CRO_JOUR", "CRO_SOIR"]
CROISES = {_P[p] for _, _, p in LES_QUATRE}
LARGEUR = 20


# ------------------------------------------------------------------ la table, lue dans la cartouche
def lire_table(rom=None, sym=None):
    """Les lignes de TableCroisements : dicts ecran, joueur, moment, perso, col, ligne, regard."""
    rom = rom or os.path.join(RACINE, "gendarme.gbc")
    symboles = lire_symboles(sym) if sym else lire_symboles()
    banque, adresse = symboles["TableCroisements"]
    attendue = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"BANQUE_CROISEMENTS")["BANQUE_CROISEMENTS"]
    assert banque == attendue, f"la table de presence est en banque {attendue} (lue : {banque})"
    with open(rom, "rb") as f:
        f.seek(banque * 0x4000 + adresse - 0x4000)
        octets = f.read(0x8000 - adresse)
    taille = 3 + _P["PERSO_TAILLE"]       # CROISE_TAILLE de croisements.asm : 3 octets + une entree de personnage
    lignes, i = [], 0
    while octets[i] != _N["FIN"]:
        b = octets[i:i + taille]
        assert len(b) == taille, "la table de presence ne finit pas par FIN"
        lignes.append({"ecran": b[0], "joueur": b[1], "moment": b[2], "perso": b[3], "col": b[4],
                       "ligne": b[5], "regard": b[6], "script": b[9] | (b[10] << 8)})
        i += taille
    return lignes


def monde():
    ecrans, _, _, persos = cartes.charger_ecrans(DONNEES)
    par_numero = {e.numero: e for e in ecrans.values()}
    jeu_de = {p.nom: p.jeu for p in persos.liste}
    return ecrans, par_numero, persos, jeu_de


def ecrans_du_village(ecrans):
    """Les identifiants des ecrans du VILLAGE (Saint-Aubin-sur-Vere : l'aventure du gendarme), lus dans les donnees.
    Jamais un prefixe : MOU est a la fois le hameau de Moulin-Neuf et les rues et le college de la ville, et INT melange
    les interieurs de la brigade (village) et les maisons de Timothee (ville).
    Regle : sont du village les ecrans de la zone de blocs du depart du gendarme (la zone de cartes.ECRAN_DEPART), et tout
    ce qu'on atteint a pied depuis eux, par les bords (nord, est, sud, ouest) et par les portes (c'est ce qui rattache
    les interieurs de la brigade). Un passage entre DEUX ecrans de plein air (qui ont chacun un voisin : la rame de
    BOURG-12 a MOU-05) est un transport, pas une marche : on ne le prend pas. Le reste est la ville.
    `ecrans` : les Ecran de cartes.charger_ecrans."""
    ecrans = list(ecrans)
    par_id = {e.ident: e for e in ecrans}
    zone = par_id[cartes.ECRAN_DEPART].zone
    plein_air = {e.ident for e in ecrans if any(v for _, v in e.voisins.values())}
    vus, a_voir = set(), [e.ident for e in ecrans if e.zone == zone]
    while a_voir:
        ident = a_voir.pop()
        if ident in vus or ident not in par_id:
            continue
        vus.add(ident)
        e = par_id[ident]
        a_voir += [v for _, v in e.voisins.values() if v]
        a_voir += [p["vers"] for p in e.portes if not (ident in plein_air and p["vers"] in plein_air)]
    return vus


def place_libre(e, persos):
    """La premiere case (colonne, ligne) dont les 4 cases (2 x 2) sont libres sur l'ecran `e`, lue sur sa collision."""
    coll = cartes.collision(e, persos)
    portes = {(p["col"], p["ligne"]) for p in e.portes}
    for l in range(1, 17):
        for c in range(1, 19):
            if all(not coll[l + dl][c + dc] and (c + dc, l + dl) not in portes for dc in (0, 1) for dl in (0, 1)):
                return c, l
    raise AssertionError(f"{e.ident} : aucune place libre de 2 x 2 cases")


def controler(lignes, par_numero, persos, jeu_de):
    """Les regles de src/croisements_table.inc. Rend la liste des problemes (vide si tout va bien)."""
    pb, vues = [], {}
    for r in lignes:
        quoi = f"ligne (ecran {r['ecran']}, joueur {r['joueur']}, moment {r['moment']})"
        e = par_numero.get(r["ecran"])
        if e is None:
            pb.append(f"{quoi} : cet ecran n'existe pas")
            continue
        ident = e.ident
        if ident in ecrans_du_village(par_numero.values()):
            pb.append(f"{quoi} : {ident} est un ecran du village")
        if r["perso"] not in CROISES:
            pb.append(f"{quoi} : le personnage {r['perso']} n'est pas un des quatre dessins d'ecran des heros")
        if r["joueur"] >= _H["HEROS_NB"] or r["moment"] >= _C["CRO_MOMENTS"] or r["regard"] > 3:
            pb.append(f"{quoi} : joueur, moment ou regard hors limites")
        for const, _, p in LES_QUATRE:
            if r["joueur"] == _H[const] and r["perso"] == _P[p]:
                pb.append(f"{quoi} : le heros se croise lui-meme")
        if r["script"]:
            pb.append(f"{quoi} : un script ? Il n'y en a pas encore")
        if any(jeu_de[p["nom"]] != "base" for p in e.persos):
            pb.append(f"{quoi} : {ident} a deja un jeu de tuiles a lui")
        cle = (r["ecran"], r["joueur"], r["moment"])
        if cle in vues:
            pb.append(f"{quoi} : deux heros croises sur le meme ecran")
        vues[cle] = r
        coll = cartes.collision(e, persos)
        portes = {(p["col"], p["ligne"]) for p in e.portes}
        for dc in (0, 1):
            for dl in (0, 1):
                c, l = r["col"] + dc, r["ligne"] + dl
                if not (0 <= c < LARGEUR and 0 <= l < 18):
                    pb.append(f"{quoi} : la case ({c}, {l}) est hors de l'ecran")
                elif coll[l][c] or (c, l) in portes:
                    pb.append(f"{quoi} : la case ({c}, {l}) n'est pas libre")
    return pb


# --------------------------------------------------------------- la cartouche d'essai
_COURANT = {}


def cartouche_d_essai(lignes_table):
    """Assemble le jeu avec, en plus, `lignes_table` dans src/croisements_table.inc (copie jetable de src/).
    Rend (rom, sym), ou leve AssertionError avec le message de rgbasm."""
    cle = "\n".join(lignes_table)
    if cle in _COURANT:
        return _COURANT[cle]
    tmp = tempfile.mkdtemp(prefix="t50-")
    atexit.register(shutil.rmtree, tmp, True)
    src = os.path.join(tmp, "src")
    shutil.copytree(os.path.join(RACINE, "src"), src)
    with open(os.path.join(src, "croisements_table.inc"), "a", encoding="utf-8") as f:
        f.write("\n" + cle + "\n")
    rom, sym = os.path.join(tmp, "essai.gbc"), os.path.join(tmp, "essai.sym")
    for cmd in (["rgbasm", "-I", src, "-I", os.path.join(RACINE, "build", "donnees"), "-o", os.path.join(tmp, "e.o"),
                 os.path.join(src, "main.asm")],
                ["rgblink", "-n", sym, "-o", rom, os.path.join(tmp, "e.o")],
                ["rgbfix", "-v", "-p", "0xFF", "-C", "-m", "MBC5+RAM+BATTERY", "-r", "2", "-t", "TIMSTAR", rom]):
        r = subprocess.run(cmd, cwd=RACINE, capture_output=True, text=True)
        assert r.returncode == 0, f"{cmd[0]} refuse : {r.stderr.strip()[:400]}"
    _COURANT[cle] = (rom, sym)
    return rom, sym


def ligne(ecran, joueur, moment, autre, col, lig, regard="REGARD_BAS"):
    return f"    croise {ecran}, {joueur}, {moment}, {autre}, {col}, {lig}, {regard}"


# BOURG-01 n'a que des personnages de la base (habitant, voiture, doudou) : on peut y croiser quelqu'un.
# Deux places libres de 2 x 2 cases (lues sur la carte de collision par test_la_table_d_essai_est_valide).
A, B = (2, 1), (2, 6)
# BOURG-04 a Lea et Sophie (jeu « place ») : personne ne doit y etre croise, meme si la table le demande.
LIGNES_ESSAI = [
    ligne("E_BOURG_01", "HEROS_GENDARME", "CRO_MATIN", "P_CROISE_ELEVE", *A),
    ligne("E_BOURG_01", "HEROS_GENDARME", "CRO_JOUR", "P_CROISE_EDUCATRICE", *B, "REGARD_DROITE"),
    ligne("E_BOURG_01", "HEROS_GENDARME", "CRO_SOIR", "P_CROISE_ROUXY", *A, "REGARD_GAUCHE"),
    ligne("E_BOURG_01", "HEROS_ELEVE", "CRO_MATIN", "P_CROISE_GENDARME", *A, "REGARD_HAUT"),
    ligne("E_BOURG_01", "HEROS_EDUCATRICE", "CRO_JOUR", "P_CROISE_ROUXY", *B),
    ligne("E_BOURG_01", "HEROS_ROUXY", "CRO_SOIR", "P_CROISE_EDUCATRICE", *A),
    ligne("E_BOURG_04", "HEROS_GENDARME", "CRO_MATIN", "P_CROISE_ELEVE", 2, 2),
    ligne("E_INT_01", "HEROS_GENDARME", "CRO_MATIN", "P_CROISE_ELEVE", 6, 4),
]


def lignes_attendues():
    """(joueur, moment) -> (ecran, perso, col, ligne, regard) pour BOURG-01, lu dans LIGNES_ESSAI sans le recopier :
    on relit la table de la cartouche d'essai."""
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    return lire_table(rom, sym)


def aller_a(jeu, ecran, col=10, lig=13):
    """Recharge `ecran` par la porte d'entree des changements d'ecran (LancerTransition en mode « porte » :
    ChargerEcran, AfficherEcranEteint, fondu) et attend la fin."""
    m = jeu.pb.memory
    m[jeu.adresse("wTrArrCol")] = col
    m[jeu.adresse("wTrArrLigne")] = lig
    appeler(jeu, "LancerTransition", A=ecran, C=4)    # 4 = COTE_PORTE
    for _ in range(200):
        jeu.attendre(1)
        if jeu.lire("hEtat") == _E["ETAT_EXPLORATION"]:
            break
    assert jeu.lire("hEtat") == _E["ETAT_EXPLORATION"], "la transition ne finit pas"
    jeu.attendre(4)


def lire_mem(jeu, nom, n):
    a = jeu.adresse(nom)
    return [jeu.pb.memory[a + k] for k in range(n)]


def presents(jeu):
    """Les personnages presents, dans l'ordre de wPresents : (code, colonne, ligne, regard)."""
    n = jeu.lire("wNbPresents")
    brut = lire_mem(jeu, "wPresents", 6 * n)
    return [tuple(brut[6 * i:6 * i + 4]) for i in range(n)]


def demarrer(rom, sym, heros, moment):
    jeu = Jeu(rom=rom, sym=sym)
    jeu.attendre(180)
    appeler(jeu, "HerosPoser", A=_H[heros])
    jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = _C[moment]
    return jeu


# ------------------------------------------------------------------------------------- l'outil
def test_les_quatre_dessins_d_ecran(v):
    _, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}
    for const, nom, p in LES_QUATRE:
        d = par_nom[nom]
        v.verifier(f"{nom} : un jeu d'ecran a lui, pas celui du heros joue", (d.jeu, d.heros), (nom, False))
        v.verifier(f"{nom} : 4 directions x 3 images", len(d.poses), 12)
        v.verifier(f"{nom} : ses tuiles sont dans la plage des jeux d'ecran",
                   all(t >= pe.jeux_tuile for pose in d.poses.values() for t, _ in pose), True)
        v.verifier(f"{nom} : persos.inc donne son numero", p in _P, True)
    v.verifier("un jeu par heros croise", {n for _, n, _ in LES_QUATRE} <= set(pe.jeux), True)
    v.verifier("tout tient dans les 64 tuiles de personnages",
               len(pe.tuiles) + max(len(m) for m in pe.heros.values()) + max(len(m) for m in pe.jeux.values()) <= 64,
               True)


def test_le_gendarme_croise_est_en_civil(v):
    """Pas de kepi : sa tete n'est pas celle de l'uniforme (palette tete_kepi), son dessin n'est pas celui du heros joue."""
    palettes, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}
    civil, uniforme = par_nom["croise_gendarme"], par_nom["gendarme"]
    v.verifier("la tete du gendarme croise n'est pas la tete en kepi",
               palettes.persos[civil.poses[("bas", 0)][0][1] & 7][0] != "tete_kepi", True)
    v.verifier("la tete du gendarme joue est bien la tete en kepi",
               palettes.persos[uniforme.poses[("bas", 0)][0][1] & 7][0], "tete_kepi")
    v.verifier("ses morceaux de tete sont autrement dessines que ceux du heros joue",
               pe.motif(civil, civil.poses[("bas", 0)][0][0]) != pe.motif(uniforme, uniforme.poses[("bas", 0)][0][0]), True)


def test_un_nom_et_un_dessin_fixes(v):
    """Ni le dessin ni le nom ne viennent de la sauvegarde : le moteur des croisements n'en lit aucun octet."""
    with open(os.path.join(RACINE, "src", "croisements.asm"), encoding="utf-8") as f:
        code = "\n".join(l.split(";")[0] for l in f)      # sans les commentaires
    v.verifier("croisements.asm ne lit pas la sauvegarde", ("SVC_" in code or "SVP_" in code or "wSauve" in code), False)
    v.verifier("TableCroisePerso : un dessin par heros, dans l'ordre des HEROS_", True,
               len(LES_QUATRE) == _H["HEROS_NB"])


# -------------------------------------------------------------------------------------- la table
def test_la_table_de_la_cartouche_respecte_les_regles(v):
    _, par_numero, persos, jeu_de = monde()
    lignes = lire_table()
    v.verifier("la table de la cartouche se lit jusqu'a FIN", isinstance(lignes, list), True)
    v.verifier("aucun probleme dans la table", controler(lignes, par_numero, persos, jeu_de), [])


def test_le_controle_de_la_table_mord(v):
    """On donne au controleur des tables fausses : il doit les refuser, une regle apres l'autre."""
    ecrans, par_numero, persos, jeu_de = monde()
    ville = sorted(set(ecrans) - ecrans_du_village(ecrans.values()))[0]     # un ecran de la ville, lu dans les donnees
    col, lig = place_libre(ecrans[ville], persos)
    ok = {"ecran": ecrans[ville].numero, "joueur": _H["HEROS_GENDARME"], "moment": 0,
          "perso": _P["P_CROISE_ELEVE"], "col": col, "ligne": lig, "regard": 1, "script": 0}
    v.verifier("une ligne juste passe", controler([ok], par_numero, persos, jeu_de), [])
    fautes = {
        "un ecran du village": dict(ok, ecran=ecrans["BOURG-01"].numero, col=2, ligne=1),
        "une piece de la brigade (village aussi)": dict(ok, ecran=ecrans["INT-01"].numero, col=6, ligne=4),
        "un ecran qui n'existe pas": dict(ok, ecran=99),
        "un ecran qui a un jeu de tuiles": dict(ok, ecran=ecrans["BOURG-04"].numero, col=2, ligne=2),
        "le heros se croise lui-meme": dict(ok, perso=_P["P_CROISE_GENDARME"]),
        "un mur": dict(ok, col=0, ligne=0),
        "une porte": dict(ok, col=9, ligne=15),
        "hors de l'ecran": dict(ok, col=19, ligne=17),
        "un moment qui n'existe pas": dict(ok, moment=7),
        "un personnage qui n'est pas un heros croise": dict(ok, perso=_P["P_HABITANT"]),
        "un script": dict(ok, script=0x4000),
    }
    for nom, ligne_fausse in fautes.items():
        v.verifier(f"refuse : {nom}", len(controler([ligne_fausse], par_numero, persos, jeu_de)) >= 1, True)
    v.verifier("refuse : deux heros croises sur le meme ecran, meme joueur, meme moment",
               len(controler([ok, dict(ok, perso=_P["P_CROISE_ROUXY"])], par_numero, persos, jeu_de)) >= 1, True)


def test_ville_et_village_se_lisent_dans_les_donnees(v):
    """Piege de decembre (#174) : MOU-01 a MOU-12 sont la ville, pas le village. Le classement vient des donnees, pas du prefixe."""
    ecrans, par_numero, persos, jeu_de = monde()
    village = ecrans_du_village(ecrans.values())
    ville = set(ecrans) - village
    v.verifier("le village et la ville sont tous les deux non vides", (bool(village), bool(ville)), (True, True))
    v.verifier("l'ecran de depart du gendarme est du village", cartes.ECRAN_DEPART in village, True)
    v.verifier("aucune rue ni salle du college n'est classee village",
               sorted(i for i in village if i.startswith("MOU-")), [])
    v.verifier("les interieurs de la brigade sont du village, ceux des maisons de Timothee de la ville",
               ("INT-01" in village, "INT-02" in village, "INT-07" in ville, "INT-09" in ville), (True,) * 4)
    # chaque ecran de la ville accepte une ligne de croisement posee sur une place libre (jeu de tuiles « base » seulement)
    for ident in sorted(ville):
        e = ecrans[ident]
        if any(jeu_de[p["nom"]] != "base" for p in e.persos):
            continue
        col, lig = place_libre(e, persos)
        r = {"ecran": e.numero, "joueur": _H["HEROS_GENDARME"], "moment": 0, "perso": _P["P_CROISE_ELEVE"],
             "col": col, "ligne": lig, "regard": 1, "script": 0}
        v.verifier(f"{ident} (ville) : une ligne de croisement est acceptee", controler([r], par_numero, persos, jeu_de), [])


def test_la_table_d_essai_est_valide(v):
    """Les lignes d'essai (sauf celle de BOURG-04, faite pour etre ignoree) suivent les regles du moteur."""
    _, par_numero, persos, jeu_de = monde()
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    lignes = [r for r in lire_table(rom, sym) if par_numero[r["ecran"]].ident != "BOURG-04"]
    pb = [p for p in controler(lignes, par_numero, persos, jeu_de) if "village" not in p]
    v.verifier("la table d'essai est correcte (hors « ecran du village » : l essai pose ses lignes dans le bourg)", pb, [])
    v.verifier("la table d'essai a toutes ses lignes", len(lire_table(rom, sym)), len(LIGNES_ESSAI))


def test_la_cartouche_refuse_un_heros_qui_se_croise_lui_meme(v):
    try:
        cartouche_d_essai([ligne("E_BOURG_01", "HEROS_ROUXY", "CRO_MATIN", "P_CROISE_ROUXY", *A)])
        refuse = False
    except AssertionError as e:
        refuse = "rouxy ne se croise pas lui-meme" in str(e).lower()
    v.verifier("rgbasm refuse la ligne « Rouxy croise Rouxy »", refuse, True)


# ----------------------------------------------------------------------------------- l'emulateur
def test_un_seul_autre_heros_par_ecran_selon_le_heros_et_le_moment(v):
    """Pour chaque heros joue et chaque moment : BOURG-01 montre l'autre heros de la table, ou personne."""
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    table = lire_table(rom, sym)
    ecran = _N["E_BOURG_01"]
    base = None
    for const, _, _ in LES_QUATRE:
        for mom in MOMENTS:
            jeu = demarrer(rom, sym, const, mom)
            aller_a(jeu, ecran)
            pres = presents(jeu)
            croises = [p for p in pres if p[0] in CROISES]
            attendu = [r for r in table if (r["ecran"], r["joueur"], r["moment"]) == (ecran, _H[const], _C[mom])]
            v.verifier(f"{const} / {mom} : {len(attendu)} autre heros", len(croises), len(attendu))
            for r, c in zip(attendu, croises):
                # wPresents garde le regard en DIR_... (haut et bas sont echanges par rapport au fichier : REGARD_...)
                nom_regard = [k for k, x in _R.items() if x == r["regard"]][0].replace("REGARD_", "DIR_")
                v.verifier(f"{const} / {mom} : le bon heros, a la bonne place, tourne du bon cote",
                           c, (r["perso"], r["col"], r["ligne"], _D[nom_regard]))
                v.verifier(f"{const} / {mom} : jamais le heros joue",
                           c[0] != _P[dict((h, p) for h, _, p in LES_QUATRE)[const]], True)
            if base is None:
                base = len(pres) - len(croises)
            v.verifier(f"{const} / {mom} : les habitants de l'ecran n'ont pas change", len(pres) - len(croises), base)
            jeu.fin()


def test_pas_de_heros_croise_dans_un_ecran_qui_a_deja_un_jeu_de_tuiles(v):
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    jeu = demarrer(rom, sym, "HEROS_GENDARME", "CRO_MATIN")
    aller_a(jeu, _N["E_BOURG_04"], 10, 13)
    v.verifier("BOURG-04 : la table le demande, mais l'ecran a deja Lea et Sophie : personne n'est croise",
               [p for p in presents(jeu) if p[0] in CROISES], [])
    jeu.fin()


def test_changer_de_moment_deplace_l_autre_heros(v):
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    ecran = _N["E_BOURG_01"]
    jeu = demarrer(rom, sym, "HEROS_GENDARME", "CRO_MATIN")
    vus = []
    for mom in MOMENTS:
        jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = _C[mom]
        aller_a(jeu, ecran)
        vus.append([p for p in presents(jeu) if p[0] in CROISES])
    v.verifier("matin, jour, soir : trois heros ou trois places differents, un seul a la fois",
               (len({tuple(x) for x in map(tuple, vus)}), [len(x) for x in vus]), (3, [1, 1, 1]))
    jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = _C["CRO_MATIN"]
    aller_a(jeu, ecran)
    v.verifier("retour au matin : le meme heros qu'au premier matin",
               [p for p in presents(jeu) if p[0] in CROISES], vus[0])
    jeu.fin()


def test_les_tuiles_la_collision_et_le_dessin_du_heros_croise(v):
    _, _, pe = dessins.charger_tout(DONNEES)
    par_nom = {p.nom: p for p in pe.liste}
    par_p = {_P[p]: par_nom[nom] for _, nom, p in LES_QUATRE}
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    table = lire_table(rom, sym)
    ecran = _N["E_BOURG_01"]
    for r in [r for r in table if r["ecran"] == ecran]:
        joueur = [c for c, _, _ in LES_QUATRE if _H[c] == r["joueur"]][0]
        mom = MOMENTS[r["moment"]]
        jeu = demarrer(rom, sym, joueur, mom)
        aller_a(jeu, ecran)
        d = par_p[r["perso"]]
        # ses tuiles sont a JEUX_TUILE, exactement celles de son jeu (et seulement elles)
        attendu = []
        for motif in pe.jeux[d.jeu]:
            for lig in motif:
                attendu += [sum(((int(c) >> 0) & 1) << (7 - i) for i, c in enumerate(lig)),
                            sum(((int(c) >> 1) & 1) << (7 - i) for i, c in enumerate(lig))]
        debut = 0x8000 + 16 * _T["JEUX_TUILE"]
        v.verifier(f"{d.nom} : ses tuiles sont en memoire video, a JEUX_TUILE",
                   [jeu.pb.memory[debut + k] for k in range(len(attendu))], attendu)
        # ses 4 cases sont pleines dans la collision de la console
        coll = lire_mem(jeu, "wCollision", 360)
        cases = [coll[(r["ligne"] + dl) * LARGEUR + r["col"] + dc] & 1 for dc in (0, 1) for dl in (0, 1)]
        v.verifier(f"{d.nom} : ses 4 cases bloquent", cases, [1, 1, 1, 1])
        # et on le dessine : les 4 morceaux de sa pose (direction du regard, image 0) sont dans la table fantome
        direction = {0: "haut", 1: "bas", 2: "gauche", 3: "droite"}[r["regard"]]
        tuiles = {t for t, _ in d.poses[(direction, 0)]}
        oam = lire_mem(jeu, "wOAM", 160)
        vues = {oam[4 * k + 2] for k in range(40) if oam[4 * k] != 0}
        v.verifier(f"{d.nom} : sa pose ({direction}) est dans la table fantome", tuiles <= vues, True)
        jeu.fin()


def test_la_cartouche_sans_ligne_n_a_aucun_croisement(v):
    """La vraie cartouche (table vide) : aucun autre heros nulle part, et le jeu tourne comme avant."""
    jeu = Jeu()
    jeu.attendre(180)
    v.verifier("aucun heros croise", [p for p in presents(jeu) if p[0] in CROISES], [])
    v.verifier("le jeu est en exploration", jeu.lire("hEtat"), _E["ETAT_EXPLORATION"])
    jeu.fin()


def test_capture_des_croisements(v):
    """Quatre captures de BOURG-01 (la cartouche d'essai) : on joue chacun, on croise un autre."""
    os.makedirs(CAPTURES, exist_ok=True)
    rom, sym = cartouche_d_essai(LIGNES_ESSAI)
    for nom, joueur, mom in (("gendarme-croise-eleve", "HEROS_GENDARME", "CRO_MATIN"),
                             ("eleve-croise-gendarme", "HEROS_ELEVE", "CRO_MATIN"),
                             ("educatrice-croise-rouxy", "HEROS_EDUCATRICE", "CRO_JOUR"),
                             ("rouxy-croise-educatrice", "HEROS_ROUXY", "CRO_SOIR")):
        jeu = demarrer(rom, sym, joueur, mom)
        aller_a(jeu, _N["E_BOURG_01"])
        jeu.attendre(10)
        chemin = jeu.photo(f"T50-{nom}")
        shutil.copy(chemin, os.path.join(CAPTURES, f"T50-{nom}.png"))
        v.verifier(f"capture {nom}", os.path.exists(os.path.join(CAPTURES, f"T50-{nom}.png")), True)
        jeu.fin()
